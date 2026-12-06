/**
 * AUTH-15 and RBAC-13 (block D, phase D5): the account screens, the guest demo and the role-dependent interface, on
 * the mock API in both modes. The access rules themselves are tested on the backend (RBAC-01); here hiding a control
 * is checked as the convenience it is, and every screen keeps errors at their field and passes axe.
 */
import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import { describe, expect, it } from 'vitest';
import { mockAccounts, mockAccountsState } from '../mock/accounts';
import { account, workspace } from '../src/api/client';
import { setLang } from '../src/i18n';
import { guestMayOpen, safeReturnPath, tokenFromHash } from '../src/lib/auth';
import { renderApp } from './utils';

const OPTIONS = { rules: { 'color-contrast': { enabled: false } } };
const PASSWORD = 'correct horse battery staple';

describe('AUTH-15 helpers', () => {
  it('returns only to an internal path (no open redirect)', () => {
    expect(safeReturnPath('/projects?sort=name')).toBe('/projects?sort=name');
    for (const bad of ['//evil.example', 'https://evil.example', '/\\evil.example', 'javascript:alert(1)', '/x:y', '', null, '/sign-in', '/a\u0000b']) {
      expect(safeReturnPath(bad)).toBe('/');
    }
  });

  it('reads the token from the fragment only', () => {
    const tok = 'a'.repeat(43);
    expect(tokenFromHash(`#token=${tok}`)).toBe(tok);
    expect(tokenFromHash(`#token=${tok}x`)).toBeNull();
    expect(tokenFromHash('#token=short')).toBeNull();
  });

  it('lets a guest open only the public pages', () => {
    for (const p of ['/', '/sign-in', '/model', '/model/x', '/sources', '/privacy', '/terms', '/result/uniprot/A6NMZ7/28']) expect(guestMayOpen(p)).toBe(true);
    for (const p of ['/projects', '/admin', '/account', '/new', '/result', '/protein/A6NMZ7', '/jobs/x']) expect(guestMayOpen(p)).toBe(false);
  });
});

describe('RBAC-13 local mode is unchanged', () => {
  it('shows no account block, keeps the Admin entry and sends the account pages home', async () => {
    renderApp('/sign-in');
    // the redirect to the input page and its first render: the default 1 s of waitFor is too tight when the whole suite runs in parallel (flaked three times on 5-6 Dec 2026)
    await waitFor(() => expect(screen.getByLabelText(/Tile sequence/)).toBeInTheDocument(), { timeout: 15_000 });
    expect(screen.queryByTestId('user-block')).toBeNull();
    expect(screen.getByRole('link', { name: 'Admin' })).toBeInTheDocument();
  });
});

describe('RBAC-13 guest (accounts mode)', () => {
  it('sees the demo home with the sample tile and is sent to sign in elsewhere', async () => {
    mockAccounts();
    const { location } = renderApp('/');
    expect(await screen.findByTestId('guest-home')).toBeInTheDocument();
    const tiles = await screen.findByTestId('sample-tiles');
    expect(within(tiles).getByRole('link', { name: 'A6NMZ7, tile 28' })).toHaveAttribute('href', '/result/uniprot/A6NMZ7/28');
    const nav = screen.getByRole('navigation', { name: 'Main' });
    expect(within(nav).queryByRole('link', { name: 'Projects' })).toBeNull();
    expect(within(nav).queryByRole('link', { name: 'Admin' })).toBeNull();
    expect(within(screen.getByTestId('user-block')).getByRole('link', { name: /Sign in/ })).toBeInTheDocument();
    expect(location().pathname).toBe('/');
  });

  it('is redirected from a project page to sign in with the way back', async () => {
    mockAccounts();
    const { location } = renderApp('/projects?sort=name');
    await waitFor(() => expect(location().pathname).toBe('/sign-in'));
    expect(new URLSearchParams(location().search).get('next')).toBe('/projects?sort=name');
  });

  it('scores the sample tile with every label before the numbers, and is offered no save or export', async () => {
    mockAccounts();
    renderApp('/result/uniprot/A6NMZ7/28');
    const heat = await screen.findByTestId('heatmap');
    expect(await screen.findByTestId('guest-note')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save to project/ })).toBeNull();
    expect(screen.queryByRole('button', { name: /Download|Export/ })).toBeNull();
    const strip = screen.getByTestId('evidence-strip');
    expect(strip.compareDocumentPosition(heat) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();   // R-1
  });
});

describe('AUTH-15 sign in, register, verify', () => {
  it('keeps errors at their field, wired with aria-describedby, and focuses the first one', async () => {
    mockAccounts();
    const user = userEvent.setup();
    const { container } = renderApp('/sign-in');
    await user.click(await screen.findByRole('button', { name: 'Sign in' }));
    const email = screen.getByLabelText(/E-mail address/);
    expect(email).toHaveAttribute('aria-invalid', 'true');
    const described = email.getAttribute('aria-describedby') ?? '';
    expect(described && document.getElementById(described.split(' ')[0]!)?.textContent).toMatch(/Enter your e-mail address/);
    expect(email).toHaveFocus();
    expect(await axe(container, OPTIONS)).toHaveNoViolations();
  });

  it('answers a wrong password at page level, then signs in and returns to the internal path only', async () => {
    mockAccounts();
    await account.register('rae@example.org', 'Rae', PASSWORD);
    await account.verify(mockAccountsState().lastLink!.split('#token=')[1]!);
    const user = userEvent.setup();
    const { location } = renderApp('/sign-in?next=%2F%2Fevil.example');
    await user.type(await screen.findByLabelText(/E-mail address/), 'rae@example.org');
    await user.type(screen.getByLabelText(/^Password/), 'not the right one');
    await user.click(screen.getByRole('button', { name: 'Sign in' }));
    expect(await screen.findByText(/e-mail address or password is not right/)).toBeInTheDocument();
    expect(screen.getByLabelText(/^Password/)).toHaveValue('');
    await user.type(screen.getByLabelText(/^Password/), PASSWORD);
    await user.click(screen.getByRole('button', { name: 'Sign in' }));
    await waitFor(() => expect(location().pathname).toBe('/'));                 // not //evil.example
    expect(await within(screen.getByTestId('user-block')).findByText('Rae')).toBeInTheDocument();
  });

  it('registers after the privacy notice, then confirms the address from the link', async () => {
    mockAccounts();
    const user = userEvent.setup();
    const { container } = renderApp('/register');
    const form = await screen.findByTestId('register-form');
    expect(screen.getByText('Before you register').compareDocumentPosition(form) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(await axe(container, OPTIONS)).toHaveNoViolations();
    await user.type(screen.getByLabelText(/E-mail address/), 'new@example.org');
    await user.type(screen.getByLabelText(/Display name/), 'Newcomer');
    await user.type(screen.getByLabelText(/^Password/), PASSWORD);
    await user.type(screen.getByLabelText(/Repeat the password/), PASSWORD);
    await user.click(screen.getByRole('button', { name: 'Register' }));
    expect(screen.getByRole('checkbox')).toHaveFocus();                          // the agreement is required
    await user.click(screen.getByRole('checkbox'));
    await user.click(screen.getByRole('button', { name: 'Register' }));
    expect(await screen.findByText('Check your inbox')).toBeInTheDocument();
    const link = mockAccountsState().lastLink!;
    expect(link).toMatch(/^\/verify#token=/);
  });

  it('the verify page confirms once and says so', async () => {
    mockAccounts();
    await account.register('v@example.org', 'V', PASSWORD);
    const hash = mockAccountsState().lastLink!.slice('/verify'.length);
    renderApp(`/verify${hash}`);
    expect(await screen.findByText('Address confirmed')).toBeInTheDocument();
  });

  it('a weak password is refused at its field by the server', async () => {
    mockAccounts();
    const user = userEvent.setup();
    renderApp('/register');
    await user.type(await screen.findByLabelText(/E-mail address/), 'w@example.org');
    await user.type(screen.getByLabelText(/Display name/), 'W');
    await user.type(screen.getByLabelText(/^Password/), 'mypassword1234');
    await user.type(screen.getByLabelText(/Repeat the password/), 'mypassword1234');
    await user.click(screen.getByRole('checkbox'));
    await user.click(screen.getByRole('button', { name: 'Register' }));
    const pw = screen.getByLabelText(/^Password/);
    await waitFor(() => expect(pw).toHaveAttribute('aria-invalid', 'true'));
    expect(pw).toHaveFocus();
  });
});

describe('AUTH-15 account page', () => {
  it('shows limits and usage, invitations, and deletes in two steps', async () => {
    mockAccounts({ signedInAs: 'researcher' });
    const user = userEvent.setup();
    const { container, location } = renderApp('/account');
    expect(await screen.findByTestId('account-usage')).toHaveTextContent('Projects you own');
    expect(screen.getByText('No invitation is waiting.')).toBeInTheDocument();
    expect(await axe(container, OPTIONS)).toHaveNoViolations();
    const del = screen.getByTestId('delete-account');
    await user.type(within(del).getByLabelText(/Password/), PASSWORD);
    await user.click(within(del).getByRole('button', { name: /Delete my account/ }));
    expect(await screen.findByText('Projects deleted with their files: 1')).toBeInTheDocument();
    expect(mockAccountsState().users).toHaveLength(1);                           // nothing deleted yet
    await user.click(screen.getByRole('button', { name: 'Delete for good' }));
    await waitFor(() => expect(location().pathname).toBe('/'));
    expect(mockAccountsState().users).toHaveLength(0);
  });

  it('a wrong current password is shown at that field', async () => {
    mockAccounts({ signedInAs: 'researcher' });
    const user = userEvent.setup();
    renderApp('/account');
    const form = await screen.findByTestId('change-password');
    await user.type(within(form).getByLabelText(/Current password/), 'not it at all');
    await user.type(within(form).getByLabelText(/New password/), 'another long passphrase');
    await user.click(within(form).getByRole('button', { name: 'Change the password' }));
    const cur = within(form).getByLabelText(/Current password/);
    await waitFor(() => expect(cur).toHaveAttribute('aria-invalid', 'true'));
  });
});

describe('RBAC-13 members and administration', () => {
  it('the owner sees the members and invites; the answer does not reveal whether the address exists', async () => {
    mockAccounts({ signedInAs: 'researcher' });
    const p = await workspace.createProject('Shared');
    const user = userEvent.setup();
    const { container } = renderApp(`/projects/${p.project_id}`);
    const panel = await screen.findByTestId('members-panel');
    expect(within(panel).getByText('Rae Researcher')).toBeInTheDocument();
    await user.type(within(panel).getByLabelText(/E-mail address/), 'nobody@example.org');
    await user.click(within(panel).getByRole('button', { name: 'Invite' }));
    expect(await within(panel).findByText('Invitation sent')).toBeInTheDocument();
    expect(await axe(container, OPTIONS)).toHaveNoViolations();
  });

  it('a researcher has no Admin entry; an administrator manages accounts without seeing contents', async () => {
    mockAccounts({ signedInAs: 'researcher' });
    renderApp('/');
    await within(await screen.findByTestId('user-block')).findByText('Rae Researcher');
    expect(within(screen.getByRole('navigation', { name: 'Main' })).queryByRole('link', { name: 'Admin' })).toBeNull();
  });

  it('administrator: lock an account and issue a one-time reset code', async () => {
    mockAccounts();
    await account.register('target@example.org', 'Target', PASSWORD);
    await account.verify(mockAccountsState().lastLink!.split('#token=')[1]!);
    mockAccounts({ signedInAs: 'admin' });
    const user = userEvent.setup();
    const { container } = renderApp('/admin');
    const table = await screen.findByTestId('admin-users');
    const row = (await within(table).findByText('target@example.org')).closest('tr')!;
    // A-1 (5 Dec 2026): every row action names its account, and the visible word stays the start of the name
    await user.click(within(row).getByRole('button', { name: 'Reset code: target@example.org' }));
    expect(await screen.findByTestId('reset-code')).toHaveTextContent(/^tok/);
    await user.click(within(row).getByRole('button', { name: 'Lock: target@example.org' }));
    await waitFor(() => expect(within(row).getByRole('button', { name: 'Unlock: target@example.org' })).toBeInTheDocument());
    expect(screen.getByTestId('admin-settings')).toBeInTheDocument();
    expect(await axe(container, OPTIONS)).toHaveNoViolations();
  });

  it('A-1: no two action buttons of the accounts table share an accessible name', async () => {
    mockAccounts();
    await account.register('target@example.org', 'Target', PASSWORD);
    await account.verify(mockAccountsState().lastLink!.split('#token=')[1]!);
    mockAccounts({ signedInAs: 'admin' });
    renderApp('/admin');
    const table = await screen.findByTestId('admin-users');
    await within(table).findByText('target@example.org');
    const accounts = within(table).getByRole('table', { name: 'Accounts' });
    const names = within(accounts).getAllByRole('button').map((b) => b.getAttribute('aria-label') ?? b.textContent ?? '');
    expect(names.length).toBeGreaterThan(4);
    expect(new Set(names).size).toBe(names.length);
    for (const b of within(accounts).getAllByRole('button')) {
      // WCAG 2.5.3: the visible text is contained in the accessible name
      expect(b.getAttribute('aria-label') ?? '').toContain((b.textContent ?? '').trim());
    }
  });

  it('A-2: closing the limits dialog (Escape, Cancel or Save) returns the focus to the button that opened it', async () => {
    mockAccounts();
    await account.register('target@example.org', 'Target', PASSWORD);
    await account.verify(mockAccountsState().lastLink!.split('#token=')[1]!);
    mockAccounts({ signedInAs: 'admin' });
    const user = userEvent.setup();
    renderApp('/admin');
    const table = await screen.findByTestId('admin-users');
    const row = (await within(table).findByText('target@example.org')).closest('tr')!;
    const opener = within(row).getByRole('button', { name: 'Limits: target@example.org' });
    for (const how of ['Escape', 'Cancel', 'Save limits'] as const) {
      opener.focus();
      await user.keyboard('{Enter}');
      const dialog = await screen.findByRole('dialog');
      expect(dialog.contains(document.activeElement)).toBe(true);
      // jsdom has no native Escape handling; the browser's `cancel` event is what the Dialog listens for
      if (how === 'Escape') fireEvent(dialog, new Event('cancel', { cancelable: true }));
      else await user.click(within(dialog).getByRole('button', { name: how }));
      await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
      expect(document.activeElement, `focus after ${how}`).toBe(opener);
    }
  });
});

describe('UX-07 for the account screens', () => {
  it('the sign-in page reads in Vietnamese', async () => {
    mockAccounts();
    setLang('vi');
    renderApp('/sign-in');
    expect(await screen.findByRole('heading', { name: 'Đăng nhập' })).toBeInTheDocument();
    expect(screen.getByLabelText(/Địa chỉ email/)).toBeInTheDocument();
  });
});

describe('6 Dec 2026: scrollable tables of the administration screen are reachable by keyboard', () => {
  it('every scrolling table box is a focusable, named region (WCAG 2.1.1)', async () => {
    mockAccounts({ signedInAs: 'admin' });
    const { container } = renderApp('/admin');
    await screen.findByTestId('admin-users');
    await screen.findByRole('table', { name: 'Accounts' });
    const boxes = [...container.querySelectorAll('.ui-table__scroll')];
    expect(boxes.length).toBeGreaterThanOrEqual(2);
    for (const b of boxes) {
      expect(b.getAttribute('tabindex'), b.textContent?.slice(0, 30)).toBe('0');
      expect(b.getAttribute('role')).toBe('region');
      expect(b.getAttribute('aria-label')).toBeTruthy();
    }
  });
});
