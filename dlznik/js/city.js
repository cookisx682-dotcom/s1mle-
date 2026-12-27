'use strict';
// ---------- mesto Kalna: 6 x 5 blokov ----------
const X0 = -180, Z0 = -150, PT = 60, NX = 6, NZ = 5, RW = 14;
const MAPB = ['PPPICH', 'PPKCCH', 'PGCNOH', 'GPCMCH', 'PPECAH'];
const BOUND = { x0: X0 - 9, x1: X0 + NX * PT + 34, z0: Z0 - 9, z1: Z0 + NZ * PT + 9 };
const bc = (i, j) => [X0 + i * PT + 30, Z0 + j * PT + 30];
const node = (i, j) => ({ x: X0 + i * PT, z: Z0 + j * PT, i, j });
const DIST = { P: 'Sídlisko Východ', C: 'Staré mesto', K: 'Park mieru', N: 'Námestie', O: 'Námestie', M: 'Trhovisko', G: 'Garáže', H: 'Prístav', I: 'Školský dvor', E: 'Benzínka', A: 'Šrotovisko' };
function district(x, z) { const i = clamp(Math.floor((x - X0) / PT), 0, NX - 1), j = clamp(Math.floor((z - Z0) / PT), 0, NZ - 1); return DIST[MAPB[j][i]]; }

const W = { cols: [], grid: new Map(), geos: {}, doors: {}, parks: [], lamps: [], trees: [], spots: {}, rooms: {}, pigeons: [], bins: [], glows: [], buildings: [] };
const gk = (a, b) => a * 1000 + b;
function solid(x0, z0, x1, z1, y0, y1, o) {
  const c = Object.assign({ x0: Math.min(x0, x1), z0: Math.min(z0, z1), x1: Math.max(x0, x1), z1: Math.max(z0, z1), y0, y1, on: true }, o); W.cols.push(c);
  for (let a = Math.floor(c.x0 / 10); a <= Math.floor(c.x1 / 10); a++) for (let b = Math.floor(c.z0 / 10); b <= Math.floor(c.z1 / 10); b++) { const k = gk(a, b); W.grid.has(k) ? W.grid.get(k).push(c) : W.grid.set(k, [c]); }
  return c;
}
const NONE = [];
const near = (x, z) => W.grid.get(gk(Math.floor(x / 10), Math.floor(z / 10))) || NONE;
function groundY(x, z) { // chodnik je o kusok vyssie
  const fx = x - X0, fz = z - Z0; if (fx < -7 || fz < -7 || fz > NZ * PT + 7) return .12; if (fx > NX * PT + 7) return .12;
  const a = ((fx % PT) + PT) % PT, b = ((fz % PT) + PT) % PT; return a > 7 && a < 53 && b > 7 && b < 53 ? .12 : 0;
}
function floorAt(x, z, y) { let g = groundY(x, z); for (const c of near(x, z)) if (c.on && c.y1 <= y + .45 && c.y1 > g && x > c.x0 - .2 && x < c.x1 + .2 && z > c.z0 - .2 && z < c.z1 + .2) g = c.y1; return g; }
// vytlaci kruh z prekazok, vrati normalu narazu
const HIT = { n: 0, x: 0, z: 0, c: null };
function collide(p, r, y0, y1, skipSmall) {
  HIT.n = 0;
  for (let it = 0; it < 2; it++) for (const [ox, oz] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]]) for (const c of near(p.x + ox, p.z + oz)) {
    if (!c.on || c.y1 <= y0 + .4 || c.y0 >= y1 || (skipSmall && c.small)) continue;
    const qx = clamp(p.x, c.x0, c.x1), qz = clamp(p.z, c.z0, c.z1); let dx = p.x - qx, dz = p.z - qz; const d2 = dx * dx + dz * dz; if (d2 >= r * r) continue;
    let nx, nz, m;
    if (d2 < 1e-6) { const a = p.x - c.x0, b = c.x1 - p.x, e = p.z - c.z0, f = c.z1 - p.z, q = Math.min(a, b, e, f); nx = q === a ? -1 : q === b ? 1 : 0; nz = nx ? 0 : q === e ? -1 : 1; m = q + r; }
    else { const d = Math.sqrt(d2); nx = dx / d; nz = dz / d; m = r - d; }
    p.x += nx * m; p.z += nz * m; HIT.n++; HIT.x = nx; HIT.z = nz; HIT.c = c;
  }
  const bx = clamp(p.x, BOUND.x0 + r, BOUND.x1 - r), bz = clamp(p.z, BOUND.z0 + r, BOUND.z1 - r);
  if (bx !== p.x) { HIT.n++; HIT.x = Math.sign(bx - p.x); HIT.z = 0; HIT.c = null; p.x = bx; } if (bz !== p.z) { HIT.n++; HIT.z = Math.sign(bz - p.z); HIT.x = 0; HIT.c = null; p.z = bz; }
  return HIT.n > 0;
}
function rayWorld(o, d, max) {
  let best = max; const ix = 1 / (d.x || 1e-9), iy = 1 / (d.y || 1e-9), iz = 1 / (d.z || 1e-9);
  for (const c of W.cols) {
    if (!c.on) continue; let a = (c.x0 - o.x) * ix, b = (c.x1 - o.x) * ix, t0 = a < b ? a : b, t1 = a < b ? b : a; if (t1 < 0 || t0 > best) continue;
    a = (c.z0 - o.z) * iz; b = (c.z1 - o.z) * iz; t0 = Math.max(t0, a < b ? a : b); t1 = Math.min(t1, a < b ? b : a); if (t0 > t1 || t1 < 0) continue;
    a = (c.y0 - o.y) * iy; b = (c.y1 - o.y) * iy; t0 = Math.max(t0, a < b ? a : b); t1 = Math.min(t1, a < b ? b : a); if (t0 > t1 || t1 < 0) continue;
    if (t0 > 0 && t0 < best) best = t0;
  }
  if (d.y < 0) { const g = (o.y - .06) / -d.y; if (g < best) best = g; } return best;
}
const _lo = { x: 0, y: 0, z: 0 }, _ld = { x: 0, y: 0, z: 0 };
function sees(ax, ay, az, bx, by, bz) { const dx = bx - ax, dy = by - ay, dz = bz - az, l = hyp(dx, dy, dz) || 1; _lo.x = ax; _lo.y = ay; _lo.z = az; _ld.x = dx / l; _ld.y = dy / l; _ld.z = dz / l; return rayWorld(_lo, _ld, l) >= l - .1; }

const G3 = m => W.geos[m] || (W.geos[m] = new Geo());
const loc = (cx, cz, k) => { const a = k * PI / 2, c = Math.round(Math.cos(a)), s = Math.round(Math.sin(a)); return (x, z) => [cx + x * c + z * s, cz - x * s + z * c]; };
function lsolid(L, x0, z0, x1, z1, y0, y1, o) { const a = L(x0, z0), b = L(x1, z1); return solid(a[0], a[1], b[0], b[1], y0, y1, o); }

function tower(mat, x, z, w, h, d, tint, y = 0, roof = 'flat', rot = 0) {
  G3(mat).box(x, y, z, w, h, d, tint, { us: 12.8, vs: 12, ao: y ? .85 : .55, u0: (sr() * 4 | 0) / 4, v0: (sr() * 4 | 0) / 4, top: false, rot });
  const ww = rot ? d : w, dd = rot ? w : d, t = y + h;
  if (roof === 'hip') {
    const r = Math.min(ww, dd) * .32, e = .5, a = [x - ww / 2 - e, t, z + dd / 2 + e], b = [x + ww / 2 + e, t, z + dd / 2 + e], c = [x + ww / 2 + e, t, z - dd / 2 - e], f = [x - ww / 2 - e, t, z - dd / 2 - e], q = Math.min(ww, dd) / 2;
    const p1 = ww > dd ? [x - ww / 2 + q, t + r, z] : [x, t + r, z + dd / 2 - q], p2 = ww > dd ? [x + ww / 2 - q, t + r, z] : [x, t + r, z - dd / 2 + q], R = G3('tiles'), uv = [0, 0, ww / 5, 1.6];
    if (ww > dd) { R.quad(a, b, p2, p1, 0xffffff, uv); R.quad(c, f, p1, p2, 0xffffff, uv); R.quad(b, c, p2, p2, 0xffffff, uv); R.quad(f, a, p1, p1, 0xffffff, uv); }
    else { R.quad(b, c, p2, p1, 0xffffff, uv); R.quad(f, a, p1, p2, 0xffffff, uv); R.quad(a, b, p1, p1, 0xffffff, uv); R.quad(c, f, p2, p2, 0xffffff, uv); }
    G3('prop').box(x, t - .35, z, ww + .9, .35, dd + .9, 0xd8cdb4); G3('brick').box(x + ww * .25, t + r * .3, z + 1, 1, r * .9, .8, 0xffffff, { us: 5, vs: 5 });
  } else {
    G3('roof').box(x, t, z, ww, .02, dd, 0xffffff, { us: 6, sides: false }); const P = G3('plaster');
    for (const [a, b, c, e] of [[0, dd / 2, ww + .4, .4], [0, -dd / 2, ww + .4, .4], [ww / 2, 0, .4, dd], [-ww / 2, 0, .4, dd]]) P.box(x + a, t - .3, z + b, c, .9, e, 0x9a958a, { us: 4, vs: 4 });
    const p = G3('prop'); p.box(x + ww * .2, t, z, 2.6, 2.2, 2.6, 0x8c867a); for (let k = 0; k < 3; k++) { const ax = x + sr(-.4, .4) * ww, az = z + sr(-.35, .35) * dd; p.box(ax, t, az, .06, 3, .06, 0x333333); p.box(ax, t + 2.4, az, 1.1, .05, .05, 0x333333); p.box(ax, t + 2.8, az, .8, .05, .05, 0x333333); }
  }
  W.buildings.push([x, z, ww, dd]);
}

// ---------- miestnosti, do ktorych sa da vojst ----------
const SIGN = [];
function sign(text, x, y, z, w, h, k, bg, fg, font = '900 74px "Russo One",Impact,sans-serif') { SIGN.push({ text, x, y, z, w, h, k, bg, fg, font }); }
function room(id, cx, cz, k, o) {
  const L = loc(cx, cz, k), rot = k * PI / 2, H = 3.6, I = G3('inside'), S = G3('plaster'), wallc = o.wall, B = (g, x, y, z, w, h, d, c, q) => { const p = L(x, z); g.box(p[0], y, p[1], w, h, d, c, { rot, ...q }); };
  // plast budovy
  const sh = (x, z, w, d, y, h) => { B(S, x, y, z, w, h, d, o.out, { us: 4, vs: 4, ao: .7 }); };
  sh(0, -4.4, 16, 7.2, 0, H); sh(-7.8, 3.6, .4, 8.8, 0, H); sh(7.8, 3.6, .4, 8.8, 0, H); sh(-4.75, 7.8, 6.5, .4, 0, 1); sh(4.75, 7.8, 6.5, .4, 0, 1); sh(0, 7.8, 16, .4, 2.9, H - 2.9);
  for (const x of [-7.4, -1.65, 1.65, 7.4]) sh(x, 7.8, .5, .4, 1, 1.9);
  lsolid(L, -8, -8, 8, -.8, 0, H); lsolid(L, -8, -.8, -7.6, 8, 0, H); lsolid(L, 7.6, -.8, 8, 8, 0, H); lsolid(L, -8, 7.6, -1.4, 8, 0, 2.9); lsolid(L, 1.4, 7.6, 8, 8, 0, 2.9); lsolid(L, -8, -8, 8, 8, 2.9, H + (o.floors || 4) * 3);
  // vnutro
  const lit = (c, f) => shade(c, f), fl = o.floor;
  for (let x = -7; x < 7.6; x += 1.52) for (let z = 0; z < 7.7; z += 1.52) B(I, x + .16, .1, z, 1.52, .06, 1.52, lit(fl, ((Math.round(x / 1.52) + Math.round(z / 1.52)) & 1 ? .78 : .64)), { sides: false });
  const A = (p, q, r, s, c, c2) => I.quad(p, q, r, s, c, 0, c2), V = (x, y, z) => { const p = L(x, z); return [p[0], y, p[1]]; }, w1 = lit(wallc, .5), w2 = lit(wallc, .82);
  A(V(-7.58, .1, -.78), V(7.58, .1, -.78), V(7.58, 3.4, -.78), V(-7.58, 3.4, -.78), w1, w2); A(V(-7.58, .1, 7.58), V(-7.58, .1, -.78), V(-7.58, 3.4, -.78), V(-7.58, 3.4, 7.58), shade(w1, .85), shade(w2, .85)); A(V(7.58, .1, -.78), V(7.58, .1, 7.58), V(7.58, 3.4, 7.58), V(7.58, 3.4, -.78), shade(w1, .85), shade(w2, .85));
  A(V(-7.58, 3.4, -.78), V(7.58, 3.4, -.78), V(7.58, 3.4, 7.58), V(-7.58, 3.4, 7.58), lit(0xe8dfca, .8));
  A(V(1.4, .1, 7.58), V(-1.4, .1, 7.58), V(-1.4, .11, 7.58), V(1.4, .11, 7.58), w1); for (const [a, b] of [[-7.58, -1.5], [1.5, 7.58]]) A(V(b, .1, 7.58), V(a, .1, 7.58), V(a, 1, 7.58), V(b, 1, 7.58), w1, w1); A(V(7.58, 2.9, 7.58), V(-7.58, 2.9, 7.58), V(-7.58, 3.4, 7.58), V(7.58, 3.4, 7.58), w2);
  for (const x of [-4, 0, 4]) { B(G3('glow'), x, 3.3, 3.4, 1.8, .08, .3, 0xfff1cf, { bottom: 1 }); }
  if (o.counter !== false) { B(I, 0, .1, 1.7, 8, 1, .8, lit(o.cc || 0x7a5233, .9), { ao: .5 }); B(I, 0, 1.1, 1.7, 8.3, .08, 1, lit(0xd9cdb4, .9)); lsolid(L, -4.1, 1.2, 4.1, 2.2, 0, 1.2); }
  // regaly s tovarom
  const shelf = (x, z, w, d) => { for (let y = 0; y < 4; y++) { B(I, x, .15 + y * .62, z, w, .06, d, lit(0x6b4a30, .8)); const n = Math.max(w, d) / .34; for (let q = 0; q < n; q++) if (sr() < .86) { const t = (q + .5) / n - .5, a = w > d ? x + t * w : x, b = w > d ? z : z + t * d; B(I, a, .21 + y * .62, b, sr(.16, .27), sr(.18, .44), sr(.16, .26), lit(spick(o.goods), sr(.6, 1))); } } };
  if (o.goods) { shelf(0, -.45, 9, .45); shelf(-7.25, 3.4, .45, 5); shelf(7.25, 3.4, .45, 5); lsolid(L, -7.6, .9, -7, 5.9, 0, 2.6); lsolid(L, 7, .9, 7.6, 5.9, 0, 2.6); }
  if (o.extra) o.extra(B, L, lit);
  // vyklad a napis
  const p = L(0, 8.06); B(G3('prop'), 0, 2.96, 8.2, 13.4, .1, .9, o.awn); for (let q = 0; q < 13; q++) B(G3('prop'), -6.2 + q * 1.03, 2.74, 8.62, 1.03, .24, .05, q % 2 ? 0xe9e1cc : o.awn);
  sign(o.sign, p[0], 3.62, p[1], 9, 1, k, o.bg, o.fg); B(G3('prop'), 0, 3.08, 8.03, 9.2, 1.1, .1, 0x2a2521);
  tower(o.mat, cx, cz, 16, (o.floors || 4) * 3, 16, 0xffffff, H, o.roof || 'hip');
  const at = (x, z) => { const q = L(x, z); return { x: q[0], z: q[1], h: rot }; };
  W.rooms[id] = { id, k, name: o.sign, keeper: at(0, .6), front: at(0, 3.3), door: at(0, 10), inside: at(0, 5), at };
}

function tree(x, z, s) { W.trees.push([x, z, s || sr(.8, 1.35)]); solid(x - .25, z - .25, x + .25, z + .25, 0, 4); }
function bench(x, z, r) { const p = G3('prop'); for (const q of [-.7, .7]) p.box(x + Math.cos(r) * q, .1, z - Math.sin(r) * q, .1, .45, .45, 0x3b3a38, { rot: r }); for (let k = 0; k < 3; k++) p.box(x + Math.sin(r) * (k * .16 - .16), .55, z + Math.cos(r) * (k * .16 - .16), 1.8, .05, .13, 0x8a5a34, { rot: r }); p.box(x - Math.sin(r) * .28, .72, z - Math.cos(r) * .28, 1.8, .35, .05, 0x8a5a34, { rot: r }); solid(x - .7, z - .7, x + .7, z + .7, 0, .6); }
function crate(x, z, w, h, d, c, m = 'metal', y = 0, rot = 0) { G3(m).box(x, y, z, w, h, d, c, { us: 3, vs: h, ao: .6, rot }); solid(x - w / 2, z - d / 2, x + w / 2, z + d / 2, y, y + h); }
function bin(x, z) { const c = spick([0x4d6b4a, 0x5b6468, 0x6d5136]); G3('metal').box(x, .12, z, 1.7, 1.2, 1, c, { us: 2, vs: 1.2, ao: .5 }); G3('prop').box(x, 1.3, z, 1.8, .1, 1.1, shade(c, .5)); solid(x - .85, z - .5, x + .85, z + .5, 0, 1.4); W.bins.push([x, z]); }

const BL = {
  P(x, z, i, j) {
    G3('grass').box(x, .1, z, 38, .03, 38, 0xffffff, { us: 7, sides: false }); const m = spick(['panelA', 'panelB', 'panelC']), f = spick([24, 24, 30, 36]), tint = spick([0xffffff, 0xf3e6d2, 0xe2e6ea]);
    for (const s of [-1, 1]) {
      const zz = z + s * 13; tower(m, x, zz, 38.4, f, 10, tint); solid(x - 19.2, zz - 5, x + 19.2, zz + 5, 0, f);
      for (const q of [-12.8, 0, 12.8]) { const d = -s, dz = zz + d * 5; G3('prop').box(x + q, .1, dz + d * .1, 3, 2.7, .25, 0x4a4038); G3('prop').box(x + q, .1, dz + d * .24, 1.7, 2.2, .06, 0x27333a); G3('plaster').box(x + q, 2.85, dz + d * .9, 3.8, .22, 1.9, 0xb8b0a0); G3('glow').box(x + q, 2.72, dz + d * .8, .5, .1, .2, 0xffd58a, { bottom: 1 }); }
      const p = G3('plaster'), r = G3('prop'); for (let a = 0; a < 12; a += 1) for (let y = 1; y < f / 3; y++) if ((a % 3 === 1)) { const bx = x - 17.6 + a * 3.2, by = y * 3 + .1, bz = zz + s * 5.55; p.box(bx, by, bz, 2.9, .14, 1.1, 0xc9c2b4); r.box(bx, by + .14, bz + s * .5, 2.9, .85, .07, shade([[.42, .18, .09], [.1, .28, .3], [.5, .36, .12], [.45, .42, .36]][(y + a) % 4], .9)); if (sr() < .4) r.box(bx + sr(-.9, .9), by + .14, bz, .5, .7, .4, spick([0x8a5a34, 0xd8cdb4, 0x54708a])); }
    }
    const p = G3('prop'); // ihrisko a prasiak
    G3('pave').box(x, .125, z, 38, .02, 3, 0xffffff, { us: 8, sides: false });
    if ((i + j) % 2) { p.box(x - 6, .1, z - 4, .1, 2.2, .1, 0xb5432e); p.box(x - 3, .1, z - 4, .1, 2.2, .1, 0xb5432e); p.box(x - 4.5, 2.25, z - 4, 3.2, .1, .1, 0xb5432e); solid(x - 6.1, z - 4.1, x - 2.9, z - 3.9, 0, 2.3); } else { for (const q of [-1.5, 1.5]) p.box(x + 5 + q, .1, z + 4, .09, 2.3, .09, 0x2f6f74); p.box(x + 5, 2.35, z + 4, 3.1, .09, .09, 0x2f6f74); for (const q of [-.6, .6]) { p.box(x + 5 + q, .75, z + 4, .03, 1.6, .03, 0x222222); p.box(x + 5 + q, .7, z + 4, .5, .05, .25, 0x8a5a34); } }
    for (const [a, b] of [[-14, 4.5], [-9, -4.6], [2, -4.8], [10, 4.8], [14.5, -4.2]]) tree(x + a, z + b); bench(x - 1, z + 2.4, 0); bench(x + 8, z - 2.4, PI); bin(x + 16.8, z + 6.6); bin(x - 16.8, z - 6.8);
  },
  C(x, z, i, j) {
    G3('pave').box(x, .12, z, 38, .02, 38, 0xcfc8ba, { us: 8, sides: false });
    for (const a of [-1, 1]) for (const b of [-1, 1]) {
      const X = x + a * 11, Z = z + b * 11, key = i + ',' + j + ',' + a + ',' + b, r = ROOMS[key]; if (r) { room(r.id, X, Z, r.k, r); continue; }
      const h = spick([12, 12, 15, 9]), m = sr() < .14 ? 'office' : spick(['townA', 'townB', 'townC']); tower(m, X, Z, 16, m === 'office' ? 21 : h, 16, spick([0xffffff, 0xf6e7cf, 0xdfe5e0]), 0, m === 'office' ? 'flat' : 'hip'); solid(X - 8, Z - 8, X + 8, Z + 8, 0, h + 3);
      const p = G3('prop'); for (const q of [-4.8, 4.8]) { p.box(X + q, .12, Z + b * 8.05, 1.6, 2.5, .16, spick([0x5a3a26, 0x2f4a45, 0x6b2f26])); p.box(X + q, 2.62, Z + b * 8.1, 2, .2, .3, 0xd8cdb4); }
      G3('plaster').box(X, 3, Z, 16.3, .22, 16.3, 0xe6dcc4, { us: 6 });
    }
    bin(x - 1.6, z - 6); bin(x + 1.4, z + 8); crate(x + 1.6, z - 1, 1.1, 1, 1.1, 0x9a6b3f, 'plaster'); crate(x + 1.7, z - 1, .8, .7, .8, 0x8a5a34, 'plaster', 1);
  },
  N(x, z) {
    G3('pave').box(x, .12, z, 40, .03, 40, 0xe0d2b4, { us: 5, sides: false }); const p = G3('prop'), s = G3('plaster');
    s.loft([[.1, 6, 6, x, z], [.8, 6, 6, x, z], [.8, 5.5, 5.5, x, z]], 12, 0xb9ae98, false); s.loft([[.1, 1.6, 1.6, x, z], [2.4, 1, 1, x, z], [2.6, 2.6, 2.6, x, z], [2.9, 2.6, 2.6, x, z]], 10, 0xb9ae98); p.loft([[.55, 5.6, 5.6, x, z], [.56, 5.6, 5.6, x, z]], 12, 0x3d6f78);
    // socha: muz s dazdnikom
    p.loft([[2.9, .5, .4, x, z], [3.8, .42, .34, x, z], [4.7, .55, .36, x, z], [5.1, .2, .2, x, z], [5.2, .27, .3, x, z], [5.65, .22, .25, x, z]], 8, 0x4f6f5c); p.box(x + .75, 3.4, z, .07, 3.2, .07, 0x4f6f5c); p.loft([[6.3, 1.7, 1.7, x + .6, z], [6.9, .9, .9, x + .6, z], [7.05, .05, .05, x + .6, z]], 8, 0x4f6f5c);
    solid(x - 5.6, z - 4, x + 5.6, z + 4, 0, 1); solid(x - 4, z - 5.6, x + 4, z + 5.6, 0, 1); solid(x - 1.2, z - 1.2, x + 1.2, z + 1.2, 0, 6);
    for (let k = 0; k < 8; k++) { const a = k / 8 * TAU + .39; tree(x + Math.cos(a) * 15.5, z + Math.sin(a) * 15.5, .8); if (k % 2) bench(x + Math.cos(a - .39) * 10, z + Math.sin(a - .39) * 10, a - .39 < 0 ? 0 : (k === 1 || k === 5) ? PI / 2 : 0); }
    // novinovy stanok
    s.box(x + 14, .1, z + 9, 3.4, 2.6, 2.6, 0x4f8a86, { us: 4, vs: 4 }); p.box(x + 14, 2.7, z + 9, 4, .16, 3.3, 0xc9402c); p.box(x + 14, 1.1, z + 10.35, 2.4, 1.2, .08, 0x2a2521); solid(x + 12.3, z + 7.7, x + 15.7, z + 10.3, 0, 2.8); sign('TABAK', x + 14, 2.05, z + 10.42, 2.4, .6, 0, '#e9e1cc', '#b5301e');
  },
  O(x, z) {
    G3('asphalt').box(x, .12, z, 38, .02, 38, 0xffffff, { us: 14, sides: false }); tower('office', x, z - 9, 32, 12, 16, 0xffffff); solid(x - 16, z - 17, x + 16, z - 1, 0, 12); const p = G3('prop'), s = G3('plaster');
    s.box(x, .1, z + .2, 9, .5, 3, 0xb9ae98); s.box(x, 3.2, z + .4, 10, .4, 3.6, 0x35556b); for (const q of [-4, 4]) s.box(x + q, .1, z + 1.6, .5, 3.2, .5, 0xd8cdb4); p.box(x, .6, z - .95, 3, 2.4, .1, 0x1d2a33); solid(x - 4.5, z - 1.3, x + 4.5, z + 1.6, 0, .55);
    sign('POLÍCIA', x, 4.5, z - .9, 9, 1.5, 0, '#1f4058', '#f1ead8'); for (let k = 0; k < 6; k++) p.box(x - 15 + k * 6, .145, z + 12, .12, .01, 6, 0xe9e1cc); p.box(x - 12, .1, z + 3, .12, 9, .12, 0x777777); p.box(x - 10.8, 7.6, z + 3, 2.4, 1.4, .04, 0x35556b); W.rooms.policia = { door: { x, z: z + 6, h: 0 } };
  },
  M(x, z) {
    G3('pave').box(x, .12, z, 40, .02, 40, 0xb8ac98, { us: 8, sides: false }); const p = G3('prop'); let n = 0;
    for (const zz of [-12, -3, 6, 14]) for (const xx of [-14, -7, 0, 7, 14]) {
      if (zz === 14 && xx === 0) continue; const X = x + xx, Z = z + zz, c = [0xc9402c, 0x2f7f86, 0xd9a032, 0x5e7a45, 0xb86a86][n++ % 5]; for (const a of [-1.7, 1.7]) for (const b of [-1, 1]) p.box(X + a, .1, Z + b, .08, 2.4, .08, 0x5a4632);
      for (let k = 0; k < 6; k++) { const x0 = X - 2.1 + k * .7; p.quad([x0, 2.35, Z + 1.5], [x0 + .7, 2.35, Z + 1.5], [x0 + .7, 2.95, Z - .1], [x0, 2.95, Z - .1], k % 2 ? 0xeee5cf : c); p.quad([x0 + .7, 2.35, Z - 1.5], [x0, 2.35, Z - 1.5], [x0, 2.95, Z - .1], [x0 + .7, 2.95, Z - .1], k % 2 ? 0xeee5cf : c); p.quad([x0 + .7, 2.34, Z + 1.5], [x0, 2.34, Z + 1.5], [x0, 2.94, Z], [x0 + .7, 2.94, Z], shade(k % 2 ? 0xeee5cf : c, .5)); }
      G3('plaster').box(X, .1, Z, 3.4, .85, 1.5, 0x8a6a48, { us: 3, vs: 2 }); for (let k = 0; k < 12; k++) p.box(X - 1.5 + (k % 6) * .6, .95, Z - .35 + (k / 6 | 0) * .6, .42, sr(.08, .3), .4, spick([0xc9402c, 0xd9a032, 0x5e7a45, 0x35556b, 0xe9e1cc, 0x7a4a7a])); solid(X - 1.7, Z - .75, X + 1.7, Z + .75, 0, 1);
    }
    crate(x - 18, z + 18, 1.2, 1.2, 1.2, 0x9a6b3f, 'plaster'); bin(x + 17, z - 17.5); bin(x - 17, z - 17.5); W.market = { x, z };
  },
  K(x, z) {
    G3('grass').box(x, .1, z, 46, .04, 46, 0xffffff, { us: 7, sides: false }); G3('pave').box(x, .13, z, 3, .02, 46, 0xd8c8a8, { us: 8, sides: false }); G3('pave').box(x, .13, z + 13, 46, .025, 3, 0xd8c8a8, { us: 8, sides: false });
    G3('plaster').loft([[.1, 8.5, 6, x + 11, z - 5], [.3, 8.2, 5.7, x + 11, z - 5], [.3, 7.6, 5.1, x + 11, z - 5]], 14, 0x9a917e, false); G3('prop').loft([[.17, 7.7, 5.2, x + 11, z - 5], [.18, 7.7, 5.2, x + 11, z - 5]], 14, 0x35606a);
    for (let k = 0; k < 26; k++) { const a = sr(-20, 20), b = sr(-20, 20); if (Math.abs(a) < 2.8 || Math.abs(b - 13) < 2.8 || (hyp((a - 11) / 9.5, (b + 5) / 7) < 1.05)) continue; tree(x + a, z + b); } bench(x - 2.6, z - 6, PI / 2); bench(x + 2.6, z + 3, -PI / 2); bench(x - 2.6, z + 6, PI / 2);
  },
  I(x, z) {
    G3('grass').box(x, .1, z, 46, .03, 46, 0xffffff, { us: 7, sides: false }); tower('panelB', x, z - 14, 38.4, 9, 10, 0xffe9c9); solid(x - 19.2, z - 19, x + 19.2, z - 9, 0, 9); sign('ZŠ KALNÁ', x, 8, z - 8.93, 7, 1.1, 0, '#a9552f', '#f1ead8');
    G3('asphalt').box(x, .13, z + 7, 30, .02, 18, 0xa8644a, { us: 14, sides: false }); const p = G3('prop'); for (const [a, b, c, d] of [[0, -2, 30, .12], [0, 16, 30, .12], [-15, 7, .12, 18], [15, 7, .12, 18], [0, 7, .12, 18]]) p.box(x + a, .16, z + b, c, .01, d, 0xf1ead8);
    for (const s of [-1, 1]) { for (const q of [-1.6, 1.6]) p.box(x + s * 14.5, .1, z + 7 + q, .12, 2.1, .12, 0xf1ead8); p.box(x + s * 14.5, 2.15, z + 7, .12, .12, 3.3, 0xf1ead8); } for (const a of [-20, -12, 12, 20]) tree(x + a, z + 20);
  },
  G(x, z, i, j) {
    G3('asphalt').box(x, .12, z, 46, .02, 46, 0xffffff, { us: 14, sides: false }); const rows = i === 1 ? [-15, -3] : [-15, -3, 9];
    for (const q of rows) { G3('door').box(x, .1, z + q, 38.4, 2.7, 6, 0xffffff, { us: 6.4, vs: 2.7, ao: .7 }); G3('roof').box(x, 2.8, z + q, 38.8, .2, 6.4, 0xffffff, { us: 6 }); solid(x - 19.2, z + q - 3, x + 19.2, z + q + 3, 0, 3); }
    if (i === 1) garage(x, z + 12); else { crate(x - 12, z + 17.5, 2.2, 1.2, 1.4, 0x7a5233); bin(x + 14, z + 17.5); }
  },
  E(x, z) {
    G3('asphalt').box(x, .12, z, 46, .02, 46, 0xffffff, { us: 14, sides: false }); const p = G3('prop'), s = G3('plaster');
    s.box(x - 4, 4.4, z + 8, 20, .7, 9, 0xc9402c, { us: 6, vs: 6, bottom: 1 }); for (const a of [-11, 3]) { s.box(x + a, .1, z + 8, .6, 4.3, .6, 0xe9e1cc); solid(x + a - .3, z + 7.7, x + a + .3, z + 8.3, 0, 4.4); } for (const a of [-7.5, -.5]) { p.box(x + a, .1, z + 8, 1, 1.7, .7, 0xe9e1cc); p.box(x + a, 1.2, z + 8, 1.05, .5, .75, 0x2a2521); solid(x + a - .5, z + 7.6, x + a + .5, z + 8.4, 0, 1.8); } for (const a of [-10, -4, 2]) G3('glow').box(x + a, 4.3, z + 8, 2, .09, .4, 0xfff1cf, { bottom: 1 });
    sign('BENZÍN', x - 4, 4.4, z + 12.52, 6, .7, 0, '#c9402c', '#f1ead8');
    // lakovna s otvorenym boxom
    const X = x + 8, Z = z - 12; s.box(X, .1, Z - 5.3, 11, 4.4, .4, 0x9ab0a8, { us: 4, vs: 4 }); for (const a of [-5.3, 5.3]) s.box(X + a, .1, Z, .4, 4.4, 10.8, 0x9ab0a8, { us: 4, vs: 4 }); s.box(X, 4.5, Z, 11.2, .5, 11.2, 0x7f958d, { us: 4, vs: 4, bottom: 1 }); solid(X - 5.5, Z - 5.5, X + 5.5, Z - 5.1, 0, 5); solid(X - 5.5, Z - 5.5, X - 5.1, Z + 5.5, 0, 5); solid(X + 5.1, Z - 5.5, X + 5.5, Z + 5.5, 0, 5); for (const a of [-3, 0, 3]) G3('glow').box(X + a, 4.38, Z, .3, .08, 7, 0xdff2ff, { bottom: 1 });
    for (let k = 0; k < 8; k++) p.box(X - 4.6 + k * .7, .1, Z - 4.8, .5, sr(.5, .8), .5, spick([0xc9402c, 0xd9a032, 0x2f7f86, 0xe9e1cc])); sign('LAKOVŇA', X, 4.3, Z + 5.65, 7, 1, 0, '#1f4f52', '#f4d58a'); W.spray = { x: X, z: Z };
    s.box(x - 13, .1, z - 13, 14, 3.6, 10, 0xe9dcc0, { us: 4, vs: 4 }); G3('roof').box(x - 13, 3.7, z - 13, 14.6, .3, 10.6, 0xffffff, { us: 5 }); solid(x - 20, z - 18, x - 6, z - 8, 0, 4); p.box(x - 13, .9, z - 7.95, 8, 1.8, .1, 0x2b3a40);
  },
  A(x, z) {
    G3('asphalt').box(x, .12, z, 46, .02, 46, 0xb8a088, { us: 14, sides: false }); const m = G3('metal'), p = G3('prop');
    const fence = (a, b, w, d) => { m.box(x + a, .1, z + b, w, 2.4, d, spick([0x8c6a4a, 0x7a6a5a]), { us: 3, vs: 2.4, ao: .6 }); solid(x + a - w / 2, z + b - d / 2, x + a + w / 2, z + b + d / 2, 0, 2.5); }; fence(0, -21, 42, .2); fence(21, 0, .2, 42); fence(-21, -8, .2, 26); fence(8, 21, 26, .2);
    const wreck = (X, Z, y, r) => { const c = spick([0x8a4a30, 0x5a6a70, 0x9a8a5a, 0x4a5a48, 0x7a3a34]); p.box(X, y, Z, 4, .7, 1.75, c, { rot: r, ao: .5 }); p.box(X, y + .7, Z, 1.9, .5, 1.5, shade(c, .55), { rot: r }); };
    for (const [a, b] of [[-15, -16], [-9, -16], [-3, -16], [3, -16], [9, -16], [15, -16], [16, -9], [16, -2], [16, 5]]) { const n = 1 + sr(4) | 0; for (let y = 0; y < n; y++) wreck(x + a, z + b, .15 + y * 1.15, (a > 15 ? PI / 2 : 0) + sr(-.15, .15)); solid(x + a - (a > 15 ? 1.1 : 2.2), z + b - (a > 15 ? 2.2 : 1.1), x + a + (a > 15 ? 1.1 : 2.2), z + b + (a > 15 ? 2.2 : 1.1), 0, n * 1.15 + .3); }
    // lis a zeriav
    p.box(x + 6, .1, z - 4, .8, 11, .8, 0xd9a032); solid(x + 5.6, z - 4.4, x + 6.4, z - 3.6, 0, 11); p.box(x + 1, 10.6, z - 4, 13, .6, .6, 0xd9a032); p.box(x - 4, 6.4, z - 4, .06, 4.2, .06, 0x222222); p.box(x - 4, 5.9, z - 4, 1.5, .5, 1.5, 0x3b3a38); p.box(x + 6, 8, z - 2.9, 1.8, 2, 1.6, 0x4a5a60);
    G3('metal').box(x - 14, .1, z + 14, 9, 3.4, 6, 0x5f7f86, { us: 4, vs: 3.4, ao: .6 }); G3('roof').box(x - 14, 3.5, z + 14, 9.6, .3, 6.6, 0xffffff, { us: 5 }); solid(x - 18.5, z + 11, x - 9.5, z + 17, 0, 4); p.box(x - 13, .1, z + 10.95, 1.3, 2.3, .1, 0x3a2c22); G3('glow').box(x - 11, 1.2, z + 10.95, 1.2, 1, .1, 0xffd58a); sign('ŠROT · ŠRAUBA', x - 14, 2.75, z + 10.92, 7, .8, 2, '#d9a032', '#2a1c12'); W.scrap = { x: x - 5, z: z + 5 }; W.srauba = { x: x - 9, z: z + 9.4, h: PI };
  },
  H(x, z, i, j) {
    G3('asphalt').box(x, .12, z, 46, .02, 46, 0xc8c2b8, { us: 14, sides: false }); const cs = [0xb5432e, 0x2f6f74, 0xd9a032, 0x54708a, 0x7a8a5a, 0xc9c2b4];
    const cont = (a, b, y, r) => { const w = r ? 2.5 : 6.2, d = r ? 6.2 : 2.5; G3('metal').box(x + a, .1 + y * 2.6, z + b, w, 2.55, d, spick(cs), { us: 2.2, vs: 2.55, ao: .65 }); if (!y) lastc = solid(x + a - w / 2, z + b - d / 2, x + a + w / 2, z + b + d / 2, 0, 2.7); else lastc.y1 = 2.7 + y * 2.6; }; let lastc;
    if (j % 2 === 0) { tower('brick', x - 8, z, 25.6, 9, 38, 0xffffff); solid(x - 20.8, z - 19, x + 4.8, z + 19, 0, 9); for (const q of [-12, 0, 12]) { G3('metal').box(x + 4.85, .1, z + q, .2, 4, 5, 0x4f6f74, { us: 3, vs: 4 }); G3('prop').box(x + 5.3, 4.3, z + q, 1.4, .15, 6, 0x3b3a38); } sign(['SKLAD Č. 1', '', 'SKLAD Č. 7', '', 'SKLAD Č. 12'][j], x + 5.02, 6, z, 11, 1.6, 1, '#3a2c22', '#e9e1cc'); for (const b of [-16, -8, 8, 16]) { const n = 1 + sr(3) | 0; for (let y = 0; y < n; y++) cont(16, b, y, 0); } }
    else for (const a of [-15, -4, 8, 17]) for (const b of [-16, -8.5, 8.5, 16]) { if (sr() < .14) continue; const n = 1 + sr(3) | 0; for (let y = 0; y < n; y++) cont(a, b, y, 0); }
    crate(x + 20, z + 2, 1.2, 1.2, 1.2, 0x9a6b3f, 'plaster'); crate(x + 20, z + 3.6, 1.2, 1.2, 1.2, 0x8a5a34, 'plaster');
  },
};
function garage(x, z) { // tvoja garaz
  const s = G3('plaster'), I = G3('inside'), p = G3('prop'), c = 0xa88a68; s.box(x, .1, z - 4.8, 15, 3.4, .4, c, { us: 4, vs: 4 }); for (const a of [-7.3, 7.3]) s.box(x + a, .1, z, .4, 3.4, 10, c, { us: 4, vs: 4 }); s.box(x + 4.6, .1, z + 4.8, 5.8, 3.4, .4, c, { us: 4, vs: 4 }); s.box(x - 2.85, 2.9, z + 4.8, 9.2, .6, .4, c, { us: 4, vs: 4 }); G3('roof').box(x, 3.5, z, 15.6, .3, 10.6, 0xffffff, { us: 5 });
  solid(x - 7.5, z - 5, x + 7.5, z - 4.6, 0, 3.6); solid(x - 7.5, z - 5, x - 7.1, z + 5, 0, 3.6); solid(x + 7.1, z - 5, x + 7.5, z + 5, 0, 3.6); solid(x + 1.7, z + 4.6, x + 7.5, z + 5, 0, 3.6);
  const q = (a, b, d, e, cl, c2) => I.quad(a, b, d, e, cl, 0, c2), y0 = .14, y1 = 3.45; q([x - 7.1, y0, z - 4.58], [x + 7.1, y0, z - 4.58], [x + 7.1, y1, z - 4.58], [x - 7.1, y1, z - 4.58], 0x5a4a3a, 0x9a8468); q([x - 7.08, y0, z + 4.6], [x - 7.08, y0, z - 4.6], [x - 7.08, y1, z - 4.6], [x - 7.08, y1, z + 4.6], 0x4e4032, 0x86735c); q([x + 7.08, y0, z - 4.6], [x + 7.08, y0, z + 4.6], [x + 7.08, y1, z + 4.6], [x + 7.08, y1, z - 4.6], 0x4e4032, 0x86735c); q([x + 7.1, y0, z + 4.58], [x + 1.7, y0, z + 4.58], [x + 1.7, y1, z + 4.58], [x + 7.1, y1, z + 4.58], 0x4e4032, 0x86735c); q([x - 7.1, y1, z - 4.6], [x + 7.1, y1, z - 4.6], [x + 7.1, y1, z + 4.6], [x - 7.1, y1, z + 4.6], 0x7a6a54); q([x - 7.1, y0 + .02, z + 4.8], [x + 7.1, y0 + .02, z + 4.8], [x + 7.1, y0 + .02, z - 4.6], [x - 7.1, y0 + .02, z - 4.6], 0x4a443e);
  // gauc, koberec, plagaty, naradie
  I.box(x + 5, .17, z - .4, 3, .02, 4, 0x8a3a30); I.box(x + 6.2, .17, z - .4, 1.1, .45, 2.6, 0x6b7a4a, { ao: .5 }); I.box(x + 6.75, .17, z - .4, .3, 1, 2.6, 0x59683c, { ao: .5 }); solid(x + 5.6, z - 1.8, x + 7, z + 1, 0, .7); I.box(x + 4.2, .17, z - .4, .8, .4, 1.2, 0x7a5233, { ao: .5 }); I.box(x + 4.2, .57, z - .3, .3, .12, .2, 0xe9e1cc);
  for (let k = 0; k < 9; k++) I.box(x - 7, 1.5 + (k % 3) * .4, z - 3 + k * .5, .08, .3, .12, pick([0xb5432e, 0x999999, 0xd9a032])); I.box(x + 3, 1.5, z - 4.55, 1.1, 1.5, .03, 0x2f7f86); I.box(x + 3, 1.9, z - 4.53, .7, .7, .03, 0xf4c65a); I.box(x + 5, 1.6, z - 4.55, 1, 1.3, .03, 0xc9402c); I.box(x + 5, 2.1, z - 4.53, .8, .2, .03, 0xf1ead8);
  I.box(x - 2.6, .14, z - 4, 8, .9, .9, 0x6b4a30, { ao: .5 }); I.box(x - 2.6, 1.04, z - 4, 8.2, .06, 1, 0x9a7048); solid(x - 6.7, z - 4.6, x + 1.5, z - 3.5, 0, 1.1); for (const a of [-3, 3]) G3('glow').box(x + a, 3.36, z, .2, .08, 1.6, 0xffe7b0, { bottom: 1 });
  sign('GARÁŽ 13', x - 2.8, 3.42, z + 5.03, 4, .55, 0, '#2a2521', '#f4c65a'); W.garage = { x, z, bench: { x: x - 2.6, z: z - 2.7 }, decks: [], front: { x: x - 2, z: z + 7.5 }, sofa: { x: x + 5, z: z + 1.6 } };
}
const goodsA = [0xc9402c, 0xd9a032, 0x5e7a45, 0xe9e1cc, 0x35556b, 0xb86a86], goodsB = [0x777d80, 0x9a6b3f, 0xb5432e, 0x3b3a38, 0xd9a032];
const ROOMS = {
  '3,1,-1,1': { id: 'pekaren', k: 0, sign: 'PEKÁREŇ U VIERY', wall: 0xf0d9a8, floor: 0xb98a5a, out: 0xe8d2a0, awn: 0xc9402c, bg: '#f1e2bd', fg: '#a02a1c', mat: 'townA', goods: [0xc98a45, 0xb0722f, 0xdba860, 0x9a5a28, 0xe8c78a], cc: 0xa87444 },
  '2,3,1,-1': { id: 'zelez', k: 1, sign: 'ŽELEZIARSTVO', wall: 0x8aa09a, floor: 0x7a7268, out: 0x74867e, awn: 0x2f5a5c, bg: '#24484a', fg: '#f4c65a', mat: 'townC', goods: goodsB, cc: 0x4f5a58 },
  '2,2,-1,1': { id: 'vecierka', k: 3, sign: 'VEČIERKA', wall: 0xd8d8c4, floor: 0xa8a090, out: 0xc8b890, awn: 0x5e7a45, bg: '#4f6f3a', fg: '#f6efd8', mat: 'townB', goods: goodsA, cc: 0x9a917e },
  '4,0,1,1': { id: 'potraviny', k: 0, sign: 'POTRAVINY', wall: 0xe0d2b8, floor: 0x9a8a78, out: 0xd0b088, awn: 0xd9a032, bg: '#d9a032', fg: '#3a1c10', mat: 'townC', goods: goodsA, cc: 0x9a917e },
  '2,2,1,1': { id: 'elektro', k: 0, sign: 'ELEKTRO RÁDIO', wall: 0xb8c4d0, floor: 0x6a6a70, out: 0x8a9aa8, awn: 0x35556b, bg: '#27323c', fg: '#ff8a4a', mat: 'townA', goods: [0x2a2a2c, 0x3b3a38, 0x55585c, 0xb0a890, 0x7a3a2a], cc: 0x4a4a50 },
  '4,3,-1,-1': { id: 'zalozna', k: 2, sign: 'ZÁLOŽŇA', wall: 0xc9a06a, floor: 0x6b4a34, out: 0xb08850, awn: 0x7a3a5a, bg: '#4a2238', fg: '#f4c65a', mat: 'townB', goods: goodsB.concat(goodsA), cc: 0x5a3a26 },
  '4,1,1,1': { id: 'bar', k: 1, sign: 'BAR KOTVA', wall: 0x5f3a30, floor: 0x5a3a26, out: 0x5a4438, awn: 0x1f4f52, bg: '#16282e', fg: '#ff6a4a', mat: 'brick', roof: 'flat', cc: 0x6b3a20, extra(B, L, l) { const I = G3('inside'); for (let k = 0; k < 22; k++) B(I, -4 + k * .38, 1.7 + (k % 2) * .5, -.5, .13, .4, .13, l(spick([0x5e7a45, 0xb5672e, 0xe9e1cc, 0x7a2a24]), .9)); B(I, 0, 1.62, -.5, 9, .06, .4, l(0x3a2416, .9)); B(I, 0, 2.12, -.5, 9, .06, .4, l(0x3a2416, .9)); for (const [a, b] of [[-5.4, 4], [5.4, 4], [-4.6, 6.4]]) { B(I, a, .1, b, 1.1, .8, 1.1, l(0x5a3a26, .8), { ao: .4 }); B(I, a, .9, b, 1.4, .06, 1.4, l(0x8a5a34, .9)); B(I, a + .3, .96, b, .12, .22, .12, l(0xd9a032, 1)); lsolid(L, a - .7, b - .7, a + .7, b + .7, 0, 1); } } },
  '4,1,-1,1': { id: 'banka', k: 0, sign: 'KALNÁ BANKA', wall: 0xd8ccb0, floor: 0xc8b898, out: 0xcfc2a4, awn: 0x2a3a34, bg: '#22332c', fg: '#e8c66a', mat: 'office', roof: 'flat', cc: 0x4a3426, extra(B, L, l) { const I = G3('inside'); for (let k = 0; k < 9; k++) B(I, -4 + k, 1.18, 1.7, .06, 1.2, .06, l(0xd9b45a, .9)); B(I, 0, 2.38, 1.7, 8.2, .1, .1, l(0xd9b45a, .9)); B(I, 5.9, .1, -.6, 2.2, 2.7, .3, l(0x7f8a8c, .9), { ao: .6 }); B(I, 5.9, 1.2, -.42, .7, .7, .1, l(0xd9b45a, .9)); for (const a of [-5.8]) { B(I, a, .1, 5, .8, .8, .8, l(0x8a4a30, .9)); B(I, a, .9, 5, .5, 1.2, .5, l(0x5e7a45, .9)); } } },
};

function buildCity(scene) {
  makeMaterials();
  G3('asphalt').box(0, -.02, 0, NX * PT + 60, .02, NZ * PT + 60, 0xffffff, { us: 14, sides: false });
  const p = G3('prop');
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const [x, z] = bc(i, j); G3('pave').box(x, 0, z, 46, .12, 46, 0xffffff, { us: 8, vs: 1 }); BL[MAPB[j][i]](x, z, i, j); }
  // ciary, prechody, lampy
  for (let i = 0; i <= NX; i++) for (let j = 0; j < NZ; j++) { const x = X0 + i * PT, z = Z0 + j * PT + 30; for (let k = -4; k <= 4; k++) p.box(x, .015, z + k * 4.4, .16, .012, 2.2, 0xd8d0bc, { sides: false }); for (const e of [-20.4, 20.4]) for (let k = -5; k <= 5; k++) p.box(x + k * 1.2, .015, z + e, .6, .012, 2.4, 0xd8d0bc, { sides: false }); for (const s of [-1, 1]) W.lamps.push([x + s * 7.7, z + s * 11, s > 0 ? PI : 0]); }
  for (let j = 0; j <= NZ; j++) for (let i = 0; i < NX; i++) { const z = Z0 + j * PT, x = X0 + i * PT + 30; for (let k = -4; k <= 4; k++) p.box(x + k * 4.4, .015, z, 2.2, .012, .16, 0xd8d0bc, { sides: false }); for (const e of [-20.4, 20.4]) for (let k = -5; k <= 5; k++) p.box(x + e, .015, z + k * 1.2, 2.4, .012, .6, 0xd8d0bc, { sides: false }); for (const s of [-1, 1]) W.lamps.push([x + s * 11, z + s * 7.7, s > 0 ? PI / 2 * 1 : -PI / 2]); for (const s of [-1, 1]) if (sr() < .55) W.parks.push({ x: x + sr(-13, 13), z: z + s * 6, h: s > 0 ? PI / 2 : -PI / 2 }); }
  // plot, voda, nabrezie
  const fx = (BOUND.x0 + BOUND.x1) / 2, fw = BOUND.x1 - BOUND.x0, fz = 0, fd = BOUND.z1 - BOUND.z0;
  for (const s of [-1, 1]) G3('plaster').box(fx, 0, s > 0 ? BOUND.z1 : BOUND.z0, fw, 2.6, .4, 0x9a9384, { us: 4, vs: 4, ao: .6 }); G3('plaster').box(BOUND.x0, 0, fz, .4, 2.6, fd, 0x9a9384, { us: 4, vs: 4, ao: .6 });
  G3('grass').box(X0 - 60, -.03, 0, 102, .04, 460, 0xffffff, { us: 7, sides: false }); for (const s of [-1, 1]) G3('grass').box(0, -.03, s * (NZ * PT / 2 + 60), 460, .04, 102, 0xffffff, { us: 7, sides: false });
  const qx = X0 + NX * PT + 7 + 13; G3('pave').box(qx, 0, 0, 28, .12, fd, 0xb8b0a0, { us: 8 }); G3('plaster').box(BOUND.x1 + .3, -2, 0, 1, 2.5, fd, 0x8a8478, { us: 4, vs: 4 }); for (let z = -140; z <= 140; z += 14) { p.loft([[.1, .3, .3, BOUND.x1 - 1, z], [.6, .22, .22, BOUND.x1 - 1, z], [.75, .38, .38, BOUND.x1 - 1, z]], 8, 0xb5432e); }
  for (const z of [-80, 40]) crane(qx + 4, z); ship(BOUND.x1 + 13, -20); ship(BOUND.x1 + 14, 95, .7);
  for (let k = 0; k < 130; k++) { const s = sr(3) | 0; const x = s === 0 ? sr(X0 - 60, X0 - 14) : sr(-230, 190), z = s === 0 ? sr(-200, 200) : (s === 1 ? 1 : -1) * sr(167, 215); W.trees.push([x, z, sr(1, 1.9)]); }
  // holuby na zbieranie
  for (const [i, j, a, b] of [[0, 0, 0, 0], [2, 0, -17, 6.5], [3, 0, 0, 7], [2, 1, 17, 17], [0, 3, 0, 13.8], [1, 2, -21, -9], [3, 2, -14, -17], [4, 2, 17.8, 15], [3, 3, 17.6, 17.6], [2, 4, -21, 0], [4, 4, 0, -10], [5, 1, 2, 0], [5, 3, -10, 0], [5, 4, 21, -5], [0, 4, 19, 0]]) { const [x, z] = bc(i, j); W.pigeons.push([x + a, z + b]); }
  const root = new T.Group();
  for (const k in W.geos) { const m = new T.Mesh(W.geos[k].build(), MAT[k]); m.receiveShadow = k !== 'inside' && k !== 'glow'; m.castShadow = !['inside', 'glow', 'asphalt', 'pave', 'grass'].includes(k); m.matrixAutoUpdate = false; root.add(m); } W.geos = {};
  for (const s of SIGN) { const c = canvas(1024, Math.round(1024 * s.h / s.w), (g, w, h) => { g.fillStyle = s.bg; g.fillRect(0, 0, w, h); g.strokeStyle = s.fg; g.lineWidth = 8; g.strokeRect(12, 12, w - 24, h - 24); let f = h * .66; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = s.fg; do { g.font = `${f}px "Russo One",Impact,"Arial Narrow",sans-serif`; f *= .94; } while (g.measureText(s.text).width > w * .88); g.fillText(s.text, w / 2, h * .54); }); const m = new T.Mesh(new T.PlaneGeometry(s.w, s.h), new T.MeshLambertMaterial({ map: tex(c, { clamp: 1 }), emissiveMap: tex(c, { clamp: 1 }), emissive: 0xffffff, emissiveIntensity: .15 })); m.position.set(s.x, s.y, s.z); m.rotation.y = s.k * PI / 2; m.translateZ(.04); root.add(m); W.glows.push(m.material); }
  scene.add(root);
  // stromy
  const tg = new Geo(); tg.loft([[0, .22, .22], [1.6, .15, .15, .05], [3, .1, .1, -.05]], 6, 0x4f3c2c); const kv = new Geo();
  for (const [x, y, z, r] of [[0, 3.6, 0, 1.5], [.9, 3, .4, 1], [-.8, 3.1, -.5, 1.1], [.1, 4.7, .1, 1]]) { const R = []; for (let k = 0; k <= 5; k++) { const a = k / 5 * PI, q = Math.sin(a) * r * sr(.88, 1.12) + .02; R.push([y - Math.cos(a) * r, q, q, x, z, shade(0xffffff, .55 + k * .1)]); } kv.loft(R, 7, 0xffffff, false); }
  const n = W.trees.length, t1 = new T.InstancedMesh(tg.build(), MAT.prop, n), t2 = new T.InstancedMesh(kv.build(), new T.MeshLambertMaterial({ vertexColors: true }), n), o = new T.Object3D(), cc = new T.Color(), leaf = [0xc4742a, 0xd99a34, 0xa8522a, 0x8a8a3a, 0x6f7a36, 0xb8862e];
  W.trees.forEach(([x, z, s], k) => { o.position.set(x, 0, z); o.rotation.y = sr(TAU); o.scale.set(s, s * sr(.9, 1.2), s); o.updateMatrix(); t1.setMatrixAt(k, o.matrix); t2.setMatrixAt(k, o.matrix); t2.setColorAt(k, cc.set(spick(leaf))); }); for (const t of [t1, t2]) { t.castShadow = true; t.receiveShadow = true; t.frustumCulled = false; scene.add(t); }
  // lampy
  const lg = new Geo(); lg.loft([[0, .16, .16], [.5, .12, .12], [.5, .07, .07], [6.2, .055, .055]], 6, 0x4a5250); lg.box(.9, 6.15, 0, 1.9, .08, .08, 0x4a5250); lg.box(1.75, 6.02, 0, .7, .14, .3, 0x5a6260); const gg = new Geo(); gg.box(1.75, 5.98, 0, .6, .05, .24, 0xffffff, { bottom: 1 });
  W.lampM = new T.MeshBasicMaterial({ color: 0x888070 }); const L1 = new T.InstancedMesh(lg.build(), MAT.prop, W.lamps.length), L2 = new T.InstancedMesh(gg.build(), W.lampM, W.lamps.length);
  const blob = canvas(128, 128, (g) => { const q = g.createRadialGradient(64, 64, 2, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.4, 'rgba(255,255,255,.42)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }); W.blobT = tex(blob, { clamp: 1 });
  W.poolM = new T.MeshBasicMaterial({ map: W.blobT, transparent: true, depthWrite: false, blending: T.AdditiveBlending, color: 0xffb45e, opacity: 0, fog: false }); const pg = new T.PlaneGeometry(15, 15); pg.rotateX(-PI / 2); pg.translate(1.75, .07, 0); const L3 = new T.InstancedMesh(pg, W.poolM, W.lamps.length);
  W.haloM = new T.PointsMaterial({ map: W.blobT, size: 3.2, transparent: true, depthWrite: false, blending: T.AdditiveBlending, color: 0xffb45e, opacity: 0, fog: false }); const hp = [];
  W.lampI = [L1, L2, L3]; W.lamps = W.lamps.map(([x, z, r], k) => { o.position.set(x, .1, z); o.rotation.set(0, r, 0); o.scale.set(1, 1, 1); o.updateMatrix(); for (const l of W.lampI) l.setMatrixAt(k, o.matrix); hp.push(x + Math.cos(r) * 1.75, 6, z - Math.sin(r) * 1.75); const c = solid(x - .14, z - .14, x + .14, z + .14, 0, 6, { small: 1, lamp: k }); return { x, z, r, c }; });
  for (const l of W.lampI) { l.frustumCulled = false; scene.add(l); } L1.castShadow = true; W.lampI[2].visible = false; const hg = new T.BufferGeometry(); hg.setAttribute('position', new T.Float32BufferAttribute(hp, 3)); W.halo = new T.Points(hg, W.haloM); W.halo.frustumCulled = false; scene.add(W.halo);
  // voda
  W.water = new T.Mesh(new T.PlaneGeometry(300, 700, 40, 60).rotateX(-PI / 2), new T.MeshPhongMaterial({ color: 0x2b4a52, shininess: 90, specular: 0xffd9a0, flatShading: true })); W.water.position.set(BOUND.x1 + 150, -1, 0); scene.add(W.water);
}
function crane(x, z) { const p = G3('prop'), c = 0xb5432e; for (const a of [-4, 4]) for (const b of [-4, 4]) { p.box(x + a, .1, z + b, .7, 15, .7, c, { ao: .6 }); solid(x + a - .4, z + b - .4, x + a + .4, z + b + .4, 0, 15); } p.box(x, 14, z, 9.4, 1, 9.4, c); p.box(x, 15, z, 5, 4, 4, 0xd8cdb4); p.box(x + 6, 19, z, 32, 1, 1.2, c); p.box(x + 16, 9, z, .08, 10, .08, 0x222222); p.box(x - 6, 18.4, z, 4, 2.2, 3, 0x4a4a48); for (let k = 0; k < 8; k++) p.box(x + 4 + k * 2.2, 18, z, .14, 1.4, .14, c); }
function ship(x, z, s = 1) { const p = G3('prop'); const R = [[-26, 1, 2.5], [-22, 4, 6], [10, 5, 6.4], [20, 3.6, 5.4], [27, .3, .6]]; for (let k = 0; k < R.length - 1; k++) { const a = R[k], b = R[k + 1], y0 = -1.4, y1 = 4 * s; const q = (r, w, y, m) => [x + m * r[w] * s, y, z + r[0] * s]; p.quad(q(b, 1, y0, 1), q(a, 1, y0, 1), q(a, 2, y1, 1), q(b, 2, y1, 1), 0x7a2a22, 0, 0x2a3a44); p.quad(q(a, 1, y0, -1), q(b, 1, y0, -1), q(b, 2, y1, -1), q(a, 2, y1, -1), 0x7a2a22, 0, 0x2a3a44); p.quad(q(a, 2, y1, -1), q(b, 2, y1, -1), q(b, 2, y1, 1), q(a, 2, y1, 1), 0x8a7a64); } p.box(x, 4 * s, z - 16 * s, 8 * s, 6 * s, 7 * s, 0xe9e1cc); p.box(x, 8 * s, z - 12.4 * s, 7 * s, 1 * s, .2, 0x22303a); p.box(x, 10 * s, z - 17 * s, 2 * s, 4 * s, 2 * s, 0xc9402c); for (let k = 0; k < 6; k++) G3('metal').box(x + (k % 2 ? 2 : -2) * s, 4 * s, z + (-6 + (k >> 1) * 7) * s, 2.6 * s, 2.6 * s, 6 * s, spick([0xb5432e, 0x2f6f74, 0xd9a032, 0x54708a]), { us: 2.2, vs: 2.6 }); }
