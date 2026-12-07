/* Beyond the Model: the film. One deterministic function of time, drawn on a canvas.
   window.FILM.renderAt(t, samples) draws the frame at time t (seconds); the recorder calls it frame by frame.
   All measured numbers come from data.js, which animation/build_data.py writes from the experiments. */
(() => {
'use strict';
const D = window.FILM_DATA, N = 4096, DUR = 120, TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const lerp = (a, b, u) => a + (b - a) * u;
const win = (t, a, b, fi = .6, fo = .5) => ss(a, a + fi, t) * (1 - ss(b - fo, b, t));
function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const fmt = n => Math.round(n).toLocaleString('en-US');

// ------------------------------------------------------------------------------------------- stage
const stage = document.getElementById('stage'), cv = document.getElementById('c'), ctx = cv.getContext('2d');
const scene = document.createElement('canvas'), sx_ = scene.getContext('2d');
const small = document.createElement('canvas'), sm = small.getContext('2d');
const RENDER = /[?&]render/.test(location.search);
if (RENDER) document.documentElement.classList.add('render');
let W = 0, H = 0, U = 1, CX = 0, CY = 0, PORT = false, PXS = 1;
function resize() {
  const r = stage.getBoundingClientRect();
  const dpr = RENDER ? 1 : Math.min(window.devicePixelRatio || 1, 1920 / Math.max(r.width, 1), 2);
  W = Math.max(2, Math.round(r.width * dpr)); H = Math.max(2, Math.round(r.height * dpr));
  cv.width = scene.width = W; cv.height = scene.height = H;
  small.width = Math.ceil(W / 4); small.height = Math.ceil(H / 4);
  PORT = H > W * 1.05; U = Math.min(W, H) / 2; PXS = Math.min(W, H) / 1080; CX = W / 2; CY = H * (PORT ? .455 : .485);
  stage.style.setProperty('--u', (Math.min(r.width, r.height) / 100) + 'px');
  layoutChanged();
}

// ------------------------------------------------------------------------------------------- per-particle constants
const rnd = mulberry32(20261207);
const h1 = new Float32Array(N), h2 = new Float32Array(N), h3 = new Float32Array(N);
const P0 = new Float32Array(N * 3), NV = new Float32Array(N * 3);
for (let i = 0; i < N; i++) {
  h1[i] = rnd(); h2[i] = rnd(); h3[i] = rnd();
  let x, y, z; do { x = rnd() * 2 - 1; y = rnd() * 2 - 1; z = rnd() * 2 - 1; } while (x * x + y * y + z * z > 1);
  P0[3 * i] = x * .95; P0[3 * i + 1] = y * .78; P0[3 * i + 2] = z * .95;
  NV[3 * i] = rnd() * 2 - 1; NV[3 * i + 1] = rnd() * 2 - 1; NV[3 * i + 2] = rnd() * 2 - 1;
}
// scene 1: true colour (bilinear blend of the project's four series colours) and the redrawn map
const S1 = D.s1, K1 = .66 / 32, TC = new Float32Array(N * 3), MAP = new Float32Array(N * 2), TR = new Float32Array(N * 2);
const C00 = [.15, .49, .88], C10 = [0, .72, .58], C01 = [.96, .45, .19], C11 = [.95, .65, 0];
for (let i = 0; i < N; i++) {
  const tx = S1.truth[2 * i], ty = S1.truth[2 * i + 1], u = tx / 63, v = ty / 63; TR[2 * i] = tx; TR[2 * i + 1] = ty;
  let m = 0; const c = [0, 0, 0];
  for (let k = 0; k < 3; k++) { c[k] = (C00[k] * (1 - u) + C10[k] * u) * (1 - v) + (C01[k] * (1 - u) + C11[k] * u) * v; m = Math.max(m, c[k]); }
  for (let k = 0; k < 3; k++) TC[3 * i + k] = Math.pow(c[k] / m, 1.25) * .98;
  MAP[2 * i] = S1.map[2 * i] * K1; MAP[2 * i + 1] = S1.map[2 * i + 1] * K1;
}
const EDG = Uint16Array.from(S1.edges), NE = EDG.length / 2;
// scene 2: measured response profile (log-interpolated between the measured shells)
const S2 = D.s2, lr2 = S2.r.map(Math.log), lv2 = S2.resp.map(Math.log);
function prof(d) {            // response at distance d (lattice steps), relative to the nearest shell
  if (d <= S2.r[0]) return 1;
  let k = 0; while (k < lr2.length - 2 && d > S2.r[k + 1]) k++;
  const u = (Math.log(d) - lr2[k]) / (lr2[k + 1] - lr2[k]);
  return Math.exp(lerp(lv2[k], lv2[k + 1], u) - lv2[0]);
}
const R0 = 2.5, P0R = prof(R0), realDent = d => Math.min(1, prof(d) / P0R), gravDent = d => Math.min(1, R0 / Math.max(d, 1e-6));
const DENT = new Float32Array(N), GRAV = new Float32Array(N), DIST = new Float32Array(N), ZS = 12 * K1;
for (let i = 0; i < N; i++) { DIST[i] = Math.hypot(TR[2 * i] - 32, TR[2 * i + 1] - 32); DENT[i] = realDent(DIST[i]); GRAV[i] = gravDent(DIST[i]); }
const gravMix = t => ss(34.4, 35.8, t) * (1 - ss(38.6, 39.8, t));
// scene 3: tiles
const S3 = D.s3, NT = S3.N;
let COLS = 75, ROWS = 40, CELL = .034; const TT = new Float32Array(NT);
function layoutChanged() {
  if (PORT) { COLS = 50; ROWS = 60; CELL = .0305; } else { COLS = 75; ROWS = 40; CELL = .034; }
  const r2 = mulberry32(5);
  for (let j = 0; j < NT; j++) { const col = j % COLS, row = Math.floor(j / COLS); TT[j] = 46.7 + 4.1 * ((col / COLS) * .82 + (row / ROWS) * .18) + .3 * r2(); }
  TSORT = Float32Array.from(TT).sort(); TREC = Float32Array.from(TT.filter((_, j) => S3.recheck[j])).sort();
}
let TSORT = new Float32Array(0), TREC = new Float32Array(0);
const countBelow = (arr, t) => { let lo = 0, hi = arr.length; while (lo < hi) { const m = (lo + hi) >> 1; if (arr[m] < t) lo = m + 1; else hi = m; } return lo; };
const A3 = S3.touching_alpha_L64, A4 = D.s4.fine_tuning[1].alpha[0];
// scene 5: wall
const S5 = D.s5, NW = S5.n_links, KW = .6 / 8.5, WM = new Float32Array(NW * 3), WDIR = new Float32Array(NW * 3), WLEN = new Float32Array(NW);
for (let j = 0; j < NW; j++) {     // data z (the hole's pole) -> screen up
  const x = S5.mid[3 * j], y = S5.mid[3 * j + 2], z = S5.mid[3 * j + 1], l = Math.hypot(x, y, z);
  WM[3 * j] = x * KW; WM[3 * j + 1] = y * KW; WM[3 * j + 2] = z * KW; WLEN[j] = l * KW;
  WDIR[3 * j] = x / l; WDIR[3 * j + 1] = y / l; WDIR[3 * j + 2] = z / l;
}
const AXMAP = [0, 2, 1];           // data axis -> world axis of the tile's normal
// hole schedule: the wall only ever shows hole sizes that were measured
const HOLE_T = [[91.6, 1], [96.3, 2], [96.62, 3], [96.94, 4], [97.22, 6], [97.5, 8], [97.74, 12], [97.98, 16], [98.22, 24], [98.46, 32], [98.7, 48], [98.94, 64], [99.26, 135], [99.66, 270], [100.06, 405], [100.54, 675]];
const BITS = {}; S5.hole.forEach((h, k) => BITS[h] = S5.bits_contig[k]);
const WREM = new Float32Array(NW).fill(1e9);
{ let prev = 0; for (const [t0, h] of HOLE_T) { for (let j = prev; j < h; j++) WREM[j] = t0 + (h - prev > 1 ? .28 * (j - prev) / (h - prev) : 0); prev = h; } }
function holeAt(t) { let h = 0; for (const [t0, hh] of HOLE_T) if (t >= t0) h = hh; return h; }
function bitsSmooth(t) { let v = 1; for (const [t0, hh] of HOLE_T) v = lerp(v, BITS[hh], ss(t0, t0 + .45, t)); return v; }

// ------------------------------------------------------------------------------------------- timeline
const T = { s1: 7, s2: 29, s3: 43, s4: 69, s5: 80, s6: 103, s7: 111 };
function coneOrder(t) { return 1 + 2 * ease(clamp((t - 58.6) / 1.8)) + 2 * ease(clamp((t - 61.6) / 2.2)); }
const kink = t => .2 * ss(71.4, 73.2, t);

// ------------------------------------------------------------------------------------------- layouts
function mk() { return { x: new Float32Array(N), y: new Float32Array(N), z: new Float32Array(N), r: new Float32Array(N), g: new Float32Array(N), b: new Float32Array(N), a: new Float32Array(N), s: new Float32Array(N), q: new Float32Array(N) }; }
const BA = mk(), BB = mk(), BM = mk();
function dust(B, t, reveal) {
  const cm = reveal ? ss(12.2, 14.2, t) : 0;
  for (let i = 0; i < N; i++) {
    const p = h1[i] * TAU;
    B.x[i] = P0[3 * i] + .02 * Math.sin(t * .31 + p); B.y[i] = P0[3 * i + 1] + .02 * Math.sin(t * .27 + p * 1.7); B.z[i] = P0[3 * i + 2] + .02 * Math.cos(t * .23 + p * 2.3);
    const tw = .62 + .38 * Math.sin(t * (.6 + h2[i]) + p * 3);
    B.r[i] = lerp(.66, TC[3 * i], cm); B.g[i] = lerp(.76, TC[3 * i + 1], cm); B.b[i] = lerp(1, TC[3 * i + 2], cm);
    B.a[i] = lerp(.55 * tw * (reveal ? 1 : .6), .8, cm); B.s[i] = lerp(.75 + .9 * h3[i] * h3[i], 1.15, cm); B.q[i] = 0;
  }
}
function sheet(B, t) {
  const dent = ss(33.0, 34.0, t) * (1 - ss(42.7, 43.3, t)), gm = gravMix(t), dim = 1 - .35 * ss(29.5, 32, t) * (1 - ss(42.6, 43.4, t));
  for (let i = 0; i < N; i++) {
    const dd = lerp(DENT[i], GRAV[i], gm), f = dim * (1 + 1.6 * dent * dd);
    B.x[i] = MAP[2 * i]; B.y[i] = MAP[2 * i + 1]; B.z[i] = ZS * dent * dd;
    B.r[i] = lerp(TC[3 * i], 1, gm * .8) * f; B.g[i] = lerp(TC[3 * i + 1], .6, gm * .8) * f; B.b[i] = lerp(TC[3 * i + 2], .3, gm * .8) * f; B.a[i] = .85; B.s[i] = 1.15; B.q[i] = 0;
  }
}
function tiles(B, t) {
  for (let i = 0; i < N; i++) {
    const j = TR[2 * i + 1] * 64 + TR[2 * i];
    if (j < NT) {
      const col = j % COLS, row = Math.floor(j / COLS), dt = t - TT[j];
      B.x[i] = (col - (COLS - 1) / 2) * CELL; B.y[i] = ((ROWS - 1) / 2 - row) * CELL; B.z[i] = 0; B.q[i] = CELL * .74; B.s[i] = .5;
      let r = .2, g = .3, b = .56, a = .5;
      if (dt > 0) {
        const fl = Math.exp(-dt / .16);
        if (S3.recheck[j]) { const hold = 1 - ss(1.3, 2.0, dt); r = lerp(.34, 1, hold); g = lerp(.2, .72, hold); b = lerp(.24, .2, hold); a = lerp(.42, 1, hold); }
        else { r = .34; g = .2; b = .24; a = .42; }
        r += fl * .9; g += fl * .9; b += fl * .9; a = Math.min(1, a + fl * .5);
      }
      B.r[i] = r; B.g[i] = g; B.b[i] = b; B.a[i] = a;
    } else {
      const p = h1[i] * TAU;
      B.x[i] = P0[3 * i] * 2.6 + .03 * Math.sin(t * .3 + p); B.y[i] = P0[3 * i + 1] * 1.9; B.z[i] = 1.6 + P0[3 * i + 2];
      B.r[i] = .5; B.g[i] = .6; B.b[i] = .9; B.a[i] = .16; B.s[i] = .8; B.q[i] = 0;
    }
  }
}
const CLUMP = []; { const r3 = mulberry32(77); for (let k = 0; k < 9; k++) { const a = r3() * TAU, rr = .12 + .46 * Math.sqrt(r3()); CLUMP.push([rr * Math.cos(a), (r3() - .5) * .5, rr * Math.sin(a)]); } }
function cone(B, t) {
  const n = coneOrder(t), e = kink(t), R = .62, Hh = .44, pass = win(t, 63.7, 66.5, .25, 2.2), col = ss(77.0, 79.5, t);
  for (let i = 0; i < N; i++) {
    const up = i & 1, m = i >> 1, rr = Math.sqrt((m + .5) / 2048), th = m * 2.399963;
    const hgt = Hh * (Math.pow(rr, n) * (1 - e) + e * rr);
    let x = R * rr * Math.cos(th), y = up ? hgt : -hgt, z = R * rr * Math.sin(th);
    if (col > 0) { const c = CLUMP[i % 9], u = ease(clamp(col * 1.5 - .5 * h2[i])), s = .05 + .05 * h3[i]; x = lerp(x, c[0] + NV[3 * i] * s, u); y = lerp(y, c[1] + NV[3 * i + 1] * s, u); z = lerp(z, c[2] + NV[3 * i + 2] * s, u); }
    B.x[i] = x; B.y[i] = y; B.z[i] = z;
    const core = Math.exp(-rr * rr * 30) * (.6 + 1.4 * pass), f = 1 + .55 * pass + core;
    if (up) { B.r[i] = .3 * f; B.g[i] = .58 * f; B.b[i] = 1 * f; } else { B.r[i] = 1 * f; B.g[i] = .64 * f; B.b[i] = .26 * f; }
    B.a[i] = .82; B.s[i] = 1.05; B.q[i] = 0;
  }
}
function wall(B, t) {
  const flow = ss(82.4, 84.6, t), solid = ss(82.8, 84.4, t);
  for (let i = 0; i < N; i++) {
    if (i < NW) {
      B.x[i] = WM[3 * i]; B.y[i] = WM[3 * i + 1]; B.z[i] = WM[3 * i + 2];
      B.r[i] = 1; B.g[i] = .8; B.b[i] = .42; B.a[i] = .85 * (1 - solid); B.s[i] = 1.1; B.q[i] = 0;
    } else {
      const j = (i * 7919) % NW, gone = t > WREM[j], u = (t * .2 + h1[i]) % 1, reach = gone ? 1.95 : 1, d = u * reach * WLEN[j];
      B.x[i] = WDIR[3 * j] * d; B.y[i] = WDIR[3 * j + 1] * d; B.z[i] = WDIR[3 * j + 2] * d;
      const out = clamp((u * reach - 1) / .95), edge = Math.pow(Math.sin(Math.PI * u), .6);
      B.r[i] = lerp(1, .55, out); B.g[i] = lerp(.86, .72, out); B.b[i] = lerp(.6, 1, out);
      B.a[i] = (gone ? .7 : .34) * edge * flow; B.s[i] = gone ? 1 : .75; B.q[i] = 0;
    }
  }
}
function minis(B, t) {
  const dx = PORT ? .37 : .5, R = PORT ? .15 : .19, Hh = PORT ? .16 : .2;
  for (let i = 0; i < N; i++) {
    const g = i % 5, m = Math.floor(i / 5), up = m & 1, mm = m >> 1, rr = Math.sqrt((mm + .5) / 410), th = mm * 2.399963 + t * .5;
    B.x[i] = (g - 2) * dx + R * rr * Math.cos(th); B.z[i] = R * rr * Math.sin(th); B.y[i] = (up ? 1 : -1) * Hh * Math.pow(rr, g + 1);
    if (g === 4) { if (up) { B.r[i] = .3; B.g[i] = .58; B.b[i] = 1; } else { B.r[i] = 1; B.g[i] = .64; B.b[i] = .26; } B.a[i] = .9; }
    else { B.r[i] = .56; B.g[i] = .66; B.b[i] = .9; B.a[i] = .55; }
    B.s[i] = 1; B.q[i] = 0;
  }
}
const SC = D.s7, SROW = [[SC.held, [.25, .9, .66]], [SC.partly, [1, .7, .22]], [SC.failed, [1, .4, .4]]];
function score(B, t) {
  const dx = PORT ? .158 : .2, dy = PORT ? .3 : .33, rd = PORT ? .056 : .07;
  for (let i = 0; i < N; i++) {
    const g = i % 20, m = Math.floor(i / 20); let row = 0, k = g; if (g >= SC.held + SC.partly) { row = 2; k = g - SC.held - SC.partly; } else if (g >= SC.held) { row = 1; k = g - SC.held; }
    const cnt = SROW[row][0], c = SROW[row][1], rr = Math.sqrt((m + .5) / 205), th = m * 2.399963, on = ss(112.0 + row * .5 + k * .05, 112.5 + row * .5 + k * .05, t);
    B.x[i] = (k - (cnt - 1) / 2) * dx + rd * rr * Math.cos(th); B.y[i] = (1 - row) * dy + rd * rr * Math.sin(th); B.z[i] = 0;
    B.r[i] = lerp(.6, c[0], on); B.g[i] = lerp(.7, c[1], on); B.b[i] = lerp(.95, c[2], on); B.a[i] = .8; B.s[i] = .95; B.q[i] = 0;
  }
}
const STATES = [
  { f: (B, t) => dust(B, t, true), tin: 0, tout: 18.0, swirl: .03 },
  { f: sheet, tin: 23.4, tout: 43.2, swirl: .12 },
  { f: tiles, tin: 46.2, tout: 53.6, swirl: .22 },
  { f: cone, tin: 56.6, tout: 79.6, swirl: .1 },
  { f: wall, tin: 82.6, tout: 102.4, swirl: .16 },
  { f: minis, tin: 104.6, tout: 110.2, swirl: .14 },
  { f: score, tin: 112.0, tout: 115.4, swirl: .3 },
  { f: (B, t) => dust(B, t, false), tin: 118.4, tout: 1e9, swirl: 0 },
];
function particles(t) {
  let k = 0; while (k < STATES.length - 1 && t >= STATES[k + 1].tin) k++;
  const S = STATES[k];
  if (t <= S.tout) { S.f(BM, t); return BM; }
  const Nx = STATES[k + 1], tau = (t - S.tout) / (Nx.tin - S.tout), sw = S.swirl;
  S.f(BA, t); Nx.f(BB, t);
  for (let i = 0; i < N; i++) {
    const u = ease(clamp((tau - .32 * h2[i]) / .68)), bump = Math.sin(Math.PI * u) * sw;
    BM.x[i] = lerp(BA.x[i], BB.x[i], u) + bump * NV[3 * i]; BM.y[i] = lerp(BA.y[i], BB.y[i], u) + bump * NV[3 * i + 1]; BM.z[i] = lerp(BA.z[i], BB.z[i], u) + bump * NV[3 * i + 2];
    BM.r[i] = lerp(BA.r[i], BB.r[i], u); BM.g[i] = lerp(BA.g[i], BB.g[i], u); BM.b[i] = lerp(BA.b[i], BB.b[i], u);
    BM.a[i] = lerp(BA.a[i], BB.a[i], u); BM.s[i] = lerp(BA.s[i], BB.s[i], u); BM.q[i] = lerp(BA.q[i], BB.q[i], u);
  }
  return BM;
}

// ------------------------------------------------------------------------------------------- camera
const KEYS = {
  spin: [[0, 0], [29, .0], [32.4, -.16], [43.2, .16], [46, 0]],
  yaw: [[0, -.4], [18, .28], [23.4, 0], [53.6, 0], [56.6, .35], [79.6, 3.3], [82.6, 3.75], [102.4, 5.75], [104.6, TAU], [115.4, TAU], [120, TAU + .5]],
  pitch: [[0, -.12], [18, -.12], [23.4, 0], [29, 0], [32.4, 1.06], [43.2, 1.06], [46, 0], [53.6, 0], [56.6, -.34], [79.6, -.34], [82.6, -.3], [102.4, -.3], [104.6, -.42], [110.2, -.42], [112, 0], [115.4, 0], [118.4, -.12]],
  dist: [[0, 4.7], [18, 4], [120, 4]],
  oy: [[0, 0], [18, 0], [23.4, .03], [29, .03], [32.6, .1], [42.6, .1], [46, 0], [53.6, 0], [56.6, .035], [79.6, .035], [82.6, -.03], [102.4, -.03], [104.6, 0]],
  roll: [[0, 0], [79.6, 0], [82.6, -.8], [102.4, -.8], [104.6, 0]],
  zoomP: [[0, 1], [29, 1], [32.6, .9], [42.6, .9], [46, 1]],
  zoom: [[0, 1], [18, 1], [23.4, .87], [29, .87], [32.6, 1.34], [42.6, 1.34], [46, 1], [53.6, 1], [56.6, .93], [79.6, .93], [82.6, .9], [102.4, .9], [104.6, 1]],
};
function key(ch, t) { const K = KEYS[ch]; if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t <= K[i][0]) return lerp(K[i - 1][1], K[i][1], ss(K[i - 1][0], K[i][0], t)); return K[K.length - 1][1]; }
let cam = null;
function setCam(t) {
  const sp = key('spin', t), yw = key('yaw', t), pt = key('pitch', t);
  cam = { cz: Math.cos(sp), sz: Math.sin(sp), cy: Math.cos(yw), sy: Math.sin(yw), cp: Math.cos(pt), sp: Math.sin(pt), d: key('dist', t), zm: PORT ? key('zoomP', t) : key('zoom', t), oy: PORT ? 0 : key('oy', t), cr: Math.cos(key('roll', t)), sr: Math.sin(key('roll', t)) };
}
const PR = [0, 0, 0];                      // screen x, screen y, scale
function proj(x, y, z) {
  const x1 = x * cam.cz - y * cam.sz, y1 = x * cam.sz + y * cam.cz;
  const x2 = x1 * cam.cy + z * cam.sy, z2 = -x1 * cam.sy + z * cam.cy;
  const y3 = y1 * cam.cp - z2 * cam.sp, z3 = y1 * cam.sp + z2 * cam.cp;
  const w = 4 / Math.max(.4, cam.d + z3) * cam.zm;
  const xr = x2 * cam.cr - y3 * cam.sr, yr = x2 * cam.sr + y3 * cam.cr;
  PR[0] = CX + xr * w * U; PR[1] = CY - (yr * w + cam.oy) * U; PR[2] = w; return PR;
}

// ------------------------------------------------------------------------------------------- drawing
const SX = new Float32Array(N), SY = new Float32Array(N), SW = new Float32Array(N);
const css = (r, g, b) => `rgb(${Math.min(255, r * 255) | 0},${Math.min(255, g * 255) | 0},${Math.min(255, b * 255) | 0})`;
function ring(g, radius, zf, segs) {     // circle in the sheet plane (x-y), height given by zf(radius)
  g.beginPath();
  for (let k = 0; k <= segs; k++) { const a = k / segs * TAU, p = proj(radius * Math.cos(a), radius * Math.sin(a), zf); k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); }
  g.stroke();
}
function ringY(g, radius, segs) {        // circle in the horizontal plane y = 0
  g.beginPath();
  for (let k = 0; k <= segs; k++) { const a = k / segs * TAU, p = proj(radius * Math.cos(a), 0, radius * Math.sin(a)); k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); }
  g.stroke();
}
function glow(g, x, y, rad, r, gg, b, a) {
  const gr = g.createRadialGradient(x, y, 0, x, y, rad);
  gr.addColorStop(0, `rgba(${r},${gg},${b},${a})`); gr.addColorStop(.25, `rgba(${r},${gg},${b},${a * .35})`); gr.addColorStop(1, `rgba(${r},${gg},${b},0)`);
  g.fillStyle = gr; g.globalAlpha = 1; g.fillRect(x - rad, y - rad, 2 * rad, 2 * rad);
}
function drawSample(g, t, wgt) {
  setCam(t);
  const B = particles(t);
  for (let i = 0; i < N; i++) { const p = proj(B.x[i], B.y[i], B.z[i]); SX[i] = p[0]; SY[i] = p[1]; SW[i] = p[2]; }

  // threads of entanglement (scene 1 and 2): the real neighbour graph found by the blind analysis
  const th = ss(12.2, 16.2, t) * (1 - ss(43.2, 44.6, t));
  if (th > 0) {
    const mp = ss(18.4, 23.2, t), la = lerp(.013, .34, Math.pow(mp, 6)) * th * wgt;
    g.lineWidth = Math.max(.6, lerp(.9, 1.15, mp) * PXS); g.strokeStyle = gravMix(t) > 0 ? `rgba(${lerp(150, 255, gravMix(t)) | 0},${lerp(185, 160, gravMix(t)) | 0},${lerp(255, 110, gravMix(t)) | 0},${la})` : `rgba(150,185,255,${la})`;
    g.beginPath();
    for (let e = 0; e < NE; e++) { const a = EDG[2 * e], b = EDG[2 * e + 1]; g.moveTo(SX[a], SY[a]); g.lineTo(SX[b], SY[b]); }
    g.stroke();
  }
  // a changing handful of those pairs lit up: a hint in the opening, then more and more as the pairs are read
  const spk = Math.max(win(t, 1.6, 7.8, 1.5, 1.2), ss(12.2, 13.4, t) * (1 - ss(18.6, 21.2, t)));
  if (spk > 0) {
    const frac = lerp(.007, .034, ss(12.2, 16.5, t)), thr = Math.cos(Math.PI * frac), soft = (1 - thr) * .6;
    g.lineWidth = 1.1 * PXS;
    for (let e = 0; e < NE; e++) { const v = Math.cos(t * 1.7 + e * 2.39996) - thr; if (v <= 0) continue; const a = EDG[2 * e], b = EDG[2 * e + 1]; g.strokeStyle = `rgba(170,200,255,${Math.min(1, v / soft) * lerp(.5, .36, ss(12.2, 16.5, t)) * spk * wgt})`; g.beginPath(); g.moveTo(SX[a], SY[a]); g.lineTo(SX[b], SY[b]); g.stroke(); }
  }
  // scene 2: after the sheet springs back, the shape gravity would have made lingers as a ghost
  const gh = ss(38.8, 40.0, t) * (1 - ss(42.5, 43.3, t));
  if (gh > 0) {
    const fz = rho => ZS * gravDent(rho);
    g.lineWidth = 1.2 * PXS; g.strokeStyle = `rgba(255,150,80,${.5 * gh * wgt})`;
    for (const rho of [2.5, 4, 6, 9, 13, 18, 24, 30]) ring(g, rho * K1, fz(rho), 80);
    g.strokeStyle = `rgba(255,150,80,${.28 * gh * wgt})`;
    for (let k = 0; k < 16; k++) { const a = k / 16 * TAU; g.beginPath(); for (let m = 0; m <= 40; m++) { const rho = 2.5 + 28.5 * Math.pow(m / 40, 1.6), p = proj(rho * K1 * Math.cos(a), rho * K1 * Math.sin(a), fz(rho)); m ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke(); }
  }
  // scene 3-4: the response spreading from the touching point; brightness falls as 1/distance
  if (t > 64.0 && t < 78) {
    const cut = lerp(3, .42, ss(71.4, 73.4, t));
    g.lineWidth = 1.7 * PXS;
    for (let k = 0; k < 40; k++) {
      const born = 64.2 + k * .5; if (t < born || born > 76.4) continue;
      const rho = (.05 + (t - born) * .26) * (1 - .9 * ss(75.0, 76.9, t)); if (rho > 1.75) continue;
      const a = Math.min(1, .16 / rho) * (1 - ss(cut * .75, cut * 1.15, rho)) * ss(0, .3, t - born) * (1 - ss(1.45, 1.75, rho)) * (1 - ss(76.2, 77.0, t));
      if (a < .004) continue; g.strokeStyle = `rgba(255,214,150,${a * wgt})`; ringY(g, rho, 96);
    }
  }
  // scene 5: the wall. Field lines from the charge to every tile; tiles that were removed let theirs escape
  const wl = ss(82.8, 84.6, t) * (1 - ss(102.2, 103.6, t));
  if (wl > 0) {
    const h = holeAt(t), kn = Math.pow(bitsSmooth(t), .55), o = proj(0, 0, 0), ox = o[0], oy = o[1], hs = .46 * KW;
    g.lineWidth = .8 * PXS; g.strokeStyle = `rgba(255,214,150,${.028 * wl * wgt})`; g.beginPath();
    for (let j = 0; j < NW; j++) { if (t > WREM[j]) continue; const p = proj(WM[3 * j], WM[3 * j + 1], WM[3 * j + 2]); g.moveTo(ox, oy); g.lineTo(p[0], p[1]); }
    g.stroke();
    const few = 1 - ss(8, 64, h);
    g.lineWidth = lerp(.8, 1.9, few) * PXS; g.strokeStyle = `rgba(150,190,255,${lerp(.16, .8, few) * wl * wgt})`; g.beginPath();
    for (let j = 0; j < NW; j++) { if (t <= WREM[j]) continue; const e = Math.min(1.95, 1 + (t - WREM[j]) * 1.4), p = proj(WM[3 * j] * e, WM[3 * j + 1] * e, WM[3 * j + 2] * e); g.moveTo(ox, oy); g.lineTo(p[0], p[1]); }
    g.stroke();
    if (t > WREM[0] && t < WREM[0] + 2.6) { const dt = t - WREM[0], p = proj(WM[0], WM[1], WM[2]); glow(g, p[0], p[1], (26 + 60 * dt) * PXS, 190, 220, 255, Math.exp(-dt / .7) * wl * wgt); }
    const cr = lerp(.42, 1, kn), cg = lerp(.52, .76, kn), cb = lerp(.82, .34, kn), base = lerp(.03, .085, kn);
    for (let j = 0; j < NW; j++) {
      const ax = AXMAP[S5.axis[j]]; let off = 0, fade = 1;
      if (t > WREM[j]) { const dt = t - WREM[j]; if (dt > 1.4) continue; off = dt * .42; fade = 1 - dt / 1.4; }
      const cx = WM[3 * j] + WDIR[3 * j] * off, cy = WM[3 * j + 1] + WDIR[3 * j + 1] * off, cz = WM[3 * j + 2] + WDIR[3 * j + 2] * off;
      const u = [0, 0, 0], v = [0, 0, 0]; u[(ax + 1) % 3] = hs; v[(ax + 2) % 3] = hs;
      g.beginPath(); let depth = 0;
      for (let c = 0; c < 4; c++) { const su = (c === 0 || c === 3) ? -1 : 1, sv = c < 2 ? -1 : 1, p = proj(cx + su * u[0] + sv * v[0], cy + su * u[1] + sv * v[1], cz + su * u[2] + sv * v[2]); c ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); depth += p[2]; }
      g.closePath();
      const near = clamp((depth / 4 / cam.zm - .86) / .3), al = base * (.45 + .55 * near) * wl * fade * wgt * (off > 0 ? 6 : 1);
      g.fillStyle = `rgba(${cr * 255 | 0},${cg * 255 | 0},${cb * 255 | 0},${al})`; g.fill();
      g.lineWidth = .7 * PXS; g.strokeStyle = `rgba(${cr * 255 | 0},${cg * 255 | 0},${cb * 255 | 0},${Math.min(1, al * 3.2)})`; g.stroke();
    }
    glow(g, ox, oy, 34 * PXS, 255, 236, 200, .9 * wl * wgt);
  }
  // scene 2: the weight
  const wg = win(t, 32.2, 43.4, .8, .8);
  if (wg > 0) { const drop = 1 - ss(32.2, 33.4, t), p = proj(0, 0, -.5 * drop + ZS * ss(33, 34, t)); glow(g, p[0], p[1], 34 * PXS * p[2], 255, 240, 215, wg * wgt); }

  // particles
  const sz = 1.55 * PXS;
  for (let i = 0; i < N; i++) {
    const a = B.a[i] * wgt; if (a < .004) continue;
    const w = SW[i], x = SX[i], y = SY[i]; if (x < -40 || x > W + 40 || y < -40 || y > H + 40) continue;
    g.globalAlpha = Math.min(1, a); g.fillStyle = css(B.r[i], B.g[i], B.b[i]);
    const q = B.q[i];
    if (q > .002) { const hs = Math.max(sz * B.s[i] * w, q * w * U * .5); g.fillRect(x - hs, y - hs, 2 * hs, 2 * hs); }
    else { const rad = sz * B.s[i] * w; if (rad < 1.1) g.fillRect(x - rad, y - rad, 2 * rad, 2 * rad); else { g.beginPath(); g.arc(x, y, rad, 0, TAU); g.fill(); } }
  }
  g.globalAlpha = 1;
}

// ------------------------------------------------------------------------------------------- words
const CAPS = [
  [1.0, 6.5, 'What if space is woven from quantum connections?'],
  [7.4, 11.8, 'We took a quantum material apart.<br><b>4,096</b> pieces, shuffled.'],
  [12.2, 17.6, 'We kept one thing: how strongly each pair is entangled.'],
  [18.2, 23.2, 'From that alone, a computer redrew where every piece belongs.', 'colour = each piece’s true place, never shown to the computer'],
  [23.7, 28.5, 'Space, rebuilt from connections.', 'all 8,064 links found · no wrong ones'],
  [29.3, 33.7, 'Does this space feel weight, the way real space does?'],
  [34.4, 38.7, '<span class="a">Gravity’s dent</span> would reach forever.'],
  [39.0, 42.9, 'This one heals within a few steps.'],
  [43.5, 47.1, 'So we searched for a material that bends space like gravity.'],
  [50.9, 53.5, '3,000 random materials. None passed.'],
  [54.1, 58.4, 'One design was left: energy levels that touch at a single point.'],
  [58.8, 63.5, 'Flatten that point, step by step …'],
  [64.1, 68.7, '… and its response takes <span class="g">gravity’s shape</span>.'],
  [69.4, 74.6, 'But it must be perfect. One part in ten thousand off, and the long reach fades.'],
  [75.0, 79.6, 'And when it feels its own field, it cancels it, or collapses.'],
  [80.4, 84.8, 'Gravity and electricity follow a rule our materials lack.'],
  [85.2, 90.9, 'Field lines tie every charge to any wall around it. A closed wall always knows what is inside.'],
  [91.3, 95.9, 'Remove <b>one</b> tile of 1,350, and it knows less than a third.'],
  [96.3, 102.5, 'The secret belongs to the whole wall, never to its parts. Our maps of space compared parts.'],
  [103.3, 110.2, 'And our best result? It follows from a formula published in 2018. Checking is part of the work.'],
  [110.9, 115.3, '20 predictions, written down before the experiments.<br><span class="g">11 held.</span> <span class="a">6 partly.</span> <span class="r">3 failed.</span>'],
  [115.9, 121, 'We did not find where gravity comes from.<br>We found where it isn’t.'],
];
const TAGS = [
  [7.4, 28.6, '01', 'Space from entanglement', 'real data · experiment 001'],
  [29.3, 43.0, '02', 'Does it feel weight?', 'measured response · experiment 002 · both shapes pinned at 2.5 steps'],
  [43.5, 53.5, '03', 'The search', 'real data · experiment 005'],
  [54.1, 68.8, '03', 'The search', 'energy surface, drawn in 2 of its 3 dimensions · measured values · experiment 005'],
  [69.4, 79.7, '04', 'Too perfect', 'measured value · experiment 005 · motion is an illustration'],
  [80.4, 102.6, '05', 'The wall’s secret', 'real data · experiment 007b'],
  [103.3, 110.3, '06', 'Checking', 'Park, Min, Hwang & Das Sarma · Physical Review B 98, 064425 (2018)'],
  [110.9, 115.4, '07', 'The score', 'pre-registered predictions · experiments 004 to 007b'],
];
const $ = id => document.getElementById(id), capsEl = $('caps'), hudsEl = $('huds'), labsEl = $('labels'), tagEl = $('tag');
const capNodes = CAPS.map(c => { const d = document.createElement('div'); d.className = 'cap'; d.innerHTML = c[2] + (c[3] ? `<small>${c[3]}</small>` : ''); capsEl.appendChild(d); return d; });
function hud(html) { const d = document.createElement('div'); d.className = 'hud'; d.innerHTML = html; hudsEl.appendChild(d); return d; }
function lab(cls, html) { const d = document.createElement('div'); d.className = 'lab ' + cls; d.innerHTML = html; labsEl.appendChild(d); return d; }
const hudS2 = hud(`<div class="row"><div class="cell"><div class="num a">3× weaker</div><div>gravity, 6 steps further out</div></div><div class="cell"><div class="num">2,000× weaker</div><div>this space, measured</div></div></div>`);
const hudS3 = hud(`<div class="row"><div class="cell"><div class="num" id="n_t">0</div><div>materials tested</div></div><div class="cell"><div class="num a" id="n_r">0</div><div>looked promising</div></div><div class="cell"><div class="num r" id="n_p">0</div><div>passed</div></div></div>`);
const GMAX = 4.4, gx = v => (v / GMAX * 100) + '%';
const hudG = hud(`<div id="g_title" style="margin-bottom:calc(var(--u)*1.2)">touching order 1</div><div class="gauge"><div class="track"></div>
  <div class="band" style="left:${gx(1.75)};width:${gx(.5)}"></div>
  ${[0, 1, 2, 3, 4].map(v => `<div class="tick" style="left:${gx(v)}"></div>`).join('')}
  <div class="tl" style="left:${gx(0)}">0 · no reach</div><div class="tl" style="left:${gx(2)};color:var(--green)">2 · gravity</div><div class="tl" style="left:${gx(4)}">4</div>
  <div class="mark" id="g_mark"></div><div class="val" id="g_val"></div></div>`);
const hudW = hud(`<div class="row"><div class="cell"><div class="num a" id="w_bits">1.000 bit</div><div>what the wall knows</div></div><div class="cell"><div class="num" id="w_miss">0</div><div>tiles missing, of 1,350</div></div></div><div class="bar"><div id="w_bar"></div></div>`);
const labGhost = lab('o', 'what gravity would do');
const labBand = lab('', 'orders 1 to 4 · published 2018'), labOurs = lab('a', 'order 5 · ours'), brBand = lab('br', ''), brOurs = lab('br a', ''), labN = [1, 2, 3, 4, 5].map(n => lab(n === 5 ? 'big a' : 'big', String(n)));
const labUp = lab('', 'empty levels'), labDn = lab('', 'filled levels');
const titleEl = $('title');
function place(el, x, y, z, dyU = 0) { const p = proj(x, y, z), r = stage.getBoundingClientRect(); el.style.left = (p[0] / W * 100) + '%'; el.style.top = `calc(${p[1] / H * 100}% + var(--u)*${dyU})`; }
function words(t) {
  setCam(t);
  const capY = PORT ? 71.5 : 81.5;
  CAPS.forEach((c, k) => { const o = win(t, c[0], c[1], .55, .45), n = capNodes[k]; n.style.opacity = o.toFixed(3); n.style.top = `calc(${capY}% + var(--u)*${((1 - ss(c[0], c[0] + .7, t)) * 1.2).toFixed(3)})`; n.style.visibility = o > 0 ? 'visible' : 'hidden'; });
  let tg = null, to = 0; for (const g of TAGS) { const o = win(t, g[0], g[1], .5, .5); if (o > to) { to = o; tg = g; } }
  tagEl.style.opacity = (to * .9).toFixed(3); if (tg && tagEl.dataset.k !== tg[1] + tg[4]) { tagEl.dataset.k = tg[1] + tg[4]; tagEl.innerHTML = `<i>${tg[2]}</i>${tg[3]}<span>${tg[4].split(' · ').join('<br>')}</span>`; }
  const hudY = PORT ? 15.5 : 5.2;
  for (const h of [hudS2, hudS3, hudG, hudW]) h.style.top = hudY + '%';
  hudS2.style.opacity = win(t, 39.3, 43.0).toFixed(3);
  hudS3.style.opacity = win(t, 46.3, 53.5).toFixed(3);
  $('n_t').textContent = fmt(countBelow(TSORT, t)); $('n_r').textContent = fmt(countBelow(TREC, t)); $('n_p').textContent = '0';
  // gauge: the marker glides, the number is shown only at measured values
  hudG.style.opacity = win(t, 56.4, 76.2).toFixed(3);
  const n = coneOrder(t), a13 = lerp(A3['1'], A3['3'], clamp((n - 1) / 2)), a35 = lerp(a13, A3['5'], clamp((n - 3) / 2)), gv = lerp(a35, A4, ss(71.4, 73.2, t));
  $('g_mark').style.left = gx(gv); $('g_val').style.left = gx(clamp(gv, .35, 4.05));
  const settled = Math.abs(n - Math.round(n)) < .004 && (t < 71.4 || t > 73.2), ord = Math.round(n);
  $('g_val').textContent = settled ? gv.toFixed(2) : ''; $('g_mark').style.background = (ord === 5 && settled && t < 71.4) ? 'var(--green)' : 'var(--amber)';
  $('g_mark').style.boxShadow = `0 0 calc(var(--u)*1.6) ${(ord === 5 && settled && t < 71.4) ? 'var(--green)' : 'var(--amber)'}`;
  $('g_title').textContent = t < 71.4 ? `touching order ${settled ? ord : (n < 3 ? '1 → 3' : '3 → 5')} · reach of its response` : (t < 73.2 ? 'order 5 with a small imperfection' : 'order 5, imperfect by 1 part in 10,000 · long-range reach');
  // wall
  hudW.style.opacity = win(t, 85.6, 102.4).toFixed(3);
  const h = holeAt(t), bits = BITS[h];
  $('w_bits').textContent = (bits >= .0995 ? bits.toFixed(3) : bits.toFixed(4)) + ' bit'; $('w_bar').style.width = (bitsSmooth(t) * 100) + '%';
  $('w_miss').textContent = fmt(h);
  // labels pinned to things in the scene
  labGhost.style.opacity = win(t, 35.4, 43.0).toFixed(3); place(labGhost, 0, 23 * K1, ZS * gravDent(23), -4.2);
  const dx = PORT ? .37 : .5, lo = win(t, 104.4, 110.2);
  labN.forEach((el, g) => { el.style.opacity = lo.toFixed(3); place(el, (g - 2) * dx, -.2, 0, 3.4); });
  const hw = PORT ? .15 : .19, top = PORT ? .2 : .25;
  for (const [txt, br, g0, g1] of [[labBand, brBand, 0, 3], [labOurs, brOurs, 4, 4]]) {
    const pa = proj((g0 - 2) * dx - hw, top, 0), xa = pa[0], pb = proj((g1 - 2) * dx + hw, top, 0), yy = pb[1] / H * 100;
    txt.style.opacity = br.style.opacity = lo.toFixed(3);
    br.style.left = ((xa + pb[0]) / 2 / W * 100) + '%'; br.style.width = ((pb[0] - xa) / W * 100) + '%'; br.style.top = `calc(${yy}% - var(--u)*2.2)`;
    txt.style.left = ((xa + pb[0]) / 2 / W * 100) + '%'; txt.style.top = `calc(${yy}% - var(--u)*${PORT && g0 === 4 ? 8.2 : 5.6})`;
  }
  const lc = win(t, 57.0, 63.2); labUp.style.opacity = lc.toFixed(3); labDn.style.opacity = lc.toFixed(3); place(labUp, 0, .44, 0, -5.4); place(labDn, 0, -.44, 0, 3.4);
  titleEl.style.opacity = ss(117.0, 118.6, t).toFixed(3); titleEl.style.top = PORT ? '40%' : '41%';
}

// ------------------------------------------------------------------------------------------- frame
let bg = null, bgKey = '';
function background() {
  if (bgKey !== W + 'x' + H) { bg = ctx.createRadialGradient(CX, CY, 0, CX, CY, Math.hypot(W, H) * .62); bg.addColorStop(0, '#0d1629'); bg.addColorStop(.55, '#070b16'); bg.addColorStop(1, '#03050a'); bgKey = W + 'x' + H; }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
}
function renderAt(t, samples = 1, shutter = .5 / 30) {
  t = clamp(t, 0, DUR);
  sx_.globalCompositeOperation = 'source-over'; sx_.globalAlpha = 1; sx_.clearRect(0, 0, W, H); sx_.globalCompositeOperation = 'lighter';
  for (let k = 0; k < samples; k++) drawSample(sx_, t + (samples > 1 ? ((k + .5) / samples - .5) * shutter : 0), 1 / samples);
  background();
  sm.globalCompositeOperation = 'source-over'; sm.clearRect(0, 0, small.width, small.height); sm.filter = `blur(${Math.max(1, 3.2 * PXS)}px)`; sm.drawImage(scene, 0, 0, small.width, small.height); sm.filter = 'none';
  ctx.globalCompositeOperation = 'lighter';
  ctx.globalAlpha = .85; ctx.drawImage(small, 0, 0, W, H);
  ctx.globalAlpha = 1; ctx.drawImage(scene, 0, 0);
  const fade = ss(0, 1.0, t) * (1 - ss(119.3, 120, t) * 0);
  if (fade < 1) { ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1 - fade; ctx.fillStyle = '#03050a'; ctx.fillRect(0, 0, W, H); }
  ctx.globalAlpha = 1;
  words(t);
}

// ------------------------------------------------------------------------------------------- player
let playing = false, t0 = 0, tNow = 0, idleTimer = 0;
const ui = $('ui'), playBtn = $('play'), seek = $('seek'), clock = $('clock');
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
function show(t) { tNow = t; renderAt(t, 1); seek.value = t; clock.textContent = `${mmss(t)} / ${mmss(DUR)}`; }
function loop(now) { if (!playing) return; let t = (now - t0) / 1000; if (t >= DUR) { t = DUR; playing = false; playBtn.textContent = 'Replay'; syncSound(); } show(t); if (playing) requestAnimationFrame(loop); }
// optional sound (a synthesised ambient bed); browsers only allow it after a click
let au = null, sound = false; const sndBtn = $('snd');
function syncSound() { if (!au) return; if (sound && playing) { try { au.currentTime = Math.min(tNow, DUR - .05); } catch (e) { } au.play().catch(() => { sound = false; sndBtn.textContent = 'Sound off'; sndBtn.setAttribute('aria-pressed', 'false'); }); } else au.pause(); }
sndBtn.addEventListener('click', () => { sound = !sound; if (sound && !au) { au = new Audio('soundtrack.mp3'); au.preload = 'auto'; } sndBtn.textContent = sound ? 'Sound on' : 'Sound off'; sndBtn.setAttribute('aria-pressed', String(sound)); syncSound(); });
function play() { if (tNow >= DUR) tNow = 0; playing = true; t0 = performance.now() - tNow * 1000; playBtn.textContent = 'Pause'; syncSound(); requestAnimationFrame(loop); }
function pause() { playing = false; playBtn.textContent = 'Play'; syncSound(); }
playBtn.addEventListener('click', () => playing ? pause() : play());
seek.addEventListener('input', () => { const was = playing; pause(); show(parseFloat(seek.value)); if (was) play(); });
window.addEventListener('keydown', e => { if (e.code === 'Space' && e.target === document.body) { e.preventDefault(); playing ? pause() : play(); } });
function wake() { ui.classList.remove('idle'); clearTimeout(idleTimer); idleTimer = setTimeout(() => playing && ui.classList.add('idle'), 2500); }
stage.addEventListener('pointermove', wake); stage.addEventListener('pointerdown', wake);
window.addEventListener('resize', () => { resize(); show(tNow); });
window.FILM = { renderAt: (t, s, sh) => { renderAt(t, s, sh); }, duration: DUR, ready: (document.fonts ? document.fonts.ready : Promise.resolve()) };
resize();
const m = /[?&]t=([\d.]+)/.exec(location.search);
if (RENDER) show(0);
else if (m) { show(parseFloat(m[1])); playBtn.textContent = 'Play'; }
else if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) { show(26); playBtn.textContent = 'Play'; }
else { show(0); play(); wake(); }
if (document.fonts) document.fonts.ready.then(() => { if (!playing) show(tNow); });
})();
