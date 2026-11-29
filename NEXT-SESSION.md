# NEXT SESSION: read this first (handover 29 Nov 2026 14:5x Brunei, lead session 4)

READ FIRST: docs/OWNER-STANDARDS.md, docs/STANDARDS-GATE.md, CLAUDE.md, HANDOFF.md (first bullet = batch PX2, then PX1). Unsure of a standard = ASK the owner.
Owner works from a phone. Short factual reports. Builds = an HTML FILE he opens in CHROME. Usage is tight: one worker at a time, no art rounds without his go, no repeat questions.

## Branch and state
- Work branch: px-19 (from int-17c 115bc48), head = the commit carrying this file. NOT merged into int-17c or batches-3-5.
- Last build sent: empress-decrees-7a7a240.html (tools/single.mjs on batches-3-5; `npm i esbuild` beside it; `node single.mjs <worktree> <pushed commit> out.html`).

## OWNER DECISIONS 29 Nov (do NOT ask again)
- 11:25 pixel sample APPROVED; hero name DG, look stays (grey-blue robe, red sash, white mourning scarf, map scroll with dagger tip).
- 11:27 3D rooms + 2D pixel characters (whole view drawn at low resolution); go for the batches.
- 13:01 the menu shows only the Burning Palace; DG is not one of the nine suits. Art style via cocolito: Qin is the theme, the other kits only supplement.
- 13:1x DG starts with a basic attack + dash; each champion he beats gives one skill chosen in a menu; all nine champions stay (docs/DG-KIT.md).

## Done
- PX1 (7e05f4b): CONFIG.PIXEL low-res view (buffer = window / k, k = round(h/360), no AA) + DG sprite (assets/px/dg_idle.png, source art/px/dg.klad). Suite 46224327301 305/309; mutations 6/6; real-GPU 46221731845 30/30; exact file 46225804253 0 FAIL.
- PX2 (e5dc914, 041a11e, 81a7328; tests db8f832; handoff 7a7a240): one-mode menu, DG's own run (dagger 1.8 m / 0.45 s / 7, Space dash 4 m / 4 s, empty Q/W/R, HUD "DG"), 9 champions in their halls, skill-pick menu on a champion kill with DG credit (8 s), core opens when all nine are down; start room garden_se. Verified by the lead from ci-out: suite 46230914875 315/319 (failing 42, 1705, 1738, 1739 = baseline); mutations 46230133811 10/10; real-GPU 46230903058 30/30; exact file 46231639252 0 FAIL.
- Baseline failures: 42 = allowed balance item; 1705, 1738, 1739 pre-existing since session 3 (also fail with PIXEL.on=false, control run 46221693803). 406 failed once in that control only (flake to watch).

## Waiting for the owner
- Art style "Qin Court Pixel" round 2 = PROPOSAL, sent 13:07 (art/px/style-qin-court/: qin_court_px.py, Qin-Court-Pixel-Study.md, lineup, scene, checks; Project copy claude/Qin-Court-Pixel-Study.md). 墨甲 champion 48x58 h56, 23 colours, iso 6.1%; textures at 24 texels/m; rule: floors light enough that the ink outline holds 3:1. Nothing goes into the game before his verdict.

## Next (in order, one batch each)
1. After the style verdict, batch 2: hall textures from the approved values onto the 3D rooms (24 texels/m, NearestFilter); drop DG's duplicate shadow (DG.shadow doubles the game's playerBlob).
2. Champions target DG (they still run the royale brain and fight each other).
3. DG frames and facings (run, attack, hit, death); champions as pixel sprites one at a time, one sample each.
- Open from PX2: 阴阳甲 R and 道甲 R in DG's hands run on the charge meter only; DG invisible if his sheet fails to load; DG balance vs nine kits; no real-phone run yet.

## Session setup (disk is wiped between sessions)
- add_repo heavenfort77-cpu/Empress-decrees- push (first try was refused by the permission classifier; a retry after the owner's go worked). Clone GIT_LFS_SKIP_SMUDGE=1 --depth 1 --no-single-branch; worktree for px-19. Pre-push hook: cp tools/pre-push (batches-3-5) to .git/hooks/pre-push.
- gh CLI token failed all session: CI through tools/ci_git.sh on px-19 (git-only copy of ci/ci_mut.sh: pushes the tree to ci-run, polls ci-out with git). Needs worktree /home/claude/ci-wt of origin/ci-run and /home/claude/citools/. Never run two at once (shared git dir); poll ci-out from a separate shallow clone.
- Run status without auth: curl https://api.github.com/repos/heavenfort77-cpu/Empress-decrees-/actions/runs?branch=<branch>&per_page=1
- ci-run-standalone (exact-file probe, probe-standalone/art.mjs follows the real DG flow): commit message must start "ci job" or the workflow is skipped.
- ci-perf-int (real-GPU, macOS): index_base.html = the previous build's index; ci_probe/scenes.txt picks the runs; read out/perf-int/<run>/gates.txt (count FAIL lines).
- klad 1.0.2: clone klad-app/klad main (feature/pixelart was merged), `CARGO_TARGET_DIR=target/linux setsid nohup cargo build --release -p klad-cli` (13 min).
