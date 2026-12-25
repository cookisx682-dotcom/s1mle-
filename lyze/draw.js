import { smoothAltitude } from './core.js';
import { C, Scene, fit, skier } from './scene.js';
const STOPS = [[52, 103, 176], [103, 170, 250], [238, 246, 255]]; // pomaly -> rychlo
const LIFT = '#7288a5', RED = C.coral, INK = C.ink, MUT = C.mut, CARD = '#13213a';
const FONT = '-apple-system,system-ui,"Segoe UI",Roboto,sans-serif';

const BINS = Array.from({ length: 12 }, (_, i) => {
  const k = i / 11 * 2, a = Math.min(1, k | 0);
  return `rgb(${STOPS[a].map((c, j) => Math.round(c + (STOPS[a + 1][j] - c) * (k - a)))})`;
});

export function route(g, x, y, w, h, pts, s, lw = 4, mark = null, only = null) {
  if (pts.length < 2) return;
  let a = 1 / 0, b = -1 / 0, c = 1 / 0, d = -1 / 0;
  for (const p of pts) { a = Math.min(a, p.lat); b = Math.max(b, p.lat); c = Math.min(c, p.lon); d = Math.max(d, p.lon); }
  const kx = Math.cos((a + b) / 2 * Math.PI / 180), W = Math.max((d - c) * kx, 5e-4), H = Math.max(b - a, 5e-4);
  const k = Math.min(w / W, h / H), cx = (c + d) / 2, cy = (a + b) / 2;
  const X = p => x + w / 2 + (p.lon - cx) * kx * k, Y = p => y + h / 2 - (p.lat - cy) * k;
  const inLift = new Uint8Array(pts.length); s.lifts.forEach(l => inLift.fill(1, l.a, l.b + 1));
  g.lineCap = g.lineJoin = 'round';
  // only = [[vlek?, od, do, priehladnost], ...] kresli iba cast, inak vsetko.
  for (const [pass, from, end, alpha] of only ?? [[1, 1, pts.length, 1], [0, 1, pts.length, 1]]) {
    let key = null; g.globalAlpha = alpha;
    for (let i = from; i < end; i++) {
      const gap = pts[i].t - pts[i - 1].t > 15000;
      const now = gap || inLift[i] !== pass ? null : pass ? 'L' : Math.min(11, Math.round(11 * (pts[i].v ?? 0) / Math.max(s.max, 5)));
      if (now !== key) {
        if (key != null) g.stroke();
        if (now != null) {
          g.beginPath(); g.moveTo(X(pts[i - 1]), Y(pts[i - 1]));
          g.strokeStyle = pass ? LIFT : BINS[now]; g.lineWidth = pass ? lw / 2 : lw; g.setLineDash(pass ? [lw * 1.5, lw * 1.5] : []);
        }
        key = now;
      }
      if (now != null) g.lineTo(X(pts[i]), Y(pts[i]));
    }
    if (key != null) g.stroke();
  }
  g.setLineDash([]); g.globalAlpha = 1;
  const dot = (p, r, col) => { g.beginPath(); g.arc(X(p), Y(p), r, 0, 7); g.fillStyle = col; g.fill(); g.strokeStyle = CARD; g.lineWidth = lw / 2; g.stroke(); };
  if (only) return [X, Y];
  for (const j of s.jumps) dot(pts[at(pts, j.t)], lw * 1.4, RED);
  if (mark != null) dot(pts[mark], lw * 1.9, INK);
}

export function at(pts, t) {
  let a = 0, b = pts.length - 1;
  while (a < b) { const m = (a + b) >> 1; if (pts[m].t < t) a = m + 1; else b = m; }
  return a;
}

export function drawTrack(cv, pts, s, mark) {
  const [g, w, h] = fit(cv);
  if (pts.length < 2) { g.fillStyle = MUT; g.font = `16px ${FONT}`; g.textAlign = 'center'; g.fillText('Trasa sa kreslí počas jazdy', w / 2, h / 2); return; }
  route(g, 20, 20, w - 40, h - 40, pts, s, 4, mark);
}

// Prehravanie: trasa sa dokresluje do vrstvy bokom, aby aj cely den isiel plynulo.
export function replay(cv, pts, s) {
  const n = pts.length, layer = document.createElement('canvas'), k = layer.getContext('2d');
  const jumps = s.jumps.map(j => at(pts, j.t)); let W = 0, H = 0, done = 0, P;
  const part = (c, w, h, only) => { P = route(c, 28, 48, w - 56, h - 76, pts, s, 4, null, only); };
  return (i, pulse, flip) => {
    const [g, w, h] = fit(cv);
    if (w !== W || h !== H) {
      W = w; H = h; done = 0; layer.width = cv.width; layer.height = cv.height; k.setTransform(g.getTransform());
      part(k, w, h, [[1, 1, n, 0.8], [0, 1, n, 0.25]]);
    }
    if (i > done) { part(k, w, h, [[0, done + 1, i + 1, 1]]); done = i; }
    g.drawImage(layer, 0, 0, w, h);
    const x = P[0](pts[i]), y = P[1](pts[i]);
    g.fillStyle = RED; for (const j of jumps) if (j <= i) { g.beginPath(); g.arc(P[0](pts[j]), P[1](pts[j]), 5.5, 0, 7); g.fill(); }
    if (pulse > 0) { g.globalAlpha = 1 - pulse; g.strokeStyle = RED; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 8 + 44 * pulse, 0, 7); g.stroke(); g.globalAlpha = 1; }
    skier(g, x, y, 0.12, 21, { flip, crouch: pulse > 0 ? 0.8 : 0.4, air: pulse > 0 ? 1 : 0 });
  };
}

const smooth = new WeakMap(); // len pre ulozene jazdy, tie sa uz nemenia
const L = 62, R = 16, T = 16, B = 30;
export const timeAt = (cv, pts, px) => {
  const k = Math.min(1, Math.max(0, (px - L) / (cv.clientWidth - L - R)));
  return at(pts, pts[0].t + k * (pts.at(-1).t - pts[0].t));
};

export function drawAltitude(cv, pts, s, mark) {
  if (!smooth.has(pts)) smooth.set(pts, smoothAltitude(pts));
  const alt = smooth.get(pts); if (!alt || pts.length < 2) return false;
  const [g, w, h] = fit(cv);
  let lo = 1 / 0, hi = -1 / 0; for (const a of alt) { lo = Math.min(lo, a); hi = Math.max(hi, a); }
  const st = [10, 20, 50, 100, 200, 500, 1000].find(q => (hi - lo) / q <= 3) ?? 2000;
  lo = Math.floor(lo / st) * st; hi = Math.max(lo + st, Math.ceil(hi / st) * st);
  const t0 = pts[0].t, dt = pts.at(-1).t - t0 || 1;
  const X = i => L + (pts[i].t - t0) / dt * (w - L - R), Y = a => T + (hi - a) / (hi - lo) * (h - T - B);
  g.font = `13px ${FONT}`; g.fillStyle = MUT; g.strokeStyle = '#22344f'; g.lineWidth = 1; g.textAlign = 'right'; g.textBaseline = 'middle';
  for (let a = lo; a <= hi; a += st) { g.beginPath(); g.moveTo(L, Y(a)); g.lineTo(w - R, Y(a)); g.stroke(); g.fillText(`${a} m`, L - 8, Y(a)); }
  g.textBaseline = 'alphabetic';
  const hm = t => new Date(t).toLocaleTimeString('sk', { hour: 'numeric', minute: '2-digit' });
  g.textAlign = 'left'; g.fillText(hm(t0), L, h - 9); g.textAlign = 'right'; g.fillText(hm(t0 + dt), w - R, h - 9);
  g.beginPath(); const every = Math.max(1, Math.floor(alt.length / 1500));
  for (let i = 0; i < alt.length; i += every) g.lineTo(X(i), Y(alt[i]));
  g.lineTo(X(alt.length - 1), Y(alt.at(-1)));
  g.strokeStyle = '#67aafa'; g.lineWidth = 2; g.lineJoin = 'round'; g.stroke();
  g.lineTo(X(alt.length - 1), h - B); g.lineTo(L, h - B); g.closePath(); g.fillStyle = 'rgba(103,170,250,.14)'; g.fill();
  if (mark != null) {
    g.beginPath(); g.moveTo(X(mark), T); g.lineTo(X(mark), h - B); g.strokeStyle = INK; g.lineWidth = 1; g.stroke();
    g.beginPath(); g.arc(X(mark), Y(alt[mark]), 5, 0, 7); g.fillStyle = INK; g.fill(); g.strokeStyle = CARD; g.lineWidth = 2; g.stroke();
  }
  return alt;
}

export function shareImage(title, sub, stats, pts, s) {
  const cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1350;
  const g = cv.getContext('2d'), has = pts.length > 1;
  g.fillStyle = C.bg; g.fillRect(0, 0, 1080, 1350);
  const sky = g.createLinearGradient(0, 0, 0, 820); sky.addColorStop(0, '#0b1730'); sky.addColorStop(1, '#24406d'); g.fillStyle = sky; g.fillRect(0, 0, 1080, 820);
  Scene.prototype.hills.call(null, g, 1080, 820, 3, 40, 230, 0.5, 1, '#1a2f52', '#223d67');
  g.fillStyle = INK; g.font = `800 76px ${FONT}`; g.fillText(title, 72, 140, 936);
  g.fillStyle = MUT; g.font = `38px ${FONT}`; g.fillText(sub, 72, 200, 936);
  if (has) route(g, 90, 270, 900, 520, pts, s, 10);
  stats.slice(0, 6).forEach(([k, v, u], i) => {
    const x = 72 + (i % 2) * 486, y = 930 + (i >> 1) * 150;
    g.fillStyle = INK; g.font = `800 80px ${FONT}`; g.fillText(v, x, y); const vw = g.measureText(v).width;
    g.fillStyle = MUT; g.font = `600 38px ${FONT}`; g.fillText(u, x + vw + 12, y); g.font = `34px ${FONT}`; g.fillText(k, x, y + 46);
  });
  return new Promise(r => cv.toBlob(r, 'image/png'));
}
