// Prepare and rehearse the LIVE demo of the defence on the real local stack (degron-footprint, :8080, accounts mode).
// Not the recorded video (record.mjs); this walks the 3-minute flow of system/app/DEMO.md, times each step,
// takes a screenshot per step and lists console errors and failed requests.
//
//   node live-check.mjs prepare   # project, saved A6NMZ7 tile-28 analysis (default model), finished PTEN job (ridge),
//                                 # then warms the prediction cache of tile 28 (lost when the api container restarts)
//   node live-check.mjs walk      # the stage flow in a 1440x900 browser; writes .work/live/<time>/{report.json,*.png}
//
// Credentials: DEMO_EMAIL / DEMO_PASSWORD, else E2E_EMAIL / E2E_PASSWORD of ~/.config/degron-footprint/e2e.env
// (outside the repository). Nothing is printed of them.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { parseEnv } from 'node:util';
import { chromium, request, WORK } from './lib.mjs';

const BASE = process.env.DEMO_BASE_URL ?? 'http://127.0.0.1:8080';
const PROJECT = process.env.DEMO_PROJECT ?? 'Demo bảo vệ 15/12';
const [ACC, TILE] = ['A6NMZ7', 28];
const SCAN = 'P60484';                       // PTEN
const FAST = 'm3-ext4.0-platt-v1';           // calibrated ridge of the restricted benchmark
const LANG = process.env.DEMO_LANG ?? 'vi';   // df-lang of the stage browser
const L = (en, vi) => new RegExp(`^(${en}|${vi})$`);

function credentials() {
  if (process.env.DEMO_EMAIL && process.env.DEMO_PASSWORD) return { email: process.env.DEMO_EMAIL, password: process.env.DEMO_PASSWORD };
  const env = parseEnv(readFileSync(join(homedir(), '.config/degron-footprint/e2e.env'), 'utf8'));
  return { email: env.E2E_EMAIL, password: env.E2E_PASSWORD };
}
const sec = (t0) => Math.round((Date.now() - t0) / 100) / 10;

async function apiSession() {
  const api = await request.newContext({ baseURL: BASE, extraHTTPHeaders: { Origin: BASE }, timeout: 600_000 });
  const r = await api.post('/v1/auth/login', { data: credentials() });
  if (r.status() !== 200) throw new Error(`sign-in: HTTP ${r.status()}`);
  return api;
}
async function ok(res, what) {
  if (!res.ok()) throw new Error(`${what}: HTTP ${res.status()} ${(await res.text()).slice(0, 300)}`);
  return res.status() === 204 ? null : res.json();
}

async function prepare() {
  const api = await apiSession();
  const out = { base: BASE, project_name: PROJECT };
  const projects = await ok(await api.get(`/v1/projects?limit=50&q=${encodeURIComponent(PROJECT)}`), 'projects');
  let project = projects.items.find((p) => p.name === PROJECT);
  if (!project) project = await ok(await api.post('/v1/projects', { data: { name: PROJECT, description: 'Dữ liệu chuẩn bị cho phần demo buổi bảo vệ.' } }), 'create project');
  out.project_id = project.project_id;

  const analyses = await ok(await api.get(`/v1/projects/${project.project_id}/analyses?limit=200`), 'analyses');
  const tileOf = (a) => JSON.stringify(a.tile ?? {});
  let saved = analyses.items.find((a) => tileOf(a).includes(ACC) && new RegExp(`"(tile_index|index)":${TILE}\\b`).test(tileOf(a)));
  if (!saved) {
    const t0 = Date.now();
    saved = await ok(await api.post(`/v1/projects/${project.project_id}/analyses`, { data: { request: { uniprot_id: ACC, tile_index: TILE } } }), 'save analysis');
    out.save_analysis_seconds = sec(t0);
  }
  out.analysis_id = saved.analysis_id;
  out.analysis_model = saved.model_id ?? saved.result?.provenance?.model_id ?? null;

  const jobs = await ok(await api.get(`/v1/projects/${project.project_id}/jobs?limit=50`), 'jobs');
  let job = jobs.items.find((j) => ['completed', 'partial'].includes(j.state) && JSON.stringify(j.configuration_snapshot ?? j).includes(SCAN));
  if (!job) {
    const t0 = Date.now();
    job = await ok(await api.post(`/v1/projects/${project.project_id}/jobs`, { data: { mode: 'protein', protein: { uniprot_id: SCAN }, model_id: FAST } }), 'submit job');
    while (!['completed', 'partial', 'failed', 'cancelled'].includes(job.state)) {
      await new Promise((r) => setTimeout(r, 2000));
      job = await ok(await api.get(`/v1/jobs/${job.job_id}`), 'job');
    }
    out.job_seconds = sec(t0);
  }
  out.job_id = job.job_id;
  out.job_state = job.state;
  out.job_counts = job.counts;

  // Warm the in-memory cache of the api so the tile opens at once on stage (first call: the slow default model).
  for (const pass of ['cold_or_cached', 'warm']) {
    const t0 = Date.now();
    const p = await ok(await api.post('/v1/predict', { data: { uniprot_id: ACC, tile_index: TILE } }), 'predict');
    out[`predict_${pass}_seconds`] = sec(t0);
    out.predict_model = p.provenance?.model_id;
  }
  await api.dispose();
  mkdirSync(WORK, { recursive: true });
  writeFileSync(join(WORK, 'live-prepare.json'), JSON.stringify(out, null, 1));
  console.log(JSON.stringify(out, null, 1));
}

async function walk() {
  const prep = JSON.parse(readFileSync(join(WORK, 'live-prepare.json'), 'utf8'));
  const dir = join(WORK, 'live', new Date().toISOString().replace(/[:.]/g, '-'));
  mkdirSync(dir, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'vi-VN', colorScheme: 'light' });
  // A prepared stage browser: interface language chosen, the first-visit guide already dismissed.
  await ctx.addInitScript((lang) => { localStorage.setItem('df-lang', lang); localStorage.setItem('df-onboarding-done', '1'); }, LANG);
  const page = await ctx.newPage();
  const problems = [];
  page.on('console', (m) => { if (m.type() === 'error') problems.push({ kind: 'console', text: m.text().slice(0, 300), url: page.url() }); });
  page.on('pageerror', (e) => problems.push({ kind: 'pageerror', text: String(e).slice(0, 300), url: page.url() }));
  page.on('response', (r) => { if (r.status() >= 400 && !r.url().endsWith('/v1/auth/me')) problems.push({ kind: 'http', status: r.status(), url: r.url() }); });
  const steps = [];
  let n = 0;
  async function step(name, body) {
    const t0 = Date.now();
    const rec = { name };
    try {
      await body();
      rec.ok = true;
    } catch (e) {
      rec.ok = false;
      rec.error = String(e).split('\n')[0].slice(0, 300);
    }
    rec.seconds = sec(t0);
    rec.screenshot = `${String(++n).padStart(2, '0')}-${name}.png`;
    await page.screenshot({ path: join(dir, rec.screenshot) }).catch(() => {});
    steps.push(rec);
    console.log(`${rec.ok ? 'ok  ' : 'FAIL'} ${rec.seconds.toFixed(1).padStart(6)} s  ${name}${rec.error ? `  — ${rec.error}` : ''}`);
  }
  const { email, password } = credentials();

  await step('sign-in', async () => {
    await page.goto(`${BASE}/sign-in`);
    await page.locator('input[name=email]').fill(email);
    await page.locator('input[name=password]').fill(password);
    await page.getByTestId('sign-in-form').locator('button[type=submit]').click();
    await page.waitForURL((u) => !u.pathname.startsWith('/sign-in'), { timeout: 20_000 });
  });
  await step('home-protein-search', async () => {
    await page.goto(`${BASE}/`);
    await page.locator('#tab-protein').click();
    await page.getByRole('combobox', { name: L('Gene symbol or UniProt accession', 'Ký hiệu gen hoặc mã UniProt') }).fill(ACC);
    await page.getByRole('option', { name: new RegExp(ACC) }).first().click({ timeout: 20_000 });
    await page.getByRole('radio', { name: new RegExp(`^tile ${TILE},`) }).waitFor({ timeout: 20_000 });
  });
  await step('tile-map', async () => {
    const tile = page.getByRole('radio', { name: new RegExp(`^tile ${TILE},`) });
    await tile.scrollIntoViewIfNeeded();
    rec('tile_label', await tile.getAttribute('aria-label'));
    await tile.click();
  });
  await step('score-tile', async () => {
    await page.getByRole('button', { name: L('Predict this tile', 'Dự đoán tile này') }).click();
    const start = page.getByRole('button', { name: L('Start anyway', 'Vẫn chạy') });
    const heat = page.getByTestId('heatmap');
    await start.or(heat).first().waitFor({ timeout: 600_000 });
    if (await start.isVisible()) { rec('slow_model_dialog', true); await start.click(); }
    await heat.waitFor({ timeout: 600_000 });
  });
  await step('result-top', async () => { await page.evaluate(() => scrollTo(0, 0)); });
  await step('result-heatmap', async () => { await page.getByTestId('heatmap').scrollIntoViewIfNeeded(); });
  await step('result-footprint', async () => {
    const fp = page.getByTestId('footprint').or(page.getByText(/Footprint/).first()).first();
    await fp.scrollIntoViewIfNeeded();
  });
  await step('save-to-project', async () => {
    await page.getByRole('button', { name: L('Save to project', 'Lưu vào dự án') }).click();
    const dialog = page.getByRole('dialog');
    await dialog.waitFor();
    const select = dialog.locator('select');
    if (await select.count()) await select.first().selectOption({ label: PROJECT }).catch(() => {});
    await dialog.getByRole('button', { name: L('Save', 'Lưu') }).click();
    await page.waitForURL(/\/analyses\//, { timeout: 60_000 });
  });
  await step('saved-analysis', async () => {
    await page.getByTestId('heatmap').waitFor({ timeout: 60_000 });
    await page.getByRole('navigation', { name: /^(Breadcrumb|Đường dẫn trang)$/ }).getByRole('link', { name: PROJECT }).waitFor({ timeout: 20_000 });
  });
  await step('project-page', async () => {
    await page.goto(`${BASE}/projects/${prep.project_id}`);
    await page.getByText(PROJECT).first().waitFor({ timeout: 20_000 });
  });
  await step('pten-job', async () => {
    await page.goto(`${BASE}/jobs/${prep.job_id}`);
    await page.getByTestId('protein-footprint-chart').or(page.getByTestId('protein-footprint')).or(page.getByTestId('protein-coverage')).first().waitFor({ timeout: 30_000 });
    await page.getByRole('navigation', { name: /^(Breadcrumb|Đường dẫn trang)$/ }).getByRole('link', { name: PROJECT }).waitFor({ timeout: 20_000 });
  });
  await step('pten-footprint', async () => {
    await page.getByTestId('protein-footprint-chart').or(page.getByTestId('protein-footprint')).first().scrollIntoViewIfNeeded();
  });
  await step('model-card', async () => {
    await page.goto(`${BASE}/model`);
    await page.getByRole('heading').first().waitFor({ timeout: 20_000 });
  });
  function rec(k, v) { (steps.extras ??= {})[k] = v; }

  const report = { base: BASE, lang: LANG, at: new Date().toISOString(), prepare: prep, steps, extras: steps.extras ?? {}, problems,
    total_seconds: Math.round(steps.reduce((a, s) => a + s.seconds, 0) * 10) / 10 };
  writeFileSync(join(dir, 'report.json'), JSON.stringify(report, null, 1));
  console.log(`problems: ${problems.length}; report: ${join(dir, 'report.json')}`);
  await browser.close();
}

const phase = process.argv[2];
if (phase === 'prepare') await prepare();
else if (phase === 'walk') await walk();
else { console.error('usage: node live-check.mjs prepare|walk'); process.exit(2); }
