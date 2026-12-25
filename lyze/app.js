import { JumpDetector, jumpFromAir, makePoint, analyze, liveState, toGPX } from './core.js';
import * as store from './store.js';
import { drawTrack, drawAltitude, replay, timeAt, at, shareImage } from './draw.js';
import { Scene, JumpView, still } from './scene.js';

const $ = id => document.getElementById(id);
const screens = ['home', 'live', 'detail', 'test'];
const hero = new Scene($('hero'));
const show = id => { stopReplay(); id === 'home' ? hero.start() : hero.stop(); for (const s of screens) $(s).hidden = s !== id; scrollTo(0, 0); };

const dec = (x, d = 1) => x.toFixed(d).replace('.', ',');
const kmh = v => String(Math.round(v * 3.6));
const dur = ms => {
  const s = Math.max(0, Math.floor(ms / 1000)), h = Math.floor(s / 3600), z = x => String(x).padStart(2, '0');
  return h ? `${h}:${z(Math.floor(s / 60) % 60)}:${z(s % 60)}` : `${Math.floor(s / 60)}:${z(s % 60)}`;
};
const time = t => new Date(t).toLocaleTimeString('sk', { hour: 'numeric', minute: '2-digit' });
const dayName = t => { const s = new Date(t).toLocaleDateString('sk', { weekday: 'long', day: 'numeric', month: 'long' }); return s[0].toUpperCase() + s.slice(1); };
const word = (n, a, b, c) => `${n} ${n === 1 ? a : n > 1 && n < 5 ? b : c}`;
const statsHTML = a => a.map(([k, v, u]) => `<div><dt>${k}</dt><dd>${v}${u ? ` <small>${u}</small>` : ''}</dd></div>`).join('');
const list = s => [
  ['Najvyššia rýchlosť', kmh(s.max), 'km/h'], ['Najvyšší skok', s.bestH ? dec(s.bestH) : '–', s.bestH ? 'm' : ''],
  ['Vzdialenosť', dec(s.dist / 1000), 'km'], ['Čas jazdy', dur(s.moving), ''],
  ['Najdlhší skok', s.bestLen ? dec(s.bestLen) : '–', s.bestLen ? 'm' : ''], ['Zjazdy', String(s.runs.length ?? s.runs), ''],
];
const summary = s => ({ time: s.time, moving: s.moving, dist: s.dist, drop: s.drop, max: s.max, avg: s.avg, bestH: s.bestH, bestLen: s.bestLen, bestAir: s.bestAir, runs: s.runs.length, jumps: s.jumps.length });

function ask(title, text, yes) {
  $('askT').textContent = title; $('askP').textContent = text; $('askYes').textContent = yes;
  const d = $('ask'); d.returnValue = 'no'; d.showModal();
  return new Promise(r => d.addEventListener('close', () => r(d.returnValue === 'yes'), { once: true }));
}

/* ---------- senzory ---------- */
async function motionAllowed() { // musi sa volat priamo z tuknutia
  if (!window.DeviceMotionEvent) return false;
  if (!DeviceMotionEvent.requestPermission) return true;
  try { return await DeviceMotionEvent.requestPermission() === 'granted'; } catch { return false; }
}
const reader = fn => e => {
  const a = e.accelerationIncludingGravity;
  if (a && a.x != null) fn(e.timeStamp, Math.hypot(a.x, a.y, a.z));
};

/* ---------- jazda ---------- */
let R = null; // prebiehajuca jazda
let wake = null;

async function keepAwake() {
  if (!R || document.hidden || (wake && !wake.released)) return;
  try { wake = await navigator.wakeLock.request('screen'); } catch { wake = null; }
  // Appky na ploche maju funkcny Wake Lock az od iOS 18.4.
  const v = navigator.userAgent.match(/OS (\d+)_(\d+)/), old = v && navigator.standalone && +v[1] + v[2] / 100 < 18.04;
  R && (R.noWake = !wake || !!old);
  messages();
}
function messages() {
  if (!R) return;
  const m = [];
  if (R.gpsErr) m.push(R.gpsErr);
  if (R.noWake) m.push('Displej by mohol zhasnúť. V Nastaveniach, Displej a jas, daj Uzamykanie na Nikdy.');
  if (R.noMotion) m.push('Skoky sa nemerajú, chýba povolenie na pohyb.');
  if (R.saveErr) m.push('Jazda sa nedá uložiť. Uvoľni miesto v telefóne.');
  $('liveMsg').textContent = m.join(' ');
}

function begin(old, motionOK) {
  R = { id: old?.id ?? Date.now(), pts: old?.pts ?? [], jumps: old?.jumps ?? [], noMotion: !motionOK };
  R.s = analyze(R.pts, R.jumps);
  R.watch = navigator.geolocation.watchPosition(onFix, onGpsError, { enableHighAccuracy: true, maximumAge: 0, timeout: 30000 });
  const det = new JumpDetector(j => {
    const p = R.pts.at(-1), end = Date.now() - (performance.now() - j.end);
    if (!p || end - p.t > 10000 || !(p.v >= 2)) return; // stojis, spadol telefon a podobne
    const k = { t: Math.round(end), ...jumpFromAir(j.air, p.v), v: p.v, g: j.g, lat: p.lat, lon: p.lon };
    R.jumps.push(k); refresh();
  });
  R.motion = reader((t, m) => { R.lastMotion = t; det.push(t, m); });
  if (motionOK) addEventListener('devicemotion', R.motion);
  R.t1 = setInterval(tick, 1000); R.t2 = setInterval(persist, 20000);
  R.t3 = setTimeout(() => { if (R && !R.lastMotion) { R.noMotion = true; messages(); } }, 4000);
  show('live'); messages(); refresh(); tick(); keepAwake();
  navigator.storage?.persist?.().catch(() => {});
}
function onFix(e) {
  if (!R) return;
  R.fixAt = Date.now(); R.gpsErr = ''; messages();
  const p = makePoint(R.pts.at(-1), Math.round(e.timestamp), e.coords);
  if (p) R.pts.push(p);
  R.weak = !(e.coords.accuracy <= 50);
}
function onGpsError(e) {
  if (!R) return;
  if (e.code === 1) R.gpsErr = 'GPS je zakázané. Povoľ ho v Nastaveniach, Súkromie, Lokalizačné služby, Webové stránky Safari.';
  messages();
}
function tick() {
  if (!R) return;
  const p = R.pts.at(-1), fresh = p && Date.now() - p.t < 6000;
  const names = { gps: 'Hľadám GPS', stand: 'Stojíš', lift: 'Vlek', ride: 'Jazda' };
  $('state').textContent = fresh ? names[liveState(R.pts.slice(-40))] : R.weak ? 'Slabé GPS' : names.gps;
  $('speed').textContent = fresh && p.v != null ? kmh(p.v) : '–';
  $('speed').classList.toggle('none', $('speed').textContent === '–');
  const c = dur(Date.now() - R.id); $('clock').textContent = c; $('pClock').textContent = c;
  if ((R.n = (R.n ?? 0) + 1) % 5 === 0) refresh();
}
function refresh() {
  const s = R.s = analyze(R.pts, R.jumps);
  $('liveStats').innerHTML = statsHTML(list(s));
  if (!$('live').hidden && $('pocket').hidden) drawTrack($('liveTrack'), R.pts, s);
  const j = s.jumps.at(-1);
  $('pMax').textContent = `max ${kmh(s.max)} km/h`;
  $('pJump').textContent = j ? `skok ${dec(j.h)} m, ${dec(j.air)} s` : '';
}
async function persist(done = false) {
  const r = R; if (!r) return;
  if (done) r.s = analyze(r.pts, r.jumps);
  try { await store.save({ id: r.id, active: !done, ...summary(r.s) }, { pts: r.pts, jumps: r.jumps }); r.saveErr = false; }
  catch { r.saveErr = true; }
  if (R) messages();
  return !r.saveErr;
}
async function finish() {
  if (!await ask('Ukončiť jazdu?', 'Uloží sa do tvojich jázd.', 'Ukončiť')) return;
  clearInterval(R.t2);
  const before = (await store.list().catch(() => [])).filter(r => !r.active);
  if (!await persist(true)) { R.t2 = setInterval(persist, 20000); return; }
  navigator.geolocation.clearWatch(R.watch); removeEventListener('devicemotion', R.motion);
  clearInterval(R.t1); clearTimeout(R.t3);
  const id = R.id, now = summary(R.s); R = null; wake?.release?.().catch(() => {}); wake = null;
  await open(id); celebrate(now, before);
}

async function start(old) {
  const ok = motionAllowed(); // pred kazdym await, iPhone to inak odmietne
  $('startMsg').textContent = '';
  if (!navigator.geolocation || !isSecureContext) { $('startMsg').textContent = 'Tento prehliadač nemá GPS. Otvor Svah v Safari cez https.'; return; }
  $('start').disabled = true;
  try { begin(old, await ok); } finally { $('start').disabled = false; }
}
$('start').onclick = () => start();
$('stop').onclick = finish;
document.addEventListener('visibilitychange', () => { document.hidden || $('home').hidden ? hero.stop() : hero.start(); if (!R) return; if (document.hidden) persist(); else { keepAwake(); refresh(); } });

/* ---------- rezim do vrecka ---------- */
let hold;
$('lock').onclick = () => { $('pocket').hidden = false; };
const release = () => { clearTimeout(hold); $('unlock').classList.remove('on'); };
$('unlock').addEventListener('pointerdown', () => {
  $('unlock').classList.add('on');
  hold = setTimeout(() => { release(); $('pocket').hidden = true; if (R) refresh(); }, 1000);
});
for (const e of ['pointerup', 'pointercancel', 'pointerleave']) $('unlock').addEventListener(e, release);
$('unlock').addEventListener('keydown', e => { if (e.key === 'Enter') { $('pocket').hidden = true; if (R) refresh(); } });
$('pocket').addEventListener('touchstart', e => e.preventDefault(), { passive: false });
$('pocket').addEventListener('contextmenu', e => e.preventDefault());

/* ---------- domov ---------- */
async function home() {
  show('home'); stopTest();
  $('install').hidden = !!(navigator.standalone || matchMedia('(display-mode: standalone)').matches);
  let all;
  try { all = await store.list(); } catch { $('rides').innerHTML = '<p class="empty">Jazdy sa nedajú načítať. V súkromnom okne Safari ukladanie nefunguje.</p>'; return; }
  const old = all.find(r => r.active), done = all.filter(r => !r.active);
  $('unfinished').hidden = !old;
  if (old) {
    $('unfinishedText').textContent = `${dayName(old.id)} o ${time(old.id)}, ${dec(old.dist / 1000)} km`;
    let tr = null; store.track(old.id).then(x => tr = x);
    $('resume').onclick = () => { if (tr) start(tr); };
    $('closeOld').onclick = async () => { await store.save({ id: old.id, active: false, ...summary(analyze(tr.pts, tr.jumps)) }, { pts: tr.pts, jumps: tr.jumps }); home(); };
  }
  const best = k => done.reduce((m, r) => Math.max(m, r[k] || 0), 0);
  $('records').hidden = !done.length;
  $('recordList').innerHTML = statsHTML([
    ['Rýchlosť', kmh(best('max')), 'km/h'], ['Výška skoku', best('bestH') ? dec(best('bestH')) : '–', best('bestH') ? 'm' : ''],
    ['Dĺžka skoku', best('bestLen') ? dec(best('bestLen')) : '–', best('bestLen') ? 'm' : ''], ['Najviac za deň', dec(best('dist') / 1000), 'km'],
  ]);
  $('rides').innerHTML = done.length ? done.map(r => `<button class="item" data-id="${r.id}"><span><b>${dayName(r.id)}</b><span>${time(r.id)}, ${word(r.runs, 'zjazd', 'zjazdy', 'zjazdov')}, ${word(r.jumps, 'skok', 'skoky', 'skokov')}</span></span><span class="num"><b>${kmh(r.max)} km/h</b><span>${dec(r.dist / 1000)} km</span></span></button>`).join('')
    : '<p class="empty">Zatiaľ žiadna jazda. Na svahu ťukni na Štart, potom Do vrecka a choď.</p>';
}
$('rides').onclick = e => { const b = e.target.closest('[data-id]'); if (b) open(+b.dataset.id); };
document.querySelectorAll('[data-go]').forEach(b => b.onclick = () => b.dataset.go === 'home' ? home() : show(b.dataset.go));

/* ---------- detail ---------- */
let D = null;
async function open(id) {
  const tr = await store.track(id); if (!tr) return home();
  const s = analyze(tr.pts, tr.jumps), pts = tr.pts;
  D = { id, pts, s, title: dayName(id), sub: `${time(id)}, spolu ${dur(s.time)}` };
  show('detail');
  $('dTitle').textContent = D.title;
  $('dSub').textContent = D.sub + (s.lost > 60000 ? `, bez GPS ${dur(s.lost)}` : '');
  $('dStats').innerHTML = statsHTML([...list(s), ['Priemerná rýchlosť', kmh(s.avg), 'km/h'], ['Prevýšenie dole', String(Math.round(s.drop)), 'm']]);
  $('legendMax').textContent = `${kmh(Math.max(s.max, 5))} km/h`;
  $('jumpSec').hidden = !s.jumps.length; $('runSec').hidden = !s.runs.length;
  $('dJumps').innerHTML = s.jumps.map((j, i) => `<button class="item num" data-jump="${i}"><span><b>${dec(j.h)} m vysoký</b><span>${time(j.t)}, pri ${kmh(j.v)} km/h</span></span><span><b>${dec(j.len)} m</b><span>${dec(j.air)} s vo vzduchu</span></span></button>`).join('');
  $('dRuns').innerHTML = s.runs.map((r, i) => `<div class="item num"><span><b>${i + 1}. zjazd</b><span>${time(pts[r.a].t)}, trval ${dur(r.time)}</span></span><span><b>${kmh(r.max)} km/h</b><span>${dec(r.dist / 1000)} km, ${Math.round(r.dh)} m dole</span></span></div>`).join('');
  $('play').hidden = pts.length < 10;
  paint(null);
  const d = D; shareImage(D.title, D.sub, list(s), pts, s).then(b => d.img = b); // vopred, aby zdielanie slo hned po tuknuti
}
function paint(i) {
  drawTrack($('dTrack'), D.pts, D.s, i);
  $('profile').hidden = false;
  const alt = drawAltitude($('dAlt'), D.pts, D.s, i);
  $('profile').hidden = !alt;
  if (alt) $('scrub').textContent = i == null ? 'Potiahni prstom po grafe' : `${time(D.pts[i].t)}, ${Math.round(alt[i])} m, ${kmh(D.pts[i].v ?? 0)} km/h`;
}
for (const e of ['pointerdown', 'pointermove']) $('dAlt').addEventListener(e, ev => {
  if (D) stopReplay(), paint(timeAt($('dAlt'), D.pts, ev.clientX - $('dAlt').getBoundingClientRect().left));
});
addEventListener('resize', () => { if (!$('detail').hidden && D && !play) paint(null); if (!$('live').hidden && R) refresh(); });

/* ---------- prehratie jazdy ---------- */
let play = null;
function stopReplay() {
  if (!play) return;
  cancelAnimationFrame(play.id); play = null; $('hud').textContent = ''; $('play').textContent = 'Prehrať';
  if (D && !$('detail').hidden) paint(null);
}
$('play').onclick = () => {
  if (play) return stopReplay();
  // Statie vynechame, vlek zrychlime, zvysok ide rovnomerne.
  const { pts, s } = D, at0 = new Float64Array(pts.length), lift = new Uint8Array(pts.length);
  s.lifts.forEach(l => lift.fill(1, l.a, l.b + 1));
  for (let i = 1; i < pts.length; i++) {
    const dt = pts[i].t - pts[i - 1].t;
    at0[i] = at0[i - 1] + (dt > 15000 ? 0 : pts[i].v > 0.8 ? dt * (lift[i] ? 0.12 : 1) : 0);
  }
  const total = at0.at(-1); if (!total) return;
  const secs = Math.min(30, Math.max(12, total / 12000)), jumps = s.jumps.map(j => at(pts, j.t));
  const shot = replay($('dTrack'), pts, s);
  let i = 0, t0, hit = -1, last = null, flip = false; play = {}; $('play').textContent = 'Zastaviť';
  $('dTrack').scrollIntoView({ block: 'center', behavior: still() ? 'auto' : 'smooth' });
  const frame = now => {
    t0 ??= now; const k = (now - t0) / 1000 / secs, from = i;
    if (k >= 1) return stopReplay();
    while (i < pts.length - 1 && at0[i + 1] <= k * total) i++;
    const n = jumps.findIndex(j => j > from && j <= i); if (n >= 0) { hit = now; last = s.jumps[n]; }
    const dx = pts[i].lon - pts[Math.max(0, i - 4)].lon; if (Math.abs(dx) > 2e-5) flip = dx < 0;
    const pulse = hit > 0 && now - hit < 1400 ? Math.max(0.01, (now - hit) / 1400) : 0;
    shot(i, pulse, flip); drawAltitude($('dAlt'), pts, s, i);
    $('hud').innerHTML = `<span>${kmh(pts[i].v ?? 0)} km/h</span><span>${pulse ? `skok ${dec(last.h)} m` : lift[i] ? 'vlek' : pts[i].alt == null ? '' : `${Math.round(pts[i].alt)} m n. m.`}</span>`;
    play.id = requestAnimationFrame(frame);
  };
  play.id = requestAnimationFrame(frame);
};

/* ---------- skok zblizka ---------- */
let jv = null;
$('dJumps').onclick = e => {
  const b = e.target.closest('[data-jump]'); if (!b) return;
  stopReplay(); const j = D.s.jumps[+b.dataset.jump]; $('jumpView').hidden = false;
  const put = p => { $('jStats').innerHTML = statsHTML([['Výška', dec(p >= 0.5 ? j.h : 4 * j.h * p * (1 - p)), 'm'], ['Dĺžka', dec(j.len * p), 'm'], ['Vo vzduchu', dec(j.air * p), 's']]); };
  put(0); jv = new JumpView($('jCanvas'), j, put); jv.play(); $('jAgain').focus();
};
$('jAgain').onclick = () => jv.play();
$('jClose').onclick = () => { jv.stop(); $('jumpView').hidden = true; };

/* ---------- rekord ---------- */
let party = null;
function celebrate(now, before) {
  const best = k => before.reduce((m, r) => Math.max(m, r[k] || 0), 0);
  const all = [['max', 'Najvyššia rýchlosť', 'km/h', v => Math.round(v * 3.6), 0], ['bestH', 'Najvyšší skok', 'm', v => +v.toFixed(1), 1],
    ['bestLen', 'Najdlhší skok', 'm', v => +v.toFixed(1), 1], ['dist', 'Najviac za deň', 'km', v => +(v / 1000).toFixed(1), 1]]
    .map(([k, name, unit, f, d]) => ({ name, unit, d, v: f(now[k]), old: f(best(k)) })).filter(r => r.v > r.old);
  if (!all.length) return;
  const [r, ...rest] = all, first = !before.length;
  $('partyT').textContent = first ? 'Prvé rekordy' : 'Nový rekord';
  $('partyK').textContent = r.name; $('partyU').textContent = r.unit;
  $('partyOld').textContent = r.old ? `Predtým ${dec(r.old, r.d)} ${r.unit}` : '';
  $('partyMore').innerHTML = rest.map(x => `<div class="item num"><span>${x.name}</span><b>${dec(x.v, x.d)} ${x.unit}</b></div>`).join('');
  $('party').hidden = false; party = new Scene($('pCanvas'), { snow: 220, level: 0.6 }); party.start(); $('partyOk').focus();
  const t0 = performance.now();
  const up = t => { const k = still() ? 1 : Math.min(1, Math.max(0, (t - t0) / 1300)); $('partyV').textContent = dec(r.v * (1 - (1 - k) ** 3), r.d); if (k < 1) requestAnimationFrame(up); };
  up(t0);
}
$('partyOk').onclick = () => { party.stop(); $('party').hidden = true; };

async function give(blob, name) {
  const f = new File([blob], name, { type: blob.type });
  if (navigator.canShare?.({ files: [f] })) {
    try { await navigator.share({ files: [f] }); return; } catch (e) { if (e.name === 'AbortError') return; }
  }
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
const stamp = () => { const d = new Date(D.id); return `svah-${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
$('share').onclick = () => D.img && give(D.img, `${stamp()}.png`);
$('gpx').onclick = () => give(new Blob([toGPX(D.title, D.pts)], { type: 'application/gpx+xml' }), `${stamp()}.gpx`);
$('del').onclick = async () => { if (await ask('Vymazať jazdu?', 'Už sa nedá vrátiť.', 'Vymazať')) { await store.remove(D.id); home(); } };

/* ---------- skuska skoku ---------- */
let testFn = null;
function stopTest() { if (testFn) removeEventListener('devicemotion', testFn); testFn = null; $('tStart').hidden = false; $('tMsg').textContent = ''; $('tH').textContent = '–'; $('tH').classList.add('none'); }
$('tStart').onclick = async () => {
  if (!await motionAllowed()) { $('tMsg').textContent = 'Senzor je zakázaný. Zavri Svah, otvor ho znova a daj Povoliť.'; return; }
  let seen = false;
  const det = new JumpDetector(j => { $('tH').classList.remove('none'); $('tH').textContent = Math.round(jumpFromAir(j.air).h * 100); $('tMsg').textContent = `Vo vzduchu ${dec(j.air, 2)} s. Skús znova.`; });
  testFn = reader((t, m) => { if (!seen) { seen = true; $('tMsg').textContent = 'Senzor beží. Vyskoč.'; } det.push(t, m); });
  addEventListener('devicemotion', testFn); $('tStart').hidden = true; $('tMsg').textContent = 'Čakám na senzor';
};

if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
home();
