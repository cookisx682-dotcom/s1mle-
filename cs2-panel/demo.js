// Fake match data so the panel can be tried without CS2 running.
module.exports = function startDemo(onState, getState) {
  const rifles = { CT: ['weapon_m4a1_silencer', 'weapon_m4a1', 'weapon_famas', 'weapon_awp'], T: ['weapon_ak47', 'weapon_galilar', 'weapon_ak47', 'weapon_awp'] };
  const pistols = { CT: ['weapon_usp_silencer', 'weapon_fiveseven', 'weapon_p250'], T: ['weapon_glock', 'weapon_tec9', 'weapon_deagle'] };
  const nades = ['weapon_smokegrenade', 'weapon_flashbang', 'weapon_hegrenade', 'weapon_molotov', 'weapon_incgrenade'];
  const names = { CT: ['Vortex', 'kubko', 'Riftz', 'Nomad', 'echo'], T: ['Sparrow', 'tomi', 'Blaze', 'Kestrel', 'ziggy'] };
  const pick = (a) => a[Math.floor(Math.random() * a.length)];
  const typeOf = (w) => w.includes('awp') ? 'SniperRifle' : w.includes('grenade') || w.includes('flash') || w.includes('molotov') ? 'Grenade' : 'Rifle';

  const allplayers = {};
  let slot = 1;
  for (const team of ['CT', 'T']) {
    names[team].forEach((name, i) => {
      const sid = String(76561198000000000n + BigInt(slot * 7919));
      allplayers[sid] = {
        name, observer_slot: slot % 10, team,
        state: {}, match_stats: { kills: 8 + Math.floor(Math.random() * 12), assists: Math.floor(Math.random() * 6), deaths: 8 + Math.floor(Math.random() * 10), mvps: Math.floor(Math.random() * 4), score: 0 },
        weapons: {}, position: '0, 0, 0', forward: '1, 0, 0',
      };
      slot++;
    });
  }

  let round = 17;
  const score = { CT: 9, T: 8 };
  let roundEnds = Date.now() + 115000;

  function newRound() {
    for (const p of Object.values(allplayers)) {
      const team = p.team;
      const rifle = Math.random() < 0.2 ? 'weapon_awp' : pick(rifles[team].slice(0, 3));
      const w = { weapon_0: { name: 'weapon_knife', type: 'Knife', state: 'holstered' } };
      w.weapon_1 = { name: pick(pistols[team]), type: 'Pistol', state: 'holstered', ammo_clip: 12, ammo_clip_max: 12, ammo_reserve: 24 };
      w.weapon_2 = { name: rifle, type: typeOf(rifle), state: 'active', ammo_clip: rifle.includes('awp') ? 5 : 30, ammo_clip_max: rifle.includes('awp') ? 5 : 30, ammo_reserve: 90 };
      let i = 3;
      for (const n of nades) if (Math.random() < 0.5) w['weapon_' + i++] = { name: n, type: 'Grenade', state: 'holstered', ammo_reserve: 1 };
      if (team === 'T' && p.name === 'tomi') w['weapon_' + i++] = { name: 'weapon_c4', type: 'C4', state: 'holstered' };
      p.weapons = w;
      p.state = { health: 100, armor: 100, helmet: true, flashed: 0, smoked: 0, burning: 0, money: 1000 + Math.floor(Math.random() * 6000), round_kills: 0, round_killhs: 0, equip_value: 4000 + Math.floor(Math.random() * 2500), defusekit: team === 'CT' && Math.random() < 0.6 };
    }
    roundEnds = Date.now() + 115000;
  }
  newRound();

  function tick() {
    const alive = Object.values(allplayers).filter((p) => p.state.health > 0);
    if (Math.random() < 0.35 && alive.length > 2) {
      const victim = pick(alive);
      const killer = pick(alive.filter((p) => p.team !== victim.team));
      if (killer) {
        victim.state.health = Math.max(0, victim.state.health - (20 + Math.floor(Math.random() * 90)));
        victim.state.armor = Math.max(0, victim.state.armor - 15);
        const gun = Object.values(killer.weapons).find((w) => w.state === 'active');
        if (gun && gun.ammo_clip) gun.ammo_clip = Math.max(1, gun.ammo_clip - 3);
        if (victim.state.health === 0) {
          victim.match_stats.deaths++; killer.match_stats.kills++; killer.state.round_kills++;
          if (Math.random() < 0.5) killer.state.round_killhs++;
          killer.state.money += 300;
          victim.weapons = {};
        }
      }
    }
    const ctAlive = alive.filter((p) => p.team === 'CT').length;
    const tAlive = alive.filter((p) => p.team === 'T').length;
    if (ctAlive === 0 || tAlive === 0 || Date.now() > roundEnds) {
      score[tAlive === 0 || Date.now() > roundEnds ? 'CT' : 'T']++;
      if (score.CT >= 13 || score.T >= 13) { score.CT = 0; score.T = 0; round = 0; }
      round++;
      newRound();
    }
    const prev = getState();
    let observed = prev?.player?.steamid;
    if (!observed || !allplayers[observed] || allplayers[observed].state.health === 0) {
      const a = Object.entries(allplayers).filter(([, p]) => p.state.health > 0);
      observed = a.length ? pick(a)[0] : Object.keys(allplayers)[0];
    }
    onState({
      provider: { name: 'Counter-Strike 2', appid: 730 },
      map: { name: 'de_mirage', phase: 'live', round, mode: 'competitive', team_ct: { name: 'Polárne Líšky', score: score.CT }, team_t: { name: 'Červené Vlky', score: score.T } },
      round: { phase: 'live' },
      phase_countdowns: { phase: 'live', phase_ends_in: String(Math.max(0, (roundEnds - Date.now()) / 1000).toFixed(1)) },
      player: { steamid: observed, ...JSON.parse(JSON.stringify(allplayers[observed])), activity: 'playing' },
      allplayers: JSON.parse(JSON.stringify(allplayers)),
    });
  }
  tick();
  setInterval(tick, 700);
};
