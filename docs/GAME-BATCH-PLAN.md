# Game batch plan (1 Dec 2026 13:3x, owner 13:09 "do it all")

STATUS 1 Dec 16:5x: GB1-GB5 DONE in bc68c4c (suite 46604054562 340/344, baseline fails only). GB6, GB7 NOT started. GB8 partial: exact-file and real-GPU runs on bc68c4c (HANDOFF top bullet).

Goal: the approved pixel art plays in the game: DG's calligraphy kit and the five cards, the cast and enemies as pixel sprites, attacks, glyph flash, hit effects with hit-stop, the locked story lines, the approved hall floor and wall, the ink shader. Delivered as one HTML file for his phone and Chrome, with the suite and mutations on CI, the exact-file probe and a real-GPU run.
Sources: audits of 1 Dec 13:2x (character touch points: src/chars.js, index.html chrSpawn 8157, chrFrame 8238, drawGuards 7350; DG kit, pick, HUD, TEXT: index.html 834-869, 2194-2307, 7635-7690, 1043-1168).

## Readiness (before the large job)
No duplicate 20/20 (DG's sprite path dgFetch/dgBuild/dgPlace exists and is generalised, not copied); fits the architecture 15/20 (a new module src/pxs.js beside src/chars.js; the 3D rigs stay behind a switch as the fallback); docs checked 18/20; reference 16/20 (DG's sprite shader with depth bias; src/fx instanced card atlases = one draw per atlas); root cause n/a 20/20. Score 89.

## Architecture: PXS, the pixel sprite layer (src/pxs.js)
- One InstancedMesh of quads per atlas (one draw call per atlas). Per instance: world anchor (feet), cell index, flip, tint (0 none, 1 white flash, 2 gold tint) and amount. The vertex shader projects the anchor, snaps it to whole buffer pixels and lays the cell at its own size in buffer pixels (one sheet pixel = one buffer pixel at every distance, as DG today), with DG's depth bias. alphaTest 0.5, no blending, NearestFilter, no mipmaps.
- Atlases 1024 x 1024 max, packed by cell (64 px cells: 256 per atlas; a champion = 8 directions x (idle 4 + run 8 + attack frames + hit 2 + death 4) = up to 184 cells). Giants and the tiger get their own cell size.
- Direction: 8-way from the unit's facing relative to the camera yaw. Frame: per-unit state (idle, run, attack, hit, death) with frame times from each sheet's JSON; run frames follow distance travelled (rule from PX32), not the clock.
- Pools: fixed instance slots per atlas, made under the loading card; hidden = slot dropped from the instance count; no allocation per frame (static check).
- CONFIG.PXS: on (switch), per kind on/off (dg, cast, guards, giants, tiger, cubs, neutrals, kaymuse), cell sizes, depth bias. A kind switched to sprites skips its rig in chrSpawn; chrFrame and drawGuards call pxsPut instead.
- Draw cost forecast (GUESS until measured): about 40 atlases at most against today's rig estimate of 300-400 calls (docs/INTEGRATION.md forecast).

## Batches (one scope each; suite + mutations on CI per batch; the perf gate before the next)
- GB1 PXS layer + DG: DG's 8-direction idle 4 + run 8 sheet (out/px13/dg_8dir_idle4_run8_1x.png) through PXS; CONFIG.DG_KIT.model 'sprite' again (the 30 Nov art reset replaces the 29 Nov 3D DG: told to the owner). Checks that change on purpose: 1729 (rig count), 1966 (DG rig clips), 1901-1904 (sheet size, 8 directions instead of a mirror), 306/907 ("other" draws: a pxsTick counter joins crowd/rigs/fx), 406.
- GB2 Cast: nine champions + Kaymuse as PXS sprites (needs the art worker's idle 4 + run 8 sheets, PX52), attack sheets (PX43 法甲, PX48 the eight others), projectiles as pooled PXS instances, hit 2 / death 4 (art to come; until then the hit frame = tint only, death = the PX32-style fall is NOT invented: the 3D death clip stays switched for the cast until the frames exist).
- GB3 DG's kit (docs/DG-KIT.md PX46): attack writes 掠 啄 磔 in turn (PX45 stroke maps + shaders/ink_stroke.frag as pooled stroke quads); skill E = Map Dagger written as 勒 (PX47 map along the lunge); NEW ult R 不复还 = 永 in eight strokes with 壮士一去兮不复还, charged by the existing meter (CONFIG.ULT, onMeter: DG already charges); its damage and charge set by tests/probe-dg-duel.mjs on CI (DG with 0 cards wins about half), not guessed. Remove the empty Q/W slots and the skill pick; add the five cards (长锋, 重墨, 疾书, 飞白, 余墨; +12 %, 3 each; cards 1-2 fixed, card 3 rotates) in the existing #dgPick overlay (pause, keys 1-3, 44 px). Changes on purpose: 1952, 1954, 1955, 1956 (R-card part), 1958, 1959, 1963 (name), probe-dg-duel lines 37 and 45.
- GB4 Hits: glyph flash at the impact (PX49/PX50 impact mode, nine suits only), flat hit spark per attack (PX51 sheets), white 17 ms then gold tint 33 ms (PXS tint), hit-stop by weight (out/px51/*_hit.json, out/px50/hit_fx_fa.json) as a pause of the fixed logic step, never a wall-clock wait. Pooled; first use warmed under the card.
- GB5 Story lines (docs/STORY-LINES.md, locked): every line a TEXT key; a dialogue overlay that pauses like #dgPick (dt 0), one line per tap/click/key, skippable (Esc or a Skip button, 44 px); entry (2 lines) at the run start, the hall exchange (order, plea, answer) on the hall lock before the fight, the throne (3 lines) on reaching the core, her closing line kept on the win screen. Check 502 (banner queue) protected: the overlay holds the queue, drops nothing.
- GB6 Enemies: guards (five types, crowd -> PXS), the twelve gold men (asleep/awake), the Tiger Demon (walk 12 frames, approved), crab, deer. Their move loops PX32/PX35 and attack sheets PX36-PX41 are made but NOT approved: they go in behind CONFIG.PXS.loops / attacks switches set ON so he can judge them in play, and are named as unapproved in the report (owner 13:09 "do it all"). Changes on purpose: 1005 (giant states), budget checks re-baselined only by measurement.
- GB7 Hall floor and wall at the characters' pixel size (approved hall round 2; 1 m = 36 x 24 buffer px): replaces the approved 24 texel/m Qin Court Pixel floors (told to the owner). The door (PX12) is not approved and stays out.
- GB8 Release: full suite on the final commit (one run), mutations, exact-file probe (desktop + phone), real-GPU run on the heaviest scene (default tier medium), the HTML build file, three screenshots from the exact build.

## Premortem (what could go wrong, and the check that catches it)
- Sprites cut by walls behind them or drawn through walls in front: depth bias from DG's sprite; check: a unit beside and behind a wall in the hall, pixel read of the sprite's head.
- Draw count grows with units (one Sprite per unit): instancing per atlas; check: calls flat from 1 to all units on screen.
- Per-frame allocation in pxsPut: static check over the PERFRAME block.
- Context lost and restored: atlases re-uploaded in chrRewarm; check: lose/restore then a sprite pixel read.
- Tier change mid-game, resize and orientation: sprite size follows PXV.h; check 1902-style exact size after resize.
- New run in the same page: every slot reset (state, frame, tint, hit-stop) in chrResetShown; check: N runs, then slot states.
- Hit-stop freezing the game or the music: pauses the logic step only, capped (CONFIG), never while a menu is open; check: game time advances by exactly the step after a hit-stop.
- Dialogue overlay blocking the burning or the banner queue: the overlay pauses step() like #dgPick; check 502 plus a new check that the queue is intact after the overlay.
- The ult balance: numbers from the duel probe on CI; bot sweep at several skill levels after GB3.
- A missing atlas file: retry, then the 3D rig for that kind (switch per kind), never a blank unit; check per kind with the file blocked.
- Saves from the previous release: settings only (no run saves); check unchanged.
