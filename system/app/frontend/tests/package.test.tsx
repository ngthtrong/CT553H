/**
 * DATA-06…08 in the interface (plan-system 3.6): the project package round trip as a user drives it.
 *
 * The archive format itself is the backend's business and is covered by `tests/test_package.py`. What matters here is
 * what the interface promises: the export hands the browser a file, the import dialog says plainly that it creates a
 * **new** project and carries no model weights, a refused package shows the server's reason and creates nothing, and a
 * report that lists skipped items explains each one in words rather than showing a reason code.
 */
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { handle } from '../mock/handler';
import { renderApp } from './utils';

function api(method: string, url: string, body?: unknown) {
  const out = handle(method, url, { 'content-type': 'application/json' }, body === undefined ? '' : JSON.stringify(body));
  return out.body ? JSON.parse(out.body) : null;
}

const saved: { name: string; size: number }[] = [];

function captureDownloads() {
  // jsdom has no download: record what the anchor would have saved.
  const createObjectURL = vi.fn(() => 'blob:mock');
  const revokeObjectURL = vi.fn();
  Object.defineProperty(URL, 'createObjectURL', { value: createObjectURL, writable: true, configurable: true });
  Object.defineProperty(URL, 'revokeObjectURL', { value: revokeObjectURL, writable: true, configurable: true });
  const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function (this: HTMLAnchorElement) {
    saved.push({ name: this.download, size: 1 });
  });
  return () => click.mockRestore();
}

afterEach(() => {
  saved.length = 0;
  vi.restoreAllMocks();
});

describe('project package (plan-system 3.6)', () => {
  it('DATA-06 exports the open project as a file whose name carries the project id, not its name', async () => {
    const restore = captureDownloads();
    const user = userEvent.setup();
    const pid = api('POST', '/v1/projects', { name: 'Degron follow-up of GENE1' }).project_id as string;
    renderApp(`/projects/${pid}`);
    await screen.findByRole('heading', { level: 1, name: 'Degron follow-up of GENE1' });

    await user.click(screen.getByRole('button', { name: /Export project/ }));
    await waitFor(() => expect(saved).toHaveLength(1));
    expect(saved[0]!.name).toMatch(/^degron-footprint_project-[0-9a-f]{8}_\d{4}-\d{2}-\d{2}\.zip$/);
    expect(saved[0]!.name).not.toContain('GENE1');          // NFR-09: a project name is user text
    restore();
  });

  it('DATA-06 the import dialog states that a new project is created and that no weights travel', async () => {
    const user = userEvent.setup();
    renderApp('/projects');
    await screen.findByRole('heading', { level: 1, name: /Projects/ });
    await user.click(screen.getByRole('button', { name: /Import project/ }));
    const dialog = await screen.findByRole('dialog');
    expect(dialog).toHaveTextContent(/always creates a new project/i);
    expect(dialog).toHaveTextContent(/Nothing here is merged or overwritten/i);
    expect(dialog).toHaveTextContent(/no model weights/i);
    expect(within(dialog).getByRole('button', { name: 'Import' })).toBeDisabled();   // nothing chosen yet
  });

  it('DATA-07 a file the server refuses shows its reason and creates no project', async () => {
    const user = userEvent.setup();
    const before = api('GET', '/v1/projects').total as number;
    renderApp('/projects');
    await screen.findByRole('heading', { level: 1, name: /Projects/ });
    await user.click(screen.getByRole('button', { name: /Import project/ }));
    const dialog = await screen.findByRole('dialog');
    const file = new File(['not a package at all'], 'broken.zip', { type: 'application/zip' });
    await user.upload(within(dialog).getByLabelText('Package file'), file);
    await user.click(within(dialog).getByRole('button', { name: 'Import' }));
    await waitFor(() => expect(dialog).toHaveTextContent(/not a readable package/i));
    expect(screen.queryByTestId('package-import-report')).toBeNull();
    expect(api('GET', '/v1/projects').total).toBe(before);
  });

  // The successful round trip is a Playwright test, not one here: in this jsdom + undici environment a file
  // chosen through an <input type="file"> arrives at the server with an **empty** body, so an upload cannot carry a
  // package at all. `e2e/workspace.spec.ts` ("DATA-06 project package round trip") drives it in a real browser.
  it('DATA-07 the refusal keeps the dialog open so another file can be chosen', async () => {
    const user = userEvent.setup();
    renderApp('/projects');
    await screen.findByRole('heading', { level: 1, name: /Projects/ });
    await user.click(screen.getByRole('button', { name: /Import project/ }));
    const dialog = await screen.findByRole('dialog');
    await user.upload(within(dialog).getByLabelText('Package file'),
      new File(['rubbish'], 'a.zip', { type: 'application/zip' }));
    await user.click(within(dialog).getByRole('button', { name: 'Import' }));
    await waitFor(() => expect(dialog).toHaveTextContent(/not a readable package/i));
    expect(within(dialog).getByLabelText('Package file')).toBeInTheDocument();
    expect(within(dialog).getByRole('button', { name: 'Import' })).toBeEnabled();
  });
});
