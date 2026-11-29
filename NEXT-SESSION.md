# NEXT SESSION: read this first (handover 29 Nov 2026 ~17:xx Brunei, lead session 5)

READ FIRST: docs/OWNER-STANDARDS.md, docs/STANDARDS-GATE.md, CLAUDE.md, HANDOFF.md (first bullet = PX3-PX8). Unsure of a standard = ASK the owner.
Owner works from a phone. Short factual reports. Builds = an HTML FILE he opens in CHROME. One worker at a time.

## Branch and state
- px-19, code 275f0fd (PX3-PX8), docs commit after it. NOT merged into int-17c or batches-3-5.
- Build: empress-decrees-275f0fd.html (tools/single.mjs from batches-3-5, `npm i esbuild` beside it).

## OWNER DECISIONS 29 Nov (do NOT ask again)
- 11:25 pixel sample approved, hero DG; 11:27 3D rooms + 2D pixel characters; 13:01 Burning Palace only, DG not a suit; 13:1x DG kit + skill pick.
- 14:57 Qin Court Pixel style approved; yes to PX3 textures + shadow, PX4 champions target DG, PX5 frames; "if DG not balanced give him a skill based on the assassin of Qin" (= PX6 Map Dagger).
- 16:18 DG detail option B (robe folds, sash knot, scarf edge, iso 7-9%, robe one step darker >= 1.5:1 on the red floor; approved idle + source kept). References to add to skills: Pixel ability-fx forge, 2D Camera Follow Lab, Shapeshift Labs Ink Studio (proposed as edits to pixel-vfx and game-pixel-art; licences: unnamed / not stated / UNLICENSED = reference only).

## Waiting for the owner
- PX5 sample 1 (DG detail pass, art/px/sample-px5/dg_detail.png): approve as the base for run/attack/hit/death?
- cocolito references proposed: approved idle (anchor), Han rubbings of 荆轲刺秦王 (Wu Family Shrines, Mahao; public domain) for attack/strike/death poses, Muybridge run plates (timing), saga study model rules (broken lit outline, 2x3 eyes), Saint11 cloth/run/hit/death.

## Next
1. PX5 round 2 after his verdict: the run cycle with drawn legs and skirt swing (round 1 sheared legs rejected by the lead), then attack (Map Dagger lunge), hit, death; one sample each; then wire frames into dgPlace (CONFIG frames per state) with checks.
2. Watch the intermittent > 100 ms palace_heavy frame (HANDOFF open item): log palOut/palLive per frame in the perf probe; if it returns, profile the wing fall with several champions out in one frame.
3. Open from earlier: 阴阳甲 R and 道甲 R in DG's hands use the charge meter only; DG loses 1v1 to 儒 and 阴阳 even with the Map Dagger; no real-phone run yet.

## Session setup (disk is wiped between sessions)
- add_repo heavenfort77-cpu/Empress-decrees- push; clone --depth 1 --no-single-branch; worktree for px-19; pre-push hook from batches-3-5 tools/pre-push.
- CI: tools/ci_git.sh <label> <job.json> <worktree> (needs /home/claude/ci-wt worktree of origin/ci-run and the script in /home/claude/citools). Jobs: {"mode":"shard","shards":6} suite; {"mode":"mut","muts":[...]}; {"mode":"cmd","cmd":"node tests/probe-dg-duel.mjs 3 45"}. The lock serialises jobs; do not edit the tree until a queued job has pushed.
- Perf: worktree of origin/ci-perf-int, copy the tree in, index_base.html = previous build's index, push (macOS run), read out/perf-int/<run>/gates.txt.
- Exact file: worktree of origin/ci-run-standalone, probe-standalone/game.html = the single file, ci/job.json cmd art.mjs (+ shots.mjs for hall/court/corridor screenshots as IMG base64 lines), commit message must start "ci job".
- Run status without auth: curl https://api.github.com/repos/heavenfort77-cpu/Empress-decrees-/actions/runs?branch=<branch>&per_page=1
