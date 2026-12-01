# PX12 (30 Nov 2026): art only, no game code. Pushed to px-19 at 10:3x after the owner allowed push.
- tools/dg_move.py: DG east idle 4 + run 8 from the PixelLab east sprite (Briar method). Run: python3 tools/dg_move.py pixellab/characters/Idle/Idle/rotations/east.png out/dg-robe-options-4x.png OUTDIR, then python3 tools/review.py OUTDIR out/env_1x.png. Checks printed: PASS idle 4, PASS run 8.
- tools/door_piece.py: palace door (closed, locked) on the hall palette, written into klad. Run: python3 tools/door_piece.py . OUTDIR --both. tools/door_preview.py is a Pillow-only look.
- pixellab/PROMPTS-8-champions.md: prompts for the other eight champions.
- out/px12/: every sample image, GIF and the two .klad files.
Assumed, not confirmed by the owner: robe = two steps lighter (CONFIG ROBE_STEPS in dg_move.py; 0 gives the robe as generated).
Not approved: hall round 2, door round 1, DG movement round 1.
