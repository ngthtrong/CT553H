/**
 * UX-16: the result page says less by default and loses nothing (plan-system 10.6).
 *
 * Two things have to hold at once, and they pull against each other:
 *
 * * **Less in the open.** The long explanations are folded behind the same "?" the glossary uses, so the default
 *   page is a short line per control rather than a paragraph.
 * * **Nothing lost.** Every folded sentence is still reachable — by pointer and by keyboard — and the statements
 *   that must be read *before* the numbers are **not** folded at all: the domain status, the warnings and the
 *   evidence label stay in the open (R-1, W-2, W-5), as do the attribution duties (W-6) and the provenance block.
 *
 * `toHaveTextContent` is not enough on its own here: it passes for `hidden` content too, which is exactly the
 * failure this feature could introduce. So the assertions below check visibility, not just presence.
 */
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { renderApp } from './utils';

const LONG_SCALE = /Probability that the substitution raises PSI by at least one bin/i;

describe('UX-16 long explanations are folded, not deleted', () => {
  it('the colour scale shows its name only, with the sentence behind the "?"', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');

    const popover = screen.getByTestId('scale-explain-text');
    expect(popover).toHaveTextContent(LONG_SCALE);       // still in the document …
    expect(popover).not.toBeVisible();                    // … but not in the reader's way

    await user.click(within(screen.getByTestId('scale-explain')).getByRole('button'));
    expect(screen.getByTestId('scale-explain-text')).toBeVisible();
  });

  it('the folded text opens and closes from the keyboard and keeps the focus', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    const button = within(screen.getByTestId('export-explain')).getByRole('button');

    button.focus();
    await user.keyboard('{Enter}');
    expect(screen.getByTestId('export-explain-text')).toBeVisible();
    expect(button).toHaveAttribute('aria-expanded', 'true');

    await user.keyboard('{Escape}');
    await waitFor(() => expect(screen.getByTestId('export-explain-text')).not.toBeVisible());
    expect(button).toHaveFocus();
  });

  it.each([
    ['scale-explain', LONG_SCALE],
    ['export-explain', /Files contain the model version/i],
    ['priority-explain', /not comparable across tiles or proteins/i],
    ['structure-explain', /not an experimental structure/i],
  ])('%s keeps its full sentence in the document', async (testId, sentence) => {
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    expect(screen.getByTestId(`${testId}-text`)).toHaveTextContent(sentence);
  });
});

describe('UX-16 what must stay in the open is still in the open', () => {
  it('the domain status, the warning and the evidence label are not folded', async () => {
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    expect(screen.getByTestId('domain-banner')).toBeVisible();
    expect(screen.getByTestId('warning-list')).toBeVisible();
    expect(screen.getByTestId('evidence-label')).toBeVisible();
    // the limit before the ranking is visible as a label, even though its elaboration folds (plan 2.6)
    expect(screen.getByTestId('priority-label')).toBeVisible();
    expect(screen.getByTestId('priority-label')).toHaveTextContent(/Not a validated prioritisation/i);
  });

  it('the attribution duties show while their layer is on, and the provenance line stays visible', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    // 29 Nov 2026: nothing from either source is drawn yet, so neither credit is printed yet
    expect(screen.queryByTestId('layer-sources')).toBeNull();
    await user.click(screen.getByRole('checkbox', { name: 'ClinVar variants' }));
    await user.click(screen.getByRole('checkbox', { name: 'UniProt features' }));
    const sources = await waitFor(() => {
      const el = screen.getByTestId('layer-sources');
      expect(el).toHaveTextContent(/ClinVar/i);
      return el;
    });
    expect(sources).toBeVisible();
    expect(sources).toHaveTextContent(/not for diagnos(tic use|is)/i);   // the ClinVar duty, not merely the credit
    expect(sources).toHaveTextContent(/UniProt/i);
    expect(screen.getByTestId('provenance')).toBeVisible();
    expect(screen.getByTestId('provenance-line')).toBeVisible();
    expect(screen.getByTestId('provenance-line')).toHaveTextContent(/not probabilities of disease/);
  });

  it('the evidence label keeps its limit in the open and folds only its detail', async () => {
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    const label = screen.getByTestId('evidence-label');
    expect(label).toHaveTextContent(/not external validation/);
    expect(label).toBeVisible();
  });
});

describe('UX-16 a banner label is a word of its own', () => {
  it('the badge does not run into the message it introduces', async () => {
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    const warning = screen.getByTestId('warning-list');
    // `.label` had no CSS rule and no space in the markup, so this read "WarningThis tile is…" — one word to a
    // screen reader. The space belongs in the DOM, not only in the stylesheet.
    expect(warning.textContent).toMatch(/Warning\s+This tile/);
    expect(warning.textContent).not.toMatch(/WarningThis/);
  });

  it('the same holds for a refusal, which uses the same badge', async () => {
    renderApp('/result/uniprot/A6NMZ7/5');
    const refusal = await screen.findByTestId('refusal');
    expect(refusal.textContent).not.toMatch(/Not scored[A-Z]/);
  });
});

/**
 * UX-15 (plan-system 10.3): the cell card answers what a reader actually asks of a cell — which residue of the
 * protein is this, how does it compare with its own position, and is anything known about it from ClinVar or
 * UniProt even when those layers are switched off.
 */
describe('UX-15 the cell card carries the three additions', () => {
  it('names the residue in the protein, not only the position in the tile', async () => {
    const { act } = await import('@testing-library/react');
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    act(() => screen.getByLabelText(/^position 10, G to R/).focus());
    // tile 28 starts at residue 622, so position 10 is residue 631
    const card = screen.getByTestId('cell-details');
    expect(within(card).getByRole('heading')).toHaveTextContent('G10R');
    expect(card).toHaveTextContent(/10 in the tile · residue 631/);
  });

  it('reports the rank as a share of the tile, the mean of the position and the top-10 % flag', async () => {
    const { act } = await import('@testing-library/react');
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    act(() => screen.getByLabelText(/^position 10, G to R/).focus());
    expect(screen.getByTestId('cell-details')).toHaveTextContent(/\d+ of 532 · top \d+ %/);
    expect(screen.getByTestId('cell-vs-position')).toHaveTextContent(/^0\.\d+$/);
    expect(screen.getByTestId('cell-top10')).toHaveTextContent(/^(yes|no)$/);
  });

  /**
   * 29 Nov 2026 (author's request, replaces the 10.3 rule "no request while the layer is off"): selecting a cell
   * looks up ClinVar, UniProt and the measured ΔPSI of the tile, without drawing any layer. Before a selection the
   * card says so, rather than implying the residue carries nothing.
   */
  it('looks up ClinVar, UniProt and measured data when a cell is selected, without switching a layer on', async () => {
    const user = userEvent.setup();
    const { act } = await import('@testing-library/react');
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    const cell = screen.getByLabelText(/^position 10, G to R/);
    act(() => cell.focus());
    expect(screen.getByTestId('cell-clinvar')).toHaveTextContent('select the cell to look it up');
    expect(screen.queryByTestId('cell-no-variant')).toBeNull();

    await user.keyboard('{Enter}');
    await waitFor(() => expect(screen.getByTestId('cell-clinvar')).toHaveTextContent('900002: G631R, pathogenic'));
    await waitFor(() => expect(screen.getByTestId('feature-detail')).toHaveTextContent(/Modified residue/));
    await waitFor(() => expect(screen.getByTestId('cell-measured')).not.toHaveTextContent(/loading/));
    expect(screen.getByRole('checkbox', { name: 'ClinVar variants' })).not.toBeChecked();
    expect(screen.getByTestId('heatmap').querySelectorAll('.glyph')).toHaveLength(0);   // nothing drawn
  });

  it('keeps the selected cell in the card while the pointer moves over another cell', async () => {
    const user = userEvent.setup();
    const { act, fireEvent } = await import('@testing-library/react');
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    act(() => screen.getByLabelText(/^position 10, G to R/).focus());
    await user.keyboard('{Enter}');
    fireEvent.mouseEnter(screen.getByLabelText(/^position 12, [A-Z] to A/));
    expect(within(screen.getByTestId('cell-details')).getByRole('heading')).toHaveTextContent('G10R');
    expect(screen.getByTestId('cell-hover')).toHaveTextContent(/Pointer: [A-Z]12A/);
  });
});
