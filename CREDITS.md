# Credits

- three.js r171 (lib/), MIT licence, three.js authors. https://github.com/mrdoob/three.js
- Palace textures (assets/tex/*.png) painted with klad (https://github.com/klad-app/klad). The drawings are ours; only the exported PNGs ship, no klad code. Sources: art/src/*.klad, generator art/tools/palace_tex.py.
- DG, the player sprite (assets/px/dg_idle.png, batch PX1), drawn pixel by pixel and outlined with klad 1.0.2 (pixel layers). The drawing is ours; only the exported PNG ships, no klad code. Source: art/px/dg.klad, sample hall art/px/sample-01/.
- All game code, systems, art and sound: Empress Decrees team.
- three.js GLTFLoader and BufferGeometryUtils r171 (MIT, mrdoob and contributors), used by the art review viewer art/viewer/ (not shipped in the game yet).
- lib/jsm/ (batch 17a, vendored unchanged from three.js r171 examples/jsm): GLTFLoader, KTX2Loader, BufferGeometryUtils, SkeletonUtils, WorkerPool, ColorSpaces (MIT, three.js authors);
  meshopt_decoder (MIT, Arseny Kapoulkine, https://github.com/zeux/meshoptimizer); ktx-parse and zstddec (MIT, Don McCurdy); basis_transcoder.js/.wasm
  (Apache-2.0, Binomial LLC, https://github.com/BinomialLLC/basis_universal).
- Asset encoders used at build time only (not shipped): KTX-Software toktx (Apache-2.0, Khronos Group), glTF-Transform (MIT, Don McCurdy).
- Cubic 11 pixel font v1.500 by ACh-K (art/px/qin-chibi/fonts/Cubic_11.ttf, converted from Cubic_11.woff2 in TakWolf/fusion-pixel-font assets/fonts/cubic-11), SIL Open Font License 1.1 with the notices in fonts/Cubic_11-OFL.txt (it builds on JF Dot M+H 12 and M+ BITMAP FONTS). Kept for the suits' planned glyph flash (not used in the game yet; DG's ult poem moved to LXGW WenKai on 1 Dec); the font file itself is not shipped in the game. https://github.com/ACh-K/Cubic-11
- LXGW WenKai (霞鹜文楷) Medium by LXGW, SIL Open Font License 1.1 with the notices in art/px/qin-chibi/fonts/LXGWWenKai-OFL.txt (it builds on Klee One by Fontworks). Used only to bake the eight brush-written characters of DG's ult poem (art/px/qin-chibi/fonts/poem_kai_24px.png, by tools/bake_poem.py) and, in the Bold weight (from the npm package lxgw-wenkai-webfont 1.7.0), the eleven characters of the suits' glyph flash (art/px/qin-chibi/fonts/suit_glyphs_kai_18px.png, by tools/glyph_flash.py); no font file is in the repo or the game. https://github.com/lxgw/LxgwWenKai
