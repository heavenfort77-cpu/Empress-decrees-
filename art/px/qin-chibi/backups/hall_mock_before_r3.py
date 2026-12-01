# Qin Chibi Court: hall corner mock, environment layers drawn as palette-index grids, written into klad.
# Run: python3 hall_mock.py OUTDIR   (needs Pillow, numpy, the klad CLI at KLAD)
import sys, os, subprocess, math
import numpy as np

# ===== CONFIG =====
CONFIG = {
    # klad binary
    'KLAD': '/home/claude/kladsrc/target/linux/release/klad',
    # native scene size (game buffer pixels; the game buffer is 640 x 360 at 720p)
    'W': 320, 'H': 192,
    # wall bottom row (floor starts below)
    'WALL_Y': 70,
    # floor tile size in buffer pixels (1 m: 36 across, 24 deep at the 40 deg camera)
    'TILE': (36, 24),
    # seed for the small tone variation inside tiles
    'SEED': 7,
}
# Palette from the PixelLab anchor (outline, purple shadows, warm lights) plus the research doc's materials.
PAL = {
    'ink': '#000105',
    'sh0': '#1b0f20', 'sh1': '#241626', 'sh2': '#2f1e2d', 'sh3': '#432a26',
    # 涂朱 floor: mid value so the black outline holds 3:1
    'fl0': '#6e3a34', 'fl1': '#94594a', 'fl2': '#a06453', 'fl3': '#ad715e', 'fl4': '#ba806b',
    # plaster wall
    'pl0': '#8f8172', 'pl1': '#b4a78f', 'pl2': '#c9bea6', 'pl3': '#dcd3bd',
    # vermilion and mineral green (mural band)
    've0': '#7d2025', 've1': '#a8321e', 'mg0': '#2f4f4a', 'mg1': '#4f7a6c',
    # bronze, live (fresh)
    'br0': '#5e3d27', 'br1': '#76512c', 'br2': '#97723d', 'br3': '#c39a52', 'br4': '#e2c27a',
    # fire (steady, decorative)
    'fi0': '#b8401e', 'fi1': '#e8742a', 'fi2': '#f6aa48', 'fi3': '#fde49a',
}
NAMES = list(PAL)
CH = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
EMPTY = -1
W, H, WY = CONFIG['W'], CONFIG['H'], CONFIG['WALL_Y']
I = {n: i for i, n in enumerate(NAMES)}
rng = np.random.default_rng(CONFIG['SEED'])

def layer():
    return np.full((H, W), EMPTY, int)

def put(g, x, y, n):
    if 0 <= x < W and 0 <= y < H: g[y, x] = I[n]

# ---- floor: 1 m tiles, grout on the lower-right edges, a broken 米-grid on one tile in four
floor = layer()
tw, th = CONFIG['TILE']
for y in range(WY, H):
    for x in range(W):
        tx, ty = x // tw, (y - WY) // th
        lx, ly = x % tw, (y - WY) % th
        tone = 'fl2' if (tx + ty) % 2 else 'fl1'
        if (tx * 7 + ty * 3) % 5 == 0: tone = 'fl3'
        n = tone
        if ly == th - 1 or lx == tw - 1: n = 'fl0'
        elif ly == 0 or lx == 0: n = 'fl4' if tone != 'fl1' else 'fl3'
        elif (tx + 2 * ty) % 4 == 1 and (abs(lx - tw // 2) == abs(ly - th // 2) * tw // th // 1 and 3 < lx < tw - 4):
            n = 'fl0' if (lx + ly) % 3 else tone
        floor[y, x] = I[n]
for y in (WY, WY + 1):
    for x in range(W): floor[y, x] = I['sh3'] if y == WY else (I['fl0'] if floor[y, x] != I['fl0'] else floor[y, x])
# wear: sparse lighter specks on the lit tiles (no single-pixel noise on dark ones)
for _ in range(220):
    x, y = rng.integers(0, W), rng.integers(WY + 1, H)
    if NAMES[floor[y, x]] in ('fl2', 'fl3'): floor[y, x] = I['fl3' if NAMES[floor[y, x]] == 'fl2' else 'fl4']

MOTIF = [
    '................',
    '..rrrr.....gg...',
    '.r....r...g..g..',
    '.r.rr..r..g.g.g.',
    '.r.r.r.r...g..g.',
    '..r..r.r....gg..',
    '...rr.r..dd.....',
    '.....r..d..d....',
    '......rd....d...',
    '................',
]
# ---- wall: cloud-scroll frieze on plaster, plaster field, lacquer dado with a vermilion line and bronze nails
wall = layer()
for y in range(0, WY):
    for x in range(W):
        if y < 4: n = 'sh2'
        elif y < 6: n = 'br1'
        elif y < 16:
            n = 'pl3'
            c = MOTIF[y - 6][x % 16]
            if c == 'r': n = 've1'
            elif c == 'g': n = 'mg1'
            elif c == 'd': n = 've0'
            if y == 15: n = 've0'
        elif y < 48:
            n = 'pl3' if y < 22 else ('pl2' if y < 40 else 'pl1')
            if y in (22, 40) and x % 2: n = 'pl2' if y == 22 else 'pl1'
            if (x * 13 + y * 7) % 53 == 0 and y > 24: n = 'pl1'
        elif y < 50: n = 've1'
        elif y < WY - 2:
            n = 'sh2' if y < 52 else 'sh1'
            if (x % 32) in (8, 24) and y in (56, 62): n = 'br3'
        else: n = 'sh0'
        wall[y, x] = I[n]

# ---- pillar: black lacquer shaft with a gloss streak, bronze base ring, contact shadow, ink outline
pillar = layer()
px0, pw, pbase = 34, 20, 118
for y in range(0, pbase):
    for x in range(px0, px0 + pw):
        t = (x - px0) / (pw - 1)
        n = 'sh2'
        if t < 0.12: n = 'sh1'
        elif 0.18 < t < 0.32: n = 'sh3'
        elif 0.32 <= t < 0.4 and y % 2: n = 'sh3'
        elif t > 0.7: n = 'sh1'
        if t > 0.88: n = 'sh0'
        if y > pbase - 14:  # bronze base ring
            n = 'br2' if t < 0.35 else ('br1' if t < 0.8 else 'br0')
            if y == pbase - 14: n = 'br4' if t < 0.5 else 'br3'
        pillar[y, x] = I[n]
# ink outline on the sides and the foot
for y in range(0, pbase + 1):
    put(pillar, px0 - 1, y, 'ink'); put(pillar, px0 + pw, y, 'ink')
for x in range(px0 - 1, px0 + pw + 1): put(pillar, x, pbase, 'ink')

# ---- brazier (bronze 鼎: rounded bowl, two upright handles, stamped band, three legs) with a steady fire
braz = layer()
bx, by, bw, bh = 236, 118, 40, 18
for y in range(by, by + bh):
    k = (y - by) / bh
    half = bw / 2 * math.sqrt(max(0.0, 1 - (k * 0.9) ** 2.2))
    for x in range(int(bx - half), int(bx + half) + 1):
        t = (x - (bx - half)) / max(1, 2 * half)
        n = 'br3' if t < 0.25 else ('br2' if t < 0.55 else ('br1' if t < 0.85 else 'br0'))
        if k > 0.7: n = {'br3': 'br2', 'br2': 'br1', 'br1': 'br0', 'br0': 'sh3'}[n]
        if y in (by + 4, by + 9): n = 'br0' if t > 0.1 else 'br1'
        if by + 4 < y < by + 9:
            m = (x - bx) % 6
            n = 'br4' if m == 0 and t < 0.6 else ('br0' if m in (2, 3) else n)
        if y == by: n = 'br4' if t < 0.6 else 'br3'
        braz[y, x] = I[n]
for hx in (bx - 16, bx + 12):  # upright loop handles
    for y in range(by - 7, by):
        for x in range(hx, hx + 5):
            edge = x in (hx, hx + 4) or y == by - 7
            if edge: braz[y, x] = I['br3' if x < bx else 'br1']
for lx in (-14, -1, 12):  # three legs, rounded feet
    for y in range(by + bh - 2, by + bh + 9):
        put(braz, bx + lx, y, 'br2'); put(braz, bx + lx + 1, y, 'br1'); put(braz, bx + lx + 2, y, 'br0')
    for x in range(bx + lx - 1, bx + lx + 4): put(braz, x, by + bh + 9, 'br1')
for x in range(bx - 19, bx + 20):  # mouth
    put(braz, x, by - 1, 'sh1')
# fire: four tongues of different height, dark red edge, orange body, yellow core; steady
tongues = [(-10, 14, 5), (-3, 26, 7), (5, 21, 6), (12, 12, 4)]
for y in range(by - 28, by - 1):
    for x in range(bx - 20, bx + 21):
        best = 0.0
        for ox, hgt, wid in tongues:
            k = (by - 1 - y) / hgt
            if k > 1: continue
            half = wid * (1 - k ** 1.6) + 1
            d = abs(x - bx - ox - 2 * math.sin(k * 3 + ox)) / half
            if d < 1: best = max(best, (1 - d) * (1 - 0.5 * k))
        if best <= 0: continue
        n = 'fi0' if best < 0.25 else ('fi1' if best < 0.5 else ('fi2' if best < 0.7 else 'fi3'))
        braz[y, x] = I[n]
for ex, ey in ((bx - 6, by - 34), (bx + 9, by - 31), (bx + 2, by - 38)):  # embers
    put(braz, ex, ey, 'fi2')
# ink outline round the brazier and fire, then a contact shadow under it on the floor layer
mask = (braz >= 0) & ~np.isin(braz, [I['fi0'], I['fi1'], I['fi2'], I['fi3']])
ol = np.zeros_like(mask)
ol[1:, :] |= mask[:-1, :]; ol[:-1, :] |= mask[1:, :]; ol[:, 1:] |= mask[:, :-1]; ol[:, :-1] |= mask[:, 1:]
braz[ol & (braz < 0)] = I['ink']
for y in range(by + bh + 8, by + bh + 13):
    for x in range(bx - 22, bx + 22):
        if ((x - bx) / 22) ** 2 + ((y - (by + bh + 10.5)) / 2.6) ** 2 < 1: floor[y, x] = I['fl0']
# pillar contact shadow to the right of its foot
for y in range(pbase - 3, pbase + 5):
    for x in range(px0 + pw, px0 + pw + 26 - (y - pbase + 3)):
        if floor[y, x] != I['fl0']: floor[y, x] = I['fl0'] if (x + y) % 2 else I['fl1']

LAYERS = [('floor', floor), ('wall', wall), ('pillar', pillar), ('brazier', braz)]

def grid_text(g):
    used = sorted(set(int(v) for v in np.unique(g)) - {EMPTY})
    lines = [f'{CH[i]}={NAMES[i]}' for i in used] + ['']
    for row in g:
        lines.append(''.join('.' if v == EMPTY else CH[v] for v in row))
    return '\n'.join(lines) + '\n'

def main(out):
    os.makedirs(out, exist_ok=True)
    K = CONFIG['KLAD']; doc = os.path.join(out, 'hall_mock.klad')
    if os.path.exists(doc): subprocess.run(['rm', '-rf', doc])
    subprocess.run([K, 'new', doc, '--pixel', f'{W}x{H}'], check=True, capture_output=True)
    for n in NAMES:
        subprocess.run([K, 'palette', doc, '--add', PAL[n], '--name', n], check=True, capture_output=True)
    first = True
    for name, g in LAYERS:
        if first:
            lid = 'l1'; first = False
        else:
            r = subprocess.run([K, 'add', doc, 'layer', 'pixel', f'name={name}'], check=True, capture_output=True, text=True)
            import re; lid = re.search(r'\bl\d+\b', r.stdout).group(0)
        subprocess.run([K, 'pixel', doc, lid, '--grid', '-'], input=grid_text(g), check=True, capture_output=True, text=True)
    subprocess.run([K, 'export', doc, '-o', os.path.join(out, 'env_1x.png')], check=True, capture_output=True)
    print('OK', doc)

if __name__ == '__main__':
    main(sys.argv[1])
