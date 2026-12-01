// Renders the hunt machines (stalker, howler) from their 3D rigs through tools/prop_render.html (__unit): 8 directions x idle 4, move 8, attack 6,
// then 4 x 4 block mode + ink outline (prop_px.convert), into sheets in the format of the PX25-PX41 sheets (still = 8 directions in one row;
// move and attack = rows are directions, columns frames; attack JSON with frame ms, strike frame, tell s) for tools/pack_units.py.
// Usage: node tools/unit_render.mjs REPO_ROOT RENDER_DIR   then   python3 -I tools/unit_sheets.py RENDER_DIR OUT
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { extname, join, normalize, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
let chromium; try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs')); }
const [ROOT, OUT] = process.argv.slice(2), HERE = dirname(fileURLToPath(import.meta.url));
// unit -> rig file, frame half width and height above the feet (m), clips and frame counts
const JOBS = { stalker: { file: 'apex/stalker', half: 1.6, up: 1.6, clips: [['idle', 4], ['move', 8], ['attack', 6]] }, howler: { file: 'apex/howler', half: 1.6, up: 2.2, clips: [['idle', 4], ['move', 8], ['attack', 6]] } };
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript' };
const server = createServer(async (req, res) => { const u = decodeURIComponent(req.url.split('?')[0]); const p = u === '/_page' ? join(HERE, 'prop_render.html') : normalize(join(ROOT, u));
  try { const b = await readFile(p); res.writeHead(200, { 'content-type': T[extname(p)] || 'application/octet-stream' }); res.end(b); } catch { res.writeHead(404); res.end(); } }).listen(0);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage(); page.on('pageerror', (e) => console.log('PAGEERROR', String(e)));
await page.goto(`http://127.0.0.1:${server.address().port}/_page`); await page.waitForFunction(() => window.__ready, null, { timeout: 120000 });
for (const [id, job] of Object.entries(JOBS)) {
  const r = await page.evaluate((j) => window.__unit(j), job), dir = join(OUT, id); await mkdir(dir, { recursive: true });
  for (const fr of r.frames) await writeFile(join(dir, `${fr.clip}_${fr.dir}_${fr.f}_4x.png`), Buffer.from(fr.url.split(',')[1], 'base64'));
  await writeFile(join(dir, 'frame.json'), JSON.stringify({ id, W: r.W, H: r.H, ax: r.ax, ay: r.ay, clips: job.clips }));
  console.log('OK', id, r.W, r.H, r.frames.length);
}
await browser.close(); server.close();
