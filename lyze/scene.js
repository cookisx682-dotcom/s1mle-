// Nocny svah: kreslene hory, svetla, ratrak, sneh a lyziar.
export const C = { bg: '#0a1424', ink: '#f4f7fb', mut: '#a3b4ca', amber: '#ffc24b', coral: '#ff6b5e', snow: '#a9c2e6' };
export const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };

// Platno prisposobene displeju, vrati [kontext, sirka, vyska].
export function fit(cv, cap = 3) {
  const d = Math.min(cap, devicePixelRatio || 1), w = cv.clientWidth, h = cv.clientHeight;
  if (cv.width !== Math.round(w * d)) cv.width = Math.round(w * d);
  if (cv.height !== Math.round(h * d)) cv.height = Math.round(h * d);
  const g = cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h);
  return [g, w, h];
}

// Lyziar v metroch, k = pixelov na meter, a = sklon, crouch 0..1, air 0..1
export function skier(g, x, y, a, k, { crouch = 0.4, air = 0, flip = false } = {}) {
  g.save(); g.translate(x, y); g.scale(flip ? -k : k, k); g.rotate(a); g.lineCap = g.lineJoin = 'round';
  const c = crouch, hip = [-0.2 - 0.12 * c, -0.92 + 0.26 * c], knee = [0.24 + 0.08 * c, -0.52 + 0.06 * c];
  const sh = [0.16 + 0.24 * c, -1.42 + 0.44 * c], head = [sh[0] + 0.13, sh[1] - 0.2];
  const hand = [sh[0] + 0.46, sh[1] + 0.36 - 0.42 * air], elbow = [sh[0] + 0.16, sh[1] + 0.36 - 0.16 * air];
  const line = (col, w, ...p) => { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.strokeStyle = col; g.lineWidth = w; g.stroke(); };
  line('#6f86a8', 0.17, hip, [knee[0] + 0.1, knee[1]], [0.1, -0.12]);
  line('#8ea2bf', 0.035, [hand[0] - 0.05, hand[1]], [hand[0] - 0.95, hand[1] + 0.5 - 0.25 * air]);
  g.beginPath(); g.moveTo(-0.85, -0.02); g.lineTo(0.72, -0.02); g.quadraticCurveTo(0.9, -0.03, 0.98, -0.16); g.strokeStyle = C.amber; g.lineWidth = 0.07; g.stroke();
  line('#dfe8f5', 0.2, hip, knee, [0, -0.16]);
  line('#22344f', 0.2, [0, -0.18], [0.05, -0.1]);
  line(C.coral, 0.36, [hip[0] + 0.04, hip[1] - 0.06], sh);
  line('#d94c40', 0.15, sh, elbow, hand);
  g.beginPath(); g.arc(head[0], head[1], 0.17, 0, 7); g.fillStyle = '#f4f7fb'; g.fill();
  line('#0a1424', 0.1, [head[0] + 0.08, head[1] + 0.01], [head[0] + 0.15, head[1] + 0.02]);
  g.restore();
}

const TILT = 0.3, KICK = 780;
const ground = x => {
  const u = ((x % KICK) + KICK) % KICK - 420;
  const kick = u < 0 || u > 145 ? 0 : u < 115 ? 30 * (u / 115) ** 2 : 30 * (1 - (u - 115) / 30);
  return TILT * x + 7 * Math.sin(x / 150) + 3 * Math.sin(x / 61 + 1) - kick;
};
const ridge = (seed, i, lo, hi) => lo + (hi - lo) * hash(seed + i) * (i & 1 ? 1 : 0.45);

export class Scene {
  constructor(cv, { snow = 70, at = 0.36, level = 0.66 } = {}) {
    Object.assign(this, { cv, at, level, x: 120, vy: 0, air: 0, a: 0.3, crouch: 0.4, clock: 0, on: false, spray: [] });
    this.y = ground(this.x);
    this.flakes = Array.from({ length: snow }, (_, i) => ({ x: hash(i), y: hash(i + 500), r: 0.6 + 1.9 * hash(i + 900) ** 2 }));
    this.loop = t => { if (!this.on) return; this.id = requestAnimationFrame(this.loop); const dt = Math.min(0.04, (t - (this.last ?? t)) / 1000); this.last = t; this.move(dt); this.draw(); };
  }
  start() {
    if (this.on) return;
    if (still()) return void requestAnimationFrame(() => this.draw());
    this.on = true; this.last = null; this.id = requestAnimationFrame(this.loop);
  }
  stop() { this.on = false; cancelAnimationFrame(this.id); }

  move(dt) {
    if (!dt) return;
    const V = 165, grav = 330; this.clock += dt; this.x += V * dt;
    const gy = ground(this.x), fly = this.y + this.vy * dt + grav * dt * dt / 2;
    if (fly < gy - 0.4) { this.y = fly; this.vy += grav * dt; this.air += dt; }
    else {
      if (this.air > 0.25) for (let i = 0; i < 16; i++) this.puff(1.6);
      this.y = gy; this.vy = (gy - ground(this.x - V * dt)) / dt; this.air = 0;
      if (hash(this.clock) > 0.35) this.puff(0.7);
    }
    const target = Math.atan2(this.air ? this.vy * 0.75 : this.vy, V);
    this.a += (target - this.a) * Math.min(1, dt * 9);
    this.crouch += ((this.air > 0.1 ? 0.75 : 0.35 + 0.15 * Math.sin(this.clock * 2)) - this.crouch) * Math.min(1, dt * 7);
    for (const p of this.spray) { p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 220 * dt; p.life -= dt; }
    this.spray = this.spray.filter(p => p.life > 0);
  }
  puff(k) { this.spray.push({ x: this.x - 14, y: this.y - 2, vx: 60 + 70 * Math.random(), vy: (-20 - 60 * Math.random()) * k, life: 0.3 + 0.4 * Math.random(), r: 1 + 1.6 * Math.random() }); }

  draw() {
    const [g, w, h] = fit(this.cv, 2); if (!w || !h) return;
    const cx = this.x - w * this.at, cy = TILT * this.x - h * this.level, t = this.clock;
    let f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#0b1730'); f.addColorStop(0.55, '#24406d'); f.addColorStop(1, C.bg);
    g.fillStyle = f; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) {
      g.globalAlpha = 0.35 + 0.45 * hash(i + 40) * (0.6 + 0.4 * Math.sin(t * (1 + hash(i)) + i));
      g.fillStyle = '#fff'; const r = hash(i + 80) > 0.85 ? 1.3 : 0.8; g.beginPath(); g.arc(hash(i) * w, hash(i + 20) * h * 0.5, r, 0, 7); g.fill();
    }
    g.globalAlpha = 1;
    this.hills(g, w, h, 3, cx * 0.03, 96, 0.2, 0.5, '#1d3459', '#31507f');
    this.hills(g, w, h, 71, cx * 0.08, 74, 0.38, 0.6, '#152847', '#213c66');
    this.groomer(g, w, h, cx * 0.08, t);

    const Y = x => ground(x) - cy;
    for (let i = Math.floor((cx - 60) / 58); i * 58 < cx + w + 60; i++) {
      if (hash(i + 7) < 0.42) continue;
      const x = i * 58 + 30 * hash(i + 3); this.tree(g, x - cx, Y(x) + 6, 30 + 46 * hash(i + 9));
    }
    const lamps = [];
    for (let i = Math.floor((cx - 160) / 390); i * 390 < cx + w + 160; i++) { const x = i * 390 + 60; lamps.push([x - cx, Y(x)]); }
    g.beginPath(); g.moveTo(0, h);
    for (let x = 0; x <= w + 6; x += 6) g.lineTo(x, Y(x + cx));
    g.lineTo(w, h); g.closePath();
    f = g.createLinearGradient(0, h * 0.5, 0, h); f.addColorStop(0, C.snow); f.addColorStop(0.4, '#4d6b9b'); f.addColorStop(0.75, '#1a2d4d'); f.addColorStop(1, C.bg);
    g.fillStyle = f; g.fill();
    g.save(); g.clip();
    for (const [x, y] of lamps) this.glow(g, x + 26, y + 12, 130, 0.5);
    g.restore();
    for (const [x, y] of lamps) {
      g.strokeStyle = '#0c1930'; g.lineWidth = 4; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y + 4); g.lineTo(x, y - 104); g.lineTo(x + 20, y - 108); g.stroke();
      this.glow(g, x + 22, y - 104, 70, 0.55); g.fillStyle = '#fff3d6'; g.beginPath(); g.arc(x + 22, y - 104, 4, 0, 7); g.fill();
    }
    g.fillStyle = '#eef5ff';
    for (const p of this.spray) { g.globalAlpha = Math.min(1, p.life * 2.5); g.beginPath(); g.arc(p.x - cx, p.y - cy, p.r, 0, 7); g.fill(); }
    g.globalAlpha = 1;
    skier(g, this.x - cx, this.y - cy, this.a, 30, { crouch: this.crouch, air: Math.min(1, this.air * 3) });
    g.fillStyle = '#fff';
    this.flakes.forEach((p, i) => {
      const sp = 0.05 + p.r * 0.035; let x = (p.x - t * sp * 1.3 + 0.012 * Math.sin(t + i)) % 1; if (x < 0) x += 1;
      g.globalAlpha = 0.35 + p.r * 0.2; g.beginPath(); g.arc(x * w, (p.y + t * sp * 2) % 1 * h, p.r, 0, 7); g.fill();
    });
    g.globalAlpha = 1;
    f = g.createLinearGradient(0, h - 50, 0, h); f.addColorStop(0, 'rgba(10,20,36,0)'); f.addColorStop(1, C.bg); g.fillStyle = f; g.fillRect(0, h - 50, w, 50);
  }
  glow(g, x, y, r, a) {
    const f = g.createRadialGradient(x, y, 0, x, y, r); f.addColorStop(0, `rgba(255,206,110,${a})`); f.addColorStop(1, 'rgba(255,206,110,0)');
    g.fillStyle = f; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  hills(g, w, h, seed, off, step, top, bottom, dark, light) {
    const y = i => h * (bottom - (bottom - top) * ridge(seed, i, 0, 1)), a = Math.floor(off / step) - 1, b = a + Math.ceil(w / step) + 3;
    g.beginPath(); g.moveTo(a * step - off, h); for (let i = a; i <= b; i++) g.lineTo(i * step - off, y(i)); g.lineTo(b * step - off, h); g.closePath(); g.fillStyle = dark; g.fill();
    g.fillStyle = light; // svah osvetleny mesiacom
    for (let i = a; i < b; i++) {
      const p = y(i), n = y(i + 1), X = i * step - off; if (n <= p + 6) continue;
      g.beginPath(); g.moveTo(X, p); g.lineTo(X + step, n); g.lineTo(X + step * 0.62, p + (n - p) * 0.82); g.lineTo(X + step * 0.45, p + (n - p) * 0.98); g.lineTo(X + step * 0.2, p + (n - p) * 0.55); g.closePath(); g.fill();
    }
  }
  groomer(g, w, h, off, t) {
    const step = 74, wx = off + w * 0.5 + w * 0.32 * Math.sin(t * 0.07 + 0.6), i = Math.floor(wx / step), k = wx / step - i;
    const y = j => h * (0.6 - 0.22 * ridge(71, j, 0, 1)), dir = Math.cos(t * 0.07 + 0.6) > 0 ? 1 : -1;
    g.save(); g.translate(wx - off, y(i) + (y(i + 1) - y(i)) * k); g.rotate(Math.atan2(y(i + 1) - y(i), step)); g.scale(dir, 1);
    const f = g.createLinearGradient(8, 0, 90, 0); f.addColorStop(0, 'rgba(255,214,130,.6)'); f.addColorStop(1, 'rgba(255,214,130,0)');
    g.fillStyle = f; g.beginPath(); g.moveTo(7, -7); g.lineTo(90, -20); g.lineTo(90, 14); g.closePath(); g.fill();
    g.fillStyle = C.coral; g.fillRect(-8, -7, 15, 5); g.fillRect(-3, -12, 8, 6); g.fillStyle = '#08101d'; g.fillRect(-10, -3, 19, 4);
    g.fillStyle = '#fff3d6'; g.beginPath(); g.arc(7, -7, 1.8, 0, 7); g.fill(); g.restore();
  }
  tree(g, x, y, s) {
    g.fillStyle = '#0c1a31'; g.fillRect(x - 1.5, y - s * 0.2, 3, s * 0.2);
    for (let i = 0; i < 3; i++) {
      const b = y - s * (0.12 + i * 0.26), r = s * (0.27 - i * 0.065);
      g.fillStyle = '#0c1a31'; g.beginPath(); g.moveTo(x - r, b); g.lineTo(x, b - s * 0.42); g.lineTo(x + r, b); g.closePath(); g.fill();
      g.fillStyle = '#5d7aa8'; g.beginPath(); g.moveTo(x, b - s * 0.42); g.lineTo(x + r * 0.62, b - s * 0.16); g.lineTo(x + r * 0.2, b - s * 0.2); g.closePath(); g.fill();
    }
  }
}

/* ---------- skok v skutocnej mierke ---------- */
export class JumpView {
  constructor(cv, j, onLive) {
    Object.assign(this, { cv, j, onLive, spray: [] });
    this.th = Math.min(0.9, 4 * j.h / j.len); this.cc = (this.th + 0.25) / 16;
    this.fly = Math.max(1.5, j.air * 2.2); this.t = 0;
  }
  land(u) { // vyska terenu v metroch, odraz aj dopad su v nule
    const L = this.j.len, d = 0.5;
    if (u < -8) return this.land(-8) - 0.25 * (u + 8);
    if (u <= 0) return this.th * u + this.cc * u * u;
    if (u < 0.35) return -d * u / 0.35;
    if (u < L) { const e = Math.min(1, (L - u) / Math.max(0.6, L * 0.25)); return -d * e * e * (3 - 2 * e); }
    return -0.22 * (u - L);
  }
  arc(p) { return [this.j.len * p, 4 * this.j.h * p * (1 - p)]; }
  play() {
    this.stop(); this.t = 0; this.spray = [];
    if (still()) { this.t = 99; return this.draw(); }
    let last;
    const f = now => { const dt = Math.min(0.04, (now - (last ?? now)) / 1000); last = now; this.t += dt; this.draw(dt); if (this.t < 1.1 + this.fly + 2.4) this.id = requestAnimationFrame(f); };
    this.id = requestAnimationFrame(f);
  }
  stop() { cancelAnimationFrame(this.id); }
  draw(dt = 0) {
    const [g, w, h] = fit(this.cv, 2); if (!w || !h) return;
    const { len: L, h: H } = this.j, RUN = 1.1, p = (this.t - RUN) / this.fly, out = Math.min(1, Math.max(0, (this.t - RUN - this.fly - 0.35) / 0.9)), z = out * out * (3 - 2 * out);
    let u, y, a, air = 0;
    if (p < 0) { u = p * this.fly / RUN * 9; y = this.land(u); a = -Math.atan((this.land(u + 0.05) - y) / 0.05); }
    else if (p < 1) { [u, y] = this.arc(p); a = -Math.atan(this.th * (1 - 2 * p)) * 0.7; air = Math.min(1, p * 6, (1 - p) * 8); }
    else { u = L + Math.min(7, (p - 1) * this.fly * 6); y = this.land(u); a = 0.21; }
    this.onLive?.(Math.min(1, Math.max(0, p)));
    const near = 44, far = Math.min(near, w * 0.66 / Math.max(L, 2.5), h * 0.5 / (H + 1.8)), k = near + (far - near) * z;
    const fx = u + (L / 2 - u) * z, fy = (y * 0.7) * (1 - z) + H / 2 * z;
    const X = q => w / 2 + (q - fx) * k, Y = q => h * 0.6 - (q - fy) * k;
    let f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#0b1730'); f.addColorStop(1, '#24406d'); g.fillStyle = f; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) { g.globalAlpha = 0.3 + 0.5 * hash(i + 4); g.fillStyle = '#fff'; g.beginPath(); g.arc(hash(i) * w, hash(i + 20) * h * 0.55, 0.9, 0, 7); g.fill(); }
    g.globalAlpha = 1;
    Scene.prototype.hills.call(this, g, w, h, 3, 200 + fx * 3, 96, 0.35, 0.68, '#1a2f52', '#2a4672');
    g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w + 3; x += 3) g.lineTo(x, Y(this.land((x - w / 2) / k + fx))); g.lineTo(w, h); g.closePath();
    f = g.createLinearGradient(0, h * 0.5, 0, h); f.addColorStop(0, C.snow); f.addColorStop(1, '#3d5a89'); g.fillStyle = f; g.fill();
    if (p > 0) { // preletena draha
      const e = Math.min(1, p); g.beginPath(); for (let i = 0; i <= 40; i++) { const q = this.arc(e * i / 40); g.lineTo(X(q[0]), Y(q[1])); }
      g.setLineDash([2, 7]); g.lineCap = 'round'; g.strokeStyle = C.amber; g.lineWidth = 3; g.stroke(); g.setLineDash([]);
    }
    if (p >= 1 && !this.hit) { this.hit = true; for (let i = 0; i < 26; i++) this.spray.push({ x: L, y: 0, vx: 1 + 5 * Math.random(), vy: 1 + 3.5 * Math.random(), life: 0.5 + 0.5 * Math.random() }); }
    if (p < 1) this.hit = false;
    g.fillStyle = '#fff';
    for (const s of this.spray) { s.x += s.vx * dt; s.y += s.vy * dt; s.vy -= 9 * dt; s.life -= dt; if (s.life > 0) { g.globalAlpha = Math.min(1, s.life * 2); g.beginPath(); g.arc(X(s.x), Y(s.y), 2.2, 0, 7); g.fill(); } }
    g.globalAlpha = 1 - z;
    if (z < 1) skier(g, X(u), Y(y), a, k, { crouch: p < 0 ? 0.7 : p < 1 ? 0.55 : 0.8 - Math.min(0.5, p - 1), air });
    if (z > 0) {
      g.globalAlpha = z; const [mx, my] = this.arc(0.5); skier(g, X(mx), Y(my), 0, k, { crouch: 0.55, air: 1 });
      g.strokeStyle = C.ink; g.lineWidth = 2; const b = Y(-0.5) + 22;
      g.beginPath(); g.moveTo(X(0), b); g.lineTo(X(L), b); for (const q of [0, L]) { g.moveTo(X(q), b - 7); g.lineTo(X(q), b + 7); } g.stroke();
    }
    g.globalAlpha = 1;
  }
}
