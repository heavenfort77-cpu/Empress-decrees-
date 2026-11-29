# NEXT SESSION: read this first (handover 29 Nov 2026 ~21:xx Brunei, lead session 5)

READ FIRST: docs/OWNER-STANDARDS.md, docs/STANDARDS-GATE.md, CLAUDE.md, HANDOFF.md (first bullets = PX11, PX10, PX9). Unsure of a standard = ASK the owner.
Owner works from a phone. Short factual reports. Builds = an HTML FILE he opens in CHROME. One worker at a time.

## Branch and state
- px-19, code 69f4381 (PX3-PX11), docs commit after it. NOT merged into int-17c or batches-3-5.
- Build: empress-decrees-69f4381.html (tools/single.mjs from batches-3-5, `npm i esbuild` beside it).
- Proof on 69f4381: suite 46268703377 323/327 (42, 1705, 1738, 1739 only); mutations 46269378848 4/4; exact file 46269457787 0 FAIL; real GPU 46270445403 30/30 (first run 46269455090 28/30: one 149 ms frame + a slow slot, see HANDOFF PX11).

## OWNER DECISIONS 29 Nov (do NOT ask again)
- 11:25 pixel sample approved, hero DG; 13:01 Burning Palace only, DG not a suit; 13:1x DG kit + skill pick.
- 14:57 Qin Court Pixel room textures approved (PX3), champions target DG (PX4), DG balance skill = 图穷匕见 Map Dagger (PX6).
- 18:09 DG v4 sprite into the game (now the FALLBACK only).
- 19:14 option A: everything 3D in the pixel view (pixel floors/walls stay); DG as a 3D model like the champions.
- 20:03 3D DG weak spots to fix (face, scroll, facing in the shots) = PX10. 21:04 "yes": the 3D model is the in-game DG (PX11, CONFIG.DG_KIT.model '3d').

## What PX9-PX11 are
- DG model: art/tools/suit_blender.py suit 'dg' (CONFIG DG_HEAD, DG_EYE, DG_SCROLL, DG_SCROLL_DIR) -> assets/models/suits/dg.glb; sheet assets/tex/dg_sheet.png (PNG only).
- Eyes/brows/nose in material sDGFace, drawn without the 2 px outline hull (src/chars.js CHR.outline.skip): the hull had merged them into a dark bar.
- If dg.glb fails, only DG drops to the sprite (CHRS.dgFail; checks 1901-1904 run that fallback with the model blocked; 1964 also blocks the sheet -> inline copy).
- reset() hides the suit rigs and DG's rig; a shown rig picks its LOD afresh (check 406).

## Known weak spots (owner has seen these)
- Start garden: the light is behind DG, his face is in shade.
- Sprite-era work superseded by option A: PX5 sprite frames (run/attack/hit/death), the cocolito sprite references, the run-cycle WIP (art/px/dg-v4/run-wip). Kept as files, not in use.

## Next (only when the owner says go)
1. Art follow-ups listed for option A (owner has not picked): props at 24 texels/m, garden boxes and textures, effects and UI pixel fonts.
2. Watch the intermittent > 100 ms palace_heavy frame (HANDOFF open item; seen again in 46269455090 as a 132 ms logic frame, profile top palCamView/stepGuards; not in the rerun 46270445403).
3. Open: 阴阳甲 R and 道甲 R in DG's hands use the charge meter only; DG loses 1v1 to 儒 and 阴阳 even with the Map Dagger; no real-phone run yet.
4. Skill cards pixel-vfx / game-pixel-art were shown; saving them is the owner's action.

## Session setup (disk is wiped between sessions)
- add_repo heavenfort77-cpu/Empress-decrees- push; clone --depth 1 --no-single-branch; worktree for px-19; pre-push hook from batches-3-5 tools/pre-push.
- CI: tools/ci_git.sh <label> <job.json> <worktree> (needs /home/claude/ci-wt worktree of origin/ci-run and the script in /home/claude/citools). Jobs: {"mode":"shard","shards":6} suite; {"mode":"mut","muts":[{name,want,a,b}]} (index.html only); {"mode":"cmd","cmd":"node tests/probe-dg-duel.mjs 3 45"}. The lock serialises jobs; do not edit or build from the tree until a queued job has pushed (tar fails "file changed as we read it").
- Perf: worktree of origin/ci-perf-int, copy the tree in (git archive HEAD ... | tar -x), index_base.html = previous build's index, push (macOS run), read out/perf-int/<run>/gates.txt and count FAIL lines.
- Exact file: worktree of origin/ci-run-standalone, probe-standalone/game.html = the single file, ci/job.json cmd art.mjs (+ shots.mjs: hall/court/corridor screenshots as IMG base64 lines; facing set with setFace), commit message must start "ci job".
- Blender: python3 -m venv bpyenv && bpyenv/bin/pip install bpy==5.3.0; `bpyenv/bin/python art/tools/suit_blender.py -- OUTDIR dg` (17 gates); art/tools/dg_render.py for a camera render.
- Run status without auth: curl https://api.github.com/repos/heavenfort77-cpu/Empress-decrees-/actions/runs?branch=<branch>&per_page=1
