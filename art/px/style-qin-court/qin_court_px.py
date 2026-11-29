# Qin Court Pixel (Empress Decrees): generator for the style's samples. One self-contained script: Pillow + numpy.
# Layout: CONFIG, helpers, characters as data (DG = the approved sprite, read from its PNG), room textures as data, scene, checks.
# Run: python3 qin_court_px.py <out_dir> [<dg_idle.png>]
import sys, os, json
import numpy as np
from PIL import Image

# ===================== CONFIG =====================
CONFIG = {
    # Style-wide ink outline (DG's approved outline colour).
    'ink': '#1e1620',
    # Champion frame (w, h) in px; DG's frame is 32 x 48.
    'champ_frame': (48, 58),
    # Room texture density, texels per metre (about one buffer pixel per texel across the view at the default 14 m camera).
    'texel_per_m': 24,
    # Mock scene canvas (the game's low-res buffer at 1080p / 3).
    'scene': (640, 360),
    # Depth squash of the floor in the mock (sin 40 deg camera pitch).
    'floor_squash': 0.643,
    # Pass/fail limits (from the approved DG sample and the owner's pixel standard).
    'limits': {'semi_alpha': 0, 'champ_h': (52, 56), 'champ_colours': (20, 30), 'contrast_min': 3.0, 'floor_sat_max': 0.55},
}
PAL = {
    # ink and lacquer (Qin black: matte, warm), dark to light
    'K': CONFIG['ink'], 'l1': '#120d0c', 'l2': '#211814', 'l3': '#32261f', 'l4': '#4c3a2e', 'l5': '#7a6252',
    # 墨 school cord (bindings; the game's school colour 0x8a2a3a as a ramp)
    'c1': '#561826', 'c2': '#8a2a3a', 'c3': '#bb4d5c', 'c4': '#de8590',
    # inlay (gold and silver wire, flush) on the mask and plaque
    'i1': '#e2b84a', 'i2': '#c8ccd0', 'i3': '#8e959c',
    # bronze (fresh brass-gold on the living; approved hall sample ramp)
    'b1': '#4f3f27', 'b2': '#7b633c', 'b3': '#a8884f', 'b4': '#d2b678',
    # timber (shield board, lever beam)
    'w1': '#2c1e16', 'w2': '#4a3324', 'w3': '#6b4c33', 'w4': '#8e6c48',
    # trousers / wrap (dark)
    't1': '#2a2230', 't2': '#3c3446',
}
# Room ramps (texture tiles)
RPAL = {
    # 涂朱 red hall floor (muted cinnabar; saturation cap 0.55)
    'r1': '#7e4a3e', 'r2': '#935646', 'r3': '#a86552', 'r4': '#b7735e', 'r5': '#c6846c',
    # stone paving (the approved sample's calm floor, for courts and corridors)
    's1': '#857a68', 's2': '#9c907b', 's3': '#b0a48d', 's4': '#bfb39c',
    # plaster (white ground) and mural band
    'p1': '#a99d86', 'p2': '#c2b79f', 'p3': '#d8cfb9', 'm1': '#96322a', 'm2': '#c4492f', 'm3': '#3c5f57', 'm4': '#5d8a7c',
    # rammed earth with layer lines
    'e1': '#6e5639', 'e2': '#8c6f48', 'e3': '#a88a5e', 'e4': '#b99c6e',
    # lacquer and vermilion for posts and dado
    'l1': '#120d0c', 'l2': '#211814', 'l3': '#32261f', 'l4': '#4c3a2e', 'v1': '#64221f', 'v2': '#96322a', 'v3': '#c4492f',
    'b1': '#4f3f27', 'b2': '#7b633c', 'b3': '#a8884f', 'b4': '#d2b678',
}

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

# ===================== helpers =====================
class Grid:
    def __init__(s, w, h): s.w, s.h = w, h; s.g = [['.'] * w for _ in range(h)]
    def set(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.g[y][x] = c
    def get(s, x, y): return s.g[y][x] if 0 <= x < s.w and 0 <= y < s.h else '.'
    def rect(s, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.set(x, y, c)
    def row(s, y, x, txt, key):
        for i, ch in enumerate(txt):
            if ch != ' ': s.set(x + i, y, key[ch])
    def line(s, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; e = dx + dy
        while True:
            s.set(x0, y0, c)
            if x0 == x1 and y0 == y1: break
            e2 = 2 * e
            if e2 >= dy: e += dy; x0 += sx
            if e2 <= dx: e += dx; y0 += sy
    def mask(s): return np.array([[c != '.' for c in r] for r in s.g])
    def outline(s, c='K'):
        m = s.mask(); add = []
        for y in range(s.h):
            for x in range(s.w):
                if not m[y][x] and any(0 <= x + dx < s.w and 0 <= y + dy < s.h and m[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    add.append((x, y))
        for x, y in add: s.g[y][x] = c
        # remove doubled corners: an outline pixel whose two orthogonal outline neighbours form an L around an empty diagonal
        for x, y in add:
            n = [(dx, dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if s.get(x + dx, y + dy) == c]
            if len(n) == 2 and n[0][0] != n[1][0] and n[0][1] != n[1][1]:
                inner = s.get(x + n[0][0] + n[1][0], y + n[0][1] + n[1][1])
                if inner == c: s.g[y][x] = '.'
    def img(s, pal):
        a = np.zeros((s.h, s.w, 4), np.uint8)
        for y in range(s.h):
            for x in range(s.w):
                c = s.g[y][x]
                if c != '.': a[y, x] = rgb(pal[c]) + (255,)
        return Image.fromarray(a, 'RGBA')

def lamellar(G, x0, y0, x1, y1, light_x=None, seam='l1', rowh=4, plate=5, cord_every=10, cord='c2', shade=(None, None), rivet=True):
    """Lamellar plates: rows rowh tall (lit top row, body, dark seam row); vertical seams every `plate` px, offset per row (brick);
    crimson cord ties at every cord_every px on the seam row (the school colour on the bindings). Light from the left: left third lit,
    right third dark."""
    w = x1 - x0 + 1
    for y in range(y0, y1 + 1):
        r = (y - y0) % rowh; ri = (y - y0) // rowh
        for x in range(x0, x1 + 1):
            f = (x - x0) / max(1, w - 1)
            base = 'l4' if f < 0.3 else ('l3' if f < 0.68 else 'l2')
            top = {'l4': 'l5', 'l3': 'l4', 'l2': 'l3'}[base]
            c = top if r == 0 else (base if r < rowh - 1 else seam)
            if r != rowh - 1 and (x - x0 + (ri % 2) * (plate // 2)) % plate == plate - 1: c = {'l5': 'l3', 'l4': 'l2', 'l3': 'l2', 'l2': 'l1'}[c]
            if r == rowh - 1 and (x - x0 + (ri % 2) * (cord_every // 2)) % cord_every == 2: c = cord if f < 0.68 else 'c1'
            if rivet and r == 1 and rowh >= 4 and (x - x0 + (ri % 2) * (plate // 2)) % (plate * 2) == 2: c = 'b3' if f < 0.68 else 'b2'
            G.set(x, y, c)

# ===================== characters =====================
def champion_mo():
    """墨甲 Mo Defender (Mohist, tank, no dash): black-lacquer lamellar, crimson cord bindings, a tall timber pavise (距, turning back the
    siege ladders) and the 衡 lever beam over the right shoulder. Faces three-quarter left like DG; light from the upper left."""
    W, H = CONFIG['champ_frame']; G = Grid(W, H)
    # lever beam (behind the body): timber 3 px with a bronze ferrule at the top end
    for t in range(0, 34):
        x = 46 - t * 14 // 33; y = 3 + t
        G.set(x - 1, y, 'w4'); G.set(x, y, 'w3'); G.set(x + 1, y, 'w2')
    G.rect(43, 2, 46, 5, 'b2'); G.set(43, 2, 'b4'); G.set(44, 2, 'b3'); G.set(46, 5, 'b1'); G.set(45, 5, 'b1')
    # back leg (two ramp steps darker), boots
    G.rect(25, 42, 29, 51, 't1'); G.rect(25, 42, 25, 51, 't2'); G.rect(25, 46, 29, 47, 'l2'); G.rect(24, 52, 30, 55, 'w1'); G.rect(24, 52, 30, 52, 'l2')
    # skirt lamellar, split at the front
    lamellar(G, 13, 36, 31, 43, rowh=4, plate=5)
    for y in range(38, 44):
        for x in range(20 + (y - 38) // 2, 23 + (y - 38) // 2): G.set(x, y, 't1')
    # front leg and boot
    G.rect(14, 44, 19, 51, 't2'); G.rect(14, 44, 14, 51, 'l4'); G.rect(15, 47, 18, 50, 'l3'); G.rect(15, 47, 18, 47, 'l5'); G.rect(19, 47, 19, 50, 'l2')
    G.rect(11, 52, 19, 55, 'w2'); G.rect(11, 52, 19, 52, 'w3'); G.rect(11, 55, 19, 55, 'w1'); G.set(12, 53, 'w4')
    # torso lamellar, belt with a bronze plaque
    lamellar(G, 14, 18, 31, 33, rowh=4, plate=5)
    G.rect(13, 34, 32, 35, 'b2'); G.rect(13, 34, 32, 34, 'b3'); G.rect(20, 34, 24, 35, 'b4'); G.set(21, 34, 'i2'); G.set(23, 34, 'i2'); G.set(22, 35, 'b1'); G.rect(29, 34, 32, 35, 'b1')
    # right arm (holding the beam), forearm up to the shoulder
    lamellar(G, 31, 24, 35, 30, rowh=3, plate=3, cord_every=6, rivet=False)
    G.rect(33, 19, 36, 23, 'l3'); G.rect(33, 19, 33, 23, 'l4'); G.rect(36, 19, 36, 23, 'l2')
    G.rect(34, 16, 37, 18, 'b2'); G.set(34, 16, 'b3'); G.set(37, 18, 'b1')
    # pauldrons (square, stepped), lamellar
    lamellar(G, 9, 17, 16, 24, rowh=4, plate=4, rivet=False); G.rect(9, 17, 10, 17, '.'); G.set(9, 18, '.')
    G.rect(9, 25, 16, 25, 'b3'); G.rect(14, 25, 16, 25, 'b2'); G.rect(10, 26, 16, 26, 'l1')
    lamellar(G, 29, 17, 36, 22, rowh=3, plate=4, rivet=False); G.rect(35, 17, 36, 17, '.'); G.set(36, 18, '.')
    G.rect(29, 23, 36, 23, 'b2'); G.rect(34, 23, 36, 23, 'b1'); G.rect(29, 24, 30, 24, 'l1')
    G.rect(10, 17, 16, 17, 'b2'); G.rect(11, 17, 13, 17, 'b3'); G.rect(29, 17, 34, 17, 'b2')
    # neck guard
    lamellar(G, 15, 15, 28, 17, rowh=3, plate=3, cord_every=5, rivet=False)
    # helmet: crest cord plume, bronze knob, lacquer dome with a gloss streak, bronze brow band, bronze mask with eye slits
    key = {'c': 'c2', 'C': 'c3', 'P': 'c4', 'd': 'c1', 'g': 'i1', 's': 'i2', 'S': 'i3', 'B': 'b4', 'b': 'b3', 'n': 'b2', 'u': 'b1', '1': 'l1', '2': 'l2', '3': 'l3', '4': 'l4', '5': 'l5', 'K': 'K'}
    rows = {
        2: (18, 'PCcCd'), 3: (19, 'cdd'), 4: (19, 'bnnu'),
        5: (17, '4554332'), 6: (16, '345543322'), 7: (15, '34455433322'), 8: (15, '44443333222'), 9: (15, '44433333221'),
        10: (15, 'Bgggggnnnuu'), 11: (15, 'bbbbbnnnu21'), 12: (15, 'bKKbKKnnu21'), 13: (15, 'bsnbbsnuu21'), 14: (16, 'bSKKSnuu21'),
    }
    for y, (x, t) in rows.items(): G.row(y, x, t, key)
    G.row(11, 26, '32', key); G.row(12, 26, '32', key); G.row(13, 26, '2', key)
    # pavise (in front): timber planks, bronze rim and studs, the 衡 sigil in cord red
    X0, X1, Y0, Y1 = 1, 11, 19, 48
    for y in range(Y0, Y1 + 1):
        for x in range(X0, X1 + 1):
            p = (x - X0) % 4
            c = 'w4' if p == 0 else ('w3' if p < 3 else 'w1')
            if x >= X1 - 2: c = {'w4': 'w3', 'w3': 'w2', 'w1': 'w1'}[c]
            G.set(x, y, c)
    G.rect(X1 + 1, Y0 + 1, X1 + 1, Y1 - 1, 'w1')
    for yy in (Y0, Y0 + 1, Y1 - 1, Y1): G.rect(X0, yy, X1, yy, 'b2' if yy in (Y0 + 1, Y1 - 1) else 'b3')
    G.rect(X0, Y0, X0, Y1, 'b3'); G.rect(X1, Y0, X1, Y1, 'b1')
    for sx, sy in ((X0 + 2, Y0 + 4), (X1 - 2, Y0 + 4), (X0 + 2, Y1 - 4), (X1 - 2, Y1 - 4)): G.set(sx, sy, 'b4'); G.set(sx + 1, sy + 1, 'b1')
    G.rect(6, 26, 6, 36, 'c2'); G.rect(X0 + 2, 28, X1 - 2, 28, 'c3'); G.set(X0 + 2, 29, 'c2'); G.set(X1 - 2, 29, 'c2')
    G.row(30, X0 + 1, 'ccc', key); G.row(30, X1 - 3, 'ccc', key); G.row(31, X0 + 2, 'd', key); G.row(31, X1 - 2, 'd', key); G.row(37, 4, 'ddddd', key)
    # left hand on the pavise grip
    G.rect(12, 30, 13, 32, 'b2'); G.set(12, 30, 'b3')
    G.outline('K')
    return G

def load_dg(path):
    im = Image.open(path).convert('RGBA'); a = np.array(im)[:, :32]
    return Image.fromarray(a, 'RGBA')

# ===================== room textures (24 texels per metre) =====================
def tex_floor_red(n=48):
    """涂朱 hall floor: burnished cinnabar in 1 m squares (24 texels) with a 米-grid incised pattern on every other square, wear speckle."""
    rng = np.random.default_rng(7); g = [['r3'] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            u, v = x % 24, y % 24
            c = 'r3'
            if u == 23 or v == 23: c = 'r1'
            elif u == 0 or v == 0: c = 'r4'
            elif (x // 24) % 2 == 0 and (y // 24) % 2 == 0 and (u == v or u + v == 22 or u == 11 or v == 11) and 4 <= u <= 18 and 4 <= v <= 18 and (u + v) % 3: c = 'r2'
            elif rng.random() < 0.05: c = 'r4' if rng.random() < 0.6 else 'r2'
            g[y][x] = c
    for _ in range(10 * (n // 48) ** 2):
        x, y = rng.integers(2, n - 6), rng.integers(2, n - 3)
        for k in range(rng.integers(2, 5)): g[y][(x + k) % n] = 'r5'
    return g

def tex_floor_stone(n=48):
    """Stone paving (courts, corridors): staggered slabs 1 x 0.75 m, quiet grout, a few chips (the approved sample's calm floor)."""
    rng = np.random.default_rng(11); g = [['s3'] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            row = y // 18; u = (x + (row % 2) * 12) % 24; v = y % 18
            c = 's3'
            if v == 17: c = 's1'
            elif u == 23: c = 's2'
            elif v == 0 or u == 0: c = 's4'
            g[y][x] = c
    for _ in range(9 * (n // 48) ** 2):
        x, y = rng.integers(0, n), rng.integers(1, n - 2)
        for k in range(rng.integers(2, 4)): g[y][(x + k) % n] = 's2'
    return g

def tex_wall_plaster(w=48, h=72):
    """White-ground plaster wall, 3 m tall: lacquer dado (bottom 0.5 m) with a vermilion line, cloud-scroll mural band at 2.0-2.5 m in
    vermilion and mineral green on white, lacquer beam at the top."""
    rng = np.random.default_rng(3); g = [['p2'] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if rng.random() < 0.06: g[y][x] = 'p3' if rng.random() < 0.5 else 'p1'
    for y in range(0, 5):
        for x in range(w): g[y][x] = 'l2' if y < 4 else 'l1'
    for y in range(9, 23):
        for x in range(w): g[y][x] = 'p3'
    for x in range(w): g[9][x] = 'm1'; g[22][x] = 'm1'; g[23][x] = 'p1'
    cloud = ['..KKK...', '.KmmmK..', 'KmKKKmK.', 'Km.K.mK.', 'Km.KgKmK', '.KmKKmK.', '..KmmK..', '...KK...']
    for i, x0 in enumerate(range(0, w, 12)):
        dy = 11 + (i % 2) * 3
        for yy, r in enumerate(cloud):
            for xx, ch in enumerate(r):
                if ch == '.': continue
                c = {'K': 'l2', 'm': 'm2' if i % 2 == 0 else 'm4', 'g': 'm3' if i % 2 == 0 else 'm1'}[ch]
                g[dy + yy][(x0 + xx) % w] = c
        for xx in range(8, 12): g[dy + 4 + (xx % 2)][(x0 + xx) % w] = 'm1'
    for y in range(h - 12, h):
        for x in range(w): g[y][x] = 'l2' if y > h - 11 else 'v2'
    for y in range(h - 11, h):
        for x in range(w):
            if (x % 12 == 5) and y == h - 6: g[y][x] = 'b3'; g[y][(x + 1) % w] = 'b1'
            elif y == h - 11: g[y][x] = 'l4'
    return g

def tex_earth(w=48, h=48):
    """Rammed earth (terraces, outer walls): 5-10 cm layer lines (one texel = 4 cm, lines every 2-3 texels), frame-joint seams."""
    rng = np.random.default_rng(5); g = [['e3'] * w for _ in range(h)]
    y = 0; band = 0
    while y < h:
        t = int(rng.integers(2, 4))
        for yy in range(y, min(h, y + t)):
            for x in range(w):
                g[yy][x] = 'e2' if yy == y else ('e4' if (yy == y + 1 and rng.random() < 0.2) else 'e3')
        y += t; band += 1
    for x in range(0, w, 24):
        for yy in range(h):
            if g[yy][x] != 'e2': g[yy][x] = 'e1' if yy % 6 < 3 else g[yy][x]
    return g

def tex_img(g, pal):
    h, w = len(g), len(g[0]); a = np.zeros((h, w, 3), np.uint8)
    for y in range(h):
        for x in range(w): a[y, x] = rgb(pal[g[y][x]])
    return Image.fromarray(a, 'RGB')

# ===================== mock scene (the game's 3/4 view at play size) =====================
def scene(dg, champ, tex):
    W, H = CONFIG['scene']; sc = Image.new('RGB', (W, H))
    wall = tex['wall_plaster']; floor = tex['floor_red']
    # back wall: plaster 3 m tall seen at 40 deg: 72 texel rows -> 72 * cos(40) ~ 55 rows, nearest (whole texels where possible)
    wy0 = 18; wall_rows = 55
    for y in range(wall_rows):
        ty = int(y * 72 / wall_rows)
        for x in range(W): sc.putpixel((x, wy0 + y), wall.getpixel((x % 48, ty)))
    for y in range(0, wy0):
        for x in range(W): sc.putpixel((x, y), rgb(RPAL['l2']) if y < wy0 - 2 else rgb(RPAL['v2']))
    fy0 = wy0 + wall_rows
    sq = CONFIG['floor_squash']
    for y in range(fy0, H):
        ty = int((y - fy0) / sq) % 48
        for x in range(W): sc.putpixel((x, y), floor.getpixel((x % 48, ty)))
    # lacquer posts on the wall
    for px in (60, 300, 560):
        for y in range(0, fy0):
            for x in range(px, px + 14):
                c = 'l4' if x < px + 2 else ('l2' if x < px + 12 else 'l1')
                sc.putpixel((x, y), rgb(RPAL[c]))
        for y in range(fy0 - 6, fy0):
            for x in range(px - 1, px + 15): sc.putpixel((x, y), rgb(RPAL['b2' if y > fy0 - 6 else 'b4']))
    # characters with contact shadows (one ramp step darker floor, checker-free ellipse)
    def place(spr, cx, feet):
        w, h = spr.size; x0, y0 = cx - w // 2, feet - h + 1
        for yy in range(-3, 4):
            for xx in range(-14, 15):
                if (xx / 14) ** 2 + (yy / 3.2) ** 2 < 1:
                    p = (cx + xx, feet - 1 + yy); sc.putpixel(p, rgb(RPAL['r1']))
        sc.paste(spr, (x0, y0), spr)
    place(dg, 280, 238); place(champ, 360, 240)
    return sc

# ===================== checks =====================
def lum(c):
    def ch(v):
        v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])
def cr(a, b): a, b = lum(a), lum(b); return (max(a, b) + 0.05) / (min(a, b) + 0.05)

def sprite_stats(im):
    a = np.array(im); al = a[:, :, 3]; op = al == 255
    semi = int(((al > 0) & (al < 255)).sum())
    ys, xs = np.nonzero(op); h = int(ys.max() - ys.min() + 1); w = int(xs.max() - xs.min() + 1)
    cols = {tuple(p[:3]) for p in a[op]}
    iso = 0
    for y, x in zip(ys, xs):
        same = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dx or dy) and 0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1] and al[y + dy, x + dx] == 255 and (a[y + dy, x + dx, :3] == a[y, x, :3]).all(): same += 1
        if same == 0: iso += 1
    # one connected piece (4-neighbour)
    seen = np.zeros_like(op); st = [(ys[0], xs[0])]; seen[ys[0], xs[0]] = True; n = 0
    while st:
        y, x = st.pop(); n += 1
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < op.shape[0] and 0 <= xx < op.shape[1] and op[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
    return {'w': w, 'h': h, 'colours': len(cols), 'iso_pct': round(100 * iso / int(op.sum()), 1), 'semi': semi, 'pieces_ok': n == int(op.sum()),
            'feet_row': int(ys.max()), 'frame': list(im.size)}

def sat(c):
    r, g, b = [v / 255 for v in c]; mx, mn = max(r, g, b), min(r, g, b)
    return 0 if mx == 0 else (mx - mn) / mx

def main():
    out = sys.argv[1]; dgp = sys.argv[2] if len(sys.argv) > 2 else 'dg_idle.png'; os.makedirs(out, exist_ok=True)
    champ = champion_mo(); cim = champ.img(PAL); cim.save(f'{out}/champ_mo_1x.png')
    cim.resize((cim.width * 3, cim.height * 3), Image.NEAREST).save(f'{out}/champ_mo_3x.png')
    dg = load_dg(dgp)
    tex = {'floor_red': tex_img(tex_floor_red(), RPAL), 'floor_stone': tex_img(tex_floor_stone(), RPAL), 'wall_plaster': tex_img(tex_wall_plaster(), RPAL), 'earth': tex_img(tex_earth(), RPAL)}
    for k, im in tex.items(): im.save(f'{out}/tex_{k}_1x.png'); im.resize((im.width * 4, im.height * 4), Image.NEAREST).save(f'{out}/tex_{k}_4x.png')
    sc = scene(dg, cim, tex); sc.save(f'{out}/scene_native.png'); sc.resize((sc.width * 3, sc.height * 3), Image.NEAREST).save(f'{out}/scene_1080p.png')
    # lineup at 6x on the hall floor colour: DG and the champion at the same scale
    lw = Image.new('RGBA', ((32 + 48 + 12) * 6, 58 * 6), rgb(RPAL['r3']) + (255,))
    d6 = dg.resize((32 * 6, 48 * 6), Image.NEAREST); c6 = cim.resize((48 * 6, 58 * 6), Image.NEAREST)
    lw.paste(d6, (0, 58 * 6 - 48 * 6 - 2 * 6), d6); lw.paste(c6, ((32 + 12) * 6, 0), c6); lw.save(f'{out}/lineup_6x.png')
    # checks
    L = CONFIG['limits']; res = {}; fails = []
    for name, im in (('dg', dg), ('champ_mo', cim)):
        s = sprite_stats(im); res[name] = s
        if s['semi'] != L['semi_alpha']: fails.append(f'{name} semi-alpha {s["semi"]}')
        if not s['pieces_ok']: fails.append(f'{name} not one piece')
    s = res['champ_mo']
    if not (L['champ_h'][0] <= s['h'] <= L['champ_h'][1]): fails.append(f'champ height {s["h"]} not in {L["champ_h"]}')
    if not (L['champ_colours'][0] <= s['colours'] <= L['champ_colours'][1]): fails.append(f'champ colours {s["colours"]} not in {L["champ_colours"]}')
    floor = rgb(RPAL['r3']); ink = rgb(CONFIG['ink'])
    con = {'ink_vs_red_floor': round(cr(ink, floor), 2), 'ink_vs_stone_floor': round(cr(ink, rgb(RPAL['s3'])), 2), 'dg_robe_mid_vs_red_floor': round(cr(rgb('#6e7c95'), floor), 2),
           'champ_lacquer_lit_vs_red_floor': round(cr(rgb(PAL['l4']), floor), 2), 'champ_bronze_vs_red_floor': round(cr(rgb(PAL['b3']), floor), 2),
           'dg_robe_mid_vs_stone_floor': round(cr(rgb('#6e7c95'), rgb(RPAL['s3'])), 2), 'champ_lacquer_vs_stone_floor': round(cr(rgb(PAL['l3']), rgb(RPAL['s3'])), 2)}
    res['contrast'] = con
    for k, v in con.items():
        if k.startswith('ink') and v < L['contrast_min']: fails.append(f'contrast {k} {v} < {L["contrast_min"]} (read carried by: {"ink outline" if cr(ink, floor) >= 3 else "nothing"})')
    for k in ('floor_red', 'floor_stone'):
        a = np.array(tex[k]).reshape(-1, 3); ms = float(np.mean([sat(tuple(p)) for p in a]))
        res[f'{k}_mean_sat'] = round(ms, 3)
        if ms > L['floor_sat_max']: fails.append(f'{k} mean saturation {ms:.2f} > {L["floor_sat_max"]}')
    res['tex_colours'] = {k: len({tuple(p) for p in np.array(im).reshape(-1, 3)}) for k, im in tex.items()}
    json.dump(res, open(f'{out}/checks.json', 'w'), indent=1)
    print(json.dumps(res))
    for f in fails: print('FAIL', f)
    print(f'FAIL lines: {len(fails)}')

if __name__ == '__main__':
    main()
