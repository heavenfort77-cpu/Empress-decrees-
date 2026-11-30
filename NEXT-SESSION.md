# NEXT SESSION: read this first (handover 30 Nov 2026 10:0x Brunei)

READ FIRST: docs/OWNER-STANDARDS.md, docs/STANDARDS-GATE.md, CLAUDE.md, HANDOFF.md (first bullets: 30 Nov art reset, PX11, PX10, PX9), then art/px/qin-chibi/STUDY.md. Unsure of a standard = ASK the owner.
Owner works from a phone. Short factual reports. Builds = an HTML FILE he opens in CHROME. One worker at a time.

## State
- Branch px-19. Game code: 69f4381 (PX3-PX11, DG 3D default; suite 46268703377 323/327, mutations 46269378848 4/4, exact file 46269457787 0 FAIL, real GPU 46270445403 30/30). Build empress-decrees-69f4381.html. No game code changed on 30 Nov.
- Art reset 30 Nov: everything becomes pixel art in the PixelLab style; designs unchanged. Files in art/px/qin-chibi/ (study, generator, klad file, PixelLab exports with prompts, samples).

## OWNER DECISIONS 30 Nov (do NOT ask again)
- 09:03 art is very bad. 09:11 redo all art as pixel art. 09:15 the design stays the same.
- 09:37 characters from PixelLab (64 px, 8 directions, low top-down, template mannequin; prompts in pixellab/metadata.json).
- 09:54 all other assets in the same style and tone via cocolito + klad.
- 09:58 tone approved; weak spots fixed in round 2 (not yet approved).
- Earlier days: see the previous NEXT-SESSION decisions in HANDOFF (29 Nov list still holds except option A, now undone).

## Waiting for the owner
- DG robe: as generated / 1 step darker (fails his 1.5:1 goal) / 2 steps lighter (recommended, passes). Image: art/px/qin-chibi/out/dg-robe-options-4x.png.
- Approval of hall round 2 (out/qin-chibi-hall-sample-r2-3x.png).

## Next (after his pick)
1. In-game batch: hall floor and wall textures at the characters' pixel size (1 m = 36 x 24 buffer px; the approved 24 texel/m Qin Court Pixel floors get replaced: tell him), DG's PixelLab sprite in 8 directions through the existing sprite path (CONFIG.DG_KIT.model 'sprite'), in-game screenshot. Checks that change on purpose: 1966 and the DG 3D lines (PX11) back to the sprite.
2. 墨甲 cleanup (colours ~28, plate rows with rivets, mask slits) and DG fixes (scroll hand, dagger tip).
3. Movement: Briar Prince method + school RUN values (STUDY.md "Open"); owner's kits (rain-silhouette-kit, character01, Dawnfront) must be attached again: they are not in the repo.
4. PixelLab prompts for the other 8 champions, Kaymuse, minions, Tiger Demon (same settings and prompt tail).
5. Open from before: intermittent > 100 ms palace_heavy frame; DG loses 1v1 to 儒 and 阴阳; no real-phone run.

## Session setup (disk is wiped between sessions)
- add_repo heavenfort77-cpu/Empress-decrees- push; clone --depth 1 --no-single-branch; worktree for px-19; pre-push hook from batches-3-5 tools/pre-push.
- klad: git clone --depth 1 https://github.com/klad-app/klad; CARGO_TARGET_DIR=target/linux setsid nohup cargo build --release -p klad-cli (about 12 min, detached); hall_mock.py CONFIG KLAD path.
- CI: tools/ci_git.sh <label> <job.json> <worktree> (ci-wt worktree of origin/ci-run, script in /home/claude/citools). Suite {"mode":"shard","shards":6}; mutations {"mode":"mut","muts":[...]} (index.html only). Do not edit or build from the tree until a queued job has pushed.
- Perf: worktree of origin/ci-perf-int, git archive HEAD ... | tar -x into it, push, read out/perf-int/<run>/gates.txt, count FAIL lines.
- Exact file: worktree of origin/ci-run-standalone, probe-standalone/game.html = single file, commit message starts "ci job".
- Blender: python3 -m venv bpyenv && bpyenv/bin/pip install bpy==5.3.0.
