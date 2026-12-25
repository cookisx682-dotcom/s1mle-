import test from 'node:test';
import assert from 'node:assert/strict';
import { JumpDetector, jumpFromAir, makePoint, analyze, liveState, toGPX } from '../core.js';
import { day, motion } from './sim.mjs';

const detect = s => { const j = []; const d = new JumpDetector(x => j.push(x)); s.forEach(([t, m]) => d.push(t, m)); return j; };
const near = (a, b, tol) => assert.ok(Math.abs(a - b) <= tol, `${a} != ${b} ±${tol}`);
const load = d => { const p = []; for (const f of d.fixes) { const q = makePoint(p.at(-1), f.t, f.c); if (q) p.push(q); } return p; };

test('dlzka letu sedi', () => {
  for (const air of [0.35, 0.6, 1, 1.8]) for (const hz of [50, 60, 100]) {
    const j = detect(motion(air, { hz })); assert.equal(j.length, 1); near(j[0].air, air, 0.04);
  }
});
test('kratky otras v lete skok nerozdeli', () => { const j = detect(motion(1, { spike: true })); assert.equal(j.length, 1); near(j[0].air, 1, 0.04); });
test('bez dopadu, drobny hrbol a odlahcenie v obluku nie su skok', () => {
  assert.equal(detect(motion(0.8, { land: 10 })).length, 0);
  assert.equal(detect(motion(0.15)).length, 0);
  const turn = []; for (let t = 0; t < 8000; t += 16) turn.push([t, 9.8 + 5.8 * Math.sin(t / 250)]);
  assert.equal(detect(turn).length, 0);
});
test('vyska skoku', () => { const j = jumpFromAir(1, 10); near(j.h, 1.226, 0.001); near(j.len, 10, 1e-9); });
test('den na svahu: zjazdy, vleky, max, vzdialenost', () => {
  for (let seed = 1; seed <= 20; seed++) {
    const d = day(seed), p = load(d), a = analyze(p);
    assert.equal(a.runs.length, 3); assert.equal(a.lifts.length, 3);
    near(a.max, d.truth.max, 0.5); near(a.drop, d.truth.drop, 40);
  }
});
test('skok na vleku sa nerata', () => {
  const p = load(day()), a = analyze(p), at = s => ({ t: p[(s.a + s.b) >> 1].t, ...jumpFromAir(0.5, 5) });
  assert.equal(analyze(p, [at(a.lifts[0]), at(a.runs[0])]).jumps.length, 1);
});
test('zly GPS bod nespravi rekord', () => {
  const p = load(day()), m = analyze(p).max; p[500].v = 50; assert.equal(analyze(p).max, m);
  assert.equal(makePoint(null, 0, { latitude: 1, longitude: 1, accuracy: 200 }), null);
});
test('vypadok sa nerata do vzdialenosti', () => {
  const c = { latitude: 49, longitude: 19, altitude: 800, accuracy: 5, speed: 10 };
  const a = analyze([makePoint(null, 0, c), makePoint(null, 60000, { ...c, latitude: 49.01 })]);
  assert.equal(a.dist, 0); assert.equal(a.lost, 60000);
});
test('aktualny stav', () => {
  const p = load(day()); assert.equal(liveState([]), 'gps'); assert.equal(liveState(p.slice(0, 30)), 'stand');
  assert.equal(liveState(p.slice(0, 200)), 'lift'); assert.equal(liveState(p.slice(0, 520)), 'ride');
});
test('prazdna jazda a GPX', () => { assert.equal(analyze([]).max, 0); assert.match(toGPX('a & b', load(day()).slice(0, 3)), /a &amp; b[\s\S]*<ele>/); });
test('cely den sa prerata rychlo', () => {
  const p = []; for (let i = 0; i < 8; i++) p.push(...load(day(i + 1, 1e12 + i * 3e6)));
  const t = performance.now(); analyze(p); assert.ok(performance.now() - t < 200);
});
