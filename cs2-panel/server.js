// CS2 Panel - live spectator panel fed by CS2 Game State Integration (GSI).
// No dependencies: node server.js   |   demo without CS2: node server.js --demo
const http = require('http');
const fs = require('fs');
const path = require('path');
const net = require('net');
const os = require('os');
const { execFile } = require('child_process');

const PORT = +process.env.PORT || 3000;
const TOKEN = process.env.TOKEN || 'cs2panel';
const NETCON_PORT = +process.env.NETCON || 2121;
const DEMO = process.argv.includes('--demo');

let state = null;
let lastUpdate = 0;
const clients = new Set();

// ---- headshot % (GSI gives only per-round headshots, so we add them up per round) ----
const totals = {};      // steamid -> { k, hs }  from finished rounds
let roundMax = {};      // steamid -> { k, hs }  in the current round
let lastRound = null;

function trackStats(s) {
  const round = s.map && s.map.round;
  if (round == null || !s.allplayers) return;
  if (lastRound != null && round < lastRound) { for (const k in totals) delete totals[k]; roundMax = {}; }
  if (lastRound != null && round > lastRound) {
    for (const [sid, m] of Object.entries(roundMax)) {
      const t = totals[sid] || (totals[sid] = { k: 0, hs: 0 });
      t.k += m.k; t.hs += m.hs;
    }
    roundMax = {};
  }
  lastRound = round;
  for (const [sid, p] of Object.entries(s.allplayers)) {
    const st = p.state || {};
    const m = roundMax[sid] || (roundMax[sid] = { k: 0, hs: 0 });
    m.k = Math.max(m.k, st.round_kills || 0);
    m.hs = Math.max(m.hs, st.round_killhs || 0);
  }
}

function headshots() {
  const out = {};
  const ids = new Set([...Object.keys(totals), ...Object.keys(roundMax)]);
  for (const sid of ids) {
    const k = (totals[sid]?.k || 0) + (roundMax[sid]?.k || 0);
    const hs = (totals[sid]?.hs || 0) + (roundMax[sid]?.hs || 0);
    out[sid] = k ? Math.round((hs / k) * 100) : null;
  }
  return out;
}

// ---- live push to the browser (Server-Sent Events) ----
function payload() {
  return JSON.stringify({ state, hs: headshots(), lastUpdate, netcon: netcon.ok, xdotool: hasXdotool, demo: DEMO });
}
function broadcast() {
  const msg = `data: ${payload()}\n\n`;
  for (const res of clients) res.write(msg);
}

function onState(s) {
  state = s;
  lastUpdate = Date.now();
  trackStats(s);
  broadcast();
}

// ---- camera switching: CS2 console over -netconport, fallback xdotool ----
const netcon = { sock: null, ok: false };
function netconConnect() {
  if (DEMO) return;
  const sock = net.connect(NETCON_PORT, '127.0.0.1');
  sock.on('connect', () => { netcon.sock = sock; netcon.ok = true; console.log(`[netcon] pripojené na port ${NETCON_PORT}`); broadcast(); });
  sock.on('data', () => {});
  sock.on('error', () => {});
  sock.on('close', () => {
    if (netcon.ok) { console.log('[netcon] odpojené'); }
    netcon.ok = false; netcon.sock = null; broadcast();
    setTimeout(netconConnect, 3000);
  });
}

let hasXdotool = false;
execFile('which', ['xdotool'], (err) => { hasXdotool = !err; });

const clean = (v) => String(v || '').replace(/["';\r\n\\]/g, '').slice(0, 64);

function spectate({ steamid, name, slot }) {
  if (DEMO) {
    const p = state?.allplayers?.[steamid];
    if (p) { state.player = { steamid, ...p, activity: 'playing' }; broadcast(); }
    return 'demo';
  }
  if (netcon.ok) {
    const cmds = [];
    if (/^\d{17}$/.test(String(steamid))) cmds.push(`spec_player_by_accountid ${BigInt(steamid) - 76561197960265728n}`);
    if (name) cmds.push(`spec_player "${clean(name)}"`);
    netcon.sock.write(cmds.join('\n') + '\n');
    return 'netcon';
  }
  if (hasXdotool && slot != null && /^\d$/.test(String(slot))) {
    execFile('xdotool', ['search', '--name', 'Counter-Strike 2', 'windowactivate', '--sync', 'key', String(slot)], () => {});
    return 'xdotool';
  }
  return 'none';
}

// ---- HTTP ----
function readBody(req, cb) {
  let body = '';
  req.on('data', (c) => { body += c; if (body.length > 2e6) req.destroy(); });
  req.on('end', () => { try { cb(JSON.parse(body)); } catch { cb(null); } });
}

const server = http.createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/gsi') {
    return readBody(req, (data) => {
      res.end('ok');
      if (!data || data.auth?.token !== TOKEN) return;
      delete data.auth; delete data.previously; delete data.added;
      onState(data);
    });
  }
  if (req.method === 'POST' && req.url === '/spec') {
    return readBody(req, (data) => {
      res.setHeader('Content-Type', 'application/json');
      res.end(JSON.stringify({ via: data ? spectate(data) : 'none' }));
    });
  }
  if (req.url === '/events') {
    res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache', Connection: 'keep-alive' });
    res.write(`data: ${payload()}\n\n`);
    clients.add(res);
    req.on('close', () => clients.delete(res));
    return;
  }
  if (req.url === '/' || req.url === '/index.html') {
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    return fs.createReadStream(path.join(__dirname, 'public', 'index.html')).pipe(res);
  }
  res.statusCode = 404; res.end();
});

setInterval(() => { for (const res of clients) res.write(': ping\n\n'); }, 15000);

server.listen(PORT, '0.0.0.0', () => {
  const ips = Object.values(os.networkInterfaces()).flat().filter((i) => i && i.family === 'IPv4' && !i.internal).map((i) => i.address);
  console.log('\n  CS2 Panel beží' + (DEMO ? ' (DEMO)' : ''));
  console.log(`  Na tomto PC:   http://localhost:${PORT}`);
  for (const ip of ips) console.log(`  Na mobile:     http://${ip}:${PORT}`);
  console.log('');
  netconConnect();
  if (DEMO) require('./demo')(onState, () => state);
});
