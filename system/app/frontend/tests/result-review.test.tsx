/**
 * UX-17: result page review of 30 Nov 2026. The shortlist is drawn on the matrix, the cell details carry the
 * protein name, the side-chain change and the rank at the position, the source credits keep a short visible line,
 * and the model card shortens long decimals for display only.
 */
import { act, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { fmtMetricValue } from '../src/pages/ModelCardPage';
import { renderApp } from './utils';

describe('UX-17 pinned substitutions on the matrix', () => {
  it('draws a star on a pinned cell, names it in the cell description and in the legend, and removes it on unpin', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    const heatmap = await screen.findByTestId('heatmap');
    expect(heatmap.querySelectorAll('[data-testid="pin-mark"]')).toHaveLength(0);
    act(() => screen.getByLabelText(/^position 10, G to R/).focus());
    await user.keyboard('{Enter}');   // select, so the card stays when the focus moves to its buttons
    await user.click(screen.getByTestId('inspector-pin'));
    await waitFor(() => expect(heatmap.querySelectorAll('[data-testid="pin-mark"]')).toHaveLength(1));
    expect(screen.getByLabelText(/^position 10, G to R/).getAttribute('aria-label')).toMatch(/pinned$/);
    expect(screen.getByTestId('matrix-legend')).toHaveTextContent('pinned');
    await user.click(screen.getByTestId('inspector-pin'));
    await waitFor(() => expect(heatmap.querySelectorAll('[data-testid="pin-mark"]')).toHaveLength(0));
  });
});

describe('UX-17 cell details', () => {
  it('names the substitution in protein coordinates, the side-chain change and its rank among the 19 at the position', async () => {
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    act(() => screen.getByLabelText(/^position 10, G to R/).focus());
    expect(screen.getByTestId('cell-protein-name')).toHaveTextContent('p.G631R');
    expect(screen.getByTestId('cell-change')).toHaveTextContent('G → R · glycine → positive');
    expect(screen.getByTestId('cell-rank-position')).toHaveTextContent(/^\d+ of 19$/);
    // one heading in the card: the substitution
    expect(within(screen.getByTestId('cell-details')).getAllByRole('heading')).toHaveLength(1);
  });

  it('filters the ranking to the position of the selected cell', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    act(() => screen.getByLabelText(/^position 10, G to R/).focus());
    await user.keyboard('{Enter}');
    await user.click(screen.getByTestId('inspector-show-position'));
    await waitFor(() => expect(screen.getByText(/Showing 19 of 532/)).toBeInTheDocument());
  });
});

describe('UX-17 source credits', () => {
  it('keeps a short visible credit beside the toggle and the provider wording behind "?"', async () => {
    const user = userEvent.setup();
    renderApp('/result/uniprot/A6NMZ7/28');
    await screen.findByTestId('heatmap');
    await user.click(screen.getByRole('checkbox', { name: 'ClinVar variants' }));
    const notice = await screen.findByTestId('clinvar-notice');
    expect(within(notice).getByText(/ClinVar \(NCBI\) · research use, not for diagnosis/)).toBeVisible();
    const full = notice.querySelector('[role="note"]') as HTMLElement;
    expect(full).not.toBeVisible();
    await user.click(within(notice).getByRole('button', { name: 'More about this' }));
    expect(full).toBeVisible();
    expect(full).toHaveTextContent('not for diagnostic use');
  });
});

describe('UX-17 metric values on the model card', () => {
  it('shortens long decimals to four significant digits and leaves other values as read', () => {
    expect(fmtMetricValue('0.9083318593488013')).toBe('0.9083');
    expect(fmtMetricValue('-0.04054776776860308')).toBe('-0.04055');
    expect(fmtMetricValue('[-0.04553073772188204, -0.03561145052801892]')).toBe('[-0.04553, -0.03561]');
    expect(fmtMetricValue('0.8208')).toBe('0.8208');
    expect(fmtMetricValue('5000')).toBe('5000');
    expect(fmtMetricValue('peptide macro MAE difference')).toBe('peptide macro MAE difference');
  });
});
