// Renders the palace props at 4x through tools/prop_render.html (headless Chromium, software GL) and writes OUT/<id>_4x.png + OUT/<id>.json.
// Usage: node tools/prop_render.mjs REPO_ROOT OUT
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { extname, join, normalize, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
let chromium; try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs')); }
const [ROOT, OUT] = process.argv.slice(2), HERE = dirname(fileURLToPath(import.meta.url));
// id -> render job (LOD 0 node and its state overlays; ry = yaw). A sprite id kind_s / _n / _e / _w is the prop turned to face south
// (the camera), north, east or west; the game picks it from the prop's yaw, else the plain kind.
const JOBS = {
  ding_lit: { file: 'ding', nodes: ['ding_lod0', 'ding_lit'] }, ding_dry: { file: 'ding', nodes: ['ding_lod0', 'ding_dry'] },
  vat: { file: 'vat', nodes: ['vat_body_lod0'] }, vat_cracked: { file: 'vat', nodes: ['vat_body_lod0', 'vat_cracks'] },
  crane: { file: 'crane', nodes: ['crane_lod0'] }, censer: { file: 'censer', nodes: ['censer_lod0'] }, clock: { file: 'clock', nodes: ['clock_lod0'] },
  lamp: { file: 'lamp', nodes: ['lamp_lod0', 'lamp_flames'] }, bells: { file: 'bells', nodes: ['bells_lod0'] },
  bells_e: { file: 'bells', nodes: ['bells_lod0'], ry: Math.PI / 2 }, bells_w: { file: 'bells', nodes: ['bells_lod0'], ry: -Math.PI / 2 }, tally: { file: 'tally', nodes: ['tally_lod0'] },
  huabiao: { file: 'huabiao', nodes: ['huabiao_lod0'] },
  beast_s: { file: 'beast', nodes: ['beast_rig'] }, beast_n: { file: 'beast', nodes: ['beast_rig'], ry: Math.PI },
  standard: { file: 'standard', nodes: ['standard_rig'] },
};
const T = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript' };
const server = createServer(async (req, res) => { const u = decodeURIComponent(req.url.split('?')[0]); const p = u === '/_page' ? join(HERE, 'prop_render.html') : normalize(join(ROOT, u));
  try { const b = await readFile(p); res.writeHead(200, { 'content-type': T[extname(p)] || 'application/octet-stream' }); res.end(b); } catch { res.writeHead(404); res.end(); } }).listen(0);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage(); page.on('pageerror', (e) => console.log('PAGEERROR', String(e)));
await page.goto(`http://127.0.0.1:${server.address().port}/_page`); await page.waitForFunction(() => window.__ready, null, { timeout: 120000 });
await mkdir(OUT, { recursive: true });
for (const [id, job] of Object.entries(JOBS)) {
  try {
    const r = await page.evaluate((j) => window.__render(j), job);
    await writeFile(join(OUT, id + '_4x.png'), Buffer.from(r.url.split(',')[1], 'base64'));
    delete r.url; await writeFile(join(OUT, id + '.json'), JSON.stringify(Object.assign({ id, job }, r)));
    console.log('OK', id, r.W, r.H, JSON.stringify(r.size));
  } catch (e) { console.log('FAIL', id, String(e).slice(0, 200)); }
}
await browser.close(); server.close();
