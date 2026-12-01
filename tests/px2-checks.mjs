// Batch PX2 checks (1950-1959): DG's kit and the champion skill pick (docs/DG-KIT.md; owner 29 Nov 13:01-13:1x). Called from tests/run.mjs
// with g (evaluate), check and the page. The run is started the player's way (the mode menu, key 1), on the full palace with bots on.
// Every wait is on a condition with a cap (game steps or drawn frames), never on the clock alone.

const idle = (page) => page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });

export async function px2Checks(g, check, page) {
  const frames = (n) => page.evaluate((n) => new Promise((r) => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); }), n);

  // 1950 The menu shows one mode, The Burning Palace (44 px), with the one-mode rule line; Royal Rumble is off the menu (CONFIG.ASSASSIN.rumbleMenu).
  const mm = await g(() => {
    const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode();
    const m = G.modes(), rule = document.querySelector('#mode .sel__rule').textContent;
    return { open: m.open, n: m.buttons.length, texts: m.buttons.map((b) => b.text), small: m.buttons.filter((b) => b.w < 44 || b.h < 44).length, rule, want: G.text.mode_rule_one,
      off: G.config.ASSASSIN.on && !G.config.ASSASSIN.rumbleMenu };
  });
  check('1950 menu: one mode, The Burning Palace (44 px), one-mode rule line; Royal Rumble off the menu',
    mm.open && mm.n === 1 && mm.texts[0] === '1. The Burning Palace' && mm.small === 0 && mm.rule === mm.want && mm.off, JSON.stringify(mm));

  // 1951 Key 1 starts DG's run at once: no school select, DG's kit (no school), in the entrance room: CONFIG.DG_KIT.startRoom, not a school hall,
  // not the core, at least 5 rooms between it and the core (depth >= 6), and no champion starts there.
  await g(() => { dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); });
  await idle(page);
  const st = await g(() => {
    const G = __game, d = G.dg(), sc = G.schools(), pl = G.palPlan(), r = pl.rooms.find((q) => q.id === d.room), ps = G.palSim();
    return { on: d.on, kit: d.kit, school: d.school, selecting: sc.selecting, selShown: sc.shown, mode: G.modes().open, phase: d.phase, room: d.room, start: d.start,
      want: G.config.DG_KIT.startRoom, type: r && r.type, rs: r && r.school, depth: r && r.depth, inStart: ps.recs.filter((q) => q.room === d.room).length, layout: pl.layout };
  });
  check('1951 DG run from the menu without a school pick, in the entrance room (not a hall or the core, >= 5 rooms to the core, no champion there)',
    st.on && st.kit === 'dg' && st.school === '' && !st.selecting && st.selShown !== 'block' && !st.mode && st.phase === 'palace' && st.layout === 'full'
    && st.room === st.want && st.start === st.want && st.type !== 'hall' && st.type !== 'core' && !st.rs && st.depth - 1 >= 5 && st.inStart === 0, JSON.stringify(st));

  // 1952 Game changed on purpose (GB3, owner 1 Dec 08:58 / 09:02, docs/DG-KIT.md PX46): DG has no Q and no W (their buttons hidden, a cast does
  // nothing, no cooldown); R is his ult 不复还 (named from TEXT), not cast while the meter is not full; the dash is his own (shown, moves him, then
  // waits for its cooldown).
  const em = await g(() => {
    const G = __game, d0 = G.dg(), x = G.state().x, z = G.state().z; G.setCharge(-1, 0);
    const casts = [0, 1, 2].map((i) => G.cast(i, x + 3, z));
    dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyQ' })); dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyQ' }));
    const d1 = G.dg(), ds = G.dgDash(), mid = G.dg(), again = G.dgDash();
    G.step(20); const x1 = G.state().x, z1 = G.state().z;
    return { slots: d0.slots, bar: d0.bar, btn: d0.btn, casts, cd: d1.cd, pending: G.pending(), dashBtn: d0.dashBtn, ds, dashLeft: mid.dashLeft, again, dashT: mid.dashT,
      moved: Math.hypot(x1 - x, z1 - z), want: G.text.dg_ult, ultN: d1.ult.n };
  });
  check('1952 DG: Q and W hidden, cast nothing; R = his ult (name from TEXT), not cast with the meter empty, no cooldown; his dash shown, moves him, then on cooldown',
    em.slots[0] === '' && em.slots[1] === '' && em.slots[2] === 'dg_ult' && em.btn[0] === 'none' && em.btn[1] === 'none' && em.btn[2] !== 'none' && em.bar[2] === em.want
    && em.casts.every((c) => c === false) && em.cd.every((c) => c === 0) && em.ultN === 0
    && !em.pending && em.dashBtn === 'flex' && em.ds === true && em.dashLeft > 0 && em.again === false && em.dashT > 0 && em.moved > 1, JSON.stringify(em));

  // 1953 Nine champions, one per school (all nine schools, each on its own kit), each out of sight in its own school's hall.
  const ch = await g(() => {
    const G = __game, d = G.dg(), ps = G.palSim(), S = G.config.SCHOOLS;
    const recs = ps.recs.slice(0, d.botN).map((r) => ({ st: r.st, room: r.room, school: r.school }));
    return { n: d.botN, schools: d.champions.map((c) => c.school), kits: d.champions.map((c) => c.kit), all: S.every((s) => d.champions.some((c) => c.school === s)),
      halls: recs.every((r) => r.st === 'sim' && r.room === 'hall_' + r.school), recs, standing: ps.standing };
  });
  check('1953 nine champions (one per school, all nine, own kits), each in its own hall',
    ch.n === 9 && ch.all && new Set(ch.schools).size === 9 && ch.kits.every((k, i) => k === ch.schools[i]) && ch.halls && ch.standing === 9, JSON.stringify(ch));

  // 1954 A champion broken by DG (credit) opens the pick: the game pauses (60 steps and 10 drawn frames leave game time and positions unchanged;
  // N and Escape do nothing). Game changed on purpose (GB3, DG-KIT.md PX46): the cards are upgrades: 长锋, 重墨 and, on the first pick, 疾书 (the
  // third card turns through 疾书, 飞白, 余墨), each with its name, takes 0/3 and one line from TEXT, 44 px or more.
  const op = await g(() => {
    const G = __game, d = G.dg(); G.setHp(1e9);
    // The other champions stay in their halls (no room moves, so no off-screen fights change the counts below).
    for (let k = 1; k < d.botN; k++) G.palSimSet(k, 'hall_' + d.champions[k].school, 100, 0);
    G.palSimSet(0, d.room, 100, 0); G.hitBy(-1, 0, 1e4);
    let n = 0; while (!G.dg().open && n < 30) { G.step(1); n++; }
    const a = G.dg(); return { n, open: a.open, shown: a.shown, cur: a.cur, t: a.t, x: G.state().x, title: a.title, cards: a.cards, opens: a.opens, offer: a.offer };
  });
  await frames(10);
  const card = (T, n, id, k) => T.dgp_card.replace('{n}', n).replace('{name}', T['dgu_' + id]).replace('{k}', k).replace('{max}', 3);
  const op2 = await g(() => {
    const G = __game; G.step(60);
    dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyN' })); dispatchEvent(new KeyboardEvent('keydown', { code: 'Escape' }));
    const T = G.text, d = G.dg();
    return { t: d.t, x: G.state().x, open: d.open, opt: G.av().opt, phase: d.phase, T, title: T.dgp_title.replace('{who}', T.school_ru) };
  });
  const want4 = ['long', 'heavy', 'swift'].map((id, i) => card(op2.T, i + 1, id, 0)), lines4 = ['long', 'heavy', 'swift'].map((id) => op2.T['dgu_' + id + '_line']);
  check('1954 champion broken by DG opens the pick; time paused while open (steps and frames), N and Esc ignored; cards = 长锋, 重墨, 疾书 (name, 0/3, line), >= 44 px',
    op.open && op.shown === 'block' && op.cur === 'ru' && op.opens === 1 && op2.open && op2.t === op.t && op2.x === op.x && op2.opt !== true && op2.phase === 'palace'
    && op.title === op2.title && op.offer.join() === 'long,heavy,swift' && op.cards.length === 3
    && op.cards.every((c, i) => c.head === want4[i] && c.line === lines4[i] && c.rep === '' && c.w >= 44 && c.h >= 44), JSON.stringify({ op, want4 }));

  // 1955 Game changed on purpose (GB3): key 1 takes 长锋: his attack range, the Map Dagger's range and stab radius are the base x 1.12 (damage and
  // interval unchanged), play resumes. The next pick (法甲 broken by DG) shows 长锋 at 1/3 and 飞白 as the third card; a click on card 2 takes 重墨:
  // attack and Map Dagger damage x 1.12, 长锋 kept.
  const pk = await g(() => {
    const G = __game, o = {}, C = G.config.DG_KIT;
    dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' }));
    let d = G.dg(); o.a = { open: d.open, up: d.up, atk: d.atk, strk: d.strk, picks: d.picks };
    const t0 = d.t; G.step(3); o.resumed = G.dg().t > t0;
    G.step(30);
    G.palSimSet(2, G.dg().room, 100, 0); G.hitBy(-1, 2, 1e4);
    let n = 0; while (!G.dg().open && n < 30) { G.step(1); n++; }
    d = G.dg(); o.b = { open: d.open, cur: d.cur, offer: d.offer, heads: d.cards.map((c) => c.head) };
    document.querySelectorAll('#dgPick .dgp__card')[1].click();
    d = G.dg(); o.c = { open: d.open, up: d.up, atk: d.atk, strk: d.strk, picks: d.picks };
    o.base = { a: C.attack, s: C.strike }; o.T = G.text;
    return o;
  });
  const near = (a, b) => Math.abs(a - b) < 1e-9;
  const wantHead = card(pk.T, 1, 'long', 1);
  check('1955 key 1 takes 长锋 (range and stab radius x 1.12, damage and speed kept, resumes); next pick shows 长锋 1/3 and 飞白 third; a click on card 2 takes 重墨 (damage x 1.12)',
    !pk.a.open && pk.a.up.join() === '1,0,0,0,0' && pk.a.picks === 1 && pk.resumed && near(pk.a.atk.range, pk.base.a.range * 1.12) && near(pk.a.atk.dmg, pk.base.a.dmg) && near(pk.a.atk.interval, pk.base.a.interval)
    && near(pk.a.strk.range, pk.base.s.range * 1.12) && near(pk.a.strk.radius, pk.base.s.radius * 1.12) && near(pk.a.strk.dmg, pk.base.s.dmg)
    && pk.b.open && pk.b.cur === 'fa' && pk.b.offer.join() === 'long,heavy,fly' && pk.b.heads[0] === wantHead
    && !pk.c.open && pk.c.up.join() === '1,1,0,0,0' && pk.c.picks === 2 && near(pk.c.atk.dmg, pk.base.a.dmg * 1.12) && near(pk.c.strk.dmg, pk.base.s.dmg * 1.12) && near(pk.c.atk.range, pk.base.a.range * 1.12),
    JSON.stringify(Object.assign({}, pk, { T: undefined })));

  // 1956 No credit, no pick: a champion broken by something else with no DG damage, or with DG's last damage older than creditS, gives no pick;
  // one broken by something else within creditS of DG's damage does (rule 5: the window runs from DG's last hit).
  const nc = await g(() => {
    const G = __game, C = G.config, STEP = C.STEP, o = {}, room = () => G.dg().room, settle = () => { let n = 0; while (!G.dg().open && n < 10) { G.step(1); n++; } };
    const nc0 = G.dg().noCredit, op0 = G.dg().opens;
    G.palSimSet(3, room(), 100, 0); G.hitBot(3, 1e4); settle(); o.none = { open: G.dg().open, noCredit: G.dg().noCredit - nc0 };
    G.palSimSet(4, room(), 100, 0); G.hitBy(-1, 4, 5); o.credit4 = G.dg().credit[4];
    G.step(Math.ceil((C.DG_KIT.creditS + 0.5) / STEP)); o.alive4 = !G.palSim().recs[4].dead && G.palSim().recs[4].st === 'live';
    G.hitBot(4, 1e4); settle(); o.old = { open: G.dg().open, noCredit: G.dg().noCredit - nc0 };
    G.palSimSet(5, room(), 100, 0); G.hitBy(-1, 5, 5);
    G.step(Math.floor((C.DG_KIT.creditS - 2) / STEP)); o.alive5 = !G.palSim().recs[5].dead;
    G.hitBot(5, 1e4); settle(); const d = G.dg(); o.within = { open: d.open, cur: d.cur, opens: d.opens - op0 };
    o.offer = d.offer.slice(); if (d.open) G.dgChoose(2);
    o.after = G.dg().up;
    return o;
  });
  // Game changed on purpose (GB3): the third pick's third card is 余墨 (the turn 疾书, 飞白, 余墨); taking it counts one 余墨 take.
  check('1956 no DG credit (or credit older than creditS) gives no pick; a break within creditS of DG\'s hit does (third card 余墨, taken)',
    !nc.none.open && nc.none.noCredit === 1 && nc.credit4 > 0 && nc.alive4 && !nc.old.open && nc.old.noCredit === 2 && nc.alive5
    && nc.within.open && nc.within.cur === 'za' && nc.within.opens === 1 && nc.offer.join() === 'long,heavy,ink' && nc.after.join() === '1,1,0,0,1', JSON.stringify(nc));

  // 1957 The core opens when all nine champions are down: with one standing its doors stay sealed; with none they open.
  const co = await g(() => {
    const G = __game, pl = G.palPlan(), core = pl.rooms.find((r) => r.type === 'core'), o = {};
    const sealed = () => core.doors.every((i) => G.palSim().doorsLocked[i]);
    o.start = sealed();
    for (let k = 0; k < 8; k++) if (G.palSim().recs[k].st !== 'out') G.palSimSet(k, null);
    G.step(2); o.one = { sealed: sealed(), open: G.palSim().open, standing: G.palSim().standing };
    G.palSimSet(8, null); G.step(2); o.none = { sealed: core.doors.some((i) => G.palSim().doorsLocked[i]), open: G.palSim().open, standing: G.palSim().standing };
    return o;
  });
  check('1957 core sealed while a champion stands; opens when all nine are down',
    co.start && co.one.sealed && !co.one.open && co.one.standing === 1 && !co.none.sealed && co.none.open && co.none.standing === 0, JSON.stringify(co));

  // 1958 HUD: "DG" in place of the school line (no "Your school"); a new run (N) starts DG again at once with no card taken, Q and W hidden, R his
  // ult, and the line kept (game changed on purpose, GB3: no empty slots to fill any more).
  const hd = await g(() => {
    const G = __game, o = {}, T = G.text;
    o.hud = G.dg().hud; o.want = T.hud_dg;
    dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyN' }));
    const d = G.dg(); o.re = { on: d.on, up: d.up, slots: d.slots, btn: d.btn, bar: d.bar, hud: d.hud, room: d.room, selecting: G.schools().selecting, open: d.open, ult: T.dg_ult, atk: d.atk, base: G.config.DG_KIT.attack };
    return o;
  });
  check('1958 HUD shows DG (not the school line); a new run is DG again with no card taken (base attack), Q/W hidden, R = ult, no select',
    hd.hud === hd.want && hd.hud.indexOf('school') < 0 && hd.re.on && hd.re.hud === hd.want && hd.re.up.every((v) => v === 0) && hd.re.slots.join() === ',,dg_ult'
    && hd.re.btn[0] === 'none' && hd.re.btn[1] === 'none' && hd.re.bar[2] === hd.re.ult && hd.re.atk.range === hd.re.base.range && hd.re.atk.dmg === hd.re.base.dmg
    && !hd.re.selecting && !hd.re.open, JSON.stringify(hd));

  // 1959 Every string of the pick and DG's kit from TEXT (game changed on purpose, GB3): each card's name and line, the pick's own keys, the ult,
  // the Map Dagger, the dash and the HUD line.
  const tx = await g(() => {
    const G = __game, T = G.text, miss = [];
    for (const id of G.config.DG_KIT.cards.ids) for (const k of ['dgu_' + id, 'dgu_' + id + '_line']) if (T[k] === undefined) miss.push(k);
    for (const k of ['dgp_title', 'dgp_rule', 'dgp_card', 'dg_ult', 'dg_strike', 'dg_strike_key', 'hud_dg', 'dg_dash', 'dg_dash_key', 'mode_rule_one']) if (T[k] === undefined) miss.push(k);
    return { miss, n: G.config.DG_KIT.cards.ids.length };
  });
  check('1959 pick and kit strings from TEXT: name and line for all 5 cards, pick, ult, Map Dagger, dash and HUD keys', tx.miss.length === 0 && tx.n === 5, JSON.stringify(tx));

  // Back to the state the later checks expect (a suit run on the six-room box, no bots, select off).
  await g(() => { const G = __game; G.setDg(false); G.setSelectOn(false); G.setBots(0); G.setLayout('proto'); G.setMode('palace'); G.reset(); });
  await idle(page);
}

// Batch PX4 checks (1961-1962): the court against DG (CONFIG.DG_KIT.court; owner 29 Nov 14:57: champions target DG, not each other).
export async function px4Checks(g, check, page) {
  const start = () => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); };
  await g(start); await idle(page);
  // 1961 In sight: two champions placed 8-9 m from DG and 1 m from each other both take DG as their target within 120 steps (the nearest suit
  // to each is the other champion); a champion's blow on another champion does nothing; DG's blow still hurts a champion.
  const a = await g(() => {
    const G = __game, d = G.dg(), s = G.state(); G.setHp(1e9);
    for (let k = 2; k < d.botN; k++) G.palSimSet(k, 'hall_' + d.champions[k].school, 100, 0);
    G.palSimSet(0, d.room, 100, 0); G.palSimSet(1, d.room, 100, 0);
    G.placeBot(0, s.x + 8, s.z); G.placeBot(1, s.x + 9, s.z);
    let n = 0, c = G.court();
    while (n < 120 && !(c.champs[0].tgt && c.champs[1].tgt)) { G.step(1); n++; c = G.court(); }
    const h1 = c.champs[1].hp; G.hitBy(0, 1, 50); const h2 = G.court().champs[1].hp; G.hitBy(-1, 1, 10); const h3 = G.court().champs[1].hp;
    return { n, on: c.on, t0: c.champs[0].tgt, t1: c.champs[1].tgt, st: [c.champs[0].st, c.champs[1].st], h1, h2, h3, hurtOk: c.hurtOk };
  });
  check('1961 court in sight: champions target DG (not the nearer champion); champion blows on champions land nothing; DG\'s blows hurt',
    a.on && a.st[0] === 'live' && a.st[1] === 'live' && a.t0 === 'dg' && a.t1 === 'dg' && a.h2 === a.h1 && a.h3 < a.h2 && a.hurtOk === false, JSON.stringify(a));
  // 1962 Out of sight: two champions may not start a fight (palCanFight), and 3000 steps of DG's run (DG unhurt, standing in his start room,
  // champions moving room to room) log no champion-on-champion kill and hold no off-screen fight.
  await g(start); await idle(page);
  const b = await g(() => {
    const G = __game; G.setHp(1e9); let fights = 0;
    for (let i = 0; i < 30; i++) { G.setHp(1e9); G.step(100); fights += G.court().fights; }
    const c = G.court(); return { on: c.on, simFight: c.simFight, fights, champKills: c.champKills, standing: G.palSim().standing };
  });
  check('1962 court out of sight: no off-screen fight may start; 3000 steps: 0 champion-on-champion kills, 0 fights held',
    b.on && b.simFight === false && b.fights === 0 && b.champKills === 0, JSON.stringify(b));
  await g(() => { const G = __game; G.setMode('rumble'); G.setSeed(12345); G.reset(); });
}

// Batch PX6 check (1963): DG's Map Dagger 图穷匕见 (CONFIG.DG_KIT.strike; docs/DG-KIT.md PX6). Batch PX7 check (1964): DG's sheet fallback.
export async function px6Checks(g, check, page, browser, URL0) {
  const start = () => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); };
  await g(start); await idle(page);
  // 1963 The button shows in DG's run (its name from TEXT). E toward 农甲 (High armour; no damage-taken passive, unlike 儒 and 墨) 3 m ahead: the
  // lunge stops short of it (moves, never past it) and the stab takes exactly dmg (pierce: its armour tier would cut a plain blow); at once
  // again: nothing (cooldown, shown on the button); after the cooldown: exactly dmg again. lastHurt = the health the blow took.
  const a = await g(() => {
    const G = __game, d = G.dg(), S = G.config.DG_KIT.strike, k = d.champions.findIndex((c) => c.school === 'nong'), o = { k };
    G.setHp(1e9);
    for (let i = 0; i < d.botN; i++) if (i !== k) G.palSimSet(i, 'hall_' + d.champions[i].school, 100, 0);
    G.palSimSet(k, d.room, 100, 0); const s = G.state(); G.placeBot(k, s.x + 3, s.z); G.step(3);
    const p0 = G.state(), bx = s.x + 3; o.btn = G.dgStrikeInfo();
    o.r1 = G.dgStrike(bx, s.z); G.step(20);
    const s1 = G.state(); o.hit1 = G.court().champs[k].lastHurt; o.moved = s1.x - p0.x; o.past = s1.x > bx;
    o.r2 = G.dgStrike(bx, s.z); o.cd = G.dgStrikeInfo();
    let n = 0; while (n < 900 && G.dgStrikeInfo().t > 0) { G.step(10); n += 10; }
    const c = G.court().champs[k]; o.n = n; o.alive = c.st === 'live';
    G.teleport(c.x - 3, c.z); G.step(3); const c3 = G.court().champs[k];
    o.r3 = G.dgStrike(c3.x, c3.z); G.step(20); o.hit2 = G.court().champs[k].lastHurt;
    o.want = S.dmg; return o;
  });
  check('1963 Map Dagger: button shown (TEXT name); lunge stops short of the foe ahead; stab = dmg exactly on a High-armour champion (pierce); cooldown blocks a 2nd, shown; dmg again after it',
    a.btn.btn === 'flex' && a.btn.name.startsWith(a.btn.want) && a.r1 === true && a.moved > 0.5 && !a.past && Math.abs(a.hit1 - a.want) < 1e-6
    && a.r2 === false && a.cd.t > 0 && a.cd.cdText !== '' && a.alive && a.r3 === true && Math.abs(a.hit2 - a.want) < 1e-6, JSON.stringify(a));
  await g(() => { const G = __game; G.setMode('rumble'); G.setSeed(12345); G.reset(); });

  // 1964 DG's sheet blocked (its own page): after the retry the inline copy is used, DG is on and drawn in his run (never invisible), no page error
  // but the blocked requests; the inline copy is byte-for-byte the sheet file (so a new sheet without a new copy fails here).
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg = await ctx.newPage(), e = [];
  let blocked = 0;
  pg.on('pageerror', (x) => e.push(String(x).slice(0, 160)));
  pg.on('console', (m) => { if (m.type() !== 'error') return; if (m.text() === 'Failed to load resource: net::ERR_FAILED') blocked++; else e.push(m.text().slice(0, 160)); });
  // Game changed on purpose (PX11, owner 29 Nov 21:04): DG is his 3D model; the sprite (and so its sheet) is used when the model file fails.
  await pg.route('**/assets/models/suits/dg.glb', (r) => r.abort());
  await pg.route('**/assets/px/dg_idle.png', (r) => r.abort());
  // GB1 (game changed on purpose): DG is his PXS sheet; the 2-frame sprite (and so its inline copy) is the fallback when that sheet fails too.
  await pg.route('**/assets/px/dg_8dir.png', (r) => r.abort());
  await pg.goto(URL0, { timeout: 120000 }); await pg.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  await pg.evaluate(start); await pg.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  await pg.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  const f = await pg.evaluate(() => { const x = __game.px(); return { on: x.dg.on, failed: x.dg.failed, src: x.dg.src, vis: x.dg.vis, run: __game.dg().on, copy: __game.dgSheetCopy() }; });
  await ctx.close();
  const { readFile } = await import('node:fs/promises');
  const file = (await readFile(new URL('../assets/px/dg_idle.png', import.meta.url))).toString('base64');
  check('1964 DG model file and sheet blocked: sprite fallback with the inline copy used (src copy), DG on and drawn in his run, no other error; the copy equals assets/px/dg_idle.png byte for byte',
    f.on && f.failed === '' && f.src === 'copy' && f.vis && f.run && blocked >= 1 && e.length === 0 && f.copy === 'data:image/png;base64,' + file,
    JSON.stringify(Object.assign({}, f, { copy: f.copy.length, file: file.length, blocked, e })));
}

// Batch PX9 check (1966): DG's 3D model (CONFIG.DG_KIT.model '3d', here by ?dg3d; owner 29 Nov 19:14 option A), in its own page.
export async function px9Checks(g, check, page, browser, URL0) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg = await ctx.newPage(), e = [];
  pg.on('pageerror', (x) => e.push(String(x).slice(0, 160)));
  pg.on('console', (m) => { if (m.type() === 'error') e.push(m.text().slice(0, 160)); });
  await pg.goto(URL0 + '&dg3d', { timeout: 120000 }); await pg.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  await pg.evaluate(() => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); });
  await pg.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  const fr = (n) => pg.evaluate((n) => new Promise((r) => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); }), n);
  await fr(6);
  const a = await pg.evaluate(() => { const G = __game, c = G.chars(), s = G.state(), x = G.px(); return { model: G.config.DG_KIT.model, rig: c.dgRig, sprite: x.dg.on, body: c.bodies, px: s.x, pz: s.z, run: G.dg().on }; });
  await pg.evaluate(() => { __game.setHp(1e9); __game.dgDash(); });
  await fr(4);
  const b = await pg.evaluate(() => __game.chars().dgRig);
  await pg.evaluate(() => { __game.hitBy(0, -1, 5); });
  await fr(2);
  const c = await pg.evaluate(() => __game.chars().dgRig);
  await ctx.close();
  check('1966 DG 3D model (?dg3d): his rig is on at the player (sprite and box body off), runs while he moves, flinches when hit; face parts (sDGFace) drawn without the outline hull, the rest outlined; no page error',
    a.model === '3d' && a.run && !!a.rig && a.rig.on && Math.hypot(a.rig.x - a.px, a.rig.z - a.pz) < 0.05 && !a.sprite && a.body === false
    && a.rig.ol && a.rig.ol.face >= 1 && a.rig.ol.faceOl === 0 && a.rig.ol.ol >= 2
    && b && b.clip === 'run' && c && c.clip === 'hit' && e.length === 0, JSON.stringify({ a, b, c, e }));
}

// Game batch GB3 checks (1967-1970): DG's calligraphy kit (docs/DG-KIT.md PX46; owner 1 Dec 08:58, 09:02 "yes to all", 09:14 the 永 in front of him):
// the ult 不复还, the five cards, the ink strokes drawn by the art's own shader. In the main page, DG's run started the player's way.
export async function px46Checks(g, check, page) {
  const start = () => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); };
  await g(start); await idle(page);
  // The champions stay in their halls except the ones a check brings in; DG cannot die.
  const hold = () => { const G = __game, d = G.dg(); G.setHp(1e9); for (let k = 0; k < d.botN; k++) G.palSimSet(k, 'hall_' + d.champions[k].school, 100, 0); };

  // 1967 The ult: with the meter full, R writes 永 in eight strokes over writeS seconds of game time (about half written at half time, all eight by
  // writeS + 0.1 s), the meter empties at the cast; a champion held on the third stroke's line (努, x 0.18 m, 1.07-3.28 m south of his feet) takes
  // DG's damage, one held 10 m east does not; the CONFIG strokes are the art's (assets/fx/ink/dg_ult_yong.json) to the centimetre and second.
  const art = await g(async () => (await (await fetch('assets/fx/ink/dg_ult_yong.json')).json()).strokes);
  await g(hold);
  const u = await g(() => {
    const G = __game, d = G.dg(), C = G.config.DG_KIT.ult, STEP = G.config.STEP, s = G.state();
    G.palSimSet(0, d.room, 100, 0); G.palSimSet(1, d.room, 100, 0);
    const put = () => { G.placeBot(0, s.x + 0.18, s.z + 2.2); G.placeBot(1, s.x + 10, s.z); };
    put(); G.step(1); put(); G.setCharge(-1, G.config.ULT.full);
    const c0 = G.dg().credit.slice(), cast = G.cast(2, s.x, s.z + 2), ch = G.dg().ch, o = { cast, ch, c0 };
    const half = Math.round(C.writeS * 0.5 / STEP); for (let i = 0; i < half; i++) { put(); G.step(1); }
    o.kHalf = G.dg().ult.k;
    for (let i = 0; i < Math.round((C.writeS * 0.5 + 0.1) / STEP); i++) { put(); G.step(1); }
    const e = G.dg(); o.k = e.ult.k; o.on = e.ult.on; o.hits = e.ult.hits; o.n = e.ult.n; o.c1 = e.credit.slice(); o.inkUlt = e.ink.n.ult;
    o.cfg = C.strokes;
    return o;
  });
  const same = art.length === u.cfg.length && art.every((a, i) => [a.from_m[0], a.from_m[1], a.to_m[0], a.to_m[1], a.done_s].every((v, j) => Math.abs(v - u.cfg[i][j]) < 1e-9));
  check('1967 DG ult: full meter casts, meter emptied; eight strokes written over writeS of game time (half by half time); a champion on 努\'s line hit, one 10 m away not; strokes = the art\'s',
    u.cast === true && u.ch === 0 && u.kHalf >= 3 && u.kHalf <= 5 && u.k === 8 && !u.on && u.hits >= 1 && u.n === 1 && u.inkUlt >= 1
    && u.c1[0] > u.c0[0] && u.c1[1] === u.c0[1] && same, JSON.stringify({ u, same }));

  // 1968 飞白 Flying White: with one take, a stab on a champion also cuts the next champion behind it (1.4 m further on the same line: DG's damage
  // credited to it, flyN counts it); with none, the one behind takes nothing.
  const fly = async (take) => {
    await g(start); await idle(page); await g(hold);
    return g((take) => {
      const G = __game, d = G.dg(), s = G.state(); G.dgUp([0, 0, 0, take, 0]);
      G.palSimSet(0, d.room, 100, 0); G.palSimSet(1, d.room, 100, 0);
      const put = () => { G.placeBot(0, s.x + 1.4, s.z); G.placeBot(1, s.x + 2.8, s.z); G.teleport(s.x, s.z); };
      put(); G.step(1); const c0 = G.dg().credit.slice(); G.attackBot(0);
      let n = 0; while (G.dg().atkN < 3 && n < 240) { put(); G.step(1); n++; }
      const e = G.dg(); return { atkN: e.atkN, flyN: e.flyN, c0, c1: e.credit.slice() };
    }, take);
  };
  const f0 = await fly(0), f1 = await fly(1);
  check('1968 飞白: one take = each stab also cuts the champion 1.4 m behind the first (credited, flyN); no take = it takes nothing',
    f1.atkN >= 3 && f1.flyN >= 1 && f1.c1[1] > f1.c0[1] && f1.c1[0] > f1.c0[0] && f0.atkN >= 3 && f0.flyN === 0 && f0.c1[1] === f0.c0[1], JSON.stringify({ f0, f1 }));

  // 1969 The ink strokes are drawn by the art's own shader (assets/fx/ink/ink_stroke.frag equals art/px/qin-chibi/shaders/ink_stroke.frag): a stab,
  // the Map Dagger and the ult each start their stroke (a pooled quad in the scene); read from the drawing buffer around him, the pixels the strokes
  // change (strokes shown against hidden, same frame) number at least 20 and are all ink colours (the art JSON's uInk, uMid, uDryCol, uGlint); when
  // their lives end every quad has left the scene graph.
  const src = await g(async () => [await (await fetch('assets/fx/ink/ink_stroke.frag')).text(), await (await fetch('art/px/qin-chibi/shaders/ink_stroke.frag')).text()]);
  await g(start); await idle(page); await g(hold);
  const cols = await g(async () => { const j = await (await fetch('assets/fx/ink/dg_brush_fx.json')).json(); return Object.values(j.colours).map((h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)]); });
  const diff = async (kind) => g(async ({ kind, cols }) => {
    const G = __game, d = G.dg(), s = G.state();
    if (kind === 'atk') { G.palSimSet(0, d.room, 100, 0); G.placeBot(0, s.x + 1.2, s.z); G.attackBot(0); let n = 0; while (G.dg().atkN < 1 && n < 120) { G.placeBot(0, s.x + 1.2, s.z); G.step(1); n++; } G.step(6); }
    if (kind === 'skill') { G.dgStrike(s.x + 3, s.z); G.step(20); }
    if (kind === 'ult') { G.setCharge(-1, G.config.ULT.full); G.cast(2, s.x, s.z + 2); G.step(70); }
    const p = G.pxProject(G.state().x, G.state().y, G.state().z), x0 = Math.max(0, Math.round(p.x) - 150), y0 = Math.max(0, Math.round(p.y) - 150), w = 300, h = 300;
    // One draw first so DG's sprite frame is settled (a draw after a move changes his frame); then the same frame with and without the strokes.
    G.pxRead(0, 0, 1, 1); G.inkVis(true); const a = G.pxRead(x0, y0, w, h); G.inkVis(false); const b = G.pxRead(x0, y0, w, h); G.inkVis(true);
    let ch = 0, bad = 0;
    for (let i = 0; i < a.length; i += 4) {
      if (a[i] === b[i] && a[i + 1] === b[i + 1] && a[i + 2] === b[i + 2]) continue; ch++;
      if (!cols.some((c) => Math.abs(c[0] - a[i]) <= 2 && Math.abs(c[1] - a[i + 1]) <= 2 && Math.abs(c[2] - a[i + 2]) <= 2)) bad++;
    }
    const e = G.dg(); return { kind, ch, bad, kinds: e.ink.kinds, inScene: e.ink.inScene, live: e.ink.live, on: e.ink.on, failed: e.ink.failed };
  }, { kind, cols });
  const ka = await diff('atk'), kb = await diff('skill'), kc = await diff('ult');
  const end = await g(() => { const G = __game; G.stop(); G.step(240); G.pxRead(0, 0, 1, 1); const e = G.dg(); return { live: e.ink.live, inScene: e.ink.inScene }; });
  const okK = (k, want) => k.on && k.failed === '' && k.kinds.includes(want) && k.inScene && k.ch >= 20 && k.bad === 0;
  check('1969 ink strokes: the art\'s shader file; stab, Map Dagger and ult each draw their stroke (>= 20 changed buffer pixels, all ink colours); all quads out of the scene when done',
    src[0] === src[1] && src[0].length > 1000 && okK(ka, 'atk') && okK(kb, 'skill') && okK(kc, 'ult') && end.live === 0 && end.inScene, JSON.stringify({ ka, kb, kc, end, srcEq: src[0] === src[1] }));

  // 1970 疾书 and 余墨 and a full card: two 疾书 takes = attack interval / 1.24; one 余墨 take = DG's ult charge from the same blow x 1.15; with 长锋 taken three times the next pick never offers it (three different cards, none full).
  await g(start); await idle(page); await g(hold);
  const cc = await g(() => {
    const G = __game, d = G.dg(), C = G.config; G.dgUp([0, 0, 2, 0, 1]);
    const o = { iv: G.dg().atk.interval, want: C.DG_KIT.attack.interval / 1.24 };
    // The same blow on the same champion without and with the 余墨 take (the charge per hp dealt is the game's own rule; only the ratio is checked).
    G.palSimSet(0, d.room, 100, 0); G.dgUp([0, 0, 2, 0, 0]); G.setCharge(-1, 0); G.hitBy(-1, 0, 20); const ch0 = G.dg().ch;
    G.dgUp([0, 0, 2, 0, 1]); G.setCharge(-1, 0); G.hitBy(-1, 0, 20); o.ch = G.dg().ch; o.wantCh = ch0 * 1.15; o.ch0 = ch0;
    G.dgUp([3, 0, 0, 0, 0]); G.palSimSet(1, d.room, 100, 0); G.hitBy(-1, 1, 1e4);
    let n = 0; while (!G.dg().open && n < 30) { G.step(1); n++; }
    const e = G.dg(); o.open = e.open; o.offer = e.offer; if (e.open) G.dgChoose(0); o.up = G.dg().up;
    return o;
  });
  check('1970 疾书 x2 = interval / 1.24; 余墨 = ult charge x 1.15; 长锋 full (3/3) is never offered (three different cards)',
    Math.abs(cc.iv - cc.want) < 1e-9 && cc.ch0 > 0 && Math.abs(cc.ch - cc.wantCh) < 1e-6 && cc.open && cc.offer.indexOf('long') < 0 && new Set(cc.offer).size === 3 && cc.offer.every((x) => x !== '') && cc.up[0] === 3,
    JSON.stringify(cc));
  await g(() => { const G = __game; G.setDg(false); G.setSelectOn(false); G.setBots(0); G.setLayout('proto'); G.setMode('palace'); G.reset(); });
  await idle(page);
}

// Game batch GB5 checks (1971-1973): the story lines (docs/STORY-LINES.md, locked 1 Dec 12:51), turned on for these checks (the page has ?nostory).
export async function px5StoryChecks(g, check, page) {
  const start = () => { const G = __game; G.setStory(true); G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); };
  const frames = (n) => page.evaluate((n) => new Promise((r) => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); }), n);
  const key = (code) => g((code) => dispatchEvent(new KeyboardEvent('keydown', { code })), code);
  await g(start); await idle(page);
  // 1971 The run's entry: at the first step of DG's run her line, then his, each with its speaker, from TEXT; the game holds while a line is up (60
  // steps and 10 drawn frames leave game time unchanged); Space moves on; after the last line the game runs again; the Skip button is 44 px or more.
  const e1 = await g(() => { const G = __game; G.step(1); const a = G.talk(), t0 = G.dg().t; G.step(60); return { a, t0, t1: G.dg().t, T: { k: G.text.st_who_k, dg: G.text.st_who_dg, l1: G.text.st_entry_k, l2: G.text.st_entry_dg } }; });
  await frames(10);
  const e2 = await g(() => __game.dg().t);
  await key('Space'); const e3 = await g(() => __game.talk());
  await key('Space'); const e4 = await g(() => { const G = __game, a = G.talk(), t0 = G.dg().t; G.step(30); return { a, moved: G.dg().t > t0 }; });
  check('1971 entry lines: Kaymuse then DG (TEXT), game held while up (steps and frames), Space advances and closes, game runs after; Skip >= 44 px',
    e1.a.on && e1.a.shown === 'block' && e1.a.who === e1.T.k && e1.a.line === e1.T.l1 && e1.t1 === e1.t0 && e2 === e1.t0 && e1.a.box[0] >= 44 && e1.a.box[1] >= 44
    && e3.on && e3.who === e1.T.dg && e3.line === e1.T.l2 && !e4.a.on && e4.a.shown === 'none' && e4.moved, JSON.stringify({ e1: Object.assign({}, e1, { T: undefined }), e2, e3, e4 }));

  // 1972 A school hall: DG enters 法甲's hall with the champion in it; when the room locks her order, the champion's plea and DG's answer follow in
  // turn (speakers from TEXT); Escape skips the rest; the same hall never speaks twice in a run; every school has its three lines in TEXT.
  const h = await g(() => {
    const G = __game, d = G.dg(), pl = G.palPlan(), r = pl.rooms.find((q) => q.id === 'hall_fa'), k = d.champions.findIndex((c) => c.school === 'fa');
    G.setHp(1e9); for (let i = 0; i < d.botN; i++) G.palSimSet(i, 'hall_' + d.champions[i].school, 100, 0);
    const cx = (r.x0 + r.x1) / 2, cz = (r.z0 + r.z1) / 2; G.teleport(cx, cz);
    let n = 0; while (!G.talk().on && n < 240) { G.teleport(cx, cz); G.step(1); n++; }
    const a = G.talk(), T = G.text, o = { n, a, want: [T.st_fa_order, T.st_who_k] };
    dispatchEvent(new KeyboardEvent('keydown', { code: 'Space' })); o.b = G.talk();
    dispatchEvent(new KeyboardEvent('keydown', { code: 'Escape' })); o.c = G.talk();
    G.talkHallOf('hall_fa'); o.d = G.talk();
    o.plea = [T.st_fa_plea, T.st_who_fa];
    const miss = []; for (const sc of G.config.SCHOOLS) for (const x of ['order', 'plea', 'answer']) if (!T['st_' + sc + '_' + x]) miss.push(sc + '_' + x); for (const sc of G.config.SCHOOLS) if (!T['st_who_' + sc]) miss.push('who_' + sc);
    o.miss = miss; return o;
  });
  check('1972 hall lines: entering 法甲\'s hall with it there gives her order, its plea, DG\'s answer (speakers from TEXT); Escape skips the rest; never twice; all nine schools\' lines in TEXT',
    h.a.on && h.a.line === h.want[0] && h.a.who === h.want[1] && h.a.n === 3 && h.b.on && h.b.line === h.plea[0] && h.b.who === h.plea[1] && !h.c.on && h.c.skips >= 1 && !h.d.on
    && h.d.told.includes('fa') && h.miss.length === 0, JSON.stringify(h));

  // 1973 The throne: with all nine champions down DG reaches the core; her line, his, hers follow (speakers from TEXT) before the hunt plays on.
  const th = await g(() => {
    const G = __game, d = G.dg(), pl = G.palPlan(), core = pl.rooms.find((q) => q.type === 'core');
    for (let i = 0; i < d.botN; i++) G.palSimSet(i, null); G.step(2);
    const cx = (core.x0 + core.x1) / 2, cz = (core.z0 + core.z1) / 2; let n = 0;
    while (!G.talk().throne && n < 240) { G.teleport(cx, cz); G.step(1); n++; }
    const T = G.text, o = { n, a: G.talk(), want: [T.st_throne_k1, T.st_throne_dg, T.st_throne_k2], who: [T.st_who_k, T.st_who_dg, T.st_who_k] };
    dispatchEvent(new KeyboardEvent('keydown', { code: 'Space' })); o.b = G.talk(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Space' })); o.c = G.talk();
    dispatchEvent(new KeyboardEvent('keydown', { code: 'Space' })); o.d = G.talk(); return o;
  });
  check('1973 throne lines: all nine down, DG in the core: Kaymuse, DG, Kaymuse (TEXT), then the game plays on',
    th.a.on && th.a.line === th.want[0] && th.a.who === th.who[0] && th.b.line === th.want[1] && th.b.who === th.who[1] && th.c.line === th.want[2] && th.c.who === th.who[2] && !th.d.on, JSON.stringify(th));
  await g(() => { const G = __game; G.setStory(false); G.setDg(false); G.setSelectOn(false); G.setBots(0); G.setLayout('proto'); G.setMode('palace'); G.reset(); });
  await idle(page);
}

// Game batch GB4 checks (1974-1976): the suits' attack effects (CONFIG.PXS.fx; PX49-PX51 approved 1 Dec 12:51), in DG's run.
export async function px4FxChecks(g, check, page) {
  const start = () => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); };
  await g(start); await idle(page);
  // 1974 A melee champion (法甲) attacking DG: each blow that lands puts its hit effect and its glyph at the impact, shown from the strike frame (the
  // attack's windup after the blow), each drawn as one instance in its own atlas; the pixels they draw (effects shown against hidden, same frame)
  // number at least 10; no sheet failed; DG never shows a glyph of his own (no glyph after his stab).
  const a = await g(() => {
    const G = __game, d = G.dg(), s = G.state(), k = d.champions.findIndex((c) => c.school === 'fa'); G.setHp(1e9);
    for (let i = 0; i < d.botN; i++) G.palSimSet(i, i === k ? d.room : 'hall_' + d.champions[i].school, 100, 0);
    const f0 = G.fxp(); let n = 0, seen = null;
    while (n < 240 && !seen) { G.placeBot(k, s.x + 1.3, s.z); G.teleport(s.x, s.z); G.step(1); G.pxRead(0, 0, 1, 1); const f = G.fxp(); if ((f.n.fa_hit || 0) > 0 && (f.n.fa_glyph || 0) > 0) seen = f; n++; }
    const p = G.pxProject(s.x + 1.3, s.y, s.z), x0 = Math.max(0, Math.round(p.x) - 60), y0 = Math.max(0, Math.round(p.y) - 40);
    G.fxpVis(true); const A = G.pxRead(x0, y0, 120, 120); G.fxpVis(false); const B = G.pxRead(x0, y0, 120, 120); G.fxpVis(true);
    let ch = 0; for (let i = 0; i < A.length; i += 4) if (A[i] !== B[i] || A[i + 1] !== B[i + 1] || A[i + 2] !== B[i + 2]) ch++;
    const g1 = G.fxp().glyphN; G.palSimSet(k, 'hall_fa', 100, 0); G.attackBot(k); G.step(60);
    return { n, f0: { hitN: f0.hitN, glyphN: f0.glyphN }, seen, ch, dgGlyph: G.fxp().glyphN - g1, failed: G.fxp().failed };
  });
  check('1974 法甲 blow on DG: hit effect and glyph at the impact from the strike frame, one instance each, >= 10 pixels drawn; no sheet failed; DG shows no glyph',
    !!a.seen && a.seen.hitN > a.f0.hitN && a.seen.glyphN > a.f0.glyphN && a.seen.n.fa_hit === 1 && a.seen.n.fa_glyph === 1 && a.ch >= 10 && a.failed.length === 0 && a.dgGlyph === 0,
    JSON.stringify(a));

  // 1975 Shots and orbs: 墨甲's bolt flies as a pixel projectile from it to DG (a flight slot, drawn, gone after FX.boltS), and lands its hit and glyph;
  // 阴阳甲's orb is drawn as its pixel orb where the game's own flies (the game's sphere hidden).
  const b = await g(() => {
    const G = __game, d = G.dg(), s = G.state(), o = {}; G.setHp(1e9);
    const run = (sc, dist) => { const k = d.champions.findIndex((c) => c.school === sc); for (let i = 0; i < d.botN; i++) G.palSimSet(i, i === k ? d.room : 'hall_' + d.champions[i].school, 100, 0);
      let n = 0, fly = 0, orb = 0, hit = 0; const f0 = G.fxp();
      while (n < 300) { G.placeBot(k, s.x + dist, s.z); G.teleport(s.x, s.z); G.step(1); G.pxRead(0, 0, 1, 1); const f = G.fxp(); if (f.live.some((q) => q.kind === 'fly')) fly++; if ((f.n.yy_dark_proj || 0) + (f.n.yy_light_proj || 0) > 0) orb++; n++; }
      const f1 = G.fxp(); return { fly, orb, flyN: f1.flyN - f0.flyN, hitN: f1.hitN - f0.hitN }; };
    o.mo = run('mo', 4); o.yy = run('yinyang', 4); return o;
  });
  check('1975 墨甲\'s bolt flies as its pixel projectile and lands its hit; 阴阳甲\'s orb drawn as its pixel orb',
    b.mo.flyN >= 1 && b.mo.fly >= 1 && b.mo.hitN >= 1 && b.yy.orb >= 1, JSON.stringify(b));

  // 1976 Hit-stop: a hit effect starting sets the hold to its sheet's hitstop_ms (never above the cap); while a hold is on, drawn frames run no logic
  // step (game time unchanged over 5 frames), and once spent the game runs again.
  const c = await g(async () => {
    const G = __game, fr = (n) => new Promise((r) => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); });
    const t0 = G.dg().t; G.setStop(1e6); await fr(5); const t1 = G.dg().t; G.setStop(0); await fr(10); const t2 = G.dg().t;
    return { t0, t1, t2, cap: G.fxp().cap, stops: G.fxp().stops };
  });
  check('1976 hit-stop: holds every logic step while on (time unchanged over 5 drawn frames), the game runs again after; holds were set by hits (stops > 0), cap <= 100 ms',
    c.t1 === c.t0 && c.t2 > c.t1 && c.stops > 0 && c.cap <= 100, JSON.stringify(c));
  await g(() => { const G = __game; G.setStop(0); G.setDg(false); G.setSelectOn(false); G.setBots(0); G.setLayout('proto'); G.setMode('palace'); G.reset(); });
  await idle(page);
}
