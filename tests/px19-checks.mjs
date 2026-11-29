// Batch PX1 checks (1900-1904): the pixel view (CONFIG.PIXEL; owner 29 Nov 11:25-11:27: pixel look approved, 3D rooms with 2D characters) and
// DG, the player drawn as a pixel sprite. Called from tests/run.mjs with g (evaluate), check, the page, the browser and the test URL.
// Every wait is on a condition with a large cap, never on the clock alone.

const idle = (page) => page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 120000 });

export async function px19Checks(g, check, page) {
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

  // 1901 DG is on in a palace run: built under the card (no failure), shown, the player's suit rig hidden.
  const d = v.px.dg;
  check('1901 DG sprite on and shown, built under the card, the player suit rig hidden', d.on && d.failed === '' && d.vis && !d.rigOn && d.shown >= 1, JSON.stringify(d));

  // 1902 Whole pixels at every camera distance: over 24 drawn moves in 8 directions (the framing changes distance), DG is exactly dgW x dgH
  // buffer pixels and its bottom-left corner sits on whole buffer pixels.
  const bad = [];
  for (let i = 0; i < 24; i++) {
    const a = (i % 8) * Math.PI / 4;
    await g((a) => { __game.setMove(Math.cos(a) * 0.8, Math.sin(a) * 0.8); __game.step(12); __game.clearMove(); }, a);
    await frames();
    const p = (await g(() => __game.px())).dg;
    const whole = (x) => Math.abs(x - Math.round(x)) < 1e-3;
    if (!p.vis || Math.abs(p.wPx - C.dgW) > 1e-3 || Math.abs(p.hPx - C.dgH) > 1e-3 || !whole(p.left) || !whole(p.bottom)) bad.push({ i, p });
  }
  check('1902 DG exactly dgW x dgH buffer px with its corner on whole pixels, 24 drawn moves in 8 directions', bad.length === 0, JSON.stringify(bad.slice(0, 3)));

  // 1903 Facing: the sheet faces left; moving right mirrors it, moving left shows it as drawn.
  await g(() => { __game.setMove(0.9, 0); __game.step(12); __game.clearMove(); }); await frames();
  const fr = (await g(() => __game.px())).dg.flip;
  await g(() => { __game.setMove(-0.9, 0); __game.step(12); __game.clearMove(); }); await frames();
  const fl = (await g(() => __game.px())).dg.flip;
  check('1903 DG faces the way it moves (right = mirrored, left = as drawn)', fr === -1 && fl === 1, JSON.stringify({ fr, fl }));

  // 1904 The idle breathes on drawn time: the frame changes within the cap (one frame is dgFrameS seconds).
  const f0 = (await g(() => __game.px())).dg.f;
  const moved = await page.waitForFunction((f0) => __game.px().dg.f !== f0, f0, { timeout: Math.max(10000, C.dgFrameS * 6000) }).then(() => true, () => false);
  check('1904 DG idle frame advances on drawn time', moved, JSON.stringify({ f0, f1: (await g(() => __game.px())).dg.f }));
}
