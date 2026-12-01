import { AMINO_ACIDS } from '../api/types';
import type { Cell, TileInfo } from '../api/types';
import { fmtProb, fmtScore } from '../lib/format';
import { SPREAD_LABEL } from '../lib/spread';
import type { ScaleMode } from './ScaleToggle';
import { cellKey } from './Heatmap';
import { prettyEvent } from '../lib/labels';
import { tx } from '../i18n';

/** The heatmap as a plain accessible table (ui-design §6 "table view"; default on narrow screens). */
export function MatrixTable({ cells, tile, mode, eventDefinition: rawEvent }: { cells: Cell[]; tile: TileInfo; mode: ScaleMode; eventDefinition: string }) {
  const eventDefinition = prettyEvent(rawEvent);
  const by = new Map(cells.map((c) => [cellKey(c.position, c.mut_aa), c]));
  return (
    <div className="table-wrap" tabIndex={0} role="region" aria-label={tx('Effect matrix as a table, scrollable')}>
      <table className="data" data-testid="matrix-table">
        <caption className="visually-hidden">
          {mode === 'prob' ? `${tx('Probability')} ${eventDefinition}` : mode === 'spread' ? `${tx('Seed spread')}. ${tx(SPREAD_LABEL)}` : tx('Raw score')}{' '}{tx('for each substitution. Rows are positions, columns are the substituted amino acids.')}
        </caption>
        <thead>
          <tr>
            <th scope="col">{tx('Position')}</th>
            {AMINO_ACIDS.split('').map((a) => (
              <th key={a} scope="col" className="num">{a}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {tile.sequence.split('').map((wt, i) => (
            <tr key={i}>
              <th scope="row">{i + 1} {wt}</th>
              {AMINO_ACIDS.split('').map((a) => {
                const c = by.get(cellKey(i + 1, a));
                return (
                  <td key={a} className="num">
                    {a === wt || !c ? 'wt' : mode === 'prob' ? fmtProb(c.p_dpsi_ge_1_calibrated) : mode === 'spread' ? fmtScore(c.score_seed_sd ?? 0) : fmtScore(c.score_dpsi_raw)}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
