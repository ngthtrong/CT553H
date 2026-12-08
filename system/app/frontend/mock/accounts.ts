/**
 * Accounts in the mock API (block D, D5): a single-browser imitation of DF_AUTH_MODE=accounts so the screens can be
 * developed and tested without the backend. It follows the contract of openapi.yaml (tag `accounts`) loosely and is
 * NOT a security model: one browser, one "current" account held in memory, no cookie.
 *
 * The mode starts as `local`, which answers like the real local mode (every account route 404 but `me`). A test or a
 * Playwright spec switches it with `POST /__mock/mode {"mode": "accounts"}` and reads the last e-mail link with
 * `GET /__mock/outbox` — both exist only in the mock.
 */
import type { MockResponse } from './handler';

type Deps = {
  ok: (body: unknown, headers?: Record<string, string>, status?: number) => MockResponse;
  err: (status: number, code: string, message: string, field?: string | null) => MockResponse;
};

interface User { user_id: string; email: string; display_name: string; password: string; role: 'researcher' | 'admin'; state: 'pending' | 'active' | 'locked'; token: string | null; created_at: string; last_seen_at: string | null }
interface Membership { project_id: string; project_name: string; user_id: string; role: 'editor' | 'viewer'; state: 'pending' | 'active'; created_at: string; accepted_at: string | null }

let mode: 'local' | 'accounts' = 'local';
let users: User[] = [];
let current: string | null = null;
let lastLink: string | null = null;
let members: Membership[] = [];
const sessionCount = new Map<string, number>();     // live sessions per account, for the console's Sessions page
let settings = { account_cap: 50, default_quota: { max_projects: 10, max_jobs_per_day: 20, max_items_per_job: 100, max_storage_bytes: 104857600 } };
const audit: { event_id: number; at: string; actor_id: string | null; action: string; target_id: string | null; detail: null }[] = [];
export const DEMO_TILE = { uniprot_id: 'A6NMZ7', tile_index: 28 };

export function resetAccounts(): void {
  mode = 'local';
  users = [];
  current = null;
  lastLink = null;
  members = [];
  sessionCount.clear();
  audit.length = 0;
  settings = { account_cap: 50, default_quota: { max_projects: 10, max_jobs_per_day: 20, max_items_per_job: 100, max_storage_bytes: 104857600 } };
}

/** For Vitest: switch the mode, optionally signed in as a fresh account of the given role. */
export function mockAccounts(opts: { signedInAs?: 'researcher' | 'admin' } = {}): User | null {
  mode = 'accounts';
  if (!opts.signedInAs) return null;
  const u = addUser(`${opts.signedInAs}@example.org`, opts.signedInAs === 'admin' ? 'Ada Admin' : 'Rae Researcher', 'correct horse battery staple', opts.signedInAs, 'active');
  current = u.user_id;
  sessionCount.set(u.user_id, 1);
  return u;
}

export function mockAccountsState() {
  return { mode, current, lastLink, users: users.map((u) => ({ ...u })) };
}

let counter = 0;
function uuid(): string {
  counter += 1;
  return `00000000-0000-4000-8000-${String(counter).padStart(12, '0')}`;
}
function token(): string {
  counter += 1;
  return (`tok${counter}`.padEnd(43, 'x')).slice(0, 43);
}
const now = () => new Date().toISOString();

function addUser(email: string, name: string, password: string, role: User['role'], state: User['state']): User {
  const u: User = { user_id: uuid(), email: email.toLowerCase(), display_name: name, password, role, state, token: null, created_at: now(), last_seen_at: null };
  users.push(u);
  return u;
}

const me = () => users.find((u) => u.user_id === current) ?? null;
const meBody = (u: User) => ({ mode: 'accounts', user_id: u.user_id, email: u.email, display_name: u.display_name, role: u.role });
const ACCEPTED = { status: 'accepted', message: 'If this address can be used, a message with a link is on its way. Check your inbox.' };

function parse(body: string): Record<string, unknown> {
  try { return JSON.parse(body || '{}') as Record<string, unknown>; } catch { return {}; }
}

/** Routes a guest may call in the accounts mode (mirrors api/access.py, coarsely). */
function guestAllowed(m: string, path: string, body: string): boolean {
  if (path === '/healthz' || path.startsWith('/v1/models') || path.startsWith('/v1/sources') || path === '/v1/demo') return true;
  if (/^\/v1\/auth\/(register|verify|login|logout|password-reset(\/confirm)?)$/.test(path)) return true;
  if (path === '/v1/predict' && m === 'POST') {
    const b = parse(body);
    return b.uniprot_id === DEMO_TILE.uniprot_id && b.tile_index === DEMO_TILE.tile_index && !('sequence' in b) && !b.override_domain && !b.model_id;
  }
  const tile = /^\/v1\/proteins\/([^/]+)\/tiles\/(\d+)\/(measured|clinvar|features)$/.exec(path);
  if (tile) return tile[1] === DEMO_TILE.uniprot_id && Number(tile[2]) === DEMO_TILE.tile_index;
  if (/^\/v1\/proteins\/([^/]+)\/(tiles|structure(\/file)?)$/.test(path)) return path.split('/')[3] === DEMO_TILE.uniprot_id;
  return false;
}

export function handleAccounts(m: string, url: URL, body: string, d: Deps): MockResponse | null {
  const path = url.pathname;
  // mock control (not part of the API)
  if (path === '/__mock/mode' && m === 'POST') {
    const b = parse(body);
    if (b.mode === 'accounts' || b.mode === 'local') { resetAccounts(); mode = b.mode; }
    return d.ok({ mode });
  }
  if (path === '/__mock/outbox' && m === 'GET') return d.ok({ link: lastLink });

  if (path === '/v1/demo' && m === 'GET') return d.ok({ tiles: mode === 'accounts' ? [DEMO_TILE] : [] });
  if (path === '/v1/auth/me' && m === 'GET') {
    if (mode === 'local') return d.ok({ mode: 'local', user_id: null, email: null, display_name: 'Local operator', role: 'local_operator' });
    const u = me();
    return u ? d.ok(meBody(u)) : d.err(401, 'AUTH_REQUIRED', 'Sign in to continue.');
  }
  const accountRoute = path.startsWith('/v1/auth/') || /^\/v1\/projects\/[^/]+\/members/.test(path)
    || (path.startsWith('/v1/admin/') && !['/v1/admin/status', '/v1/admin/registry/reload'].includes(path));
  if (mode === 'local') return accountRoute ? d.err(404, 'INVALID_REQUEST', 'No such route.') : null;

  // accounts mode: guests reach only what api/access.py lets them
  const u = me();
  if (!u && !guestAllowed(m, path, body)) return d.err(401, 'AUTH_REQUIRED', 'Sign in to continue.');
  if (path.startsWith('/v1/runs')) return d.err(404, 'INVALID_REQUEST', 'No such route.');
  if (path.startsWith('/v1/admin/') && u && u.role !== 'admin') return d.err(403, 'FORBIDDEN', 'This needs an administrator account.');
  const b = parse(body);

  switch (`${m} ${path}`) {
    case 'POST /v1/auth/register': {
      const email = String(b.email ?? '').trim().toLowerCase();
      if (!/^[^@\s]+@[^@\s]+$/.test(email)) return d.err(422, 'INVALID_REQUEST', '"email" must be an e-mail address.', 'email');
      if (String(b.password ?? '').length < 12) return d.err(422, 'WEAK_PASSWORD', 'The password must have at least 12 characters.', 'password');
      if (String(b.password).toLowerCase().includes('password')) return d.err(422, 'WEAK_PASSWORD', 'This password is on the list of common passwords; choose another.', 'password');
      if (users.length >= settings.account_cap) return d.err(403, 'REGISTRATION_CLOSED', 'Registration is closed for now: this demo has reached its number of accounts.');
      if (!users.some((x) => x.email === email)) {
        const nu = addUser(email, String(b.display_name ?? ''), String(b.password), 'researcher', 'pending');
        nu.token = token();
        lastLink = `/verify#token=${nu.token}`;
      }
      return d.ok(ACCEPTED, {}, 202);
    }
    case 'POST /v1/auth/verify': {
      const x = users.find((y) => y.token && y.token === b.token && y.state === 'pending');
      if (!x) return d.err(400, 'INVALID_TOKEN', 'This link is not valid any more. Ask for a new one.', 'token');
      x.state = 'active';
      x.token = null;
      return { status: 204, headers: {}, body: '' };
    }
    case 'POST /v1/auth/login': {
      const x = users.find((y) => y.email === String(b.email ?? '').trim().toLowerCase());
      if (!x || x.password !== b.password || x.state !== 'active') {
        return d.err(401, 'INVALID_CREDENTIALS', 'The e-mail address or password is not right, the address is not confirmed yet, or the account is locked for a while.');
      }
      current = x.user_id;
      sessionCount.set(x.user_id, (sessionCount.get(x.user_id) ?? 0) + 1);
      x.last_seen_at = now();
      audit.unshift({ event_id: audit.length + 1, at: now(), actor_id: x.user_id, action: 'login', target_id: x.user_id, detail: null });
      return d.ok(meBody(x));
    }
    case 'POST /v1/auth/logout':
      current = null;
      return { status: 204, headers: {}, body: '' };
    case 'POST /v1/auth/password': {
      if (!u) return d.err(401, 'AUTH_REQUIRED', 'Sign in to continue.');
      if (b.current_password !== u.password) return d.err(401, 'INVALID_CREDENTIALS', 'The current password is not right.', 'current_password');
      if (String(b.new_password ?? '').length < 12) return d.err(422, 'WEAK_PASSWORD', 'The password must have at least 12 characters.', 'new_password');
      u.password = String(b.new_password);
      return { status: 204, headers: {}, body: '' };
    }
    case 'POST /v1/auth/password-reset': {
      const x = users.find((y) => y.email === String(b.email ?? '').trim().toLowerCase() && y.state === 'active');
      if (x) { x.token = token(); lastLink = `/reset-password#token=${x.token}`; }
      return d.ok(ACCEPTED, {}, 202);
    }
    case 'POST /v1/auth/password-reset/confirm': {
      const x = users.find((y) => y.token && y.token === b.token && y.state === 'active');
      if (!x) return d.err(400, 'INVALID_TOKEN', 'This link is not valid any more. Ask for a new one.', 'token');
      if (String(b.new_password ?? '').length < 12) return d.err(422, 'WEAK_PASSWORD', 'The password must have at least 12 characters.', 'new_password');
      x.password = String(b.new_password);
      x.token = null;
      if (current === x.user_id) current = null;
      return { status: 204, headers: {}, body: '' };
    }
    case 'DELETE /v1/auth/me': {
      if (!u) return d.err(401, 'AUTH_REQUIRED', 'Sign in to continue.');
      if (b.password !== u.password) return d.err(401, 'INVALID_CREDENTIALS', 'The password is not right.', 'password');
      if (url.searchParams.get('confirm') !== 'true') {
        return { status: 409, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code: 'CONFIRMATION_REQUIRED', message: 'Deleting the account cannot be undone. Repeat with confirm=true to delete it.', field: null, dependencies: { projects_transferred: 0, projects_deleted: 1, memberships: 0 } }) };
      }
      users = users.filter((y) => y.user_id !== u.user_id);
      current = null;
      return { status: 204, headers: {}, body: '' };
    }
    case 'GET /v1/auth/usage':
      return d.ok({ limits: settings.default_quota, usage: { projects: 1, jobs_today: 0, storage_bytes: 2048 } });
    case 'GET /v1/auth/invitations':
      return d.ok({ items: members.filter((x) => x.user_id === u?.user_id && x.state === 'pending').map((x) => ({ project_id: x.project_id, project_name: x.project_name, role: x.role, invited_by: 'Rae Researcher', invited_at: x.created_at })) });
    case 'GET /v1/admin/users': {
      const q = (url.searchParams.get('q') ?? '').trim().toLowerCase();
      const st = url.searchParams.get('state');
      const ro = url.searchParams.get('role');
      const off = Number(url.searchParams.get('offset') ?? 0);
      const lim = Number(url.searchParams.get('limit') ?? 50);
      const hit = users.filter((x) => (!q || x.email.includes(q) || x.display_name.toLowerCase().includes(q)) && (!st || x.state === st) && (!ro || x.role === ro));
      return d.ok({ items: hit.slice(off, off + lim).map((x) => ({ user_id: x.user_id, email: x.email, display_name: x.display_name, role: x.role, state: x.state, created_at: x.created_at, last_seen_at: x.last_seen_at, locked_until: null, projects_owned: 0, memberships: 0, jobs_today: 0, storage_bytes: 0 })), total: hit.length, offset: off, limit: lim });
    }
    case 'GET /v1/admin/audit': {
      const act = url.searchParams.get('action');
      const off = Number(url.searchParams.get('offset') ?? 0);
      const lim = Number(url.searchParams.get('limit') ?? 50);
      const hit = audit.filter((e) => !act || e.action === act);
      return d.ok({ items: hit.slice(off, off + lim), total: hit.length, offset: off, limit: lim });
    }
    case 'GET /v1/admin/sessions': {
      const off = Number(url.searchParams.get('offset') ?? 0);
      const lim = Number(url.searchParams.get('limit') ?? 50);
      const rows = users.filter((x) => (sessionCount.get(x.user_id) ?? 0) > 0);
      return d.ok({ items: rows.slice(off, off + lim).map((x) => ({ user_id: x.user_id, email: x.email, display_name: x.display_name, sessions: sessionCount.get(x.user_id) ?? 0, oldest_created_at: x.created_at, last_seen_at: x.last_seen_at ?? x.created_at })), total: rows.length, offset: off, limit: lim, sessions_total: rows.reduce((n, x) => n + (sessionCount.get(x.user_id) ?? 0), 0) });
    }
    case 'GET /v1/admin/usage': {
      const n = Math.min(90, Math.max(1, Number(url.searchParams.get('days') ?? 14)));
      const days = Array.from({ length: n }, (_, i) => {
        const day = new Date(Date.now() - (n - 1 - i) * 86_400_000).toISOString().slice(0, 10);
        const last = i === n - 1;
        return { date: day, jobs: last ? 2 : 0, registrations: last ? users.length : 0, verified: last ? users.length : 0, logins: last ? audit.filter((e) => e.action === 'login').length : 0, failed_logins: 0, lockouts: 0, deletions: 0 };
      });
      const by_state: Record<string, number> = {};
      for (const x of users) by_state[x.state] = (by_state[x.state] ?? 0) + 1;
      return d.ok({ days, accounts: { by_state, administrators: users.filter((x) => x.role === 'admin').length, cap: settings.account_cap } });
    }
    case 'GET /v1/admin/mail':
      return d.ok({ backend: 'outbox', smtp_configured: false, waiting: 0, retrying: 0, stuck: 0, sent_24h: 0, oldest_waiting_seconds: null, waiting_by_template: {}, errors: {} });
    case 'GET /v1/admin/settings':
      return d.ok(settings);
    case 'PUT /v1/admin/settings':
      settings = b as typeof settings;
      return d.ok(settings);
    default:
      break;
  }
  const inv = /^\/v1\/auth\/invitations\/([^/]+)\/(accept|decline)$/.exec(path);
  if (inv && m === 'POST') {
    const x = members.find((y) => y.project_id === inv[1] && y.user_id === u?.user_id && y.state === 'pending');
    if (!x) return d.err(404, 'PROJECT_NOT_FOUND', 'No project has this id.');
    if (inv[2] === 'accept') { x.state = 'active'; x.accepted_at = now(); } else members = members.filter((y) => y !== x);
    return { status: 204, headers: {}, body: '' };
  }
  const adminUser = /^\/v1\/admin\/users\/([^/]+)(\/quota|\/reset-code|\/sessions)?$/.exec(path);
  if (adminUser) {
    const x = users.find((y) => y.user_id === adminUser[1]);
    if (!x) return d.err(404, 'INVALID_REQUEST', 'No account has this id.', 'user_id');
    if (!adminUser[2] && m === 'PATCH') {
      if (x.user_id === u?.user_id) return d.err(409, 'INVALID_REQUEST', 'An administrator cannot lock or demote themself.');
      if (b.state === 'locked' || b.state === 'active') x.state = b.state;
      if (b.role === 'admin' || b.role === 'researcher') x.role = b.role;
      return d.ok({ user_id: x.user_id, email: x.email, display_name: x.display_name, role: x.role, state: x.state, created_at: x.created_at, last_seen_at: x.last_seen_at, locked_until: null, projects_owned: 0, memberships: 0, jobs_today: 0, storage_bytes: 0 });
    }
    if (adminUser[2] === '/quota' && m === 'PUT') return d.ok({ limits: { ...settings.default_quota, ...Object.fromEntries(Object.entries(b).filter(([, v]) => v !== null)) }, usage: { projects: 0, jobs_today: 0, storage_bytes: 0 } });
    if (adminUser[2] === '/sessions' && m === 'DELETE') {
      if (x.user_id === u?.user_id) return d.err(409, 'INVALID_REQUEST', 'An administrator cannot revoke their own sessions here; sign out instead.');
      const n = sessionCount.get(x.user_id) ?? 0;
      sessionCount.delete(x.user_id);
      audit.unshift({ event_id: audit.length + 1, at: now(), actor_id: u?.user_id ?? null, action: 'sessions_revoked', target_id: x.user_id, detail: null });
      return d.ok({ revoked: n });
    }
    if (adminUser[2] === '/reset-code' && m === 'POST') { x.token = token(); return d.ok({ token: x.token, expires_at: new Date(Date.now() + 3600_000).toISOString() }, {}, 201); }
  }
  const mem = /^\/v1\/projects\/([^/]+)\/members(?:\/([^/]+))?$/.exec(path);
  if (mem && u) {
    const pid = mem[1]!;
    const list = members.filter((x) => x.project_id === pid);
    if (!mem[2] && m === 'GET') {
      return d.ok({ my_role: 'owner', items: [
        { user_id: u.user_id, display_name: u.display_name, email: u.email, role: 'owner', state: 'active', invited_at: null, accepted_at: null },
        ...list.map((x) => { const v = users.find((y) => y.user_id === x.user_id)!; return { user_id: x.user_id, display_name: v.display_name, email: v.email, role: x.role, state: x.state, invited_at: x.created_at, accepted_at: x.accepted_at }; }),
      ] });
    }
    if (!mem[2] && m === 'POST') {
      const x = users.find((y) => y.email === String(b.email ?? '').toLowerCase() && y.state === 'active');
      if (x && x.user_id !== u.user_id && !list.some((y) => y.user_id === x.user_id)) {
        members.push({ project_id: pid, project_name: 'Shared project', user_id: x.user_id, role: b.role === 'editor' ? 'editor' : 'viewer', state: 'pending', created_at: now(), accepted_at: null });
      }
      return d.ok({ status: 'accepted', message: 'If this address has an account, it has an invitation to accept after signing in.' }, {}, 202);
    }
    const x = list.find((y) => y.user_id === mem[2]);
    if (mem[2] && !x) return d.err(404, 'INVALID_REQUEST', 'This account is not a member of the project.', 'user_id');
    if (x && m === 'PATCH') { x.role = b.role === 'editor' ? 'editor' : 'viewer'; const v = users.find((y) => y.user_id === x.user_id)!; return d.ok({ user_id: x.user_id, display_name: v.display_name, email: v.email, role: x.role, state: x.state, invited_at: x.created_at, accepted_at: x.accepted_at }); }
    if (x && m === 'DELETE') { members = members.filter((y) => y !== x); return { status: 204, headers: {}, body: '' }; }
  }
  return null;
}
