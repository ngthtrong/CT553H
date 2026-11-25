import { useQuery } from '@tanstack/react-query';
import { api } from '../api/client';
import type { ClinvarSnapshot } from '../api/types';
import { fmtDateTime } from '../lib/format';
import { ErrorBanner } from './ErrorBanner';
import { Banner } from './ui';

function Row({ s, label }: { s: ClinvarSnapshot; label: string }) {
  return (
    <>
      <dt>{label}</dt>
      <dd>
        file dated <strong>{s.clinvar_file_date}</strong> · {s.variant_count.toLocaleString()} variants ·
        {' '}scope <code>{s.scope}</code> · loaded {fmtDateTime(s.loaded_at)}
      </dd>
    </>
  );
}

/**
 * plan-system 3.2: which ClinVar file this instance answers from, and what a newly loaded one would change.
 *
 * Read only. A loaded file becomes the one in use through the ETL, never from here, because that decides what every
 * later analysis is annotated with — and the panel says so, together with the rule that a saved analysis keeps the
 * overlay stored with it.
 */
export function ClinvarSnapshotPanel() {
  const q = useQuery({
    queryKey: ['clinvar-snapshots'],
    queryFn: ({ signal }) => api.clinvarSnapshots(signal),
    retry: false,
    staleTime: 300_000,
  });

  if (q.isPending) return <p role="status" aria-live="polite">Loading the ClinVar versions…</p>;
  if (q.isError) return <ErrorBanner error={q.error} onRetry={() => void q.refetch()} />;

  const { active, available } = q.data;
  if (!active && available.length === 0) return <p className="muted">No ClinVar file is loaded in this instance.</p>;

  return (
    <div data-testid="clinvar-snapshots">
      <dl className="kv">
        {active && <Row s={active} label="In use" />}
        {available.map((s) => <Row key={s.snapshot_id} s={s} label="Loaded, not in use" />)}
      </dl>

      {available.length === 0 ? (
        <p className="muted">No newer file has been loaded beside it.</p>
      ) : (
        available.map((s) => {
          const d = s.difference_from_active;
          if (!d) return null;
          const sameScope = active && s.scope === active.scope;
          return (
            <div key={s.snapshot_id} data-testid="clinvar-difference">
              <Banner tone="info" title={`What the file of ${s.clinvar_file_date} would change`}>
                Counted over the variants both files hold, in the tile region they were loaded for:{' '}
                <strong>{d.counts.added.toLocaleString()}</strong> added,{' '}
                <strong>{d.counts.removed.toLocaleString()}</strong> removed,{' '}
                <strong>{d.counts.reclassified.toLocaleString()}</strong> reclassified,{' '}
                {d.counts.unchanged.toLocaleString()} unchanged.
                {!sameScope && (
                  <> The two files were loaded with <strong>different scopes</strong>, so part of this difference is a
                  difference of what was loaded, not of what ClinVar says.</>
                )}
              </Banner>
              {d.reclassified && d.reclassified.length > 0 && (
                <div className="table-wrap" tabIndex={0} role="region" aria-label="Reclassified variants, scrollable">
                  <table className="data data--dense" data-testid="clinvar-reclassified">
                    <caption className="muted">
                      Reclassified variants{d.truncated?.reclassified ? ` (first ${d.reclassified.length} of ${d.reclassified.length + d.truncated.reclassified})` : ''}
                    </caption>
                    <thead>
                      <tr>
                        <th scope="col">Variant</th><th scope="col">Protein</th>
                        <th scope="col">In use</th><th scope="col">In the loaded file</th>
                      </tr>
                    </thead>
                    <tbody>
                      {d.reclassified.map((v) => (
                        <tr key={v.variation_id}>
                          <td className="mono">{v.variation_id}</td>
                          <td className="mono">{v.uniprot_acc} {v.ref_aa}{v.protein_pos}{v.alt_aa}</td>
                          <td>{v.clinsig_before ?? '—'}</td>
                          <td>{v.clinsig}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          );
        })
      )}

      <p className="muted">{q.data.note}</p>
    </div>
  );
}
