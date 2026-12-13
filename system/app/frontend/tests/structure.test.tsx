/**
 * VIZ-05, VIZ-06 in the interface: the predicted structure (plan-system 2.5).
 *
 * Two things have to hold and nothing else here is worth asserting:
 *
 * * **VIZ-05, the colours are the matrix's numbers.** A structure coloured by anything other than the footprint
 *   this application computed would be a picture that disagrees with the table beside it. `residueColors` is
 *   therefore asserted against the same cells the matrix is given, in protein coordinates.
 * * **VIZ-06, nothing is requested until the reader asks.** The viewer is the one place in this application that
 *   could reach outside it, so the test proves no request is made before the section is opened.
 *
 * Rendering itself is 3Dmol's business and needs WebGL, which jsdom has not got; the browser case covers that.
 */
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { residueColors, plddtColor, structureScale } from '../src/components/StructureViewer';
import { probabilityColor, rawScoreColor, spreadColor } from '../src/lib/colors';
import { footprint } from '../src/lib/footprint';
import type { Cell, TileInfo } from '../src/api/types';
import { renderApp } from './utils';

const SEQ = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV';
const AMINO = 'ACDEFGHIKLMNPQRSTVWY';

/** 532 cells with a value that varies by position, so a colour tied to the wrong residue is visible. */
function cells(): Cell[] {
  const out: Cell[] = [];
  let rank = 1;
  for (let position = 1; position <= 28; position += 1) {
    for (const mut_aa of AMINO) {
      if (mut_aa === SEQ.charAt(position - 1)) continue;
      out.push({
        position,
        mut_aa,
        score_dpsi_raw: position / 28 - 0.5,
        p_dpsi_ge_1_calibrated: position / 28,
        rank_in_tile: rank,
        top10pct_in_tile: rank <= 53,
      } as Cell);
      rank += 1;
    }
  }
  return out;
}

const TILE: TileInfo = { uniprot_id: 'A6NMZ7', tile_index: 28, start_pos: 622, end_pos: 649, sequence: SEQ };

describe('VIZ-05 the model is coloured by the footprint of this tile', () => {
  it('each residue of the tile takes the colour of its own footprint value, in protein coordinates', () => {
    const cs = cells();
    const colors = residueColors(cs, TILE, 'prob');
    const rows = footprint(cs, SEQ, 'prob');
    expect(colors.size).toBe(28);
    for (const r of rows) {
      // position 1 of the tile is residue 622 of the protein: an off-by-one here would colour the wrong residue
      expect(colors.get(621 + r.position)).toBe(probabilityColor(r.mean));
    }
    expect(colors.has(621)).toBe(false);
    expect(colors.has(650)).toBe(false);
  });

  it('the raw-score view uses the diverging scale of the matrix, with the same limit', () => {
    const cs = cells();
    const colors = residueColors(cs, TILE, 'raw');
    const rows = footprint(cs, SEQ, 'raw');
    const limit = Math.max(0, ...cs.map((c) => Math.abs(c.score_dpsi_raw)));
    for (const r of rows) expect(colors.get(621 + r.position)).toBe(rawScoreColor(r.mean, limit));
  });

  it('the seed-spread view uses the monochrome spread ramp, never the raw-score PuOr scale', () => {
    // 10 Dec 2026: spread used to be painted with rawScoreColor, so a spread read as a signed score.
    const cs = cells().map((c, i) => ({ ...c, score_seed_sd: (i % 7) * 0.05 }));
    const colors = residueColors(cs, TILE, 'spread');
    const rows = footprint(cs, SEQ, 'spread');
    const limit = Math.max(...cs.map((c) => c.score_seed_sd ?? 0));
    for (const r of rows) expect(colors.get(621 + r.position)).toBe(spreadColor(r.mean, limit));
    expect(structureScale(cs, 'spread').ticks).toEqual([0, limit / 2, limit]);
  });

  it('the legend prints the same limit the residues are coloured with', () => {
    const cs = cells();
    const limit = Math.max(0, ...cs.map((c) => Math.abs(c.score_dpsi_raw)));
    expect(structureScale(cs, 'raw').ticks).toEqual([-limit, 0, limit]);
    expect(structureScale(cs, 'prob').ticks).toEqual([0, 0.5, 1]);
  });

  it('a tile with no coordinates colours nothing rather than guessing', () => {
    expect(residueColors(cells(), { ...TILE, start_pos: undefined }, 'prob').size).toBe(0);
  });

  it('the pLDDT bands follow AlphaFold’s own thresholds', () => {
    expect(plddtColor(95)).toBe(plddtColor(90));
    expect(plddtColor(89)).not.toBe(plddtColor(90));
    expect(plddtColor(69)).not.toBe(plddtColor(70));
    expect(plddtColor(10)).toBe(plddtColor(0));
  });
});

describe('VIZ-06 nothing is requested until the viewer is opened', () => {
  it('no structure request is made while the result page loads', async () => {
    const spy = vi.spyOn(globalThis, 'fetch');
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await screen.findByTestId('structure-toggle');
    const urls = () => spy.mock.calls.map((c) => String(c[0]));
    expect(urls().some((u) => u.includes('/structure'))).toBe(false);

    await userEvent.setup().click(screen.getByTestId('structure-toggle'));
    await waitFor(() => expect(urls().some((u) => u.endsWith('/structure'))).toBe(true));
    spy.mockRestore();
  });

  it('says the model is a prediction and that below 70 pLDDT it is not reliable, before it is opened', async () => {
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    const section = await screen.findByTestId('structure-section');
    expect(section).toHaveTextContent(/predicted by AlphaFold, not an experimental structure/i);
    expect(section).toHaveTextContent(/pLDDT below 70 is not reliable/i);
    expect(section).toHaveTextContent(/Nothing is requested until this section is opened/i);
  });

  it('a protein whose model is of another sequence says so instead of showing one', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/P04637/3');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByTestId('structure-toggle'));
    const state = await screen.findByTestId('structure-state');
    expect(state).toHaveTextContent(/different sequence/i);
    expect(screen.queryByTestId('structure-canvas')).toBeNull();
  });

  it('a protein that was never prepared says that, not that no structure exists', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/P60484/1');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByTestId('structure-toggle'));
    const state = await screen.findByTestId('structure-state');
    expect(state).toHaveTextContent(/not among the structures prepared on this computer/i);
  });

  it('the attribution travels with the model', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByTestId('structure-toggle'));
    const prov = await screen.findByTestId('structure-provenance');
    expect(prov).toHaveTextContent('AF-A6NMZ7-F1');
    expect(prov).toHaveTextContent(/AlphaFold Protein Structure Database/);
    expect(prov).toHaveTextContent('CC BY 4.0');
    expect(prov).toHaveTextContent(/release 2026_03/);
  });

  it('the footprint colouring is shown with its colour bar and limit; pLDDT swaps it for the bands', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByTestId('structure-toggle'));
    const legend = await screen.findByTestId('structure-scale');
    expect(legend.querySelector('.colorbar')).not.toBeNull();
    expect(legend.querySelectorAll('.colorbar__ticks span')).toHaveLength(3);
    await user.click(screen.getByRole('radio', { name: /Colour by pLDDT/i }));
    expect(screen.queryByTestId('structure-scale')).toBeNull();
    expect(screen.getByRole('list', { name: /AlphaFold confidence bands/i })).toBeInTheDocument();
  });
});
