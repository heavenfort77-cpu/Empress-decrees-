// Probe: screenshots of the exact single file in DG's run: the start garden, a school hall (墨甲's champion in sight), a court and a corridor.
// The player is moved by the teleport hook (rooms come into sight as in play); one drawn frame per shot. Prints IMG <name> <base64 jpeg>.
import { chromium } from 'playwright';
import path from 'node:path';
const FILE = path.resolve(process.argv[2]);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
const errs = []; page.on('pageerror', (e) => errs.push(e.message));
await page.goto('file://' + FILE + (process.argv[3] ? '?' + process.argv[3] : ''), { timeout: 120000 });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
await page.waitForFunction(() => __game.modes().open, null, { timeout: 60000 });
await page.evaluate(() => __game.setSeed(12345));
await page.keyboard.press('Digit1');
await page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
// GB5: the run opens on her line and his; Space through them (a hall's lines in the shots below are left up: they show the box).
await page.waitForFunction(() => __game.talk && __game.talk().on, null, { timeout: 30000 }).catch(() => {});
for (let i = 0; i < 2; i++) { await page.keyboard.press('Space'); await page.waitForTimeout(200); }
const frames = (n) => page.evaluate((n) => new Promise((r) => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); }), n);
const shot = async (name) => { await frames(30); const b = await page.screenshot({ type: 'jpeg', quality: 80 }); console.log(`IMG ${name} ${b.toString('base64')}`); };
// Face the camera (south) before each shot with the setFace hook (the Map Dagger lunge was on cooldown in the hall, so DG showed his back).
const faceCam = () => page.evaluate(() => { const G = __game; G.setHp(1e9); G.setFace(0, 1); G.step(1); });
await faceCam();
await shot('garden_start');
const plan = await page.evaluate(() => __game.palPlan().rooms.map((r) => ({ id: r.id, type: r.type, school: r.school, cx: r.cx, cz: r.cz, z1: r.z1 })));
const pick = (t) => plan.find((r) => r.type === t);
const hall = plan.find((r) => r.id === 'hall_mo') || pick('hall');
for (const [name, r] of [['hall', hall], ['court', pick('court')], ['corridor', pick('corridor')]]) {
  if (!r) { console.log('MISSING', name); continue; }
  await page.evaluate((r) => { const G = __game, d = G.dg(); G.setHp(1e9);
    // The hall's own champion stands in it (in sight once the player is there); everyone else stays in their halls.
    G.teleport(r.cx, r.cz + 2); G.step(2);
    if (r.school) { const k = d.champions.findIndex((c) => c.school === r.school); if (k >= 0) { G.palSimSet(k, r.id, 100, 0); G.placeBot(k, r.cx + 3, r.cz + 1); } }
    G.step(2); }, r);
  console.log('ROOM', name, r.id, await page.evaluate(() => __game.dg().room));
  await page.evaluate(() => { for (let i = 0; i < 9; i++) __game.step(60); });
  await faceCam();
  await shot(name);
}
console.log('ERRORS', errs.length, errs.slice(0, 3).join(' | '));
await browser.close();
