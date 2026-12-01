import { useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { FileUp, FlaskConical, Pencil } from 'lucide-react';
import { workspace } from '../api/client';
import type { Dataset, Job, SavedAnalysisSummary } from '../api/types';
import { AgreementPanel } from '../components/AgreementPanel';
import { ErrorBanner } from '../components/ErrorBanner';
import { ExportProjectPackage } from '../components/ProjectPackage';
import { MembersPanel, mayOwn, mayWrite, useMyRole } from '../components/MembersPanel';
import { Banner, Button, DataTable, Dialog, EmptyState, Field, Skeleton, StatusPill, Tabs, tabPanelProps } from '../components/ui';
import { DeleteConfirmation, DomainBadge } from '../components/workspace';
import { fmtDateTime } from '../lib/format';
import { useDocumentTitle } from '../lib/hooks';
import { msg, tx } from '../i18n';

const TABS_ID = 'project-tabs';
type Tab = 'history' | 'jobs' | 'datasets' | 'agreement';

function tileLabel(a: SavedAnalysisSummary): string {
  const t = a.tile;
  return t.uniprot_id ? tx('{acc} tile {n} ({start}–{end})', { acc: t.uniprot_id, n: t.tile_index ?? '', start: t.start_pos ?? '', end: t.end_pos ?? '' }) : tx('Typed peptide');
}

/** UC-10, screen 9.2: one project with Analysis history · Jobs · Experimental datasets. */
export function ProjectPage() {
  const { id = '' } = useParams();
  const [params, setParams] = useSearchParams();
  const tab = (['history', 'jobs', 'datasets', 'agreement'].includes(params.get('tab') ?? '') ? params.get('tab') : 'history') as Tab;
  const navigate = useNavigate();
  const qc = useQueryClient();
  const project = useQuery({ queryKey: ['project', id], queryFn: ({ signal }) => workspace.getProject(id, signal), retry: false });
  const analyses = useQuery({ queryKey: ['analyses', id], queryFn: ({ signal }) => workspace.listAnalyses(id, 0, 200, signal), retry: false, enabled: tab === 'history' });
  const jobs = useQuery({ queryKey: ['jobs', id], queryFn: ({ signal }) => workspace.listJobs(id, 0, 200, signal), retry: false, enabled: tab === 'jobs' });
  const datasets = useQuery({ queryKey: ['datasets', id], queryFn: ({ signal }) => workspace.listDatasets(id, 0, 200, signal), retry: false, enabled: tab === 'datasets' });
  const [renaming, setRenaming] = useState(false);
  const [name, setName] = useState('');
  const rename = useMutation({
    mutationFn: () => workspace.renameProject(id, { name: name.trim() }),
    onSuccess: () => {
      setRenaming(false);
      void qc.invalidateQueries({ queryKey: ['project', id] });
      void qc.invalidateQueries({ queryKey: ['projects'] });
    },
  });
  useDocumentTitle(project.data?.name ?? msg('Project'));
  const role = useMyRole(id);

  if (project.isPending) return <Skeleton lines={5} label={tx('Loading project')} />;
  if (project.isError) return (<><h1>{tx('Project')}</h1><ErrorBanner error={project.error} onRetry={() => void project.refetch()} /><Link to="/projects">{tx('All projects')}</Link></>);
  const p = project.data;

  return (
    <div className="stack">
      <nav aria-label={tx('Breadcrumb')} className="muted"><Link to="/projects">{tx('Projects')}</Link> / {p.name}</nav>
      <div className="page-head">
        <div>
          <h1>{p.name}</h1>
          {p.description && <p>{p.description}</p>}
          <p>{tx('Updated')}{' '}{fmtDateTime(p.updated_at)}</p>
        </div>
        <div className="row">
          {/* block D: what a role cannot do is hidden here and refused by the API anyway (RBAC-01) */}
          {mayWrite(role) && <Button variant="primary" icon={FlaskConical} onClick={() => navigate(`/new?project=${p.project_id}`)}>{tx('New analysis')}</Button>}
          {mayWrite(role) && <Button icon={FileUp} onClick={() => navigate(`/import?project=${p.project_id}`)}>{tx('Import data')}</Button>}
          {mayOwn(role) && <Button icon={Pencil} onClick={() => { setName(p.name); rename.reset(); setRenaming(true); }}>{tx('Rename')}</Button>}
          {mayOwn(role) && <ExportProjectPackage projectId={p.project_id} projectName={p.name} />}
          {mayOwn(role) && (
            <DeleteConfirmation
              what={tx('project “{name}”', { name: p.name })}
              remove={(confirm) => workspace.deleteProject(id, confirm)}
              onDeleted={() => { void qc.invalidateQueries({ queryKey: ['projects'] }); navigate('/projects'); }}
            />
          )}
        </div>
      </div>
      {p.deletion_pending && (
        <Banner tone="danger" title={tx('Deletion not finished')}>{tx('A previous deletion could not remove the project files. Delete again to retry; nothing new can be saved here meanwhile.')}</Banner>
      )}

      <Tabs
        id={TABS_ID}
        label={tx('Project sections')}
        active={tab}
        onChange={(t) => setParams({ tab: t }, { replace: true })}
        tabs={[
          { id: 'history', label: msg('Analysis history'), count: p.counts.analyses },
          { id: 'jobs', label: msg('Jobs'), count: p.counts.jobs },
          { id: 'datasets', label: msg('Experimental datasets'), count: p.counts.datasets },
          { id: 'agreement', label: msg('Agreement over time') },
        ]}
      />
      <div {...tabPanelProps(TABS_ID, tab)}>
        {tab === 'history' && (analyses.isPending ? <Skeleton /> : analyses.isError ? <ErrorBanner error={analyses.error} /> : analyses.data.items.length === 0 ? ( 
          <EmptyState title={tx('No saved analysis')} action={<Button variant="primary" onClick={() => navigate(`/new?project=${p.project_id}`)}>{tx('New analysis')}</Button>}>
            {tx('Results are saved only when you choose “Save to project”; a quick preview is not stored.')}
          </EmptyState>
        ) : (
          <DataTable<SavedAnalysisSummary>
            caption={msg('Analysis history')}
            rows={analyses.data.items}
            rowKey={(a) => a.analysis_id}
            onRowClick={(a) => navigate(`/analyses/${a.analysis_id}`)}
            columns={[
              { key: 'date', header: msg('Saved'), render: (a) => fmtDateTime(a.created_at), sortValue: (a) => a.created_at },
              { key: 'input', header: msg('Input'), render: (a) => <Link to={`/analyses/${a.analysis_id}`}>{tileLabel(a)}</Link>, sortValue: tileLabel },
              { key: 'domain', header: msg('Domain'), render: (a) => <DomainBadge status={a.domain_status} />, sortValue: (a) => a.domain_status },
              { key: 'warnings', header: msg('Warnings'), render: (a) => (a.warning_codes.length ? a.warning_codes.join(', ').replaceAll('_', ' ').toLowerCase() : 'none') },
              { key: 'model', header: msg('Model'), render: (a) => <code>{a.model_id}</code> },
              { key: 'origin', header: msg('Origin'), render: (a) => (a.job_id ? <Link to={`/jobs/${a.job_id}`}>{tx('job')}</Link> : a.parent_analysis_id ? 'run again' : 'saved') },
              { key: 'id', header: msg('Run ID'), render: (a) => <span className="mono">{a.analysis_id.slice(0, 8)}</span> },
            ]}
          />
        ))}
        {tab === 'jobs' && (jobs.isPending ? <Skeleton /> : jobs.isError ? <ErrorBanner error={jobs.error} /> : jobs.data.items.length === 0 ? ( 
          <EmptyState title={tx('No job')} action={<Button variant="primary" onClick={() => navigate(`/new?project=${p.project_id}&mode=batch`)}>{tx('Submit a batch')}</Button>}>
            {tx('Peptide batches and whole-protein scans run as jobs and continue after a restart.')}
          </EmptyState>
        ) : (
          <DataTable<Job>
            caption={msg('Jobs')}
            rows={jobs.data.items}
            rowKey={(j) => j.job_id}
            onRowClick={(j) => navigate(`/jobs/${j.job_id}`)}
            columns={[
              { key: 'date', header: msg('Submitted'), render: (j) => fmtDateTime(j.created_at), sortValue: (j) => j.created_at },
              { key: 'mode', header: msg('Mode'), render: (j) => <Link to={`/jobs/${j.job_id}`}>{j.mode === 'protein' ? 'Whole protein' : 'Peptide batch'}</Link> },
              { key: 'state', header: msg('Status'), render: (j) => <StatusPill status={j.state} />, sortValue: (j) => j.state },
              { key: 'done', header: msg('Succeeded'), render: (j) => `${j.counts.succeeded ?? 0} / ${j.total}`, numeric: true },
              { key: 'refused', header: msg('Refused / failed'), render: (j) => `${j.counts.refused ?? 0} / ${j.counts.failed ?? 0}`, numeric: true },
            ]}
          />
        ))}
        {tab === 'datasets' && (datasets.isPending ? <Skeleton /> : datasets.isError ? <ErrorBanner error={datasets.error} /> : datasets.data.items.length === 0 ? ( 
          <EmptyState title={tx('No imported dataset')} action={<Button variant="primary" icon={FileUp} onClick={() => navigate(`/import?project=${p.project_id}`)}>{tx('Import a CSV/TSV')}</Button>}>
            {tx('Imported measurements are used only for comparison, never to retrain the model.')}
          </EmptyState>
        ) : (
          <DataTable<Dataset>
            caption={msg('Experimental datasets')}
            rows={datasets.data.items}
            rowKey={(d) => d.dataset_id}
            onRowClick={(d) => navigate(`/datasets/${d.dataset_id}`)}
            columns={[
              { key: 'name', header: msg('Dataset'), render: (d) => <Link to={`/datasets/${d.dataset_id}`}>{d.metadata.name}</Link>, sortValue: (d) => d.metadata.name },
              { key: 'rev', header: msg('Revision'), render: (d) => d.revision, sortValue: (d) => d.revision, numeric: true },
              { key: 'state', header: msg('State'), render: (d) => <StatusPill status={d.state} />, sortValue: (d) => d.state },
              { key: 'endpoint', header: msg('Endpoint (units)'), render: (d) => `${d.metadata.endpoint} (${d.metadata.units})` },
              { key: 'rows', header: msg('Valid rows'), render: (d) => d.counts.valid ?? 0, numeric: true },
              { key: 'date', header: msg('Uploaded'), render: (d) => fmtDateTime(d.created_at), sortValue: (d) => d.created_at },
            ]}
          />
        ))}
        {tab === 'agreement' && <AgreementPanel projectId={p.project_id} />}
      </div>

      <Dialog open={renaming} title={tx('Rename project')} onClose={() => setRenaming(false)} actions={<><Button onClick={() => setRenaming(false)}>{tx('Cancel')}</Button><Button variant="primary" busy={rename.isPending} disabled={!name.trim() || name.trim().length > 200} onClick={() => rename.mutate()}>{tx('Save name')}</Button></>}>
        <Field label={tx('Name')} required error={name.trim().length > 200 ? 'At most 200 characters.' : null}>
          {({ id: fid, describedBy, invalid }) => <input id={fid} className="ui-input" value={name} onChange={(e) => setName(e.target.value)} aria-describedby={describedBy} aria-invalid={invalid || undefined} />}
        </Field>
        {rename.isError && <ErrorBanner error={rename.error} />}
      </Dialog>
      <MembersPanel projectId={p.project_id} />
    </div>
  );
}
