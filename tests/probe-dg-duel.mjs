// Probe (not a check): DG's balance against each of the nine champions, 1 v 1 in DG's start room (no guards there at the start).
// DG is driven by the test autopilot (bot brain: basic attack, no dash use); the champion by its own brain (court focus: it targets DG).
// Usage: node tests/probe-dg-duel.mjs [seeds=3] [capS=45]   Prints one DUEL line per fight and a SUMMARY line per champion.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
let chromium;
try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs')); }
const ROOT = new URL('..', import.meta.url).pathname;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript' };
const server = createServer(async (req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]), p = normalize(join(ROOT, u === '/' ? 'index.html' : u));
  try { const b = await readFile(p); res.writeHead(200, { 'content-type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(b); } catch { res.writeHead(404); res.end(); }
}).listen(0);
const SEEDS = +(process.argv[2] || 3), CAP = +(process.argv[3] || 45);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
const errs = []; page.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
await page.goto(`http://127.0.0.1:${server.address().port}/?lock&tier=low&nostory`, { timeout: 120000 });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
const idle = () => page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
const out = {};
for (let k = 0; k < 9; k++) {
  for (let seed = 1; seed <= SEEDS; seed++) {
    await page.evaluate((seed) => { const G = __game; G.autoPlayer(false); G.setSeed(seed); G.setBots(8); G.setLayout('full'); G.setSelectOn(true); G.setMode('rumble'); G.reset(); G.openMode();
      dispatchEvent(new KeyboardEvent('keydown', { code: 'Digit1' })); }, seed * 101 + k);
    await idle();
    const r = await page.evaluate(([k, cap]) => {
      const G = __game, d = G.dg(), s = G.state();
      for (let i = 0; i < d.botN; i++) if (i !== k) G.palSimSet(i, 'hall_' + d.champions[i].school, 100, 0);
      G.palSimSet(k, d.room, 100, 0); G.placeBot(k, s.x + 5, s.z); G.autoPlayer(true);
      const t0 = G.state().t; let res = 'timeout';
      for (let i = 0; i < cap; i++) {
        G.step(60);
        const st = G.state(), c = G.court().champs[k], dd = G.dg();
        if (st.dead) { res = 'lost'; break; }
        if (dd.open || dd.champions[k].dead) { res = 'won'; break; }
        if (c.st !== 'live') { res = 'left:' + c.st; break; }
      }
      const st = G.state(), c = G.court().champs[k], dd = G.dg();
      return { school: d.champions[k].school, res, t: +(st.t - t0).toFixed(1), dgHp: Math.round(st.hp), chHp: Math.round(dd.champions[k].dead ? 0 : c.hp), tgt: c.tgt };
    }, [k, CAP]);
    console.log('DUEL', r.school, 'seed', seed, r.res, 't', r.t, 'dgHp', r.dgHp, 'champHp', r.chHp, 'tgt', r.tgt);
    (out[r.school] = out[r.school] || []).push(r);
    await page.evaluate(() => { const G = __game; G.autoPlayer(false); if (G.dg().open) G.dgChoose(0); });
  }
}
for (const s in out) { const L = out[s]; console.log('SUMMARY', s, 'won', L.filter((r) => r.res === 'won').length, 'of', L.length, 'meanT', (L.reduce((a, r) => a + r.t, 0) / L.length).toFixed(1), 'meanDgHp', Math.round(L.reduce((a, r) => a + r.dgHp, 0) / L.length), 'meanChampHp', Math.round(L.reduce((a, r) => a + r.chHp, 0) / L.length)); }
console.log('ERRORS', errs.length, errs.slice(0, 3).join(' | '));
await browser.close(); server.close();
