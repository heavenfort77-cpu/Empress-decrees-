// PXS: the pixel sprite layer (game batch GB1, docs/GAME-BATCH-PLAN.md; owner 30 Nov: all characters as pixel art, 1 Dec 13:09 "do it all").
// One InstancedMesh of quads per atlas = one draw call per atlas, whatever the number of units. Per instance: the world anchor (the feet), the
// cell in the atlas, a mirror flag and a tint (mode, amount). The vertex shader projects the anchor, snaps it to whole buffer pixels and lays the
// cell at its own size in buffer pixels (one sheet pixel = one buffer pixel at every camera distance), with the depth pulled toward the camera by
// bias metres so a wall right behind the unit does not cut it. A per-instance drop (whole pixels) lowers a cell whose feet end higher in the sheet
// (a back view's feet one or two rows up), so every direction stands on the ground point. alphaTest 0.5, no blending, nearest filtering.
import * as THREE from 'three';

// Buffer size shared by every atlas (set from the pixel view on fit and resize).
export const BUF = { value: new THREE.Vector2(1, 1) };

const VS = `
attribute vec3 iAnchor;
attribute float iCell;
attribute vec4 iFx;
attribute float iOx;
uniform vec2 uBuf;
uniform vec2 uCell;
uniform vec2 uGrid;
uniform vec2 uPivot;
uniform float uBias;
varying vec2 vUv;
varying vec2 vTint;
void main() {
  vec4 mv = viewMatrix * vec4(iAnchor, 1.0);
  vec4 clip = projectionMatrix * mv;
  vec2 px = floor((clip.xy / clip.w * 0.5 + 0.5) * uBuf + 0.5);
  vec2 c = position.xy;
  vec2 p = px + (c - uPivot) * uCell + vec2(iOx, -iFx.w);
  vec4 b = projectionMatrix * vec4(mv.xy, mv.z + uBias, 1.0);
  gl_Position = vec4((p / uBuf * 2.0 - 1.0) * clip.w, b.z / b.w * clip.w, clip.w);
  float col = mod(iCell, uGrid.x);
  float row = floor(iCell / uGrid.x + 0.001);
  float u = iFx.x > 0.5 ? 1.0 - c.x : c.x;
  vUv = vec2((col + u) / uGrid.x, 1.0 - (row + 1.0 - c.y) / uGrid.y);
  vTint = iFx.yz;
}`;
const FS = `
uniform sampler2D map;
uniform vec3 uGold;
varying vec2 vUv;
varying vec2 vTint;
void main() {
  vec4 t = texture2D(map, vUv);
  if (t.a < 0.5) discard;
  vec3 c = t.rgb;
  if (vTint.x > 0.5 && vTint.x < 1.5) c = mix(c, vec3(1.0), vTint.y);
  else if (vTint.x > 1.5) c = mix(c, uGold, vTint.y);
  gl_FragColor = vec4(c, 1.0);
  #include <colorspace_fragment>
}`;

// A quad from (0,0) to (1,1): x right, y up; the pivot (uPivot, in cells) is the anchor's place in the cell.
const QUAD = (() => {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
})();

// tex: a THREE.Texture of the whole atlas (nearest, no mipmaps, flipY as loaded by the caller); o: { cols, rows, cellW, cellH, max, pivot, bias, gold }.
export function makeAtlas(tex, o) {
  const max = o.max, g = QUAD.clone();
  const aA = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3).setUsage(THREE.DynamicDrawUsage);
  const aC = new THREE.InstancedBufferAttribute(new Float32Array(max), 1).setUsage(THREE.DynamicDrawUsage);
  const aF = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage);
  const aO = new THREE.InstancedBufferAttribute(new Float32Array(max), 1).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('iAnchor', aA); g.setAttribute('iCell', aC); g.setAttribute('iFx', aF); g.setAttribute('iOx', aO);
  g.instanceCount = 0;
  // Never culled by the frustum test on its own shape (the quads are laid in the shader): the sphere covers the whole play space instead.
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), 1e4);
  g.boundingBox = new THREE.Box3(new THREE.Vector3(-1e4, -1e4, -1e4), new THREE.Vector3(1e4, 1e4, 1e4));
  // The tint is a flat fill of the silhouette (art/px/qin-chibi/tools/hit_fx_sample.py), given as an sRGB hex (stored linear, written back exact).
  const gold = o.gold || '#f6cb6e';
  const m = new THREE.ShaderMaterial({
    vertexShader: VS, fragmentShader: FS, toneMapped: false,
    uniforms: {
      map: { value: tex }, uBuf: BUF, uCell: { value: new THREE.Vector2(o.cellW, o.cellH) }, uGrid: { value: new THREE.Vector2(o.cols, o.rows) },
      uPivot: { value: new THREE.Vector2(o.pivot ? o.pivot[0] : 0.5, o.pivot ? o.pivot[1] : 0) }, uBias: { value: o.bias || 0 },
      uGold: { value: new THREE.Color(gold) },
    },
  });
  const mesh = new THREE.Mesh(g, m); mesh.matrixAutoUpdate = false; mesh.visible = false; mesh.name = 'pxs_' + (o.name || 'atlas');
  const A = { mesh, tex, max, n: 0, cols: o.cols, rows: o.rows, cellW: o.cellW, cellH: o.cellH, aA, aC, aF, aO, ov: 0 };
  return A;
}
// PERFRAME-BEGIN
// Per drawn frame: begin, put each shown unit, end (uploads the three small arrays once).
export function begin(A) { A.n = 0; }
// x, y, z = feet in world metres; cell = index in the atlas (row-major); flip 1 = mirrored; mode 0 none, 1 white, 2 gold; amt 0-1; drop = px down;
// dx = px right.
export function put(A, x, y, z, cell, flip, mode, amt, drop, dx) {
  if (A.n >= A.max) { A.ov++; return -1; }
  const i = A.n++, a = A.aA.array, f = A.aF.array;
  a[i * 3] = x; a[i * 3 + 1] = y; a[i * 3 + 2] = z; A.aC.array[i] = cell; f[i * 4] = flip; f[i * 4 + 1] = mode; f[i * 4 + 2] = amt; f[i * 4 + 3] = drop || 0; A.aO.array[i] = dx || 0;
  return i;
}
export function end(A) {
  const g = A.mesh.geometry; g.instanceCount = A.n; A.mesh.visible = A.n > 0;
  if (A.n > 0) { A.aA.addUpdateRange(0, A.n * 3); A.aA.needsUpdate = true; A.aC.addUpdateRange(0, A.n); A.aC.needsUpdate = true; A.aF.addUpdateRange(0, A.n * 4); A.aF.needsUpdate = true; A.aO.addUpdateRange(0, A.n); A.aO.needsUpdate = true; }
}
// 8-way row from a facing (fx, fz) and the camera's yaw (rows S, SE, E, NE, N, NW, W, SW; S = toward the camera, +z when the yaw is 0).
export function dir8(fx, fz, yaw) {
  const a = Math.atan2(fx, fz) - yaw;
  return ((Math.round(a / (Math.PI / 4)) % 8) + 8) % 8;
}
// PERFRAME-END
export function dispose(A) { A.mesh.geometry.dispose(); A.mesh.material.dispose(); A.tex.dispose(); }

// ----- Packed pages (game batch GB6: enemies and neutrals; art/px/qin-chibi/tools/pack_units.py) -----
// A page holds trimmed frames shelf-packed at any place and size, as colour indexes (8-bit grey PNG uploaded as R8: one byte per texel) into a
// shared palette texture (index 0 = transparent). Per instance: the anchor (feet), the frame's rect in the page (x, y top-left, w, h, texels), the
// rect's bottom-left offset from the anchor (px, y up), and the tint. One sheet pixel = one buffer pixel, anchor snapped to whole pixels, depth
// bias as above.
const VSP = `
attribute vec3 iAnchor;
attribute vec4 iRect;
attribute vec2 iOff;
attribute vec2 iTint;
uniform vec2 uBuf;
uniform vec2 uPage;
uniform float uBias;
varying vec2 vUv;
varying vec2 vTint;
void main() {
  vec4 mv = viewMatrix * vec4(iAnchor, 1.0);
  vec4 clip = projectionMatrix * mv;
  vec2 px = floor((clip.xy / clip.w * 0.5 + 0.5) * uBuf + 0.5);
  vec2 c = position.xy;
  vec2 p = px + iOff + c * iRect.zw;
  vec4 b = projectionMatrix * vec4(mv.xy, mv.z + uBias, 1.0);
  gl_Position = vec4((p / uBuf * 2.0 - 1.0) * clip.w, b.z / b.w * clip.w, clip.w);
  vUv = vec2((iRect.x + c.x * iRect.z) / uPage.x, 1.0 - (iRect.y + (1.0 - c.y) * iRect.w) / uPage.y);
  vTint = iTint;
}`;
const FSP = `
uniform sampler2D map;
uniform sampler2D uPal;
uniform float uPalN;
uniform vec3 uGold;
varying vec2 vUv;
varying vec2 vTint;
void main() {
  float i = floor(texture2D(map, vUv).r * 255.0 + 0.5);
  if (i < 0.5) discard;
  vec3 c = texture2D(uPal, vec2((i + 0.5) / uPalN, 0.5)).rgb;
  if (vTint.x > 0.5 && vTint.x < 1.5) c = mix(c, vec3(1.0), vTint.y);
  else if (vTint.x > 1.5) c = mix(c, uGold, vTint.y);
  gl_FragColor = vec4(c, 1.0);
  #include <colorspace_fragment>
}`;
// The palette as a 1-row texture (index 0 = transparent, never sampled), sRGB hex strings in the order of the packer.
export function makePalette(hex) {
  const n = hex.length + 1, d = new Uint8Array(n * 4);
  for (let i = 0; i < hex.length; i++) { const v = parseInt(hex[i].slice(1), 16); d[(i + 1) * 4] = v >> 16; d[(i + 1) * 4 + 1] = (v >> 8) & 255; d[(i + 1) * 4 + 2] = v & 255; d[(i + 1) * 4 + 3] = 255; }
  const t = new THREE.DataTexture(d, n, 1, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
  return t;
}
// tex: the page (R8, nearest, flipY false: v = 1 at the top row); pal: makePalette; o: { w, h, max, bias, gold, name }.
export function makePage(tex, pal, o) {
  const max = o.max, g = QUAD.clone();
  const aA = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3).setUsage(THREE.DynamicDrawUsage);
  const aR = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage);
  const aO = new THREE.InstancedBufferAttribute(new Float32Array(max * 2), 2).setUsage(THREE.DynamicDrawUsage);
  const aT = new THREE.InstancedBufferAttribute(new Float32Array(max * 2), 2).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('iAnchor', aA); g.setAttribute('iRect', aR); g.setAttribute('iOff', aO); g.setAttribute('iTint', aT);
  g.instanceCount = 0;
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), 1e4);
  g.boundingBox = new THREE.Box3(new THREE.Vector3(-1e4, -1e4, -1e4), new THREE.Vector3(1e4, 1e4, 1e4));
  const m = new THREE.ShaderMaterial({
    vertexShader: VSP, fragmentShader: FSP, toneMapped: false,
    uniforms: {
      map: { value: tex }, uPal: { value: pal }, uPalN: { value: pal.image.width }, uBuf: BUF, uPage: { value: new THREE.Vector2(o.w, o.h) },
      uBias: { value: o.bias || 0 }, uGold: { value: new THREE.Color(o.gold || '#f6cb6e') },
    },
  });
  const mesh = new THREE.Mesh(g, m); mesh.matrixAutoUpdate = false; mesh.visible = false; mesh.name = 'pxp_' + (o.name || 'page');
  return { mesh, tex, max, n: 0, aA, aR, aO, aT, ov: 0 };
}
// PERFRAME-BEGIN
// C = a key's cell table (Float32Array, 7 per cell: page, x, y, w, h, ox, oy); i = cell; mode 0 none, 1 white, 2 gold; amt 0-1.
export function putPacked(A, x, y, z, C, i, mode, amt) {
  if (A.n >= A.max) { A.ov++; return -1; }
  const n = A.n++, k = i * 7, r = A.aR.array, o = A.aO.array, a = A.aA.array, t = A.aT.array;
  a[n * 3] = x; a[n * 3 + 1] = y; a[n * 3 + 2] = z;
  r[n * 4] = C[k + 1]; r[n * 4 + 1] = C[k + 2]; r[n * 4 + 2] = C[k + 3]; r[n * 4 + 3] = C[k + 4];
  o[n * 2] = C[k + 5]; o[n * 2 + 1] = C[k + 6]; t[n * 2] = mode; t[n * 2 + 1] = amt;
  return n;
}
export function endPacked(A) {
  const g = A.mesh.geometry; g.instanceCount = A.n; A.mesh.visible = A.n > 0;
  if (A.n > 0) { A.aA.addUpdateRange(0, A.n * 3); A.aA.needsUpdate = true; A.aR.addUpdateRange(0, A.n * 4); A.aR.needsUpdate = true; A.aO.addUpdateRange(0, A.n * 2); A.aO.needsUpdate = true; A.aT.addUpdateRange(0, A.n * 2); A.aT.needsUpdate = true; }
}
// PERFRAME-END
// Per-row drop from a sheet (under the card, never per frame): for each row the lowest opaque pixel over its cells, and how many whole pixels that
// row must come down so its feet end where the pivot says (pivotY = pivot rows above the cell bottom). img = ImageBitmap or canvas source.
export function rowDrops(img, cols, rows, cellW, cellH, pivotY) {
  const c = new OffscreenCanvas(img.width, img.height), x = c.getContext('2d'); x.drawImage(img, 0, 0);
  const d = x.getImageData(0, 0, img.width, img.height).data, out = [];
  for (let r = 0; r < rows; r++) {
    let foot = -1;
    for (let y = cellH - 1; y >= 0 && foot < 0; y--) for (let px = 0; px < cols * cellW; px++) if (d[((r * cellH + y) * img.width + px) * 4 + 3] >= 128) { foot = y; break; }
    out.push(foot < 0 ? 0 : Math.max(0, Math.round(cellH - 1 - foot - pivotY)));
  }
  return out;
}
// Per-direction drop for an atlas packed by cell (direction d = cells d * perDir to d * perDir + n - 1): the lowest opaque pixel over those cells,
// and how many whole pixels that direction must come down so its feet end where the pivot says (under the card, never per frame).
export function dirDrops(img, cols, cellW, cellH, pivotY, perDir, n, dirs) {
  const c = new OffscreenCanvas(img.width, img.height), x = c.getContext('2d'); x.drawImage(img, 0, 0);
  const d = x.getImageData(0, 0, img.width, img.height).data, out = [];
  for (let r = 0; r < dirs; r++) {
    let foot = -1;
    for (let k = 0; k < n; k++) {
      const i = r * perDir + k, cx = (i % cols) * cellW, cy = Math.floor(i / cols) * cellH;
      for (let y = cellH - 1; y > foot; y--) { let hit = false; for (let px = 0; px < cellW; px++) if (d[((cy + y) * img.width + cx + px) * 4 + 3] >= 128) { hit = true; break; } if (hit) { foot = y; break; } }
    }
    out.push(foot < 0 ? 0 : Math.max(0, Math.round(cellH - 1 - foot - pivotY)));
  }
  return out;
}
