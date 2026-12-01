import { useState } from 'react';
import type { Cell } from '../api/types';
import { fmtProb, fmtScore } from '../lib/format';
import { prettyEvent } from '../lib/labels';
import { Explain } from './Explain';
import { useT } from '../i18n';

/**
 * Top-k prioritisation of one tile (plan.md 2.11). The evidence label comes before any number in the DOM: the ranking
 * is a retrospective development benchmark within this tile, not a validated or cross-tile prioritisation.
 *
 * 29 Nov 2026: a small table with one column header instead of a list that repeated "P(ΔPSI ≥ 1) =" on every line,
 * and each substitution is a button that brings its cell on the matrix into view.
 */
export function PriorityPanel({ cells, eventDefinition: rawEvent, onSelect }: { cells: Cell[]; eventDefinition: string; onSelect?: (c: Cell) => void }) {
  const eventDefinition = prettyEvent(rawEvent);
  const t = useT();
  const [k, setK] = useState(10);
  const top = [...cells].sort((a, b) => a.rank_in_tile - b.rank_in_tile).slice(0, k);
  return (
    <section className="panel" aria-labelledby="priority-h" data-testid="priority-panel">
      <div className="panel__head">
        <h2 id="priority-h" className="panel__title">{t('Top {k} substitutions to test first', { k })}</h2>
        <label>
          {t('Show')}{' '}
          <select value={k} onChange={(e) => setK(Number(e.target.value))} aria-label={t('Number of substitutions')}>
            {[5, 10, 20].map((n) => <option key={n} value={n}>{n}</option>)}
          </select>
        </label>
      </div>
      {/* 10.6: the limit itself stays in the open (plan 2.6 wants it before the list); only the elaboration folds. */}
      <p className="ui-banner ui-banner--warn" data-testid="priority-label" style={{ margin: '0 0 var(--space-3)' }}>
        <Explain testId="priority-explain" label={t('Not a validated prioritisation')}>
          {t('Retrospective, development benchmark: ranked within this tile by {event}. Not a validated prioritisation and not comparable across tiles or proteins.', { event: eventDefinition })}
        </Explain>
      </p>
      <table className="data data--dense" data-testid="priority-table">
        <caption className="visually-hidden">{t('Top {k} substitutions of this tile by rank. The probability column is {event}.', { k, event: eventDefinition })}</caption>
        <thead>
          <tr>
            <th scope="col" className="num">#</th>
            <th scope="col">{t('Substitution')}</th>
            <th scope="col" className="num">{eventDefinition}</th>
            <th scope="col" className="num">{t('Raw')}</th>
          </tr>
        </thead>
        <tbody>
          {top.map((c) => {
            const name = `${c.wt_aa}${c.position}${c.mut_aa}`;
            return (
              <tr key={`${c.position}${c.mut_aa}`}>
                <td className="num">{c.rank_in_tile}</td>
                <th scope="row">
                  {onSelect
                    ? <button type="button" className="link mono" onClick={() => onSelect(c)} aria-label={t('Show {name} on the matrix', { name })}>{name}</button>
                    : <span className="mono">{name}</span>}
                </th>
                <td className="num">{fmtProb(c.p_dpsi_ge_1_calibrated)}</td>
                <td className="num">{fmtScore(c.score_dpsi_raw)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </section>
  );
}
