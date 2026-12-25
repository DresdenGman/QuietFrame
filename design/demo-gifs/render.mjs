// Renders the two front-page GIFs.
//
//   python main.py                       # the demo service on 127.0.0.1:8081
//   node design/demo-gifs/render.mjs scenes    out/frames-scenes
//   node design/demo-gifs/render.mjs recording out/frames-recording
//   design/demo-gifs/encode.sh out/frames-scenes    assets/demo.gif
//   design/demo-gifs/encode.sh out/frames-recording assets/demo-recording.gif
//   node design/demo-gifs/render.mjs map out/map
//   magick out/map/map@2x.png -resize 1860x1110 -strip -define png:compression-level=9 assets/project-map.png
//
// Playwright is taken from lifelog/web (npm ci there first).
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, rmSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, '../../lifelog/web/package.json'));
const { chromium } = require('playwright');

const [mode, out] = process.argv.slice(2);
const FPS = 15;
const BASE = 'http://127.0.0.1:8081';
rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
let n = 0;
const shot = (page) => page.screenshot({ path: path.join(out, `f${String(n++).padStart(4, '0')}.png`) });

if (mode === 'scenes') {
  // Check the animation's text against the real engine before drawing it.
  const scenarios = await (await fetch(`${BASE}/api/demo/scenarios`)).json();
  await fetch(`${BASE}/api/events`, { method: 'DELETE' });
  const page = await browser.newPage({ viewport: { width: 960, height: 600 }, deviceScaleFactor: 2 });
  // Embed the shared scenes (design/scenes.json) at render time; the same
  // file is checked against the engine by tests/test_figure_scenes.py.
  const shared = JSON.parse(readFileSync(path.join(here, '../scenes.json'), 'utf8')).scenes
    .filter((s) => s.used_in.includes('demo.gif'));
  await page.addInitScript((scenes) => { window.QF_SCENES = scenes; }, shared);
  await page.goto('file://' + path.join(here, 'scenes.html'));
  await page.waitForFunction(() => window.SCENES);
  const scenes = await page.evaluate(() => window.SCENES);
  for (const [i, obs] of scenarios.entries()) {
    const g = await (await fetch(`${BASE}/api/observations`, {
      method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(obs),
    })).json();
    if (g.message !== scenes[i].msg || g.actionable !== scenes[i].act || obs.confidence !== scenes[i].conf) {
      throw new Error(`scene ${i + 1} does not match the engine: ${JSON.stringify(g)}`);
    }
  }
  await fetch(`${BASE}/api/events`, { method: 'DELETE' });
  const total = await page.evaluate(() => window.TOTAL);
  for (let k = 0; k < Math.round(total * FPS); k++) {
    await page.evaluate((t) => window.setFrame(t), k / FPS);
    await shot(page);
  }
} else if (mode === 'map') {
  // A still: `out` is the PNG path (drawn at 2x, downscaled by encode step below).
  const page = await browser.newPage({ viewport: { width: 1240, height: 740 }, deviceScaleFactor: 2 });
  await page.goto('file://' + path.join(here, 'project-map.html'));
  await page.screenshot({ path: path.join(out, 'map@2x.png') });
  n = 1;
} else if (mode === 'recording') {
  // A real run of the dashboard. The pointer is drawn into the page so it shows in the capture.
  await fetch(`${BASE}/api/events`, { method: 'DELETE' });
  const page = await browser.newPage({ viewport: { width: 1000, height: 625 }, deviceScaleFactor: 2, colorScheme: 'light' });
  await page.goto(BASE + '/');
  await page.waitForTimeout(600);
  await page.evaluate(() => {
    const c = document.createElement('div');
    c.id = 'qf-cursor';
    c.innerHTML = '<svg width="26" height="26" viewBox="0 0 26 26"><path d="M3 2 L3 21 L8.5 16 L12.5 24.5 L16 23 L12 14.8 L19.5 14.8 Z" fill="#0e0e0e" stroke="#f3f2ee" stroke-width="1.6" stroke-linejoin="round"/></svg><span></span>';
    Object.assign(c.style, { position: 'fixed', left: '0', top: '0', zIndex: 99, pointerEvents: 'none' });
    const st = document.createElement('style');
    st.textContent = '#qf-cursor span{position:absolute;left:-15px;top:-15px;width:30px;height:30px;border-radius:50%;border:3px solid #ff4f00;opacity:0}';
    document.body.append(c, st);
    window.qfMove = (x, y) => { c.style.transform = `translate(${x}px, ${y}px)`; };
    window.qfRing = (k) => { const s = c.querySelector('span'); s.style.opacity = 1 - k; s.style.transform = `scale(${0.5 + k})`; };
    window.qfMove(760, 560);
  });
  let cx = 760, cy = 560;
  const hold = async (sec) => { for (let k = 0; k < sec * FPS; k++) { await page.waitForTimeout(1000 / FPS); await shot(page); } };
  const moveTo = async (x, y, sec) => {
    const m = Math.round(sec * FPS), x0 = cx, y0 = cy;
    for (let k = 1; k <= m; k++) {
      const e = k / m, s = e < .5 ? 2 * e * e : 1 - Math.pow(-2 * e + 2, 2) / 2;
      cx = x0 + (x - x0) * s; cy = y0 + (y - y0) * s;
      await page.evaluate(([a, b]) => window.qfMove(a, b), [cx, cy]);
      await shot(page);
    }
  };
  let lastClick = 0;
  const click = async (name, sec = 0.55) => {
    const box = await page.getByRole('button', { name }).boundingBox();
    await moveTo(box.x + box.width * 0.72, box.y + box.height * 0.62, sec);
    await page.mouse.click(cx, cy);
    lastClick = Date.now();
    for (let k = 0; k <= 4; k++) { await page.evaluate((v) => window.qfRing(v), k / 4); await shot(page); }
  };
  // Framed on the scene buttons and the result panel; the page is not scrolled while recording.
  const top = await page.locator('.scene').first().evaluate((el) => el.getBoundingClientRect().top + scrollY - 58);
  await page.evaluate((v) => window.scrollTo(0, v), top);
  await hold(1.0);
  for (const name of [/Red light/, /Obstacle close ahead/, /Crosswalk/, /Low confidence/]) {
    await click(name);
    await hold(2.1);
  }
  // Two red-light reads inside the 3 s cooldown: the repeat is suppressed, not spoken again.
  // Frames are captured slower than real time, so check the real gap stays inside the cooldown.
  await click(/Red light/);
  const first = lastClick;
  await hold(0.4);
  await click(/Red light/, 0.07);
  if (lastClick - first > 2700) throw new Error(`second click came ${lastClick - first} ms later; the cooldown is 3 s`);
  if (!(await page.locator('.result.suppressed').count())) throw new Error('repeat was not suppressed');
  await hold(2.6);
  await moveTo(900, 590, 0.5);
  await hold(0.4);
}
await browser.close();
console.log(`${n} frames in ${out}`);
