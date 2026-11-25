/**
 * DATA-04, DATA-05 in the interface (plan-system 3.2): what the About and data page says about the ClinVar version.
 *
 * The arithmetic of the difference and the rule that a saved analysis does not move are backend business
 * (`tests/test_clinvar_snapshots.py`). What matters here is that the page names the file in use, says plainly that a
 * loaded file is **not** in use yet, and does not offer a button that would put it in use — that decision belongs to
 * the ETL, because it changes what every later analysis is annotated with.
 */
import { screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { renderApp } from './utils';

describe('ClinVar version on the About page (plan-system 3.2)', () => {
  it('DATA-05 names the file in use and the one loaded beside it, with the difference', async () => {
    renderApp('/about');
    const panel = await screen.findByTestId('clinvar-snapshots');
    expect(panel).toHaveTextContent('In use');
    expect(panel).toHaveTextContent('2026-10-12');
    expect(panel).toHaveTextContent('Loaded, not in use');
    expect(panel).toHaveTextContent('2026-11-09');

    const diff = within(panel).getByTestId('clinvar-difference');
    expect(diff).toHaveTextContent('34');        // added
    expect(diff).toHaveTextContent('5');         // removed
    expect(diff).toHaveTextContent('2');         // reclassified
    expect(diff).toHaveTextContent(/added/i);
    expect(diff).toHaveTextContent(/removed/i);
    expect(diff).toHaveTextContent(/reclassified/i);
  });

  it('DATA-05 a reclassification shows both classifications, not only the new one', async () => {
    renderApp('/about');
    const table = await screen.findByTestId('clinvar-reclassified');
    const rows = within(table).getAllByRole('row').slice(1);
    expect(rows).toHaveLength(2);
    expect(rows[0]).toHaveTextContent('vus');                 // before
    expect(rows[0]).toHaveTextContent('likely_pathogenic');   // after
  });

  it('DATA-04 the page states that a saved analysis keeps its own annotations, and offers no activate button', async () => {
    renderApp('/about');
    const panel = await screen.findByTestId('clinvar-snapshots');
    expect(panel).toHaveTextContent(/never changes a saved analysis/i);
    expect(panel).toHaveTextContent(/activated with the ETL/i);
    expect(within(panel).queryByRole('button', { name: /activate|use this|switch/i })).toBeNull();
  });
});
