// Ink stroke effect: one quad per stroke. aPos = clip-space corner, aUv = 0..1 over the effect cell (y down).
attribute vec2 aPos;
attribute vec2 aUv;
varying vec2 vUv;
void main() {
  vUv = aUv;
  gl_Position = vec4(aPos, 0.0, 1.0);
}
