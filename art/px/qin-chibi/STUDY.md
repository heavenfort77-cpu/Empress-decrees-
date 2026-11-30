# Qin Chibi Court (pixel, PixelLab anchor): study

Status: proposal. Tone approved by the owner 30 Nov 2026 09:58 ("yes but do up the weak spot"); round 2 sample done, not yet approved. Type: single (Qin Court Pixel proposal of 29 Nov stays untouched). Where: Empress Decrees, every asset.

## Owner decisions (30 Nov 2026)
- 09:03 the art is very bad (panel: three looks mixed, placeholders, no fire/mood, debug-looking effects, champions blur, prototype UI).
- 09:11 redo ALL art as pixel art; 09:15 "the design stays the same" (same characters, rooms, kits).
- 09:37 PixelLab for characters; 09:48 owner generated DG and 墨甲 from Claude's prompts (pixellab/, metadata.json holds prompts and settings).
- 09:54 every other asset in the same style and tone, made with cocolito + klad.
- 09:58 tone approved; fix weak spots (round 2 done).
- This undoes 29 Nov 19:14 option A (everything 3D). The 3D DG (default since 69f4381) is to be replaced by the PixelLab sprite when the in-game batch lands.

## Anchor (measured, pixellab/ characters, 64 x 64, 8 directions, view low top-down, template mannequin)
| | DG | 墨甲 | hero standard |
|---|---|---|---|
| height | 58-63 | 60-62 | |
| colours | 35-52 | 59-64 | 26-28 |
| single pixels | 24-30% | 44-46% | 9-12% |
| semi-alpha | 0 | 0 | 0 |
- Outline: closed near-black #000105 (94-98% of edge pixels). Shadows go purple-maroon #1b0f20 #241626 #2f1e2d; lights warm. Light mostly front-top. Mean same-colour run 1.3-1.45 px (very fine).
- Licence: PixelLab terms 3.3, the user retains ownership of content created (checked 30 Nov).

## Values (environment, from hall_mock.py CONFIG/PAL)
- Ink #000105 on props and posts, never on floor tiles. Lacquer sh0-sh4 #1b0f20 #241626 #2f1e2d #432a26 #5e4038.
- 涂朱 floor fl0-fl4 #6e3a34 #94594a #a06453 #ad715e #ba806b (ink vs fl1-fl4 3.76-6.35:1; mean saturation 0.49, cap 0.55).
- Plaster pl0-pl3 #8f8172 #b4a78f #c9bea6 #dcd3bd; vermilion #7d2025 #a8321e; mineral green #2f4f4a #4f7a6c; bronze #5e3d27 #76512c #97723d #c39a52 #e2c27a; fire #b8401e #e8742a #f6aa48 #fde49a (steady, no ink outline).
- Floor tile 1 m = 36 x 24 buffer pixels (40 deg camera); grout lower-right; chipped corners, cracks, 米 mark about 1 tile in 7.
- Characters 64 px frame in a 360-px-tall buffer (Arifureta share of screen ~18%, measured on the owner's screenshot).

## Samples
- out/qin-chibi-hall-sample-r1-3x.png, round 1 (flat pillar, cone fire, zigzag frieze, floor too dark/saturated: fixed).
- out/qin-chibi-hall-sample-r2-3x.png, round 2 (rounded pillar with 釭 sleeves, pilasters, 鼎 with loop handles and tongue fire, varied worn floor). env_1x.png = room only; scene_r2_1x.png = with DG (lighter robe) and 墨甲.
- out/dg-robe-options-4x.png: DG as generated / 1 step darker / 2 steps lighter. Robe vs floor: 1.15-1.61 / 1.04-1.34 (fails the owner's 1.5 goal) / 1.56-2.18 (passes). Recommended: 2 lighter. OWNER HAS NOT PICKED.
- Generator: hall_mock.py (python3 hall_mock.py OUTDIR; writes hall_mock.klad, one pixel layer per floor/wall/pillar/brazier, exports env_1x.png). Backups in backups/.

## Open
- Owner's robe pick.
- 墨甲 cleanup: colours to ~28 on the Qin ramps, armour noise (44%) rebuilt as plate rows with a rivet each, mask slits visible.
- DG: scroll in the same hand in every view; dagger tip visible.
- Movement (owner's attachments, 30 Nov 09:48): Briar Prince kit (rain-silhouette-kit scripts/briar/prince_kit.py: idle 4 frames half-pixel rise + chin lift, run 8 frames legs half a cycle apart, lean, lift pattern, single poses jump/fall/dash/slash/down/hurt); character01 walk (step time from leg length and ground speed, planted stance, knee bend, bob); timing from each school's RUN values in art/tools/suit_blender.py (e.g. mo cad 4.0, lean 0.22, bob 0.02, attack windup 0.5 s). Per character: idle 4, run 8, attack (windup >= 0.4 s), hit 2, death 4.
- The rest of the cast through PixelLab with the same settings and prompt tail (see pixellab/metadata.json).
- References the owner sent 09:34 (technique only, not shipped): Met kneeling archer 640798, HK gov armoured general, Reed College terracotta and stone armour pages, Qin tiger tally (Wikimedia, CC), bronze chariots (Met 640803), SBMA hollow brick with tigers, Met hollow brick 700581, floor tile 717366, fire/smoke packs (Reactorcore CC0, stealthix CC0), Fusion Pixel Font (OFL-1.1, can ship).

## Owner decisions 30 Nov, later
- 10:27 hall round 2 APPROVED. Run animation: keep the code route (upper body static) for all 8 directions. Redraw all other characters with the two PixelLab characters as the reference, through cocolito and klad. Push allowed.

## Samples, PX12-PX13 (30 Nov 2026)
### Files
- tools/dg_move8.py: DG idle 4 + run 8 in all 8 directions from pixellab/characters/Idle/Idle/rotations (Briar LEG_KEYS, legs half a cycle apart, lean and hem swing scaled by the facing, 1 px dip on the down frames, no rise: the sprites have no headroom). Run: python3 tools/dg_move8.py pixellab/characters/Idle/Idle/rotations out/dg-robe-options-4x.png OUTDIR. Output out/px13/dg_8dir_idle4_run8_1x.png (768 x 512: rows S, SE, E, NE, N, NW, W, SW; columns idle 0-3, run 0-7), GIFs dg_8dir_run_3x.gif, dg_8dir_idle_3x.gif. Timing: run 66 ms per frame, idle 250 ms.
- tools/door_piece.py: door closed and locked (out/px12). Not approved.
- tools/champ_render.py: champions from a small 3D parts model rendered at 64 px (cocolito method 2), ramps from the anchor's own colours, written into klad. Run: python3 tools/champ_render.py fa OUTDIR. Output out/px13/fa/: fa_8dir_1x.png, fa_8dir.klad, fa-vs-anchor-r1.png, fa-in-hall-r1-3x.png.
### Checks run (code tool only)
- DG 8 directions: PASS 8 of 8 (lowest pixel on the source's ground row, never above the source's top, no side-edge pixel, no semi-alpha, palette only, one connected piece).
- 法甲 round 1: PASS 8 of 8 on height 57-62, feet row 62, outline closed 97-100%, klad export equal to the grid, 0 semi-alpha.
- 法甲 against the anchor (south view): colours 26 (DG 35, 墨甲 59); single pixels 7% (30%, 46%); mean run 1.85 px (1.44, 1.30). Verdict: OFF. In range: size, outline, palette family, light side. Off: no painted detail, flat face with 3-pixel eyes, plate rows read as bricks, shapes are balls and tubes.
### Open
- 法甲 is NOT approved and not at the anchors' level. Other champions not started in code.
- DG run: arms, sleeves and scroll are static by the owner's choice. South and north strides are short (feet move 4 px on screen at depth 0.5).
- Robe: two steps lighter is still an assumption.

## PX14: image generator test (30 Nov 2026, owner 10:41 "generate an image generator to assist you")
- Built on the existing ComfyUI CPU-runner route: branch ci-comfy-px (.github/workflows/comfy.yml, ci_comfy/gen_px.py, ci_comfy/prompts.json, inputs in ci_comfy/in/). Image-to-image over the code-rendered sprite, optional noise mask, optional IP-Adapter style reference (ip-adapter-plus_sd15, Apache-2.0; node pack cubiq/ComfyUI_IPAdapter_plus). Model SD 1.5 + LCM LoRA, 8 steps. Results in ci-out out/comfy/<run>/job<N>/. tools/px_bake.py turns a 512 px result back into a 64 px sprite (our silhouette and outline, colours snapped to the anchor palette).
- Run 46342652422 (plain image-to-image): completed, 4 of 4 jobs success; 93-261 s per image; job 2 (DG in-context, 4 images) finished long after the others and its images were not looked at. Sheets out/px14/raw_job0.png, raw_job1.png, fa_code_vs_baked_run1_3x.png.
- Run 46345614555 (IP-Adapter): 10 of 16 images back, 93-188 s each; the 6 text-to-image items failed (cause not read). Sheet out/px14/raw_run2.png.
- Verdict: the generator runs, but it does NOT reach the anchor. Plain SD 1.5 gives generic low-detail figures (no gain over the code render; at denoise 0.55 it invents a different character per direction and faces on back views). With IP-Adapter it copies the reference's content (a 墨甲 or DG lookalike), not a new champion in that style, and the pixel work is still crude. Not usable for shipped sprites. Usable for concept references only.

## PX15-PX16: champions from the owner's own pixels (30 Nov 2026)
- Owner 11:36 "create artifact to achieve same results": an artifact page can only ask Claude for text (capability sample), so it cannot generate images. Test out/px15/kit_test.png: a material remap of 墨甲 keeps the painted detail but is a recolour.
- Owner 11:4x picked "Reuse my sprites' pixels": recolour the 墨甲 and DG pixels per school, new helmets, shoulders and weapons drawn in code; he accepts that the bodies look related.
- tools/champ_kit.py (python3 tools/champ_kit.py fa pixellab/characters OUTDIR): body = 墨甲 with materials remapped by brightness rank (plates to black lacquer, bronze to silver, red cloth to off-white), old helmet and mask cut, crossbow outside the shoulder width cut, four columns removed to slim it; head = DG's head with the face kept, hair repainted as the lacquer helmet, topknot, cord and scarf removed, a silver brow band; code-drawn 獬豸 horn and jian. All 8 directions.
- 法甲 kit round 1, out/px16/: fa_kit_8dir_1x.png, fa_kit_8dir.klad (export equals the sheet), fa-kit-vs-anchor-r1.png, fa-kit-in-hall-r1-3x.png. Checks PASS 8 of 8 (height 57-61, feet on 墨甲's ground row, outline 100% dark, 0 semi-alpha).
- Against the anchor (south): colours 44 (DG 35, 墨甲 59); single pixels 42% (30%, 46%); mean run 1.27 px (1.44, 1.30); width 43 (墨甲 56). In range on every number. NOT approved.
- Weak, seen by eye: the helmet still reads as long black hair with a horn; the face is DG's face; the shoulder plates and stance are 墨甲's; the off-white apron of the design is missing; crossbow leftovers sit at the hip in some views; the sword is a thin 2 px line.

## PX17: the rest of the cast from the owner's sprites (30 Nov 2026)
- Owner 12:30 "this work a lot better"; 12:53 sent a second PixelLab export (pixellab/export2: 法甲, 道甲, and a rhino battle mech in view "side"; no Kaymuse in it) with "use, reuse and edit for all pixel characters".
- The real 法甲 and 道甲 are used as generated. The PX16 法甲 kit sample is superseded by his real 法甲 (it was never approved).
- tools/champ_kit2.py (python3 tools/champ_kit2.py tools/kit_bases OUTDIR [names]): bases DG, 墨, 法, 道 in tools/kit_bases. A character = one base's body with materials remapped by brightness rank + another base's head (face kept; hair repainted or kept; topknot cut) + crest and weapon drawn in code. The cast is the CHARS table.
  - 儒: 法 body in brown lacquer, gold, ochre; 道 head, board cap; keeps the sword, bow added.
  - 阴阳: 道 body in black silk and black lacquer; 法 helmet head in silver, sun disc; dark and light orbs.
  - 杂: 法 body in brown, gold, pale blue, sword cut; 道 head with the hair as a pale-blue cap plus a code-drawn cap top; orb.
  - 名: 法 body and helmet in brown, silver, purple; purple plume; bronze wheel.
  - 纵横: 法 body with gold and green; DG head, hair as a black helmet with a gold brow band, twin green plumes; staff.
  - 农: 墨 body with blue cord and cloth, hat toward straw, mask toward skin; hoe.
  - Kaymuse: 道 body in black silk; DG head, topknot cut, red lips; 冕 crown board with jade bead strings. Standing.
- Files out/px17/: <name>_8dir_1x.png for ru, yy, za, ming, zh, nong, kaymuse; .klad for ru, za, ming, zh, kaymuse (export equals the sheet 5 of 5; 阴阳 with 90 and 农 with 117 colours exceed the 87-symbol grid legend and are PNG only); cast-lineup-south-4x.png, cast-8dir-2x.png, cast-in-hall-3x.png.
- Checks (height 54-63, feet on the base's ground row, outline at least 94% dark, 0 semi-alpha, no side-edge pixel): PASS 7 of 7 characters, 8 directions each. South view numbers: colours 42-73, single pixels 28-44% (anchors 35-59, 30-46%).
- NOT approved. Weak, by eye: sword stubs left at the hand on 杂 and 纵横; crossbow leftovers on 农 and its face is a blur under the hat; the hoe, staff and bow are thin code lines; 儒, 杂 share 道's face and 纵横, Kaymuse share DG's; Kaymuse is not clearly a woman and has no throne pose; 杂's slips, 农's basket, 纵横's cape and 名's disc shoulders are missing; colours per sheet are above the 26-28 hero standard.
- Not done: the 皇家 guard, cubs, Tiger Demon, giants, buff creatures (the rhino mech is a possible base for the machines; its view is "side", not low top-down); run and attack frames for anyone but DG.

## PX18: head fixes (owner 30 Nov 13:01: "look at the heads. off point, unattach and missing")
- Cause: a transplanted head was centred on the body's centre (not on where the body's own head was), dropped until its lowest pixel met the collar (different in every view), and the hair of 道 and DG was partly deleted as scarf (dark blue-black hair fell in the "blue" class) or cut with the topknot by a row-width rule that fails once the face splits the hair.
- Removed by: head centre on the old head's centre and chin row on chin row (same rule in all 8 views); a neck bridge (the head's central columns run down to the body, at most 9 px); scarf, cord and band are deleted only when light or saturated; the topknot is the lobe an opening of the whole head silhouette removes (radius 5); the board cap and the crown are drawn centred on the head; 纵横 uses the 道 head; Kaymuse keeps her pinned-up hair under the crown.
- Proof: out/px17/cast-8dir-3x.png (rebuilt), out/px17/check.txt: PASS 7 of 7 characters in 8 directions (commit ba98457 claimed this while 儒 north was 53 px against the 54 limit; fixed in the next commit by lifting its head 1 px); klad export equals the sheet for the 4 sheets with at most 87 colours (儒, 杂, 名, Kaymuse); 阴阳 89, 纵横 91, 农 117 colours are PNG only. Backup of the earlier script: backups/champ_kit2_before_heads.py.
- Still weak: 儒, 杂 and 纵横 share 道's face; 杂's cap is a plain cone; the crown's jade beads sit on the hair, not hanging clear; weapon leftovers as listed under PX17.

## PX19: three faces made distinct (owner 30 Nov 14:10: "儒, 杂 and 纵横 share 道's face. change eyes, hair or give facial hair")
- edit_face() in tools/champ_kit2.py, set per character by face=(...) in the CHARS table. Features are placed by rows counted up from the chin row (a profile uses its own chin row, one higher) and by the detected eye and mouth columns; applied in the 5 views that show the face (S, SE, E, W, SW).
  - 儒: moustache and a long chin beard (scholar). Hair stays black.
  - 杂: amber eyes with a pupil and a catch light, brows lifted one row (alert). Hair is under the cap.
  - 纵横: thin split moustache with dropping ends, brows rising to the outside, hair repainted dark brown.
- Files: out/px17/faces-ru-za-zh-7x.png (close-up), cast-lineup-south-4x.png, cast-8dir-3x.png, cast-in-hall-3x.png, the 8-direction sheets and .klad files rebuilt. Backup backups/champ_kit2_before_faces.py.
- Checks: out/px17/check.txt PASS 7 of 7 characters, 8 directions; klad export equals the sheet 4 of 4 (儒, 杂, 名, Kaymuse); 阴阳 89, 纵横 89, 农 117 colours are PNG only.
- Pixels changed in the head rows against the PX18 sprites: 儒 14-21 per face view, 杂 16-22, 纵横 10-27 (plus its hair in the back views); 0 in 儒's and 杂's back views.
- Weak: at play size (1x) the edits are 1-3 pixels each: 儒's beard reads, 杂's eye colour and 纵横's moustache are subtle. Not approved.

## PX20: caved-in heads (owner 30 Nov 14:40: "compare to other, there a cave in their head")
- Cause: on 儒, 杂 and 纵横 the topknot was cut out of the 道 head and nothing replaced it, so the skull top was flat or dented and lower than on the PixelLab heads. A second fault showed only in the south view: put() used Python's round(), which sends x.5 to the even column, so the centred caps were drawn with every other column missing.
- Removed by: the cut topknot is replaced by a full skull dome (CONFIG DOME_ROW 12, DOME_H 8.0, DOME_N 2.5: a rounded arch from the forehead row, as wide as the head there), filled from the nearest inner hair pixels, never from the old outline; put() rounds half up.
- Proof: out/px17/heads-vs-dao-5x.png (the 道 head above the three, 8 directions); out/px17/check.txt PASS 7 of 7 (儒, 杂, 纵横 now 62-63 px tall, 道 itself 62-63); klad export equals the sheet 4 of 4. Backup backups/champ_kit2_before_dome.py.
- The head lifts added earlier for height (儒 -2, 杂 -1) are still in the table; with the dome they are no longer needed for the height limit.

## PX21: Tiger Demon and gold statue, round 1 (owner 30 Nov 14:41 and 14:48)
- Owner: the rhino battle mech of export 2 (64 px, tools/mech_bases/mech64) is the reference for the gold statues and the Tiger Demon; 14:48 a second export (pixellab/export3: the same mech design at 48 px, view low top-down, 8 directions; tools/mech_bases/mech48) "use this as well for reference".
- tools/mech_kit.py (python3 tools/mech_kit.py tools/mech_bases OUTDIR), same reuse method as the champions: the mech's own pixels, materials remapped by brightness rank.
  - tiger_awake: 64 px mech, grey armour to fresh brass-gold bronze, brown shield face and joints to black lacquer; rhino horn cut (painted over in the front view, shield filled behind it in the south-east view); dark bands across the lit plates; brow and cheek stripes, pale muzzle with a dark nose and two fangs, eye lights in fire colours. Head positions per direction are the HEAD64 table (read off a pixel grid).
  - tiger_asleep: the same in verdigris, eyes dark (the statue under the throne).
  - gold_statue: 48 px mech, armour to gold, shield face to bronze, eye lights off. Its rhino head and horn are unchanged.
- Files out/px21/: tiger_awake_8dir_1x.png, tiger_asleep_8dir_1x.png, gold_statue_8dir_1x.png, the three .klad files (export equals the sheet 3 of 3), tiger-demon-r1-3x.png (reference row, awake, asleep), gold-statue-r1-4x.png (reference row, statue), tiger-statue-in-hall-3x.png (DG, 法甲, the tiger, the statue at 1x and at 2x display scale), check.txt.
- Checks (feet on the mech's ground row, height within 6 px of the mech, outline at least 94% dark, 0 semi-alpha): PASS 3 of 3 builds, 8 directions. Colours 23-27 (mech 57-64): the remap narrows the palette; single pixels 24-33% (mech 30-44%).
- NOT approved. Weak, by eye: in profile the head still reads as a boar or bear snout more than a tiger; back views carry no tiger cue but the bands; it keeps the mech's shield and ram cannon; it stands, the GDD statue crouches; the statue still has the rhino head; at 1x the statue (46 px) is shorter than a champion, at 2x its pixels are twice the size of everything else.

## PX22: Tiger Demon as a four-legged bronze machine, rounds 1-2 (owner 30 Nov 15:14)
- Owner: create the Tiger Demon from his mechanical-tiger picture (a four-legged machine: striped head and plates, exposed joint hubs, guns on the back, blades on the flanks, a bladed tail, orange glow), his Qin research note (docs/research), and the skills turnaround-to-cutaway, cocolito, movement-2d-3d; it must keep the tone of the other characters and assets and be larger than the characters. His picture is a technique reference and is not stored in the repo. This replaces the two-legged PX21 tiger (never approved); the PX21 gold statue is untouched.
- Design, with what was taken from where:
  - from the picture: four legs with hubs at shoulder, hip, knee and hock; segmented plates over a dark core; stripes; a weapon on the back and a blade on each flank; a ringed tail ending in a blade; lit eyes and mouth.
  - from the research note: fresh brass-gold bronze awake, verdigris asleep; stripes as black inlay bands, not paint; gold hubs; no guns (gunpowder is later than Qin): a multiple-bolt crossbow (连弩) on a gold mount instead; bronze blades (铍) in sockets; no neon lines, only the eyes and the mouth carry fire colours; a throat core for the "roar" weak point.
  - assumed, not confirmed: the crossbow in place of the guns; the stockier chibi build (body length to back height 1.6, the picture about 2.1, read by eye) to sit with the chibi cast.
- tools/tiger_render.py (python3 tools/tiger_render.py OUTDIR; all 8 directions in about 10 s): 94 simple parts (ellipsoids, tapered limbs, boxes) in model units of one sprite pixel; sphere-traced at 128 x 128, one sample per pixel, camera pitch 22 degrees; one light from the upper left with a hard cast shadow; 9-tone ramps from the cast's palette families; a seam line at every boundary between two parts, ink at big depth steps, a lit bevel on the near edge; a small tone jitter for the painted look; ink outline outside. The two looks (awake, asleep) are the same render with other ramps.
- Files out/px22/: tiger_awake_8dir_1x.png, tiger_asleep_8dir_1x.png (1024 x 128 sheets, order S, SE, E, NE, N, NW, W, SW), the two .klad files (export equals the sheet 2 of 2), tiger-machine-awake-8dir-3x.png, tiger-machine-asleep-3x.png, tiger-machine-vs-cast-3x.png, tiger-machine-in-hall-3x.png, check.txt, palette.txt. Backup backups/tiger_render_before_r2.py (round 1: pale, toy-like; fixed by darker metal, seams, longer legs, hubs moved out, broader head).
- Checks: PASS 16 of 16 (two looks x 8 directions): ground row 120, no frame-edge pixel, outline 100% ink, larger than a 64 px character (side view 116 x 82 px, front 48 x 102; DG 40 x 63).
- Against the owner's sprites: colours 35-40 (rhino mech 57, DG 35); single pixels 25-31% (mech 30%, DG 30%). Close on both; NOT approved.
- Weak, by eye: it is a clean render, smoother than the painted PixelLab sprites; the side-view head is blocky and its eye is 3 pixels; the hind legs read as stacked lumps; the crossbow reads as a box with sticks; the asleep statue stands in the same pose (the GDD statue crouches).
- Movement (not built): the model's legs are fixed points, so a walk needs the leg chains made posable (two-bone IK per leg, planted feet as in the cutaway skill). No big-cat timing reference is attached (the Muybridge book in the movement skill is the human volume), so any cycle time would be a guess until a reference is supplied.

## PX23: Tiger Demon round 3 (owner 30 Nov 15:21 named three weak spots: hind legs read as stacked lumps; the crossbow reads as a box with sticks; the asleep statue should crouch)
- Hind legs. Cause: thigh, knee hub, shank, hock hub and paw were near the same thickness and the near and far legs stood on the same spot, so the side view stacked them. Removed by: a cat's leg (thigh 6.6 tapering to 3.2, slim shank back to the hock, short cannon bone, hubs smaller than the limb, the hip hub shrunk and its centre dot dropped) and a standing stride (POSES 'stagger': each leg set forward or back so near and far legs separate).
- Crossbow. Cause: a large gold box on the back with thin sticks. Removed by: a long lacquer tiller aimed up and forward on a gold pedestal, a wide recurved bronze bow in two segments with gold tips, the drawn string to a nut, three bolts in the groove, a slim banded magazine. In the pure side view the bow is still seen end-on.
- Statue pose. tools/tiger_render.py now takes poses (POSES table: body height, leg joints, tail): 'stand' and 'crouch' (belly down, forelegs stretched out in front, hind legs folded, tail laid along the flank, blade forward). The asleep look uses the crouch; asleep standing is kept as tiger_asleep_stand.
- Files out/px23/: tiger_awake_8dir_1x.png, tiger_asleep_8dir_1x.png (crouch), tiger_asleep_stand_8dir_1x.png, three .klad files (export equals the sheet 3 of 3), tiger-machine-awake-8dir-r3-3x.png, tiger-machine-asleep-crouch-8dir-r3-3x.png, tiger-machine-r2-vs-r3-4x.png (round 2 above, round 3 below: side, back three-quarter, front three-quarter), tiger-machine-in-hall-r3-3x.png, check.txt. Round 2 stays in out/px22. Backup backups/tiger_render_before_r3.py.
- Checks: PASS 22 of 24 (three builds x 8 directions). FAIL: asleep (crouch) south 54 x 62 px and north 54 x 71 px against the rule "larger than a 64 px character" (longest side at least 80 px): seen from the front or back the crouched statue is wider than a character (DG 40 x 63) but not taller. Not fixed: making it pass means a bigger tiger and a frame above 128 px, the owner's call. Commit d3e861d and its message said 24 of 24: wrong, written before the check output was read. NOT approved.
- Still weak: a clean render, smoother than the PixelLab sprites; side-view head blocky, 3-pixel eye; the legs are slim next to the heavy body. Walk still not built (legs are posed by table now, which a walk can drive; no big-cat timing reference attached).

## PX24: Tiger Demon round 4 (owner 30 Nov 15:26: the side-view head is blocky; the legs are now slim next to the heavy body; the walk is still not built)
- Head. Cause: the head was a skull ball with a box muzzle on the same line, and the eyes sat on the front face, so the profile showed no eye and no slope. Removed by: a sloping forehead, a short rounded muzzle set lower than the skull with a pale lip pad and nose, a jaw hinged at the cheek and dropped open with a chin, eyes and sockets moved to the side (x 8.3), cheek bars, lower fangs.
- Legs. Cause: leg radii 3 to 4.6 px under a body about 30 px deep. Removed by: fore upper arm 6.6 to 4.4, forearm 4.0 to 3.4, paw 5.8 wide; thigh 7.8 to 4.6, shank 3.9 to 3.1, cannon 3.0, paw 5.6 wide; hubs at elbow, knee and hock.
- Walk. Built as a cat's lateral-sequence walk (left hind 0.0, left fore 0.25, right hind 0.5, right fore 0.75), 8 frames, 8 directions, paw on the ground for 0.75 of the cycle, so 3 paws are down in every frame. Each leg is posed by two-bone IK from its paw; a planted paw slides back 3 px per frame, the same as the body's advance (24 px per cycle). Body bob 0.8 px twice per cycle. Upper body, crossbow and tail do not move yet.
- GUESS: 130 ms per frame (1.04 s per cycle). No big-cat timing reference was supplied; the Muybridge book attached earlier covers people only.
- Files: tools/tiger_render.py (CONFIG WALK_*, LEG_FORE, LEG_HIND; backup tiger_render_before_r4.py), out/px24: tiger_awake / asleep / asleep_stand 8-direction sheets and tiger_walk_8dir_8f_1x.png (rows = directions in the usual order, columns = frames), four .klad files, tiger-machine-r3-top-vs-r4-bottom-4x.png, tiger-walk-east-4x.gif, tiger-walk-8dir-2x.gif, tiger-walk-in-hall-3x.gif, 8-direction 3x sheets, check.txt.
- Checks (out/px24/check.txt): still sheets 22 of 24 (the same two as PX23: crouched statue south 54 x 62 and north 54 x 71 px fail "larger than a 64 px character"; check not loosened). Walk 64 of 64 frames. klad export equals the sheet 4 of 4.
- Seen in the render, not fixed: in the standing side view the far hind leg overlaps the near one and the pair reads crowded; the hind knees stay strongly bent through the walk; the lacquer mask keeps the face dark in the three-quarter view.
- Not approved.

## PX25: Tiger Demon round 5 (owner 30 Nov 15:37: fix the five weak spots listed for PX24; "crouched statue stay lower than a character from front and back is fine")
- Reference found: Day and Jayne 2007, "Interspecific scaling of the morphology and posture of the limbs during the locomotion of cats (Felidae)", J. Exp. Biol. (doi 10.1242/jeb.02703), read from scispace.com. Walking tigers (5 animals, 18 strides): lateral-sequence walk, duty factor 66-67 %, stride frequency 0.69 Hz (1.45 s per cycle, my division), speed 75 cm/s; knee 135 deg at footfall and 125 at midstance, ankle 133 and 125 (table 5).
- Timing. Cause: 1.04 s and duty 0.75 were guesses. Removed by: WALK_CYCLE_S 1.45, WALK_DUTY 0.667, 12 frames = 121 ms per frame, stride 36 px so a planted paw still slides a whole 3 px per frame.
- Hind knees. Cause: thigh 17.7 + shank 21.9 for a hip-to-hock distance near 23, so the knee sat near 72 deg all through the walk and in the standing pose. Removed by: thigh 15.0, shank 13.0, a hock bone 8.0 that leans toward the hip (values searched against the paper's angles). Result: knee 118 / 115, hock 132 / 129 (paper 135 / 125 and 133 / 125). The knee stays 10 to 17 deg more bent than the paper: the stocky build has a low hip for its stride.
- Hind pair crowded when standing. Cause: the standing pose had its own joint table with a 9 px spread. Removed by: the standing pose is now the walk at STAND_PHASE 0.1 with all four paws planted (12 px between the paws of a pair); the stagger table is deleted.
- Only the legs moved. Added: head nod 1 px twice per cycle, tail side sway up to 4 px at the tip arriving later toward the tip. The crossbow is bolted to the back and moves with the body bob only (stiff parts move on the body's beat).
- Dark face in the three-quarter view. Cause: stripe bands ran across the forehead and face, plus lacquer brows. Removed by: bands only behind the eyes (around the skull and ruffs), plain forehead, gold brows, smaller eye sockets.
- Check changed on purpose, owner decision 30 Nov 15:37: the crouched statue's south and north views may be lower than a character (CONFIG CROUCH_FRONT_BACK_EXEMPT; the line still prints the size). Walk check changed with the measured duty: a walk needs duty above 0.5 and at least 2 paws down (the 12 drawn frames have 3 down in every frame).
- Files: tools/tiger_render.py (backup tiger_render_before_r5.py), out/px25: three 8-direction sheets, tiger_walk_8dir_12f_1x.png (rows = directions, columns = frames), four .klad files, tiger-machine-r4-top-vs-r5-bottom-4x.png, tiger-walk-east-4x.gif, tiger-walk-8dir-2x.gif, tiger-walk-in-hall-3x.gif, check.txt.
- Checks (out/px25/check.txt): stills 24 of 24 (two of them by the owner's acceptance above), walk 96 of 96 frames, klad export equals the sheet 4 of 4.
- Not measured: stride length against the paper (36 px for a 37 px hip height is about 0.97 hip heights; the paper's tiger is about 1.33). Not approved.


## PX26-PX29 (30 Nov, after the 15:47 handover): guard, gold man, crab, Wanderer by the tiger route
Owner 15:47 and 15:50: the 皇家 guard, the 十二金人, the crab and the Wanderer are built by the same route and three skills as the tiger machine (parts model of signed-distance shapes, sphere-traced at sprite size, the tiger's ramps, ink outline). One script and one out folder per subject; tiger_render.py is not edited. All four are round 1, NOT approved. No .klad sheets this session (the klad clone and build were refused by the session's permission check): PNG only.
- PX26 guard 卒: tools/guard_render.py, out/px26. Frame 96, body 62-66 px beside DG's 63. Treads with rolling links, bronze face and hands, black lacquer lamellar with water-blue cords, belt, scarf, eye lights, a 矛 spear. New ramp 'water' around #2ea8e8 (docs/VFX.md apex colour). Move loop 6 frames (links 2 px per frame, spacing 6 px, body rumble 0.6 px); 66 ms per frame is a GUESS; the link travel is a visual loop, not matched to the game speed 3.6. Checks 11 of 11. Weak spots: the lamellar reads as one dark mass, the back of the head is a plain dark ball, the side view is narrow.
- PX27 gold man (bell-stand bearer): tools/gold_render.py, out/px27. Frame 224, 181-197 px tall = 2.9-3.1 x DG (about 5 m at 37 px per metre of height, measured from DG's 63 px for about 1.7 m). Build after his two mech references (huge shoulders, thick forearms, short thick legs, big feet); own design: crowned (冕) bearded head drawn 1.3 x larger than the references' sunk head (CONFIG HEAD_K) so the face reads, mirror boss, plate skirts, a great bell in the left fist, the striking beam (撞木) in the right. Looks: awake (bronze and gold, fire eyes) and asleep (patina). Stills only: no walk yet (no walking-giant timing reference; Muybridge plate 3, walking with a boulder, is the candidate once the PDF is attached). Checks 16 of 16. Weak spots: the beard reads as a striped panel, the awake look is one yellow-bronze mass with little dark, the side view merges arm and body. Backup backups/gold_render_before_r1b.py.
- PX28 crab: tools/crab_render.py, out/px28. A walking 鼎: lidded bronze cauldron with two ears, coals behind a belly grille, six legs, two pincers, eyes on stalks. 72-77 x 39-50 px (game body radius 0.7 m). Stills only. Checks 8 of 8. Weak spots: reads as a spider crab more than a cauldron from the back; the lid is pale.
- PX29 Wanderer: tools/wanderer_render.py, out/px29. A bronze crane under green patina (bronze water birds stood by the first emperor's tomb), gold legs and beak, dark tail, red crown. 22-57 x 51-59 px (game body radius 0.5 m). Stills only. Checks 8 of 8 after one art change: the wing bands were removed because they broke into single pixels in the diagonal views (north-east 33 % against the 32 % limit; plain wings 32 %).
- Single-pixel share, same method on every sprite (pixels with no same-colour 4-neighbour): his references DG 24-33 %, 墨甲 44-49 %, rhino mech 30-43 %, 48 px mech 33-46 %; the four samples: guard 22-30, gold man 17-19, crab 20-28, Wanderer 20-32. Colours per view: references 35-64, samples 30-46. So the samples are smoother and use fewer colours than his sprites; the gold man most of all.

## PX30 (30 Nov 17:07): approvals and the Wanderer as a deer
- Owner 17:07: "Wanderer needs another animal. the rest approved". APPROVED 30 Nov: guard 卒 round 1 (tools/guard_render.py, out/px26), gold man round 1 (tools/gold_render.py, out/px27), crab round 1 (tools/crab_render.py, out/px28). Assumed and told to him: the Tiger Demon round 5 (PX25) is covered too. Sources: those scripts and the grid .npy files beside each sheet.
- Wanderer round 2: a bronze deer under green patina in place of the crane (the crane clashed with the 铜鹤 smoke prop). Gold antlers (main beam, brow tine, rear tine, forked top), gold spot inlay on the back, gold collar and joints, dark hooves. tools/wanderer_render.py (crane version: backups/wanderer_render_before_deer.py, out/px29). out/px30: wanderer_8dir_1x.png, wanderer-deer-8dir-r2-3x.png, wanderer-deer-in-hall-r2-3x.png, check.txt. 20-50 px wide, 56-62 px tall (model scale 0.82 after the first build stood 63-70 px against the 62 px limit). Checks 8 of 8. Stills only. Not approved. Weak spots: the collar's coal bead does not show at play size; the front view is very narrow (20 px); legs read stiff (straight posts, no walk yet).

## PX31 (30 Nov evening, new session): the other four guard types from the approved 卒
- Round 1, APPROVED by the owner 30 Nov 19:07 ("push and both approve"; the same message approved the PX30 deer). tools/guard_types_render.py (the shared blocks copied from guard_render.py; the approved 卒 script and out/px26 are not edited), out/px31. Run: python3 -I tools/guard_types_render.py out/px31 all (8 views of all four: about 20 s). Stills only.
- Same treads, bronze face, eye lights, scarf, court black and water-blue as the 卒. What differs per type (own design, after docs/BURNING-PALACE.md's roles):
  - 弩手 crossbowman: dark blue robe (new ramp 'navy' = the water ramp moved three steps down) with a small black chest plate, the flat board cap (长冠) with a gold pin, a crossbow with bronze limbs held across the body, a quiver of bolts on the back. 34-44 x 63-67 px, colours 48-54, single 20-30 %.
  - 盾 shieldbearer: helmet with bronze brim, cheek guards, neck guard and a gold crest with a blue tuft; heavy gold-rimmed shoulders; a tall waisted lacquer shield with gold rim, blue ridge and gold boss on the left arm; no weapon (his role is block and shove). 33-46 x 65-68 px, colours 36-37, single 23-28 %.
  - 伍长 squad leader: officer's cap with two gold pheasant tails (鹖冠), moustache, gold shoulder rims, dark blue cape, raised sword, a banner (blue flag, gold rim, dark glyph) on a back pole. 26-46 x 76-85 px with the banner, body 59-63 px, colours 42-53, single 22-31 %.
  - 车 chariot: long treads with five wheels a side and hub blades, lacquer box with a gold rail, dash board, bronze ram and two lances, a parasol on a pole (after the tomb's bronze chariots), a dagger-axe (戈) on the right rail, a 卒 driver at a gold control bar. 54-58 x 80-89 px with the parasol, body 64-72 px, colours 44-46, single 22-29 %.
- Checks 42 of 42: 32 view checks (ground row, frame edge, outline, body height, single pixels up to 32 %) and 10 shape checks (every pair of the five guard types, the 卒 included, differs in at least 15 % of the joined outline in the south and the east view; measured 15-57 %; the closest pair is 弩手 and 盾 at 16 % south).
- Art changed to pass, checks not loosened: crossbow string reduced to one line and the tiller and quiver bands thinned (single pixels 35 % to under 32 %), the cap made a flat board, the driver lowered and the ram and lances shortened (body 74 to 72 px), shoulders, shield and quiver enlarged or moved (弩手 against 盾 7 % to 16 %).
- Weak spots: the crossbow is small at play size (about 20 px) and merges with the robe in the back views; the 伍长's sword is 2 px wide; the chariot's driver fills the box and the parasol stands on a thin pole; 盾 and 卒 share the same body under the shield, so they differ mostly by helmet, shoulders and shield.
- No move loops yet (the 卒's tread loop applies to all four; the model takes the same phase value, not rendered or checked). .klad sheets added after approval: tools/grid_to_klad.py (4 of 4: klad's export equals each grid, 0 semi-transparent pixels); the same script made the sheets for px26, px27, px28 and px30 (6 of 6).

## PX32 (30 Nov night): move loops for the four guard types, the deer, the crab and the gold man
- NOT approved; shown to the owner 30 Nov. tools/move_loops.py imports the approved scripts and does not edit them: each loop is the approved standing model with its leg parts moved or re-posed, rendered by that script's own renderer and checked with that sheet's own checks. out/px32/<subject>/ (sheet of 8 rows x frames, GIFs east and 8 directions, .klad, check.txt, klad-check.txt). Run: python3 -I tools/move_loops.py out/px32 SUBJECT.
- Rule for the game: the frame follows the DISTANCE travelled (one cycle = the stride), not the clock, so planted feet and tread links hold at any speed. The milliseconds are for the GIFs.
- Results (each: all frames pass the approved sheet's checks + the gait check; klad export equals the sheet):
  - 弩手, 盾, 伍长, 车: the 卒's tread loop, 6 frames x 8 directions = 48 of 48 each; links travel 1.88 px per frame on a 5.64 px spacing. The chariot's driver rumbles down from his standing height, never above it (he stands at the height limit). Preview 66 ms.
  - Deer: lateral-sequence walk, 12 frames x 8 = 96 of 96, at least 3 hooves down, a planted hoof slides 1.44 px per frame, stride 17.2 px. Cycle 1.11 s and duty 0.667 are the tiger's measured walk (Day and Jayne 2007) scaled by dynamic similarity (Alexander and Jayes 1983: cycle x sqrt of the leg length ratio). Legs by two-bone IK.
  - Crab: walks sideways toward its own left, two sets of three legs in turn (the fiddler crab's pattern, Barnes 1975), 8 frames x 8 = 64 of 64, at least 3 of 6 points down, 2.00 px per frame, stride 16 px. Cycle 0.48 s, duty 0.625 and stride are GUESSES.
  - Gold man: slow stiff-legged stomp (design: "slowly hunts"), each leg one block, the body dips and leans over the carrying leg, 12 frames x 8 = 96 of 96, 1.47 px per frame, stride 17.6 px. Cycle 1.6 s from a human walk by dynamic similarity (the human figures are general knowledge, not a measured plate); the stride is a GUESS.
- Changed to pass, limits not loosened: the deer's similarity stride of 26 units became 21 (the longest tested at which the straight front leg reaches both stance ends and every frame passes); hips 1 px lower, no part-pixel bob (it re-sampled the body); lower legs 2.7 px wide in the walk against 2.2 px in the approved stand (slanted 2 px legs broke into single pixels: 4 of 96 frames over the 32 % limit).
- Weak spots: upper bodies, heads, antlers, pincers, banner, cape and bell do not move; the gold man's stride is short for his size; in the views along the travel line (crab east and west, others north and south) the motion is small; the game's speeds (deer circle about 1.5 m/s, guards 3.0-5.0 m/s) are faster than these walks, so a trot for the deer may be needed later. Move grids (.npy) are not kept (38 MB for the gold man): the sheets and .klad files hold the pixels and the script re-makes them.

## PX33 (30 Nov night): second gold man, the drum bearer (鼓), ONE sample
- NOT approved. tools/gold_men_render.py imports the approved bell bearer (gold_render.py, not edited); a man is data: the approved parts he drops and the parts he adds. out/px33 (gold_drum_8dir_1x.png, goldman-bell-vs-drum-r1-2x.png, gold_drum.klad, check.txt).
- Drum bearer: clean-shaven, round lacquer helmet with gold brow band, cheek flaps and spike; square chest plate with a coal pin; a great lacquer drum with gold bands and a bronze head on the left fist; a long gold-headed mallet leaning past the right shoulder. Body, armour, tones as approved.
- Checks 8 of 9. FAIL: outline against the bell bearer differs 9 % in the south view (east 17 %; limit 15 %, the guard types' limit). Cause: the same approved body fills most of the outline. Owner's call: accept the shared body with a new head, motif and load per man (as he accepted related bodies for the champions, 30 Nov 11:4x) or ask for different builds. klad 1 of 1.
- The other ten are not drawn until this sample is judged.

## PX34 (30 Nov 21:13 onward): the other eleven gold men
- Owner 30 Nov 21:13: "Gold men: accept the shared body with a new head, chest motif and load per man". The drum bearer and the move loops (PX32) were not named in that message: still not approved.
- Round 1 of all eleven, NOT approved. tools/gold_men_render.py (imports the approved bell bearer's gold_render.py, not edited). A man is one row of the MEN table: a head, a motif, a load, each its own small function. out/px34: gold_<name>_8dir_1x.png and .klad for each, twelve-gold-men-south / east / north-r1-2x.png (the approved bell bearer first), check.txt, klad-check.txt. Run: python3 -I tools/gold_men_render.py out/px34 all (about 5 min for 88 views; run detached and wait in the same reply).
- The twelve (own designs; the bearers of a court's ritual, music, law and arms):
  1. 钟 bell (APPROVED 17:07): crown board and square beard, round mirror, bell and striking beam.
  2. 鼓 drum: spiked lacquer helmet, square plate, hung drum and long mallet.
  3. 磬 stone chime: hair knot with a silver pin and drooping moustache, crescent, hung chime stone and hammer.
  4. 钺 great axe: horned bronze helmet with nasal bar and jaw guard, beast face, axe and a shackle ring.
  5. 鼎 cauldron: shaved head with a back bun, fire-red brow band and round beard, ring, hung tripod with coals and a ladle.
  6. 灯 lamp: tall lacquer hat, flame, hung fire lamp and a hooked staff.
  7. 剑 sword: helmet with a gold comb, diamond, great sword point-down and a round shield.
  8. 节 envoy: winged official's cap (keeps the moustache), three bars, staff with three red yak tails and a tiger tally.
  9. 镜 mirror: lacquer hood with a brow jewel, sun, a great silver mirror held up.
  10. 戟 halberd: helmet with a fire-red plume, three studs, halberd and a buckler.
  11. 升 measure: round cap with a gold knob (keeps beard and moustache), cross, the standard measure and a weight on a chain.
  12. 锁 chain: lacquer helmet and lower-face mask, linked rings, a chain over the shoulder and a great hook.
- Check changed on purpose by the owner's 21:13 decision: the guard types' "15 % of the outline differs" does not apply to the gold men (PX33 failed it at 9 %). Their rule (CONFIG PIXEL_DIFF_MIN): no two men share a head, a motif or a load, and every pair (the bell bearer included) differs in at least 12 % of its pixels in the south and the east view. The 12 % is my pick, below the smallest measured pair (lamp and envoy, 17 %); it would catch a recolour-free copy with one small change.
- Checks 92 of 92: 88 views pass the approved gold man's sheet checks (ground row, frame edge, outline, height 172-198 px, single pixels), 3 data checks (11 heads, 11 motifs, 11 loads all different), 66 of 66 pairs on pixels. klad 11 of 11.
- Changed to pass, limits not loosened: the cauldron bearer got a back bun, the mirror bearer a taller hood, the chain bearer a helmet knob (their north views stood 169-170 px against the 172 px minimum once the crown board was gone).
- Weak spots: from the side the men differ mostly by the head, because the left-hand loads sit behind the body; the mirror bearer's hood is a plain dark ball from the back; several loads are small beside the 5 m body (chime, hook, tally, weight); the motifs are 8-10 px and read as dots at 1x; only the awake look is drawn (asleep = the same sheets through the patina ramps, not rendered); no move loops for the eleven (the stomp in move_loops.py moves leg parts by name and would apply, not run).

## PX35 (30 Nov 21:36 onward): the eleven approved; their asleep sheets and move loops
- Owner 30 Nov 21:36: the PX34 "not done" list with "approved". Read as: the eleven gold men are APPROVED (sources: tools/gold_men_render.py, grids in out/px34; never replaced without telling him) and the open items are a go. The PX32 loops were not named: assumed still waiting.
- NOT approved. Rendered on GitHub runners (branch ci-art-px35, run 46431077080), copied into out/px35.
- Asleep: the same eleven models through the approved statue's patina ramps (gold_render LOOKS 'asleep'), nothing else changed. Run: python3 -I tools/gold_men_render.py out/px35 all all asleep; line-up: ... out/px35 lineup asleep r1. Files gold_<name>_asleep_8dir_1x.png, .klad, _grid.npy; twelve-gold-men-asleep-south / east / north-r1-2x.png. Checks 92 of 92 (88 views on the approved sheet checks, 3 data checks, 66 of 66 pairs on pixels against the approved asleep bell bearer; closest pair lamp and envoy at 17 %). klad 11 of 11.
- Move loops: the bell bearer's PX32 stomp (same legs, 12 frames x 8 directions, 133 ms preview, 1.47 px per frame, stride 17.6 px) with each man's head, motif and load riding on the body. Run: python3 -I tools/move_loops.py out/px35 gold_<name>. out/px35/gold_<name>/: gold_<name>_move_8dir_1x.png, two GIFs, .klad, check.txt, klad-check.txt. Each of the eleven: 96 of 96 frames pass the approved sheet's checks, gait PASS = MOVE CHECKS 2 of 2; klad 1 of 1. Nothing was changed to pass.
- Weak spots: asleep, the fire-red marks (brow band, plume, yak tails, coals, lamp body, flame motif) turn lacquer-dark as the approved ramps say, so the lamp, envoy and halberd men lose their accent and several motifs read weaker than awake; the loads do not swing or plant: staffs, the sword point and the hung loads move with the body's sway and dip instead of staying on the floor or lagging behind; upper bodies and heads do not move (as PX32); the stride and the cycle keep PX32's guesses; side views differ mostly by the head (as PX34).
