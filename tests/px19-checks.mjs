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
  // Game changed on purpose (GB1, owner 30 Nov art reset + 1 Dec 13:09): DG is his PXS 8-direction sheet (1905-1907); his 2-frame sprite is the
  // fallback when that sheet fails, so 1901-1904 block assets/px/dg_8dir.png (dg.glb is no longer loaded: DG_KIT.model 'sprite').
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg = await ctx.newPage(), perr = [];
  pg.on('pageerror', (x) => perr.push(String(x).slice(0, 160)));
  await pg.route('**/assets/px/dg_8dir.png', (r) => r.abort());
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
  check('1901 DG PXS sheet blocked: no character fails, the 2-frame sprite fallback is on and shown in his run, built under the card, no suit rig or 3D rig, ground shadow at blobR',
    fb.run && d.on && d.failed === '' && d.vis && !d.rigOn && d.shown >= 1 && fb.rig === null && fb.failed.length === 0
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
  await pxsDgChecks(check, browser, URL0);
}

// Game batch GB1 checks (1905-1907) and GB2 checks (1908-1910): DG, the champions and Kaymuse as PXS sprites (CONFIG.PXS.dg, src/pxs.js; docs/GAME-BATCH-PLAN.md), in its own page.
async function pxsDgChecks(check, browser, URL0) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } }), pg = await ctx.newPage(), perr = [];
  pg.on('pageerror', (x) => perr.push(String(x).slice(0, 160)));
  await pg.goto(URL0, { timeout: 120000 }); await pg.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  const start = () => { const G = __game; G.setSeed(12345); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode(); dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); };
  await pg.evaluate(start); await idle(pg);
  const gp = (f, a) => pg.evaluate(f, a);
  const pframes = () => pg.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  await pframes();
  const C = await gp(() => __game.config.PXS.dg);

  // 1905 DG in his run is one PXS instance in one atlas mesh in the scene, built under the card from his 8-direction sheet; the 2-frame sprite and
  // his 3D rig are not built; his ground shadow (playerBlob) is at blobR; no page error.
  const a = await gp(() => { const x = __game.px(), c = __game.chars(); return { p: x.pxs, old: x.dg.on, rig: c.dgRig, failed: c.failed, blob: x.dg.blob, blobR: x.dg.blobR, want: __game.config.PIXEL.blobR, run: __game.dg().on }; });
  check('1905 DG as a PXS sprite: on, shown in his run, one instance in one atlas draw, built under the card; no 2-frame sprite, no 3D rig; ground shadow at blobR',
    a.run && a.p.on && a.p.failed === '' && a.p.vis && a.p.shown >= 1 && a.p.n === 1 && a.p.drawn && a.p.inScene && a.p.ov === 0 && !a.old && a.rig === null
    && a.failed.length === 0 && a.blob && Math.abs(a.blobR - a.want) < 1e-6 && perr.length === 0, JSON.stringify({ a, perr }));

  // 1906 Eight moves, one per direction: the row is the one his facing names (S, SE, E, NE, N, NW, W, SW; the camera looks from the south), and the
  // buffer under his cell (anchor snapped to whole pixels, cell laid from the pivot) shows exactly the sheet's cell: every opaque sheet pixel
  // within 2 of 255 per channel in at least 98 % of them (a wall in front could hide a few), at whole-pixel coordinates.
  const sheet = await gp(async (url) => { const b = await (await fetch(url)).blob(), bm = await createImageBitmap(b), c = new OffscreenCanvas(bm.width, bm.height), x = c.getContext('2d'); x.drawImage(bm, 0, 0); return { w: bm.width, d: Array.from(x.getImageData(0, 0, bm.width, bm.height).data) }; }, C.sheet);
  const bad6 = [], rows = [];
  for (let i = 0; i < 8; i++) {
    const ang = i * Math.PI / 4;
    const r = await gp(async (ang) => {
      const G = __game; G.setHp(1e9); G.setMove(Math.cos(ang) * 0.8, Math.sin(ang) * 0.8); G.step(12); G.clearMove(); G.step(30);
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      G.pxRead(0, 0, 1, 1); const p = G.px().pxs; return { p, buf: G.pxRead(p.left, p.bottom, p.cellPx, p.cellPx) };
    }, ang);
    const p = r.p, want = ((Math.round(Math.atan2(Math.cos(ang), Math.sin(ang)) / (Math.PI / 4)) % 8) + 8) % 8;
    const cx = (p.cell % p.cols) * p.cellPx, cy = Math.floor(p.cell / p.cols) * p.cellPx; let op = 0, same = 0, foot = -1;
    for (let y = 0; y < p.cellPx; y++) for (let x = 0; x < p.cellPx; x++) {
      const si = ((cy + y) * sheet.w + cx + x) * 4; if (sheet.d[si + 3] < 128) continue; op++; foot = y;
      const bi = ((p.cellPx - 1 - y) * p.cellPx + x) * 4;
      if (Math.abs(r.buf[bi] - sheet.d[si]) <= 2 && Math.abs(r.buf[bi + 1] - sheet.d[si + 1]) <= 2 && Math.abs(r.buf[bi + 2] - sheet.d[si + 2]) <= 2) same++;
    }
    const whole = Number.isInteger(p.left) && Number.isInteger(p.bottom), row = Math.floor(p.cell / p.cols);
    rows.push(row);
    // Feet on the ground point: the pivot puts the anchor on the bottom edge of the cell's lowest opaque row (measured from the sheet).
    // A row whose feet end higher in the sheet (back views) is dropped by whole pixels (PXS.rowDrops) so it stands on the same point.
    const feet = Math.abs(C.pivot[1] * p.cellPx + p.drop[row] - (p.cellPx - 1 - foot)) < 1e-6;
    if (p.dir !== want || row !== want || !whole || !feet || op < 200 || same / op < 0.98) bad6.push({ i, want, dir: p.dir, row, left: p.left, bottom: p.bottom, op, foot, match: +(same / Math.max(1, op)).toFixed(3) });
  }
  check('1906 DG PXS: 8 moves, the row is his facing (S..SW), his cell drawn at whole buffer pixels shows the sheet cell exactly (>= 98 % of opaque pixels), feet on the anchor in every row',
    bad6.length === 0 && new Set(rows).size === 8, JSON.stringify({ bad6: bad6.slice(0, 3), rows }));

  // 1907 The run follows distance, the idle follows drawn time, a new run starts afresh: moving 16 drawn frames gives run frames that advance one
  // per runM metres (by distance, never the clock: no game time passes in the moves); standing gives idle and its frame advances
  // within the cap; a new run in the same page starts on idle frame 0 with no distance carried.
  // One evaluate (no drawn frame of the game's own between the moves): teleport, then one draw as render() does (placeView, chrFrame).
  const b = await gp((runM) => {
    const G = __game, s0 = G.state(); G.setHp(1e9); let okRun = true, lastF = -1, adv = 0;
    for (let k = 0; k < 16; k++) { G.teleport(s0.x + (k + 1) * runM * 0.5, s0.z); G.pxRead(0, 0, 1, 1); const p = G.px().pxs; if (p.anim !== 'run') okRun = false; if (p.f !== lastF) { adv++; lastF = p.f; } }
    return { okRun, adv };
  }, C.runM);
  await pframes(); await pframes();
  const f0 = (await gp(() => __game.px().pxs)).f;
  const idleMoved = await pg.waitForFunction((f0) => { const p = __game.px().pxs; return p.anim === 'idle' && p.f !== f0; }, f0, { timeout: Math.max(10000, C.idleMs * 30) }).then(() => true, () => false);
  // The new run in the same evaluate as a run state left on purpose (no drawn frame between): the reset itself puts the sprite back to idle frame 0.
  const c = await gp((runM) => {
    const G = __game, s0 = G.state(); for (let k = 0; k < 7; k++) { G.teleport(s0.x + (k + 1) * runM * 0.5, s0.z); G.pxRead(0, 0, 1, 1); }
    const was = G.px().pxs; const G2 = G; G2.setSeed(12345); G2.setBots(8); G2.setLayout('full'); G2.setSelectOn(true); G2.setMode('rumble'); G2.reset(); G2.openMode();
    dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' }));
    const p = G.px().pxs; return { was: { anim: was.anim, f: was.f, runD: was.runD }, anim: p.anim, f: p.f, t: p.t, runD: p.runD };
  }, C.runM);
  await idle(pg);
  check('1907 DG PXS: run frames follow distance (16 half-runM moves = 8 frame changes, all run), idle advances on drawn time, a new run starts on idle frame 0',
    b.okRun && b.adv >= 7 && b.adv <= 9 && idleMoved && c.was.anim === 'run' && c.was.f > 0 && c.anim === 'idle' && c.f === 0 && c.t === 0 && c.runD === 0 && perr.length === 0, JSON.stringify({ b, f0, idleMoved, c, perr }));

  // Game batch GB2 checks (1908-1910): the nine champions and Kaymuse as PXS sprites (CONFIG.PXS.cast; atlases packed by tools/pack_cast.py).
  const cellOf = async (school) => gp(async (url) => { const b = await (await fetch(url)).blob(), bm = await createImageBitmap(b), c = new OffscreenCanvas(bm.width, bm.height), x = c.getContext('2d'); x.drawImage(bm, 0, 0); return { w: bm.width, d: Array.from(x.getImageData(0, 0, bm.width, bm.height).data) }; }, 'assets/px/cast/' + school + '.png');
  // Match the buffer under a sprite's cell against the atlas cell (opaque pixels within 2 per channel) and find the cell's lowest opaque row.
  const match = (img, cell, buf, y0) => { const cols = img.w / 64, cx = (cell % cols) * 64, cy = Math.floor(cell / cols) * 64; let op = 0, same = 0, foot = -1;
    for (let y = y0 || 0; y < 64; y++) for (let x = 0; x < 64; x++) { const si = ((cy + y) * img.w + cx + x) * 4; if (img.d[si + 3] < 128) continue; op++; foot = Math.max(foot, y); const bi = ((63 - y) * 64 + x) * 4;
      if (Math.abs(buf[bi] - img.d[si]) <= 2 && Math.abs(buf[bi + 1] - img.d[si + 1]) <= 2 && Math.abs(buf[bi + 2] - img.d[si + 2]) <= 2) same++; }
    return { op, same, r: same / Math.max(1, op), foot }; };
  await gp(start); await idle(pg);
  // 1908 Each of the nine champions brought into DG's room 5 m east of him is drawn as its school's sprite (one logic step after it is put there,
  // so its group stands where it is): one instance in its atlas, its rig hidden,
  // the buffer under its cell shows the atlas cell (>= 98 % of opaque pixels; the row is its facing toward DG, west), feet on the anchor; nothing failed.
  const bad8 = [];
  for (let k = 0; k < 9; k++) {
    const r = await gp((k) => {
      const G = __game, d = G.dg(), s = G.state(); G.setHp(1e9);
      for (let i = 0; i < d.botN; i++) G.palSimSet(i, i === k ? d.room : 'hall_' + d.champions[i].school, 100, 0);
      G.placeBot(k, s.x + 5, s.z); G.step(2); G.placeBot(k, s.x + 5, s.z); G.step(1); G.pxRead(0, 0, 1, 1);
      const x = G.px(), c = x.cast.find((q) => q.school === d.champions[k].school);
      return { c, atlas: x.atlas[c.school], failed: x.castFailed, buf: c.at ? G.pxRead(c.at[0], c.at[1], 64, 64) : null };
    }, k);
    const img = await cellOf(r.c.school), m = r.buf ? match(img, r.c.cell, r.buf) : { r: 0 };
    const feet = r.buf && Math.abs(64 * 1 / 64 + r.c.drop - (63 - m.foot)) < 1e-6;
    if (!r.c.vis || r.c.rigOn || r.atlas.n !== 1 || !r.atlas.inScene || r.failed.length || m.r < 0.98 || !feet) bad8.push({ k, c: Object.assign({}, r.c), atlas: r.atlas, failed: r.failed, m: { r: m.r, op: m.op, foot: m.foot } });
  }
  check('1908 nine champions as PXS sprites: in sight = one instance in its school atlas, rig hidden, buffer shows the atlas cell (>= 98 %), feet on the anchor; no atlas failed', bad8.length === 0, JSON.stringify(bad8.slice(0, 3)));

  // 1909 A champion's attack plays its sheet's attack frames and returns to idle or run; a hit tints it white (whiteMs), then gold (goldMs), then
  // nothing, on game time (no tint while the game time does not move).
  const a9 = await gp(() => {
    const G = __game, d = G.dg(), s = G.state(), k = 2; G.setHp(1e9);
    for (let i = 0; i < d.botN; i++) G.palSimSet(i, i === k ? d.room : 'hall_' + d.champions[i].school, 100, 0);
    const sch = d.champions[k].school, cells = []; let at = null;
    for (let n = 0; n < 240; n++) { G.placeBot(k, s.x + 1.3, s.z); G.teleport(s.x, s.z); G.step(1); G.pxRead(0, 0, 1, 1); const x = G.px(), c = x.cast.find((q) => q.school === sch); at = x.atlas[sch]; cells.push(c.anim === 'attack' ? 'A' + (c.cell % at.perDir) : c.anim[0]); }
    // Then it is stunned (no attack, no skill) 3 m away in sight for 90 steps: its last attack ends and it goes back to idle or run.
    const after = []; for (let n = 0; n < 90; n++) { G.stunBot(k, 1); G.placeBot(k, s.x + 3, s.z); G.teleport(s.x, s.z); G.step(1); G.pxRead(0, 0, 1, 1); after.push(G.px().cast.find((q) => q.school === sch).anim[0]); }
    const H = G.config.PXS.hit, tint = [];
    G.hitBy(-1, k, 1); G.pxRead(0, 0, 1, 1); tint.push(G.px().cast.find((q) => q.school === sch).mode);
    G.pxRead(0, 0, 1, 1); tint.push(G.px().cast.find((q) => q.school === sch).mode);
    G.step(Math.ceil((H.whiteMs + 1) / 1000 / G.config.STEP)); G.pxRead(0, 0, 1, 1); tint.push(G.px().cast.find((q) => q.school === sch).mode);
    G.step(Math.ceil((H.goldMs + 1) / 1000 / G.config.STEP)); G.pxRead(0, 0, 1, 1); tint.push(G.px().cast.find((q) => q.school === sch).mode);
    return { sch, cells, after: after.join(''), at, tint };
  });
  // An attack start = its first attack frame drawn after any other frame; its five frames all seen.
  const first = a9.at.attacks[0][0], starts = a9.cells.filter((c, i) => c === 'A' + first && a9.cells[i - 1] !== 'A' + first).length;
  const seen = new Set(a9.cells.filter((c) => c[0] === 'A').map((c) => +c.slice(1)));
  check('1909 champion attack plays its five attack frames (>= 2 attacks started) and goes back to idle/run when out of reach; hit tint white, held while time stands, gold, then none',
    starts >= 2 && [0, 1, 2, 3, 4].every((j) => seen.has(first + j)) && /[ir]$/.test(a9.after) && a9.tint.join() === '1,1,2,0', JSON.stringify({ sch: a9.sch, starts, seen: [...seen], after: a9.after.slice(-20), tint: a9.tint }));

  // 1910 Kaymuse: on her rumble seat she is her PXS sprite (rig hidden), facing the camera, drawn as her atlas cell (>= 98 %) over the rows of her
  // cell inside the buffer (at least 40: the camera framing can put her head past the top edge).
  await gp(() => { const G = __game; G.setDg(false); G.setSelectOn(false); G.setBots(0); G.setMode('rumble'); G.setSeed(12345); G.reset(); });
  await idle(pg);
  const km = await gp(() => {
    const G = __game;
    const seat = G.px().km.seat; G.teleport(seat[0], seat[1] + 2); G.step(30); G.pxRead(0, 0, 1, 1);
    const x = G.px(); return { h: x.h, km: x.km, atlas: x.atlas.kaymuse, buf: x.km.at ? G.pxRead(x.km.at[0], x.km.at[1], 64, 64) : null };
  });
  const kmCut = km.km.at ? Math.max(0, km.km.at[1] + 64 - km.h) : 64, kmImg = await cellOf('kaymuse'), kmM = km.buf ? match(kmImg, km.km.cell, km.buf, kmCut) : { r: 0 };
  check('1910 Kaymuse on her seat as her PXS sprite: shown, rig hidden, one instance, south row, buffer shows her atlas cell (>= 98 %)',
    km.km.vis && !km.km.rigOn && km.atlas.n === 1 && km.km.cell < 4 && km.km.at[1] >= 0 && kmCut <= 24 && kmM.r >= 0.98, JSON.stringify({ km: Object.assign({}, km.km), h: km.h, cut: kmCut, atlas: km.atlas, m: { r: kmM.r, op: kmM.op } }));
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
  // Game changed on purpose (GB7, owner 1 Dec 18:04): the pixel set is at the characters' pixel size: floors 144 x 96, walls 144 x 110 per 4 m;
  // the pillars and doors are in the pixel set too (tools/tex_px.py).
  const isPx = (t) => !!t && t.w === 144 && (t.h === 96 || t.h === 110) && t.mag && !t.compressed;
  check('1960 pixel room textures: hall floor/wall + kit floors, earth, corridor walls, pillars and doors = 144 x 96 / 144 x 110 px PNG, nearest, all loaded; one ground shadow (playerBlob, no DG.shadow; at PIXEL.blobR under his PXS sprite, GB1)',
    a.palace === 'ready' && a.failed.length === 0 && pxK.every((k) => isPx(a.tex[k])) && isPx(a.tex.palPillar) && isPx(a.tex.palDoor)
    && a.fmt.includes('hall_floor:px') && a.fmt.includes('hall_wall:px') && !a.own && a.blob && Math.abs(a.blobR - a.wantR) < 1e-6, JSON.stringify(a));
  await page.route('**/assets/px/tex/floor_red36.png', (r) => r.abort());
  await g(toRumble); await g(toPalace);
  await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
  const b = await g(() => { const x = __game.px(), l = __game.load(); return { floor: x.tex.palFloor, wall: x.tex.palWall, palace: l.palace, fmt: l.led.fmt, failed: l.led.failed }; });
  await page.unroute('**/assets/px/tex/floor_red36.png');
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
