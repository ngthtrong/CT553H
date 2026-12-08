/**
 * plan-admin-console-2026-12-06 (D1-A, D2-A, D3-C, D4-B): the administration console in the accounts mode. The access
 * rules are tested on the backend (RBAC-01); here the landing, the guard, the pages and their accessibility.
 */
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import { afterEach, describe, expect, it } from 'vitest';
import { mockAccounts, mockAccountsState } from '../mock/accounts';
import { account } from '../src/api/client';
import { setLang } from '../src/i18n';
import { homeForRole, rememberLanding } from '../src/lib/auth';
import { API, HttpResponse, http, server } from './server';
import { renderApp } from './utils';

const OPTIONS = { rules: { 'color-contrast': { enabled: false } } };
const PASSWORD = 'correct horse battery staple';

afterEach(() => { rememberLanding('console'); setLang('en'); });

describe('D2-A: where an administrator lands', () => {
  it('homeForRole sends an administrator of the accounts mode to the console, everyone else to the workspace', () => {
    expect(homeForRole('accounts', 'admin')).toBe('/admin');
    expect(homeForRole('accounts', 'researcher')).toBe('/');
    expect(homeForRole('local', 'local_operator')).toBe('/');
    rememberLanding('workspace');
    expect(homeForRole('accounts', 'admin')).toBe('/');
  });

  it('signing in without a return path opens the console; with one, that page', async () => {
    mockAccounts();
    await account.register('ada@example.org', 'Ada', PASSWORD);
    await account.verify(mockAccountsState().lastLink!.split('#token=')[1]!);
    mockAccountsState().users.find((u) => u.email === 'ada@example.org')!.role = 'researcher';
    mockAccounts({ signedInAs: 'admin' });
    await account.logout();
    const user = userEvent.setup();
    const first = renderApp('/sign-in');
    await user.type(await screen.findByLabelText(/E-mail/), 'admin@example.org');
    await user.type(screen.getByLabelText(/^Password/), PASSWORD);
    await user.click(screen.getByRole('button', { name: 'Sign in' }));
    await waitFor(() => expect(first.location().pathname).toBe('/admin'));
    first.unmount();
    await account.logout();
    const second = renderApp('/sign-in?next=%2Fprojects');
    await user.type(await screen.findByLabelText(/E-mail/), 'admin@example.org');
    await user.type(screen.getByLabelText(/^Password/), PASSWORD);
    await user.click(screen.getByRole('button', { name: 'Sign in' }));
    await waitFor(() => expect(second.location().pathname).toBe('/projects'));
  });
});

describe('the guard', () => {
  it('sends a guest to sign in and remembers the console', async () => {
    mockAccounts();
    const { location } = renderApp('/admin/accounts');
    await waitFor(() => expect(location().pathname).toBe('/sign-in'));
    expect(location().search).toBe('?next=%2Fadmin%2Faccounts');
  });
  it('tells a researcher this area is not theirs, and shows no console frame', async () => {
    mockAccounts({ signedInAs: 'researcher' });
    renderApp('/admin');
    expect(await screen.findByRole('heading', { name: 'Not allowed' })).toBeInTheDocument();
    expect(screen.queryByTestId('admin-console')).toBeNull();
  });
  it('the account menu offers the console to an administrator only', async () => {
    mockAccounts({ signedInAs: 'admin' });
    const user = userEvent.setup();
    const a = renderApp('/projects');
    await user.click(await screen.findByTestId('user-menu-button'));
    expect(await screen.findByTestId('admin-console-link')).toHaveAttribute('href', '/admin');
    a.unmount();
    mockAccounts({ signedInAs: 'researcher' });
    renderApp('/projects');
    await user.click(await screen.findByTestId('user-menu-button'));
    expect(screen.queryByTestId('admin-console-link')).toBeNull();
  });
  it('"Open workspace" leaves the console and is remembered for the session', async () => {
    mockAccounts({ signedInAs: 'admin' });
    const user = userEvent.setup();
    const { location } = renderApp('/admin');
    await user.click(await screen.findByRole('link', { name: 'Open workspace' }));
    await waitFor(() => expect(location().pathname).toBe('/projects'));
    expect(homeForRole('accounts', 'admin')).toBe('/');
  });
});

describe('the console pages', () => {
  it('overview warns, in words, about mail that cannot leave', async () => {
    mockAccounts({ signedInAs: 'admin' });
    server.use(http.get(`${API}/v1/admin/mail`, () => HttpResponse.json({
      backend: 'outbox', smtp_configured: false, waiting: 3, retrying: 0, stuck: 1, sent_24h: 0, oldest_waiting_seconds: 400,
      waiting_by_template: { verify: 3 }, errors: {},
    })));
    renderApp('/admin');
    const attention = await screen.findByTestId('admin-attention');
    expect(attention).toHaveTextContent('E-mail is stuck');
    expect(attention).toHaveTextContent('E-mail is not being sent');
    expect(attention.textContent).not.toMatch(/@/);
  });

  it('accounts: the search narrows the list on the server', async () => {
    mockAccounts();
    await account.register('target@example.org', 'Target', PASSWORD);
    await account.verify(mockAccountsState().lastLink!.split('#token=')[1]!);
    mockAccounts({ signedInAs: 'admin' });
    const user = userEvent.setup();
    renderApp('/admin/accounts');
    const table = await screen.findByTestId('admin-users');
    await within(table).findByText('target@example.org');
    await user.type(screen.getByLabelText('Find an account'), 'ada');
    await waitFor(() => expect(within(table).queryByText('target@example.org')).toBeNull());
    expect(within(table).getByText('admin@example.org')).toBeInTheDocument();
    await user.clear(screen.getByLabelText('Find an account'));
    await user.type(screen.getByLabelText('Find an account'), 'zzz');
    expect(await within(table).findByText('No account matches.')).toBeInTheDocument();
  });

  it('sessions: signing someone out asks first, then reports how many ended', async () => {
    mockAccounts();
    await account.register('target@example.org', 'Target', PASSWORD);
    await account.verify(mockAccountsState().lastLink!.split('#token=')[1]!);
    mockAccounts({ signedInAs: 'admin' });
    await account.login('target@example.org', PASSWORD);               // a live session for the target
    await account.login('admin@example.org', PASSWORD);
    const user = userEvent.setup();
    renderApp('/admin/sessions');
    const table = await screen.findByTestId('admin-sessions');
    const row = (await within(table).findByText('target@example.org')).closest('tr')!;
    expect(screen.getByTestId('admin-sessions-total')).toHaveTextContent(/live sessions across 2 accounts/);
    await user.click(within(row).getByRole('button', { name: 'Sign out everywhere: target@example.org' }));
    const dialog = await screen.findByRole('dialog');
    await user.click(within(dialog).getByRole('button', { name: 'Sign out everywhere' }));
    expect(await screen.findByText('1 sessions ended.')).toBeInTheDocument();
    await waitFor(() => expect(within(screen.getByTestId('admin-sessions')).queryByText('target@example.org')).toBeNull());
  });

  it('usage: a chart per series and the exact numbers in a table', async () => {
    mockAccounts({ signedInAs: 'admin' });
    renderApp('/admin/usage');
    const table = await screen.findByTestId('admin-usage');
    expect(within(table).getAllByRole('row').length).toBe(15);           // header + 14 days
    expect(screen.getAllByRole('img', { name: /per day, \d+ in total/ }).length).toBe(4);
  });

  it('audit: filters by event and exports the rows on screen as CSV', async () => {
    mockAccounts();
    await account.register('target@example.org', 'Target', PASSWORD);
    await account.verify(mockAccountsState().lastLink!.split('#token=')[1]!);
    mockAccounts({ signedInAs: 'admin' });
    await account.login('admin@example.org', PASSWORD);
    const user = userEvent.setup();
    renderApp('/admin/audit');
    const table = await screen.findByTestId('admin-audit');
    await within(table).findByText('login');
    await user.selectOptions(screen.getByLabelText('Event'), 'registered');
    expect(await within(table).findByText('No entry matches.')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Export this page as CSV' })).toBeDisabled();
  });

  it('limits: saves the account cap', async () => {
    mockAccounts({ signedInAs: 'admin' });
    const user = userEvent.setup();
    renderApp('/admin/limits');
    const cap = await screen.findByLabelText(/Account cap/);
    await user.clear(cap);
    await user.type(cap, '12');
    await user.click(screen.getByRole('button', { name: 'Save settings' }));
    expect(await screen.findByText('The new limits apply to the next request.')).toBeInTheDocument();
  });

  it.each(['/admin', '/admin/accounts', '/admin/sessions', '/admin/limits', '/admin/usage', '/admin/models', '/admin/jobs', '/admin/audit'])('%s passes axe', async (route) => {
    mockAccounts({ signedInAs: 'admin' });
    const { container } = renderApp(route);
    await screen.findByRole('heading', { level: 1 });
    await new Promise((r) => setTimeout(r, 400));
    expect(await axe(container, OPTIONS)).toHaveNoViolations();
  });

  it('reads in Vietnamese', async () => {
    mockAccounts({ signedInAs: 'admin' });
    setLang('vi');
    renderApp('/admin');
    expect(await screen.findByRole('heading', { level: 1, name: 'Tổng quan' })).toBeInTheDocument();
    expect(screen.getByRole('navigation', { name: 'Quản trị' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Phiên đăng nhập' })).toBeInTheDocument();
  });
});
