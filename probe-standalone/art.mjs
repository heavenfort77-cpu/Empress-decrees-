// Probe: does the single-file build load its ART (textures, models, vfx) when opened as a local file?
// Route NET = network allowed; route OFF = every external request blocked (what a sandboxed viewer does).
// Prints PASS/FAIL lines, counts requests per file type and outcome, saves a screenshot per route.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const FILE = path.resolve(process.argv[2]);
const OUT = process.argv[3] || '.';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let fails = 0;
const line = (ok, name, msg) => { if (!ok) fails++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}: ${msg}`); };
async function route(name, block, touch) {
  const ctx = await browser.newContext({ viewport: touch ? { width: 412, height: 800 } : { width: 1280, height: 720 }, hasTouch: touch, isMobile: touch });
  const page = await ctx.newPage();
  const errs = [], ok = {}, bad = {}, badList = [];
  const ext = (u) => (u.split('?')[0].match(/\.([a-z0-9]+)$/i) || [0, 'none'])[1];
  page.on('pageerror', (e) => errs.push('pageerror ' + e.message));
  page.on('console', (m) => { if (m.type() === 'error') errs.push('console ' + m.text().slice(0, 160)); });
  page.on('response', (r) => { const e = ext(r.url()); if (r.status() < 400) ok[e] = (ok[e] || 0) + 1; else { bad[e] = (bad[e] || 0) + 1; badList.push(r.status() + ' ' + r.url().slice(-70)); } });
  page.on('requestfailed', (r) => { const e = ext(r.url()); bad[e] = (bad[e] || 0) + 1; badList.push('failed ' + r.url().slice(-70)); });
  if (block) await page.route((u) => !u.href.startsWith('file:'), (r) => r.abort());
  try {
    await page.goto('file://' + FILE, { timeout: 120000 });
    await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
    // Batch PX2: the player's real flow: the mode menu (one mode) opens at load; key 1 (desktop) or a tap (phone) starts DG's run, no school pick.
    await page.waitForFunction(() => __game.modes().open, null, { timeout: 60000 });
    await page.evaluate(() => __game.setSeed(12345));
    if (touch) await page.tap('#mode .sel__btn'); else await page.keyboard.press('Digit1');
    await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
    await page.waitForTimeout(4000);
    const l = await page.evaluate(() => __game.load());
    const led = l.led || {};
    console.log(`INFO ${name} palace ${l.palace} fmt [${(led.fmt || []).join(',')}] failed [${(led.failed || []).join(',')}] capped ${led.capped}`);
    console.log(`INFO ${name} requests ok ${JSON.stringify(ok)} bad ${JSON.stringify(bad)}`);
    for (const b of badList.slice(0, 12)) console.log(`INFO ${name} bad ${b}`);
    const info = await page.evaluate(() => { const r = window.__game && __game.chars ? __game.chars() : null; return r ? JSON.stringify(r).slice(0, 400) : 'no chars hook'; });
    console.log(`INFO ${name} chars ${info}`);
    // Batch PX11 (owner 29 Nov 21:04): in the pixel look the player is DG's 3D model (his rig on at the player, the sprite off; the view a whole
    // multiple of the buffer). Was: DG's sprite (PX1).
    if (!block) { const px = await page.evaluate(() => (__game.px ? __game.px() : null)), rig = await page.evaluate(() => { const c = __game.chars(), s = __game.state(); return c.dgRig ? { on: c.dgRig.on, d: Math.hypot(c.dgRig.x - s.x, c.dgRig.z - s.z) } : null; });
      console.log(`INFO ${name} px ${JSON.stringify(px)}`);
      line(!!px && px.on && !px.dg.on && !!rig && rig.on && rig.d < 0.05 && px.cssW === px.bw * px.k, `${name} DG 3D model shown in the pixel view`, px ? `k ${px.k} buffer ${px.bw}x${px.bh} sprite ${px.dg.on} rig ${JSON.stringify(rig)}` : 'no px hook');
      // Batch PX2: DG's run (no school select), his kit with Q/W/R empty, the HUD line DG, nine champions, the dash button shown.
      const d = await page.evaluate(() => (__game.dg ? Object.assign(__game.dg(), { sel: __game.schools().selecting }) : null));
      line(!!d && d.on && d.kit === 'dg' && !d.sel && d.slots.every((x) => x === '') && d.hud === 'DG' && d.botN === 9 && d.dashBtn === 'flex', `${name} DG run from the menu (no select, empty Q/W/R, HUD DG, 9 champions)`,
        d ? `on ${d.on} kit ${d.kit} sel ${d.sel} slots ${d.slots.join('/')} hud ${d.hud} champions ${d.botN} room ${d.room} dash ${d.dashBtn}` : 'no dg hook'); }
    const nOk = Object.values(ok).reduce((a, b) => a + b, 0), nBad = Object.values(bad).reduce((a, b) => a + b, 0);
    if (!block) line((ok.png || 0) > 0 && (ok.glb || 0) > 0 && nBad === 0, `${name} art loads`, `png ${ok.png || 0}, glb ${ok.glb || 0}, ok ${nOk}, bad ${nBad}`);
    else line(true, `${name} blocked run`, `ok ${nOk}, bad ${nBad} (expected: all blocked)`);
    const shot = async (tag) => { const b = await page.screenshot({ type: 'jpeg', quality: 45 }); console.log(`IMG ${name}_${tag} ${b.toString('base64')}`); };
    if (!block) {
      await shot('idle');
      const t0 = await page.evaluate(() => __game.state().t);
      // Batch PX2: DG walks (the suit autopilot plays a school kit, not DG's).
      await page.evaluate(() => __game.setMove(0.6, -0.5));
      await page.waitForFunction((t) => __game.state().t > t + 3, t0, { timeout: 120000 });
      await shot('move3s');
      await page.waitForFunction((t) => __game.state().t > t + 9, t0, { timeout: 120000 });
      await shot('move9s');
    }
  } catch (e) { line(false, `${name} run`, String(e.message).split('\n')[0]); }
  for (const e of errs.slice(0, 8)) console.log(`INFO ${name} err ${e}`);
  line(errs.filter((e) => e.startsWith('pageerror')).length === 0, `${name} no page error`, `${errs.length} console/page errors`);
  await ctx.close();
}
await route('NET_desktop', false, false);
await route('NET_phone', false, true);
await route('OFF_phone', true, true);
await browser.close();
console.log(`FAIL lines: ${fails}`);
