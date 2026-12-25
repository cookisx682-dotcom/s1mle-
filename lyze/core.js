// Vypocty bez DOM: skoky zo senzora pohybu, zjazdy a vleky z GPS.
export const G = 9.80665;

const LOW = 4.5;        // m/s2, pod tymto telefon "pada"
const LAND = 12.5;      // m/s2, naraz pri dopade
const MAX_MEAN = 3.5;   // priemer vo vzduchu, odfiltruje odlahcenie v obluku
const MIN_AIR = 300, MAX_AIR = 4500, SPIKE = 90, VERIFY = 400;

export function jumpFromAir(air, speed) {
  return { air, h: G * air * air / 8, len: speed == null ? null : speed * air };
}

// push(t v ms, velkost zrychlenia vratane gravitacie v m/s2)
export class JumpDetector {
  constructor(onJump) { this.onJump = onJump; this.reset(); }
  reset() { this.state = 'ground'; this.pt = null; this.pm = null; }

  push(t, m) {
    if (this.pt != null && (t - this.pt > 250 || t <= this.pt)) this.reset();
    const cross = () => {
      if (this.pt == null || this.pm === m) return t;
      const k = (LOW - this.pm) / (m - this.pm);
      return this.pt + Math.min(1, Math.max(0, k)) * (t - this.pt);
    };
    if (this.state === 'verify') {
      this.peak = Math.max(this.peak, m);
      if (t - this.end > VERIFY || (m < LOW && this.peak >= LAND)) this.finish();
    }
    if (this.state === 'ground' && m < LOW) {
      Object.assign(this, { state: 'air', start: cross(), up: null, sum: 0, n: 0, peak: 0 });
    }
    if (this.state === 'air') {
      if (m < LOW) {
        this.up = null; this.peak = 0; this.sum += m; this.n++;
        if (t - this.start > MAX_AIR) this.state = 'toolong';
      } else {
        if (this.up == null) this.up = cross();
        this.peak = Math.max(this.peak, m);
        if (m >= LAND || t - this.up > SPIKE) { this.end = this.up; this.state = 'verify'; }
      }
    } else if (this.state === 'toolong' && m >= LOW) this.state = 'ground';
    this.pt = t; this.pm = m;
  }

  finish() {
    const ms = this.end - this.start;
    this.state = 'ground';
    if (ms >= MIN_AIR && ms <= MAX_AIR && this.sum / this.n <= MAX_MEAN && this.peak >= LAND)
      this.onJump({ start: this.start, end: this.end, air: ms / 1000, g: this.peak / G });
  }
}

export function distance(a, b) {
  const r = Math.PI / 180, dLat = (b.lat - a.lat) * r, dLon = (b.lon - a.lon) * r;
  const s = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLon / 2) ** 2;
  return 12742000 * Math.asin(Math.min(1, Math.sqrt(s)));
}

const GAP = 15000;      // dlhsi vypadok GPS nepocitame do vzdialenosti
const MAX_SPEED = 60;   // m/s

// Vrati bod na ulozenie, alebo null ked je nepresny.
export function makePoint(prev, t, c) {
  if (!(c.accuracy <= 50)) return null;
  const p = { t, lat: c.latitude, lon: c.longitude, alt: c.altitude ?? null, acc: Math.round(c.accuracy), v: null };
  if (prev) {
    const dt = (t - prev.t) / 1000;
    if (dt < 0.8) return null;
    const v = distance(prev, p) / dt;
    if (v > MAX_SPEED + 10) return null;
    if (dt * 1000 <= GAP) p.v = v;
  }
  if (c.speed != null && c.speed >= 0) p.v = c.speed;
  if (p.v > MAX_SPEED) return null;
  return p;
}

export function smoothAltitude(pts) {
  const first = pts.find(p => p.alt != null);
  if (!first) return null;
  let last = first.alt;
  const raw = pts.map(p => (last = p.alt ?? last));
  const out = new Array(raw.length);
  let a = 0, b = 0, sum = 0;
  for (let i = 0; i < raw.length; i++) {
    while (b < raw.length && pts[b].t <= pts[i].t + 6000) sum += raw[b++];
    while (pts[a].t < pts[i].t - 6000) sum -= raw[a++];
    out[i] = sum / (b - a);
  }
  return out;
}

const TURN = 20; // m prevysenia, aby sa smer povazoval za zmeneny

function legs(alt) {
  const pivots = [];
  let dir = 0, hi = 0, lo = 0;
  for (let i = 1; i < alt.length; i++) {
    if (dir >= 0 && alt[i] >= alt[hi]) hi = i;
    if (dir <= 0 && alt[i] <= alt[lo]) lo = i;
    if (dir >= 0 && alt[hi] - alt[i] >= TURN) { pivots.push(hi); dir = -1; lo = i; }
    else if (dir <= 0 && alt[i] - alt[lo] >= TURN) { pivots.push(lo); dir = 1; hi = i; }
  }
  if (dir) pivots.push(dir > 0 ? hi : lo);
  return pivots;
}

export function analyze(pts, jumps = []) {
  const n = pts.length;
  const step = new Float64Array(n), dts = new Float64Array(n);
  const s = { time: 0, moving: 0, dist: 0, drop: 0, max: 0, avg: 0, lost: 0, runs: [], lifts: [], jumps: [], bestH: 0, bestLen: 0, bestAir: 0 };
  const alt = smoothAltitude(pts);
  for (let i = 1; i < n; i++) {
    const dt = pts[i].t - pts[i - 1].t;
    if (dt > GAP) { s.lost += dt; continue; }
    dts[i] = dt;
    if (pts[i].v > 0.8) step[i] = distance(pts[i - 1], pts[i]);
  }
  if (n) s.time = pts[n - 1].t - pts[0].t;

  const lift = new Uint8Array(n);
  if (alt) {
    const pv = legs(alt);
    for (let k = 1; k < pv.length; k++) {
      let a = pv[k - 1], b = pv[k];
      const go = i => pts[i].v > 1.2;
      while (a < b - 1 && !(go(a) && go(a + 1))) a++;
      while (b > a + 1 && !(go(b) && go(b - 1))) b--;
      let d = 0, moving = 0;
      for (let i = a + 1; i <= b; i++) { d += step[i]; if (pts[i].v > 0.8) moving += dts[i]; }
      const dh = alt[pv[k]] - alt[pv[k - 1]], secs = (pts[b].t - pts[a].t) / 1000;
      const seg = { a, b, dist: d, moving, time: pts[b].t - pts[a].t, dh: Math.abs(dh), max: 0 };
      if (d < 80 || !secs) continue;
      if (dh < 0) s.runs.push(seg);
      else if (dh / secs > 0.4) { s.lifts.push(seg); lift.fill(1, a, b + 1); }
    }
  }
  // Max z medianu troch bodov, aby jeden zly GPS bod nespravil rekord.
  const med = i => {
    if (i < 1 || i >= n - 1 || !dts[i] || !dts[i + 1]) return 0;
    if (Math.max(pts[i - 1].acc, pts[i].acc, pts[i + 1].acc) > 25) return 0;
    return [pts[i - 1].v ?? 0, pts[i].v ?? 0, pts[i + 1].v ?? 0].sort((x, y) => x - y)[1];
  };
  for (let i = 1; i < n; i++) {
    if (lift[i]) continue;
    s.dist += step[i];
    if (pts[i].v > 0.8) s.moving += dts[i];
    s.max = Math.max(s.max, med(i));
  }
  for (const r of s.runs) {
    s.drop += r.dh;
    for (let i = r.a; i <= r.b; i++) r.max = Math.max(r.max, med(i));
  }
  s.avg = s.moving ? s.dist / (s.moving / 1000) : 0;
  s.jumps = jumps.filter(j => !s.lifts.some(l => j.t >= pts[l.a].t && j.t <= pts[l.b].t));
  for (const j of s.jumps) {
    s.bestH = Math.max(s.bestH, j.h); s.bestAir = Math.max(s.bestAir, j.air); s.bestLen = Math.max(s.bestLen, j.len ?? 0);
  }
  return s;
}

// Co sa deje prave teraz, z poslednych 20 sekund.
export function liveState(pts) {
  const n = pts.length;
  if (!n) return 'gps';
  const z = pts[n - 1];
  let i = n - 1;
  while (i > 0 && z.t - pts[i - 1].t <= 20000) i--;
  const w = pts.slice(i), half = w.length >> 1, secs = (z.t - w[0].t) / 1000;
  if (!(z.v > 0.8)) return 'stand';
  if (secs >= 12 && w.every(p => p.alt != null)) {
    const mean = q => q.reduce((x, p) => x + p.alt, 0) / q.length;
    if ((mean(w.slice(half)) - mean(w.slice(0, half))) / (secs / 2) > 0.4) return 'lift';
  }
  return 'ride';
}

export function toGPX(name, pts) {
  const esc = x => x.replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' })[c]);
  let seg = '', prev = null;
  for (const p of pts) {
    if (prev && p.t - prev.t > GAP) seg += '</trkseg><trkseg>\n';
    seg += `<trkpt lat="${p.lat.toFixed(6)}" lon="${p.lon.toFixed(6)}">${p.alt == null ? '' : `<ele>${p.alt.toFixed(1)}</ele>`}<time>${new Date(p.t).toISOString()}</time></trkpt>\n`;
    prev = p;
  }
  return `<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="Svah" xmlns="http://www.topografix.com/GPX/1/1"><trk><name>${esc(name)}</name><trkseg>\n${seg}</trkseg></trk></gpx>\n`;
}
