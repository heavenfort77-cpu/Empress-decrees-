# Qin Court Pixel (Empress Decrees): study

Status: proposal, round 2 (29 Nov 2026). Nothing is approved until the owner approves a sample. Entry number: <next number>. Style Library not available in this session; nearest neighbours from the copies in the kits: 33 Pixelated 3D and 37 Box model (rooms), Painterly warm SF2 (proposal, figures), 1 Suit Mythology (technique only).
Type: single. Where: Empress Decrees, the assassin run: DG and the court champions as pixel sprites standing in 3D halls drawn at a low resolution (CONFIG.PIXEL, batch PX1: 640 x 360 class buffer, whole-number enlargement).

## Reference
- Theme (decides colour meaning and materials): the owner's research "Ground Kaymuse's machines in excavated Qin craft" (Xianyang excavation, Shiji, Met and museum objects; sources cited inside). Black belongs to the court (dress, banners, lacquer); halls are earth, 涂朱 red floors, white-ground plaster with painted bands, grey unglazed tile, bronze fittings. Live bronze is fresh brass-gold, patina only on dead or dormant things; inlay lines are gold or silver wire; one reserved hazard hue that no decoration uses.
- Anchor (measured): DG, approved 29 Nov 2026 11:25 (assets/px/dg_idle.png, source art/px/dg.klad).
- Supplements (technique only, nothing copied; licences: the owner's own kits):
  - suit_style_kit_v2 (entry 1 Suit Mythology, B.O.I): plate construction rules only (parts, seam on the lower-right edge, light band upper-left, rivet rows as the source of isolated pixels, alpha 0/255, contact shadows without translucency). Its art is B.O.I's and is never copied (project rule).
  - techno-plate (proposal): construction quality of plates (overlapping lames, rolled rims); not its steel colour (owner rule 25 Nov).
  - saga-study-model (samples approved): darkest ramp tone as the outline, broken on lit upper-left edges for human figures.
  - chibi-mech (proposal): coloured selective outline for bronze machines (tiger, giants) later.
  - rain-silhouette-kit (one game shipped at 640 x 360): contrast gates (rim OR ink >= 3:1 per edge; hazards are shapes, not colours; one warm light per scene).
  - Box-Model-Study (approved as entry 37): one texel size everywhere; NearestFilter magnification; no antialiasing.
  - Qin-Palace-Painted-Study (proposal): value plan and saturation caps for the rooms.
  - Wilted, Dawnfront, clown-and-mirror: read; nothing taken (different worlds; Dawnfront's weathered-machine materials kept for the bronze machines later).

## Measured
| Item | Native | Height | Colours | Isolated px | Semi-alpha | Notes |
|---|---|---|---|---|---|---|
| DG (approved anchor) | 32 x 48 | 46 | 27 | 3.5% | 0 | ink #1e1620; light upper left; 3/4 facing left, mirrored for right |
| 墨甲 champion (round 2) | 48 x 58 | 56 | 23 | 6.1% | 0 | one connected piece; feet row 56 |
| Contrast (figure edge = ink) | | | | | | ink vs red floor 3.9:1, vs stone floor 7.17:1 (gate 3:1) |
| Interior vs floor (reported, not gated) | | | | | | DG robe vs red floor 1.07, vs stone 1.72; lacquer lit vs red 2.38; lacquer vs stone 5.96 |
| Floors | 48 x 48 | | red 5, stone 4 | | | mean saturation red 0.51, stone 0.20 (cap 0.55) |

Round 1 finding: a dark 涂朱 floor (#6e2c20) left the ink outline at 1.72:1 and the black lacquer at 1.05:1 (the champion vanished). Rule from it: floors stay light enough that the ink outline holds 3:1 (relative luminance >= 0.13); black belongs to figures, banners and lacquer posts, never to floors.

## Values
- Grid and scale: sprites at native size in the game's low-res buffer (one sprite pixel = one buffer pixel at every camera distance, feet snapped to whole pixels: PX1). Shown at whole-number k (3 at 1080p, 2 at 720p). Alpha 0/255 only. No antialiasing anywhere.
- Sizes (characters): DG 48-px frame (32 x 48, height 46, measured); court champions 48 x 58 (height 54-56: armour and crest make them taller and heavier than DG); Kaymuse 48 x 64 proposed; guards and rebels 32 x 48 proposed; tiger and giants own frames later.
- Ink: #1e1620 on every outer edge of every figure (one style-wide outline). Doubled corners removed. Saga-style breaking of the outline on the lit edge is allowed on human figures only (not yet used).
- Light: one direction, upper left, on figures and textures alike. Lit top row and left third one step up; right third one step down; seams on lower-right part edges.
- Colour meaning (Qin):
  - Qin black lacquer (court armour, banners, posts), matte with a gloss streak: #120d0c #211814 #32261f #4c3a2e #7a6252.
  - School colour lives only on bindings, cords and painted sigils (owner rule 25 Nov). 墨: #561826 #8a2a3a #bb4d5c #de8590. The other eight: one mineral ramp each (proposed: cinnabar, malachite #2f8a5c, azurite #2e5a9c, Han purple #5b3f8c, ochre #b8862e, lead white, gold inlay, silver inlay; final mapping to schools to be set with the owner).
  - Bronze, live (fresh brass-gold): #4f3f27 #7b633c #a8884f #d2b678. Patina (#3f5a4c family) only on dormant or dead pieces.
  - Inlay wire: gold #e2b84a, silver #c8ccd0 / #8e959c (masks, plaques: Qin metalwork panel lines).
  - Timber: #2c1e16 #4a3324 #6b4c33 #8e6c48.
  - DG (intruder, approved): grey-blue robe, red sash, white mourning scarf; he is the only figure in pale cloth, so he reads first in every room.
  - Reserved hazard hue: saturated cyan #3fe6f0, never in decoration (to check against mercury in engine).
- Colours per sprite: 20-30 (DG 27, champion 23). Isolated pixels 3-12% (detail only: rivets, cord ties, eyes, studs).
- Champion construction: lamellar rows 4 px (lit top row, 2 body rows, dark seam), plates 5 px wide in a brick offset, bronze rivet every other plate on the body row, cord ties in the school colour on the seam row every 10 px; pauldrons stepped, bronze lower edge plus a dark contact line; masks bronze with gold brow inlay and silver cheek lines, eye slits in ink; each champion's outline first carries its school role (墨: tall pavise + lever beam), colour second.
- Rooms (3D, rendered in the low-res buffer): one texel density, 24 texels per metre on every surface (about one buffer pixel per texel across the view at the default 14 m camera), textures painted texel by texel from the ramps below, NearestFilter magnification, no baked light in tiling textures.
  - 涂朱 hall floor (main halls): #7e4a3e #935646 #a86552 #b7735e #c6846c; 1 m squares with grout on the lower-right edge; a broken 米-grid incised on one square in four.
  - Stone paving (courts, corridors; the approved sample's calm floor): #857a68 #9c907b #b0a48d #bfb39c.
  - White-ground plaster: #a99d86 #c2b79f #d8cfb9; lacquer dado with a vermilion line and bronze nails; mural band of cloud scrolls in vermilion #96322a #c4492f and mineral green #3c5f57 #5d8a7c on #d8cfb9.
  - Rammed earth: #6e5639 #8c6f48 #a88a5e #b99c6e with layer lines every 2-3 texels (8-12 cm) and frame-joint seams.
  - Burning (later): char = swap to the dark lacquer ramp and redden earth, by material swap, not new meshes.
- Gates (automated in the script): alpha 0/255; one connected piece; champion height 52-56; colours 20-30; ink vs every floor >= 3:1; floor mean saturation <= 0.55.

## Samples, round 2 (29 Nov 2026, not approved)
### Figure (original)
| Figure | What it shows |
|---|---|
| 墨甲 Mo Defender (court champion) | Black-lacquer lamellar with 墨-red cord ties and bronze rivets, stepped pauldrons with bronze edges, bronze mask with gold brow inlay, silver cheek lines and ink eye slits, crimson crest, a tall timber pavise with bronze rim and studs and a balance-beam sigil (衡) in cord red, the lever beam over the right shoulder. 3/4 facing left, light upper left. |
### Files
- qin_court_px.py: the generator (CONFIG, helpers, characters as data, textures as data, mock scene, checks). Run: python3 qin_court_px.py OUT dg_idle.png. Needs Pillow and numpy.
- champ_mo_1x.png, champ_mo_3x.png; lineup_6x.png (DG and the champion at the same scale on the red floor).
- tex_floor_red, tex_floor_stone, tex_wall_plaster, tex_earth (1x and 4x).
- scene_native.png (640 x 360) and scene_1080p.png (x3): a flat mock of the game's view (not a 3D render; the floor is squashed by sin 40 deg).
- checks.json; round1/ (the first round's script and output).
### Checks run (code tool only)
- FAIL lines 0 on round 2: alpha 0/255 (both), one piece (both), champion height 56 (52-56), colours 23 (20-30), ink vs red floor 3.9 and stone 7.17 (>= 3), floor saturation red 0.51, stone 0.20 (<= 0.55).
- Missed study targets: champion isolated pixels 6.1% (owner hero standard 9-12%; DG is 3.5%); champion colours 23 (owner hero standard 26-28).
### Open
- Not seen in the game: textures are not yet on the 3D rooms (that is batch 2), so texel density on screen and shimmer at the 0.75x close zoom are unchecked.
- One view only (3/4 left, mirrored); no idle or attack frames for the champion.
- Weak spots a person would see: the lamellar is still regular; the helmet is small for the body; the right forearm reads muddy; the sigil can read as a cross.
- School-colour mapping for the other eight champions not set.

## Draft library entry (proposal until approved)
## <N>. Qin Court Pixel (pixel sprites in low-res 3D Qin halls, 48-px figures), proposal
- Type: single
- Where: Empress Decrees (assassin run), figures 48 px (DG 32 x 48, champions 48 x 58) in a 640 x 360 class buffer.
- Source: the owner's Qin research (excavation and texts, cited there) for meaning and materials; technique from the owner's kits (plate construction, contrast gates, one texel size); all art original.
- Look: one pale intruder against a black-lacquer court: lamellar champions with school-coloured cords and bronze inlay, in halls of red floors, white plaster with mural bands, rammed earth and bronze fittings; one ink outline, one light from the upper left, every surface at one texel size.
- Palette: as Values above.
- Grid, canvas, scale: native sprites in the low-res buffer, whole-number display, alpha 0/255, no antialiasing; room textures 24 texels per metre.
- Proportions: DG 46 px tall; champions 54-56 px.
- Outline and light: 1 px ink #1e1620; upper-left light; seams lower right.
- Animation: DG idle 2 frames x 0.83 s (approved); others not drawn.
- Sizes: 48-px rung measured (DG) and proposed (champions); other rungs not drawn.
- Technique: qin_court_px.py (sprites as row data plus a lamellar helper; textures as data); DG drawn in klad (art/px/dg.klad).
- Samples, approved <date>: none yet (DG approved separately 29 Nov 2026).
- Open: as above.
