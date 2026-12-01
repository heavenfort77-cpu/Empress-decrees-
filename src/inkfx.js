// DG's ink strokes in the game (game batch GB3; owner 1 Dec 08:20 "brushstroke ... use shader to assist", 08:58 calligraphy kit, 09:02 "yes to
// all"). The fragment shader is assets/fx/ink/ink_stroke.frag, the art tool's own file (art/px/qin-chibi/shaders, a check keeps the two equal);
// every uniform comes from the art's JSON beside it. A stroke is one quad laid in buffer pixels from a world anchor (as the PXS sprites:
// anchor snapped to whole pixels, one effect pixel = one buffer pixel), so the game draws what the art samples drew.
// Pool: a fixed number of quads made once under the card; an idle quad is out of the scene graph.
import * as THREE from 'three';
import { BUF } from './pxs.js';

const VS = `
uniform vec3 uAnchor;
uniform vec2 uBuf;
uniform float uCellPx;
uniform vec2 uPivot;
uniform float uBias;
varying vec2 vUv;
void main() {
  vec4 mv = viewMatrix * vec4(uAnchor, 1.0);
  vec4 clip = projectionMatrix * mv;
  vec2 px = floor((clip.xy / clip.w * 0.5 + 0.5) * uBuf + 0.5);
  vec2 c = position.xy;
  vec2 p = px + (c - uPivot) * uCellPx;
  vec4 b = projectionMatrix * vec4(mv.xy, mv.z + uBias, 1.0);
  gl_Position = vec4((p / uBuf * 2.0 - 1.0) * clip.w, b.z / b.w * clip.w, clip.w);
  vUv = vec2(c.x, 1.0 - c.y);
}`;
const GEO = (() => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), 1e4);
  return g;
})();
// Every uniform the fragment shader reads, with the value it has when the art JSON does not set it (0, as on the art tool's GL context).
const NAMES = ['uW0', 'uW1', 'uD0', 'uGlintTo', 'uEase', 'uLeadW', 'uLeadSwell', 'uThrBody', 'uThrTail', 'uFlyFrom', 'uDryGain', 'uEdge', 'uGapFrom', 'uGap',
  'uTailField', 'uDryTone', 'uBleedFrom', 'uBleedTo', 'uFleckLife', 'uFleckSpeed', 'uFleckGrav', 'uFleckSpread', 'uFleckR0', 'uFleckR1', 'uSplashSpeed', 'uSeed', 'uP', 'uCell'];
const V3 = ['uInk', 'uMid', 'uDryCol', 'uGlint'];

// frag = the shader source; n = pool size. Returns the pool.
export function makePool(frag, n) {
  const src = frag.replace(/^precision\s+\w+\s+float;\s*$/m, '');
  const P = { q: [], free: n, frag: src };
  for (let i = 0; i < n; i++) {
    const u = { uMap: { value: null }, uRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uM0: { value: new THREE.Vector2(0, 0) }, uMx: { value: new THREE.Vector2(0, 0) },
      uMy: { value: new THREE.Vector2(0, 0) }, uTip: { value: new THREE.Vector2(0, 0) }, uDir: { value: new THREE.Vector2(1, 0) }, uStart: { value: new THREE.Vector2(0, 0) },
      uAnchor: { value: new THREE.Vector3() }, uBuf: BUF, uCellPx: { value: 64 }, uPivot: { value: new THREE.Vector2(0.5, 0) }, uBias: { value: 0 } };
    for (const k of NAMES) u[k] = { value: 0 };
    for (const k of V3) u[k] = { value: new THREE.Vector3() };
    // Drawn after the opaque pass with no blending and no depth write, depth-tested: a stroke never hides what is drawn after it (the blob, the
    // painted cards), and its depth pull decides whether it shows over DG (over), behind him (under) or under every sprite (floor strokes).
    const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: src, uniforms: u, toneMapped: false, transparent: true, blending: THREE.NoBlending, depthWrite: false });
    m.customProgramCacheKey = () => 'inkfx';
    const mesh = new THREE.Mesh(GEO, m); mesh.matrixAutoUpdate = false; mesh.name = 'ink_' + i; mesh.renderOrder = 10;
    P.q.push({ mesh, u, on: false, t0: 0, life: 1, follow: false, kind: '' });
  }
  return P;
}
// A quad from the pool (the oldest live one when all are busy, so the newest stroke always shows).
export function take(P, now) {
  let best = null;
  for (let i = 0; i < P.q.length; i++) { const s = P.q[i]; if (!s.on) { best = s; break; } if (!best || s.t0 < best.t0) best = s; }
  return best;
}
// Set the art JSON's uniforms (numbers and colour triples) on a quad; names the JSON leaves out keep 0 (as the art tool's GL context).
export function setUniforms(s, json) {
  for (const k of NAMES) if (k !== 'uP' && k !== 'uCell') s.u[k].value = 0;
  for (const k in json) { const v = json[k]; if (!s.u[k]) continue; if (Array.isArray(v)) s.u[k].value.set(v[0], v[1], v[2]); else s.u[k].value = v; }
}
export function dispose(P) { for (const s of P.q) s.mesh.material.dispose(); }
