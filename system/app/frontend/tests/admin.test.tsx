/** plan-system 4.2 — the administration console in the local mode (UI side); the accounts mode is in admin-console.test.tsx. */
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { API, HttpResponse, http, server } from './server';
import { REAL_TILE, renderApp } from './utils';

describe('4.2 administration console', () => {
  it('overview: serving model, workers and queue, storage; no sequence', async () => {
    renderApp('/admin');
    const page = await screen.findByTestId('admin-page');
    expect(await within(page).findByText('Serving model')).toBeInTheDocument();
    expect(page).toHaveTextContent('1 alive');
    expect(page.textContent).not.toContain(REAL_TILE);
    // the local operator has no account menu, so the console is reached from the bar and has no account pages
    const rail = screen.getByRole('navigation', { name: 'Administration' });
    expect(within(rail).getByRole('link', { name: 'Models' })).toBeInTheDocument();
    expect(within(rail).queryByRole('link', { name: 'Accounts' })).toBeNull();
  });
  it('models: shows what serves and what does not, and reloads the registry', async () => {
    renderApp('/admin/models');
    const table = await screen.findByTestId('admin-models');
    expect(table).toHaveTextContent('mock-retired-v0');
    expect(table).toHaveTextContent('not serving');
    await userEvent.click(screen.getByRole('button', { name: /Reload models/ }));
    await waitFor(() => expect(screen.getByTestId('admin-models')).toBeInTheDocument());
  });
  it('jobs and workers: queue and recent workers', async () => {
    renderApp('/admin/jobs');
    expect(await screen.findByTestId('admin-queue')).toHaveTextContent('Workers alive1');
    expect(await screen.findByTestId('admin-workers')).toBeInTheDocument();
  });
  it('explains a refusal from another computer', async () => {
    server.use(http.get(`${API}/v1/admin/status`, () => HttpResponse.json({ code: 'LOCAL_ONLY', message: 'The admin page answers only on this computer (DF_ADMIN_ALLOWED_NETWORKS).' }, { status: 403 })));
    renderApp('/admin/models');
    expect(await screen.findByText('Only on this computer')).toBeInTheDocument();
  });
});
