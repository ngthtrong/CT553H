import { useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { CheckCircle2, FileUp } from 'lucide-react';
import { workspace } from '../api/client';
import type { Dataset, ImportMetadata } from '../api/types';
import { ErrorBanner } from '../components/ErrorBanner';
import { Banner, Button, Field, Select, Skeleton, StatusPill } from '../components/ui';
import { DeleteConfirmation, ProjectName, ProjectPicker } from '../components/workspace';
import { fmtDateTime } from '../lib/format';
import { useDocumentTitle } from '../lib/hooks';
import { msg, tx } from '../i18n';
import { countLabel } from '../lib/serverText';

const NOTE = msg('Comparison only; not used to retrain the model.');
const REQUIRED_COLUMNS = 'peptide_id, wt_sequence, position, wt_aa, mut_aa, observed_value, replicate_id';
const OPTIONAL_COLUMNS = 'missing_reason, uniprot_id + reference_release + start_pos';

/** ValidationReport: counts, file hash, row-specific issues, staged versus committed. */
export function ValidationReport({ d }: { d: Dataset }) {
  const errors = d.issues.filter((i) => i.severity === 'error');
  const warnings = d.issues.filter((i) => i.severity === 'warning');
  return (
    <section className="panel stack" aria-labelledby="report-h" data-testid="validation-report">
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <h2 id="report-h" style={{ margin: 0, fontSize: 'var(--text-lg)' }}>{d.metadata.name}{' '}{tx('· revision')}{' '}{d.revision}</h2>
        <StatusPill status={d.state} />
      </div>
      <dl className="kv">
        <dt>{tx('File SHA-256')}</dt><dd className="mono">{d.sha256}</dd>
        <dt>{tx('Endpoint (units)')}</dt><dd>{d.metadata.endpoint} ({d.metadata.units}) · {d.metadata.compatibility === 'zhang_gps_dpsi' ? tx('declared comparable with GPS ΔPSI') : tx('other endpoint (no pooled metric)')}</dd>
        {Object.entries(d.counts).map(([k, v]) => <div key={k} style={{ display: 'contents' }}><dt>{countLabel(k)}</dt><dd className="num">{v}</dd></div>)}
      </dl>
      {errors.length > 0 && (
        <Banner tone="danger" title={tx(errors.length > 1 ? '{n} blocking issues' : '{n} blocking issue', { n: errors.length })}>
          {tx('Fix the file and upload it again; this preview cannot be committed.')}
        </Banner>
      )}
      {warnings.length > 0 && <Banner tone="warn" title={tx(warnings.length > 1 ? '{n} warnings' : '{n} warning', { n: warnings.length })}>{tx('Committing requires acknowledging them.')}</Banner>}
      {d.issues.length > 0 && (
        <div className="ui-table__scroll" style={{ maxHeight: '20rem' }}>
          <table className="data">
            <caption className="visually-hidden">{tx('Validation issues by row')}</caption>
            <thead><tr><th scope="col" className="num">{tx('Row')}</th><th scope="col">{tx('Severity')}</th><th scope="col">{tx('Code')}</th><th scope="col">{tx('What to correct')}</th></tr></thead>
            <tbody>
              {d.issues.map((i, n) => (
                <tr key={`${i.row ?? 'file'}-${i.code}-${n}`}>
                  <td className="num">{i.row ?? tx('file')}</td>
                  <td>{tx(i.severity)}</td>
                  <td><code>{i.code}</code></td>
                  <td>{i.message}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <p className="muted">{tx(NOTE)} {tx('Missing values are kept as missing, never read as 0.')}</p>
    </section>
  );
}

/** ImportWizard (9.10, UC-09): file + metadata → staged preview → acknowledge warnings → commit an immutable revision. */
export function ImportPage() {
  useDocumentTitle(msg('Import data'));
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const qc = useQueryClient();
  const [project, setProject] = useState(params.get('project') ?? '');
  const [file, setFile] = useState<File | null>(null);
  const [meta, setMeta] = useState<ImportMetadata>({ name: '', assay: 'GPS', endpoint: 'delta_psi', units: 'PSI', source: '', reference_description: '', compatibility: 'zhang_gps_dpsi' });
  const [ack, setAck] = useState(false);
  const preview = useMutation({ mutationFn: () => workspace.previewImport(project, file!, meta), onSuccess: () => setAck(false) });
  const commit = useMutation({
    mutationFn: (d: Dataset) => workspace.commitDataset(d.dataset_id, ack),
    onSuccess: (d) => { void qc.invalidateQueries({ queryKey: ['datasets', d.project_id] }); navigate(`/datasets/${d.dataset_id}`); },
  });
  // plan-system 3.1: the same staged dataset can come from a file or from a MaveDB score set.
  const [urn, setUrn] = useState('');
  const mave = useMutation({ mutationFn: () => workspace.importMavedb(project, urn.trim()), onSuccess: () => setAck(false) });
  const set = (k: keyof ImportMetadata) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setMeta((m) => ({ ...m, [k]: e.target.value }));
  const required: (keyof ImportMetadata)[] = ['name', 'assay', 'endpoint', 'units', 'source', 'reference_description'];
  const ready = Boolean(project && file && required.every((k) => String(meta[k] ?? '').trim()));
  const d = preview.data ?? mave.data?.dataset;
  const report = mave.data?.mavedb;
  const hasWarnings = d?.issues.some((i) => i.severity === 'warning') ?? false;
  const text = (k: keyof ImportMetadata, label: string, hint?: string) => (
    <Field label={label} required={required.includes(k)} hint={hint}>
      {({ id, describedBy }) => <input id={id} className="ui-input" value={String(meta[k] ?? '')} onChange={set(k)} aria-describedby={describedBy} />}
    </Field>
  );
  return (
    <div className="stack">
      <div className="page-head">
        <div>
          <h1>{tx('Import experimental data')}</h1>
          <p>{tx(NOTE)}</p>
        </div>
      </div>
      <form className="panel" onSubmit={(e) => { e.preventDefault(); if (ready) preview.mutate(); }}>
        <ProjectPicker value={project} onChange={setProject} />
        <Field label={tx('CSV or TSV file')} required hint={tx('Up to 10 MiB / 100,000 rows. Columns: {cols}.', { cols: tx('{required}; optional {optional}', { required: REQUIRED_COLUMNS, optional: OPTIONAL_COLUMNS }) })}>
          {({ id, describedBy }) => <input id={id} type="file" accept=".csv,.tsv,text/csv,text/tab-separated-values" className="ui-input" aria-describedby={describedBy} onChange={(e) => setFile(e.target.files?.[0] ?? null)} />}
        </Field>
        {text('name', msg('Dataset name'), msg('A new file with the same name becomes a new revision.'))}
        <div className="grid-cards">
          {text('assay', msg('Assay'))}
          {text('assay_version', msg('Assay version'))}
          {text('endpoint', msg('Endpoint'))}
          {text('units', msg('Units'))}
        </div>
        {text('source', msg('Source or citation'))}
        {text('reference_description', msg('Reference description'), msg('For example the protein, tile or construct.'))}
        <Select label={tx('Comparability')} value={meta.compatibility} onChange={set('compatibility')}
          options={[{ value: 'zhang_gps_dpsi', label: msg('Same endpoint as the model (GPS ΔPSI, PSI units)') }, { value: 'other', label: msg('Other endpoint (shown in its own units, no pooled metric)') }]} />
        {text('rights_note', msg('Rights or provenance note'))}
        <Button type="submit" variant="primary" icon={FileUp} disabled={!ready} busy={preview.isPending}>{tx('Validate file')}</Button>
        {preview.isError && <ErrorBanner error={preview.error} />}
      </form>
      <form className="panel" data-testid="mavedb-form" onSubmit={(e) => { e.preventDefault(); if (project && urn.trim()) mave.mutate(); }}>
        <h2>{tx('Or read a MaveDB score set')}</h2>
        <p className="muted">
          {tx('The score set is mapped onto the tiles of the loaded reference protein and staged like any other import: the same validation, the same preview and the same explicit commit. A MaveDB score is the score of its own assay on its own scale, so it is stored as')}{' '}<strong>{tx('another endpoint')}</strong>{' '}{tx('— a comparison reports it separately and never pools it with the model\'s ΔPSI.')}
        </p>
        <p className="muted">
          {tx('Only the URN is ever sent. A score set already prepared on this computer is read from disk; reaching MaveDB over the network is off unless the operator turns it on.')}
        </p>
        <Field label={tx('Score-set URN')} hint={tx('For example urn:mavedb:00000013-a-1. A URL or a file path is not accepted.')}>
          {({ id, describedBy }) => (
            <input id={id} className="ui-input" value={urn} placeholder={tx('urn:mavedb:00000013-a-1')}
                   aria-describedby={describedBy} onChange={(e) => setUrn(e.target.value)} />
          )}
        </Field>
        <Button type="submit" icon={FileUp} disabled={!project || !urn.trim()} busy={mave.isPending}>
          {tx('Read score set')}
        </Button>
        {mave.isError && <ErrorBanner error={mave.error} />}
      </form>
      {report && (
        <div className="panel" data-testid="mavedb-report">
          <h2>{tx('What was read from')}{' '}{report.urn}</h2>
          <dl className="kv">
            <dt>{tx('Licence')}</dt><dd>{report.licence}</dd>
            <dt>{tx('Protein')}</dt><dd><code>{report.uniprot_acc}</code> ({report.reference_release})</dd>
            <dt>{tx('Read from')}</dt><dd>{report.source}</dd>
            <dt>{tx('Variants read')}</dt><dd className="num">{report.counts.variants_read}</dd>
            <dt>{tx('Mapped onto tiles')}</dt><dd className="num">{report.counts.mapped} → {report.counts.rows}{' '}{tx('rows')}</dd>
            {report.counts.reference_mismatch ? (
              <><dt>{tx('Not mapped: the reference disagrees')}</dt><dd className="num">{report.counts.reference_mismatch}</dd></>
            ) : null}
            {report.counts.outside_every_tile ? (
              <><dt>{tx('Not mapped: outside every full tile')}</dt><dd className="num">{report.counts.outside_every_tile}</dd></>
            ) : null}
            <dt>{tx('File hash')}</dt><dd className="mono">{report.scores_sha256?.slice(0, 16)}…</dd>
          </dl>
          <p className="muted">{report.note}</p>
        </div>
      )}
      {d && (
        <>
          <ValidationReport d={d} />
          {d.committable && (
            <div className="panel stack">
              {hasWarnings && <label><input type="checkbox" checked={ack} onChange={(e) => setAck(e.target.checked)} />{' '}{tx('I have read the warnings and want to commit anyway')}</label>}
              <p>{tx('Committing stores revision {n} in the project. It cannot be edited afterwards; a corrected file becomes a new revision.', { n: d.revision })}</p>
              <Button variant="primary" icon={CheckCircle2} disabled={hasWarnings && !ack} busy={commit.isPending} onClick={() => commit.mutate(d)}>{tx('Commit dataset')}</Button>
              {commit.isError && <ErrorBanner error={commit.error} />}
            </div>
          )}
        </>
      )}
    </div>
  );
}

/** DatasetList entry / deletion (9.11, UC-09, UC-10). */
export function DatasetPage() {
  const { id = '' } = useParams();
  const navigate = useNavigate();
  const qc = useQueryClient();
  const q = useQuery({ queryKey: ['dataset', id], queryFn: ({ signal }) => workspace.getDataset(id, signal), retry: false });
  useDocumentTitle(msg('Dataset'));
  if (q.isPending) return <Skeleton lines={5} label={tx('Loading dataset')} />;
  if (q.isError) return (<><h1>{tx('Dataset')}</h1><ErrorBanner error={q.error} onRetry={() => void q.refetch()} /></>);
  const d = q.data;
  return (
    <div className="stack">
      <nav aria-label={tx('Breadcrumb')} className="muted"><Link to="/projects">{tx('Projects')}</Link> / <Link to={`/projects/${d.project_id}?tab=datasets`}><ProjectName id={d.project_id} /></Link>{' '}{tx('/ Dataset')}</nav>
      <div className="page-head">
        <div>
          <h1>{d.metadata.name}</h1>
          <p>{tx('Uploaded')}{' '}{fmtDateTime(d.created_at)}{d.committed_at ? ` ${tx('· committed {date}', { date: fmtDateTime(d.committed_at) })}` : ''}</p>
        </div>
        <DeleteConfirmation what={tx('dataset “{name}” revision {rev}', { name: d.metadata.name, rev: d.revision })} remove={(confirm) => workspace.deleteDataset(d.dataset_id, confirm)}
          onDeleted={() => { void qc.invalidateQueries({ queryKey: ['datasets', d.project_id] }); navigate(`/projects/${d.project_id}?tab=datasets`); }} />
      </div>
      {d.state === 'staged' && <Banner tone="warn" title={tx('Staged, not committed')}>{tx('This preview is not part of the project yet and expires if it is not committed. Open the import page to commit a validated file.')}</Banner>}
      {d.state === 'expired' && <Banner tone="info" title={tx('Preview expired')}>{tx('Upload the file again to continue.')}</Banner>}
      <dl className="kv panel">
        <dt>{tx('Assay')}</dt><dd>{d.metadata.assay}{d.metadata.assay_version ? ` (${d.metadata.assay_version})` : ''}</dd>
        <dt>{tx('Source')}</dt><dd>{d.metadata.source}</dd>
        <dt>{tx('Reference')}</dt><dd>{d.metadata.reference_description}</dd>
        {d.metadata.rights_note && <><dt>{tx('Rights')}</dt><dd>{d.metadata.rights_note}</dd></>}
      </dl>
      <ValidationReport d={d} />
    </div>
  );
}
