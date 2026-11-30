# NEXT SESSION: read this first (handover 30 Nov 2026 11:4x Brunei, after PX25)

READ FIRST: docs/OWNER-STANDARDS.md, docs/STANDARDS-GATE.md, CLAUDE.md, HANDOFF.md (first bullets: 30 Nov art reset, PX11, PX10, PX9), then art/px/qin-chibi/STUDY.md. Unsure of a standard = ASK the owner.
Owner works from a phone. Short factual reports. Builds = an HTML FILE he opens in CHROME. One worker at a time.
RULE (30 Nov, after two wrong "N of N" commits, ba98457 and d3e861d): never chain a commit after a check run. Run the check, READ its PASS/FAIL count, then write the commit message and the notes from that output. Art scripts exit non-zero on any FAIL: gate the commit on the exit code (check && commit).

## State
- Branch px-19. Game code: 69f4381 (PX3-PX11, DG 3D default; suite 46268703377 323/327, mutations 46269378848 4/4, exact file 46269457787 0 FAIL, real GPU 46270445403 30/30). Build empress-decrees-69f4381.html. No game code changed on 30 Nov.
- Art reset 30 Nov: everything becomes pixel art in the PixelLab style; designs unchanged. Files in art/px/qin-chibi/ (STUDY.md has the PX12-PX13 section).
- PX12 pushed as 6716490, PX13 as 0543b89. PX14 (image generator test) pushed after it; generator branch ci-comfy-px (3890180).

## OWNER DECISIONS 30 Nov (do NOT ask again)
- 09:03 art is very bad. 09:11 redo all art as pixel art. 09:15 the design stays the same.
- 09:37 characters from PixelLab (64 px, 8 directions, low top-down, template mannequin; prompts in pixellab/metadata.json).
- 09:54 all other assets in the same style and tone via cocolito + klad.
- 09:58 tone approved. 10:27 HALL ROUND 2 APPROVED.
- 10:27 run animation: keep the code route (upper body static) for all 8 directions.
- 10:27 redraw all other characters with the two PixelLab characters as reference (cocolito + klad); push allowed.
- 10:41 "generate an image generator to assist you": done as PX14 (ComfyUI on CPU runners; verdict off).
- 12:30 the pixel-reuse result "work a lot better". 12:53 "use, reuse and edit for all pixel characters" (export 2: 法甲, 道甲, rhino mech).
- 15:37 the crouched tiger statue may be lower than a character from the front and the back (check exempts those two views; CONFIG CROUCH_FRONT_BACK_EXEMPT in tiger_render.py).
- 15:14 TIGER DEMON = a four-legged mechanical tiger after his picture, built with his research note; same tone as the cast; larger than the characters.
- 14:48 a second mech export (pixellab/export3, 48 px, low top-down) is also a reference for them.
- 14:41 the rhino battle mech in export 2 (pixellab/export2, Idle_3; view "side") is his REFERENCE for the gold statues (十二金人) and the Tiger Demon. No Kaymuse export exists: she is built from 道 + DG.
- 11:4x champions: REUSE HIS SPRITES' PIXELS (recolour 墨甲 and DG bodies per school, new helmets, shoulders, weapons in code; related bodies accepted).
- Earlier days: see HANDOFF (29 Nov list still holds except option A, now undone).

## Waiting for the owner
- PX25 (his 15:37 note: fix the five PX24 weak spots; crouch lower is fine): round 5 of the tiger machine. Walk timing and duty now MEASURED on tigers (Day and Jayne 2007: 0.69 Hz = 1.45 s, duty 0.667; 12 frames, 121 ms, 3 px per frame), hind legs straighter (knee 118/115 deg against the paper's 135/125), standing pose = a planted walk phase with spread paws, head nod and tail sway, face no longer banded dark. out/px25: tiger-machine-r4-top-vs-r5-bottom-4x.png, tiger-walk-east-4x.gif, tiger-walk-8dir-2x.gif, tiger-walk-in-hall-3x.gif. Checks: stills 24 of 24, walk 96 of 96, klad 4 of 4. Not approved. STUDY.md "PX25". PX24 and PX23 below are superseded by it.
- PX24 (his 15:26 note: blocky side-view head, slim legs, no walk): round 4 of the tiger machine: tiger head profile (sloped forehead, rounded muzzle, open hinged jaw, side-set eyes), heavier legs, and an 8-frame walk in 8 directions (lateral-sequence, 3 paws down in every frame, planted paws slide 3 px per frame = body advance). out/px24: tiger-machine-r3-top-vs-r4-bottom-4x.png, tiger-walk-east-4x.gif, tiger-walk-8dir-2x.gif, tiger-walk-in-hall-3x.gif. Checks: stills 22 of 24 (the same two crouch views as PX23), walk 64 of 64, klad 4 of 4. 130 ms per frame is a GUESS (no big-cat timing reference). Known weak spots: hind pair crowded in the standing side view, hind knees stay bent in the walk, upper body/tail/crossbow do not move. Not approved. STUDY.md "PX24".
- PX23 (his 15:21 note: hind legs, crossbow, crouching statue): round 3 of the tiger machine: cat-shaped hind legs in a stride, a crossbow with tiller, recurved bow, string and bolts, and a crouch pose for the asleep statue (out/px23/tiger-machine-r2-vs-r3-4x.png, tiger-machine-asleep-crouch-8dir-r3-3x.png, tiger-machine-awake-8dir-r3-3x.png). 22 of 24 checks: the crouched statue's front and back views (54 x 62, 54 x 71 px) fail "larger than a 64 px character"; his call whether the tiger grows (frame above 128 px) or the crouch is accepted as lower. Not approved. STUDY.md "PX23".
- PX22 (his 15:14 brief: mechanical-tiger picture + Qin research note + cutaway, cocolito and movement skills; same tone, larger than the characters): Tiger Demon as a four-legged bronze machine, 128 px frame, 8 directions, awake and asleep (tools/tiger_render.py; out/px22/tiger-machine-awake-8dir-3x.png, tiger-machine-vs-cast-3x.png, tiger-machine-in-hall-3x.png). 16 of 16 checks. Not approved. Assumed: crossbow instead of the picture's guns (research note: no gunpowder), stockier chibi build. Weak spots and the movement gap (no big-cat timing reference; legs not posable yet) in STUDY.md "PX22". The two-legged PX21 tiger is superseded; the PX21 gold statue still waits for his three answers.
- PX21 round 1 (out/px21/tiger-demon-r1-3x.png, gold-statue-r1-4x.png, tiger-statue-in-hall-3x.png): Tiger Demon awake (brass-gold, striped) and asleep (verdigris) from the 64 px rhino mech, gold statue from the 48 px mech (export 3, 14:48), by tools/mech_kit.py. 3 of 3 checks. Not approved. His calls: does the tiger keep the shield and cannon; statue size (1x is shorter than a champion, 2x has double-size pixels); statue head (still the rhino). Weak spots in STUDY.md "PX21".
- PX20 (his 14:40 note, "a cave in their head"): 儒, 杂, 纵横 got a full skull dome where the topknot was cut, and the centred caps no longer lose columns (out/px17/heads-vs-dao-5x.png; STUDY.md "PX20"). 7 of 7 checks. His look.
- PX19 (his 14:10 note): 儒 got a moustache and chin beard, 杂 amber eyes and lifted brows, 纵横 a thin moustache, slanted brows and brown hair (edit_face in champ_kit2.py; out/px17/faces-ru-za-zh-7x.png). 7 of 7 checks. At 1x 杂's and 纵横's changes are subtle: his look.
- PX17 cast round 1 (out/px17/cast-lineup-south-4x.png, cast-8dir-3x.png, cast-in-hall-3x.png): 儒, 阴阳, 杂, 名, 纵横, 农 and Kaymuse built by tools/champ_kit2.py from his four PixelLab sprites (DG, 墨, 法, 道; 12:53 "use, reuse and edit for all pixel characters"). Checks PASS 7 of 7. Heads fixed in PX18 after his 13:01 note (off position, detached, missing): see STUDY.md "PX18"; sheet out/px17/cast-8dir-3x.png. Not approved; weak spots in STUDY.md "PX17" and "PX18". His real 法甲 and 道甲 are used as generated.
- DG robe: two steps lighter is ASSUMED (CONFIG ROBE_STEPS in dg_move8.py; 0 undoes it).
- Door round 1 (out/px12/qin-chibi-door-sample-r1-3x.png): not approved.
- DG 8-direction run and idle (out/px13/dg_8dir_run_3x.gif, dg_8dir_idle_3x.gif): his look.

## Next (after his answers)
1. In-game batch: approved hall floor and wall at the characters' pixel size (1 m = 36 x 24 buffer px; the approved 24 texel/m Qin Court Pixel floors get replaced: tell him), DG's 8-direction sheet through the existing sprite path (CONFIG.DG_KIT.model 'sprite'; 12 columns x 8 rows, 64 px cells, run 66 ms, idle 250 ms), the door, in-game screenshot. Checks that change on purpose: 1966 and the DG 3D lines (PX11) back to the sprite.
2. Fix the PX17 weak spots he names; Tiger Demon and the gold statues (十二金人) with the rhino mech as the reference (one sample each, then approval; the mech is drawn in view "side", the cast in low top-down); guard, cubs and buff creatures after; then 墨甲 run through the same leg method (cad 4.0, lean 0.22) and attack, hit, death frames.
3. 墨甲 cleanup (colours ~28, plate rows with rivets, mask slits) and DG fixes (scroll hand, dagger tip).
4. More palace pieces, one sample each: 石狮, 门海 vat, 水银 channel, 铜壶滴漏, 华表, 十二金人. The owner's research doc (docs/research/Qin-palace-medieval-tech-fusion.md): these props are inventions in Qin bronze, lacquer and earth; cinnabar is never the hazard colour.
5. Prompts for Kaymuse, the 皇家 guard, cubs, Tiger Demon.
6. Open from before: intermittent > 100 ms palace_heavy frame; DG loses 1v1 to 儒 and 阴阳; no real-phone run.

## Session setup (disk is wiped between sessions)
- add_repo heavenfort77-cpu/Empress-decrees- push (worked 30 Nov 10:28 after the owner said "push"); clone --depth 1 --no-single-branch; checkout px-19; push with -c push.negotiate=true; pre-push hook from batches-3-5 tools/pre-push.
- klad: git clone --depth 1 https://github.com/klad-app/klad kladsrc; CARGO_TARGET_DIR=target/linux setsid nohup cargo build --release -p klad-cli (15 min measured, detached); binary kladsrc/target/linux/release/klad (main has --pixel; used for every grid here).
- CI: tools/ci_git.sh <label> <job.json> <worktree> (ci-wt worktree of origin/ci-run, script in /home/claude/citools). Suite {"mode":"shard","shards":6}; mutations {"mode":"mut","muts":[...]} (index.html only). Do not edit or build from the tree until a queued job has pushed.
- Perf: worktree of origin/ci-perf-int, git archive HEAD ... | tar -x into it, push, read out/perf-int/<run>/gates.txt, count FAIL lines.
- Exact file: worktree of origin/ci-run-standalone, probe-standalone/game.html = single file, commit message starts "ci job".
- Blender: python3 -m venv bpyenv && bpyenv/bin/pip install bpy==5.3.0.
