// Record the film frame by frame with headless Chromium (Playwright), then encode with ffmpeg.
//   node animation/render.cjs --w 1920 --h 1080 --fps 30 --out /path/frames [--from 0 --to 120] [--samples 3] [--stills 5,12.5,30]
// Frames are PNG files named f00000.png ...; see animation/README.md for the ffmpeg command.
const { chromium } = require('playwright');
const { mkdirSync } = require('node:fs');
const { pathToFileURL } = require('node:url');
const path = require('node:path');

const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const W = +arg('w', 1920), H = +arg('h', 1080), FPS = +arg('fps', 30), FROM = +arg('from', 0), TO = +arg('to', 120);
const SAMPLES = +arg('samples', 3), OUT = arg('out', 'frames'), STILLS = arg('stills', '');
const here = __dirname;
mkdirSync(OUT, { recursive: true });

(async () => {
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page.on('console', m => { if (m.type() === 'error') console.error('page error:', m.text()); });
page.on('pageerror', e => console.error('page exception:', e.message));
await page.goto(pathToFileURL(path.join(here, 'index.html')).href + '?render');
await page.evaluate(() => window.FILM.ready);
await page.waitForTimeout(300);

if (STILLS) {
  for (const s of STILLS.split(',')) {
    const t = parseFloat(s);
    await page.evaluate(([t, n, sh]) => window.FILM.renderAt(t, n, sh), [t, SAMPLES, 0.5 / FPS]);
    await page.screenshot({ path: path.join(OUT, `still_${t.toFixed(2).padStart(6, '0')}.png`) });
  }
} else {
  const f0 = Math.round(FROM * FPS), f1 = Math.round(TO * FPS);
  const t0 = Date.now();
  for (let f = f0; f < f1; f++) {
    await page.evaluate(([t, n, sh]) => window.FILM.renderAt(t, n, sh), [f / FPS, SAMPLES, 0.5 / FPS]);
    await page.screenshot({ path: path.join(OUT, `f${String(f).padStart(5, '0')}.png`) });
    if ((f - f0) % 150 === 0) console.log(`frame ${f} (${f - f0}/${f1 - f0}) ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
}
await browser.close();
})();
