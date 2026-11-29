# NEXT SESSION: read this first (written 29 Nov 2026 02:4xZ / 10:4x Brunei by lead session 3)

READ FIRST, in the repo (branch batches-3-5): docs/OWNER-STANDARDS.md, docs/STANDARDS-GATE.md, CLAUDE.md, HANDOFF.md ("Owner decisions" at the top of that section: every decision of 25 Nov is logged there with its time). Unsure of a standard = ASK the owner, never guess. Lead's own log of 25 Nov: docs/LEAD-LOG-25Nov.md.

Owner works from a phone. Short factual reports. Builds = an HTML FILE he opens in CHROME (internet on). The Claude app's own file viewer blocks the art requests (proof run 45602094858), so never tell him to open it there. Box shapes are not playable.
Usage is tight (weekly limit was hit 25 Nov): one worker at a time unless the owner asks, no art rounds without his go, no repeat questions.

## Where things stand
- Game code: branch int-17c at 115bc48 (NOT merged into batches-3-5). Last FULL suite: run 45562267723 on 1a7d47d = 298 of 300 (42 allowed, 306). Everything after 1a7d47d is UNRUN in the suite (owner 25 Nov 18:47: no full run before the file): 5018a70 (306 fix, calm floor + cloth tints, 华表 marking removed, six pieces in), cc4ce71 (Kaymuse in), e36ec33 (white bar, motion blend, wall cut-away, skill-name buttons), 115bc48 (bench plinths, 鼎 ring). New/changed checks never run: 306, 907, 507, 1701, 1703, 804, 800, 807, 808, 1206, 1735-1739. Owed: one full suite round + mutation round on 115bc48.
- Last file sent to the owner: empress-decrees-115bc48.html. Exact-file probe run 45612986502: art loads (png 45, glb 71, 34 rigs), 0 page errors, FAIL lines 0. Motion probe run 45610720175 (on e36ec33): nine suits upright idle and in run strides; guards, rebels, tiger, creatures and attack-then-move NOT checked.
- Single-file build: tools/single.mjs (esbuild; `npm i esbuild` beside it, then `node single.mjs <worktree> <commit> out.html`). Assets load from raw.githubusercontent at the commit through <base href>, fmt png. Probes: branch ci-run-standalone, probe-standalone/art.mjs and motion.mjs (job = ci/job.json mode cmd; push triggers; result = out/<label>/<run>/r0.out.txt on ci-out; screenshots come back as base64 IMG lines).
- itch.io answer given: embed 1280 x 720 + fullscreen button; the itch upload is the normal build zipped with index.html at the root, NOT the single file.

## OPEN DESIGN QUESTION (owner 29 Nov 10:04; answered, NO go yet: build nothing until he says go)
Owner: the character art is bad, would pixel art work better; surroundings and backgrounds are lacking; thinking of ONE character going through the game with the other suits as opponents; an assassin after Kaymuse makes more sense for Qin.
Lead's answer (panel): yes to all, pixel art to be proven with one sample.
- Assassin after Kaymuse: Jing Ke anchor; the nine schools become Kaymuse's court champions; her closing line fits (the winner becomes the next statue).
- One intruder vs the suits fits the theme better (everything targets the player). Carries over: palace rooms (halls per school), camera, decrees, guards, burning, Tiger Demon fight, kits as champion movesets, skill transfer. Dropped: royale bot brain, leader/crown, bounty, plates, Royal Rumble.
- Pixel art for characters: 3D scripted Blender builds hit their ceiling after 4-5 rounds; caveat = 0.75x fight zoom pixelates, sprites need facings and frames. Cheaper first test (tech lead): render the 3D scene at low resolution with a fixed palette.
- Surroundings lacking: nothing burns (no fire, smoke, char), rooms are empty floors in four walls (no floor pattern, mural bands, prop density), flat lighting, no depth behind walls.
If he says go: first a one-page design note for the assassin run (docs/), then ONE hero sample at play size in the style he picks. Clean the GDD accordingly.

## Art state (all on side branches, nothing merged)
- Colour (ci-art-colour eb25527; study art/Colour-Clarity-Study.md): owner picked A = calm lighter hall floor + the game's dark outline, no rim; floor-walkable texture limits sd >= 4, brush <= 40 cm (owner decision). In int-17c. NOT in: tile, garden, star_inlay, bridge_deck candidates (owner has not seen them). 法 4% and 名 5% school colour miss the 8% target (needs a model change).
- Pieces (ci-art-missing 30976aa): six round-4 pieces in the build (run 45563103925, 5 FAIL lines: plate/crown low contrast, wanderer 47%, brass brighter than the 鼎). Kaymuse round 5 in the build (run 45598493227): reads more feminine, still wrong: doll-mask face, rope hair, leaning sleeve, outline 44% / 38% (min 50). Owner: she must look feminine. Rumble note art/RUMBLE-MAP-ART.md.
- Suit 法 rebuild (suit-fa-r5 67f31e0): stopped 25 Nov, r5b never built (PREFLIGHT_ONLY still set). Likely superseded by the pixel-art question.
- Still plain shapes in the build: 农 sprouts (green boxes), garden silk curtains, Royal Rumble map. Not inspected: smoke clouds, rival trace markers, giants' health bars.
- Known limits in the build: wall cut-away covers north walls and their doors only; skill names on buttons do not update on a mid-run 杂 copy; 墨 wall model stretches with the wall; Kaymuse's Rumble seat height is an estimate; crab/wanderer animate only at LOD0; racks, lamps, bell stands, standards are off (solidProps false: collision unknown to the nav).

## Session setup (session disk is wiped between sessions)
- add_repo heavenfort77-cpu/Empress-decrees- access "push". Clone to /home/claude/empress-decrees- (GIT_LFS_SKIP_SMUDGE=1, --depth 1 --no-single-branch), checkout batches-3-5. Worktree for game code: int-17c.
- Pre-push hook: copy tools/pre-push to .git/hooks/pre-push (chmod +x). It blocks tracked .pyc, secrets/personal emails in the pushed diff, and runner branches (ci-*, prep-*, faces-*, suit-*) without a PREFLIGHT job script. Known snag: ci/ci_mut.sh's full-tree push trips the email scan on a vendored meshopt licence line; INT used a lane script that commits on top of origin/ci-run-int instead (do not bypass the hook).
- Worker brief rules: docs/WORKER-RULES.md. CI helper: branch ci-run, ci/ci_mut.sh (needs a worktree of origin/ci-run).
- The Project copy claude/HANDOFF.md is OLDER than the repo's HANDOFF.md (project write was refused 25 Nov): trust the repo.
