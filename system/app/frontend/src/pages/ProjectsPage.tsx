import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { FolderKanban, FolderPlus } from 'lucide-react';
import { workspace } from '../api/client';
import { ErrorBanner } from '../components/ErrorBanner';
import { ImportProjectPackage } from '../components/ProjectPackage';
import { Banner, Button, Dialog, EmptyState, Field, Select, Skeleton } from '../components/ui';
import { useDebounced, useDocumentTitle } from '../lib/hooks';
import { fmtDateTime } from '../lib/format';
import { msg, tx } from '../i18n';

/** UC-10, screen 9.1: local projects with their counts; no account, no expiry. */
export function ProjectsPage() {
  useDocumentTitle(msg('Projects'));
  const navigate = useNavigate();
  const qc = useQueryClient();
  // plan-system 10.4. The text is debounced so a keystroke is not a request; both run in the database, so a
  // project on a later page is findable by name.
  const [search, setSearch] = useState('');
  const [sort, setSort] = useState('updated');
  const debounced = useDebounced(search, 250);
  const q = useQuery({
    queryKey: ['projects', debounced, sort],
    queryFn: ({ signal }) => workspace.listProjects(0, 200, signal, { q: debounced || undefined, sort }),
    retry: false,
    placeholderData: (prev) => prev,
  });
  const [open, setOpen] = useState(false);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const create = useMutation({
    mutationFn: () => workspace.createProject(name.trim(), description.trim()),
    onSuccess: (p) => {
      void qc.invalidateQueries({ queryKey: ['projects'] });
      setOpen(false);
      navigate(`/projects/${p.project_id}`);
    },
  });
  const nameError = name.trim().length > 200 ? 'At most 200 characters.' : null;

  return (
    <div className="stack">
      <div className="page-head">
        <div>
          <h1>{tx('Projects')}</h1>
          <p>{tx('Saved analyses, jobs and imported data, kept on this computer until you delete them.')}</p>
        </div>
        <div className="page-head__actions">
          <Button variant="primary" icon={FolderPlus} onClick={() => { setName(''); setDescription(''); create.reset(); setOpen(true); }}>
            {tx('New project')}
          </Button>
          <ImportProjectPackage />
        </div>
      </div>
      {/* No point offering a search on an empty workspace; it stays once a search is active, so the reader can
          always clear it. */}
      {((q.data?.items.length ?? 0) > 0 || debounced) && (
        <div className="row" role="search" style={{ alignItems: 'flex-end' }}>
          <Field label={tx('Find a project')}>
            {({ id, describedBy }) => (
              <input
                id={id}
                type="search"
                className="ui-input"
                value={search}
                maxLength={200}
                placeholder={tx('Name contains…')}
                aria-describedby={describedBy}
                onChange={(e) => setSearch(e.target.value)}
                data-testid="project-search"
              />
            )}
          </Field>
          <Select
            label={tx('Order')}
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            data-testid="project-sort"
            options={[
              { value: 'updated', label: msg('Most recently updated') },
              { value: 'name', label: msg('Name') },
              { value: 'analyses', label: msg('Number of analyses') },
            ]}
          />
        </div>
      )}
      {q.isPending && <Skeleton lines={4} label={tx('Loading projects')} />}
      {q.isSuccess && q.data.items.length === 0 && debounced && (
        <EmptyState icon={FolderKanban} title={tx('No project matches that name')}
          action={<Button onClick={() => setSearch('')}>{tx('Clear the search')}</Button>}>
          {tx('The search looks at every project on this computer, not only the ones on screen.')}
        </EmptyState>
      )}
      {q.isError && <ErrorBanner error={q.error} onRetry={() => void q.refetch()} />}
      {q.isSuccess && q.data.items.length === 0 && !debounced && (
        <EmptyState icon={FolderKanban} title={tx('No project yet')} action={<Button variant="primary" icon={FolderPlus} onClick={() => setOpen(true)}>{tx('Create the first project')}</Button>}>
          {tx('A quick prediction does not need a project; saving, batch jobs and imports do.')}
        </EmptyState>
      )}
      {q.isSuccess && q.data.items.length > 0 && (
        <ul className="grid-cards" aria-label={tx('Projects')} data-testid="project-list" style={{ listStyle: 'none', padding: 0, margin: 0 }}>
          {q.data.items.map((p) => (
            <li key={p.project_id} className="panel stack" style={{ gap: 'var(--space-2)' }}>
              <h2 style={{ margin: 0, fontSize: '1.1rem' }}>
                <Link to={`/projects/${p.project_id}`}>{p.name}</Link>
              </h2>
              {p.description && <p className="muted" style={{ margin: 0 }}>{p.description}</p>}
              {p.deletion_pending && <Banner tone="danger" title={tx('Deletion not finished')}>{tx('Open the project to retry it.')}</Banner>}
              <dl className="kv">
                <dt>{tx('Analyses')}</dt><dd className="num">{p.counts.analyses}</dd>
                <dt>{tx('Jobs')}</dt><dd className="num">{p.counts.jobs}</dd>
                <dt>{tx('Datasets')}</dt><dd className="num">{p.counts.datasets}</dd>
                <dt>{tx('Updated')}</dt><dd>{fmtDateTime(p.updated_at)}</dd>
              </dl>
            </li>
          ))}
        </ul>
      )}
      <Dialog
        open={open}
        title={tx('New project')}
        onClose={() => setOpen(false)}
        actions={
          <>
            <Button onClick={() => setOpen(false)}>{tx('Cancel')}</Button>
            <Button variant="primary" busy={create.isPending} disabled={!name.trim() || Boolean(nameError)} onClick={() => create.mutate()}>
              {tx('Create project')}
            </Button>
          </>
        }
      >
        <form onSubmit={(e) => { e.preventDefault(); if (name.trim() && !nameError) create.mutate(); }}>
          <Field label={tx('Name')} required error={nameError}>
            {({ id, describedBy, invalid }) => (
              <input id={id} className="ui-input" value={name} onChange={(e) => setName(e.target.value)} aria-describedby={describedBy} aria-invalid={invalid || undefined} maxLength={210} />
            )}
          </Field>
          <Field label={tx('Description')} hint={tx('Optional; for example the protein or question.')}>
            {({ id, describedBy }) => <textarea id={id} className="ui-textarea" style={{ fontFamily: 'var(--font-sans)', minHeight: '5rem' }} value={description} onChange={(e) => setDescription(e.target.value)} aria-describedby={describedBy} />}
          </Field>
        </form>
        {create.isError && <ErrorBanner error={create.error} />}
      </Dialog>
    </div>
  );
}
