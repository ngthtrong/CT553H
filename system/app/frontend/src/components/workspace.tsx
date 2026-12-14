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
import { msg, tx, useT } from '../i18n';

const DEP_LABEL: Record<string, string> = {
  analyses: msg('saved analyses'), jobs: msg('jobs'), job_items: msg('job items'), running_jobs: msg('unfinished jobs (they are cancelled first)'),
  datasets: msg('datasets'), observations: msg('imported observations'), comparisons: msg('comparisons'),
};

/**
 * Two-step deletion (FR-33, HIST-03): the first request without confirmation returns the dependency summary (HTTP 409)
 * and deletes nothing; only the explicit second step deletes. A failed file cleanup is shown with a retry.
 */
export function DeleteConfirmation({ what, remove, onDeleted, label = msg('Delete…') }: {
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
      } else setError(e instanceof Error ? e.message : tx('The deletion failed.'));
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
        ? `${e.message} ${tx('Nothing was reported as deleted; you can retry.')}`
        : e instanceof Error ? e.message : tx('The deletion failed.'));
    } finally {
      setBusy(false);
    }
  }

  const listed = Object.entries(deps ?? {}).filter(([, n]) => n > 0);
  return (
    <>
      <Button variant="danger" icon={Trash2} onClick={() => void start()} busy={busy && !open}>
        {tx(label)}
      </Button>
      {error && !open && <Banner tone="danger" live title={tx('Not deleted')}>{error}</Banner>}
      <Dialog
        open={open}
        title={tx('Delete {what}?', { what })}
        onClose={() => setOpen(false)}
        actions={
          <>
            <Button onClick={() => setOpen(false)}>{tx('Keep it')}</Button>
            <Button variant="danger" icon={Trash2} busy={busy} onClick={() => void confirm()}>
              {error ? tx('Retry deletion') : tx('Delete permanently')}
            </Button>
          </>
        }
      >
        {listed.length ? (
          <>
            <p>{tx('This also removes:')}</p>
            <ul data-testid="delete-dependencies">
              {listed.map(([k, n]) => (
                <li key={k}>
                  <span className="num">{n}</span> {tx(DEP_LABEL[k] ?? k)}
                </li>
              ))}
            </ul>
          </>
        ) : (
          <p>{tx('Nothing else depends on it.')}</p>
        )}
        <p className="muted">{tx('Reference data, model weights and other projects are not affected. Backups outside this application are not deleted.')}</p>
        {error && <Banner tone="danger" live title={tx('Deletion incomplete')}>{error}</Banner>}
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
export function ProjectPicker({ value, onChange, label }: { value: string; onChange: (id: string) => void; label?: string }) {
  const qc = useQueryClient();
  const t = useT();
  const q = useQuery({ queryKey: ['projects'], queryFn: ({ signal }) => workspace.listProjects(0, 200, signal), retry: false });
  const items = q.data?.items ?? [];
  const [creating, setCreating] = useState(false);
  const [name, setName] = useState('');
  const nameRef = useRef<HTMLInputElement>(null);
  // Focus the field the reader just asked for. Declarative `autoFocus` is refused by the a11y rule, and rightly:
  // this only moves focus after a click, never when the form is simply on screen.
  useEffect(() => { if (creating) nameRef.current?.focus(); }, [creating]);
  const nameError = name.trim().length > 200 ? t('At most 200 characters.') : null;
  const create = useMutation({
    mutationFn: () => workspace.createProject(name.trim()),
    onSuccess: (p) => {
      void qc.invalidateQueries({ queryKey: ['projects'] });
      setCreating(false);
      setName('');
      onChange(p.project_id);                 // the reason for the detour: carry on with the save
    },
  });

  if (q.isPending) return <p className="muted">{t('Loading projects…')}</p>;

  const form = (
    <div className="stack" style={{ gap: 'var(--space-2)' }} data-testid="inline-project-create">
      <Field label={t('Name of the new project')} required error={nameError}>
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
          {t('Create and use')}
        </Button>
        {items.length > 0 && <Button onClick={() => { setCreating(false); create.reset(); }}>{t('Cancel')}</Button>}
      </div>
      {create.isError && <ErrorBanner error={create.error} />}
    </div>
  );

  if (!items.length) {
    return (
      <>
        <Banner tone="info" title={t('No project yet')}>{t('Saved work is kept in a project on this computer.')}</Banner>
        {form}
      </>
    );
  }
  return (
    <>
      <Select
        label={label ?? t('Project')}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        options={[{ value: '', label: t('Choose a project…') }, ...items.map((p) => ({ value: p.project_id, label: p.name }))]}
      />
      {creating ? form : (
        <Button onClick={() => setCreating(true)} data-testid="inline-project-new">{t('New project…')}</Button>
      )}
    </>
  );
}

/** Domain status as text plus pattern hint, never colour alone (W-2). */
/**
 * The project step of a breadcrumb: the name of the project, read with the query of the project page (same key, so the
 * cache is shared). While it loads, or when it cannot be read, the generic word "Project" stands in.
 */
export function ProjectName({ id }: { id: string }) {
  const q = useQuery({ queryKey: ['project', id], queryFn: ({ signal }) => workspace.getProject(id, signal), retry: false, enabled: !!id });
  return <>{q.data?.name || tx('Project')}</>;
}

export function DomainBadge({ status }: { status: DomainStatus }) {
  const s = STATUS[status];
  return (
    <span className={`ui-pill ${s.needsWarning ? 'ui-pill--warn' : 'ui-pill--neutral'}`} data-status={status}>
      {s.needsWarning && <AlertTriangle size={14} aria-hidden="true" />}
      {tx(s.label)}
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
        {tx(label)}
      </Button>
      {state === 'error' && <Banner tone="danger" live>{tx('The file could not be created. Nothing on this page was lost.')}</Banner>}
    </>
  );
}

export function useInvalidateWorkspace() {
  const qc = useQueryClient();
  return () => void qc.invalidateQueries({ predicate: (q) => ['projects', 'project', 'analyses', 'jobs', 'datasets'].includes(String(q.queryKey[0])) });
}
