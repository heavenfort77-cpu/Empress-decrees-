# NEXT SESSION: read this first (handover 30 Nov 2026 11:4x Brunei, after PX16)

READ FIRST: docs/OWNER-STANDARDS.md, docs/STANDARDS-GATE.md, CLAUDE.md, HANDOFF.md (first bullets: 30 Nov art reset, PX11, PX10, PX9), then art/px/qin-chibi/STUDY.md. Unsure of a standard = ASK the owner.
Owner works from a phone. Short factual reports. Builds = an HTML FILE he opens in CHROME. One worker at a time.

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
- 11:4x champions: REUSE HIS SPRITES' PIXELS (recolour 墨甲 and DG bodies per school, new helmets, shoulders, weapons in code; related bodies accepted).
- Earlier days: see HANDOFF (29 Nov list still holds except option A, now undone).

## Waiting for the owner
- 12:30 he said the pixel-reuse 法甲 "work a lot better"; 12:32 he asked for prompts for 2 more suits and Kaymuse so more sprites can be reused: art/px/qin-chibi/pixellab/PROMPTS-3-more-bases.md (法甲, 道甲, Kaymuse). Waiting for his three PixelLab exports; then rebuild 法甲 from his real one and derive the rest (slim armoured from 法, robed from 道, broad from 墨).
- 法甲 kit round 1 (out/px16/fa-kit-vs-anchor-r1.png): built from his own 墨甲 and DG pixels by tools/champ_kit.py (owner picked this route 30 Nov 11:4x; PX13 code model and PX14 image generator were both off, see STUDY.md). In range on colours, single pixels and run length; weak spots in STUDY.md "PX15-PX16" (helmet reads as hair, DG's face, 墨甲's shoulders, no apron). Needs his approval or notes before the other seven are made the same way (one SCHOOLS entry each: ramps, slim columns, crest, weapon; robed 道 and 阴阳 should take the DG body instead).
- DG robe: two steps lighter is ASSUMED (CONFIG ROBE_STEPS in dg_move8.py; 0 undoes it).
- Door round 1 (out/px12/qin-chibi-door-sample-r1-3x.png): not approved.
- DG 8-direction run and idle (out/px13/dg_8dir_run_3x.gif, dg_8dir_idle_3x.gif): his look.

## Next (after his answers)
1. In-game batch: approved hall floor and wall at the characters' pixel size (1 m = 36 x 24 buffer px; the approved 24 texel/m Qin Court Pixel floors get replaced: tell him), DG's 8-direction sheet through the existing sprite path (CONFIG.DG_KIT.model 'sprite'; 12 columns x 8 rows, 64 px cells, run 66 ms, idle 250 ms), the door, in-game screenshot. Checks that change on purpose: 1966 and the DG 3D lines (PX11) back to the sprite.
2. The other seven champions with champ_kit.py after 法甲 is approved; then 墨甲 run through the same leg method (cad 4.0, lean 0.22) and attack, hit, death frames.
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
