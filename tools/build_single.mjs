// Single-file HTML build (owner 25 Nov 11:22 "i want it as a html"; recipe HANDOFF.md "Single-file HTML build"): esbuild bundles the module script
// of index.html with lib/three.module.min.js (alias three) and every src/ and lib/jsm import into one inline module; the importmap goes; every
// runtime asset path ('assets/...', './assets/...', 'art/suits/...', the basis transcoder folder) points at raw.githubusercontent.com at the given commit (CORS *);
// CONFIG.LOAD.fmt is 'png' (the recipe's route). The commit must be pushed before the file is opened.
// Usage: node tools/build_single.mjs <commit> <out.html> [esbuild module dir]
import { readFileSync, writeFileSync, unlinkSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const [commit, out, esDir] = process.argv.slice(2);
if (!commit || !out) { console.log('FAIL usage: node tools/build_single.mjs <commit> <out.html> [esbuild dir]'); process.exit(2); }
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const { build } = await import(esDir ? join(esDir, 'node_modules/esbuild/lib/main.js') : 'esbuild');
const BASE = `https://raw.githubusercontent.com/heavenfort77-cpu/Empress-decrees-/${commit}/`;
const html = readFileSync(join(ROOT, 'index.html'), 'utf8');
const m = html.match(/<script type="module">([\s\S]*?)<\/script>/);
if (!m) { console.log('FAIL no module script'); process.exit(1); }
const entry = join(ROOT, '.build_entry.mjs');
writeFileSync(entry, m[1]);
let code;
try {
  const r = await build({ entryPoints: [entry], bundle: true, format: 'esm', write: false, alias: { three: join(ROOT, 'lib/three.module.min.js') }, logLevel: 'error', charset: 'utf8' });
  code = r.outputFiles[0].text;
} finally { unlinkSync(entry); }
const before = code.length;
code = code.replace(/(['"`])\.\/assets\//g, `$1${BASE}assets/`).replace(/(['"`])assets\//g, `$1${BASE}assets/`).replace(/(['"`])lib\/jsm\/libs\/basis\//g, `$1${BASE}lib/jsm/libs/basis/`).replace(/(['"`])art\/suits\//g, `$1${BASE}art/suits/`);
const fmt = code.replace(/fmt: "ktx2"|fmt: 'ktx2'/, "fmt: 'png'");
if (fmt === code) { console.log("FAIL CONFIG.LOAD.fmt 'ktx2' not found in the bundle"); process.exit(1); }
code = fmt;
const left = (code.match(/(['"`])(\.\/)?(assets|art\/suits)\//g) || []).length;
let page = html.replace(/<script type="importmap">[\s\S]*?<\/script>\s*/, '').replace(m[0], () => '<script type="module">\n' + code.replace(/<\/script/g, '<\\/script') + '\n</script>');
writeFileSync(out, page);
const n = (code.match(new RegExp(BASE.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&'), 'g')) || []).length;
console.log(`${left === 0 && n > 0 ? 'PASS' : 'FAIL'} single file ${out}: ${(page.length / 1048576).toFixed(2)} MB, bundle ${(before / 1048576).toFixed(2)} MB, ${n} asset paths on ${BASE}, ${left} relative asset paths left, fmt png`);
process.exit(left === 0 && n > 0 ? 0 : 1);
