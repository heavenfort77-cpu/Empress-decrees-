# Qin Chibi Court: palace door sample (宫门, closed; optional lock bar) set into the round-2 hall wall, written into klad.
# Run: python3 door_piece.py HALL_DIR OUTDIR [--both]   (HALL_DIR holds hall_mock.py; needs Pillow, numpy, the klad CLI)
import sys, os, subprocess, re, math, importlib.util
import numpy as np

# ===== CONFIG =====
CONFIG = {
    # klad binary
    'KLAD': '/home/claude/kladsrc/target/linux/release/klad',
    # door centre column and half width of the opening, buffer pixels (opening 1.5 m at 36 px per m)
    'CX': 196, 'HALF': 27,
    # top row of the opening
    'TOP': 8,
    # frame post width
    'POST': 5,
    # draw the bronze lock bar (the room is locked during a fight)
    'LOCKED': False,
}

def load_hall(d):
    spec = importlib.util.spec_from_file_location('hall_mock', os.path.join(d, 'hall_mock.py'))
    m = importlib.util.module_from_spec(spec); sys.argv = [sys.argv[0], '-']; spec.loader.exec_module(m); return m

def build(hm, locked):
    I, W, H, WY = hm.I, hm.W, hm.H, hm.WY
    g = np.full((H, W), -1, int)
    cx, hw, top, pw = CONFIG['CX'], CONFIG['HALF'], CONFIG['TOP'], CONFIG['POST']
    x0, x1 = cx - hw, cx + hw - 1
    bot = WY - 1
    def P(x, y, n):
        if 0 <= x < W and 0 <= y < H: g[y, x] = I[n]
    # leaves: black lacquer boards, light from the upper left; three planks per leaf with a seam, a gloss streak on each
    for y in range(top, bot - 2):
        for x in range(x0, x1 + 1):
            leaf = 0 if x < cx else 1
            lx = x - x0 if leaf == 0 else x - cx
            plank = lx % 9
            n = 'sh2'
            if plank == 0: n = 'sh0'
            elif plank == 1: n = 'sh3'
            elif plank in (2,) and (y * 7 + lx) % 23 < 15: n = 'sh3'
            elif plank >= 7: n = 'sh1'
            if y < top + 3: n = 'sh0' if y == top else 'sh1'
            P(x, y, n)
    for y in range(top, bot - 2):  # meeting seam between the leaves
        P(cx - 1, y, 'sh0'); P(cx, y, 'ink')
    # bronze strap bands (three), with a rivet every 6 px
    for by in (top + 6, top + 35, bot - 8):
        for x in range(x0, x1 + 1):
            if x in (cx - 1, cx): continue
            P(x, by - 1, 'br4'); P(x, by, 'br3'); P(x, by + 1, 'br2'); P(x, by + 2, 'br0')
            if (x - x0) % 6 == 3: P(x, by, 'br4'); P(x, by + 1, 'br0')
    # 铺首 beast-face ring knockers, one per leaf: face plate (brow, two eyes, snout) and a hanging ring
    for kx in (cx - 13, cx + 13):
        ky = top + 18
        FACE = ["h.......h",
                "hh.....hh",
                ".HbbbbbH.",
                "HbBBBBBbd",
                "HBeBBBeBd",
                "HBBBnBBBd",
                ".bBnnnBd.",
                ".bmmmmmd.",
                "..dfdfd.."]
        key = {'h': 'br3', 'H': 'br4', 'b': 'br3', 'B': 'br2', 'd': 'br0', 'e': 'sh0', 'n': 'br4', 'm': 'sh0', 'f': 'br4'}
        for j, row in enumerate(FACE):
            for i, c in enumerate(row):
                if c != '.': P(kx - 4 + i, ky - 5 + j, key[c])
        for a in range(48):                                                               # ring held in the mouth
            t = a / 48 * 2 * math.pi
            rx, ry = kx + round(5 * math.cos(t)), ky + 7 + round(5 * math.sin(t))
            if ry > ky + 3: P(rx, ry, 'br4' if math.cos(t) < -0.2 else ('br2' if math.cos(t) < 0.6 else 'br0'))
    # lock bar 门闩: a bronze beam across both leaves in two brackets
    if locked:
        by = top + 44
        for x in range(x0 + 3, x1 - 2):
            P(x, by - 2, 'ink'); P(x, by - 1, 'br4'); P(x, by, 'br3'); P(x, by + 1, 'br2'); P(x, by + 2, 'br1'); P(x, by + 3, 'ink')
        for bx in (x0 + 8, x1 - 11):
            for y in range(by - 4, by + 6):
                for x in range(bx, bx + 4): P(x, y, 'ink' if y in (by - 4, by + 5) or x in (bx, bx + 3) else 'br2')
    # frame: vermilion posts and lintel with a bronze cap at each corner, ink outside edge
    for y in range(top - 6, bot + 1):
        for i in range(pw):
            n = 've1' if i < pw - 2 else 've0'
            P(x0 - pw + i, y, n); P(x1 + 1 + i, y, n)
        P(x0 - pw - 1, y, 'ink'); P(x1 + pw + 1, y, 'ink'); P(x0 - 1, y, 'sh0') if y >= top else None
    for y in range(top - 6, top):
        for x in range(x0 - pw - 3, x1 + pw + 4):
            n = 've1' if y < top - 2 else 've0'
            if y == top - 6: n = 'br4'
            P(x, y, n)
    for x in range(x0 - pw - 3, x1 + pw + 4): P(x, top - 7, 'ink')
    for y in range(top - 6, top): P(x0 - pw - 4, y, 'ink'); P(x1 + pw + 4, y, 'ink')
    for x in range(x0, x1 + 1): P(x, top, 'sh0')                                          # shadow under the lintel
    # threshold 门槛: a raised lacquer sill with a lit top edge
    for y in range(bot - 2, bot + 3):
        for x in range(x0 - pw - 2, x1 + pw + 3):
            P(x, y, 'sh4' if y == bot - 2 else ('sh2' if y < bot + 2 else 'ink'))
    return g

def main(hall_dir, out):
    both = '--both' in sys.argv
    os.makedirs(out, exist_ok=True)
    hm = load_hall(hall_dir)
    K = CONFIG['KLAD']
    for tag, locked in (('closed', False), ('locked', True)):
        if tag == 'locked' and not CONFIG['LOCKED'] and not both: continue
        door = build(hm, locked)
        doc = os.path.join(out, f'door_{tag}.klad')
        subprocess.run(['rm', '-rf', doc])
        subprocess.run([K, 'new', doc, '--pixel', f'{hm.W}x{hm.H}'], check=True, capture_output=True)
        for n in hm.NAMES: subprocess.run([K, 'palette', doc, '--add', hm.PAL[n], '--name', n], check=True, capture_output=True)
        first = True
        for name, g in [('floor', hm.floor), ('wall', hm.wall), ('door', door), ('pillar', hm.pillar)]:
            if first: lid = 'l1'; first = False
            else:
                r = subprocess.run([K, 'add', doc, 'layer', 'pixel', f'name={name}'], check=True, capture_output=True, text=True)
                lid = re.search(r'\bl\d+\b', r.stdout).group(0)
            subprocess.run([K, 'pixel', doc, lid, '--grid', '-'], input=hm.grid_text(g), check=True, capture_output=True, text=True)
        subprocess.run([K, 'export', doc, '-o', os.path.join(out, f'door_{tag}_env_1x.png')], check=True, capture_output=True)
        np.save(os.path.join(out, f'door_{tag}.npy'), door)
        print('OK', doc)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
