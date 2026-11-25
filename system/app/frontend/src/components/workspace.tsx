/**
 * Components shared by the workspace screens (ui-design §12.5): DeleteConfirmation, ProjectPicker, the domain badge of a
 * history row and the download button for server exports. Server state is keyed by ids; no biological payload goes into
 * the URL or browser storage.
 */
import { useEffect, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertTriangle, Download, Trash2 } from 'lucide-react';
import { workspace } from '../api/client';
import { ApiError } from '../api/errors';
import type { DomainStatus } from '../api/types';
import { STATUS } from '../lib/domain';
import { saveBlob } from '../lib/download';
import { ErrorBanner } from './ErrorBanner';
import { Banner, Button, Dialog, Field, Select } from './ui';

const DEP_LABEL: Record<string, string> = {
  analyses: 'saved analyses', jobs: 'jobs', job_items: 'job items', running_jobs: 'unfinished jobs (they are cancelled first)',
  datasets: 'datasets', observations: 'imported observations', comparisons: 'comparisons',
};

/**
 * Two-step deletion (FR-33, HIST-03): the first request without confirmation returns the dependency summary (HTTP 409)
 * and deletes nothing; only the explicit second step deletes. A failed file cleanup is shown with a retry.
 */
export function DeleteConfirmation({ what, remove, onDeleted, label = 'Delete…' }: {
  what: string;
  remove: (confirm: boolean) => Promise<void>;
  onDeleted: () => void;
  label?: string;
}) {
  const [open, setOpen] = useState(false);
  const [deps, setDeps] = useState<Record<string, number> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function start() {
    setError(null);
    setBusy(true);
    try {
      await remove(false);
      onDeleted();                                         // nothing depended on it and the server deleted it
    } catch (e) {
      if (e instanceof ApiError && e.code === 'CONFIRMATION_REQUIRED') {
        setDeps(e.dependencies ?? {});
        setOpen(true);
      } else setError(e instanceof Error ? e.message : 'The deletion failed.');
    } finally {
      setBusy(false);
    }
  }

  async function confirm() {
    setBusy(true);
    setError(null);
    try {
      await remove(true);
      setOpen(false);
      onDeleted();
    } catch (e) {
      setError(e instanceof ApiError && e.status === 503
        ? `${e.message} Nothing was reported as deleted; you can retry.`
        : e instanceof Error ? e.message : 'The deletion failed.');
    } finally {
      setBusy(false);
    }
  }

  const listed = Object.entries(deps ?? {}).filter(([, n]) => n > 0);
  return (
    <>
      <Button variant="danger" icon={Trash2} onClick={() => void start()} busy={busy && !open}>
        {label}
      </Button>
      {error && !open && <Banner tone="danger" live title="Not deleted">{error}</Banner>}
      <Dialog
        open={open}
        title={`Delete ${what}?`}
        onClose={() => setOpen(false)}
        actions={
          <>
            <Button onClick={() => setOpen(false)}>Keep it</Button>
            <Button variant="danger" icon={Trash2} busy={busy} onClick={() => void confirm()}>
              {error ? 'Retry deletion' : 'Delete permanently'}
            </Button>
          </>
        }
      >
        {listed.length ? (
          <>
            <p>This also removes:</p>
            <ul data-testid="delete-dependencies">
              {listed.map(([k, n]) => (
                <li key={k}>
                  <span className="num">{n}</span> {DEP_LABEL[k] ?? k}
                </li>
              ))}
            </ul>
          </>
        ) : (
          <p>Nothing else depends on it.</p>
        )}
        <p className="muted">Reference data, model weights and other projects are not affected. Backups outside this application are not deleted.</p>
        {error && <Banner tone="danger" live title="Deletion incomplete">{error}</Banner>}
      </Dialog>
    </>
  );
}

/**
 * Choose the project that receives a saved analysis, a job or an import — or make one here (plan-system 10.2).
 *
 * Before 24 Nov 2026 a reader with no project was told "Create a project first" and had to leave the dialog, make
 * one and come back, losing the preview they were trying to keep. The new project is selected as soon as it
 * exists, so the save the reader came for is one click away.
 */
export function ProjectPicker({ value, onChange, label = 'Project' }: { value: string; onChange: (id: string) => void; label?: string }) {
  const qc = useQueryClient();
  const q = useQuery({ queryKey: ['projects'], queryFn: ({ signal }) => workspace.listProjects(0, 200, signal), retry: false });
  const items = q.data?.items ?? [];
  const [creating, setCreating] = useState(false);
  const [name, setName] = useState('');
  const nameRef = useRef<HTMLInputElement>(null);
  // Focus the field the reader just asked for. Declarative `autoFocus` is refused by the a11y rule, and rightly:
  // this only moves focus after a click, never when the form is simply on screen.
  useEffect(() => { if (creating) nameRef.current?.focus(); }, [creating]);
  const nameError = name.trim().length > 200 ? 'At most 200 characters.' : null;
  const create = useMutation({
    mutationFn: () => workspace.createProject(name.trim()),
    onSuccess: (p) => {
      void qc.invalidateQueries({ queryKey: ['projects'] });
      setCreating(false);
      setName('');
      onChange(p.project_id);                 // the reason for the detour: carry on with the save
    },
  });

  if (q.isPending) return <p className="muted">Loading projects…</p>;

  const form = (
    <div className="stack" style={{ gap: 'var(--space-2)' }} data-testid="inline-project-create">
      <Field label="Name of the new project" required error={nameError}>
        {({ id, describedBy, invalid }) => (
          <input
            id={id}
            ref={nameRef}
            className="ui-input"
            value={name}
            maxLength={210}
            aria-describedby={describedBy}
            aria-invalid={invalid || undefined}
            onChange={(e) => setName(e.target.value)}
            onKeyDown={(e) => {
              // Enter must not submit the dialog's own form and save into no project.
              if (e.key === 'Enter') { e.preventDefault(); if (name.trim() && !nameError) create.mutate(); }
            }}
          />
        )}
      </Field>
      <div className="row">
        <Button
          variant="primary"
          busy={create.isPending}
          disabled={!name.trim() || Boolean(nameError)}
          onClick={() => create.mutate()}
          data-testid="inline-project-create-submit"
        >
          Create and use
        </Button>
        {items.length > 0 && <Button onClick={() => { setCreating(false); create.reset(); }}>Cancel</Button>}
      </div>
      {create.isError && <ErrorBanner error={create.error} />}
    </div>
  );

  if (!items.length) {
    return (
      <>
        <Banner tone="info" title="No project yet">Saved work is kept in a project on this computer.</Banner>
        {form}
      </>
    );
  }
  return (
    <>
      <Select
        label={label}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        options={[{ value: '', label: 'Choose a project…' }, ...items.map((p) => ({ value: p.project_id, label: p.name }))]}
      />
      {creating ? form : (
        <Button onClick={() => setCreating(true)} data-testid="inline-project-new">New project…</Button>
      )}
    </>
  );
}

/** Domain status as text plus pattern hint, never colour alone (W-2). */
export function DomainBadge({ status }: { status: DomainStatus }) {
  const s = STATUS[status];
  return (
    <span className={`ui-pill ${s.needsWarning ? 'ui-pill--warn' : 'ui-pill--neutral'}`} data-status={status}>
      {s.needsWarning && <AlertTriangle size={14} aria-hidden="true" />}
      {s.label}
    </span>
  );
}

export function DownloadButton({ label, fileName, fetchBlob }: { label: string; fileName: string; fetchBlob: () => Promise<Blob> }) {
  const [state, setState] = useState<'idle' | 'busy' | 'error'>('idle');
  return (
    <>
      <Button
        icon={Download}
        busy={state === 'busy'}
        onClick={async () => {
          setState('busy');
          try {
            saveBlob(await fetchBlob(), fileName);
            setState('idle');
          } catch {
            setState('error');
          }
        }}
      >
        {label}
      </Button>
      {state === 'error' && <Banner tone="danger" live>The file could not be created. Nothing on this page was lost.</Banner>}
    </>
  );
}

export function useInvalidateWorkspace() {
  const qc = useQueryClient();
  return () => void qc.invalidateQueries({ predicate: (q) => ['projects', 'project', 'analyses', 'jobs', 'datasets'].includes(String(q.queryKey[0])) });
}
