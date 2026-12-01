// Game batch GB6 checks (1980-1986): enemies and neutrals as pixel sprites (CONFIG.PXS.units; pages packed by
// art/px/qin-chibi/tools/pack_units.py: trimmed frames, palette indexes, one byte per texel). Called from tests/run.mjs (and tests/gb6-run.mjs) with
// g (evaluate), check, the page, the browser and the test URL. Every wait is on a game condition with a large cap, never on the clock alone.

const idle = (page) => page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 120000 });

// Page helpers: the table, each page decoded once (grey index per texel, top row first), and a match of the drawn buffer under a unit's rect
// against its page cell and the palette (opaque texels within 2 per channel). The frame is drawn once (pxRead renders), the state read without a
// second draw, and the pixels read from the same frame.
const SETUP = () => {
  window.__gb6 = { meta: null, pages: {} };
  window.__gb6Meta = async () => { if (!__gb6.meta) __gb6.meta = await (await fetch('assets/px/units/units.json')).json(); return __gb6.meta; };
  window.__gb6Page = async (i) => {
    if (__gb6.pages[i]) return __gb6.pages[i];
    const m = await __gb6Meta(), b = await (await fetch('assets/px/units/' + m.pages[i].file)).blob();
    const bm = await createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = new OffscreenCanvas(bm.width, bm.height), x = c.getContext('2d');
    x.drawImage(bm, 0, 0); const d = x.getImageData(0, 0, bm.width, bm.height).data, r = new Uint8Array(bm.width * bm.height);
    for (let k = 0; k < r.length; k++) r[k] = d[k * 4];
    return (__gb6.pages[i] = { w: bm.width, r });
  };
  // Draw one frame, then per drawn unit (filter by key test) its match ratio, opaque count and state. A unit tinted by a hit (mode 1 white, 2 gold,
  // amount 1) is matched against that flat fill. alone = its rect lies inside the buffer and overlaps no other drawn unit's rect nor DG's cell. Every page is decoded before the draw: the
  // draw, the state read and the pixel read run with no await between them (an await lets the browser show the frame and clear the buffer).
  window.__gb6Shot = async (want) => {
    const m = await __gb6Meta(), G = __game; for (let i = 0; i < m.pages.length; i++) await __gb6Page(i);
    G.pxRead(0, 0, 1, 1);
    const x = G.px(), gl = document.querySelector('canvas').getContext('webgl2') || document.querySelector('canvas').getContext('webgl'), out = [];
    const gold = parseInt(G.config.PXS.hit.gold.slice(1), 16), dgR = x.pxs && x.pxs.vis ? [x.pxs.left, x.pxs.bottom, 64, 64] : null;
    const over = (a, b) => a[0] < b[0] + b[2] && b[0] < a[0] + a[2] && a[1] < b[1] + b[3] && b[1] < a[1] + a[3];
    for (const u of x.units) {
      if (want && !want(u)) continue;
      const inside = !!u.at && u.at[0] >= 0 && u.at[1] >= 0 && u.at[0] + u.at[2] <= x.bw && u.at[1] + u.at[3] <= x.bh;
      const alone = inside && !x.units.some((v) => v !== u && v.at && over(u.at, v.at)) && !(dgR && over(u.at, dgR));
      const o = { key: u.key, cell: u.cell, mode: u.mode, anim: u.anim, f: u.f, atk: u.atk, rigOn: u.rigOn, at: u.at, r: 0, op: 0, alone };
      if (u.at && u.at[2] > 0) {
        const [left, bottom, w, h, px, py, pg] = u.at, P = __gb6.pages[pg], buf = new Uint8Array(w * h * 4);
        gl.readPixels(left, bottom, w, h, gl.RGBA, gl.UNSIGNED_BYTE, buf);
        let op = 0, same = 0;
        for (let y = 0; y < h; y++) for (let xx = 0; xx < w; xx++) {
          const idx = P.r[(py + y) * P.w + px + xx]; if (!idx) continue; op++;
          const hex = u.mode === 1 ? 0xffffff : u.mode === 2 ? gold : parseInt(m.palette[idx - 1].slice(1), 16), bi = ((h - 1 - y) * w + xx) * 4;
          if (Math.abs(buf[bi] - (hex >> 16)) <= 2 && Math.abs(buf[bi + 1] - ((hex >> 8) & 255)) <= 2 && Math.abs(buf[bi + 2] - (hex & 255)) <= 2) same++;
        }
        o.op = op; o.r = same / Math.max(1, op);
      }
      out.push(o);
    }
    return { units: out, pages: x.pages, kinds: x.unitKinds, failed: x.unitsFailed, meta: x.unitsMeta };
  };
  // The frame index inside an animation from a key's cell, or -1 when the cell is not in it.
  window.__gb6Frame = async (key, anim, cell) => { const a = (await __gb6Meta()).units[key].anims[anim]; if (!a) return -1; const i = cell - a.first; return i < 0 || i >= a.n * 8 ? -1 : i % a.n; };
};

export async function gb6Checks(g, check, page, browser, URL0) {
  await g(SETUP);
  const GUARDS = ['zu', 'nu', 'dun', 'che', 'wz'];

  // 1980 Loaded under the card: the table and every page (70, each its own draw, in the scene), the four kinds on, nothing failed.
  const a = await g(async () => {
    const G = __game, m = await __gb6Meta(); G.setSeed(12345); G.reset(); G.step(1);
    const s = await __gb6Shot(() => false);
    return { pages: s.pages.length, built: s.pages.filter((p) => p && p.inScene).length, want: m.pages.length, kinds: s.kinds, failed: s.failed, pal: m.palette.length };
  });
  // (Textures flat with the giants on: check 1005, which now draws them as these pages.)
  check('1980 GB6 pages: table and all pages built under the card (one draw each, in the scene), guards, tiger, neutrals and giants on, nothing failed',
    a.pages === a.want && a.built === a.want && a.want > 0 && a.kinds.guards && a.kinds.tiger && a.kinds.neutrals && a.kinds.giants && a.failed.length === 0 && a.pal <= 255, JSON.stringify(a));

  // 1981 The five guard types, each spawned alone 5 m east of the player (mid-screen; the follow camera keeps the player centred): drawn as its
  // sprite (no crowd model drawn), inside the buffer with nothing over it, the buffer under its trimmed rect shows the page cell in the palette's
  // colours (>= 98 % of opaque texels; a hit-tinted unit against its flat fill).
  const b = await g(async (types) => {
    const G = __game, out = [];
    for (const t of types) {
      G.setSeed(12345); G.setBots(0); G.reset(); G.teleport(-7, -6);
      G.guardSpawn('huangjia', [t], -2, -6, { fz: -1, open: true }); G.step(1);
      const s = await __gb6Shot((u) => u.key === t), cr = G.render(true).crowd;
      const u = s.units[0] || null;
      out.push({ t, n: s.units.length, r: u ? +u.r.toFixed(3) : 0, op: u ? u.op : 0, alone: u ? u.alone : false, at: u ? u.at.slice(0, 4) : null, crowd: cr });
    }
    G.reset(); return out;
  }, GUARDS);
  check('1981 GB6 guards: zu, nu, dun, che, wz each drawn as its sprite (no crowd model), buffer shows the page cell in palette colours (>= 98 %)',
    b.length === 5 && b.every((u) => u.n === 1 && u.alone && u.r >= 0.98 && u.op >= 300 && u.crowd === 0), JSON.stringify(b));

  // 1982 Attack frames follow the game: a 卒 2.4 m from the player winds up its thrust; while the windup runs the sprite shows only windup frames
  // (before the sheet's strike frame), never going back; the first drawn frame after the move resolves shows the strike frame or later; the
  // attack ends on the still or move frames. Same for a gold man's slam on the bridge (windup 1 s stretched over the sheet's windup frames).
  const c = await g(async () => {
    const G = __game, m = await __gb6Meta(), o = { zu: [], gold: [] };
    G.setSeed(12345); G.setBots(0); G.reset(); G.teleport(-7, -6); G.setHp(1e9);
    G.guardSpawn('huangjia', ['zu'], -7, -3.6, { fz: -1, open: true });
    const A = m.units.zu.anims.atk_thrust; let was = false;
    for (let i = 0; i < 600; i++) {
      G.step(1); const r = G.guards(), u = r.list.find((v) => v.alive), inW = !!(u && u.st === 1);
      const s = await __gb6Shot((v) => v.key === 'zu'), q = s.units[0]; if (!q) continue;
      const f = await __gb6Frame('zu', 'atk_thrust', q.cell);
      if (inW || (was && !inW)) o.zu.push([inW ? 1 : 0, f]);
      if (was && !inW) break;
      was = inW;
    }
    o.zuStrike = A.strike;
    G.setMode('palace'); G.pieces2(true, true); G.reset(); G.step(1);
    const R = Object.fromEntries(G.palace().rooms.map((r) => [r.id, r]));
    G.teleport(R.bridge.x1 - 3, R.bridge.cz); G.step(2); G.giantWake();
    const w1 = G.pieces2State().giants.find((x) => x.st === 1); G.teleport(w1.x, w1.z + 2.4);
    // The first giant to start a windup is followed (giant index i = gold man CONFIG.PXS.units.men[i]).
    let gw = false, gi = -1, key = '';
    const men = G.config.PXS.units.men;
    for (let i = 0; i < 60 * 12; i++) {
      G.step(1); const gs = G.pieces2State().giants;
      if (gi < 0) gi = gs.findIndex((x) => x.st === 3);
      if (gi < 0) continue;
      const x = gs[gi], inW = x.st === 3; key = 'gold_' + men[x.i];
      const q = (await __gb6Shot((v) => v.key === key)).units[0];
      if (inW && q) o.gold.push([1, await __gb6Frame(key, 'atk_' + x.cur, q.cell), x.cur]);
      else if (gw && !inW && q) { o.gold.push([0, await __gb6Frame(key, 'atk_slam', q.cell), await __gb6Frame(key, 'atk_sweep', q.cell)]); break; }
      gw = inW;
    }
    o.goldStrike = key ? m.units[key].anims.atk_slam.strike : -1;
    G.setMode('rumble'); G.reset(); return o;
  });
  const mono = (rows) => rows.filter((r) => r[0] === 1).every((r, i, a) => i === 0 || r[1] >= a[i - 1][1]);
  const zuW = c.zu.filter((r) => r[0] === 1), zuAfter = c.zu.find((r) => r[0] === 0), gW = c.gold.filter((r) => r[0] === 1), gAfter = c.gold.find((r) => r[0] === 0);
  check('1982 GB6 attack frames: 卒 and gold man show only windup frames (rising) through the game windup, the strike frame or later once the move resolves',
    zuW.length >= 10 && zuW.every((r) => r[1] >= 0 && r[1] < c.zuStrike) && mono(c.zu) && zuW[zuW.length - 1][1] === c.zuStrike - 1 && zuAfter && zuAfter[1] >= c.zuStrike
    && gW.length >= 30 && gW.every((r) => r[1] >= 0 && r[1] < c.goldStrike) && mono(c.gold) && gAfter && Math.max(gAfter[1], gAfter[2]) >= c.goldStrike,
    JSON.stringify({ zu: c.zu.map((r) => r.join('')).join(' '), gold: c.gold.map((r) => r.slice(0, 2).join('')).join(' '), zs: c.zuStrike, gs: c.goldStrike }));

  // 1983 Gold men on the bridge (8 asleep + 4 woken, as check 1005), shot while the woken ones still stand at home in their wake: every giant in
  // view is its sprite (rig hidden); the asleep ones show their asleep cells (patina pages), the woken ones not; every man drawn alone (no other
  // unit's rect or DG's over it) matches its page cell (>= 98 %), with at least one asleep and one woken man alone. A woken man carries his health
  // bar and his tell drawn over the sprite by design (measured: up to 6 % of his opaque texels), so each woken man >= 90 % and the best >= 98 %.
  const d = await g(async () => {
    const G = __game, m = await __gb6Meta(); G.setSeed(12345); G.setMode('palace'); G.pieces2(true, true); G.reset(); G.step(1);
    const R = Object.fromEntries(G.palace().rooms.map((r) => [r.id, r]));
    G.teleport(R.bridge.x1 - 3, R.bridge.cz); G.step(2);
    for (let k = 0; k < 4; k++) G.giantWake();
    G.step(10);
    const s = await __gb6Shot((u) => u.key.startsWith('gold_')), o = { n: s.units.length, rig: s.units.filter((u) => u.rigOn).length, asleep: [], awake: [] };
    const isAsleep = (u) => { const A = m.units[u.key].anims.asleep; return u.cell >= A.first && u.cell < A.first + 8; };
    o.cells = s.units.map((u) => (isAsleep(u) ? 'a' : 'w')).join('');
    // Then each man in turn with the player 6 m east of his home (he stands mid-screen): matched when nothing is drawn over him.
    const men = G.config.PXS.units.men, gs = G.pieces2State().giants;
    for (let i = 0; i < gs.length; i++) {
      G.teleport(gs[i].hx + 6, gs[i].hz); G.step(1);
      const q = (await __gb6Shot((u) => u.key === 'gold_' + men[gs[i].i])).units[0];
      if (q) (isAsleep(q) ? o.asleep : o.awake).push(q.alone ? +q.r.toFixed(3) : -1);
    }
    o.st = G.pieces2State().giants.map((x) => x.st);
    G.setMode('rumble'); G.reset(); return o;
  });
  // (-1 = drawn over by another unit or DG: not matched.)
  check('1983 GB6 gold men: in view = sprites (rigs hidden), asleep men on asleep cells and woken men not, every man drawn alone matches the page (>= 98 %), at least one of each',
    d.n >= 4 && d.rig === 0 && d.cells.split('w').length - 1 === d.st.filter((x) => x >= 1 && x <= 4).length
    && d.asleep.some((r) => r >= 0) && d.awake.some((r) => r >= 0.98) && d.asleep.every((r) => r < 0 || r >= 0.98) && d.awake.every((r) => r < 0 || r >= 0.9), JSON.stringify(d));

  // 1984 The Tiger Demon in the hunt 6 m from the player, the crab and the deer forced to a spot next to the player: each drawn as its sprite (rig
  // hidden), buffer shows the page cell (>= 98 %); a hit tints the tiger white for whiteMs then gold for goldMs (game time), then none.
  const e = await g(async () => {
    const G = __game, C = G.config.PXS.hit, o = {};
    G.setSeed(12345); G.setBots(0); G.reset(); G.setHp(1e9); G.startHunt();
    for (let i = 0; i < 60 * 20 && G.hunt().phase !== 'hunt'; i++) G.step(1);
    const s0 = G.state(); G.placeUnit(0, s0.x + 6, s0.z); G.step(1);
    const t = await __gb6Shot((u) => u.key === 'tiger'); o.tiger = t.units.map((u) => ({ r: +u.r.toFixed(3), rig: u.rigOn, op: u.op }));
    o.phase = G.hunt().phase; const hp0 = G.hunt().units[0].hp; G.hitUnit(0, 50); o.hp = [hp0, G.hunt().units[0].hp]; const tint = [];
    for (let i = 0; i < 6; i++) { const q = (await __gb6Shot((u) => u.key === 'tiger')).units[0]; tint.push(q ? q.mode : -1); G.step(1); }
    o.tint = tint; o.step = G.config.STEP;
    G.reset(); G.setHp(1e9); const sp = G.spots;
    for (const [i, k] of [[0, 'crab'], [1, 'wanderer']]) {
      G.forceNeutral(i, 0, 0, 1); G.step(1); const n = G.neutrals().list[i]; G.teleport(n.x - 5, n.z); G.step(1);
      const s = await __gb6Shot((u) => u.key === k); o[k] = s.units.map((u) => ({ r: +u.r.toFixed(3), rig: u.rigOn, op: u.op }));
      G.reset(); G.setHp(1e9);
    }
    o.white = C.whiteMs; o.gold = C.goldMs; return o;
  });
  // At STEP s per logic step: the first shot right after the hit is white (0 ms), gold follows within whiteMs + goldMs, then 0.
  check('1984 GB6 tiger, crab, deer: drawn as sprites (rig hidden), buffer shows the page cell (>= 98 %); a hit on the tiger tints white, then gold, then none',
    ['tiger', 'crab', 'wanderer'].every((k) => e[k].length === 1 && !e[k][0].rig && e[k][0].r >= 0.98 && e[k][0].op >= 300)
    && e.hp[1] < e.hp[0] && e.tint[0] === 1 && e.tint.includes(2) && e.tint[e.tint.length - 1] === 0, JSON.stringify(e));

  // 1985 A new run in the same page: every unit's sprite state starts afresh (none shown, no attack carried, no tint).
  const f = await g(async () => {
    const G = __game; G.setSeed(12345); G.reset(); G.teleport(-7, -6); G.setHp(1e9);
    G.guardSpawn('huangjia', ['zu', 'nu'], -7, -3.6, { fz: -1, open: true });
    for (let i = 0; i < 40; i++) { G.step(1); G.pxRead(0, 0, 1, 1); }
    const was = G.px().units.length; G.reset(); const now = G.px().units; return { was, now: now.length };
  });
  check('1985 GB6 new run: sprite states reset (units shown before, none carried into the new run)', f.was >= 2 && f.now === 0, JSON.stringify(f));

  // 1986 Fallback: with one gold man's page blocked (retried, then failed), the giants keep their 3D rigs (kind off), every other kind stays a
  // sprite, and the palace with the giants awake runs with no page error.
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg = await ctx.newPage(), perr = [];
  pg.on('pageerror', (x) => perr.push(String(x).slice(0, 160)));
  await pg.route('**/assets/px/units/page_gold_bell_*.png', (r) => r.abort());
  await pg.goto(URL0, { timeout: 120000 }); await pg.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  await idle(pg);
  const h = await pg.evaluate(() => {
    const G = __game; G.setSeed(12345); G.setMode('palace'); G.pieces2(true, true); G.reset(); G.step(1);
    const R = Object.fromEntries(G.palace().rooms.map((r) => [r.id, r])); G.teleport(R.bridge.x1 - 3, R.bridge.cz); G.step(2); G.giantWake(); G.step(120); G.pxRead(0, 0, 1, 1);
    const x = G.px(); return { kinds: x.unitKinds, failed: x.unitsFailed, giants: x.units.filter((u) => u.key.startsWith('gold_')).length, rigs: G.chars().on };
  });
  await ctx.close();
  check('1986 GB6 fallback: a gold man page blocked = giants keep their rigs (kind off), guards, tiger, neutrals stay sprites, no page error',
    !h.kinds.giants && h.kinds.guards && h.kinds.tiger && h.kinds.neutrals && h.failed.includes('gold_bell') && h.giants === 0 && h.rigs >= 1 && perr.length === 0, JSON.stringify({ h, perr }));
}

// Game batch GB8 checks (1987-1988): palace props as pixel sprites (CONFIG.PXS.props; art/px/qin-chibi/tools/prop_render.mjs, prop_px.py,
// pack_props.py; src/palace_art.js PX). Called from tests/run.mjs after gb6Checks (its page helpers are set up there).
export async function gb8Checks(g, check, page, browser, URL0) {
  // 1987 In the palace, each hall visited in turn (the player teleported in): the props page is on; every listed prop's meshes are on layer 1
  // (not drawn by the camera) with the shadow casters kept and the sun's shadow camera on layer 1; every prop in an attached room is drawn (one
  // instance each, no overflow) on the cell of its state (鼎 lit or dry, vat intact or cracked); every prop drawn alone inside the buffer matches its
  // page cell in the palette's colours (>= 98 %); the 鼎 drawn (its 3D flame and glow cards lie over it by design) and the vat and clock matched.
  // A fresh palace set (Royal Rumble first takes the art away, as check 1960 does): the set built here is the one judged, not one kept from an
  // earlier check.
  await g(() => { const G = __game; G.setSeed(12345); G.pickMode('rumble'); G.pickSchool(0); });
  await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  await g(() => { const G = __game; G.setSeed(12345); G.pickMode('palace'); G.pickSchool(0); });
  await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  const b = await g(async () => {
    const G = __game, m = await (await fetch('assets/px/props/props.json')).json(), o = { rooms: 0, bad: [], matched: {}, layer: [], kinds: {}, sunL1: false, on: false };
    const pb = await (await fetch('assets/px/props/' + m.pages[0].file)).blob(), bm = await createImageBitmap(pb, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
    const cv = new OffscreenCanvas(bm.width, bm.height), cx = cv.getContext('2d'); cx.drawImage(bm, 0, 0); const d = cx.getImageData(0, 0, bm.width, bm.height).data;
    const over = (p, q) => p[0] < q[0] + q[2] && q[0] < p[0] + p[2] && p[1] < q[1] + q[3] && q[1] < p[1] + p[3];
    for (const r of G.palace().rooms.filter((q) => q.type === 'hall' || q.type === 'core' || q.type === 'court')) {
      G.teleport((r.x0 + r.x1) / 2, (r.z0 + r.z1) / 2); G.step(20); G.pxRead(0, 0, 1, 1);
      const x = G.px(), P = x.props, gl = document.querySelector('canvas').getContext('webgl2'); o.rooms++; o.on = P.on; o.sunL1 = P.sunL1; o.diag = { kinds: P.kinds.length, pxOn: P.pxOn, list: P.list.length, art: G.load().palace, pxs: G.config.PXS.on && G.config.PXS.props.on };
      const shown = P.list.filter((q) => q.shown);
      // one instance per prop shown, plus the pixel fire over each lit 鼎 (CONFIG.PXS.props.fire)
      const fires = G.config.PXS.props.fire ? shown.filter((q) => q.kind === 'ding' && q.lit).length : 0;
      if (P.n !== shown.length + fires || P.ov) o.bad.push({ room: r.id, n: P.n, shown: shown.length, fires, ov: P.ov });
      for (const q of P.list) if (q.l1[0] === 0) o.layer.push(q.kind);
      for (const q of shown) {
        o.kinds[q.kind] = (o.kinds[q.kind] || 0) + 1;
        const want = q.kind === 'ding' ? m.units[q.lit ? 'ding_lit' : 'ding_dry'] : q.kind === 'vat' ? m.units[q.st === 1 ? 'vat_cracked' : 'vat'] : null;
        if (want && P.ids[q.kind === 'ding' ? (q.lit ? 'ding_lit' : 'ding_dry') : (q.st === 1 ? 'vat_cracked' : 'vat')] !== q.cell) o.bad.push({ room: r.id, kind: q.kind, cell: q.cell, state: q.kind === 'ding' ? q.lit : q.st });
        const at = q.at, inside = at[0] >= 0 && at[1] >= 0 && at[0] + at[2] <= x.bw && at[1] + at[3] <= x.bh;
        const alone = inside && !shown.some((v) => v !== q && v.at && over(at, v.at)) && !x.units.some((v) => v.at && over(at, v.at)) && !(x.pxs.vis && over(at, [x.pxs.left, x.pxs.bottom, 64, 64]));
        if (!alone) continue;
        const [left, bottom, w, h, px, py] = at, buf = new Uint8Array(w * h * 4); gl.readPixels(left, bottom, w, h, gl.RGBA, gl.UNSIGNED_BYTE, buf);
        let op = 0, same = 0;
        for (let y = 0; y < h; y++) for (let xx = 0; xx < w; xx++) {
          const idx = d[((py + y) * bm.width + px + xx) * 4]; if (!idx) continue; op++;
          const hex = parseInt(m.palette[idx - 1].slice(1), 16), bi = ((h - 1 - y) * w + xx) * 4;
          if (Math.abs(buf[bi] - (hex >> 16)) <= 2 && Math.abs(buf[bi + 1] - ((hex >> 8) & 255)) <= 2 && Math.abs(buf[bi + 2] - (hex & 255)) <= 2) same++;
        }
        const rr = same / Math.max(1, op); o.matched[q.kind] = Math.max(o.matched[q.kind] || 0, +rr.toFixed(3));
        if (rr < 0.98) o.bad.push({ room: r.id, kind: q.kind, r: +rr.toFixed(3), op });
      }
    }
    G.pickMode('rumble'); G.pickSchool(0); return o;
  });
  await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  check('1987 GB8 props: page on, props on layer 1 (shadow casters kept, sun shadow camera on layer 1), every prop in an attached room drawn on its state cell, alone ones match the page (>= 98 %); 鼎 drawn, vat and clock matched',
    b.on && b.sunL1 && b.rooms >= 3 && b.bad.length === 0 && b.layer.length === 0 && b.kinds.ding >= 1 && ['vat', 'clock'].every((k) => b.matched[k] >= 0.98), JSON.stringify(b));

  // 1988 Fallback: with the props page blocked (retried, then failed), the palace builds its 3D props as before (none moved to layer 1, none drawn
  // as a sprite) and runs with no page error.
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg = await ctx.newPage(), perr = [];
  pg.on('pageerror', (x) => perr.push(String(x).slice(0, 160)));
  await pg.route('**/assets/px/props/page_props_0.png', (r) => r.abort());
  await pg.goto(URL0, { timeout: 120000 }); await pg.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  await pg.evaluate(() => { const G = __game; G.setSeed(12345); G.pickMode('palace'); G.pickSchool(0); });
  await pg.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  const c = await pg.evaluate(() => { const G = __game; const r = G.palace().rooms.find((q) => q.type === 'hall'); G.teleport((r.x0 + r.x1) / 2, (r.z0 + r.z1) / 2); G.step(20); G.pxRead(0, 0, 1, 1); const P = G.px().props; return { on: P.on, failed: P.failed, n: P.n, list: P.list.length, hidden: P.list.filter((q) => q.l1[0] > 0).length, art: G.load().palace }; });
  await ctx.close();
  // 1992 Load order: with the props page held back (its response delayed 15 s), the palace set builds its props first as 3D; once the page arrives
  // they become sprites (meshes to layer 1, each prop in the attached room drawn), with no page error.
  const ctx2 = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg2 = await ctx2.newPage(), perr2 = [];
  pg2.on('pageerror', (x) => perr2.push(String(x).slice(0, 160)));
  await pg2.route('**/assets/px/props/page_props_0.png', async (r) => { await new Promise((ok) => setTimeout(ok, 15000)); await r.continue(); });
  await pg2.goto(URL0, { timeout: 120000 }); await pg2.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  await pg2.evaluate(() => { const G = __game; G.setSeed(12345); G.pickMode('palace'); G.pickSchool(0); });
  await pg2.waitForFunction(() => !__game.loadBusy() && __game.px().props.on, null, { timeout: 240000 }).catch(() => {});
  const e = await pg2.evaluate(() => { const G = __game; const r = G.palace().rooms.find((q) => q.type === 'hall'); G.teleport((r.x0 + r.x1) / 2, (r.z0 + r.z1) / 2); G.step(20); G.pxRead(0, 0, 1, 1); const P = G.px().props; return { on: P.on, n: P.n, list: P.list.length, hidden: P.list.filter((q) => q.l1[0] > 0).length, shown: P.list.filter((q) => q.shown).length, art: G.load().palace }; });
  await ctx2.close();
  check('1992 GB8 props page late: the palace built first keeps working, its props become sprites when the page arrives (all hidden from the camera, shown ones drawn)',
    e.on && e.list > 0 && e.hidden === e.list && e.shown >= 1 && e.n >= e.shown && e.art === 'ready' && perr2.length === 0, JSON.stringify({ e, perr2 }));
  check('1988 GB8 props fallback: page blocked = 3D props as before (none moved to layer 1, none drawn), palace ready, no page error', !c.on && c.failed !== '' && c.n === 0 && c.hidden === 0 && c.art === 'ready' && perr.length === 0, JSON.stringify({ c, perr }));
}

// Game batch GB10 check (1989): the hunt's stalker and howler as pixel sprites (CONFIG.PXS.units.minions; rendered from their 3D rigs,
// art/px/qin-chibi/tools/unit_render.mjs + unit_sheets.py). Uses the GB6 page helpers (__gb6Shot).
export async function gb10Checks(g, check) {
  // 1989 In the hunt, the stalker and the howler each placed 5 m beside the player: drawn as their sprites (rigs hidden), on the minions' kind,
  // the buffer under each (alone, inside the buffer) shows its page cell (>= 98 %; a hit-tinted one against its flat fill).
  const a = await g(async () => {
    const G = __game, o = {};
    G.setSeed(12345); G.setBots(0); G.reset(); G.setHp(1e9); G.startHunt();
    for (let i = 0; i < 60 * 20 && G.hunt().phase !== 'hunt'; i++) G.step(1);
    const s0 = G.state();
    for (const [i, k, dx] of [[1, 'stalker', 5], [2, 'howler', -5]]) {
      G.placeUnit(0, s0.x, s0.z - 12); G.placeUnit(1, s0.x + 40, s0.z); G.placeUnit(2, s0.x + 40, s0.z + 4); G.placeUnit(i, s0.x + dx, s0.z); G.step(1);
      const sh = await __gb6Shot((u) => u.key === k); o[k] = sh.units.map((u) => ({ r: +u.r.toFixed(3), alone: u.alone, rig: u.rigOn, op: u.op, cell: u.cell }));
    }
    o.kinds = G.px().unitKinds; G.reset(); return o;
  });
  check('1989 GB10 stalker and howler: drawn as sprites (rigs hidden), minions kind on, each alone one matches its page cell (>= 98 %)',
    a.kinds.minions && ['stalker', 'howler'].every((k) => a[k].length >= 1 && a[k].every((u) => !u.rig) && a[k].some((u) => u.alone && u.r >= 0.98 && u.op >= 300)), JSON.stringify(a));
}

// Check 1990 (DG's hit flinch and death in the game, out/px54; CONFIG.PXS.dg.hurt): in DG's own run (menu key 1, as 1905), a blow plays the
// flinch on the hurt atlas with the white-then-gold tint, then he is back on idle; at 0 health the fall plays on the hurt atlas and holds its
// last frame; the hurt atlas is drawn only then (no instance while standing); a new run starts him on idle.
export async function gb11Checks(check, browser, URL0) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg = await ctx.newPage(), perr = [];
  pg.on('pageerror', (x) => perr.push(String(x).slice(0, 160)));
  await pg.goto(URL0, { timeout: 120000 }); await pg.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  await pg.evaluate(() => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); });
  await pg.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  const a = await pg.evaluate(() => {
    const G = __game, C = G.config.PXS.dg.hurt, o = { hit: [], cols: C.cols };
    G.setHp(1e6); G.step(2); G.pxRead(0, 0, 1, 1); const p0 = G.px().pxs; o.stand = { anim: p0.anim, n: p0.hurt.n, on: p0.hurt.on };
    G.damage(5);
    for (let i = 0; i < 14; i++) { G.pxRead(0, 0, 1, 1); const p = G.px().pxs; o.hit.push([p.anim, p.f, p.hurt.mode, p.hurt.n]); G.step(1); }
    G.setHp(1); G.damage(50); G.step(1);
    return o;
  });
  // The fall plays over drawn frames (the game's clock stops at his death): sampled each drawn frame until it holds its last frame (cap 600 frames).
  // A slow drawn frame can pass the first fall frame before the first sample (final-suite2 46648479317 began on frame 4): only the order is judged.
  a.death = await pg.evaluate(async () => { const G = __game, out = [];
    for (let i = 0; i < 600; i++) { await new Promise((r) => requestAnimationFrame(r)); const p = G.px().pxs; out.push([p.anim, p.f]); if (p.f === 8 && out.filter((q) => q[1] === 8).length > 20) break; }
    return out; });
  a.after = await pg.evaluate(() => { const G = __game; G.setSeed(12345); G.reset(); G.pxRead(0, 0, 1, 1); const p1 = G.px().pxs; return { anim: p1.anim, n: p1.hurt.n, dead0: p1.hurt.dead0 }; });
  // 1991 A champion (the third) brought beside DG: a blow plays its flinch (the atlas's hit frames) then idle/run; broken, it plays its fall on
  // drawn frames and holds the last frame (out/px62).
  const b = await pg.evaluate(() => {
    const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' }));
    return true;
  });
  await pg.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  const c = await pg.evaluate(async () => {
    const G = __game, d = G.dg(), s = G.state(), k = 2, sch = d.champions[k].school, o = { hit: [], death: [] }; G.setHp(1e9);
    for (let i = 0; i < d.botN; i++) G.palSimSet(i, i === k ? d.room : 'hall_' + d.champions[i].school, 100, 0);
    G.stunBot(k, 5); G.placeBot(k, s.x + 3, s.z); G.step(2); G.placeBot(k, s.x + 3, s.z); G.step(1);
    const m = G.px().atlas[sch]; o.meta = m;
    G.hitBy(-1, k, 1);
    for (let i = 0; i < 16; i++) { G.pxRead(0, 0, 1, 1); const q = G.px().cast.find((v) => v.school === sch); o.hit.push(q.anim[0] + (q.cell % m.perDir)); G.stunBot(k, 5); G.step(1); }
    // Breaking a champion opens DG's upgrade pick (the game holds): the first card is taken (key 1), then the fall plays.
    G.hitBy(-1, k, 1e7); await new Promise((r) => requestAnimationFrame(r)); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' }));
    for (let i = 0; i < 400; i++) { await new Promise((r) => requestAnimationFrame(r)); const q = G.px().cast.find((v) => v.school === sch); o.death.push(q.vis ? q.anim[0] + (q.cell % m.perDir) : '-'); if (o.death.filter((v) => v === o.death[o.death.length - 1]).length > 40 && q.vis) break; }
    return o;
  });
  await ctx.close();
  const pd = c.meta.perDir, hitSeen = c.hit.filter((v) => v[0] === 'h').map((v) => +v.slice(1)), dSeen = c.death.filter((v) => v[0] === 'd').map((v) => +v.slice(1));
  check('1991 champion hurt: a blow plays its hit frames then idle/run; broken = its fall frames in order, holding the last',
    hitSeen.length >= 2 && hitSeen[0] === pd - 9 && /[ir]\d+$/.test(c.hit[c.hit.length - 1]) && dSeen.length >= 30 && dSeen[0] === pd - 6 && dSeen[dSeen.length - 1] === pd - 1
    && dSeen.every((f, i) => i === 0 || f >= dSeen[i - 1]), JSON.stringify({ hit: c.hit, death: c.death.filter((v, i) => i % 8 === 0), pd }));
  const hitF = a.hit.filter((r) => r[0] === 'hit').map((r) => r[1]), dF = a.death.filter((r) => r[0] === 'death').map((r) => r[1]);
  check('1990 DG hurt: hit = flinch frames 0-2 on the hurt atlas with white then gold tint, then idle; death = fall frames 3-8 holding 8; none drawn standing; new run on idle',
    a.stand.on && a.stand.n === 0 && a.stand.anim !== 'hit' && hitF.length >= 2 && hitF[0] === 0 && a.hit[0][2] === 1 && a.hit.some((r) => r[2] === 2)
    && a.hit[a.hit.length - 1][0] !== 'hit' && a.hit[a.hit.length - 1][3] === 0 && dF.length >= 20 && dF.every((f) => f >= 3 && f <= 8) && dF[dF.length - 1] === 8 && dF.every((f, i) => i === 0 || f >= dF[i - 1])
    && a.after.anim === 'idle' && a.after.n === 0 && a.after.dead0 === -1 && perr.length === 0, JSON.stringify({ hit: a.hit.slice(0, 8), death: a.death.filter((r, i) => i % 10 === 0), after: a.after, stand: a.stand, perr }));
}
