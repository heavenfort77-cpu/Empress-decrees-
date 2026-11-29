// Single-file HTML build (recipe: HANDOFF "Single-file HTML build", owner 25 Nov 11:22).
// usage: node single.mjs <worktree> <commit> <out.html>
// The module script and every import (three, loaders, src/*) become one inline module.
// Assets (textures, models, vfx) load from raw.githubusercontent at <commit> through <base href>.
import { build } from './node_modules/esbuild/lib/main.js';
import fs from 'node:fs';
import path from 'node:path';

const [wt, commit, out] = process.argv.slice(2);
const RAW = `https://raw.githubusercontent.com/heavenfort77-cpu/Empress-decrees-/${commit}/`;
let html = fs.readFileSync(path.join(wt, 'index.html'), 'utf8');

const mapRe = /<script type="importmap">[\s\S]*?<\/script>\s*/;
if (!mapRe.test(html)) throw new Error('importmap not found');
html = html.replace(mapRe, '');

const open = '<script type="module">';
const a = html.indexOf(open);
const b = html.indexOf('</script>', a);
if (a < 0 || b < 0) throw new Error('module script not found');
if (html.indexOf(open, a + 1) >= 0) throw new Error('more than one module script');
let src = html.slice(a + open.length, b);

// Proven route of the morning build: PNG sources instead of KTX2.
const fmtRe = /fmt: 'ktx2'/g;
const nFmt = (src.match(fmtRe) || []).length;
if (nFmt !== 1) throw new Error('expected one fmt ktx2, found ' + nFmt);
src = src.replace(fmtRe, "fmt: 'png'");

const entry = path.join(wt, '__single_entry.js');
fs.writeFileSync(entry, src);
let res;
try {
  res = await build({
    entryPoints: [entry], bundle: true, format: 'esm', write: false, target: 'es2022',
    alias: { three: path.join(wt, 'lib/three.module.min.js') }, logLevel: 'warning', legalComments: 'none',
  });
} finally { fs.unlinkSync(entry); }
let js = res.outputFiles[0].text;
if (/^\s*import\s[^(]/m.test(js)) throw new Error('bundle still has a static import');
js = js.replace(/<\/script/gi, '<\\/script');

html = html.slice(0, a) + open + '\n' + js + html.slice(b);
if (!/<head[^>]*>/.test(html)) throw new Error('no head');
html = html.replace(/<head([^>]*)>/, `<head$1>\n<base href="${RAW}">\n<!-- single-file build of ${commit}; assets from ${RAW} -->`);
fs.writeFileSync(out, html);
console.log('OK', out, (html.length / 1e6).toFixed(2) + ' MB', 'bundle', (js.length / 1e6).toFixed(2) + ' MB');
