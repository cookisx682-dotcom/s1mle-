'use strict';
// ---------- pomocky ----------
const T = THREE, PI = Math.PI, TAU = PI * 2;
const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const pick = a => a[Math.random() * a.length | 0];
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const hyp = Math.hypot;
const dist = (a, b) => hyp(a.x - b.x, a.z - b.z);
const angDiff = (a, b) => { let d = (a - b) % TAU; if (d > PI) d -= TAU; if (d < -PI) d += TAU; return d; };
let _seed = 77;
const sr = (a = 1, b) => { _seed = (_seed * 16807) % 2147483647; const r = _seed / 2147483647; return b === undefined ? r * a : a + r * (b - a); };
const spick = a => a[sr() * a.length | 0];
const TOUCH = matchMedia('(pointer:coarse)').matches || /[?&]touch/.test(location.search);

const _col = new Map();
const col = c => { if (typeof c !== 'number') return c; let r = _col.get(c); if (!r) { const k = new T.Color(c); r = [k.r, k.g, k.b]; _col.set(c, r); } return r; };
const shade = (c, k) => { c = col(c); return [c[0] * k, c[1] * k, c[2] * k]; };

// ---------- stavac geometrie ----------
class Geo {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; this.s = []; this.bone = 0; }
  v(x, y, z, nx, ny, nz, u, v, c) {
    this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); this.c.push(c[0], c[1], c[2]); this.s.push(this.bone);
    return this.p.length / 3 - 1;
  }
  // rohy proti smeru hodin
  quad(a, b, c, d, cl, uv, cl2) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = hyp(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    uv = uv || [0, 0, 1, 1]; cl = col(cl); cl2 = cl2 ? col(cl2) : cl;
    const k = this.v(...a, nx, ny, nz, uv[0], uv[1], cl); this.v(...b, nx, ny, nz, uv[2], uv[1], cl);
    this.v(...c, nx, ny, nz, uv[2], uv[3], cl2); this.v(...d, nx, ny, nz, uv[0], uv[3], cl2);
    this.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  // kvader: stred x,z, spodok y. o: rot, us/vs (metre na dlazdicu), ao, top, bottom, sides
  box(x, y, z, w, h, d, cl, o = {}) {
    const c = Math.cos(o.rot || 0), s = Math.sin(o.rot || 0), W = w / 2, D = d / 2, Y = y + h;
    const P = (lx, yy, lz) => [x + lx * c + lz * s, yy, z - lx * s + lz * c];
    const us = o.us || w, vs = o.vs || h, a = o.ao === undefined ? 1 : o.ao, lo = shade(cl, a), v0 = o.v0 || 0, u0 = o.u0 || 0;
    const uw = us === w ? 1 : w / us, ud = o.us ? d / us : 1, vh = o.vs ? h / vs : 1;
    if (o.sides !== false) {
      this.quad(P(-W, y, D), P(W, y, D), P(W, Y, D), P(-W, Y, D), lo, [u0, v0, u0 + uw, v0 + vh], cl);
      this.quad(P(W, y, -D), P(-W, y, -D), P(-W, Y, -D), P(W, Y, -D), lo, [u0 + .5, v0, u0 + .5 + uw, v0 + vh], cl);
      this.quad(P(W, y, D), P(W, y, -D), P(W, Y, -D), P(W, Y, D), lo, [u0 + .25, v0, u0 + .25 + ud, v0 + vh], cl);
      this.quad(P(-W, y, -D), P(-W, y, D), P(-W, Y, D), P(-W, Y, -D), lo, [u0 + .75, v0, u0 + .75 + ud, v0 + vh], cl);
    }
    if (o.top !== false) this.quad(P(-W, Y, D), P(W, Y, D), P(W, Y, -D), P(-W, Y, -D), cl, [0, 0, uw, ud]);
    if (o.bottom) this.quad(P(-W, y, -D), P(W, y, -D), P(W, y, D), P(-W, y, D), lo, [0, 0, uw, ud]);
  }
  // valcovy loft pozdlz y: ringy [y, rx, rz, cx, cz, farba]
  loft(rings, sides, cl, cap = true) {
    const base = [];
    for (let r = 0; r < rings.length; r++) {
      const [y, rx, rz, cx = 0, cz = 0, c2] = rings[r], pr = rings[Math.max(0, r - 1)], nx = rings[Math.min(rings.length - 1, r + 1)];
      const dy = nx[0] - pr[0], dr = (nx[1] - pr[1]), row = [], C = col(c2 === undefined ? cl : c2);
      for (let k = 0; k <= sides; k++) {
        const a = k / sides * TAU + PI / sides, ca = Math.cos(a), sa = Math.sin(a); let ny = -dr * Math.sign(dy || 1), l = Math.abs(dy) || .001;
        let X = ca * l, Z = sa * l; const L = hyp(X, ny, Z) || 1;
        row.push(this.v(cx + ca * rx, y, cz + sa * rz, X / L, ny / L, Z / L, k / sides, r / (rings.length - 1), C));
      }
      base.push(row);
    }
    const up = rings[rings.length - 1][0] > rings[0][0];
    for (let r = 0; r < rings.length - 1; r++) for (let k = 0; k < sides; k++) {
      const a = base[r][k], b = base[r][k + 1], c = base[r + 1][k + 1], d = base[r + 1][k];
      up ? this.i.push(a, d, c, a, c, b) : this.i.push(a, c, d, a, b, c);
    }
    if (cap) for (const e of [0, rings.length - 1]) {
      const [y, rx, rz, cx = 0, cz = 0, c2] = rings[e], C = col(c2 === undefined ? cl : c2), top = (e > 0) === up, m = this.v(cx, y, cz, 0, top ? 1 : -1, 0, .5, .5, C), f = [];
      for (let k = 0; k <= sides; k++) { const a = k / sides * TAU + PI / sides; f.push(this.v(cx + Math.cos(a) * rx, y, cz + Math.sin(a) * rz, 0, top ? 1 : -1, 0, 0, 0, C)); }
      for (let k = 0; k < sides; k++) top ? this.i.push(m, f[k + 1], f[k]) : this.i.push(m, f[k], f[k + 1]);
    }
  }
  // trup pozdlz z: sekcie [z, polsirkaDole, polsirkaHore, yDole, yHore]
  hull(sec, cl, ch = .08, clTop) {
    const rows = sec.map(([z, wb, wt, y0, y1]) => {
      const h = Math.min(ch, (y1 - y0) * .4);
      return [[-wb + h * .5, y0], [wb - h * .5, y0], [wb, y0 + h], [wt, y1 - h], [wt - h, y1], [-wt + h, y1], [-wt, y1 - h], [-wb, y0 + h]].map(q => [q[0], q[1], z]);
    });
    for (let r = 0; r < rows.length - 1; r++) for (let k = 0; k < 8; k++) {
      const n = (k + 1) % 8; this.quad(rows[r][n], rows[r][k], rows[r + 1][k], rows[r + 1][n], k === 4 && clTop !== undefined ? clTop : k === 0 ? shade(cl, .3) : cl);
    }
    const capf = (R, f) => { for (let k = 1; k < 7; k++) f ? this.tri(R[0], R[k], R[k + 1], cl) : this.tri(R[0], R[k + 1], R[k], cl); };
    capf(rows[0], false); capf(rows[rows.length - 1], true);
  }
  tri(a, b, c, cl) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = hyp(nx, ny, nz) || 1; cl = col(cl);
    const k = this.v(...a, nx / l, ny / l, nz / l, 0, 0, cl); this.v(...b, nx / l, ny / l, nz / l, 1, 0, cl); this.v(...c, nx / l, ny / l, nz / l, .5, 1, cl);
    this.i.push(k, k + 1, k + 2);
  }
  // valec pozdlz x alebo z
  cyl(x, y, z, r, len, axis, sides, cl) {
    const s = this.p.length / 3; this.loft([[-len / 2, r, r], [len / 2, r, r]], sides, cl);
    for (let k = s; k < this.p.length / 3; k++) for (const A of [this.p, this.n]) {
      const a = A[k * 3], b = A[k * 3 + 1], c = A[k * 3 + 2];
      if (axis === 'x') { A[k * 3] = b; A[k * 3 + 1] = c; A[k * 3 + 2] = a; } else if (axis === 'z') { A[k * 3] = c; A[k * 3 + 1] = a; A[k * 3 + 2] = b; }
      if (A === this.p) { A[k * 3] += x; A[k * 3 + 1] += y; A[k * 3 + 2] += z; }
    }
  }
  build(skin) {
    const g = new T.BufferGeometry(), n = this.p.length / 3;
    g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(this.u, 2)); g.setAttribute('color', new T.Float32BufferAttribute(this.c, 3));
    if (skin) {
      const si = new Uint16Array(n * 4), sw = new Float32Array(n * 4); for (let k = 0; k < n; k++) { si[k * 4] = this.s[k]; sw[k * 4] = 1; }
      g.setAttribute('skinIndex', new T.Uint16BufferAttribute(si, 4)); g.setAttribute('skinWeight', new T.Float32BufferAttribute(sw, 4));
    }
    g.setIndex(n > 65535 ? new T.Uint32BufferAttribute(this.i, 1) : new T.Uint16BufferAttribute(this.i, 1)); g.computeBoundingSphere(); return g;
  }
}

// ---------- textury kreslene v kode ----------
function canvas(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; }
function tex(c, o = {}) {
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = o.clamp ? T.ClampToEdgeWrapping : T.RepeatWrapping;
  t.anisotropy = 8; return t;
}
function grain(g, w, h, n, a) { for (let k = 0; k < n; k++) { const l = sr() < .5 ? 0 : 255; g.fillStyle = `rgba(${l},${l},${l},${sr(a)})`; g.fillRect(sr(w) | 0, sr(h) | 0, sr(1, 4) | 0, sr(1, 4) | 0); } }
function stains(g, w, h, n, a) { for (let k = 0; k < n; k++) { const x = sr(w), y = sr(h), l = sr(20, 120), q = g.createLinearGradient(0, y, 0, y + l); q.addColorStop(0, `rgba(30,22,16,${sr(a)})`); q.addColorStop(1, 'rgba(30,22,16,0)'); g.fillStyle = q; g.fillRect(x, y, sr(2, 9), l); } }

// fasada 4x4 okna + mapa svietiacich okien
function facade(o) {
  const S = 512, q = S / 4, lit = canvas(S, S, (g) => { g.fillStyle = '#000'; g.fillRect(0, 0, S, S); }), L = lit.getContext('2d');
  const c = canvas(S, S, (g) => {
    g.fillStyle = o.wall; g.fillRect(0, 0, S, S); grain(g, S, S, 2600, .07);
    if (o.brick) { g.fillStyle = 'rgba(0,0,0,.17)'; for (let y = 0; y < S; y += 10) { g.fillRect(0, y, S, 1.5); for (let x = (y / 10 % 2) * 11; x < S; x += 22) g.fillRect(x, y, 1.5, 10); } }
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      const x = i * q, y = j * q, ww = q * o.ww, wh = q * o.wh, wx = x + (q - ww) / 2, wy = y + q * o.wy;
      if (o.panel) { g.strokeStyle = 'rgba(20,16,12,.38)'; g.lineWidth = 3; g.strokeRect(x, y, q, q); g.strokeStyle = 'rgba(255,255,255,.10)'; g.lineWidth = 1; g.strokeRect(x + 3, y + 3, q, q); }
      if (o.band) { g.fillStyle = o.band[(i + j * (o.bandj || 0)) % o.band.length]; g.fillRect(x + 4, wy + wh + 5, q - 8, y + q - wy - wh - 9); }
      if (o.frame) { g.fillStyle = o.frame; g.fillRect(wx - 9, wy - 9, ww + 18, wh + 18); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(wx - 12, wy + wh + 9, ww + 24, 4); }
      if (o.arch) { g.fillStyle = o.frame; g.fillRect(wx - 14, wy - 18, ww + 28, 10); g.fillStyle = 'rgba(0,0,0,.2)'; g.fillRect(wx - 14, wy - 8, ww + 28, 3); }
      const gr = g.createLinearGradient(wx, wy, wx + ww * .6, wy + wh); gr.addColorStop(0, '#6f8791'); gr.addColorStop(.45, '#33454f'); gr.addColorStop(1, '#18232b'); g.fillStyle = gr; g.fillRect(wx, wy, ww, wh);
      if (sr() < .55 && !o.glass) { g.fillStyle = spick(['rgba(226,214,190,.55)', 'rgba(176,90,70,.5)', 'rgba(150,170,150,.5)', 'rgba(240,236,220,.6)']); const cw = ww * sr(.15, .32); g.fillRect(wx, wy, cw, wh); g.fillRect(wx + ww - cw, wy, cw, wh); }
      g.strokeStyle = o.trim || '#e9e3d2'; g.lineWidth = o.glass ? 3 : 5; g.strokeRect(wx, wy, ww, wh); g.beginPath(); g.moveTo(wx + ww / 2, wy); g.lineTo(wx + ww / 2, wy + wh); if (o.cross) { g.moveTo(wx, wy + wh * .33); g.lineTo(wx + ww, wy + wh * .33); } g.stroke();
      if (sr() < (o.lit || .42)) { L.fillStyle = spick(['#ffcf7a', '#ffb95a', '#ffe2a8', '#bcd4ff', '#ff9e58']); L.fillRect(wx + 2, wy + 2, ww - 4, wh - 4); L.fillStyle = '#000'; L.fillRect(wx + ww / 2 - 2, wy, 4, wh); if (sr() < .4) { L.fillStyle = 'rgba(0,0,0,.6)'; L.fillRect(wx, wy, ww * .3, wh); } }
    }
    stains(g, S, S, o.dirty || 26, .3);
  });
  const t = tex(c), e = tex(lit);
  return new T.MeshLambertMaterial({ map: t, emissiveMap: e, emissive: 0xffffff, emissiveIntensity: 0, vertexColors: true });
}
function flat(w, h, f, o = {}) { return new T.MeshLambertMaterial({ map: tex(canvas(w, h, f)), vertexColors: true, ...o }); }

const MAT = {};
function makeMaterials() {
  const F = MAT;
  F.panelA = facade({ wall: '#b9b3a6', panel: 1, ww: .62, wh: .46, wy: .2, band: ['#b9b3a6', '#a9552f', '#b9b3a6', '#d8c9a4'] });
  F.panelB = facade({ wall: '#cfc6b2', panel: 1, ww: .5, wh: .46, wy: .2, band: ['#4f7f86', '#cfc6b2'], bandj: 0 });
  F.panelC = facade({ wall: '#a39f98', panel: 1, ww: .7, wh: .46, wy: .18, band: ['#c48c3a', '#a39f98', '#a39f98'], bandj: 1 });
  F.townA = facade({ wall: '#c79a56', ww: .4, wh: .6, wy: .2, frame: '#e8dcc0', arch: 1, cross: 1 });
  F.townB = facade({ wall: '#a8604c', ww: .4, wh: .6, wy: .2, frame: '#dfd0b4', arch: 1, cross: 1 });
  F.townC = facade({ wall: '#7e9484', ww: .42, wh: .58, wy: .22, frame: '#e4dfca', cross: 1 });
  F.brick = facade({ wall: '#84473a', brick: 1, ww: .6, wh: .36, wy: .2, trim: '#3b3a38', cross: 1, lit: .2 });
  F.office = facade({ wall: '#59656b', ww: .92, wh: .62, wy: .16, glass: 1, trim: '#c9cdca', lit: .5, dirty: 6 });
  F.town = [F.townA, F.townB, F.townC]; F.panel = [F.panelA, F.panelB, F.panelC];
  F.plaster = flat(128, 128, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); grain(g, w, h, 700, .1); stains(g, w, h, 8, .2); });
  F.metal = flat(128, 128, (g, w, h) => { for (let x = 0; x < w; x += 16) { const q = g.createLinearGradient(x, 0, x + 16, 0); q.addColorStop(0, '#8d8d8d'); q.addColorStop(.4, '#fff'); q.addColorStop(1, '#7a7a7a'); g.fillStyle = q; g.fillRect(x, 0, 16, h); } stains(g, w, h, 22, .5); });
  F.door = flat(256, 128, (g, w, h) => {
    for (let k = 0; k < 2; k++) { const x = k * 128; g.fillStyle = '#b9b0a2'; g.fillRect(x, 0, 128, h); g.fillStyle = ['#6d7f6a', '#94563b'][k]; g.fillRect(x + 12, 20, 104, 108); g.fillStyle = 'rgba(0,0,0,.35)'; for (let i = 0; i < 9; i++) g.fillRect(x + 12 + i * 13, 20, 2, 108); g.fillRect(x + 62, 20, 4, 108); g.fillStyle = '#ddd'; g.fillRect(x + 54, 78, 5, 14); }
    stains(g, w, h, 18, .5);
  });
  F.roof = flat(128, 128, (g, w, h) => { g.fillStyle = '#57534f'; g.fillRect(0, 0, w, h); grain(g, w, h, 2200, .14); g.fillStyle = 'rgba(0,0,0,.25)'; for (let y = 0; y < h; y += 32) g.fillRect(0, y, w, 2); });
  F.tiles = flat(128, 128, (g, w, h) => { g.fillStyle = '#8f4530'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 12) for (let x = (y / 12 % 2) * 8 - 8; x < w; x += 16) { g.fillStyle = `rgba(${sr() < .5 ? '0,0,0' : '255,190,150'},${sr(.18)})`; g.fillRect(x, y, 15, 11); g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(x, y + 10, 16, 2); g.fillRect(x + 15, y, 1, 12); } });
  F.asphalt = flat(512, 512, (g, w, h) => {
    g.fillStyle = '#4a4a4c'; g.fillRect(0, 0, w, h); grain(g, w, h, 16000, .13);
    for (let k = 0; k < 9; k++) { g.fillStyle = `rgba(22,22,24,${sr(.1, .35)})`; g.fillRect(sr(w), sr(h), sr(30, 110), sr(20, 90)); }
    g.strokeStyle = 'rgba(12,12,14,.6)'; for (let k = 0; k < 14; k++) { g.lineWidth = sr(1, 2.4); g.beginPath(); let x = sr(w), y = sr(h); g.moveTo(x, y); for (let j = 0; j < 7; j++) { x += sr(-34, 34); y += sr(-34, 34); g.lineTo(x, y); } g.stroke(); }
  });
  F.pave = flat(256, 256, (g, w, h) => { g.fillStyle = '#8d877c'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) for (let x = 0; x < w; x += 32) { g.fillStyle = `rgba(${sr() < .5 ? '0,0,0' : '255,250,235'},${sr(.13)})`; g.fillRect(x + 1, y + 1, 30, 30); g.fillStyle = 'rgba(0,0,0,.32)'; g.fillRect(x, y, 32, 1.6); g.fillRect(x, y, 1.6, 32); } grain(g, w, h, 1800, .1); });
  F.grass = flat(256, 256, (g, w, h) => { g.fillStyle = '#66703a'; g.fillRect(0, 0, w, h); for (let k = 0; k < 5200; k++) { g.fillStyle = spick(['rgba(40,52,20,.5)', 'rgba(140,140,66,.4)', 'rgba(170,120,50,.35)', 'rgba(80,96,40,.5)']); g.fillRect(sr(w), sr(h), sr(1, 3), sr(2, 7)); } });
  F.prop = new T.MeshLambertMaterial({ vertexColors: true });
  F.inside = new T.MeshBasicMaterial({ vertexColors: true });
  F.glow = new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false });
  F.person = new T.MeshLambertMaterial({ vertexColors: true });
  F.car = new T.MeshPhongMaterial({ vertexColors: true, shininess: 70, specular: 0x554f48 });
}
