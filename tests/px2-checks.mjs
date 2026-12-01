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

  // 1952 Q, W and R start empty: the buttons name the empty slot (greyed), casting and aiming do nothing (no cooldown); the dash is DG's own
  // (shown, moves him, then waits for its cooldown).
  const em = await g(() => {
    const G = __game, d0 = G.dg(), x = G.state().x, z = G.state().z;
    const casts = [0, 1, 2].map((i) => G.cast(i, x + 3, z));
    dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyQ' })); dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyQ' }));
    const d1 = G.dg(), ds = G.dgDash(), mid = G.dg(), again = G.dgDash();
    G.step(20); const x1 = G.state().x, z1 = G.state().z;
    return { slots: d0.slots, bar: d0.bar, emptyCls: d0.empty, casts, cd: d1.cd, pending: G.pending(), dashBtn: d0.dashBtn, ds, dashLeft: mid.dashLeft, again, dashT: mid.dashT,
      moved: Math.hypot(x1 - x, z1 - z), want: G.text.dg_slot_empty };
  });
  check('1952 Q/W/R empty at start (empty-slot names, greyed, no cast, no cooldown); DG\'s dash shown, moves him, then on cooldown',
    em.slots.every((s) => s === '') && em.bar.every((b) => b === em.want) && em.emptyCls.every(Boolean) && em.casts.every((c) => c === false) && em.cd.every((c) => c === 0)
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
  // N and Escape do nothing), the cards show its Q, W and R (name, slot, one line, no "replaces" while DG's slots are empty), 44 px or more.
  const op = await g(() => {
    const G = __game, d = G.dg(); G.setHp(1e9);
    // The other champions stay in their halls (no room moves, so no off-screen fights change the counts below).
    for (let k = 1; k < d.botN; k++) G.palSimSet(k, 'hall_' + d.champions[k].school, 100, 0);
    G.palSimSet(0, d.room, 100, 0); G.hitBy(-1, 0, 1e4);
    let n = 0; while (!G.dg().open && n < 30) { G.step(1); n++; }
    const a = G.dg(); return { n, open: a.open, shown: a.shown, cur: a.cur, t: a.t, x: G.state().x, title: a.title, cards: a.cards, opens: a.opens };
  });
  await frames(10);
  const op2 = await g(() => {
    const G = __game; G.step(60);
    dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyN' })); dispatchEvent(new KeyboardEvent('keydown', { code: 'Escape' }));
    const T = G.text, K = G.config.KITS.ru.skills, d = G.dg();
    return { t: d.t, x: G.state().x, open: d.open, opt: G.av().opt, phase: d.phase,
      want: K.map((sk, i) => (i + 1) + '. ' + T['dgp_slot_' + i] + ' · ' + T[sk.nameKey]), lines: K.map((sk) => T['skd_' + sk.nameKey.slice(3)]), title: T.dgp_title.replace('{who}', T.school_ru) };
  });
  check('1954 champion broken by DG opens the pick; time paused while open (steps and frames), N and Esc ignored; cards = its Q/W/R (name, slot, line), >= 44 px',
    op.open && op.shown === 'block' && op.cur === 'ru' && op.opens === 1 && op2.open && op2.t === op.t && op2.x === op.x && op2.opt !== true && op2.phase === 'palace'
    && op.title === op2.title && op.cards.length === 3 && op.cards.every((c, i) => c.head === op2.want[i] && c.line === op2.lines[i] && c.rep === '' && c.w >= 44 && c.h >= 44),
    JSON.stringify({ op, op2 }));

  // 1955 Key 1 takes the Q card: Q holds 儒甲's Q, play resumes, and it casts (cooldown starts). The next pick (法甲 broken by DG) shows
  // "replaces <name>" on the Q card; a click on the W card puts 法甲's W into W and leaves Q as it was.
  const pk = await g(() => {
    const G = __game, o = {};
    dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' }));
    let d = G.dg(); o.a = { open: d.open, slots: d.slots, bar: d.bar, picks: d.picks };
    const t0 = d.t; G.step(3); o.resumed = G.dg().t > t0;
    const s = G.state(); o.cast = G.cast(0, s.x + 4, s.z); o.cd = G.dg().cd[0];
    G.step(30);
    G.palSimSet(2, G.dg().room, 100, 0); G.hitBy(-1, 2, 1e4);
    let n = 0; while (!G.dg().open && n < 30) { G.step(1); n++; }
    d = G.dg(); o.b = { open: d.open, cur: d.cur, rep: d.cards.map((c) => c.rep) };
    document.querySelectorAll('#dgPick .dgp__card')[1].click();
    d = G.dg(); o.c = { open: d.open, slots: d.slots, bar: d.bar, empty: d.empty, picks: d.picks };
    const T = G.text; o.wantRep = T.dgp_replaces.replace('{name}', T.sk_ru_q); o.wantBar = [T.sk_ru_q, T.sk_fa_w, T.dg_slot_empty];
    return o;
  });
  check('1955 key 1 puts the Q card in Q (resumes, casts); next pick shows "replaces <name>" on Q; a click on W fills W only',
    !pk.a.open && pk.a.slots[0] === 'sk_ru_q' && pk.a.slots[1] === '' && pk.a.slots[2] === '' && pk.a.picks === 1 && pk.resumed && pk.cast === true && pk.cd > 0
    && pk.b.open && pk.b.cur === 'fa' && pk.b.rep[0] === pk.wantRep && pk.b.rep[1] === '' && pk.b.rep[2] === ''
    && !pk.c.open && pk.c.slots[0] === 'sk_ru_q' && pk.c.slots[1] === 'sk_fa_w' && pk.c.slots[2] === '' && pk.c.picks === 2 && pk.c.bar.join('|') === pk.wantBar.join('|')
    && pk.c.empty[0] === false && pk.c.empty[1] === false && pk.c.empty[2] === true, JSON.stringify(pk));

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
    if (d.open) G.dgChoose(2);
    o.after = G.dg().slots;
    return o;
  });
  check('1956 no DG credit (or credit older than creditS) gives no pick; a break within creditS of DG\'s hit does (R card goes to R)',
    !nc.none.open && nc.none.noCredit === 1 && nc.credit4 > 0 && nc.alive4 && !nc.old.open && nc.old.noCredit === 2 && nc.alive5
    && nc.within.open && nc.within.cur === 'za' && nc.within.opens === 1 && nc.after[2] === 'sk_za_r', JSON.stringify(nc));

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

  // 1958 HUD: "DG" in place of the school line (no "Your school"); a new run (N) starts DG again at once with every slot empty and the line kept.
  const hd = await g(() => {
    const G = __game, o = {}, T = G.text;
    o.hud = G.dg().hud; o.want = T.hud_dg;
    dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyN' }));
    const d = G.dg(); o.re = { on: d.on, slots: d.slots, bar: d.bar, hud: d.hud, room: d.room, selecting: G.schools().selecting, open: d.open, empty: T.dg_slot_empty };
    return o;
  });
  check('1958 HUD shows DG (not the school line); a new run is DG again with empty slots, no select',
    hd.hud === hd.want && hd.hud.indexOf('school') < 0 && hd.re.on && hd.re.hud === hd.want && hd.re.slots.every((s) => s === '') && hd.re.bar.every((b) => b === hd.re.empty)
    && !hd.re.selecting && !hd.re.open, JSON.stringify(hd));

  // 1959 Every string of the pick from TEXT: a line (skd_) for each of the 27 champion skills, the slot letters and the pick's own keys.
  const tx = await g(() => {
    const G = __game, T = G.text, miss = [];
    for (const k in G.config.KITS) for (const sk of G.config.KITS[k].skills || []) if (sk.nameKey && T['skd_' + sk.nameKey.slice(3)] === undefined) miss.push('skd_' + sk.nameKey.slice(3));
    for (const k of ['dgp_title', 'dgp_rule', 'dgp_head', 'dgp_replaces', 'dgp_slot_0', 'dgp_slot_1', 'dgp_slot_2', 'hud_dg', 'dg_slot_empty', 'dg_dash', 'dg_dash_key', 'mode_rule_one']) if (T[k] === undefined) miss.push(k);
    let n = 0; for (const k in G.config.KITS) n += (G.config.KITS[k].skills || []).filter((sk) => sk.nameKey).length;
    return { miss, n };
  });
  check('1959 pick strings from TEXT: a line for all 27 champion skills plus the pick, slot, HUD and dash keys', tx.miss.length === 0 && tx.n === 27, JSON.stringify(tx));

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
