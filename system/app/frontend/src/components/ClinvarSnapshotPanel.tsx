import { useQuery } from '@tanstack/react-query';
import { api } from '../api/client';
import type { ClinvarSnapshot } from '../api/types';
import { fmtDateTime } from '../lib/format';
import { ErrorBanner } from './ErrorBanner';
import { Banner } from './ui';
import { tx } from '../i18n';
import { serverText } from '../lib/serverText';

function Row({ s, label }: { s: ClinvarSnapshot; label: string }) {
  return (
    <>
      <dt>{label}</dt>
      <dd>
        {tx('file dated')}{' '}<strong>{s.clinvar_file_date}</strong> · {s.variant_count.toLocaleString()}{' '}{tx('variants ·')}
        {' '}{tx('scope')}{' '}<code>{s.scope}</code>{' '}{tx('· loaded')}{' '}{fmtDateTime(s.loaded_at)}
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

  if (q.isPending) return <p role="status" aria-live="polite">{tx('Loading the ClinVar versions…')}</p>;
  if (q.isError) return <ErrorBanner error={q.error} onRetry={() => void q.refetch()} />;

  const { active, available } = q.data;
  if (!active && available.length === 0) return <p className="muted">{tx('No ClinVar file is loaded in this instance.')}</p>;

  return (
    <div data-testid="clinvar-snapshots">
      <dl className="kv">
        {active && <Row s={active} label={tx('In use')} />}
        {available.map((s) => <Row key={s.snapshot_id} s={s} label={tx('Loaded, not in use')} />)}
      </dl>

      {available.length === 0 ? (
        <p className="muted">{tx('No newer file has been loaded beside it.')}</p>
      ) : (
        available.map((s) => {
          const d = s.difference_from_active;
          if (!d) return null;
          const sameScope = active && s.scope === active.scope;
          return (
            <div key={s.snapshot_id} data-testid="clinvar-difference">
              <Banner tone="info" title={tx('What the file of {date} would change', { date: s.clinvar_file_date })}>
                {tx('Counted over the variants both files hold, in the tile region they were loaded for:')}{' '}
                <strong>{d.counts.added.toLocaleString()}</strong>{' '}{tx('added,')}{' '}
                <strong>{d.counts.removed.toLocaleString()}</strong>{' '}{tx('removed,')}{' '}
                <strong>{d.counts.reclassified.toLocaleString()}</strong>{' '}{tx('reclassified,')}{' '}
                {d.counts.unchanged.toLocaleString()}{' '}{tx('unchanged.')}
                {!sameScope && (
                  <>{' '}{tx('The two files were loaded with')}{' '}<strong>{tx('different scopes')}</strong>{tx(', so part of this difference is a difference of what was loaded, not of what ClinVar says.')}</>
                )}
              </Banner>
              {d.reclassified && d.reclassified.length > 0 && (
                <div className="table-wrap" tabIndex={0} role="region" aria-label={tx('Reclassified variants, scrollable')}>
                  <table className="data data--dense" data-testid="clinvar-reclassified">
                    <caption className="muted">
                      {tx('Reclassified variants')}{d.truncated?.reclassified ? ` ${tx('(first {n} of {total})', { n: d.reclassified.length, total: d.reclassified.length + d.truncated.reclassified })}` : ''}
                    </caption>
                    <thead>
                      <tr>
                        <th scope="col">{tx('Variant')}</th><th scope="col">{tx('Protein')}</th>
                        <th scope="col">{tx('In use')}</th><th scope="col">{tx('In the loaded file')}</th>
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

      <p className="muted">{serverText(q.data.note ?? '')}</p>
    </div>
  );
}
