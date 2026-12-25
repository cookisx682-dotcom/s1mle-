// Simulovany den na svahu: 3x vlek hore, 3x zjazd dole, zastavky a sum GPS.
export function day(seed = 1, start = Date.UTC(2026, 11, 25, 9)) {
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647 - 0.5;
  const out = []; let t = start, x = 0, alt = 900, drift = 0;
  const truth = { max: 0, runs: 3, lifts: 3, dist: 0, drop: 0 };
  const put = (y, v) => {
    drift = drift * 0.97 + rnd() * 1.2; t += 1000;
    out.push({ t, c: { latitude: 49.05 + (x + rnd() * 2) / 111195, longitude: 19.6 + (y + rnd() * 2) / 72900, altitude: alt + drift, accuracy: 6, speed: Math.max(0, v + rnd() * 0.4) } });
  };
  const wait = s => { for (let i = 0; i < s; i++) put(0, 0); };
  wait(40);
  for (let r = 0; r < 3; r++) {
    for (let i = 0; i < 360; i++) { x += 4; alt += 0.9; put(60, 4.1); }
    wait(50);
    for (let d = 0, i = 0; d < 1440; i++) {
      const v = Math.min(3 + i * 0.4, 13 + r * 2 + 3 * Math.sin(i / 9));
      d += v; x -= v; alt -= v * 0.225; truth.dist += v; truth.max = Math.max(truth.max, v); truth.drop += v * 0.225;
      put(40 * Math.sin(i / 5), v);
    }
    wait(60);
  }
  return { fixes: out, truth };
}
// Zrychlenie: jazda 1 g so sumom, let ~0.1 g, dopad 2.5 g.
export function motion(air, { hz = 60, spike = false, land = 25 } = {}) {
  const s = [], step = 1000 / hz; let k = 7;
  const rnd = () => (k = (k * 16807) % 2147483647) / 2147483647 - 0.5;
  for (let t = step; t < 4000 + air * 1000; t += step) {
    const u = t - 2000;
    let m = 9.8 + rnd() * 5;
    if (u >= 0 && u < air * 1000) m = 1 + rnd() * 1.5;
    if (spike && Math.abs(u - air * 500) < 20) m = 7;
    if (u >= air * 1000 && u < air * 1000 + 120) m = land;
    s.push([t, m]);
  }
  return s;
}
