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
