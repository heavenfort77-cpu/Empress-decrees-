// Runs only the GB6 checks (tests/gb6-checks.mjs) in the suite's page, for a short CI round (ci job mode "cmd"). The full suite runs them too.
// Usage: node tests/gb6-run.mjs
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
import { gb6Checks, gb8Checks, gb10Checks, gb11Checks } from './gb6-checks.mjs';
let chromium;
try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs')); }
const ROOT = new URL('..', import.meta.url).pathname;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png' };
const server = createServer(async (req, res) => {
  const p = normalize(join(ROOT, decodeURIComponent(req.url.split('?')[0]) === '/' ? 'index.html' : decodeURIComponent(req.url.split('?')[0])));
  try { const b = await readFile(p); res.writeHead(200, { 'content-type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(b); } catch { res.writeHead(404); res.end(); }
}).listen(0);
const URL0 = `http://127.0.0.1:${server.address().port}/?lock&tier=medium&bots=0&pkit=placeholder&layout=proto&nostory`;
const results = [];
const check = (name, ok, detail) => results.push({ name, ok: !!ok, detail });
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1366, height: 768 } }), errors = [];
page.on('pageerror', (e) => errors.push(String(e).slice(0, 200)));
const g = async (fn, arg) => { await page.waitForFunction(() => !window.__game || !__game.loadBusy || !__game.loadBusy(), null, { timeout: 120000 }); return page.evaluate(fn, arg); };
try {
  await page.goto(URL0, { timeout: 120000 }); await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  if (process.argv.includes('gb11')) await gb11Checks(check, browser, URL0);
  else if (process.argv.includes('gb10')) { await gb6Checks(g, (n, ok, d) => {}, page, browser, URL0); await gb10Checks(g, check); }
  else if (!process.argv.includes('gb8')) await gb6Checks(g, check, page, browser, URL0);
  if (process.argv.includes('gb8')) await gb8Checks(g, check, page, browser, URL0);
  check('page errors none', errors.length === 0, errors.slice(0, 3).join(' | '));
} catch (e) { check('runner', false, String(e && e.stack || e)); } finally { await browser.close(); server.close(); }
for (const r of results) console.log(r.ok ? 'PASS' : 'FAIL', r.name, r.ok ? '' : ':: ' + String(r.detail).slice(0, 1500));
console.log(`GB6 ${results.filter((r) => r.ok).length} of ${results.length} pass`);
process.exit(results.every((r) => r.ok) ? 0 : 1);
