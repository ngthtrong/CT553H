// Fictional accounts for the demo instance (not recorded). Run once against a fresh demo stack:
//   node setup.mjs
// Passwords are random and written to .work/creds.json (git-ignored, mode 600).
import { execFileSync } from 'node:child_process';
import { chmodSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { randomBytes } from 'node:crypto';
import { join, resolve } from 'node:path';
import { BASE, WORK, request } from './lib.mjs';

const APP = resolve(import.meta.dirname, '../app');
const ENV = process.env.DEMO_ENV_FILE;
if (!ENV) throw new Error('set DEMO_ENV_FILE to the env file of the demo stack');
// An extra compose file, e.g. one that gives the demo its own web image tag so the real stack's image is left alone.
const OVERRIDE = process.env.DEMO_COMPOSE_OVERRIDE ? ['-f', 'docker-compose.yml', '-f', process.env.DEMO_COMPOSE_OVERRIDE] : [];
export const compose = (args, input) =>
  execFileSync('docker', ['compose', '-p', 'df-demo', '--env-file', ENV, ...OVERRIDE, ...args], { cwd: APP, input, encoding: 'utf8' });
export const psql = (sql) => compose(['exec', '-T', 'db', 'psql', '-U', 'degron', '-d', 'degron', '-Atc', sql]);

/** The token of the newest verification message to an address, read from the outbox (nothing is ever sent). */
export function mailToken(email) {
  const body = psql(`select body from email_outbox where to_address = '${email.replace(/'/g, '')}' order by created_at desc limit 1`);
  const m = body.match(/#token=([A-Za-z0-9_\-.]+)/);
  if (!m) throw new Error('no token in the outbox');
  return m[1];
}

export function creds() {
  const file = join(WORK, 'creds.json');
  if (existsSync(file)) return JSON.parse(readFileSync(file, 'utf8'));
  mkdirSync(WORK, { recursive: true });
  const pw = () => `Demo-${randomBytes(12).toString('base64url')}`;
  const all = {
    admin: { email: 'quantri@demo.example', name: 'Quản trị viên', password: pw() },
    user: { email: 'an.nguyen@demo.example', name: 'Nguyễn An', password: pw() },
    colleague: { email: 'binh.tran@demo.example', name: 'Trần Bình', password: pw() },
    third: { email: 'chi.le@demo.example', name: 'Lê Chi', password: pw() },
  };
  writeFileSync(file, JSON.stringify(all), { mode: 0o600 });
  chmodSync(file, 0o600);
  return all;
}

/** Remove every account, project and log of the demo instance (reference data stays), so a run starts clean. */
function reset() {
  psql('truncate app_user, project, audit_log, email_outbox, usage_daily, app_setting, worker_heartbeat cascade');
  for (const f of ['creds.json', 'meta.json', 'scenes']) rmSync(join(WORK, f), { recursive: true, force: true });
  compose(['restart', 'api', 'worker']);                 // empties the in-memory prediction cache
  compose(['restart', 'web']);                            // nginx keeps the old address of a restarted api
  compose(['up', '-d', '--no-build', '--wait', 'db', 'api', 'worker', 'web']);
}

if (process.argv[1] === import.meta.filename) {
  if (process.argv.includes('--reset')) reset();
  const c = creds();
  compose(['exec', '-T', 'api', 'python', '-m', 'api.admin_cli', 'create-admin', '--email', c.admin.email,
    '--display-name', c.admin.name, '--password-stdin'], `${c.admin.password}\n`);
  for (const who of [c.colleague, c.third]) {
    const api = await request.newContext({ baseURL: BASE, extraHTTPHeaders: { Origin: BASE } });
    const r = await api.post('/v1/auth/register', { data: { email: who.email, display_name: who.name, password: who.password } });
    if (r.status() !== 202) throw new Error(`register: HTTP ${r.status()} ${await r.text()}`);
    const v = await api.post('/v1/auth/verify', { data: { token: mailToken(who.email) } });
    if (v.status() !== 204) throw new Error(`verify: HTTP ${v.status()} ${await v.text()}`);
    await api.dispose();
  }
  console.log('accounts ready');
}
