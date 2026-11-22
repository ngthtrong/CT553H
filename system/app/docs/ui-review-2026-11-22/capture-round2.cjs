// UI review, second fix round (plan-system 7.2 remainder + 7.4 V-4/7.4b/7.4c evidence).
// Screens: the ten static routes at light/dark × 1440/390, plus the flows that need data (peptide job, protein job
// with its footprint, import staged and committed, comparison with charts), plus a loading and an error state.
// Read-only against the mock dev server (VITE_MOCK=1, synthetic numbers). Usage: node capture-round2.cjs <out-dir>
const FE = '/home/ngthtrong/CT553H/system/app/frontend/node_modules/';
const { chromium } = require(FE + '@playwright/test');
const { AxeBuilder } = require(FE + '@axe-core/playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.env.BASE || 'http://localhost:5179';
const OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });

const SEQ = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV';
const SEQ2 = 'MKTAYIAKQRQISFVKSHFSRQLEERLG';

const SCREENS = [
  ['01-new-analysis', '/'],
  ['02-tile-picker', '/protein/A6NMZ7'],
  ['03-result-training-tile', '/result/uniprot/A6NMZ7/28'],
  ['04-result-in-domain', '/result/uniprot/A6NMZ7/5'],
  ['05-result-out-of-domain', '/result/uniprot/A6NMZ7/7'],
  ['06-projects', '/projects'],
  ['07-import', '/import'],
  ['08-model-card', '/model'],
  ['09-about', '/about'],
  ['10-admin', '/admin'],
];
// 7.2 asked for 390 px in both themes as well, not only light
const VIEWS = [['light', 1440, 900], ['dark', 1440, 900], ['light', 390, 844], ['dark', 390, 844]];

const axeSummary = {};

async function newContext(browser, theme, w, h) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h } });
  await ctx.addInitScript((t) => {
    localStorage.setItem('df-theme', t);
    localStorage.setItem('df-onboarding-done', '1');
  }, theme);
  return ctx;
}

// The job pages poll while items finish, so an element can detach between waitFor and the scroll.
async function safeScroll(locator) {
  for (let i = 0; i < 5; i++) {
    try { await locator.first().scrollIntoViewIfNeeded(); return true; } catch { await new Promise((r) => setTimeout(r, 600)); }
  }
  return false;
}

async function settle(page) {
  await page.waitForLoadState('networkidle').catch(() => undefined);
  await page.evaluate(() => document.fonts.ready).catch(() => undefined);
}

async function axeOn(page, name, dark) {
  const b = new AxeBuilder({ page });
  const r = dark ? await b.withRules(['color-contrast']).analyze()
                 : await b.withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']).analyze();
  axeSummary[dark ? `${name} (dark contrast)` : name] = r.violations.map((v) => ({
    id: v.id, impact: v.impact, n: v.nodes.length, help: v.help,
    targets: v.nodes.slice(0, 3).map((x) => x.target.join(' ')),
  }));
}

async function newProject(page, name) {
  await page.goto(BASE + '/projects');
  await page.getByRole('button', { name: 'New project' }).click();
  await page.getByRole('dialog').getByLabel(/Name/).fill(name);
  await page.getByRole('dialog').getByRole('button', { name: 'Create project' }).click();
  await page.getByRole('heading', { level: 1, name }).waitFor();
  return page.url().split('/projects/')[1].split('?')[0];
}

(async () => {
  const browser = await chromium.launch();

  // ---- static screens, four views (SKIP_STATIC=1 re-runs only the flows and the states)
  for (const [theme, w, h] of (process.env.SKIP_STATIC ? [] : VIEWS)) {
    const ctx = await newContext(browser, theme, w, h);
    const page = await ctx.newPage();
    for (const [name, route] of SCREENS) {
      try {
        await page.goto(BASE + route);
        await settle(page);
        await page.screenshot({ path: path.join(OUT, `${name}-${theme}-${w}.png`) });
        if (w === 1440) {
          if (theme === 'light') await page.screenshot({ path: path.join(OUT, `${name}-full-light-1440.png`), fullPage: true });
          await axeOn(page, name, theme === 'dark');
        }
      } catch (e) {
        axeSummary[`${name} ${theme} ${w} ERROR`] = String(e).slice(0, 300);
      }
    }
    await ctx.close();
  }

  // ---- flows that need data (light 1440 and, for the job page, 390 dark as well)
  for (const [theme, w, h] of [['light', 1440, 900], ['dark', 390, 844]]) {
    const tag = `${theme}-${w}`;
    const ctx = await newContext(browser, theme, w, h);
    const page = await ctx.newPage();
    try {
      const pid = await newProject(page, `Review ${Date.now()}`);

      // peptide batch job → job page with a partial result
      await page.goto(`${BASE}/new?mode=batch&project=${pid}`);
      await page.getByRole('textbox', { name: 'Peptides' }).fill(`>pep-a first\n${SEQ}\n>pep-b\nACDE\n>pep-a\n${SEQ2}`);
      await page.getByTestId('batch-preview').waitFor();
      await page.screenshot({ path: path.join(OUT, `20-batch-preview-${tag}.png`), fullPage: w === 1440 });
      await page.getByRole('button', { name: 'Submit batch job' }).click();
      await page.locator('.ui-pill[data-status="partial"]').first().waitFor({ timeout: 40000 });
      await settle(page);
      await page.screenshot({ path: path.join(OUT, `21-job-peptide-${tag}.png`), fullPage: w === 1440 });
      if (w === 1440) await axeOn(page, '21-job-peptide', theme === 'dark');

      // whole-protein job → coverage and the protein footprint
      await page.goto(`${BASE}/new?mode=protein&project=${pid}`);
      await page.getByRole('combobox', { name: 'Gene symbol or UniProt accession' }).fill('PTEN');
      await page.getByRole('option', { name: /PTEN/ }).click();
      await page.getByTestId('protein-preview').waitFor();
      await page.screenshot({ path: path.join(OUT, `22-protein-preview-${tag}.png`), fullPage: w === 1440 });
      await page.getByRole('button', { name: 'Submit protein job' }).click();
      await page.getByTestId('protein-coverage').waitFor();
      await settle(page);
      await page.screenshot({ path: path.join(OUT, `23-job-protein-${tag}.png`), fullPage: w === 1440 });
      const fp = page.getByTestId('protein-footprint');
      await fp.waitFor({ state: 'visible', timeout: 60000 }).catch(() => undefined);
      if (await fp.count()) {
        await safeScroll(fp);
        await page.screenshot({ path: path.join(OUT, `24-protein-footprint-${tag}.png`) });
        if (w === 1440) await axeOn(page, '24-protein-footprint', theme === 'dark');
      }

      if (w === 1440) {
        // a saved analysis to compare with
        await page.goto(BASE + '/');
        await page.getByLabel(/Tile sequence/).fill(SEQ);
        await page.getByRole('button', { name: 'Predict' }).click();
        await page.getByTestId('heatmap').waitFor();
        await page.getByRole('button', { name: 'Save to project' }).click();
        await page.getByRole('dialog').getByLabel('Project').selectOption(pid);
        await page.getByRole('dialog').getByRole('button', { name: 'Save' }).click();
        await page.waitForURL(/\/analyses\//);
        const analysisUrl = page.url();

        // the cell inspector and the shortlist button of 7.4b
        const hm = page.getByTestId('heatmap');
        await hm.waitFor({ state: 'visible', timeout: 30000 });
        await safeScroll(hm);
        const box = await hm.boundingBox();
        if (!box) throw new Error('heatmap has no box on the saved analysis page');
        await page.mouse.click(box.x + box.width * 0.4, box.y + box.height * 0.35);
        await page.waitForTimeout(300);
        await page.screenshot({ path: path.join(OUT, `25-inspector-shortlist-${tag}.png`) });
        const pin = page.getByTestId('inspector-pin');
        if (await pin.count()) {
          await pin.click();
          await page.waitForTimeout(200);
          await page.screenshot({ path: path.join(OUT, `26-shortlist-pinned-${tag}.png`), fullPage: true });
        }

        // import: staged report, then committed
        const csv = ['peptide_id,wt_sequence,position,wt_aa,mut_aa,observed_value,replicate_id,missing_reason',
          `=p1,${SEQ},1,D,A,0.5,r1,`, `p1,${SEQ},1,D,A,0.7,r2,`, `p1,${SEQ},2,I,A,0.2,r1,`,
          `p1,${SEQ},3,M,A,,r1,below detection`].join('\n');
        await page.goto(`${BASE}/import?project=${pid}`);
        await page.getByLabel(/CSV or TSV file/).setInputFiles({ name: 'obs.csv', mimeType: 'text/csv', buffer: Buffer.from(csv) });
        await page.getByLabel(/Dataset name/).fill('Follow-up GPS');
        await page.getByLabel(/Source or citation/).fill('Lab book 12');
        await page.getByLabel(/Reference description/).fill('A6NMZ7 tile 28');
        await page.getByRole('button', { name: 'Validate file' }).click();
        await page.getByTestId('validation-report').waitFor();
        await settle(page);
        await page.screenshot({ path: path.join(OUT, `27-import-staged-${tag}.png`), fullPage: true });
        await axeOn(page, '27-import-staged', false);
        await page.getByLabel(/I have read the warnings/).check();
        await page.getByRole('button', { name: 'Commit dataset' }).click();
        await page.waitForURL(/\/datasets\//);
        await settle(page);
        await page.screenshot({ path: path.join(OUT, `28-dataset-committed-${tag}.png`), fullPage: true });

        // comparison with the charts of 2.3
        await page.goto(analysisUrl);
        await page.getByRole('tab', { name: 'Comparison' }).click();
        const dataset = page.getByRole('combobox', { name: 'Dataset' });
        const value = await dataset.locator('option', { hasText: 'Follow-up GPS' }).getAttribute('value');
        await dataset.selectOption(value);
        await page.getByRole('button', { name: 'Compare' }).click();
        await page.getByTestId('comparison-result').waitFor();
        await settle(page);
        await page.screenshot({ path: path.join(OUT, `29-comparison-${tag}.png`), fullPage: true });
        await axeOn(page, '29-comparison', false);
      }
    } catch (e) {
      axeSummary[`flows ${tag} ERROR`] = String(e).slice(0, 400);
    }
    await ctx.close();
  }

  // ---- loading and error states (7.2): one slow route, one failing route
  {
    const ctx = await newContext(browser, 'light', 1440, 900);
    const page = await ctx.newPage();
    try {
      await page.route('**/v1/predict', async (route) => {
        await new Promise((r) => setTimeout(r, 4000));
        await route.continue();
      });
      await page.goto(BASE + '/result/uniprot/A6NMZ7/5');
      await page.waitForTimeout(900);
      await page.screenshot({ path: path.join(OUT, '30-result-loading-light-1440.png') });
      await page.unroute('**/v1/predict');

      await page.route('**/v1/predict', (route) => route.fulfill({
        status: 500, contentType: 'application/json',
        body: JSON.stringify({ code: 'INTERNAL', message: 'The server could not score this tile.', field: null }),
      }));
      await page.goto(BASE + '/result/uniprot/A6NMZ7/5');
      await page.waitForTimeout(1200);
      await settle(page);
      await page.screenshot({ path: path.join(OUT, '31-result-error-light-1440.png') });
      await axeOn(page, '31-result-error', false);
    } catch (e) {
      axeSummary['states ERROR'] = String(e).slice(0, 400);
    }
    await ctx.close();
  }

  await browser.close();
  fs.writeFileSync(path.join(OUT, 'axe.json'), JSON.stringify(axeSummary, null, 2));
  const bad = Object.entries(axeSummary).filter(([, v]) => Array.isArray(v) && v.length);
  console.log('screens with axe violations:', bad.length);
  console.log(JSON.stringify(Object.fromEntries(bad), null, 1));
  const errs = Object.keys(axeSummary).filter((k) => k.includes('ERROR'));
  if (errs.length) console.log('ERRORS:', JSON.stringify(errs));
})();
