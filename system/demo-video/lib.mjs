// Recorder for the demo video: one browser context per scene, frames from the CDP screencast,
// captions and cut intervals stored beside them. assemble.py turns the scenes into one MP4.
import { createRequire } from 'node:module';
import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const require = createRequire(resolve(HERE, '../app/frontend/package.json'));
export const { chromium, request } = require('@playwright/test');

export const BASE = process.env.DEMO_BASE_URL ?? 'http://127.0.0.1:8090';
export const WORK = process.env.DEMO_WORK ?? join(HERE, '.work');

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const now = () => Date.now() / 1000;

/** A visible pointer and a click ripple: headless Chrome draws no mouse cursor. Styles go through CSSOM (CSP). */
function pointerOverlay() {
  if (location.protocol === 'about:') return;
  const install = () => {
    if (document.getElementById('demo-pointer')) return;
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.id = 'demo-pointer';
    svg.setAttribute('width', '24');
    svg.setAttribute('height', '24');
    svg.setAttribute('viewBox', '0 0 24 24');
    const path = document.createElementNS(ns, 'path');
    path.setAttribute('d', 'M4 2 L4 19 L8.5 14.8 L11.5 21.5 L14.6 20.1 L11.7 13.6 L18 13.6 Z');
    path.setAttribute('fill', '#fff');
    path.setAttribute('stroke', '#111');
    path.setAttribute('stroke-width', '1.6');
    svg.appendChild(path);
    Object.assign(svg.style, { position: 'fixed', left: '0', top: '0', zIndex: '2147483647', pointerEvents: 'none' });
    let [x, y] = JSON.parse(sessionStorage.getItem('demo-xy') ?? '[760,420]');
    const place = () => { svg.style.transform = `translate(${x - 4}px, ${y - 2}px)`; };
    place();
    document.body.appendChild(svg);
    addEventListener('mousemove', (e) => {
      x = e.clientX; y = e.clientY; place();
      sessionStorage.setItem('demo-xy', JSON.stringify([x, y]));
    }, true);
    addEventListener('mousedown', () => {
      const ring = document.createElement('div');
      Object.assign(ring.style, {
        position: 'fixed', left: `${x - 18}px`, top: `${y - 18}px`, width: '36px', height: '36px',
        borderRadius: '50%', border: '3px solid #f59e0b', zIndex: '2147483646', pointerEvents: 'none',
      });
      document.body.appendChild(ring);
      ring.animate([{ transform: 'scale(0.4)', opacity: 1 }, { transform: 'scale(1.3)', opacity: 0 }], 450);
      setTimeout(() => ring.remove(), 460);
      // A modal <dialog> is in the top layer; keep the pointer above it.
      const open = document.querySelector('dialog[open]');
      (open ?? document.body).appendChild(svg);
    }, true);
    new MutationObserver(() => {
      const open = document.querySelector('dialog[open]');
      const host = open ?? document.body;
      if (svg.parentNode !== host) host.appendChild(svg);
    }).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['open'] });
  };
  if (document.body) install(); else addEventListener('DOMContentLoaded', install);
}

export class Scene {
  static async open(name, { storageState, lang = 'vi', record = true } = {}) {
    const s = new Scene();
    s.name = name;
    s.dir = join(WORK, 'scenes', name);
    s.record = record;
    if (record) { rmSync(s.dir, { recursive: true, force: true }); mkdirSync(join(s.dir, 'frames'), { recursive: true }); }
    s.browser = await chromium.launch({
      channel: 'chromium',
      args: ['--force-device-scale-factor=1.25', '--window-size=1536,853', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--hide-scrollbars'],
    });
    s.context = await s.browser.newContext({ viewport: null, baseURL: BASE, storageState, acceptDownloads: true, locale: 'vi-VN' });
    await s.context.addInitScript((l) => {
      localStorage.setItem('df-onboarding-done', '1');
      if (!sessionStorage.getItem('demo-lang-set')) {
        if (l === 'vi') localStorage.setItem('df-lang', 'vi'); else localStorage.removeItem('df-lang');
        sessionStorage.setItem('demo-lang-set', '1');
      }
    }, lang);
    await s.context.addInitScript(pointerOverlay);
    s.page = await s.context.newPage();
    s.page.setDefaultTimeout(30_000);
    s.frames = [];
    s.caps = [];
    s.cuts = [];
    return s;
  }

  async start() {
    this.cdp = await this.context.newCDPSession(this.page);
    this.cdp.on('Page.screencastFrame', async (f) => {
      const file = join(this.dir, 'frames', `${String(this.frames.length).padStart(6, '0')}.jpg`);
      this.frames.push({ file, t: f.metadata.timestamp ?? now() });
      writeFileSync(file, Buffer.from(f.data, 'base64'));
      await this.cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
    });
    this.t0 = now();
    await this.cdp.send('Page.startScreencast', { format: 'jpeg', quality: 90, maxWidth: 1920, maxHeight: 960, everyNthFrame: 1 });
    // A repaint so that the first frame exists even on a still page.
    await this.page.mouse.move(761, 421);
    await this.page.mouse.move(760, 420);
    await sleep(300);
  }

  /** Caption shown from now until the next caption (or the end of the scene). Holds long enough to be read. */
  async cap(text, hold) {
    await this.settle();
    const t = now();
    this.caps.push({ t, text });
    this.lastCap = { t, min: hold ?? Math.max(2.8, text.length / 16) };
    await sleep(500);
  }

  /** Stay on the current screen until its caption has been on the video long enough (shortened waits do not count). */
  async settle() {
    if (!this.lastCap) return;
    const { t, min } = this.lastCap;
    const removed = this.cuts.filter((c) => c.a >= t).reduce((sum, c) => sum + (c.b - c.a - c.keep), 0);
    const wait = min - (now() - t - removed);
    if (wait > 0) await sleep(wait * 1000);
  }

  /** End the current caption here, once it has been readable, so that it never lies over the next screen. */
  async hide() {
    await this.settle();
    if (this.lastCap) this.caps.push({ t: now(), text: '' });
    this.lastCap = undefined;
  }

  async pause(s) { await sleep(s * 1000); }

  /** Run a slow step; in the video it is shortened to `keep` seconds. */
  async wait(fn, keep = 1.5) {
    const a = now();
    const out = await fn();
    const b = now();
    if (b - a > keep + 0.5) this.cuts.push({ a, b, keep });
    return out;
  }

  async scrollTo(locator, top = 90, dur = 900) {
    await locator.first().waitFor({ state: 'visible' });
    await locator.first().evaluate(async (el, [top, dur]) => {
      let box = el.parentElement;
      while (box && box !== document.body && box !== document.documentElement) {
        if (box.scrollHeight > box.clientHeight + 4 && /(auto|scroll)/.test(getComputedStyle(box).overflowY)) break;
        box = box.parentElement;
      }
      const win = !box || box === document.body || box === document.documentElement;
      const sc = win ? document.scrollingElement : box;
      const base = win ? 0 : box.getBoundingClientRect().top;
      const from = sc.scrollTop;
      const to = Math.max(0, Math.min(sc.scrollHeight - sc.clientHeight, from + el.getBoundingClientRect().top - base - top));
      if (Math.abs(to - from) < 4) return;
      const root = document.documentElement;
      const prev = root.style.scrollBehavior;
      root.style.scrollBehavior = 'auto';
      sc.style.scrollBehavior = 'auto';
      await new Promise((done) => {
        const t0 = performance.now();
        const step = (t) => {
          const k = Math.min(1, (t - t0) / dur);
          sc.scrollTop = from + (to - from) * (k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2);
          if (k < 1) requestAnimationFrame(step); else done();
        };
        requestAnimationFrame(step);
      });
      root.style.scrollBehavior = prev;
    }, [top, dur]);
    await sleep(350);
  }

  async hover(locator, { scroll = true } = {}) {
    const el = locator.first();
    await el.waitFor({ state: 'visible' });
    let box = await el.boundingBox();
    const h = await this.page.evaluate(() => innerHeight);
    if (scroll && box && (box.y < 70 || box.y + box.height > h - 20)) {
      await this.scrollTo(el, Math.max(90, (h - box.height) / 2), 700);
      box = await el.boundingBox();
    }
    const x = box.x + Math.min(box.width / 2, 220);
    const y = box.y + box.height / 2;
    const [px, py] = this.xy ?? [760, 420];
    const n = 28;
    for (let i = 1; i <= n; i++) {
      const k = i / n;
      const e = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
      await this.page.mouse.move(px + (x - px) * e, py + (y - py) * e);
      await sleep(14);
    }
    this.xy = [x, y];
  }

  async click(locator, after = 0.9) {
    await this.hover(locator);
    await sleep(250);
    await locator.first().click();
    await sleep(after * 1000);
  }

  async type(locator, text, delay = 45) {
    await this.click(locator, 0.2);
    await locator.first().pressSequentially(text, { delay });
    await sleep(400);
  }

  async go(path, after = 1.2) {
    await this.hide();
    await this.page.goto(path);
    await this.page.waitForLoadState('networkidle').catch(() => {});
    await sleep(after * 1000);
  }

  async end() {
    await this.settle();
    await sleep(600);
    const t1 = now();
    if (this.record) {
      await this.cdp.send('Page.stopScreencast').catch(() => {});
      writeFileSync(join(this.dir, 'scene.json'), JSON.stringify({ t0: this.t0, t1, frames: this.frames, caps: this.caps, cuts: this.cuts }));
    }
    const state = await this.context.storageState();
    await this.browser.close();
    console.log(`[scene ${this.name}] ${this.frames.length} frames, ${(t1 - this.t0).toFixed(1)} s raw`);
    return state;
  }

  async fail(err) {
    const file = join(WORK, `fail-${this.name}.png`);
    await this.page.screenshot({ path: file }).catch(() => {});
    console.error(`[scene ${this.name}] FAILED at ${this.page.url()} -> ${file}`);
    await this.browser.close();
    throw err;
  }
}
