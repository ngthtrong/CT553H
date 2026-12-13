import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQuery } from '@tanstack/react-query';
import { Play } from 'lucide-react';
import { api, workspace } from '../api/client';
import type { JobRequest, ProteinSummary } from '../api/types';
import { MAX_PEPTIDES, MAX_PROTEIN, MAX_PROTEINS, coverage, parseBatch, parseProteins } from '../lib/batch';
import { resolveModel, useModels } from '../lib/models';
import { ErrorBanner } from './ErrorBanner';
import { useSlowModelConfirm } from './ModelSelect';
import { ProteinSearch } from './ProteinSearch';
import { Term } from './Term';
import { Banner, Button, Field } from './ui';
import { ProjectPicker } from './workspace';
import { msg, tx } from '../i18n';

const PERSISTED = msg('Job inputs and results are stored in the chosen project on this computer until you delete them.');

function useSubmit(projectId: string, modelId: string | undefined) {
  const navigate = useNavigate();
  const models = useModels();
  const slow = useSlowModelConfirm(resolveModel(models.data?.items, modelId));
  const m = useMutation({
    mutationFn: (body: JobRequest) => workspace.submitJob(projectId, modelId ? { ...body, model_id: modelId } : body),
    onSuccess: (job) => navigate(`/jobs/${job.job_id}`),
  });
  /** Submits after the slow-model confirmation when the estimate for `tiles` is long (plan-system 1.1). */
  const submit = (body: JobRequest, tiles: number) => slow.run(tiles, () => m.mutate(body));
  return { ...m, submit, dialog: slow.dialog };
}

/** BatchInput, peptide mode (FR-24): pasted records or multi-record FASTA → stable ids, preview before submit. */
export function PeptideBatchForm({ initialProject, modelId }: { initialProject: string; modelId?: string }) {
  const [project, setProject] = useState(initialProject);
  const [text, setText] = useState('');
  const [override, setOverride] = useState(false);
  const preview = parseBatch(text);
  const submit = useSubmit(project, modelId);
  const canSubmit = Boolean(project) && !preview.blocking && text.trim().length > 0;
  return (
    <form
      className="stack"
      onSubmit={(e) => {
        e.preventDefault();
        if (canSubmit) submit.submit({ mode: 'peptides', override_domain: override, peptides: preview.entries.map(({ input_id, sequence }) => ({ input_id, sequence })) }, preview.valid);
      }}
    >
      <ProjectPicker value={project} onChange={setProject} />
      <Field label={tx('Peptides')} hint={tx('Up to {max} records: FASTA (">id" lines), "id,SEQUENCE" lines, or one 28-residue sequence per line.', { max: MAX_PEPTIDES })}>
        {({ id, describedBy }) => (
          <textarea id={id} className="ui-textarea" value={text} onChange={(e) => setText(e.target.value)} aria-describedby={describedBy} spellCheck={false} autoComplete="off" translate="no" />
        )}
      </Field>
      {text.trim() && (
        <section className="panel" aria-labelledby="batch-preview-h" data-testid="batch-preview">
          <h2 id="batch-preview-h" style={{ marginTop: 0, fontSize: 'var(--text-lg)' }}>{tx('Before you submit')}</h2>
          <dl className="kv">
            <dt>{tx('Records')}</dt><dd className="num">{preview.entries.length}{' '}{tx('of at most')}{' '}{MAX_PEPTIDES}</dd>
            <dt>{tx('Valid')}</dt><dd className="num">{preview.valid}</dd>
            <dt>{tx('Invalid (listed as refused)')}</dt><dd className="num">{preview.invalid}</dd>
            <dt>{tx('Repeated sequences')}</dt><dd className="num">{preview.duplicateSequences}{' '}{tx('(each keeps its own id)')}</dd>
            <dt>{tx('Work')}</dt><dd>{preview.valid}{' '}{tx('tiles × 532 substitutions')}</dd>
          </dl>
          {preview.invalid > 0 && (
            <details>
              <summary>{tx('Show the')}{' '}{preview.invalid}{' '}{tx('invalid entries')}</summary>
              <ul>{preview.entries.filter((e) => e.problem).map((e) => <li key={e.input_id}><span className="mono">{e.input_id}</span>: {e.problem}</li>)}</ul>
            </details>
          )}
          {preview.blocking && <Banner tone="danger" title={tx('Cannot submit')}>{preview.blocking}</Banner>}
          <Banner tone="warn" title={tx('Domain')}>{tx('Each peptide gets its domain status from the')}{' '}<Term id="domain">{tx('domain gate')}</Term>{tx('; out-of-domain peptides are refused unless you allow them below. Borderline peptides are scored with a warning.')}</Banner>
        </section>
      )}
      <label><input type="checkbox" checked={override} onChange={(e) => setOverride(e.target.checked)} />{' '}{tx('Score out-of-domain peptides anyway (recorded in the job)')}</label>
      <p className="muted">{tx(PERSISTED)}</p>
      <div className="row">
        <Button type="submit" variant="primary" icon={Play} disabled={!canSubmit} busy={submit.isPending}>{tx('Submit batch job')}</Button>
        {!project && <span className="muted">{tx('Choose a project first.')}</span>}
      </div>
      {submit.isError && <ErrorBanner error={submit.error} />}
      {submit.dialog}
    </form>
  );
}

/** Whole-protein mode (FR-25; several proteins since plan-system 3.3): accessions or FASTA records → full windows. */
export function WholeProteinForm({ initialProject, modelId }: { initialProject: string; modelId?: string }) {
  const [project, setProject] = useState(initialProject);
  const [source, setSource] = useState<'accession' | 'fasta'>('accession');
  const [selected, setSelected] = useState<ProteinSummary[]>([]);
  const [fasta, setFasta] = useState('');
  const [override, setOverride] = useState(false);
  const submit = useSubmit(project, modelId);
  const single = source === 'accession' && selected.length === 1 ? selected[0]! : null;
  const tiles = useQuery({
    queryKey: ['tiles', single?.uniprot_id],
    queryFn: ({ signal }) => api.listTiles(single!.uniprot_id, signal),
    enabled: single !== null,
    retry: false,
  });
  const typed = parseProteins(fasta);
  const rows = source === 'accession'
    ? selected.map((p) => ({ input_id: p.uniprot_id, label: `${p.uniprot_id} ${p.gene_symbol ?? ''}`.trim(), length: p.length, ...coverage(p.length), problem: p.length < 28 ? tx('shorter than one tile') : null as string | null }))
    : typed.records.map((r) => ({ input_id: r.input_id, label: r.input_id, length: r.length, tiles: r.tiles, uncovered: r.uncovered, problem: r.blocking }));
  const totalLength = rows.reduce((s2, r) => s2 + r.length, 0);
  const totalTiles = rows.reduce((s2, r) => s2 + (r.problem ? 0 : r.tiles), 0);
  const outOfDomain = tiles.data?.tiles.filter((t) => t.domain_status.endsWith('out_of_domain')).length ?? 0;
  const borderline = tiles.data?.tiles.filter((t) => t.domain_status.endsWith('borderline')).length ?? 0;
  const blocking = source === 'accession'
    ? (selected.length === 0 ? tx('Choose a protein.') : totalLength > MAX_PROTEIN ? tx('At most {max} residues in total; these have {n}.', { max: MAX_PROTEIN, n: totalLength }) : totalTiles === 0 ? tx('Shorter than one tile.') : null)
    : typed.blocking;
  const canSubmit = Boolean(project) && !blocking;

  function body(): JobRequest {
    const list = source === 'accession'
      ? selected.map((p) => ({ uniprot_id: p.uniprot_id }))
      : typed.records.map((r) => ({ input_id: r.input_id, sequence: r.sequence }));
    return list.length === 1
      ? { mode: 'protein', override_domain: override, protein: list[0]! }
      : { mode: 'protein', override_domain: override, proteins: list };
  }

  return (
    <form className="stack" onSubmit={(e) => { e.preventDefault(); if (canSubmit) submit.submit(body(), totalTiles); }}>
      <ProjectPicker value={project} onChange={setProject} />
      <fieldset className="panel">
        <legend>{tx('Proteins')}</legend>
        <div className="row">
          <label><input type="radio" name="protein-source" checked={source === 'accession'} onChange={() => setSource('accession')} />{' '}{tx('Loaded human proteins (UniProt)')}</label>
          <label><input type="radio" name="protein-source" checked={source === 'fasta'} onChange={() => setSource('fasta')} />{' '}{tx('FASTA records')}</label>
        </div>
        {source === 'accession' ? (
          <>
            <ProteinSearch onSelect={(p) => setSelected((cur) => (cur.some((x) => x.uniprot_id === p.uniprot_id) || cur.length >= MAX_PROTEINS ? cur : [...cur, p]))} />
            {selected.length > 0 && (
              <ul className="chips" aria-label={tx('Selected proteins')} data-testid="selected-proteins">
                {selected.map((p) => (
                  <li key={p.uniprot_id}>
                    <strong>{p.uniprot_id}</strong> {p.gene_symbol ?? ''} · {p.length}{' '}{tx('residues')}{' '}
                    <button type="button" className="link" onClick={() => setSelected((cur) => cur.filter((x) => x.uniprot_id !== p.uniprot_id))} aria-label={tx('Remove {name}', { name: p.uniprot_id })}>{tx('Remove')}</button>
                  </li>
                ))}
              </ul>
            )}
            <p className="muted">{tx('Search again to add more proteins (up to {max}).', { max: MAX_PROTEINS })}</p>
          </>
        ) : (
          <Field label={tx('FASTA records')} hint={tx('One or more records (">name" lines), up to {max}. Typed records are not given a UniProt accession; ClinVar is not looked up for them.', { max: MAX_PROTEINS })}>
            {({ id, describedBy }) => <textarea id={id} className="ui-textarea" value={fasta} onChange={(e) => setFasta(e.target.value)} aria-describedby={describedBy} spellCheck={false} translate="no" />}
          </Field>
        )}
      </fieldset>
      {rows.length > 0 && (
        <section className="panel" aria-labelledby="protein-preview-h" data-testid="protein-preview">
          <h2 id="protein-preview-h" style={{ marginTop: 0, fontSize: 'var(--text-lg)' }}>{tx('Before you submit')}</h2>
          {rows.length === 1 ? (
            <dl className="kv">
              <dt>{tx('Length')}</dt><dd className="num">{tx('{n} residues (limit {max})', { n: rows[0]!.length, max: MAX_PROTEIN })}</dd>
              <dt>{tx('Full windows')}</dt><dd className="num">{rows[0]!.tiles}{' '}{tx('tiles of 28 residues, step 23')}</dd>
              <dt>{tx('Not covered')}</dt><dd>{rows[0]!.uncovered.length ? rows[0]!.uncovered.map((u) => tx('residues {start}–{end}', { start: u.start, end: u.end })).join(', ') : tx('none')}</dd>
              {source === 'fasta' && <><dt>{tx('Unscorable windows')}</dt><dd>{typed.records[0]?.unscorable.length ? tx('tiles {list} (non-standard residue)', { list: typed.records[0].unscorable.join(', ') }) : tx('none')}</dd></>}
              {tiles.data && <><dt>{tx('Domain gate')}</dt><dd>{outOfDomain}{' '}{tx('out of domain,')}{' '}{borderline}{' '}{tx('borderline')}</dd></>}
              <dt>{tx('Work')}</dt><dd>{rows[0]!.tiles}{' '}{tx('tiles × 532 substitutions')}</dd>
            </dl>
          ) : (
            <>
              <div className="ui-table__scroll"><table className="data" data-testid="proteins-preview-table">
                <caption className="visually-hidden">{tx('Proteins of the job')}</caption>
                <thead><tr><th scope="col">{tx('Protein')}</th><th scope="col" className="num">{tx('Residues')}</th><th scope="col" className="num">{tx('Windows')}</th><th scope="col">{tx('Not covered')}</th><th scope="col">{tx('Problem')}</th></tr></thead>
                <tbody>{rows.map((r) => (
                  <tr key={r.input_id}><th scope="row">{r.label}</th><td className="num">{r.length}</td><td className="num">{r.tiles}</td>
                    <td>{r.uncovered.length ? r.uncovered.map((u) => `${u.start}–${u.end}`).join(', ') : tx('none')}</td>
                    <td>{r.problem ?? '—'}</td></tr>
                ))}</tbody>
              </table></div>
              <p>{tx('Total')}{' '}{totalLength}{' '}{tx('residues of at most')}{' '}{MAX_PROTEIN}; {totalTiles}{' '}{tx('windows × 532 substitutions. A protein with a problem is listed as refused in the job; the others are scored.')}</p>
            </>
          )}
          <p className="muted">{tx('Each window is scored on its own; overlapping positions keep their tile context and are never averaged. Ranks are per tile.')}</p>
          {blocking && <Banner tone="danger" title={tx('Cannot submit')}>{blocking}</Banner>}
        </section>
      )}
      <label><input type="checkbox" checked={override} onChange={(e) => setOverride(e.target.checked)} />{' '}{tx('Score out-of-domain tiles anyway (recorded in the job)')}</label>
      <p className="muted">{tx(PERSISTED)}</p>
      <div className="row">
        <Button type="submit" variant="primary" icon={Play} disabled={!canSubmit} busy={submit.isPending}>{tx('Submit protein job')}</Button>
        {!project && <span className="muted">{tx('Choose a project first.')}</span>}
      </div>
      {submit.isError && <ErrorBanner error={submit.error} />}
      {submit.dialog}
    </form>
  );
}
