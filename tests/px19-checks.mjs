// Batch PX1 checks (1900-1904): the pixel view (CONFIG.PIXEL; owner 29 Nov 11:25-11:27: pixel look approved, 3D rooms with 2D characters) and
// DG, the player drawn as a pixel sprite. Called from tests/run.mjs with g (evaluate), check, the page, the browser and the test URL.
// Every wait is on a condition with a large cap, never on the clock alone.

const idle = (page) => page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 120000 });

export async function px19Checks(g, check, page, browser, URL0) {
  const C = await g(() => __game.config.PIXEL);
  await g(() => { const G = __game; G.setSeed(12345); G.pickMode('palace'); G.pickSchool(0); });
  await idle(page);
  const frames = () => page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  await frames();

  // 1900 The view: buffer = window / k (k = round(height / PIXEL.h), whole pixels), canvas shown at exactly k times it, no antialiasing,
  // camera aspect = the buffer's own.
  const v = await g(() => ({ px: __game.px(), W: innerWidth, H: innerHeight }));
  const k = Math.max(1, Math.round(v.H / C.h));
  // An odd window (1365 x 767: k 2, not a whole multiple) rounds the buffer down; the window size is restored afterwards.
  await page.setViewportSize({ width: 1365, height: 767 }); await frames();
  const o = await g(() => __game.px());
  const odd = { ok: o.k === 2 && o.bw === 682 && o.bh === 383 && o.cssW === 1364 && o.cssH === 766, k: o.k, bw: o.bw, bh: o.bh, cssW: o.cssW, cssH: o.cssH };
  await page.setViewportSize({ width: v.W, height: v.H }); await frames();
  check('1900 pixel view: buffer = window / k (whole), canvas shown at k x, no antialias, camera aspect = buffer',
    v.px.on && v.px.k === k && v.px.bw === Math.floor(v.W / k) && v.px.bh === Math.floor(v.H / k) && v.px.cssW === v.px.bw * k && v.px.cssH === v.px.bh * k
    && !v.px.aa && Math.abs(v.px.aspect - v.px.bw / v.px.bh) < 1e-9 && odd.ok, JSON.stringify({ v, odd }));

  // Game changed on purpose (owner 29 Nov 21:04, PX11): DG is his 3D model (check 1966); the sprite is drawn only when his model file fails. So
  // 1901-1904 run in their own page with assets/models/suits/dg.glb blocked: the sprite fallback.
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg = await ctx.newPage(), perr = [];
  pg.on('pageerror', (x) => perr.push(String(x).slice(0, 160)));
  await pg.route('**/assets/models/suits/dg.glb', (r) => r.abort());
  await pg.goto(URL0, { timeout: 120000 }); await pg.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  // DG's run as the player starts it (menu key 1), as checks 1963/1964 do.
  await pg.evaluate(() => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); });
  await idle(pg);
  const gp = (f, a) => pg.evaluate(f, a);
  const pframes = () => pg.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  await pframes();

  // 1901 Model file blocked: DG falls back to the sprite in his palace run: built under the card (no failure), shown, the player's suit rig and
  // his 3D rig absent, his ground shadow (playerBlob) at PIXEL.blobR (moved here from 1960: the sprite's size), no page error.
  const fb = await gp(() => ({ d: __game.px().dg, rig: __game.chars().dgRig, failed: __game.chars().failed, dgFail: __game.chars().dgFail, run: __game.dg().on }));
  const d = fb.d;
  check('1901 DG model file blocked: only his model is missed (no other character fails), the sprite fallback is on and shown in his run, built under the card, no suit rig or 3D rig, ground shadow at blobR',
    fb.run && d.on && d.failed === '' && d.vis && !d.rigOn && d.shown >= 1 && fb.rig === null && fb.dgFail === true && fb.failed.length === 0
    && d.blob && Math.abs(d.blobR - C.blobR) < 1e-6 && perr.length === 0, JSON.stringify({ fb, perr }));

  // 1902 Whole pixels at every camera distance: over 24 drawn moves in 8 directions (the framing changes distance), DG is exactly dgW x dgH
  // buffer pixels and its bottom-left corner sits on whole buffer pixels.
  const bad = [];
  for (let i = 0; i < 24; i++) {
    const a = (i % 8) * Math.PI / 4;
    await gp((a) => { __game.setMove(Math.cos(a) * 0.8, Math.sin(a) * 0.8); __game.step(12); __game.clearMove(); }, a);
    await pframes();
    const p = (await gp(() => __game.px())).dg;
    const whole = (x) => Math.abs(x - Math.round(x)) < 1e-3;
    if (!p.vis || Math.abs(p.wPx - C.dgW) > 1e-3 || Math.abs(p.hPx - C.dgH) > 1e-3 || !whole(p.left) || !whole(p.bottom)) bad.push({ i, p });
  }
  check('1902 DG exactly dgW x dgH buffer px with its corner on whole pixels, 24 drawn moves in 8 directions', bad.length === 0, JSON.stringify(bad.slice(0, 3)));

  // 1903 Facing: the sheet faces left; moving right mirrors it, moving left shows it as drawn.
  await gp(() => { __game.setMove(0.9, 0); __game.step(12); __game.clearMove(); }); await pframes();
  const fr = (await gp(() => __game.px())).dg.flip;
  await gp(() => { __game.setMove(-0.9, 0); __game.step(12); __game.clearMove(); }); await pframes();
  const fl = (await gp(() => __game.px())).dg.flip;
  check('1903 DG faces the way it moves (right = mirrored, left = as drawn)', fr === -1 && fl === 1, JSON.stringify({ fr, fl }));

  // 1904 The idle breathes on drawn time: the frame changes within the cap (one frame is dgFrameS seconds).
  const f0 = (await gp(() => __game.px())).dg.f;
  const moved = await pg.waitForFunction((f0) => __game.px().dg.f !== f0, f0, { timeout: Math.max(10000, C.dgFrameS * 6000) }).then(() => true, () => false);
  check('1904 DG idle frame advances on drawn time', moved, JSON.stringify({ f0, f1: (await gp(() => __game.px())).dg.f }));
  await ctx.close();
}

// Batch PX3 check (1960): the Qin Court Pixel room textures (owner 29 Nov 14:57: style approved) and one ground shadow under DG.
export async function px3Checks(g, check, page) {
  const toRumble = () => { const G = __game; G.setSeed(12345); G.pickMode('rumble'); G.pickSchool(0); };
  const toPalace = () => { const G = __game; G.setSeed(12345); G.pickMode('palace'); G.pickSchool(0); };
  // 1960 With CONFIG.PIXEL.tex on, a fresh palace set maps the hall floor and wall (index materials) and the court/corridor floors, rammed earth and
  // corridor walls (art kit) to the 96 x 96 pixel PNGs (24 texels per metre over the 4 m tiling), NearestFilter, not compressed, all loaded
  // ('px' in the card's log); pillars and doors keep the painted set (not 96 px); DG has no ground shadow of his own and playerBlob is in the scene
  // (game changed on purpose, PX11: under his 3D model it is the suits' 0.6 m blob; the sprite's blobR is checked in 1901).
  // Then the floor file is blocked: the hall floor falls back to the painted image (never a box colour), the rest stay pixel.
  await g(toRumble); await g(toPalace);
  await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  const a = await g(() => { const G = __game, x = G.px(), l = G.load(); return { tex: x.tex, own: x.dg.ownShadow, blob: x.dg.blob, blobR: x.dg.blobR, wantR: G.config.PIXEL.blobR, palace: l.palace, fmt: l.led.fmt, failed: l.led.failed, map: G.config.PIXEL.tex.map }; });
  const pxK = ['palFloor', 'palWall', 'palStone', 'palTiles', 'palEarth', 'palEarthCore', 'palMural'];
  const isPx = (t) => !!t && t.w === 96 && t.h === 96 && t.mag && !t.compressed;
  check('1960 pixel room textures: hall floor/wall + kit floors, earth, corridor walls = 96 px PNG, nearest, all loaded; pillar/door painted; one ground shadow (playerBlob, no DG.shadow; 0.6 m, the suits\' size, under his 3D model)',
    a.palace === 'ready' && a.failed.length === 0 && pxK.every((k) => isPx(a.tex[k])) && !isPx(a.tex.palPillar) && !isPx(a.tex.palDoor) && !!a.tex.palPillar
    && a.fmt.includes('hall_floor:px') && a.fmt.includes('hall_wall:px') && !a.own && a.blob && Math.abs(a.blobR - 0.6) < 1e-6, JSON.stringify(a));
  await page.route('**/assets/px/tex/floor_red.png', (r) => r.abort());
  await g(toRumble); await g(toPalace);
  await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  const b = await g(() => { const x = __game.px(), l = __game.load(); return { floor: x.tex.palFloor, wall: x.tex.palWall, palace: l.palace, fmt: l.led.fmt, failed: l.led.failed }; });
  await page.unroute('**/assets/px/tex/floor_red.png');
  check('1960b pixel floor file blocked: hall floor falls back to the painted image (not box, not px), the wall stays pixel, set ready',
    b.palace === 'ready' && b.failed.length === 0 && !!b.floor && !isPx(b.floor) && isPx(b.wall) && !b.fmt.includes('hall_floor:px'), JSON.stringify(b));
  await g(toRumble);
  await g(() => { const G = __game; G.setMode('rumble'); G.setSeed(12345); G.reset(); });
}

// Batch PX8 check (1965): the palace camera moves in whole buffer pixels (CONFIG.PIXEL.camSnap; owner 29 Nov 16:18 "pixels still look wobbly").
export async function px8Checks(g, check, page) {
  const start = () => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); };
  await g(start);
  await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  // 1965 DG moved east in 24 steps of 0.037 m (sub-pixel steps): a fixed floor point beside him keeps the same fractional buffer-pixel position
  // in x and y every time (the world moves in whole pixels), and the camera itself moved (it follows DG).
  const a = await g(() => {
    const G = __game, s = G.state(), fr = (v) => v - Math.floor(v), xs = [], ys = [];
    G.setHp(1e9); let c0 = null, c1 = null;
    for (let i = 0; i < 24; i++) { G.teleport(s.x + i * 0.037, s.z); G.step(1); G.teleport(s.x + i * 0.037, s.z); const p = G.pxProject(s.x + 1.5, s.y, s.z); xs.push(fr(p.x)); ys.push(fr(p.y)); if (!c0) c0 = p; c1 = p; }
    const spread = (L) => { const d = L.map((v) => Math.min(Math.abs(v - L[0]), 1 - Math.abs(v - L[0]))); return Math.max(...d); };
    return { sx: spread(xs), sy: spread(ys), moved: Math.abs(c1.cx - c0.cx), snap: G.config.PIXEL.camSnap, xs: xs.slice(0, 6).map((v) => +v.toFixed(3)) };
  });
  check('1965 pixel camera: a floor point keeps its sub-pixel phase while DG walks in sub-pixel steps (world moves in whole buffer pixels); camera follows',
    a.snap && a.sx < 0.02 && a.sy < 0.02 && a.moved > 0.3, JSON.stringify(a));
  await g(() => { const G = __game; G.setMode('rumble'); G.setSeed(12345); G.reset(); });
}
