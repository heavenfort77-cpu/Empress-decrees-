// Probe (not a check): which rigs are drawn in the Royal Rumble render before and after a drawn DG palace run (check 406 tris differ, calls equal).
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
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
const errs = []; page.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
await page.goto(`http://127.0.0.1:${server.address().port}/?lock&tier=medium&bots=0&pkit=placeholder&layout=proto`, { timeout: 120000 });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
const idle = () => page.waitForFunction(() => !__game.loadBusy(), null, { timeout: 180000 });
const frames = (n) => page.evaluate((n) => new Promise((r) => { let k = 0; const f = () => (++k >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); }), n);
const rr = () => page.evaluate(() => { const G = __game; G.setSeed(12345); G.setBots(0); G.setMode('rumble'); G.reset(); G.step(1); const r = G.render(true); return { calls: r.calls, tris: r.tris, rigs: G.rigList() }; });
console.log('BEFORE', JSON.stringify(await rr()));
await page.evaluate(() => { const G = __game; G.setSeed(12345); G.pickMode('palace'); G.pickSchool(0); }); await idle(); await frames(20);
console.log('INRUN', JSON.stringify({ rigs: await page.evaluate(() => __game.rigList()), dg: await page.evaluate(() => __game.dg().on) }));
const after = await page.evaluate(() => { const G = __game; G.setSeed(12345); G.setMode('palace'); G.reset(); G.step(30); G.setMode('rumble'); G.reset(); G.step(1); const r = G.render(true); return { calls: r.calls, tris: r.tris, rigs: G.rigList() }; });
console.log('AFTER', JSON.stringify(after));
console.log('ERRORS', errs.length, errs.slice(0, 3).join(' | '));
await browser.close(); server.close();
