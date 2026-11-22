// UI review capture: screenshots (light/dark, 1440/390) + axe on the mock-API dev server. Read-only.
const FE = '/home/ngthtrong/CT553H/system/app/frontend/node_modules/';
const { chromium } = require(FE + '@playwright/test');
const { AxeBuilder } = require(FE + '@axe-core/playwright');
const fs = require('fs');
const path = require('path');

const BASE = 'http://localhost:5179';
const OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });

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
const VIEWS = [['light', 1440, 900], ['dark', 1440, 900], ['light', 390, 844]];

(async () => {
  const browser = await chromium.launch();
  const axeSummary = {};
  for (const [theme, w, h] of VIEWS) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h } });
    await ctx.addInitScript((t) => { localStorage.setItem('df-theme', t); localStorage.setItem('df-onboarding-done', '1'); }, theme);
    const page = await ctx.newPage();
    for (const [name, route] of SCREENS) {
      try {
        await page.goto(BASE + route);
        await page.waitForLoadState('networkidle');
        await page.evaluate(() => document.fonts.ready);
        await page.screenshot({ path: path.join(OUT, `${name}-${theme}-${w}.png`), fullPage: false });
        if (theme === 'light' && w === 1440) {
          await page.screenshot({ path: path.join(OUT, `${name}-full-light-1440.png`), fullPage: true });
          const r = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']).analyze();
          axeSummary[name] = r.violations.map((v) => ({ id: v.id, impact: v.impact, n: v.nodes.length, help: v.help,
            targets: v.nodes.slice(0, 3).map((x) => x.target.join(' ')) }));
        }
        if (theme === 'dark' && w === 1440) {
          const r = await new AxeBuilder({ page }).withRules(['color-contrast']).analyze();
          axeSummary[name + ' (dark contrast)'] = r.violations.map((v) => ({ id: v.id, impact: v.impact, n: v.nodes.length,
            targets: v.nodes.slice(0, 3).map((x) => x.target.join(' ')) }));
        }
      } catch (e) {
        axeSummary[`${name} ${theme} ${w} ERROR`] = String(e).slice(0, 300);
      }
    }
    await ctx.close();
  }
  // interaction: select a matrix cell on the training tile and capture the inspector
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(() => { localStorage.setItem('df-theme', 'light'); localStorage.setItem('df-onboarding-done', '1'); });
  const page = await ctx.newPage();
  await page.goto(BASE + '/result/uniprot/A6NMZ7/5');
  await page.waitForLoadState('networkidle');
  const hm = page.getByTestId('heatmap');
  if (await hm.count()) {
    const box = await hm.boundingBox();
    await page.mouse.click(box.x + box.width * 0.4, box.y + box.height * 0.35);
    await page.waitForTimeout(400);
    await page.screenshot({ path: path.join(OUT, '11-cell-selected-light-1440.png'), fullPage: false });
  }
  await ctx.close();
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'axe.json'), JSON.stringify(axeSummary, null, 2));
  console.log(JSON.stringify(axeSummary, null, 1));
})();
