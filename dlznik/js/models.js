'use strict';
// ---------- ludia: jedna skinovana siet na postavu ----------
const BONES = [['hip', -1, 0, .95, 0], ['spine', 0, 0, 1.05, 0], ['head', 1, 0, 1.5, 0], ['aL', 1, .22, 1.42, 0], ['fL', 3, .25, 1.12, 0], ['aR', 1, -.22, 1.42, 0], ['fR', 5, -.25, 1.12, 0], ['lL', 0, .1, .93, 0], ['sL', 7, .1, .5, 0], ['lR', 0, -.1, .93, 0], ['sR', 9, -.1, .5, 0]];
function personGeo(o) {
  const g = new Geo(), sk = o.skin || 0xd9a680, top = o.top || 0x54708a, pn = o.pants || 0x33363c, sh = o.shoes || 0x231f1c, f = o.fat || 1, fm = o.female ? 1 : 0, S = 8, hair = o.hair || 0x3a2718;
  // trup
  g.bone = 1; const t2 = o.inner || top, w = (fm ? .9 : 1) * f;
  g.loft([[.98, .165 * w, .12 * f, 0, 0], [1.08, .158 * w, .125 * f, 0, .01 * f, o.belt || top], [1.22, .185 * w, .135 * (f > 1 ? f * 1.05 : 1), 0, .012 * f], [1.36, .215 * w, .135 * f], [1.44, .19 * (fm ? .9 : 1), .105, 0, -.01], [1.485, .085, .08, 0, -.01]], S, top);
  g.loft([[1.44, .062, .062, 0, 0], [1.56, .058, .06, 0, .012]], 7, shade(sk, .85), false);
  if (o.stripe) for (const x of [-1, 1]) g.box(x * .175 * w, 1.0, .06, .03, .42, .1, o.stripe); if (o.zip !== 0) g.box(0, 1.02, .134 * f + .008, .022, .4, .012, shade(top, .45)); if (o.inner) g.box(0, 1.24, .118 * f + .012, .1, .2, .04, o.inner); if (o.tie) g.box(0, 1.18, .14 * f + .012, .035, .24, .015, o.tie); if (o.apron) { g.box(0, .98, .135 * f + .02, .27, .36, .02, o.apron); }
  if (fm) g.loft([[1.2, .15, .08, 0, .075], [1.29, .165, .1, 0, .085], [1.36, .15, .06, 0, .07]], S, o.apron || top); if (o.badge) { g.box(.09, 1.3, .137, .05, .06, .02, 0xe8c66a); g.box(0, 1.0, 0, .36, .07, .27, 0x15171a); } if (o.vest) g.loft([[1.02, .19 * w, .15 * f], [1.36, .225 * w, .152 * f]], S, o.vest);
  if (o.chain) g.box(0, 1.3, .148 * f, .12, .025, .02, 0xe8c66a);
  g.bone = 0; g.loft([[.86, .165 * f, .122 * f], [.94, .172 * f * (fm ? 1.06 : 1), .13 * f], [1.02, .16 * f, .122 * f]], S, o.skirt || pn); if (o.coat || o.skirt) g.loft([[.5, .24 * f, .19 * f], [.75, .205 * f, .16 * f], [1.0, .168 * f, .128 * f]], S, o.skirt || top);
  // hlava
  g.bone = 2; const c = 0, fr = .022;
  g.loft([[1.545, .045, .05, 0, fr + .025], [1.565, .062, .078, 0, fr + .012], [1.61, .078, .094, 0, fr], [1.67, .083, .1, 0, fr - .004], [1.73, .083, .1, 0, fr - .006], [1.79, .072, .088, 0, fr - .01], [1.825, .04, .05, 0, fr - .012]], 10, sk);
  for (const x of [-1, 1]) { g.box(x * .033, 1.69, .112, .03, .016, .012, 0xf1ece2); g.box(x * .031, 1.69, .117, .013, .016, .01, o.eyes || 0x2a2018); g.box(x * .034, 1.713, .114, .04, .009, .016, shade(hair, .8), { rot: x * .1 }); g.box(x * .086, 1.665, .012, .016, .045, .03, shade(sk, .88)); } g.box(0, 1.655, .117, .02, .042, .03, shade(sk, .95)); g.box(0, 1.648, .12, .03, .016, .026, shade(sk, .9)); g.box(0, 1.615, .108, fm ? .042 : .046, fm ? .013 : .008, .016, fm ? (o.lips || 0xa8443c) : shade(sk, .55));
  const hs = o.style || 'short', H = (a, b) => g.loft(a, 10, b || hair);
  if (hs === 'short' || hs === 'long' || hs === 'bun' || hs === 'mullet') { H([[1.735, .088, .088, 0, -.004], [1.77, .087, .1, 0, 0], [1.815, .07, .084, 0, .004], [1.845, .035, .045, 0, .002]]); H([[1.61, .07, .035, 0, -.055], [1.68, .087, .05, 0, -.045], [1.76, .088, .07, 0, -.028]]); }
  if (hs === 'long') H([[1.42, .09, .035, 0, -.075], [1.55, .1, .05, 0, -.06], [1.7, .096, .07, 0, -.035], [1.78, .08, .07, 0, -.02]]); if (hs === 'mullet') H([[1.47, .055, .02, 0, -.085], [1.6, .075, .04, 0, -.07], [1.7, .08, .05, 0, -.05]]); if (hs === 'bun') H([[1.79, .03, .03, 0, -.08], [1.82, .055, .055, 0, -.085], [1.86, .05, .05, 0, -.08], [1.89, .02, .02, 0, -.075]]);
  if (hs === 'mohawk') { for (let k = 0; k < 5; k++) g.box(0, 1.77 + Math.sin(k / 4 * PI) * .05, .085 - k * .042, .03, .09, .045, o.hair || 0xc9402c); }
  if (hs === 'cap' || o.cap) { const k = o.cap || 0x7a2a24; H([[1.735, .094, .108, 0, .012], [1.79, .09, .102, 0, .008], [1.835, .055, .065, 0, .004]], k); g.box(0, 1.735, .135, .13, .014, .1, shade(k, .7)); if (o.badge) g.box(0, 1.77, .118, .035, .03, .02, 0xe8c66a); H([[1.63, .075, .035, 0, -.05], [1.74, .088, .07, 0, -.025]]); }
  if (hs === 'hat') { const k = o.hat || 0x3a3230; H([[1.765, .15, .16, 0, .01], [1.78, .15, .16, 0, .01]], k); H([[1.77, .09, .102, 0, .01], [1.88, .078, .09, 0, .01]], k); H([[1.63, .075, .035, 0, -.05], [1.77, .088, .07, 0, -.025]]); }
  if (o.beard) { g.loft([[1.54, .045, .045, 0, .04], [1.575, .07, .075, 0, .028], [1.625, .084, .09, 0, .016]], 8, hair, false); g.box(0, 1.632, .113, .07, .013, .02, hair); } if (o.stache) g.box(0, 1.628, .12, .062, .018, .018, hair); if (o.glasses) { for (const x of [-1, 1]) g.box(x * .034, 1.678, .124, .046, .034, .008, o.glasses); g.box(0, 1.695, .125, .1, .006, .008, 0x222222); }
  // ruky
  for (const s of [1, -1]) {
    const x = s * .225 * (f > 1 ? 1.12 : 1), q = o.short ? sk : top; g.bone = s > 0 ? 3 : 5; g.loft([[1.1, .045, .048, x + s * .03, 0], [1.2, .054, .057, x + s * .02, 0], [1.36, .063, .068, x, 0], [1.44, .05, .056, x - s * .015, 0], [1.46, .02, .02, x - s * .02, 0]], 7, top); if (o.stripe) g.box(x + s * .07, 1.12, 0, .012, .3, .03, o.stripe);
    g.bone++; g.loft([[.86, .032, .034, x + s * .035, .012, q], [.98, .043, .046, x + s * .034, .006, q], [1.14, .046, .049, x + s * .03, 0, q]], 7, q); g.loft([[.745, .018, .032, x + s * .03, .03], [.79, .026, .044, x + s * .033, .024], [.835, .026, .042, x + s * .034, .016], [.875, .024, .028, x + s * .034, .012]], 6, sk); g.box(x + s * .01, .79, .055, .02, .055, .022, sk);
  }
  for (const s of [1, -1]) { const x = s * .092 * f; g.bone = s > 0 ? 7 : 9; const lc = o.skirt ? sk : pn; g.loft([[.48, .062, .066, x, .004], [.66, .076, .082, x, .004], [.9, .092 * f, .1, x, 0]], 7, lc); if (o.stripe) g.box(x + s * .085, .5, 0, .012, .4, .035, o.stripe); g.bone++; g.loft([[.1, .048, .055, x, -.012], [.32, .06, .066, x, -.012], [.5, .064, .068, x, .002]], 7, lc); g.loft([[0, .052, .13, x, .045], [.05, .053, .128, x, .042], [.085, .047, .085, x, .012], [.13, .046, .055, x, -.01]], 7, sh); }
  return g.build(true);
}
let BINV = null;
function makePerson(geo) {
  const bs = BONES.map(() => new T.Bone()); BONES.forEach(([n, p, x, y, z], k) => { const b = bs[k]; b.name = n; const P = p < 0 ? [0, 0, 0, 0, 0] : BONES[p]; b.position.set(x - P[2], y - P[3], z - P[4]); if (p >= 0) bs[p].add(b); });
  const m = new T.SkinnedMesh(geo, MAT.person); m.add(bs[0]); m.updateMatrixWorld(true); if (!BINV) BINV = bs.map(b => b.matrixWorld.clone().invert()); m.bind(new T.Skeleton(bs, BINV), new T.Matrix4()); m.castShadow = true; m.frustumCulled = true; geo.boundingSphere = new T.Sphere(new T.Vector3(0, .9, 0), 1.4); m.boundingSphere = geo.boundingSphere;
  const r = new T.Group(); r.add(m); const b = {}; BONES.forEach((q, k) => b[q[0]] = bs[k]); return { root: r, mesh: m, b, ph: rnd(TAU) };
}
const CIVS = [];
function buildCivs() {
  const sk = [0xe0b08a, 0xd49a72, 0xb87a52, 0xe6bd9c, 0x8a5a3c], hr = [0x2a1c12, 0x5a3a20, 0x8a6a3a, 0x9a948a, 0x7a3018], tp = [0x7a3a34, 0x54708a, 0x5e6a45, 0xb8862e, 0x6a5a7a, 0xc9b896, 0x3a4a52, 0xa85a4a], pn = [0x33363c, 0x3f5168, 0x5a4a3a, 0x4a4a44, 0x26282c]; seedp = 5;
  for (let k = 0; k < 16; k++) { const f = k % 2 === 1; CIVS.push(personGeo({ skin: sk[k * 3 % 5], hair: hr[k * 7 % 5], top: tp[k * 5 % 8], pants: pn[k * 3 % 5], female: f, style: f ? ['long', 'bun', 'long', 'hat'][k % 4] : ['short', 'cap', 'hat', 'mullet'][(k >> 1) % 4], cap: !f && (k >> 1) % 4 === 1 ? 0x2f5a5c : 0, beard: !f && k % 6 === 0, stache: !f && k % 8 === 2, coat: k % 5 === 0, skirt: f && k % 4 === 1 ? 0x7a4a3a : 0, fat: k % 7 === 3 ? 1.28 : 1, stripe: k === 6 ? 0xf1ead8 : 0, glasses: k % 9 === 4 ? 0x26323a : 0 })); }
}
let seedp = 0;
const CAST = {
  viera: { skin: 0xe6bd9c, hair: 0xb8b2a8, top: 0x7a3a4a, pants: 0x3a3230, female: 1, style: 'bun', apron: 0xf1ead8, skirt: 0x4a3a44, fat: 1.22, glasses: 0xcfe0e0, shoes: 0x5a3a30 },
  srauba: { skin: 0xd49a72, hair: 0xa8442a, top: 0x35556b, pants: 0x35556b, female: 1, style: 'short', cap: 0xd9a032, inner: 0xe9e1cc, shoes: 0x3a2c22 },
  dodo: { skin: 0xe0b08a, hair: 0x6a4a28, top: 0xb86a2e, pants: 0x3f5168, style: 'mullet', stache: 1, inner: 0xf1ead8, chain: 1 },
  holub: { skin: 0xe0b08a, hair: 0x6a645a, top: 0x8a7a5a, pants: 0x3a3a3c, style: 'hat', hat: 0x5a4a36, coat: 1, stache: 1, tie: 0x7a2a24, inner: 0xe9e1cc, fat: 1.1 },
  gejza: { skin: 0xc98a62, hair: 0x1a1412, top: 0xe9e1cc, pants: 0xe0d6bc, style: 'mullet', beard: 1, inner: 0x7a1c1c, chain: 1, fat: 1.25, shoes: 0xc9402c, glasses: 0x1a1a1c },
  kohut1: { skin: 0xd49a72, hair: 0x2a1c12, top: 0xa82a22, pants: 0xa82a22, style: 'short', stripe: 0xf1ead8, shoes: 0xe9e1cc }, kohut2: { skin: 0xe0b08a, hair: 0xc9402c, top: 0x2a2627, pants: 0x3f5168, style: 'mohawk', inner: 0xa82a22, chain: 1 }, kohut3: { skin: 0xb87a52, hair: 0x1a1412, top: 0xa82a22, pants: 0x26282c, style: 'cap', cap: 0x1f1c1c, beard: 1, fat: 1.2 },
  cop: { skin: 0xe0b08a, hair: 0x3a2718, top: 0x3a5a72, pants: 0x232a33, cap: 0x232a33, badge: 1, tie: 0x15171a }, copH: { skin: 0xd49a72, hair: 0x2a1c12, top: 0x2a323a, pants: 0x232a33, cap: 0x15171a, badge: 1, vest: 0x1a2026 },
  predavac: { skin: 0xe0b08a, hair: 0x7a5a3a, top: 0x5e7a45, pants: 0x33363c, style: 'short', apron: 0x3a4a34, stache: 1 }, predavacka: { skin: 0xd49a72, hair: 0x5a2a1a, top: 0xd9a032, pants: 0x33363c, female: 1, style: 'long' }, zelez: { skin: 0xc98a62, hair: 0x8a847a, top: 0x54605a, pants: 0x3a3a3c, style: 'bald', beard: 1, apron: 0x6b4a30, fat: 1.25 }, zalozna: { skin: 0xe6bd9c, hair: 0x4a4440, top: 0x5a2a44, pants: 0x26282c, style: 'hat', glasses: 0xe8c66a, stache: 1 }, elektro: { skin: 0xe6bd9c, hair: 0x9a5a28, top: 0xe9e1cc, pants: 0x3f5168, style: 'long', glasses: 0xcfe0e0 }, barman: { skin: 0x8a5a3c, hair: 0x15100e, top: 0x1f2a2c, pants: 0x1c1c1e, style: 'short', beard: 1, inner: 0xe9e1cc }, bankar: { skin: 0xe6bd9c, hair: 0x4a3a28, top: 0x2a3a34, pants: 0x232a26, style: 'short', glasses: 0xcfe0e0, tie: 0xa82a22, inner: 0xf1ead8 }, dlznik: { skin: 0xe0b08a, hair: 0x5a4a38, top: 0x7a7a5a, pants: 0x4a4a44, style: 'short' },
};
const _pg = {}; const castGeo = n => _pg[n] || (_pg[n] = personGeo(CAST[n]));
// pozy
function pose(P, st, sp, dt) {
  const b = P.b; P.ph += dt * (sp > .2 ? 3.4 + sp * 1.75 : 1.6); const s = Math.sin(P.ph), c = Math.cos(P.ph), k = Math.min(1, dt * 14), R = (o, x, y = 0, z = 0) => { o.rotation.x = lerp(o.rotation.x, x, k); o.rotation.y = lerp(o.rotation.y, y, k); o.rotation.z = lerp(o.rotation.z, z, k); };
  const a = clamp(sp / 4.5, 0, 1), run = sp > 3; let hy = .95;
  if (sp > .2) { const A = .42 + a * .42; R(b.lL, -s * A); R(b.lR, s * A); R(b.sL, Math.max(0, c) * (.5 + a * .9) + .08); R(b.sR, Math.max(0, -c) * (.5 + a * .9) + .08); hy += Math.abs(c) * .035 - .02; R(b.spine, run ? .16 : .04, s * .1); if (st !== 'aim' && st !== 'bat') { R(b.aL, s * A * .9, 0, .08); R(b.aR, -s * A * .9, 0, -.08); R(b.fL, run ? -1.35 : -.3); R(b.fR, run ? -1.35 : -.3); } }
  else { R(b.lL, 0, 0, .05); R(b.lR, 0, 0, -.05); R(b.sL, .02); R(b.sR, .02); R(b.spine, .02 + s * .012); if (st === 'idle' || !st) { R(b.aL, .04 + s * .02, 0, .1); R(b.aR, .04 - s * .02, 0, -.1); R(b.fL, -.18); R(b.fR, -.18); } }
  if (st === 'aim') { R(b.aR, -1.45, .1, 0); R(b.fR, -.08); R(b.aL, -1.25, -.45, 0); R(b.fL, -.5); }
  if (st === 'bat') { R(b.aR, -1.1, .2, -.2); R(b.fR, -1.6); R(b.aL, -.9, -.3, .1); R(b.fL, -1.7); }
  if (st === 'punch') { b.aR.rotation.x = -1.6; b.fR.rotation.x = -.1; R(b.spine, .15, .5); }
  if (st === 'hands') { R(b.aL, -2.7, 0, .35); R(b.aR, -2.7, 0, -.35); R(b.fL, -.4); R(b.fR, -.4); } if (st === 'talk') { R(b.aR, -.5 + s * .3, 0, -.15); R(b.fR, -1.2 + c * .25); R(b.aL, -.2, 0, .12); R(b.fL, -.6); }
  if (st === 'counter') { R(b.aL, -.55, 0, .16); R(b.aR, -.55, 0, -.16); R(b.fL, -.6); R(b.fR, -.6); } b.hip.position.y = hy; R(b.head, 0, st === 'aim' ? 0 : Math.sin(P.ph * .23) * .2);
}
// ---------- auta ----------
const CT = {
  mirta: { n: 'Mirta 105', max: 27, acc: 9, len: 4, w: .82, price: 1400, cols: [0xb5432e, 0xe0d2b0, 0x54708a, 0x6f8a5a, 0xd9a032] }, tatranka: { n: 'Tatranka', max: 30, acc: 10, len: 4.5, w: .88, price: 2200, cols: [0x2a3a44, 0x7a2a24, 0xc9c2b4, 0x3a4a34] }, vesna: { n: 'Vesna kombi', max: 27, acc: 8.5, len: 4.5, w: .86, price: 1700, wagon: 1, cols: [0x8a6a3a, 0x2f6f74, 0xe0d2b0, 0x7a3a34] },
  barka: { n: 'Barka dodávka', max: 24, acc: 7, len: 4.9, w: .98, price: 2400, van: 1, cols: [0xe0d2b0, 0x54708a, 0xb8862e] }, orkan: { n: 'Orkán GT', max: 40, acc: 16, len: 4.3, w: .92, price: 6500, sport: 1, cols: [0xd9381e, 0xf0b429, 0x1f2224, 0xf1ead8] }, taxi: { n: 'Taxi', max: 30, acc: 10, len: 4.5, w: .88, price: 1800, base: 'tatranka', cols: [0xf0b429] }, policia: { n: 'Policajné auto', max: 35, acc: 13, len: 4.5, w: .88, price: 3000, base: 'tatranka', cols: [0xe9e6da] },
};
const _cg = {};
function carGeo(type, color) {
  const key = type + color; if (_cg[key]) return _cg[key]; const C = CT[type], g = new Geo(), l = new Geo(), L = C.len / 2, w = C.w, GL = 0x1c2a32, K = 0x1d1c1b, ch = 0xb9b6ae, wb = L * .62;
  if (C.van) {
    g.hull([[-L, w * .96, w * .92, .35, 1.95], [-L + .1, w, w * .94, .28, 2.08], [L * .42, w, w * .94, .28, 2.08], [L * .62, w, w * .9, .28, 1.95], [L * .86, w, w * .86, .28, 1.12], [L, w * .95, w * .84, .34, .95]], color, .1); g.quad([w * .84, 1.14, L * .87], [-w * .84, 1.14, L * .87], [-w * .84, 1.86, L * .655], [w * .84, 1.86, L * .655], GL); g.quad([-w * .84, 1.14, L * .87], [w * .84, 1.14, L * .87], [w * .84, 1.86, L * .655], [-w * .84, 1.86, L * .655], GL);
    for (const s of [-1, 1]) { g.box(s * w * .955, 1.2, L * .5, .03, .55, .72, GL); g.box(s * (w + .002), .45, L * .22, .012, 1.4, .02, K); g.box(s * (w + .002), .45, -L * .3, .012, 1.5, .02, K); g.box(s * (w + .003), .85, 0, .012, .1, L * 1.7, shade(color, .55)); }
    g.box(0, 1.2, -L - .005, w * 1.5, .55, .03, GL);
  } else {
    const sp = C.sport ? .97 : 1, h0 = .27, b = .8 * sp + .02, cb = -L * (C.wagon ? .92 : .62), cf = L * .36, rt = 1.38 * (C.sport ? .84 : 1);
    g.hull([[-L, w * .93, w * .88, .38, b * .94], [-L + .12, w, w * .95, h0, b], [cb, w, w * .97, h0, b + .04], [cf, w, w * .96, h0, b + .03], [L * .8, w * .99, w * .92, h0, b - .06], [L - .06, w * .95, w * .88, h0, b - .14], [L, w * .92, w * .86, .36, b - .2]], color, .09);
    const c0 = C.wagon ? cb + .1 : cb + .42, c1 = cf - .62; g.hull([[cb + .02, w * .86, w * .84, b - .02, b + .05], [c0, w * .88, w * .74, b - .02, rt - .03], [c1, w * .88, w * .74, b - .02, rt - .03], [cf - .02, w * .86, w * .84, b - .02, b + .05]], GL, .02);
    g.hull([[c0 - .12, w * .76, w * .7, rt - .06, rt + .015], [(c0 + c1) / 2, w * .78, w * .7, rt - .05, rt + .05], [c1 + .1, w * .76, w * .7, rt - .06, rt + .015]], color, .03);
    for (const s of [-1, 1]) { for (const [z0, z1, y1] of [[cb + .06, c0, rt - .04], [cf - .06, c1, rt - .04], [(c0 + c1) / 2, (c0 + c1) / 2, rt - .04]]) { const xb = s * w * .895, xt = s * w * .765, h = .07, q = [[xb, b - .02, z0 - h], [xb, b - .02, z0 + h], [xt, y1 + .03, z1 + h], [xt, y1 + .03, z1 - h]]; g.quad(q[0], q[1], q[2], q[3], color); g.quad(q[1], q[0], q[3], q[2], color); if (z0 !== z1) { const d = Math.sign(z0 - z1) * .085, i = s * .09, r = [[xb, b - .02, z0 + d], [xb - i, b - .02, z0 + d], [xt - i, y1 + .03, z1 + d], [xt, y1 + .03, z1 + d]]; g.quad(r[0], r[1], r[2], r[3], color); g.quad(r[1], r[0], r[3], r[2], color); } } g.box(s * (w + .004), .4, (c0 + c1) / 2, .012, b - .42, .018, K); g.box(s * (w + .004), .4, c1 + .25, .012, b - .42, .018, K); g.box(s * (w + .012), b - .14, (c0 + c1) / 2 - .24, .03, .03, .14, ch); g.box(s * (w + .02), .5, 0, .03, .06, L * 1.5, K); g.box(s * (w + .1), b + .04, cf - .3, .16, .11, .06, color); }
    if (C.sport) { g.box(0, b + .16, -L + .12, w * 1.8, .04, .26, color); for (const s of [-.6, .6]) g.box(s, b, -L + .14, .06, .18, .12, K); g.box(0, b - .02, L * .55, .5, .05, .6, K); }
  }
  const by = C.van ? .42 : .36; g.box(0, by, L + .02, w * 1.9, .15, .13, C.sport ? color : ch); g.box(0, by, -L - .02, w * 1.9, .15, .13, C.sport ? color : ch); g.box(0, by + .19, L - (C.van ? -.005 : .0), w * .95, .12, .05, K); g.box(0, by + .02, L + .09, .42, .11, .02, 0xf1ead8); g.box(0, by + .2, -L - .02, .42, .11, .02, 0xf1ead8);
  for (const s of [-1, 1]) for (const z of [-wb, wb]) { g.cyl(s * (w - .07), .33, z, .37, .17, "x", 14, K); }
  for (const s of [-1, 1]) { l.box(s * w * .7, by + .17, L + .01, .3, .16, .05, 0xffe9b8); l.box(s * w * .74, by + .19, -L - .015, .26, .16, .05, 0xc01c10); }
  if (type === 'taxi') { l.box(0, 1.42, 0, .5, .16, .2, 0xffe08a); g.box(0, .62, 0, w * 2.03, .1, 2.6, K); } if (type === 'policia') { g.box(0, .58, 0, w * 2.03, .17, 3.4, 0x2a5a80); g.box(0, 1.41, 0, 1, .06, .22, K); }
  const r = { body: g.build(), lamp: l.build(), wb, w, L }; _cg[key] = r; return r;
}
let _wg = null; function wheelGeo() { if (_wg) return _wg; const g = new Geo(); g.cyl(0, 0, 0, .33, .2, 'x', 14, 0x191817); for (const s of [-1, 1]) { g.cyl(s * .1, 0, 0, .2, .03, 'x', 10, 0xa8a59c); g.cyl(s * .115, 0, 0, .07, .03, 'x', 6, 0x5a5854); g.box(s * .12, -.17, 0, .012, .34, .04, 0x5a5854); g.box(s * .12, -.02, 0, .012, .04, .34, 0x5a5854); } return _wg = g.build(); }
// ---------- zbrane ----------
function gunGeo(k) { // hlaven smeruje do +z
  const g = new Geo(), M = 0x54585e, D = 0x34373b, Wd = 0x7a4a28;
  if (k === 'bat') g.loft([[0, .02, .02], [.04, .024, .024], [.06, .015, .015], [.35, .018, .018], [.6, .032, .032], [.8, .034, .034], [.84, .02, .02]], 8, 0xb07840);
  if (k === 'pistol') { g.box(0, .02, .07, .026, .034, .2, M); g.box(0, .008, .06, .022, .014, .17, D); g.box(0, -.09, -.005, .024, .11, .045, 0x4a3222, { ao: .7 }); g.box(0, -.02, .05, .008, .03, .05, D); g.box(0, .054, .155, .006, .01, .012, D); g.cyl(0, .037, .175, .008, .02, 'z', 6, 0x0a0a0a); }
  if (k === 'shotgun') { g.cyl(-.012, .03, .34, .013, .56, 'z', 8, M); g.cyl(.012, .03, .34, .013, .56, 'z', 8, M); g.box(0, -.005, .22, .042, .032, .22, Wd); g.box(0, 0, .02, .036, .05, .16, D); g.box(0, -.05, -.13, .034, .075, .24, Wd); g.box(0, -.035, .0, .01, .03, .06, D); }
  if (k === 'smg') { g.box(0, 0, .06, .04, .055, .27, M); g.cyl(0, .025, .28, .011, .2, 'z', 8, D); g.cyl(0, .025, .24, .02, .1, 'z', 8, 0x3a3c40); g.box(0, -.18, .12, .024, .2, .042, D); g.box(0, -.1, -.03, .026, .11, .045, 0x4a3222); g.box(0, .01, -.17, .012, .02, .24, D); g.box(0, -.06, -.28, .02, .11, .02, D); }
  return g.build();
}
function armsGeo(sleeve, skin) { // predlaktie smeruje do +z, dlan v nule
  const g = new Geo(), s = g.p.length / 3; g.loft([[-.55, .062, .06], [-.3, .055, .053], [-.1, .044, .042], [-.085, .047, .045]], 9, sleeve); g.loft([[-.1, .032, .03], [-.04, .034, .028], [.02, .04, .026], [.05, .034, .024]], 8, skin); for (let k = 0; k < 4; k++) { const x = -.027 + k * .018; g.loft([[.03, .0095, .013, x, 0], [.065, .0095, .012, x, -.012], [.075, .009, .012, x, -.03], [.055, .009, .01, x, -.044]], 6, shade(skin, .97 - k * .03)); } g.loft([[-.03, .012, .013, .035, -.008], [.01, .011, .012, .05, -.018], [.04, .009, .01, .046, -.03]], 6, skin);
  for (const A of [g.p, g.n]) for (let k = 0; k < A.length; k += 3) { const y = A[k + 1], z = A[k + 2]; A[k + 1] = z; A[k + 2] = y; } for (let k = 0; k < g.i.length; k += 3) { const t = g.i[k]; g.i[k] = g.i[k + 1]; g.i[k + 1] = t; } return g.build();
}
