// Ink stroke effect (calligraphy attack of DG). WebGL1 / GLSL ES 1.00. The value of every uniform comes from tools/dg_brush_fx.py CONFIG
// (written to dg_brush_fx.json); nothing is tuned in this file.
// No apostrophes in this file: the ANGLE compiler of headless-gl rejects one even inside a comment (found 1 Dec).
// The map texture holds one painted stroke per view (klad brushes): R = ink body coverage, G = bristle hairs coverage,
// B = position along the stroke (0 = pressed head, 1 = tip of the flick), A = the body blurred (a soft field for the ink bleed).
// The shader writes the stroke on from head to tip, swells the wet leading end, breaks the tail and the drying ink into bristle
// streaks (flying white), lets the wet ink bleed outward in an edge tone, throws ink flecks from the tip and a backsplash from the
// pressed head, and puts a steel glint on the writing end. Output is hard-edged: a pixel is
// one of four colours or nothing, sampled at texel centres, so it stays on the pixel grid of the sprites.
precision mediump float;
varying vec2 vUv;
uniform sampler2D uMap;
// the cell of this view in the map atlas: x, y, width, height in uv
uniform vec4 uRect;
// cell size in texels
uniform float uCell;
// where a pixel of the effect cell reads the map cell (0..1 across it): uM0 + uMx * x + uMy * y.
// Identity (uMx = 1/cell, 0; uMy = 0, 1/cell) for a stroke painted in place; a turned and stretched reading for a stroke laid along
// a line on the floor (the skill), which also lengthens with the range upgrade.
uniform vec2 uM0;
uniform vec2 uMx;
uniform vec2 uMy;
// progress through the attack, 0..1
uniform float uP;
// tip of the stroke and its direction, texels (y down)
uniform vec2 uTip;
uniform vec2 uDir;
// the pressed head of the stroke, texels
uniform vec2 uStart;
// write-on window, start of drying, end of the glint (progress)
uniform float uW0;
uniform float uW1;
uniform float uD0;
uniform float uGlintTo;
// write-on pace: 1 = eased in and out (one stab), 0 = even (a character of several strokes, each stroke taking the same time)
uniform float uEase;
// wet leading end: its length along the stroke and how much it lowers the ink threshold
uniform float uLeadW;
uniform float uLeadSwell;
// ink thresholds for the body and the tail, where the tail starts, how much drying adds, band of the edge tone
uniform float uThrBody;
uniform float uThrTail;
uniform float uFlyFrom;
uniform float uDryGain;
uniform float uEdge;
// streak gaps inside the body: from this position on, a pixel whose hairs coverage is under uGap is left empty
uniform float uGapFrom;
uniform float uGap;
// the tail hairs are kept only where the soft field is above this (so the split tail narrows with the body)
uniform float uTailField;
// from this much drying on, the edge pixels take the dry tone
uniform float uDryTone;
// ink bleed: the soft-field level the edge tone reaches when the ink is wettest, and the level it starts from
uniform float uBleedTo;
uniform float uBleedFrom;
// colours: ink, edge tone, dry tone, steel glint
uniform vec3 uInk;
uniform vec3 uMid;
uniform vec3 uDryCol;
uniform vec3 uGlint;
// flecks: life (progress), reach (texels), fall (texels), spread (radians)
uniform float uFleckLife;
uniform float uFleckSpeed;
uniform float uFleckGrav;
uniform float uFleckSpread;
// backsplash from the pressed head: reach (texels)
uniform float uSplashSpeed;
// fleck size: smallest radius and the extra a fresh fleck can have (texels); seed = a number the game changes on every stab
uniform float uFleckR0;
uniform float uFleckR1;
uniform float uSeed;

float hash(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

void main() {
  vec2 px = floor(vUv * uCell) + 0.5;
  vec2 q = uM0 + uMx * px.x + uMy * px.y;
  vec4 m = vec4(0.0);
  if (q.x >= 0.0 && q.x <= 1.0 && q.y >= 0.0 && q.y <= 1.0) m = texture2D(uMap, uRect.xy + q * uRect.zw);
  float lin = clamp((uP - uW0) / (uW1 - uW0), 0.0, 1.0);
  float head = mix(lin, smoothstep(uW0, uW1, uP), uEase) * 1.05;
  float dry = smoothstep(uD0, 1.0, uP);
  vec3 col = uInk;
  float on = 0.0;
  if (m.a > 0.02 && m.b <= head && uP > uW0) {
    float lead = uP < uW1 ? 1.0 - clamp((head - m.b) / uLeadW, 0.0, 1.0) : 0.0;
    float fly = smoothstep(uFlyFrom, 1.0, m.b);
    float tail = m.a > uTailField ? m.g : 0.0;
    float ink = mix(m.r, tail, fly) * mix(1.0, m.g, dry);
    if (m.b > uGapFrom && m.g < uGap) ink = 0.0;
    float thr = mix(uThrBody, uThrTail, fly) + dry * dry * uDryGain - lead * uLeadSwell;
    float d = ink - thr;
    if (d > 0.0) {
      on = 1.0;
      col = d > uEdge ? uInk : (dry > uDryTone ? uDryCol : uMid);
      if (lead > 0.55 && m.r > 0.6 && uP < uGlintTo) col = uGlint;
    } else {
      float wet = smoothstep(uW1, uD0, uP);
      float lvl = mix(uBleedFrom, uBleedTo, wet) + dry * dry * (1.0 - uBleedTo);
      if (wet > 0.0 && ink > 0.0 && m.a * (0.55 + 0.45 * m.g) > lvl) { on = 1.0; col = uMid; }
    }
  }
  float tau = (uP - uW1) / uFleckLife;
  if (tau > 0.0 && tau < 1.0) {
    for (int i = 0; i < 8; i++) {
      float s = float(i) + 1.0 + uSeed;
      float a = (hash(s * 3.1) - 0.5) * uFleckSpread;
      vec2 dir = vec2(uDir.x * cos(a) - uDir.y * sin(a), uDir.x * sin(a) + uDir.y * cos(a));
      vec2 pos = uTip + dir * uFleckSpeed * (0.45 + 0.55 * hash(s * 7.7)) * tau + vec2(0.0, uFleckGrav * tau * tau);
      float r = uFleckR0 + uFleckR1 * hash(s * 1.3) * (1.0 - tau);
      vec2 c0 = floor(pos) + 0.5;
      vec2 c1 = floor(pos - dir * r * 1.2) + 0.5;
      if ((distance(px, c0) < r || distance(px, c1) < r * 0.7) && tau < 0.55 + 0.45 * hash(s * 5.1)) { on = 1.0; col = uInk; }
    }
  }
  float tb = (uP - uW0) / uFleckLife;
  if (tb > 0.0 && tb < 1.0) {
    for (int i = 0; i < 5; i++) {
      float s = float(i) + 11.0 + uSeed;
      float a = (hash(s * 3.1) - 0.5) * 2.6;
      vec2 dir = -vec2(uDir.x * cos(a) - uDir.y * sin(a), uDir.x * sin(a) + uDir.y * cos(a));
      vec2 pos = uStart + dir * uSplashSpeed * (0.4 + 0.6 * hash(s * 7.7)) * tb + vec2(0.0, uFleckGrav * tb * tb);
      if (distance(px, floor(pos) + 0.5) < uFleckR0 * (0.7 + 0.6 * hash(s * 1.3)) && tb < 0.4 + 0.6 * hash(s * 5.1)) { on = 1.0; col = uInk; }
    }
  }
  if (on < 0.5) discard;
  gl_FragColor = vec4(col, 1.0);
}
