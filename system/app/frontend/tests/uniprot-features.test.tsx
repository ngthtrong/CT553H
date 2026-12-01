/**
 * ANN-03, ANN-04 in the interface: the UniProt feature layer (plan-system 2.4).
 *
 * The coordinate rule and the licence gate are backend business (`tests/test_uniprot_features.py`). What has to
 * hold here is what the reader sees: the attribution sits beside the toggle before the layer is ever switched on
 * (rule W-6), a feature is named at the positions it covers rather than somewhere near them, and the three ways of
 * having nothing to show are told apart in words — above all "this protein is not comparable between the two
 * releases" must never be drawn as an empty tile that reads as "nothing is annotated here".
 */
import { act, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { renderApp } from './utils';

describe('ANN-04 attribution of the feature layer', () => {
  it('shows the UniProt attribution beside the toggle while the layer is on', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    const toggle = screen.getByRole('checkbox', { name: 'UniProt features' });
    // 29 Nov 2026: printed while the layer is on (W-6, beside the toggle), not whether or not anything is drawn
    expect(screen.queryByTestId('feature-notice')).toBeNull();
    await user.click(toggle);
    const notice = await waitFor(() => {
      const n = screen.getByTestId('feature-notice');
      expect(n).toHaveTextContent('UniProtKB/Swiss-Prot');
      return n;
    });
    expect(notice).toHaveTextContent('CC BY 4.0');
    expect(toggle.closest('fieldset')).toContainElement(notice);
    await user.click(toggle);
    expect(screen.queryByTestId('feature-notice')).toBeNull();
  });

  it('repeats the attribution in the cell card when a feature is named there', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));
    await screen.findByTestId('feature-track');

    act(() => screen.getByLabelText(/^position 10, G to R/).focus());
    const detail = screen.getByTestId('feature-detail');
    expect(detail).toHaveTextContent('Modified residue at position 10 (protein 631): Phosphoserine; by CK2');
    expect(detail).toHaveTextContent('UniProtKB/Swiss-Prot');
  });
});

describe('ANN-03 feature positions in the interface', () => {
  it('names the release the features and the sequences come from', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));
    await screen.findByTestId('feature-track');
    const legend = screen.getByTestId('feature-legend');
    expect(legend).toHaveTextContent('release 2026_04');
    expect(legend).toHaveTextContent('release 2026_03');
    expect(legend).toHaveTextContent(/nothing is realigned/i);
    // the numbered lanes of the track are resolved here, not by colour
    expect(legend).toHaveTextContent('1 Modified residue');
    expect(legend).toHaveTextContent('2 Cross-link');
  });

  it('lists every feature with both coordinate systems, for assistive technology', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));
    const track = await screen.findByTestId('feature-track');
    const rows = within(track).getAllByRole('row').slice(1);
    // every feature of the tile, the tile-wide one included: the table is the complete record even though the
    // track draws a band only for the features that single out a position (plan-system 10.5)
    expect(rows).toHaveLength(5);
    const xlink = rows.find((r) => r.textContent?.includes('Cross-link'))!;
    expect(xlink).toHaveTextContent('14');        // position inside the tile
    expect(xlink).toHaveTextContent('635');       // position in the protein
    expect(xlink).toHaveTextContent('ubiquitin');
  });

  it('a feature spanning several positions is named at each of them, not only at its start', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));
    await screen.findByTestId('feature-track');
    // the mock tile carries a disordered region over positions 1-23 and a degron motif over 16-20
    const inside = screen.getAllByLabelText(/^position 18, /).map((e) => e.getAttribute('aria-label') ?? '');
    expect(inside).toHaveLength(20);     // 19 substitutions and the wild-type cell of that position
    expect(inside.every((l) => l.includes('UniProt: Region, Motif'))).toBe(true);
    // position 25 is past the end of both
    const outside = screen.getAllByLabelText(/^position 25, /).map((e) => e.getAttribute('aria-label') ?? '');
    expect(outside.some((l) => l.includes('UniProt:'))).toBe(false);
  });

  it('says a protein is not comparable between the releases instead of showing an empty layer', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/P04637/3');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));
    const state = await screen.findByTestId('feature-state');
    expect(state).toHaveTextContent(/differs between the reference release/i);
    expect(state).toHaveTextContent(/Nothing was realigned/i);
    expect(screen.queryByTestId('feature-track')).toBeNull();
  });

  it('a tile with no feature says so and does not claim the residues are unannotated', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/11');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));
    const state = await screen.findByTestId('feature-state');
    expect(state).toHaveTextContent(/no feature of these kinds in this tile/i);
    expect(state).toHaveTextContent(/not evidence/i);
  });

  it('the layer is disabled, with the reason, for a typed sequence', async () => {
    const user = userEvent.setup();
    renderApp('/');
    await user.type(screen.getByLabelText(/Tile sequence/), 'DIMFLVDSSGSIGPENFSKMKTFMKNLV');
    await user.click(screen.getByRole('button', { name: 'Predict' }));
    await screen.findByTestId('heatmap');
    expect(screen.getByRole('checkbox', { name: 'UniProt features' })).toBeDisabled();
    expect(screen.getByText(/available only for a tile chosen from a protein/)).toBeInTheDocument();
  });
});

describe('ANN-05 a feature that covers the whole tile is context, not a band', () => {
  it('a tile whose features all span it shows the summary and no track at all', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/27');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));

    const summary = await screen.findByTestId('feature-spanning');
    expect(summary).toHaveTextContent(/cover all 28 positions, so they are not drawn as bands/i);
    expect(summary).toHaveTextContent('Region (Nonhelical region)');
    expect(summary).toHaveTextContent('Domain (VWFA 4)');
    expect(screen.queryByTestId('feature-track')).toBeNull();

    // and it is still "available": the tile is annotated, the annotation just is not positional
    expect(screen.queryByTestId('feature-state')).toBeNull();
  });

  it('a mixed tile draws bands for the local features and summarises the rest', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));

    const track = await screen.findByTestId('feature-track');
    expect(screen.getByTestId('feature-spanning')).toHaveTextContent('Region (Nonhelical region)');
    // the tile-wide Region gets no lane; the four positional features do
    const legend = screen.getByTestId('feature-legend');
    expect(within(legend).getByRole('list', { name: /feature lanes/i })).toHaveTextContent('1 Modified residue');
    expect(track.querySelectorAll('.feature-band')).toHaveLength(4);
  });

  it('a tile-wide feature is not repeated on every cell of the matrix', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));
    await screen.findByTestId('feature-track');
    // position 25 is outside every positional feature; naming the tile-wide Region here was the old noise
    const labels = screen.getAllByLabelText(/^position 25, /).map((e) => e.getAttribute('aria-label') ?? '');
    expect(labels.some((l) => l.includes('UniProt:'))).toBe(false);
  });
});
