import { mkdtempSync, readFileSync, rmSync, writeFileSync, chmodSync, existsSync, mkdirSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { afterEach, describe, expect, it } from 'vitest';
import { loadE2ECredentials, removeSessionFile, writePrivateSessionState } from '../e2e/real-auth';

const temporary: string[] = [];
const frontendDir = resolve(dirname(fileURLToPath(import.meta.url)), '..');
function tempDir() {
  const dir = mkdtempSync(join(tmpdir(), 'df-e2e-harness-'));
  temporary.push(dir);
  return dir;
}
afterEach(() => temporary.splice(0).forEach((dir) => rmSync(dir, { recursive: true, force: true })));

describe('real E2E auth harness', () => {
  it('parses credentials as dotenv data without execution and keeps explicit empty env values', () => {
    const dir = tempDir();
    const sentinel = join(dir, 'executed');
    const envFile = join(dir, 'credentials.env');
    writeFileSync(envFile, [
      'E2E_EMAIL=" researcher+e2e@example.test "',
      `E2E_PASSWORD="p #! 'quoted' $(touch ${sentinel})"`,
      '',
      'OTHER_SETTING=ignored',
    ].join('\n'));
    const env: NodeJS.ProcessEnv = { E2E_EMAIL: '', E2E_ENV_FILE: envFile };

    expect(loadE2ECredentials(env)).toEqual({ email: '', password: `p #! 'quoted' $(touch ${sentinel})` });
    expect(env.OTHER_SETTING).toBeUndefined();
    expect(existsSync(sentinel)).toBe(false);
  });

  it('uses the missing-file ENOENT fallback but rejects other read failures', () => {
    const dir = tempDir();
    const env: NodeJS.ProcessEnv = { E2E_ENV_FILE: join(dir, 'missing.env') };
    expect(loadE2ECredentials(env)).toEqual({ email: undefined, password: undefined });
    expect(() => loadE2ECredentials({ E2E_ENV_FILE: dir })).toThrow('could not read E2E environment file');
  });

  it('removes only its session file, leaving sibling session and diagnostic artifacts intact', () => {
    const dir = tempDir();
    const own = join(dir, 'run-session.json');
    const sibling = join(dir, 'other-run-session.json');
    const trace = join(dir, 'trace.zip');
    writeFileSync(own, '{}');
    writeFileSync(sibling, '{}');
    writeFileSync(trace, 'diagnostic');

    removeSessionFile(own);

    expect(existsSync(own)).toBe(false);
    expect(readFileSync(sibling, 'utf8')).toBe('{}');
    expect(readFileSync(trace, 'utf8')).toBe('diagnostic');
  });

  it('writes the session beneath a private directory with owner-only file mode', () => {
    const dir = tempDir();
    const authDir = join(dir, '.auth');
    const state = join(authDir, 'session.json');
    writePrivateSessionState(state, { cookies: [{ name: 'session', value: 'synthetic' }] });

    expect(statSync(authDir).mode & 0o777).toBe(0o700);
    expect(statSync(state).mode & 0o777).toBe(0o600);
    expect(JSON.parse(readFileSync(state, 'utf8'))).toEqual({ cookies: [{ name: 'session', value: 'synthetic' }] });
  });

  it('passes the external env file as data through make docker-e2e without sourcing it', () => {
    const dir = tempDir();
    const bin = join(dir, 'bin');
    mkdirSync(bin);
    const envFile = join(dir, 'test env.env');
    const sentinel = join(dir, 'sourced');
    const capture = join(dir, 'capture.json');
    writeFileSync(envFile, `E2E_EMAIL="x+tag@example.test"\nE2E_PASSWORD="$(touch ${sentinel}) ' # !"\n`);
    const shim = join(bin, 'npx');
    writeFileSync(shim, `#!/usr/bin/env -S node --experimental-strip-types
import { writeFileSync } from 'node:fs';
const { loadE2ECredentials } = await import(${JSON.stringify(resolve(frontendDir, 'e2e/real-auth.ts'))});
writeFileSync(process.env.E2E_TEST_CAPTURE, JSON.stringify({ creds: loadE2ECredentials(process.env), args: process.argv.slice(2), real: process.env.E2E_REAL }));
`);
    chmodSync(shim, 0o755);
    const app = resolve(frontendDir, '..');
    const result = spawnSync('make', ['-C', app, 'docker-e2e', `E2E_ENV_FILE=${envFile}`, `E2E_TEST_CAPTURE=${capture}`], {
      encoding: 'utf8',
      env: { ...process.env, PATH: `${bin}:${process.env.PATH}` },
    });

    expect(result.status, result.stderr).toBe(0);
    expect(JSON.parse(readFileSync(capture, 'utf8'))).toEqual({
      creds: { email: 'x+tag@example.test', password: `$(touch ${sentinel}) ' # !` },
      args: ['playwright', 'test', '--project=chromium-desktop', 'e2e/real.spec.ts'],
      real: '1',
    });
    expect(existsSync(sentinel)).toBe(false);
  });
});
