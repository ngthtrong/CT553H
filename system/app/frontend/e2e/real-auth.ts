import { chmodSync, mkdirSync, readFileSync, unlinkSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { parseEnv } from 'node:util';
import { request, type FullConfig } from '@playwright/test';

/**
 * Global setup of the real-backend suite (E2E_REAL=1). Since 2 Dec 2026 the local Docker stack runs in the accounts
 * mode (DF_AUTH_MODE=accounts): the suite signs in once with a test account and every page and API request reuses
 * that session. The address and password come from E2E_EMAIL / E2E_PASSWORD only — never from the repository. In the
 * local mode (`make docker-up-local`, or the host dev server) nobody signs in and only the onboarding flag is stored.
 */
export function loadE2ECredentials(env: NodeJS.ProcessEnv = process.env): { email: string | undefined; password: string | undefined } {
  const envFile = env.E2E_ENV_FILE;
  if (envFile) {
    let contents: string;
    try {
      contents = readFileSync(envFile, 'utf8');
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw new Error('could not read E2E environment file');
      contents = '';
    }
    const fromFile = parseEnv(contents);
    // Explicitly set values, including an empty string, win. Only the two credential keys are consumed.
    if (env.E2E_EMAIL === undefined && fromFile.E2E_EMAIL !== undefined) env.E2E_EMAIL = fromFile.E2E_EMAIL;
    if (env.E2E_PASSWORD === undefined && fromFile.E2E_PASSWORD !== undefined) env.E2E_PASSWORD = fromFile.E2E_PASSWORD;
  }
  return { email: env.E2E_EMAIL, password: env.E2E_PASSWORD };
}

export function removeSessionFile(path: string): void {
  try {
    unlinkSync(path);
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error;
  }
}

export function writePrivateSessionState(path: string, state: unknown): void {
  const dir = dirname(path);
  mkdirSync(dir, { recursive: true, mode: 0o700 });
  chmodSync(dir, 0o700);
  writeFileSync(path, JSON.stringify(state), { flag: 'wx', mode: 0o600 });
  chmodSync(path, 0o600);
}

export default async function realAuth(config: FullConfig): Promise<() => void> {
  const baseURL = config.projects[0]!.use.baseURL!;
  const sessionState = config.projects[0]!.use.storageState;
  if (typeof sessionState !== 'string') throw new Error('real E2E session state path was not configured');
  const origin = new URL(baseURL).origin;
  const api = await request.newContext({ baseURL });
  let disposed = false;
  try {
    // A guest of the accounts mode gets 401 AUTH_REQUIRED; the local mode answers with its single operator.
    const me = await api.get('/v1/auth/me');
    const accounts = me.status() === 401 || ((await me.json()) as { mode: string }).mode === 'accounts';
    if (accounts) {
      const { email, password } = loadE2ECredentials();
      if (!email || !password) {
        throw new Error('The stack runs in the accounts mode: set E2E_EMAIL and E2E_PASSWORD (a test account, kept outside the repository).');
      }
      const r = await api.post('/v1/auth/login', { data: { email, password } });
      if (r.status() !== 200) throw new Error(`sign-in of the e2e account failed: HTTP ${r.status()}`);
    }
    const state = await api.storageState();
    await api.dispose();
    disposed = true;
    state.origins = [{ origin, localStorage: [{ name: 'df-onboarding-done', value: '1' }] }];
    // The file holds an account session. The directory and file are private even with a permissive umask.
    writePrivateSessionState(sessionState, state);
  } catch (error) {
    // Playwright may not invoke a teardown when global setup fails.
    removeSessionFile(sessionState);
    throw error;
  } finally {
    if (!disposed) await api.dispose();
  }
  // Playwright treats the function returned by global setup as this run's global teardown.
  return () => removeSessionFile(sessionState);
}
