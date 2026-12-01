import { useMemo } from 'react';
import type { Cell } from '../api/types';
import { fmtProb, fmtScore } from '../lib/format';
import { prettyEvent } from '../lib/labels';
import { cellKey } from './Heatmap';
import { useT } from '../i18n';

interface Props {
  cells: Cell[];
  eventDefinition: string;
  pinned: string[];
  onTogglePin: (cellKey: string) => void;
  /** Selecting a pinned substitution brings its cell on the matrix into view (29 Nov 2026). */
  onSelect: (c: Cell) => void;
}

/**
 * The shortlist of this analysis (plan-system 5.2, 7.4b), in its own panel above the top-k list since 29 Nov 2026:
 * it used to sit inside the ranking section, between its heading and its filters. Pins are set from the ranking
 * table or the cell details; this panel only reads them back and lets the reader go to or drop one.
 */
export function PinnedPanel({ cells, eventDefinition: rawEvent, pinned, onTogglePin, onSelect }: Props) {
  const eventDefinition = prettyEvent(rawEvent);
  const t = useT();
  const byKey = useMemo(() => new Map(cells.map((c) => [cellKey(c.position, c.mut_aa), c])), [cells]);
  const pinnedCells = pinned.map((k) => byKey.get(k)).filter(Boolean) as Cell[];
  return (
    <section className="panel" aria-labelledby="pinned-h" data-testid="pinned-panel">
      {pinnedCells.length === 0 ? (
        <>
          <h2 id="pinned-h" className="panel__title">{t('Pinned')}</h2>
          <p className="muted" style={{ margin: 0 }}>{t('No pinned substitutions. Use ☆ in the ranking or the cell details.')}</p>
        </>
      ) : (
        <div data-testid="pinned-list">
          <h2 id="pinned-h" className="panel__title">{t('Pinned ({n})', { n: pinnedCells.length })}</h2>
          <table className="data data--dense">
            <caption className="visually-hidden">{t('Pinned substitutions. The probability column is {event}.', { event: eventDefinition })}</caption>
            <thead>
              <tr>
                <th scope="col">{t('Substitution')}</th>
                <th scope="col" className="num">{eventDefinition}</th>
                <th scope="col" className="num">{t('Raw')}</th>
                <th scope="col" className="num">{t('Rank')}</th>
                <th scope="col"><span className="visually-hidden">{t('Remove')}</span></th>
              </tr>
            </thead>
            <tbody>
              {pinnedCells.map((c) => {
                const key = cellKey(c.position, c.mut_aa);
                const name = `${c.wt_aa}${c.position}${c.mut_aa}`;
                return (
                  <tr key={key}>
                    <th scope="row">
                      <button type="button" className="link mono" onClick={() => onSelect(c)} aria-label={t('Show {name} on the matrix', { name })}>{name}</button>
                    </th>
                    <td className="num">{fmtProb(c.p_dpsi_ge_1_calibrated)}</td>
                    <td className="num">{fmtScore(c.score_dpsi_raw)}</td>
                    <td className="num">{c.rank_in_tile}</td>
                    <td>
                      <button type="button" className="link" onClick={() => onTogglePin(key)} aria-label={t('Unpin {name}', { name })}>{t('Unpin')}</button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
