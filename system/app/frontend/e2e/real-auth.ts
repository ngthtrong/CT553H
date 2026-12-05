import { chmodSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { request, type FullConfig } from '@playwright/test';

/**
 * Global setup of the real-backend suite (E2E_REAL=1). Since 2 Dec 2026 the local Docker stack runs in the accounts
 * mode (DF_AUTH_MODE=accounts): the suite signs in once with a test account and every page and API request reuses
 * that session. The address and password come from E2E_EMAIL / E2E_PASSWORD only — never from the repository. In the
 * local mode (`make docker-up-local`, or the host dev server) nobody signs in and only the onboarding flag is stored.
 */
export const REAL_STATE = 'test-results/.auth/real-state.json';

export default async function realAuth(config: FullConfig): Promise<void> {
  const baseURL = config.projects[0]!.use.baseURL!;
  const origin = new URL(baseURL).origin;
  const api = await request.newContext({ baseURL });
  try {
    // A guest of the accounts mode gets 401 AUTH_REQUIRED; the local mode answers with its single operator.
    const me = await api.get('/v1/auth/me');
    const accounts = me.status() === 401 || ((await me.json()) as { mode: string }).mode === 'accounts';
    if (accounts) {
      const email = process.env.E2E_EMAIL;
      const password = process.env.E2E_PASSWORD;
      if (!email || !password) {
        throw new Error('The stack runs in the accounts mode: set E2E_EMAIL and E2E_PASSWORD (a test account, kept outside the repository).');
      }
      const r = await api.post('/v1/auth/login', { data: { email, password } });
      if (r.status() !== 200) throw new Error(`sign-in of the e2e account failed: HTTP ${r.status()}`);
    }
    const state = await api.storageState();
    state.origins = [{ origin, localStorage: [{ name: 'df-onboarding-done', value: '1' }] }];
    // The file holds the session cookie of an administrator account: owner-only, and tightened even if an earlier
    // run created it with the default mode (security review of 5 Dec 2026). It is git-ignored with test-results/.
    mkdirSync(dirname(REAL_STATE), { recursive: true, mode: 0o700 });
    writeFileSync(REAL_STATE, JSON.stringify(state), { mode: 0o600 });
    chmodSync(REAL_STATE, 0o600);
  } finally {
    await api.dispose();
  }
}
