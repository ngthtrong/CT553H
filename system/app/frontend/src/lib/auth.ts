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
