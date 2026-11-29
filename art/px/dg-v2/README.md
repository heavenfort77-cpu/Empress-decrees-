# DG redraw v2 (proposal, 29 Nov 2026; owner 17:30 "use klad to redraw")
- Not in the game. The approved idle (assets/px/dg_idle.png, art/px/dg.klad) is untouched until the owner approves this one.
- dg_grid.py = the 32x48 grid written by hand (one character per pixel, palette names); dg2.klad = the klad drawing made from it (klad 1.0.2, 2 idle frames: frame 1 = head and shoulders one pixel lower); export matches the grid with 0 mismatches.
- Fixes the faults named 29 Nov 17:29: clear head/torso/arms/legs, topknot with red cord, 2x2 eyes with a catchlight, scroll held in the hand with the blade out of its end, scarf at the neck with a front tail, robe in large tone planes (one step darker, 1.59:1 on the red floor), legs in mid-brown trousers apart from the outline, leg wraps, shoes.
- Measured: 27x47 px, 25 colours, isolated pixels 3.1%, 0 semi-transparent, one piece; mean run 3.22, runs >= 4: 29%, 2x2 blocks: 17% (tbbk 3.58 / 43% / 30%). klad check: only the shoe sole band (meant).
