#!/usr/bin/env node
/**
 * U1 review collector. Run from any directory; this script never starts a server.
 * Mock mode is intended for VITE_MOCK=1. It records what is and is not represented
 * by the mock rather than treating mock-only roles or data as real evidence.
 */
import { createRequire } from 'node:module';
import { mkdir, writeFile } from 'node:fs/promises';
import { dirname, basename, resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const FRONTEND = resolve(SCRIPT_DIR, '../../frontend');
const require = createRequire(join(FRONTEND, 'package.json'));
const { chromium } = require('@playwright/test');
const AxeBuilder = require('@axe-core/playwright').default;

const SEQUENCE = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV'; // documented synthetic fixture, never logged
const AXE_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];
const args = parseArgs(process.argv.slice(2));
if (args.help) {
  process.stdout.write(`Usage: node ${basename(fileURLToPath(import.meta.url))} --base-url URL --out DIR [--mode mock|real] [--p0-only]\n\n` +
    `Mock mode (default) expects a running VITE_MOCK=1 server; it does not launch one.\n` +
    `Real mode reads U1_ADMIN_EMAIL and U1_ADMIN_PASSWORD only from the environment.\n` +
    `P0-only additionally requires a test Admin and U1_P0_TEST_EMAIL ending in .test\n` +
    `or example.org; it saves default limits to that synthetic test account.\n`);
  process.exit(0);
}
if (!args.baseUrl || !args.out) throw new Error('Both --base-url and --out are required.');
if (!['mock', 'real'].includes(args.mode)) throw new Error('--mode must be mock or real.');
const BASE_URL = new URL(args.baseUrl).toString().replace(/\/$/, '');
const OUT = resolve(args.out);

const TARGETS = [
  { id: 'guest-home', path: '/', persona: 'guest', full: true, note: 'Guest demo / home' },
  { id: 'guest-result', path: '/result/uniprot/A6NMZ7/28', persona: 'guest', full: true, note: 'Guest demo tile result' },
  { id: 'new-analysis', path: '/new', persona: 'local', full: true, note: 'Analysis input' },
  { id: 'tile-picker', path: '/protein/A6NMZ7', persona: 'local', full: true, note: 'Protein tile picker' },
  { id: 'result', path: '/result/uniprot/A6NMZ7/28', persona: 'local', full: true, note: 'Stored tile result and footprint' },
  { id: 'result-out-of-domain', path: '/result/uniprot/A6NMZ7/7', persona: 'local', full: false, note: 'Out-of-domain/error state' },
  { id: 'projects', path: '/projects', persona: 'local', full: true, note: 'Projects list' },
  { id: 'project', path: '/projects/__U1_PROJECT__', persona: 'local', full: true, setup: 'project', note: 'Synthetic project detail' },
  { id: 'analysis', path: '/analyses/__U1_ANALYSIS__', persona: 'local', full: true, setup: 'analysis', note: 'Synthetic saved analysis' },
  { id: 'job-footprint', path: '/jobs/__U1_JOB__', persona: 'local', full: true, setup: 'job', note: 'Synthetic peptide job and footprint' },
  { id: 'import', path: '/import', persona: 'local', full: true, note: 'Import / Compare entry' },
  { id: 'dataset-error', path: '/datasets/00000000-0000-4000-8000-000000000099', persona: 'local', full: false, note: 'Dataset missing/error state' },
  { id: 'model', path: '/model', persona: 'guest', full: true, note: 'Model card' },
  { id: 'model-comparison-error', path: '/model-comparisons/00000000-0000-4000-8000-000000000099', persona: 'local', full: false, note: 'Model comparison missing/error state' },
  { id: 'about', path: '/about', persona: 'guest', full: true, note: 'About / sources' },
  { id: 'sources', path: '/sources', persona: 'guest', full: false, note: 'Sources' },
  { id: 'sign-in', path: '/sign-in', persona: 'guest', full: true, note: 'Sign-in form' },
  { id: 'register', path: '/register', persona: 'guest', full: true, note: 'Registration form' },
  { id: 'verify', path: '/verify', persona: 'guest', full: false, note: 'Verification state' },
  { id: 'forgot-password', path: '/forgot-password', persona: 'guest', full: false, note: 'Password recovery' },
  { id: 'reset-password', path: '/reset-password', persona: 'guest', full: false, note: 'Password reset state' },
  { id: 'account', path: '/account', persona: 'local', full: true, note: 'Account page (local mode)' },
  { id: 'admin', path: '/admin', persona: 'admin', full: true, note: 'Admin status; Accounts panel requires accounts-mode Admin' },
  { id: 'privacy', path: '/privacy', persona: 'guest', full: true, note: 'Privacy policy' },
  { id: 'terms', path: '/terms', persona: 'guest', full: true, note: 'Terms' },
  { id: 'styleguide', path: '/__styleguide', persona: 'local', full: false, note: 'Development-only; outside i18n scope' },
];

const captured = [];
const axeRecords = [];
const gaps = [];
let browser;

try {
  await mkdir(OUT, { recursive: true });
  await mkdir(join(OUT, 'screenshots'), { recursive: true });
  browser = await chromium.launch({ headless: true });
  if (args.p0Only) await runP0();
  else await runMatrix();
} finally {
  if (browser) await browser.close();
}

await writeFile(join(OUT, 'axe.json'), `${JSON.stringify({ generated_at: new Date().toISOString(), mode: args.mode, tags: AXE_TAGS, captures: axeRecords }, null, 2)}\n`);
await writeFile(join(OUT, 'index.md'), renderIndex());
process.stdout.write(`U1 collector wrote ${captured.length} capture records to ${OUT}\n`);

function parseArgs(argv) {
  const out = { mode: 'mock', help: false, p0Only: false };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === '--help' || a === '-h') out.help = true;
    else if (a === '--p0-only') out.p0Only = true;
    else if (['--base-url', '--out', '--mode'].includes(a)) out[a.slice(2).replace(/-([a-z])/g, (_, c) => c.toUpperCase())] = argv[++i];
    else throw new Error(`Unknown argument: ${a}`);
  }
  return out;
}

function slug(s) { return s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
function safeText(value) {
  let text = String(value ?? '');
  for (const secret of [process.env.U1_ADMIN_PASSWORD, process.env.U1_ADMIN_EMAIL]) {
    if (secret) text = text.split(secret).join('[redacted]');
  }
  return text.replace(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi, '[email]');
}
async function postJson(request, path, data) {
  const response = await request.post(path, { data, timeout: 10_000 });
  if (!response.ok()) throw new Error(`Setup ${path} returned HTTP ${response.status()}.`);
  return response.status() === 204 ? {} : response.json();
}

async function setMode(context, persona) {
  if (args.mode === 'mock') {
    // The mock accounts module is process-global. Each capture receives a fresh context and is reset sequentially.
    await postJson(context.request, '/__mock/mode', { mode: persona === 'guest' ? 'accounts' : 'local' });
    return persona === 'guest' ? 'mock accounts-mode guest' : 'mock local operator';
  }
  const me = await context.request.get('/v1/auth/me', { timeout: 10_000 }).catch(() => null);
  if (persona !== 'admin') return me?.ok() ? 'real authenticated session (guest role not established)' : 'real unauthenticated context (guest not verified)';
  const email = process.env.U1_ADMIN_EMAIL;
  const password = process.env.U1_ADMIN_PASSWORD;
  if (!email || !password) return 'SKIPPED: U1_ADMIN_EMAIL / U1_ADMIN_PASSWORD missing';
  if (!/(@example\.org|\.test)$/i.test(email)) throw new Error('Real-mode capture requires a synthetic test Admin address at example.org or .test.');
  const login = await context.request.post('/v1/auth/login', { data: { email, password }, timeout: 10_000 });
  if (!login.ok()) throw new Error(`Admin test-account login returned HTTP ${login.status()}.`);
  const verified = await context.request.get('/v1/auth/me', { timeout: 10_000 });
  const identity = verified.ok() ? await verified.json() : {};
  return identity.role === 'admin' ? 'real accounts-mode Admin test account' : 'SKIPPED: supplied test account is not Admin';
}

async function setupTarget(request, target) {
  if (!target.setup) return target.path;
  const suffix = `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`;
  const project = await postJson(request, '/v1/projects', { name: `U1 synthetic ${suffix}`, description: 'Temporary UI review fixture; synthetic only.' });
  if (target.setup === 'project') return `/projects/${project.project_id}`;
  if (target.setup === 'analysis') {
    const analysis = await postJson(request, `/v1/projects/${project.project_id}/analyses`, { request: { sequence: SEQUENCE } });
    return `/analyses/${analysis.analysis_id}`;
  }
  const job = await postJson(request, `/v1/projects/${project.project_id}/jobs`, { mode: 'peptides', peptides: [
    { input_id: 'synthetic-a', sequence: SEQUENCE },
    { input_id: 'synthetic-partial', sequence: 'ACDE' },
  ] });
  return `/jobs/${job.job_id}`;
}

async function capture({ target, lang, width, theme, label = null, p0 = false }) {
  const key = label ?? `${target.id}-${lang}-${width}-${theme}-${target.persona}`;
  const record = { id: key, screen: target.id, route: target.path, persona: target.persona, lang, requested_lang: lang, width, height: 900, theme, mode: args.mode, note: target.note, status: 'started', screenshot: null, html_lang: null, lang_match: false, horizontal_overflow_px: null, console_errors: [], page_errors: [], navigation_error: null, axe: null };
  let context;
  try {
    context = await browser.newContext({ viewport: { width, height: 900 }, deviceScaleFactor: 1 });
    const init = await context.addInitScript(({ lang: l, theme: t }) => {
      localStorage.setItem('df-lang', l);
      localStorage.setItem('df-theme', t);
      localStorage.setItem('df-onboarding-done', '1');
    }, { lang, theme });
    void init;
    const personaState = await setMode(context, target.persona);
    record.persona_state = personaState;
    if (personaState.startsWith('SKIPPED')) {
      record.status = 'skipped';
      gaps.push(`${key}: ${personaState}.`);
      captured.push(record);
      return;
    }
    if (args.mode === 'real' && target.setup) {
      record.status = 'skipped';
      record.persona_state = 'real stack left unchanged; synthetic fixture seeding is mock-only';
      gaps.push(`${key}: skipped fixture-backed detail route in real mode to avoid creating persistent data.`);
      captured.push(record);
      return;
    }
    const page = await context.newPage();
    page.on('console', (msg) => { if (msg.type() === 'error') record.console_errors.push(safeText(msg.text())); });
    page.on('pageerror', (error) => record.page_errors.push(safeText(error.message)));
    let route = await setupTarget(context.request, target);
    if (target.id === 'admin' && args.mode === 'real') route = '/admin';
    record.route = route;
    try {
      await page.goto(new URL(route, BASE_URL).toString(), { waitUntil: 'domcontentloaded', timeout: 20_000 });
      await page.waitForLoadState('networkidle', { timeout: 5_000 }).catch(() => {});
      await page.evaluate(() => document.fonts?.ready);
    } catch (error) {
      record.navigation_error = safeText(error.message);
    }
    const actual = await page.evaluate(() => ({
      lang: document.documentElement.getAttribute('lang') ?? '',
      overflow: Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth),
    })).catch((error) => ({ lang: '', overflow: null, error: safeText(error.message) }));
    record.html_lang = actual.lang;
    record.lang_match = actual.lang === lang;
    record.horizontal_overflow_px = actual.overflow;
    if (actual.error) record.dom_error = actual.error;
    try {
      const axe = await new AxeBuilder({ page }).withTags(AXE_TAGS).analyze();
      const result = { id: key, url: route, violations: axe.violations, incomplete: axe.incomplete, passes: axe.passes.length, inapplicable: axe.inapplicable.length };
      record.axe = { violations: axe.violations.length, serious_or_critical: axe.violations.filter((v) => ['serious', 'critical'].includes(v.impact)).length };
      axeRecords.push(result);
    } catch (error) {
      record.axe = { error: safeText(error.message) };
    }
    const screenshotRel = join('screenshots', `${slug(key)}.png`);
    await page.screenshot({ path: join(OUT, screenshotRel), fullPage: true, animations: 'disabled', caret: 'hide', timeout: 20_000 }).catch((error) => {
      record.screenshot_error = safeText(error.message);
    });
    if (!record.screenshot_error) record.screenshot = screenshotRel;
    record.status = record.navigation_error ? 'navigation-error' : 'captured';
    if (!record.lang_match) gaps.push(`${key}: html[lang] was ${record.html_lang || '(empty)'}, expected ${lang}.`);
    if (record.horizontal_overflow_px > 1) gaps.push(`${key}: document has ${record.horizontal_overflow_px}px horizontal overflow.`);
    if (record.console_errors.length || record.page_errors.length) gaps.push(`${key}: browser console/page errors recorded; see diagnostics below.`);
    captured.push(record);
    if (p0) await runP0Interactions(page, record, context);
  } catch (error) {
    record.status = 'error';
    record.navigation_error = safeText(error.message);
    captured.push(record);
    gaps.push(`${key}: capture setup failed (${record.navigation_error}).`);
  } finally {
    await context?.close();
  }
}

async function runMatrix() {
  const guest = TARGETS.filter((t) => t.persona === 'guest');
  const app = TARGETS.filter((t) => t.persona !== 'guest');
  // Full-width U1 priority: Guest and Admin-facing/local pages, novel account/policy UI, English and Vietnamese at 390 px.
  for (const target of [...guest, ...app.filter((t) => t.full)]) {
    for (const lang of ['en', 'vi']) await capture({ target, lang, width: 390, theme: 'light' });
  }
  // The remaining route, theme, and viewport samples. These are deliberately marked as samples in the index.
  const desktop = [TARGETS[0], TARGETS[2], TARGETS[4], TARGETS[6], TARGETS[12], TARGETS[22]];
  for (const target of desktop) await capture({ target, lang: 'en', width: 1440, theme: 'dark' });
  const tablet = [TARGETS[0], TARGETS[2], TARGETS[4], TARGETS[6], TARGETS[16], TARGETS[22]];
  for (const target of tablet) await capture({ target, lang: 'en', width: 768, theme: 'light' });
  const narrow = [TARGETS[0], TARGETS[1], TARGETS[16], TARGETS[17], TARGETS[22]];
  for (const target of narrow) await capture({ target, lang: 'en', width: 360, theme: 'dark' });
  for (const target of TARGETS.filter((t) => !t.full && t.persona !== 'guest')) await capture({ target, lang: 'en', width: 390, theme: 'dark' });
  gaps.push('Mock mode cannot seed an accounts-mode Admin: mock/accounts.ts exposes role seeding to Vitest, not HTTP. /admin is captured as the local operator; AdminUsers/A-1/A-2 are not represented in mock evidence.');
  gaps.push('Capture-only route visits do not execute all interaction flows. Loading, empty, and error views are recorded only when the fixture naturally exposes them; no network stubbing or UI source changes are made.');
  if (args.mode === 'mock') gaps.push('Mock fixture numbers and test records are synthetic and are not model output or production behavior.');
  else gaps.push('Real-stack run is limited to explicitly supplied synthetic/test accounts; admin screenshots may show account identifiers present in the test instance.');
}

async function runP0() {
  if (args.mode !== 'real') {
    const rec = { id: 'p0-a1-a2', screen: 'admin', route: '/admin', persona: 'admin', lang: 'en', requested_lang: 'en', width: 390, height: 900, theme: 'light', mode: args.mode, status: 'skipped', note: 'P0 needs accounts-mode Admin controls; local mock does not expose AdminUsers.' };
    captured.push(rec);
    gaps.push('P0 A-1/A-2 skipped: use --mode real with synthetic Admin test account and U1_P0_TEST_EMAIL on a test stack.');
    return;
  }
  const email = process.env.U1_P0_TEST_EMAIL;
  if (!email || !/(@example\.org|\.test)$/i.test(email)) throw new Error('--p0-only needs U1_P0_TEST_EMAIL for a synthetic .test or example.org account.');
  const target = TARGETS.find((t) => t.id === 'admin');
  const record = { id: 'p0-a1-a2', screen: 'admin', route: '/admin', persona: 'admin', lang: 'en', requested_lang: 'en', width: 390, height: 900, theme: 'light', mode: args.mode, status: 'started', note: 'A-1/A-2 keyboard and dialog check on the named synthetic account.' };
  let context;
  try {
    context = await browser.newContext({ viewport: { width: 390, height: 900 } });
    await context.addInitScript(() => { localStorage.setItem('df-lang', 'en'); localStorage.setItem('df-theme', 'light'); localStorage.setItem('df-onboarding-done', '1'); });
    record.persona_state = await setMode(context, target.persona);
    if (record.persona_state.startsWith('SKIPPED')) throw new Error(record.persona_state);
    const page = await context.newPage();
    page.on('console', (msg) => { if (msg.type() === 'error') record.console_errors.push(safeText(msg.text())); });
    page.on('pageerror', (error) => (record.page_errors ??= []).push(safeText(error.message)));
    await page.goto(new URL('/admin', BASE_URL).toString(), { waitUntil: 'networkidle', timeout: 20_000 });
    await page.getByTestId('admin-users').waitFor({ state: 'visible', timeout: 10_000 });
    const rows = page.locator('[data-testid="admin-users"] tbody tr');
    const row = rows.filter({ hasText: email }).first();
    if (!(await row.count())) throw new Error('U1_P0_TEST_EMAIL is not listed in Accounts; no account was changed.');
    const actions = await page.locator('[data-testid="admin-users"] button').evaluateAll((els) => els.map((e) => ({ name: e.getAttribute('aria-label') ?? e.innerText, text: e.innerText })));
    const names = actions.map((a) => a.name);
    record.a1 = {
      unique_accessible_names: new Set(names).size === names.length,
      visible_label_starts_name: actions.every((a) => a.name.trim().startsWith(a.text.trim())),
      labels: actions.length,
    };
    const limits = row.getByRole('button', { name: /^Limits:/ });
    await limits.focus();
    await page.keyboard.press('Enter');
    const dialog = page.getByRole('dialog');
    await dialog.waitFor({ state: 'visible' });
    record.screenshot = 'screenshots/p0-a1-a2-limits-dialog.png';
    await page.screenshot({ path: join(OUT, record.screenshot), fullPage: true, animations: 'disabled', caret: 'hide' });
    await page.keyboard.press('Escape');
    record.escape_restored_focus = await limits.evaluate((el) => document.activeElement === el);
    await limits.focus(); await page.keyboard.press('Enter'); await dialog.waitFor({ state: 'visible' });
    await dialog.getByRole('button', { name: 'Cancel' }).click();
    record.cancel_restored_focus = await limits.evaluate((el) => document.activeElement === el);
    await limits.focus(); await page.keyboard.press('Enter'); await dialog.waitFor({ state: 'visible' });
    // Explicit, conventional defaults are saved only on this opt-in synthetic account on an explicitly selected test stack.
    const defaults = { max_projects: '10', max_jobs_per_day: '20', max_items_per_job: '100', max_storage_bytes: '104857600' };
    for (const [name, value] of Object.entries(defaults)) await dialog.locator(`[name="${name}"]`).fill(value);
    await dialog.getByRole('button', { name: 'Save limits' }).click();
    await dialog.waitFor({ state: 'hidden' });
    record.save_restored_focus = await limits.evaluate((el) => document.activeElement === el);
    record.save_scope = `saved conventional default limits on synthetic account ${safeText(email)}`;
    record.status = 'captured';
    captured.push(record);
  } catch (error) {
    record.status = 'error';
    record.error = safeText(error.message);
    captured.push(record);
    gaps.push(`P0 A-1/A-2: ${record.error}`);
  } finally {
    await context?.close();
  }
}

function renderIndex() {
  const lines = [
    '# U1 UI capture and accessibility inventory', '',
    `- Generated: ${new Date().toISOString()}`,
    `- Mode: ${args.mode}; base URL: ${BASE_URL}`,
    `- Records: ${captured.length}; screenshots: ${captured.filter((x) => x.screenshot).length}; axe records: ${axeRecords.length}`,
    '- Axe rules: WCAG 2.0 A/AA and WCAG 2.1 A/AA tags; incomplete checks are retained in `axe.json`.',
    '- Viewport sample: full priority coverage at 390 px in English and Vietnamese; selected 1440/768/360 px and light/dark samples.',
    '- Each row is an isolated browser context. Mock API state is process-global and reset to the requested mode before each capture.',
    '- Synthetic identifiers, typed sequence fixture and output only; no passwords, tokens, or credential files are written.', '',
    '| Capture | Persona | Route | Lang | Viewport | Theme | State | `html[lang]` | Overflow | Axe serious/critical | Screenshot |',
    '|---|---|---|---|---:|---|---|---|---:|---:|---|',
  ];
  for (const r of captured) lines.push(`| ${r.id} | ${r.persona_state ?? r.persona} | ${r.route} | ${r.lang ?? ''} | ${r.width ?? ''}×${r.height ?? ''} | ${r.theme ?? ''} | ${r.status} | ${r.html_lang ?? '—'}${r.lang_match === false && r.status === 'captured' ? ' (MISMATCH)' : ''} | ${r.horizontal_overflow_px ?? '—'} | ${r.axe?.serious_or_critical ?? '—'} | ${r.screenshot ? `[PNG](${r.screenshot})` : '—'} |`);
  lines.push('', '## Coverage notes', '', '- Route definitions in `src/App.tsx` were sampled directly. Project, analysis and job detail captures create temporary synthetic mock fixtures per capture. No source UI files are modified.', '- The mock API supports local operator and guest personas. It does not expose a way to seed a synthetic accounts-mode Admin through HTTP, so the Admin Accounts panel, row-specific A-1 labels and A-2 dialog focus/Cancel/Save are not claimed from a mock run.', '- Privacy, Terms and Styleguide are separate routes; Styleguide is dev-only and excluded from language acceptance.', '- Direct route visits capture the state the fixture produces. They do not prove every loading/empty/error/partial interaction; check diagnostics, visible screenshot and the exact route before interpreting a result.', '', '## Known limitations / gaps', '');
  for (const gap of [...new Set(gaps)]) lines.push(`- ${gap}`);
  if (gaps.length === 0) lines.push('- None recorded by the collector.');
  lines.push('', '## Browser diagnostics', '');
  const diagnosticRows = captured.filter((r) => r.console_errors?.length || r.page_errors?.length || r.navigation_error || r.screenshot_error || r.axe?.error);
  if (!diagnosticRows.length) lines.push('- No console/page/navigation/axe errors recorded.');
  else for (const r of diagnosticRows) lines.push(`- **${r.id}**: ${JSON.stringify({ console_errors: r.console_errors, page_errors: r.page_errors, navigation_error: r.navigation_error, screenshot_error: r.screenshot_error, axe_error: r.axe?.error })}`);
  lines.push('', '## P0 keyboard check', '');
  const p0 = captured.filter((r) => r.id === 'p0-a1-a2');
  if (!p0.length) lines.push('- Not run in this invocation. To run on a test stack: `U1_ADMIN_EMAIL=<synthetic-admin@example.org> U1_ADMIN_PASSWORD=<secret-from-environment> U1_P0_TEST_EMAIL=<synthetic-user@example.org> node capture.mjs --base-url <test-stack> --out <dir> --mode real --p0-only`. Saving sets conventional default limits on that specifically named synthetic account.');
  else for (const r of p0) lines.push(`- ${r.status}: ${JSON.stringify({ a1: r.a1, escape_restored_focus: r.escape_restored_focus, cancel_restored_focus: r.cancel_restored_focus, save_restored_focus: r.save_restored_focus, save_scope: r.save_scope, error: r.error })}`);
  lines.push('');
  return lines.join('\n');
}
