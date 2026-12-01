// Runs shaders/ink_stroke.frag on a headless WebGL context (npm packages gl and pngjs; needs a display: xvfb-run) and writes one sheet:
// rows = views, columns = progress steps. Every uniform comes from the json written by dg_brush_fx.py.
// Run: NODE_PATH=<node_modules> xvfb-run -a node ink_shader_render.js FX_JSON MAP_PNG OUT_PNG
const fs = require('fs'), path = require('path'), createGL = require('gl'), { PNG } = require('pngjs');
const [fxPath, mapPath, outPath] = process.argv.slice(2);
const fx = JSON.parse(fs.readFileSync(fxPath, 'utf8')), map = PNG.sync.read(fs.readFileSync(mapPath));
const C = fx.cell, gl = createGL(C, C, { preserveDrawingBuffer: true, antialias: false, premultipliedAlpha: false });
if (!gl) { console.log('FAIL no WebGL context'); process.exit(1); }
const dir = path.join(__dirname, '..', 'shaders');
function sh(type, file) {
  const s = gl.createShader(type); gl.shaderSource(s, fs.readFileSync(path.join(dir, file), 'utf8')); gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { console.log('FAIL compile ' + file + ': ' + gl.getShaderInfoLog(s)); process.exit(1); }
  return s;
}
const prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, 'ink_stroke.vert')); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, 'ink_stroke.frag'));
gl.linkProgram(prog);
if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { console.log('FAIL link: ' + gl.getProgramInfoLog(prog)); process.exit(1); }
gl.useProgram(prog);
// quad: clip corners with uv (y down: the top of the cell is the top of the framebuffer read back flipped below)
const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 0, 1, 1, -1, 1, 1, -1, 1, 0, 0, 1, 1, 1, 0]), gl.STATIC_DRAW);
const aPos = gl.getAttribLocation(prog, 'aPos'), aUv = gl.getAttribLocation(prog, 'aUv');
gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 16, 0);
gl.enableVertexAttribArray(aUv); gl.vertexAttribPointer(aUv, 2, gl.FLOAT, false, 16, 8);
const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, map.width, map.height, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(map.data));
for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.NEAREST);
for (const p of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, p, gl.CLAMP_TO_EDGE);
const U = n => gl.getUniformLocation(prog, n);
let missing = [];
for (const [k, v] of Object.entries(fx.uniforms)) {
  const loc = U(k); if (!loc) { missing.push(k); continue; }
  if (Array.isArray(v)) gl.uniform3f(loc, v[0], v[1], v[2]); else gl.uniform1f(loc, v);
}
gl.uniform1i(U('uMap'), 0); gl.uniform1f(U('uCell'), C);
const N = fx.steps.length, out = new PNG({ width: C * N, height: C * fx.views.length }), pix = new Uint8Array(C * C * 4);
gl.viewport(0, 0, C, C); gl.disable(gl.BLEND);
fx.views.forEach((v, r) => {
  gl.uniform4f(U('uRect'), v.rect[0], v.rect[1], v.rect[2], v.rect[3]); gl.uniform2f(U('uTip'), v.tip[0], v.tip[1]); gl.uniform2f(U('uDir'), v.dir[0], v.dir[1]); gl.uniform2f(U('uStart'), v.start[0], v.start[1]);
  const M = v.m || [0, 0, 1 / C, 0, 0, 1 / C];
  gl.uniform2f(U('uM0'), M[0], M[1]); gl.uniform2f(U('uMx'), M[2], M[3]); gl.uniform2f(U('uMy'), M[4], M[5]);
  if (v.uniforms) for (const [k, val] of Object.entries(v.uniforms)) gl.uniform1f(U(k), val);
  fx.steps.forEach((p, c) => {
    gl.uniform1f(U('uP'), p); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    gl.readPixels(0, 0, C, C, gl.RGBA, gl.UNSIGNED_BYTE, pix);
    for (let y = 0; y < C; y++) for (let x = 0; x < C; x++) {
      const s = ((C - 1 - y) * C + x) * 4, d = ((r * C + y) * out.width + c * C + x) * 4;
      out.data[d] = pix[s]; out.data[d + 1] = pix[s + 1]; out.data[d + 2] = pix[s + 2]; out.data[d + 3] = pix[s + 3];
    }
  });
});
fs.writeFileSync(outPath, PNG.sync.write(out));
console.log((missing.length ? 'FAIL' : 'PASS') + ' shader compiled and linked on ' + gl.getParameter(gl.RENDERER) + '; uniforms not found in the program: ' + (missing.length ? missing.join(',') : 'none') + '; ' + fx.views.length + ' views x ' + N + ' steps drawn');
process.exit(missing.length ? 1 : 0);
