# Palace hall sample, 640x360 native pixels (shown at 3x = 1080p). Indexed grid -> klad pixel layers.
# Layers: hall (static), fire (4 frames), hero placed by klad. Light: key from upper left, fire glow from the right door.
import json, random
from PIL import Image

W, H = 640, 360
random.seed(7)
PAL = {
    # floor stone (calm, light)
    'a': '#bfb39c', 'b': '#b0a48d', 'c': '#9c907b', 'd': '#857a68', 'e': '#6c6355',
    # warm-lit floor near the fire
    'F': '#c8af8f', 'G': '#b9a084',
    'f': '#cfa77c', 'g': '#bd9068', 'h': '#a07656',
    # plaster
    'i': '#d8cfb9', 'j': '#c2b79f', 'k': '#a99d86',
    # lacquer
    'l': '#40302a', 'm': '#2a1e19', 'n': '#18110f',
    # vermilion
    'o': '#c4492f', 'p': '#96322a', 'q': '#64221f',
    # bronze
    'r': '#d2b678', 's': '#a8884f', 't': '#7b633c', 'u': '#4f3f27',
    # mineral green
    'v': '#5d8a7c', 'w': '#3c5f57',
    # fire
    'x': '#fff4c0', 'y': '#ffd25a', 'z': '#f2892a',
    # smoke, char
    'A': '#5a525a', 'B': '#433d47', 'C': '#2d2832', 'D': '#1c1820',
    # dark beyond the door
    'E': '#120d10',
}

def grid():
    return [['.'] * W for _ in range(H)]

def rect(g, x0, y0, x1, y1, ch):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            g[y][x] = ch

def hall():
    g = grid()
    WALL_TOP, MURAL0, MURAL1, DADO0, FLOOR0 = 14, 26, 52, 102, 118
    # --- back wall plaster with soft vertical variation
    rect(g, 0, 0, W - 1, FLOOR0, 'j')
    for x in range(0, W, 1):
        r = random.random()
        if r < 0.05:
            L = random.randint(6, 18); y = random.randint(56, 96)
            for yy in range(y, y + L):
                g[yy][x] = 'k'
        elif r < 0.09:
            L = random.randint(4, 12); y = random.randint(56, 96)
            for yy in range(y, y + L):
                g[yy][x] = 'i'
    # shadow under the beam
    rect(g, 0, MURAL1 + 1, W - 1, MURAL1 + 3, 'k')
    # --- ceiling beam
    rect(g, 0, 0, W - 1, WALL_TOP - 1, 'm')
    rect(g, 0, 0, W - 1, 1, 'n')
    rect(g, 0, WALL_TOP - 3, W - 1, WALL_TOP - 2, 'p')
    rect(g, 0, WALL_TOP - 1, W - 1, WALL_TOP - 1, 'n')
    for x in range(18, W, 80):  # bronze fittings (jin gang)
        rect(g, x, 3, x + 13, 9, 't'); rect(g, x, 3, x + 13, 3, 'r'); rect(g, x, 4, x, 9, 's')
        rect(g, x + 13, 4, x + 13, 9, 'u'); rect(g, x + 5, 5, x + 8, 7, 'u')
    # --- mural band: cream ground, vermilion edges, cloud scrolls in vermilion and green
    rect(g, 0, MURAL0 - 2, W - 1, MURAL1 + 0, 'i')
    rect(g, 0, MURAL0 - 2, W - 1, MURAL0 - 1, 'p'); rect(g, 0, MURAL1 - 1, W - 1, MURAL1, 'p')
    rect(g, 0, MURAL0 - 4, W - 1, MURAL0 - 3, 'm')
    cloud = [
        '....nnnn......',
        '..nnoooonn....',
        '.noonnnnoon...',
        'nonn....nnon..',
        'non..nn...non.',
        'non.nwwn..non.',
        '.nonnwwnnnon..',
        '..nnoooooon...',
        '....nnnnnn....',
    ]
    cloud2 = [r.replace('o', 'v').replace('w', 'o') for r in cloud]
    for i, x in enumerate(range(4, W, 28)):
        pat = cloud if i % 2 == 0 else cloud2
        yy = MURAL0 + 4 + (i % 2) * 6
        for dy, row in enumerate(pat):
            for dx, ch in enumerate(row):
                if ch != '.' and 0 <= x + dx < W:
                    g[yy + dy][x + dx] = ch
        # linking tendril
        for dx in range(14, 28):
            yt = MURAL0 + 12 + (3 if (dx // 7) % 2 else 0) - (i % 2) * 2
            if x + dx < W:
                g[yt][x + dx] = 'p'
    # --- dado: lacquer panel with bronze nail heads
    rect(g, 0, DADO0, W - 1, FLOOR0, 'm')
    rect(g, 0, DADO0, W - 1, DADO0, 'l'); rect(g, 0, DADO0 + 1, W - 1, DADO0 + 1, 'p')
    for x in range(10, W, 20):
        g[DADO0 + 7][x] = 'r'; g[DADO0 + 7][x + 1] = 's'; g[DADO0 + 8][x] = 's'; g[DADO0 + 8][x + 1] = 'u'
    # --- doorway (right) into the burning wing: deep dark, fire beyond (fire layer animates)
    DX0, DX1 = 470, 552
    rect(g, DX0, WALL_TOP, DX1, FLOOR0, 'E')
    # far floor and a far wall glowing in the door
    rect(g, DX0, 84, DX1, FLOOR0, 'D')
    for y in range(56, 84):  # far wall lit by the fire: stepped red bands, darker upward
        ch = 'q' if y > 70 else ('C' if y > 62 else 'D')
        for x in range(DX0, DX1 + 1):
            g[y][x] = ch
    for x in range(DX0 + 6, DX1, 19):  # far posts in silhouette
        rect(g, x, 40, x + 4, 84, 'E')
    rect(g, DX0, 92, DX1, 96, 'p')
    # door frame lacquer with vermilion inner line, bronze corner plates
    rect(g, DX0 - 8, WALL_TOP, DX0 - 1, FLOOR0, 'm'); rect(g, DX0 - 8, WALL_TOP, DX0 - 7, FLOOR0, 'l')
    rect(g, DX1 + 1, WALL_TOP, DX1 + 8, FLOOR0, 'm'); rect(g, DX1 + 7, WALL_TOP, DX1 + 8, FLOOR0, 'n')
    rect(g, DX0 - 1, WALL_TOP, DX0 - 1, FLOOR0, 'p'); rect(g, DX1 + 1, WALL_TOP, DX1 + 1, FLOOR0, 'p')
    rect(g, DX0 - 8, WALL_TOP + 2, DX1 + 8, WALL_TOP + 9, 'm'); rect(g, DX0 - 8, WALL_TOP + 2, DX1 + 8, WALL_TOP + 2, 'l')
    for bx in (DX0 - 8, DX1 + 1):
        rect(g, bx, FLOOR0 - 10, bx + 7, FLOOR0 - 4, 't'); rect(g, bx, FLOOR0 - 10, bx + 7, FLOOR0 - 10, 'r')
    # --- wall posts (lacquer, lit left edge, vermilion capital band, bronze foot)
    for px in (36, 196, 404, 604):
        rect(g, px, WALL_TOP, px + 13, FLOOR0, 'm')
        rect(g, px, WALL_TOP, px + 1, FLOOR0, 'l'); rect(g, px + 12, WALL_TOP, px + 13, FLOOR0, 'n')
        rect(g, px - 1, MURAL0 - 4, px + 14, MURAL0 - 1, 'p'); rect(g, px - 1, MURAL0 - 4, px + 14, MURAL0 - 4, 'o')
        rect(g, px - 1, FLOOR0 - 8, px + 14, FLOOR0, 't'); rect(g, px - 1, FLOOR0 - 8, px + 14, FLOOR0 - 8, 'r')
        rect(g, px + 13, FLOOR0 - 7, px + 14, FLOOR0, 'u')
    # --- hanging school standards (black silk, vermilion border, bronze emblem)
    for sx in (110, 300, 360):
        if sx == 300:
            continue
        rect(g, sx, 30, sx + 17, 90, 'n'); rect(g, sx + 1, 30, sx + 16, 88, 'm')
        rect(g, sx + 1, 30, sx + 2, 88, 'p'); rect(g, sx + 15, 30, sx + 16, 88, 'q')
        rect(g, sx, 28, sx + 17, 29, 't'); rect(g, sx, 28, sx + 17, 28, 'r')
        for k in range(0, 18, 3):  # swallowtail hem
            rect(g, sx + k, 89, sx + k + 1, 91, 'm')
        rect(g, sx + 6, 46, sx + 11, 51, 's'); rect(g, sx + 6, 46, sx + 11, 46, 'r'); rect(g, sx + 8, 48, sx + 9, 49, 'n')
        rect(g, sx + 7, 58, sx + 10, 74, 'p'); rect(g, sx + 8, 58, sx + 9, 74, 'o')
    # --- floor: square stone slabs, 40x26, worn chips; patterned border row along the wall
    for y in range(FLOOR0 + 1, H):
        for x in range(W):
            g[y][x] = 'a'
    BY0, BY1 = FLOOR0 + 1, FLOOR0 + 12
    rect(g, 0, BY0, W - 1, BY1, 'b')
    for x in range(0, W, 16):  # meander (hui wen) border tiles
        tile = ['dddddddddddddddc',
                'dbbbbbbbbbbbbbdc',
                'dbdddddddddbbbdc',
                'dbdbbbbbbbdbbbdc',
                'dbdbdddddbdbbbdc',
                'dbdbdbbbdbdbbbdc',
                'dbdbbbbbdbdbbbdc',
                'dbddddddddbbbbdc',
                'dbbbbbbbbbbbbbdc',
                'dddddddddddddddc',
                'cccccccccccccccc']
        for dy, row in enumerate(tile):
            for dx, ch in enumerate(row):
                if x + dx < W:
                    g[BY0 + dy][x + dx] = ch
    rect(g, 0, BY1 + 1, W - 1, BY1 + 1, 'e')
    TW, TH = 52, 30
    for row, y0 in enumerate(range(BY1 + 2, H, TH)):
        off = (TW // 2) * (row % 2) + (row * 7) % 11
        for x0 in range(-TW - off, W, TW):
            for x in range(x0, x0 + TW):
                if 0 <= x < W:
                    if y0 + TH - 1 < H: g[y0 + TH - 1][x] = 'c' if (x - x0) % 17 else 'b'
            for y in range(y0, min(H, y0 + TH - 1)):
                if 0 <= x0 + TW - 1 < W: g[y][x0 + TW - 1] = 'b'
            # slab face tone varies a little per slab (two tones, no noise)
            if random.random() < 0.35:
                for y in range(y0 + 1, min(H, y0 + TH - 2)):
                    for x in range(max(0, x0 + 1), min(W, x0 + TW - 2)):
                        if g[y][x] == 'a' and (y - y0) > 2:
                            g[y][x] = 'i' if random.random() < 0 else g[y][x]
            if random.random() < 0.5:
                cx = x0 + random.randint(8, TW - 12); cy = y0 + random.randint(6, TH - 8)
                for k in range(random.randint(3, 5)):
                    if 0 <= cx + k < W and cy < H: g[cy][cx + k] = 'b'
                if 0 <= cx + 2 < W and cy + 1 < H: g[cy + 1][cx + 2] = 'b'
    # processional path: darker inlaid slabs with bronze edge strips, from the ding to the bottom
    PX0, PX1 = 288, 352
    for y in range(BY1 + 2, H):
        for x in range(PX0, PX1 + 1):
            ch = g[y][x]
            g[y][x] = {'a': 'b', 'b': 'c', 'c': 'd'}.get(ch, ch)
        g[y][PX0 - 2] = 't'; g[y][PX0 - 1] = 's'; g[y][PX1 + 1] = 's'; g[y][PX1 + 2] = 'u'
    for y in range(BY1 + 20, H, 30):  # bronze star inlay every slab row on the path
        cx = (PX0 + PX1) // 2
        for dx, dy, ch in ((0, -2, 'r'), (0, -1, 's'), (-2, 0, 'r'), (-1, 0, 's'), (0, 0, 't'), (1, 0, 's'), (2, 0, 'u'), (0, 1, 's'), (0, 2, 'u')):
            g[y + dy][cx + dx] = ch
    # --- fire glow on the floor near the door (warm ramp), and char marks
    gx, gy = 511, 119
    warm1 = {'a': 'f', 'b': 'g', 'c': 'h', 'd': 'h'}
    warm2 = {'a': 'F', 'b': 'G', 'c': 'h', 'd': 'h'}
    import math
    reach = 130
    for y in range(FLOOR0 + 1, FLOOR0 + reach):
        d = y - FLOOR0
        half = (46 + d * 0.6) * math.sqrt(max(0.0, 1 - (d / reach) ** 2))
        for x in range(int(gx - half), int(gx + half) + 1):
            if 0 <= x < W:
                r = ((x - gx) / max(half, 1)) ** 2 + (d / reach) ** 2
                if r < 0.45 and g[y][x] in warm1:
                    g[y][x] = warm1[g[y][x]]
                elif g[y][x] in warm2:
                    g[y][x] = warm2[g[y][x]]
    for y in range(FLOOR0 + 1, FLOOR0 + 12):  # soot patch on the threshold
        for x in range(gx - 30, gx + 31):
            r = ((x - gx) / 30) ** 2 + ((y - FLOOR0) / 11) ** 2
            if r < 1:
                g[y][x] = 'D' if r < 0.3 else ('C' if r < 0.62 else 'B')
    # fallen burnt beam across the floor near the door
    for k in range(70):
        x = 430 + k; y = 205 + k // 7
        for t in range(6):
            yy = y + t
            if 0 <= yy < H:
                g[yy][x] = 'C' if t in (0,) else ('D' if t > 3 else 'n')
        if k % 9 == 4:
            g[y + 2][x] = 'q'
    # --- ding (bronze tripod cauldron) against the wall, centre
    ding = [
        '......rr................rr......',
        '.....rsst..............rsst.....',
        '.....st.u..............st.u.....',
        '..rrrrrrrrrrrrrrrrrrrrrrrrrrrr..',
        '.rsssssssssssssssssssssssssssstu',
        '.rsttttttttttttttttttttttttttttu',
        '.rsstutsstutsstutsstutsstutsstu.',
        '.rsttttttttttttttttttttttttttttu',
        '.rssstsssssstsssssstssssssttttu.',
        '..rsssssssssssssssssssssssstttu.',
        '..rsssttttttttttttttttttttttttu.',
        '...rssssssssssssssssssssssttuu..',
        '....rsssssssssssssssssssstttu...',
        '.....ussssssssssssssssssttuu....',
        '......uutttttttttttttttuuu......',
        '.......rsu....rsu....rsu........',
        '.......rsu....rsu....rsu........',
        '.......rsu....rsu....rsu........',
        '......rssu...rssu...rssu........',
        '......uuuu...uuuu...uuuu........',
    ]
    DXd, DYd = 288, 92
    for dy, row in enumerate(ding):
        for dx, ch in enumerate(row):
            if ch != '.':
                for sy in range(2 if dy < 15 else 1):
                    yy = DYd + (dy * 2 + sy if dy < 15 else 30 + (dy - 15) * 2)
                    g[yy][DXd + dx * 2] = ch; g[yy][DXd + dx * 2 + 1] = ch
                    if dy >= 15: g[yy + 1][DXd + dx * 2] = ch; g[yy + 1][DXd + dx * 2 + 1] = ch
    # its shadow on the floor (down-right)
    for y in range(DYd + 40, DYd + 46):
        for x in range(DXd + 16, DXd + 76):
            if g[y][x] in 'ab':
                g[y][x] = 'c'
    # --- bronze lamp stands flanking the path (lit points, no real lights)
    for lx in (250, 386):
        rect(g, lx, 92, lx + 3, 150, 't'); rect(g, lx, 92, lx, 150, 'r'); rect(g, lx + 3, 92, lx + 3, 150, 'u')
        rect(g, lx - 6, 148, lx + 9, 153, 't'); rect(g, lx - 6, 148, lx + 9, 148, 'r'); rect(g, lx + 8, 149, lx + 9, 153, 'u')
        rect(g, lx - 7, 88, lx + 10, 92, 's'); rect(g, lx - 7, 88, lx + 10, 88, 'r'); rect(g, lx - 7, 92, lx + 10, 92, 'u')
        for dy, row in enumerate(['..y..', '.yxy.', '.zxz.', 'zyyyz']):
            for dx, ch in enumerate(row):
                if ch != '.': g[83 + dy][lx - 1 + dx] = ch
        for k in range(26):
            for t in range(4):
                x, y = lx + 6 + k, 152 + t // 2 + k // 4
                if g[y][x] in 'ab': g[y][x] = 'c'
    # --- bronze bell rack (bianzhong) on the left
    RX0, RX1, RY = 128, 232, 58
    rect(g, RX0, RY, RX1, RY + 5, 'm'); rect(g, RX0, RY, RX1, RY, 'l'); rect(g, RX0 - 2, RY + 1, RX0 + 1, RY + 4, 'o'); rect(g, RX1 - 1, RY + 1, RX1 + 2, RY + 4, 'o')
    for px in (RX0, RX1 - 5):
        rect(g, px, RY, px + 5, 126, 'm'); rect(g, px, RY, px + 1, 126, 'l')
        rect(g, px - 3, 122, px + 8, 128, 't'); rect(g, px - 3, 122, px + 8, 122, 'r')
    bell = ['..uu..', '.rsst.', '.rsst.', 'rssstu', 'rssttu', 'rsttuu', 'u.uu.u']
    for i, bx in enumerate(range(RX0 + 10, RX1 - 12, 15)):
        sz = 1 if i % 2 else 0
        for dy, row in enumerate(bell):
            for dx, ch in enumerate(row):
                if ch != '.':
                    for e in range(1 + (dy >= 3 and sz)):
                        g[RY + 6 + dy + (dy >= 3) * sz * (dy - 3) + e * 0][bx + dx] = ch
        g[RY + 6][bx + 2] = 'n'
    rect(g, RX0 + 6, 96, RX1 - 6, 99, 'm'); rect(g, RX0 + 6, 96, RX1 - 6, 96, 'l')
    for x in range(RX0 + 10, RX1 - 12, 9):  # lower row of stone chimes (qing)
        for dy, row in enumerate(['jjk', 'ijjk', '.ijk']):
            for dx, ch in enumerate(row):
                if ch != '.': g[100 + dy][x + dx] = ch
    for k in range(60):
        for t in range(5):
            x, y = RX0 + 14 + k, 129 + t // 2 + k // 6
            if g[y][x] in 'ab': g[y][x] = 'c'
    # --- overturned lacquer writing table and scattered bamboo slips (lower left)
    TX, TY = 150, 262
    # table top seen tilted: lacquer slab with vermilion edge, two legs in the air
    for dy in range(12):
        x0 = TX + dy // 2; x1 = TX + 58 + dy // 2
        for x in range(x0, x1):
            g[TY + dy][x] = 'l' if dy < 2 else ('m' if dy < 9 else 'n')
        g[TY + dy][x0] = 'p'; g[TY + dy][x1 - 1] = 'q'
    rect(g, TX + 6, TY - 10, TX + 9, TY, 'm'); rect(g, TX + 6, TY - 10, TX + 6, TY, 'l'); rect(g, TX + 5, TY - 12, TX + 10, TY - 10, 'p')
    rect(g, TX + 48, TY - 10, TX + 51, TY, 'm'); rect(g, TX + 48, TY - 10, TX + 48, TY, 'l'); rect(g, TX + 47, TY - 12, TX + 52, TY - 10, 'p')
    for k in range(60):
        for t in range(4):
            x, y = TX + 8 + k, TY + 12 + t
            if g[y][x] in 'ab': g[y][x] = 'c'
    rs = random.Random(11)
    for i in range(9):  # slips: 2px wide bamboo strips, light top edge, tied pairs
        sx = TX - 20 + rs.randint(0, 110); sy = TY + 22 + rs.randint(0, 34)
        horiz = rs.random() < 0.6
        L = rs.randint(10, 16)
        for t in range(L):
            x, y = (sx + t, sy + t // 6) if horiz else (sx + t // 5, sy + t)
            if 0 <= x < W - 1 and 0 <= y < H - 1:
                g[y][x] = 'r'; g[y + 1][x] = 's'
                if horiz and 0 <= y + 2 < H and g[y + 2][x] in 'ab': g[y + 2][x] = 'c'
            if t % 5 == 2 and 0 <= x < W and 0 <= y < H:
                g[y][x] = 'u'
    # --- free-standing columns in front (they rise out of frame), with floor shadows down-right
    for cx, base in ((70, 292), (556, 300)):
        for y in range(0, base + 1):
            for x in range(cx, cx + 24):
                rel = x - cx
                g[y][x] = 'l' if rel < 4 else ('m' if rel < 17 else 'n')
        rect(g, cx - 3, base - 14, cx + 26, base, 't')
        rect(g, cx - 3, base - 14, cx + 26, base - 14, 'r'); rect(g, cx - 3, base - 13, cx - 2, base, 's')
        rect(g, cx + 23, base - 13, cx + 26, base, 'u')
        rect(g, cx - 3, base - 8, cx + 26, base - 7, 'u')
        rect(g, cx - 2, 150, cx + 25, 157, 'p'); rect(g, cx - 2, 150, cx + 25, 150, 'o')
        rect(g, cx - 2, 156, cx + 25, 157, 'q')
        for k in range(46):
            for t in range(18):
                x, y = cx + 24 + k, base - 6 + t + k // 2
                if 0 <= x < W and 0 <= y < H and g[y][x] in 'abfg':
                    g[y][x] = 'c' if g[y][x] in 'ab' else 'h'
    return g

def flames(frame):
    """Fire through the doorway and licking out of it; 4-frame loop. Transparent elsewhere."""
    g = grid()
    rnd = random.Random(100 + frame)
    DX0, DX1 = 470, 552
    def tongue(x, base, hgt, wid, ph):
        for y in range(base - hgt, base + 1):
            t = (base - y) / hgt
            half = wid * (1 - t) ** 0.8 / 2
            sway = int(round(2 * (t ** 1.5) * ((ph % 4) - 1.5)))
            for xx in range(int(x - half) + sway, int(x + half) + sway + 1):
                if 0 <= xx < W:
                    inner = abs(xx - x - sway) < half * 0.45
                    if t > 0.72:
                        ch = 'z' if not inner else 'y'
                    elif inner and t < 0.45:
                        ch = 'x'
                    elif inner:
                        ch = 'y'
                    else:
                        ch = 'z' if t > 0.2 else 'o'
                    g[y][xx] = ch
    xs = [478, 494, 508, 522, 536, 548]
    for i, x in enumerate(xs):
        hgt = 26 + ((i * 7 + frame * 5) % 4) * 6
        tongue(x, 117, hgt, 13, frame + i)
    # small fires on the fallen beam
    for i, x in enumerate((446, 470, 488)):
        tongue(x, 208 + (x - 430) // 7, 9 + ((frame + i) % 3) * 3, 7, frame + i * 2)
    # smoke: one band under the ceiling, out of the door and thinning to the left; lower edge rolls 2 px per frame
    import math
    for x in range(230, W):
        t = (x - 230) / (W - 230)
        depth = int(6 + 26 * t ** 1.3 + 4 * math.sin(x / 9.0 + frame * 1.6) + 3 * math.sin(x / 23.0 - frame))
        for y in range(14, 14 + max(0, depth)):
            if 0 <= y < H and g[y][x] == '.':
                g[y][x] = 'B' if (y - 14) < depth * 0.55 else 'A'
        if 446 < x < 560:
            top = 14 + depth
            for y in range(top, top + int(8 * math.sin((x - 446) / 114 * math.pi))):
                if y < 118 and g[y][x] == '.':
                    g[y][x] = 'A' if (y + x // 3) % 3 else 'B'
    # embers drifting up-left
    for k in range(14):
        ex = 480 + (k * 37) % 120 - frame * 2 - k
        ey = 200 - (k * 29) % 150 - frame * 3
        if 0 <= ex < W and 0 <= ey < H and g[ey][ex] == '.':
            g[ey][ex] = 'y' if k % 3 else 'x'
    return g

def to_img(g, pal):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = im.load()
    for y in range(H):
        for x in range(W):
            ch = g[y][x]
            if ch != '.':
                hx = pal[ch]
                px[x, y] = tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    return im

if __name__ == '__main__':
    hg = hall()
    fr = [flames(f) for f in range(4)]
    json.dump({'pal': PAL, 'hall': [''.join(r) for r in hg], 'fire': [[''.join(r) for r in f] for f in fr]},
              open('/home/claude/work/hall_rows.json', 'w'))
    im = to_img(hg, PAL)
    im.alpha_composite(to_img(fr[0], PAL))
    im.save('/home/claude/work/hall_prev1.png')
    print('ok')
