import { smoothAltitude } from './core.js';
const STOPS = [[134, 182, 239], [42, 120, 214], [13, 54, 107]]; // pomaly -> rychlo
const LIFT = '#8493a3', RED = '#c8322b', INK = '#0d1b2a', MUT = '#536273';
const FONT = '-apple-system,system-ui,"Segoe UI",Roboto,sans-serif';

const BINS = Array.from({ length: 12 }, (_, i) => {
  const k = i / 11 * 2, a = Math.min(1, k | 0);
  return `rgb(${STOPS[a].map((c, j) => Math.round(c + (STOPS[a + 1][j] - c) * (k - a)))})`;
});

function fit(cv) {
  const d = Math.min(3, devicePixelRatio || 1), w = cv.clientWidth, h = cv.clientHeight;
  if (cv.width !== Math.round(w * d)) cv.width = Math.round(w * d);
  if (cv.height !== Math.round(h * d)) cv.height = Math.round(h * d);
  const g = cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h);
  return [g, w, h];
}

export function route(g, x, y, w, h, pts, s, lw = 4, mark = null) {
  if (pts.length < 2) return;
  let a = 1 / 0, b = -1 / 0, c = 1 / 0, d = -1 / 0;
  for (const p of pts) { a = Math.min(a, p.lat); b = Math.max(b, p.lat); c = Math.min(c, p.lon); d = Math.max(d, p.lon); }
  const kx = Math.cos((a + b) / 2 * Math.PI / 180), W = Math.max((d - c) * kx, 5e-4), H = Math.max(b - a, 5e-4);
  const k = Math.min(w / W, h / H), cx = (c + d) / 2, cy = (a + b) / 2;
  const X = p => x + w / 2 + (p.lon - cx) * kx * k, Y = p => y + h / 2 - (p.lat - cy) * k;
  const inLift = new Uint8Array(pts.length); s.lifts.forEach(l => inLift.fill(1, l.a, l.b + 1));
  g.lineCap = g.lineJoin = 'round';
  for (const pass of [1, 0]) {
    let key = null;
    for (let i = 1; i < pts.length; i++) {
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
  g.setLineDash([]);
  const dot = (p, r, col) => { g.beginPath(); g.arc(X(p), Y(p), r, 0, 7); g.fillStyle = col; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = lw / 2; g.stroke(); };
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

const L = 62, R = 16, T = 16, B = 30;
export const timeAt = (cv, pts, px) => {
  const k = Math.min(1, Math.max(0, (px - L) / (cv.clientWidth - L - R)));
  return at(pts, pts[0].t + k * (pts.at(-1).t - pts[0].t));
};

export function drawAltitude(cv, pts, s, mark) {
  const alt = smoothAltitude(pts); if (!alt || pts.length < 2) return false;
  const [g, w, h] = fit(cv);
  let lo = 1 / 0, hi = -1 / 0; for (const a of alt) { lo = Math.min(lo, a); hi = Math.max(hi, a); }
  const st = [10, 20, 50, 100, 200, 500, 1000].find(q => (hi - lo) / q <= 3) ?? 2000;
  lo = Math.floor(lo / st) * st; hi = Math.max(lo + st, Math.ceil(hi / st) * st);
  const t0 = pts[0].t, dt = pts.at(-1).t - t0 || 1;
  const X = i => L + (pts[i].t - t0) / dt * (w - L - R), Y = a => T + (hi - a) / (hi - lo) * (h - T - B);
  g.font = `13px ${FONT}`; g.fillStyle = MUT; g.strokeStyle = '#e3e8ed'; g.lineWidth = 1; g.textAlign = 'right'; g.textBaseline = 'middle';
  for (let a = lo; a <= hi; a += st) { g.beginPath(); g.moveTo(L, Y(a)); g.lineTo(w - R, Y(a)); g.stroke(); g.fillText(`${a} m`, L - 8, Y(a)); }
  g.textBaseline = 'alphabetic';
  const hm = t => new Date(t).toLocaleTimeString('sk', { hour: 'numeric', minute: '2-digit' });
  g.textAlign = 'left'; g.fillText(hm(t0), L, h - 9); g.textAlign = 'right'; g.fillText(hm(t0 + dt), w - R, h - 9);
  g.beginPath(); alt.forEach((a, i) => i ? g.lineTo(X(i), Y(a)) : g.moveTo(X(i), Y(a)));
  g.strokeStyle = '#2a78d6'; g.lineWidth = 2; g.lineJoin = 'round'; g.stroke();
  g.lineTo(X(alt.length - 1), h - B); g.lineTo(L, h - B); g.closePath(); g.fillStyle = 'rgba(42,120,214,.1)'; g.fill();
  if (mark != null) {
    g.beginPath(); g.moveTo(X(mark), T); g.lineTo(X(mark), h - B); g.strokeStyle = INK; g.lineWidth = 1; g.stroke();
    g.beginPath(); g.arc(X(mark), Y(alt[mark]), 5, 0, 7); g.fillStyle = INK; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke();
  }
  return alt;
}

export function shareImage(title, sub, stats, pts, s) {
  const cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1350;
  const g = cv.getContext('2d'), has = pts.length > 1;
  g.fillStyle = '#f3f6f9'; g.fillRect(0, 0, 1080, 1350);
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
