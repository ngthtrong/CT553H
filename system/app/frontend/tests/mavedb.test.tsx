/**
 * DATA-01…03 in the interface (plan-system 3.1): reading a MaveDB score set by URN.
 *
 * The mapping, every refusal and the arithmetic are the backend's business (`tests/test_mavedb.py`). What the page
 * must get right is what it promises: only the URN is sent, a score set is staged like any other import and still
 * needs an explicit commit, the report says where the files came from and under which licence, and the page states
 * that the data is **another endpoint** rather than the model's ΔPSI.
 */
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { handle } from '../mock/handler';
import { renderApp } from './utils';

function api(method: string, url: string, body?: unknown) {
  const out = handle(method, url, { 'content-type': 'application/json' }, body === undefined ? '' : JSON.stringify(body));
  return out.body ? JSON.parse(out.body) : null;
}

const URN = 'urn:mavedb:00000013-a-1';

async function openImport(name = 'MaveDB project') {
  const pid = api('POST', '/v1/projects', { name }).project_id as string;
  renderApp(`/import?project=${pid}`);
  await screen.findByRole('heading', { level: 1, name: /Import experimental data/i });
  return pid;
}

describe('MaveDB import by URN (plan-system 3.1)', () => {
  it('DATA-03 the page says the score set is another endpoint and that only the URN is sent', async () => {
    await openImport();
    const form = screen.getByTestId('mavedb-form');
    expect(form).toHaveTextContent(/another endpoint/i);
    expect(form).toHaveTextContent(/never pools it/i);
    expect(form).toHaveTextContent(/Only the URN is ever sent/i);
    expect(form).toHaveTextContent(/off unless the operator turns it on/i);
    expect(within(form).getByRole('button', { name: /Read score set/i })).toBeDisabled();
  });

  it('DATA-01 a prepared URN is staged with its mapping report, and still needs an explicit commit', async () => {
    const user = userEvent.setup();
    await openImport();
    const form = screen.getByTestId('mavedb-form');
    await user.type(within(form).getByLabelText(/Score-set URN/i), URN);
    await user.click(within(form).getByRole('button', { name: /Read score set/i }));

    const report = await screen.findByTestId('mavedb-report');
    expect(report).toHaveTextContent(URN);
    expect(report).toHaveTextContent('CC0');
    expect(report).toHaveTextContent(/Read from/i);
    expect(report).toHaveTextContent(/prepared snapshot/i);
    expect(report).toHaveTextContent(/own scale/i);

    // staged, not committed: the commit is a separate, explicit action (FR-28)
    const validation = await screen.findByTestId('validation-report');
    expect(validation).toHaveTextContent(/Staged \(not committed\)/i);
    expect(screen.getByRole('button', { name: /Commit dataset/i })).toBeInTheDocument();
  });

  it('DATA-02 an unprepared URN is refused with the setting named, and nothing is staged', async () => {
    const user = userEvent.setup();
    const pid = await openImport('Refusal');
    const form = screen.getByTestId('mavedb-form');
    await user.type(within(form).getByLabelText(/Score-set URN/i), 'urn:mavedb:09999999-a-1');
    await user.click(within(form).getByRole('button', { name: /Read score set/i }));

    await waitFor(() => expect(form).toHaveTextContent(/DF_MAVEDB_FETCH=1/));
    expect(form).toHaveTextContent(/sends the URN\s+alone/i);
    expect(screen.queryByTestId('mavedb-report')).toBeNull();
    expect(api('GET', `/v1/projects/${pid}/datasets`).total).toBe(0);
  });

  it('DATA-02 a URL or a path is refused before anything is read', async () => {
    const user = userEvent.setup();
    await openImport('Not a URN');
    const form = screen.getByTestId('mavedb-form');
    await user.type(within(form).getByLabelText(/Score-set URN/i), 'https://api.mavedb.org/score-sets/x');
    await user.click(within(form).getByRole('button', { name: /Read score set/i }));
    await waitFor(() => expect(form).toHaveTextContent(/only the URN is ever sent anywhere/i));
  });
});
