// Pravidlá šachu so superschopnosťami. Políčko = riadok * 8 + stĺpec, riadok 0 je hore (8. rad).
const POWERS = {
  blesk:    { name: 'Blesk',     group: 'Útok',    uses: 1, info: 'Zničí súperovho pešiaka.', ask: 'Vyber súperovho pešiaka.' },
  bomba:    { name: 'Bomba',     group: 'Útok',    uses: 1, info: 'Polož ju na prázdne políčko. Po 2 ťahoch súpera zničí všetko okolo, aj tvoje figúrky. Kráľ prežije.', ask: 'Vyber prázdne políčko.' },
  stit:     { name: 'Štít',      group: 'Obrana',  uses: 2, info: 'Tvoju figúrku sa 2 ťahy súpera nedá zobrať ani zničiť.', ask: 'Vyber svoju figúrku.' },
  mur:      { name: 'Múr',       group: 'Obrana',  uses: 2, info: 'Zablokuje prázdne políčko na 2 ťahy súpera. Zastaví aj šach.', ask: 'Vyber prázdne políčko.' },
  teleport: { name: 'Teleport',  group: 'Pohyb',   uses: 1, info: 'Presunie tvoju figúrku kamkoľvek na tvoju polovicu. Kráľ nemôže.', ask: 'Vyber figúrku na presun.', ask2: 'Vyber, kam sa má presunúť.' },
  vymena:   { name: 'Výmena',    group: 'Pohyb',   uses: 1, info: 'Dve tvoje figúrky si vymenia miesto, môže aj kráľ.', ask: 'Vyber prvú figúrku.', ask2: 'Vyber druhú figúrku.' },
  lad:      { name: 'Zmrazenie', group: 'Kontrola', uses: 1, info: 'Súperova figúrka sa 2 ťahy nepohne a neútočí. V ľade sa však nedá zobrať.', ask: 'Vyber súperovu figúrku.' },
  ozivenie: { name: 'Oživenie',  group: 'Kontrola', uses: 1, info: 'Vráti zobratú figúrku (okrem dámy) do tvojich prvých dvoch radov.', ask: 'Vyber figúrku na oživenie.', ask2: 'Vyber, kam ju vrátiť.' }
};

const other = c => c === 'w' ? 'b' : 'w';
const row = q => q >> 3, col = q => q & 7;
const at = (r, c) => r < 0 || c < 0 || r > 7 || c > 7 ? -1 : r * 8 + c;
const STRAIGHT = [[1, 0], [-1, 0], [0, 1], [0, -1]], DIAG = [[1, 1], [1, -1], [-1, 1], [-1, -1]];
const ALL8 = [...STRAIGHT, ...DIAG];
const HOPS = [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]];
const CORNERS = { w: { K: 63, Q: 56, king: 60 }, b: { K: 7, Q: 0, king: 4 } };

function newState(pickW, pickB) {
  const b = Array(64).fill(null);
  let id = 1;
  [...'rnbqkbnr'].forEach((t, i) => {
    b[i] = { c: 'b', t, id: id++ }; b[8 + i] = { c: 'b', t: 'p', id: id++ };
    b[48 + i] = { c: 'w', t: 'p', id: id++ }; b[56 + i] = { c: 'w', t, id: id++ };
  });
  const charge = l => Object.fromEntries(l.map(p => [p, POWERS[p].uses]));
  return { b, turn: 'w', castle: { w: { K: true, Q: true }, b: { K: true, Q: true } }, ep: -1, half: 0, n: 0,
    fx: [], tired: [], used: false, pw: { w: charge(pickW), b: charge(pickB) }, dead: { w: [], b: [] }, last: [], ev: [] };
}

const copy = s => ({ ...s, b: s.b.slice(), castle: { w: { ...s.castle.w }, b: { ...s.castle.b } }, fx: s.fx.slice(),
  tired: s.tired.slice(), pw: { w: { ...s.pw.w }, b: { ...s.pw.b } }, dead: { w: s.dead.w.slice(), b: s.dead.b.slice() }, ev: [] });

const wallAt = (s, q) => s.fx.some(f => f.k === 'mur' && f.q === q);
const safe = p => !!(p.sh || p.ice);
const kingOf = (s, c) => s.b.findIndex(p => p && p.c === c && p.t === 'k');

function attacked(s, q, by) {
  const r = row(q), c = col(q), dir = by === 'w' ? 1 : -1;
  const hit = (n, t) => { const p = n >= 0 && s.b[n]; return p && p.c === by && !p.ice && t.includes(p.t); };
  if (hit(at(r + dir, c - 1), 'p') || hit(at(r + dir, c + 1), 'p')) return true;
  if (HOPS.some(([a, b]) => hit(at(r + a, c + b), 'n'))) return true;
  if (ALL8.some(([a, b]) => hit(at(r + a, c + b), 'k'))) return true;
  for (const [dirs, types] of [[STRAIGHT, 'rq'], [DIAG, 'bq']])
    for (const [a, b] of dirs)
      for (let i = 1; ; i++) {
        const n = at(r + a * i, c + b * i);
        if (n < 0 || wallAt(s, n)) break;
        if (s.b[n]) { if (hit(n, types)) return true; break; }
      }
  return false;
}
const inCheck = (s, c) => attacked(s, kingOf(s, c), other(c));

function pseudo(s, q) {
  const p = s.b[q], out = [];
  if (!p || p.c !== s.turn || p.ice || s.tired.includes(q)) return out;
  const r = row(q), c = col(q), me = p.c;
  const free = n => n >= 0 && !s.b[n] && !wallAt(s, n);
  const takes = n => n >= 0 && s.b[n] && s.b[n].c !== me && s.b[n].t !== 'k' && !safe(s.b[n]);
  const add = (to, x) => out.push({ from: q, to, ...x });
  if (p.t === 'p') {
    const d = me === 'w' ? -1 : 1, end = me === 'w' ? 0 : 7;
    const go = (to, x) => row(to) === end ? [...'qrbn'].forEach(t => add(to, { promo: t })) : add(to, x);
    if (free(at(r + d, c))) {
      go(at(r + d, c));
      if (r === (me === 'w' ? 6 : 1) && free(at(r + 2 * d, c))) add(at(r + 2 * d, c), { dbl: true });
    }
    for (const e of [-1, 1]) {
      const n = at(r + d, c + e);
      if (takes(n)) go(n);
      else if (n >= 0 && n === s.ep && free(n) && takes(at(r, c + e)) && s.b[at(r, c + e)].t === 'p') add(n, { epq: at(r, c + e) });
    }
  } else if (p.t === 'n' || p.t === 'k') {
    for (const [a, b] of p.t === 'n' ? HOPS : ALL8) { const n = at(r + a, c + b); if (free(n) || takes(n)) add(n); }
    const k = CORNERS[me];
    if (p.t === 'k' && q === k.king && !attacked(s, q, other(me)))
      for (const [side, step] of [['K', 1], ['Q', -1]]) {
        const rook = s.b[k[side]];
        if (!s.castle[me][side] || !rook || rook.ice || s.tired.includes(k[side])) continue;
        let ok = true;
        for (let n = q + step; n !== k[side]; n += step) if (!free(n)) ok = false;
        if (ok && !attacked(s, q + step, other(me))) add(q + 2 * step, { rook: [k[side], q + step] });
      }
  } else {
    for (const [a, b] of p.t === 'r' ? STRAIGHT : p.t === 'b' ? DIAG : ALL8)
      for (let i = 1; ; i++) {
        const n = at(r + a * i, c + b * i);
        if (free(n)) { add(n); continue; }
        if (takes(n)) add(n);
        break;
      }
  }
  return out;
}

function kill(s, q, how) {
  const p = s.b[q];
  s.dead[p.c].push(p.t); s.b[q] = null; s.half = 0;
  s.ev.push({ k: how, q });
}
function fixCastle(s) {
  for (const c of 'wb') for (const side of 'KQ') {
    const k = s.b[CORNERS[c].king], r = s.b[CORNERS[c][side]];
    if (!(k && k.t === 'k' && k.c === c && r && r.t === 'r' && r.c === c)) s.castle[c][side] = false;
  }
}

// Vykoná ťah a uzavrie kolo: odpočíta efekty a odpáli bomby.
function play(s0, m) {
  const s = copy(s0), me = s.turn, p = s.b[m.from];
  s.half++;
  if (s.b[m.to]) kill(s, m.to, 'take');
  if (m.epq !== undefined) kill(s, m.epq, 'take');
  if (p.t === 'p') s.half = 0;
  s.b[m.from] = null;
  s.b[m.to] = m.promo ? { ...p, t: m.promo } : p;
  if (m.rook) { s.b[m.rook[1]] = s.b[m.rook[0]]; s.b[m.rook[0]] = null; }
  s.ep = m.dbl ? (m.from + m.to) / 2 : -1;
  s.last = [m.from, m.to];
  const boom = [];
  s.fx = s.fx.map(f => f.by === me ? f : { ...f, n: f.n - 1 }).filter(f => {
    if (f.n <= 0 && f.k === 'bomba') boom.push(f.q);
    return f.n > 0;
  });
  for (const q of boom) {
    s.ev.push({ k: 'boom', q });
    for (const [a, b] of [[0, 0], ...ALL8]) {
      const n = at(row(q) + a, col(q) + b), v = n >= 0 && s.b[n];
      if (v && v.t !== 'k' && !safe(v)) kill(s, n, 'burn');
    }
  }
  s.b.forEach((v, q) => {
    if (v && v.sh && v.c !== me) s.b[q] = { ...v, sh: v.sh - 1 };
    if (v && v.ice && v.c === me) s.b[q] = { ...v, ice: v.ice - 1 };
  });
  fixCastle(s);
  s.tired = []; s.used = false; s.turn = other(me); s.n++;
  return s;
}

const legalFrom = (s, q) => pseudo(s, q).filter(m => !inCheck(play(s, m), s.turn));
const hasMove = s => s.b.some((p, q) => p && p.c === s.turn && pseudo(s, q).some(m => !inCheck(play(s, m), s.turn)));

function usePower(s0, a) {
  const s = copy(s0), me = s.turn;
  s.pw[me][a.id]--; s.used = true;
  const p = s.b[a.to];
  if (a.id === 'blesk') kill(s, a.to, 'zap');
  if (a.id === 'bomba' || a.id === 'mur') s.fx.push({ k: a.id, q: a.to, by: me, n: 2 });
  if (a.id === 'stit') s.b[a.to] = { ...p, sh: 2 };
  if (a.id === 'lad') s.b[a.to] = { ...p, ice: 2 };
  if (a.id === 'teleport' || a.id === 'vymena') {
    s.b[a.to] = s.b[a.from]; s.b[a.from] = p; s.tired = p ? [a.from, a.to] : [a.to];
  }
  if (a.id === 'ozivenie') {
    s.dead[me].splice(s.dead[me].indexOf(a.from), 1);
    s.b[a.to] = { c: me, t: a.from, id: 100 + s.n }; s.tired = [a.to];
  }
  if (!s.ev.length) s.ev.push({ k: a.id, q: a.to });
  s.half = 0;
  fixCastle(s);
  return s;
}

function rawActions(s, id) {
  const me = s.turn, out = [], half = q => me === 'w' ? row(q) > 3 : row(q) < 4;
  const pawnOk = (p, q) => p.t !== 'p' || (row(q) > 0 && row(q) < 7);
  const mine = [], foes = [], empty = [];
  s.b.forEach((p, q) => p ? (p.c === me ? mine : foes).push(q) : !s.fx.some(f => f.q === q) && empty.push(q));
  if (id === 'blesk') foes.forEach(q => s.b[q].t === 'p' && !safe(s.b[q]) && out.push({ id, to: q }));
  if (id === 'bomba' || id === 'mur') empty.forEach(q => out.push({ id, to: q }));
  if (id === 'stit') mine.forEach(q => s.b[q].t !== 'k' && !safe(s.b[q]) && out.push({ id, to: q }));
  if (id === 'lad') foes.forEach(q => s.b[q].t !== 'k' && !safe(s.b[q]) && out.push({ id, to: q }));
  if (id === 'teleport') for (const from of mine) if (s.b[from].t !== 'k' && !s.b[from].ice)
    for (const to of empty) if (half(to) && pawnOk(s.b[from], to)) out.push({ id, from, to });
  if (id === 'vymena') for (const from of mine) for (const to of mine)
    if (s.b[from].t !== s.b[to].t && !s.b[from].ice && !s.b[to].ice && pawnOk(s.b[from], to) && pawnOk(s.b[to], from)) out.push({ id, from, to });
  if (id === 'ozivenie') for (const from of new Set(s.dead[me])) if (from !== 'q')
    for (const to of empty) if ((me === 'w' ? row(to) > 5 : row(to) < 2) && pawnOk({ t: from }, to)) out.push({ id, from, to });
  return out;
}
// Schopnosť nesmie sama dať šach a po nej musí zostať platný ťah.
function allowed(s, a) {
  const n = usePower(s, a);
  return !inCheck(n, other(s.turn)) && hasMove(n);
}
const canUse = (s, id) => !s.used && s.pw[s.turn][id] > 0;
const actions = (s, id) => canUse(s, id) ? rawActions(s, id).filter(a => allowed(s, a)) : [];
const canSave = s => Object.keys(s.pw[s.turn]).some(id => canUse(s, id) && rawActions(s, id).some(a => allowed(s, a)));

function status(s) {
  const check = inCheck(s, s.turn);
  if (!hasMove(s)) return canSave(s) ? { check, save: true } : { check, over: check ? 'mat' : 'pat' };
  if (s.half >= 100) return { check, over: '50' };
  const rest = s.b.filter(p => p && p.t !== 'k');
  const revive = 'wb'.split('').some(c => s.pw[c].ozivenie > 0 && s.dead[c].some(t => t !== 'q'));
  if (!revive && (!rest.length || (rest.length === 1 && 'bn'.includes(rest[0].t)))) return { check, over: 'malo' };
  return { check };
}
const keyOf = s => JSON.stringify([s.b.map(p => p ? p.c + p.t + (p.sh || 0) + (p.ice || 0) : 0), s.turn, s.castle, s.ep, s.fx, s.pw]);

if (typeof module !== 'undefined') module.exports = { POWERS, newState, legalFrom, play, usePower, actions, status, inCheck, kingOf, keyOf, other };
