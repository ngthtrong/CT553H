// Rasterise the diagram HTML files and report text defects.
//
//   node presentation/render_diagram.js <slug> [<slug> ...]
//
// Uses the Playwright already installed for the web app (system/app/frontend/node_modules).
// For each slug it writes presentation/assets/slides/<slug>.png at 2.5x and prints, as JSON:
// whether the web font actually loaded, and any text that leaves the canvas, runs past the box
// it sits in, or overlaps another label.

const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(__dirname, 'assets', 'slides');
const { chromium } = require(path.join(ROOT, 'system', 'app', 'frontend', 'node_modules', 'playwright'));

const inspect = () => {
  const svg = document.querySelector('svg');
  const vb = svg.viewBox.baseVal;
  const texts = [...svg.querySelectorAll('text')].map(t => ({ s: t.textContent, b: t.getBBox() }));
  const boxes = [...svg.querySelectorAll('rect')]
    .map(r => r.getBBox())
    .filter(b => b.width >= 40 && b.height >= 26 && b.width < vb.width - 20);
  const found = [];
  texts.forEach((a, i) => {
    const A = a.b;
    if (A.x < 2 || A.y < 0 || A.x + A.width > vb.width - 2 || A.y + A.height > vb.height) {
      found.push(`off canvas: "${a.s}" at x=${Math.round(A.x)} w=${Math.round(A.width)}`);
    }
    // Probe both the middle and the left edge, so a label that starts inside a card and runs out
    // the far side is still measured against that card.
    const cy = A.y + A.height / 2;
    const inside = (r, px) => px > r.x && px < r.x + r.width && cy > r.y && cy < r.y + r.height;
    const home = boxes
      .filter(r => inside(r, A.x + A.width / 2) || inside(r, A.x + 2))
      .sort((p, q) => p.width * p.height - q.width * q.height)[0];
    if (home && (A.x < home.x + 3 || A.x + A.width > home.x + home.width - 3)) {
      found.push(`past its box: "${a.s}" is ${Math.round(A.width)} wide in ${Math.round(home.width)}`);
    }
    if (home && (A.y < home.y + 2 || A.y + A.height > home.y + home.height - 2)) {
      found.push(`crosses the top or bottom of its box: "${a.s}"`);
    }
    texts.slice(i + 1).forEach(c => {
      const C = c.b;
      const w = Math.min(A.x + A.width, C.x + C.width) - Math.max(A.x, C.x);
      const h = Math.min(A.y + A.height, C.y + C.height) - Math.max(A.y, C.y);
      if (w > 2 && h > 5) found.push(`overlap ${Math.round(w)}x${Math.round(h)}px: "${a.s}" / "${c.s}"`);
    });
  });
  return found;
};

(async () => {
  const slugs = process.argv.slice(2);
  const browser = await chromium.launch();
  const report = {};
  for (const slug of slugs) {
    const page = await browser.newPage({ deviceScaleFactor: 2.5, viewport: { width: 1480, height: 900 } });
    await page.goto('file://' + path.join(OUT, slug + '.html'), { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    // The family the SVG actually asks for must be one the browser loaded, whatever it is called.
    const font = await page.evaluate(() => {
      const want = (getComputedStyle(document.querySelector('svg text')).fontFamily.split(',')[0] || '')
        .replace(/['"]/g, '').trim();
      const loaded = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family);
      return { want, loaded: [...new Set(loaded)], ok: loaded.includes(want) };
    });
    const issues = await page.evaluate(inspect);
    await page.locator('svg').first().screenshot({ path: path.join(OUT, slug + '.png') });
    report[slug] = { font, issues };
    await page.close();
  }
  await browser.close();
  console.log(JSON.stringify(report, null, 1));
})().catch(e => { console.error(e); process.exit(1); });
