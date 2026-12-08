import { useQuery, useQueryClient } from '@tanstack/react-query';
import { account } from '../api/client';
import { ApiError } from '../api/errors';
import type { AuthMe } from '../api/types';

/**
 * Who is using the interface (block D). In the local mode the answer is always the local operator and nothing in
 * the interface changes; in the accounts mode it is the signed-in account, or a guest.
 */
export type Me =
  | { kind: 'local'; me: AuthMe }
  | { kind: 'user'; me: AuthMe }
  | { kind: 'guest' };

export function useMe(): { data: Me | undefined; isPending: boolean; error: unknown } {
  const q = useQuery({
    queryKey: ['me'],
    queryFn: async ({ signal }): Promise<Me> => {
      try {
        const me = await account.me(signal);
        return me.mode === 'local' ? { kind: 'local', me } : { kind: 'user', me };
      } catch (e) {
        if (e instanceof ApiError && e.code === 'AUTH_REQUIRED') return { kind: 'guest' };
        throw e;
      }
    },
    retry: false,
    staleTime: 60_000,
  });
  return { data: q.data, isPending: q.isPending, error: q.error };
}

export const isAccounts = (me: Me | undefined) => me !== undefined && me.kind !== 'local';
export const isGuest = (me: Me | undefined) => me?.kind === 'guest';
export const isAdmin = (me: Me | undefined) => me !== undefined && (me.kind === 'local' || (me.kind === 'user' && me.me.role === 'admin'));

/** The administrator's role in the accounts mode; the local operator is administrator too but has no account. */
export const isAccountAdmin = (me: Me | undefined) => me?.kind === 'user' && me.me.role === 'admin';

const LANDING_KEY = 'df.landing';
/**
 * Where an administrator lands (plan-admin-console D2-A): on the console, unless they chose the workspace earlier in
 * this browser session. The choice lives in sessionStorage only, so a new session starts on the console again.
 */
export function prefersWorkspace(): boolean {
  try { return window.sessionStorage.getItem(LANDING_KEY) === 'workspace'; } catch { return false; }
}
export function rememberLanding(choice: 'workspace' | 'console'): void {
  try {
    if (choice === 'workspace') window.sessionStorage.setItem(LANDING_KEY, 'workspace');
    else window.sessionStorage.removeItem(LANDING_KEY);
  } catch { /* storage is a convenience */ }
}
/** The page that follows signing in when no return path was given: one function, so every entry agrees. */
export function homeForRole(mode: string, role: string): string {
  return mode === 'accounts' && role === 'admin' && !prefersWorkspace() ? '/admin' : '/';
}
export function homeFor(me: Me | undefined): string {
  return me?.kind === 'user' ? homeForRole(me.me.mode, me.me.role) : '/';
}

/** After signing in or out, everything cached may belong to someone else: start again from the server. */
export function useResetSession(): () => Promise<void> {
  const qc = useQueryClient();
  return async () => {
    qc.clear();
    await qc.invalidateQueries({ queryKey: ['me'] });
  };
}

/**
 * The page to return to after signing in: only a path of this application. An absolute URL, a protocol-relative
 * `//host`, a backslash trick or anything that is not a plain path falls back to the home page (no open redirect).
 */
export function safeReturnPath(next: string | null | undefined): string {
  if (!next || !next.startsWith('/') || next.startsWith('//') || next.includes('\\')) return '/';
  if (/^\/[^/]*:/.test(next) || [...next].some((c) => c.charCodeAt(0) < 0x20 || c.charCodeAt(0) === 0x7f)) return '/';
  if (/^\/(sign-in|register|verify|reset-password|forgot-password)\b/.test(next)) return '/';
  return next;
}

/** Pages a guest may open in the accounts mode (UC-19); everything else sends them to sign in. */
export function guestMayOpen(pathname: string): boolean {
  return /^\/($|sign-in$|register$|verify$|forgot-password$|reset-password$|model(\/.*)?$|sources$|about$|privacy$|terms$|result\/uniprot\/[^/]+\/\d+$)/.test(pathname);
}

/** The token of an e-mail link travels in the fragment (`#token=…`), which the browser never sends to a server. */
export function tokenFromHash(hash: string): string | null {
  const m = /(?:^#|&)token=([A-Za-z0-9_-]{43})(?:&|$)/.exec(hash);
  return m ? m[1]! : null;
}
