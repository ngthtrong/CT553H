/*
 * Machine half of the manual accessibility record (plan-system 4.6 / 7.5, UX-02), 29 Nov 2026.
 *
 * Walks the keyboard items K1-K7, K11 and the 29 Nov additions (list -> matrix focus) of
 * `system/app/a11y-manual-2026-11-18.md`, plus what a script can decide of C1-C4 and an axe pass in both themes.
 * Everything a person must judge — a screen reader (S1-S6), how a colour-blind reader sees the page, flows that need
 * real data (K8-K10, K12) — is left to the person and reported as such, never marked as passed here.
 *
 * Mock API only (VITE_MOCK=1). Usage, from system/app/frontend, with the server managed by the webapp-testing skill:
 *   python3 ../../../.claude/skills/webapp-testing/scripts/with_server.py \
 *     --server "VITE_MOCK=1 npx vite --port 5173 --strictPort" --port 5173 --timeout 90 \
 *     -- node scripts/a11y-keyboard-check.mjs http://localhost:5173 <out.json>
 */
import AxeBuilder from '@axe-core/playwright';
import { chromium } from '@playwright/test';
import { writeFileSync } from 'node:fs';

const BASE = process.argv[2] ?? 'http://localhost:5173';
const OUT = process.argv[3] ?? 'a11y-check.json';
const SEQ = 'DIMFLVDSSGSIGPENFSKMKTFMKNLV';
const results = [];
const record = (id, ok, detail) => { results.push({ id, result: ok ? 'pass' : 'fail', detail }); console.log(`${ok ? 'PASS' : 'FAIL'} ${id}: ${detail}`); };

async function focusInfo(page) {
  return page.evaluate(() => {
    const el = document.activeElement;
    if (!el || el === document.body) return null;
    const cs = getComputedStyle(el);
    // An SVG matrix cell shows its focus as a separate `.cell-focus` rectangle drawn over it (Heatmap.tsx), not as an outline.
    const svgFocus = el.getAttribute('role') === 'gridcell' && Boolean(el.ownerSVGElement?.querySelector('rect.cell-focus'));
    const visible = svgFocus || (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0) || (cs.boxShadow && cs.boxShadow !== 'none');
    const name = el.getAttribute('aria-label') || el.textContent?.trim().slice(0, 40) || el.getAttribute('name') || el.tagName;
    // a stable index in document order, to check that Tab follows the reading order
    const all = [...document.querySelectorAll('*')];
    const wrap = Boolean(el.closest('.skip-link')) || /Skip to main content/.test(el.textContent || '');
    return { tag: el.tagName.toLowerCase(), name, visible, index: all.indexOf(el), tabindex: el.getAttribute('tabindex'), wrap };
  });
}

async function tabWalk(page, n) {
  const seen = [];
  for (let i = 0; i < n; i++) {
    await page.keyboard.press('Tab');
    const f = await focusInfo(page);
    if (f) seen.push(f);
  }
  return seen;
}

(async () => {
  const browser = await chromium.launch();
  for (const theme of ['light', 'dark']) {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, colorScheme: theme, acceptDownloads: true });
    await ctx.addInitScript(() => localStorage.setItem('df-onboarding-done', '1'));
    const page = await ctx.newPage();

    // K1 visible focus + K2 order + K3 no trap, on New analysis
    await page.goto(`${BASE}/`);
    await page.waitForLoadState('networkidle');
    const walk = await tabWalk(page, 30);
    const invisible = walk.filter((f) => !f.visible);
    record(`K1-${theme}`, walk.length > 5 && invisible.length === 0,
      `${walk.length} tab stops on New analysis; without a visible focus ring: ${invisible.map((f) => `${f.tag} "${f.name}"`).join(', ') || 'none'}`);
    const positive = await page.evaluate(() => [...document.querySelectorAll('[tabindex]')].filter((e) => Number(e.getAttribute('tabindex')) > 0).length);
    let backwards = 0;
    // Going back to the skip link is the page wrapping round after the browser's own controls, not a jump.
    for (let i = 1; i < walk.length; i++) if (walk[i].index < walk[i - 1].index && !walk[i].wrap) backwards++;
    if (theme === 'light') record('K2', positive === 0 && backwards === 0, `tabindex > 0: ${positive}; steps that go back in document order (wraps to the top excluded): ${backwards}`);

    // K3 on the result page, the densest screen: 250 Tabs must keep moving and wrap around
    await page.goto(`${BASE}/result/uniprot/A6NMZ7/28`);
    await page.waitForSelector('[data-testid=heatmap]');
    const long = await tabWalk(page, 250);
    let stuck = 0;
    for (let i = 3; i < long.length; i++) if (long[i].index === long[i - 1].index && long[i].index === long[i - 2].index) stuck++;
    if (theme === 'light') record('K3', stuck === 0 && long.length > 50, `250 Tabs on the result page, ${new Set(long.map((f) => f.index)).size} distinct stops, repeated-in-place stops: ${stuck}`);
    const invisibleResult = long.filter((f) => !f.visible);
    record(`K1-result-${theme}`, invisibleResult.length === 0,
      `result page focus ring missing on: ${[...new Set(invisibleResult.map((f) => `${f.tag} "${f.name}"`))].slice(0, 8).join(', ') || 'none'}`);

    if (theme === 'light') {
      // K4 UC-01 with the keyboard only
      await page.goto(`${BASE}/`);
      await page.waitForLoadState('networkidle');
      await page.getByLabel(/Tile sequence/).focus();
      await page.keyboard.type(SEQ);
      let reached = false;
      for (let i = 0; i < 12 && !reached; i++) {
        await page.keyboard.press('Tab');
        reached = await page.evaluate(() => document.activeElement?.textContent?.trim() === 'Predict');
      }
      if (reached) await page.keyboard.press('Enter');
      const slow = page.getByRole('button', { name: 'Start anyway' });
      if (await slow.isVisible().catch(() => false)) { await slow.focus(); await page.keyboard.press('Enter'); }
      const ok = await page.waitForSelector('[data-testid=heatmap]', { timeout: 20000 }).then(() => true, () => false);
      record('K4', reached && ok, `Predict reached by Tab: ${reached}; result shown: ${ok}`);

      // K5 matrix: arrows move, the card follows, Enter selects and the ranking marks the row, Esc leaves
      await page.goto(`${BASE}/result/uniprot/A6NMZ7/28`);
      await page.waitForSelector('[data-testid=heatmap]');
      await page.locator('[role=gridcell][tabindex="0"]').focus();
      await page.keyboard.press('ArrowDown'); await page.keyboard.press('ArrowRight'); await page.keyboard.press('ArrowRight');
      const cellLabel = await page.evaluate(() => document.activeElement?.getAttribute('aria-label'));
      const cardFollows = await page.getByTestId('cell-details').innerText();
      const isSub = cellLabel && !/no substitution/.test(cellLabel);
      if (!isSub) await page.keyboard.press('ArrowRight');
      await page.keyboard.press('Enter');
      const selected = await page.locator('[role=gridcell][aria-selected=true]').count();
      const current = await page.locator('[data-testid=rank-table] tr[aria-current=true]').count();
      await page.keyboard.press('Escape');
      const left = await page.evaluate(() => document.activeElement?.getAttribute('role') !== 'gridcell');
      record('K5', Boolean(cellLabel) && cardFollows.length > 0 && selected === 1 && current === 1 && left,
        `arrows moved to "${(cellLabel || '').slice(0, 40)}"; card filled: ${cardFollows.length > 0}; selected cells: ${selected}; ranking rows marked current: ${current}; Esc left the grid: ${left}`);

      // 29 Nov: a pick in a list moves the keyboard focus to the matrix cell (UX-17)
      const show = page.getByTestId('priority-panel').getByRole('button', { name: /^Show .* on the matrix$/ }).first();
      await show.focus();
      await page.keyboard.press('Enter');
      await page.waitForTimeout(600);
      const onCell = await page.evaluate(() => document.activeElement?.getAttribute('role') === 'gridcell' && document.activeElement?.getAttribute('aria-selected') === 'true');
      record('K5b', onCell, `Enter on a top-k substitution puts the focus on its selected matrix cell: ${onCell}`);

      // K6 dialog: focus inside, Tab stays inside, Esc closes and returns the focus
      const opener = page.getByRole('button', { name: 'Save to project' });
      await opener.focus();
      await page.keyboard.press('Enter');
      const dialog = page.getByRole('dialog');
      await dialog.waitFor();
      // showModal(): the page behind is inert. Chromium lets Tab pass once through the browser's own controls (focus
      // on <body>) before returning to the dialog; what must never happen is focus on page content behind the dialog.
      const inside = [];
      for (let i = 0; i < 12; i++) {
        inside.push(await page.evaluate(() => {
          const e = document.activeElement;
          return !e || e === document.body || Boolean(e.closest('dialog,[role=dialog]'));
        }));
        await page.keyboard.press('Tab');
      }
      await page.keyboard.press('Escape');
      const closed = !(await dialog.isVisible().catch(() => false));
      const back = await page.evaluate(() => document.activeElement?.textContent?.trim() === 'Save to project');
      record('K6', inside.every(Boolean) && closed && back, `focus never on the page behind the dialog over 12 Tabs: ${inside.filter(Boolean).length}/12; Esc closed: ${closed}; focus back on the opener: ${back}`);

      // K7 view radios with arrows, layer checkbox with Space
      const radio = page.getByRole('radio').first();
      await radio.focus();
      const checkedName = () => page.evaluate(() => document.querySelector('input[type=radio]:checked')?.closest('label')?.textContent?.trim().slice(0, 30));
      const before = await checkedName();
      await page.keyboard.press('ArrowRight');
      const after = await checkedName();
      const box = page.getByRole('checkbox', { name: 'ClinVar variants' });
      await box.focus();
      await page.keyboard.press('Space');
      const checked = await box.isChecked();
      await page.keyboard.press('Space');
      record('K7', before !== after && checked, `view radio ${before} -> ${after} with an arrow key; ClinVar toggled with Space: ${checked}`);

      // K11 exports with Enter
      const dl = page.waitForEvent('download', { timeout: 10000 }).then((d) => d.suggestedFilename(), () => null);
      await page.getByRole('button', { name: 'Export CSV' }).focus();
      await page.keyboard.press('Enter');
      const name = await dl;
      record('K11', Boolean(name), `Export CSV with Enter downloaded: ${name ?? 'nothing'}`);

      // C2 wild-type hatch and worded warnings; C3 ClinVar shapes, not colour only
      const hatch = await page.locator('[data-testid=heatmap] rect.cell').evaluateAll((els) => els.filter((e) => /wt-hatch/.test(e.getAttribute('style') || '')).length);
      record('C2', hatch === 28, `wild-type cells drawn with the hatch pattern: ${hatch}/28; warning banners carry a word label (checked in UX-16)`);
      await box.focus(); await page.keyboard.press('Space');
      await page.waitForSelector('[data-testid=heatmap] .glyph');
      const shapes = await page.locator('[data-testid=heatmap] .glyph').evaluateAll((els) => [...new Set(els.map((e) => `${e.tagName}${e.classList.contains('filled') ? '-filled' : ''}`))]);
      record('C3', shapes.length >= 2, `ClinVar markers use ${shapes.length} distinct shapes: ${shapes.join(', ')} (legend names each class)`);

      // C1 domain status in words and pattern, not colour alone
      const domainText = await page.getByTestId('domain-banner').innerText();
      record('C1-text', /Domain:/.test(domainText) && /[●▨◌○]/.test(domainText), `domain banner reads "${domainText.split('\n')[0]}" (glyph + words)`);
    }

    // axe on the main screens, this theme
    const screens = ['/', '/projects', '/protein/A6NMZ7', '/result/uniprot/A6NMZ7/28', '/result/uniprot/A6NMZ7/5', '/model', '/sources'];
    const violations = [];
    for (const s of screens) {
      await page.goto(`${BASE}${s}`);
      await page.waitForLoadState('networkidle');
      await page.waitForTimeout(400);
      const r = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
      for (const v of r.violations) violations.push(`${s} ${v.id} (${v.impact}): ${v.nodes[0]?.target.join(' ')}`);
    }
    record(`AXE-${theme}`, violations.length === 0, `${screens.length} screens; violations: ${violations.join(' | ') || 'none'}`);
    await ctx.close();
  }

  // C4: 200 % zoom on a 1280 px window is a 640 CSS px viewport; no content lost to a horizontal page scroll
  const zctx = await browser.newContext({ viewport: { width: 640, height: 800 }, deviceScaleFactor: 2 });
  await zctx.addInitScript(() => localStorage.setItem('df-onboarding-done', '1'));
  const zp = await zctx.newPage();
  const over = [];
  for (const s of ['/', '/projects', '/protein/A6NMZ7', '/result/uniprot/A6NMZ7/28', '/model']) {
    await zp.goto(`${BASE}${s}`);
    await zp.waitForLoadState('networkidle');
    const o = await zp.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    if (o > 0) over.push(`${s} +${o}px`);
  }
  record('C4', over.length === 0, `640 CSS px (200 % of 1280): horizontal page scroll on ${over.join(', ') || 'no screen'}`);
  await zctx.close();
  await browser.close();
  writeFileSync(OUT, JSON.stringify({ date: new Date().toISOString(), base: BASE, api: 'mock (VITE_MOCK=1)', results }, null, 2));
})().catch((e) => { console.error(e); process.exit(1); });
