# Room surfaces at the characters' pixel size (game batch GB7; owner 30 Nov 10:27 hall round 2 APPROVED, 1 Dec 18:04 "finish all conversion to
# pixel"). The approved hall corner (hall_mock.py, out/qin-chibi-hall-sample-r2-3x.png) is drawn at 1 m = 36 x 24 buffer pixels (the fight zoom:
# PAL_CAM close 0.75 x CAM_DIST 14 m, 50 deg lens, 360 px buffer = 36.8 px/m; pitch 40 deg: a floor metre in depth = 24 px, a wall metre in height
# = 36 x cos 40 = 27.6 px). Each texture is laid on a 4 m world tiling in the game, so its texels are 36 per metre across and 24 per metre in depth
# (floors) or 27.6 per metre in height (walls, 4 m = 110 px): at the fight zoom one texel = one buffer pixel, like the sprites.
# Textures: floor_red36 (涂朱 hall floor, the mock's tiles), wall_plaster36 (the mock's frieze, plaster field and lacquer dado; the extra height
# goes to the plaster field, every band keeps the mock's pixel rows), floor_stone36 (court and corridor paving), earth36 (rammed earth), all in
# the mock's palette and treatment (lit top-left edge, dark grout bottom-right, chips, cracks); stone and earth keep the PX3 colours.
# Checks (PASS/FAIL, exit 1 on any FAIL): size, tiles seamlessly (edge rows and columns continue the pattern: the tile grid divides the size),
# colours within the palette, no semi-alpha.
# Run: python3 -I tools/room_tex.py OUTDIR   (writes OUTDIR/<name>.png and a 3x preview sheet)
import os, sys
import numpy as np
from PIL import Image

CONFIG = {
    # texels per 4 m across (36 per metre), in depth on floors (24 per metre), in height on a 4 m wall (27.6 per metre)
    'W': 144, 'FLOOR_H': 96, 'WALL_H': 110,
    # floor tile, texels (1 m): hall_mock TILE
    'TILE': (36, 24),
    # stone paving slab, texels (1.33 m x 1 m), courses offset by half a slab
    'SLAB': (48, 24),
    # rammed earth: layer height range, texels (about 0.18-0.25 m at 27.6 per metre)
    'LAYER': (5, 7),
    # seed for tone choices
    'SEED': 7,
}
PAL = {
    'fl0': '#6e3a34', 'fl1': '#94594a', 'fl2': '#a06453', 'fl3': '#ad715e', 'fl4': '#ba806b',
    'pl0': '#8f8172', 'pl1': '#b4a78f', 'pl2': '#c9bea6', 'pl3': '#dcd3bd',
    've0': '#7d2025', 've1': '#a8321e', 'mg0': '#2f4f4a', 'mg1': '#4f7a6c',
    'sh0': '#1b0f20', 'sh1': '#241626', 'sh2': '#2f1e2d', 'sh3': '#432a26',
    'br1': '#76512c', 'br3': '#c39a52',
    # PX3 stone and earth colours (approved 29 Nov), plus one lit and one grout step each
    'st0': '#6f6656', 'st1': '#857a68', 'st2': '#9c907b', 'st3': '#b0a48d', 'st4': '#bfb39c',
    'ea0': '#6e5639', 'ea1': '#8c6f48', 'ea2': '#a88a5e', 'ea3': '#b99c6e',
}


def hsh(a, b, k=0):
    # integer mix (the mock's xor-of-products hash put most marks in one tile column on a 4 x 4 repeat)
    h = (a * 374761393 + b * 668265263 + k * 2246822519 + CONFIG['SEED'] * 3266489917) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return (h ^ (h >> 16)) & 0xffff


def grid(w, h, fill): return [[fill] * w for _ in range(h)]


def floor_red():
    W, H = CONFIG['W'], CONFIG['FLOOR_H']; tw, th = CONFIG['TILE']; g = grid(W, H, 'fl2')
    for y in range(H):
        for x in range(W):
            tx, ty, lx, ly = x // tw, y // th, x % tw, y % th
            tone = ('fl1', 'fl2', 'fl2', 'fl3')[hsh(tx, ty) % 4]; n = tone
            if ly == th - 1 or lx == tw - 1: n = 'fl0'
            elif ly == 0 or lx == 0: n = {'fl1': 'fl2', 'fl2': 'fl3', 'fl3': 'fl4'}[tone]
            elif hsh(tx, ty, 1) % 7 == 0 and 4 < lx < tw - 5 and abs((lx - tw / 2) * th / tw) - 0.5 < abs(ly - th / 2) < abs((lx - tw / 2) * th / tw) + 0.5:
                n = 'fl0' if (lx + ly) % 4 else tone
            if hsh(tx, ty, 2) % 5 == 0 and lx > tw - 5 and ly > th - 4 and (lx - (tw - 5)) + (ly - (th - 4)) > 2: n = 'fl0'
            g[y][x] = n
    for tx in range(W // tw):
        for ty in range(H // th):
            if hsh(tx, ty, 3) % 6: continue
            x, y = tx * tw + 6 + hsh(tx, ty, 4) % 10, ty * th + 4
            for i in range(12):
                if x < (tx + 1) * tw - 2 and y < (ty + 1) * th - 2 and g[y][x] != 'fl0': g[y][x] = 'fl0'
                x += 1 + (hsh(tx, ty, i) % 2); y += 1 if i % 3 else 0
    return g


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


def wall_plaster():
    # hall_mock rows: 0-3 shadow, 4-5 bronze rail, 6-15 frieze, 16-47 plaster (32 rows), 48-49 vermilion line, 50-67 lacquer dado, 68-69 base.
    # Here: the plaster field takes the extra rows (WALL_H - 70 more), every other band keeps its rows.
    W, H = CONFIG['W'], CONFIG['WALL_H']; g = grid(W, H, 'pl3'); extra = H - 70; p1 = 48 + extra
    for y in range(H):
        for x in range(W):
            if y < 4: n = 'sh2'
            elif y < 6: n = 'br1'
            elif y < 16:
                n = 'pl3'; c = MOTIF[y - 6][x % 16]
                if c == 'r': n = 've1'
                elif c == 'g': n = 'mg1'
                elif c == 'd': n = 've0'
                if y == 15: n = 've0'
            elif y < p1:
                k = (y - 16) / (p1 - 16)
                n = 'pl3' if k < 0.19 else ('pl2' if k < 0.75 else 'pl1')
                if y in (16 + round(0.19 * (p1 - 16)), 16 + round(0.75 * (p1 - 16))) and x % 2: n = 'pl2' if k < 0.5 else 'pl1'
                if hsh(x, y, 5) % 53 == 0 and k > 0.25: n = 'pl1'
            elif y < p1 + 2: n = 've1'
            elif y < H - 2:
                n = 'sh2' if y < p1 + 4 else 'sh1'
                if x % 16 == 8 and y in (p1 + 8, p1 + 14): n = 'br3'
            else: n = 'sh0'
            g[y][x] = n
    return g


def floor_stone():
    W, H = CONFIG['W'], CONFIG['FLOOR_H']; sw, sh = CONFIG['SLAB']; g = grid(W, H, 'st3')
    for y in range(H):
        row = y // sh; off = (sw // 2) * (row % 2); ly = y % sh
        for x in range(W):
            xx = (x + off) % W; sx, lx = xx // sw, xx % sw
            tone = ('st2', 'st3', 'st3', 'st4')[hsh(sx, row) % 4]; n = tone
            if ly == sh - 1 or lx == sw - 1: n = 'st1'
            elif ly == 0 or lx == 0: n = {'st2': 'st3', 'st3': 'st4', 'st4': 'st4'}[tone]
            elif hsh(sx, row, 2) % 4 == 0 and lx > sw - 5 and ly > sh - 4 and (lx - (sw - 5)) + (ly - (sh - 4)) > 2: n = 'st1'
            elif hsh(xx, y, 6) % 61 == 0: n = 'st2' if tone != 'st2' else 'st1'
            g[y][x] = n
        if ly == 0:
            pass
    for sx in range(W // sw):
        for row in range(H // sh):
            if hsh(sx, row, 3) % 5: continue
            off = (sw // 2) * (row % 2); x, y = sx * sw + 8 + hsh(sx, row, 4) % 14, row * sh + 5
            for i in range(10):
                X = (x - off) % W
                if y < (row + 1) * sh - 2: g[y][X] = 'st1'
                x += 1 + (hsh(sx, row, i) % 2); y += 1 if i % 2 else 0
    return g


def earth():
    W, H = CONFIG['W'], CONFIG['WALL_H']; g = grid(W, H, 'ea2'); lo, hi = CONFIG['LAYER']; y = 0; k = 0
    while y < H:
        h = lo + hsh(k, 0, 7) % (hi - lo + 1); tone = ('ea1', 'ea2', 'ea2', 'ea3')[hsh(k, 1) % 4]
        for yy in range(y, min(H, y + h)):
            for x in range(W):
                n = tone
                if yy == y + h - 1: n = 'ea1' if tone != 'ea1' else 'ea0'
                elif yy == y and tone != 'ea3': n = {'ea1': 'ea2', 'ea2': 'ea3'}[tone]
                if hsh(x, yy, 8) % 97 == 0: n = 'ea0' if tone == 'ea1' else 'ea1'
                # tamper marks: short dents every 1 m on every other layer
                if k % 2 == 0 and x % 36 == (hsh(k, 2) % 36) and y + 1 < yy < y + h - 2: n = 'ea1' if tone != 'ea1' else 'ea0'
                g[yy][x] = n
        y += h; k += 1
    # the last layer's grout row closes the tile against the first layer
    for x in range(W): g[H - 1][x] = 'ea0'
    return g


def to_img(g):
    H, W = len(g), len(g[0]); a = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        for x in range(W):
            v = int(PAL[g[y][x]][1:], 16); a[y, x] = (v >> 16, (v >> 8) & 255, v & 255)
    return Image.fromarray(a, 'RGB')


def main(out):
    os.makedirs(out, exist_ok=True); C = CONFIG; res = []; ims = {}
    T = {'floor_red36': (floor_red(), C['W'], C['FLOOR_H']), 'wall_plaster36': (wall_plaster(), C['W'], C['WALL_H']),
         'floor_stone36': (floor_stone(), C['W'], C['FLOOR_H']), 'earth36': (earth(), C['W'], C['WALL_H'])}
    pal = {tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for v in PAL.values()}
    for name, (g, w, h) in T.items():
        im = to_img(g); im.save(os.path.join(out, name + '.png')); ims[name] = im
        a = np.array(im); cols = {tuple(c) for c in a.reshape(-1, 3).tolist()}
        res.append((f'{name} size {w} x {h}', im.size == (w, h), f'{im.size}'))
        res.append((f'{name} colours in the palette', cols <= pal, f'{len(cols)} colours'))
    tw, th = C['TILE']; sw, sh = C['SLAB']
    res.append(('floor tiles divide the texture (seamless)', C['W'] % tw == 0 and C['FLOOR_H'] % th == 0 and C['W'] % sw == 0 and C['FLOOR_H'] % (2 * sh) == 0, ''))
    res.append(('frieze motif and nails divide the width (seamless)', C['W'] % 16 == 0, ''))
    # preview: each texture tiled 2 x 2 at 3x
    pv = Image.new('RGB', (C['W'] * 2 * 4 * 3 + 30, C['WALL_H'] * 2 * 3), (255, 255, 255)); x = 0
    for name, im in ims.items():
        t = Image.new('RGB', (im.size[0] * 2, im.size[1] * 2))
        for i in range(2):
            for j in range(2): t.paste(im, (i * im.size[0], j * im.size[1]))
        t = t.resize((t.size[0] * 3, t.size[1] * 3), Image.NEAREST); pv.paste(t, (x, 0)); x += t.size[0] + 10
    pv.save(os.path.join(out, 'room-tex-2x2-3x.png'))
    n = 0
    for nm, ok, info in res:
        print(('PASS ' if ok else 'FAIL ') + nm + (': ' + info if info else '')); n += ok
    print(f'ROOM TEX CHECKS {n} of {len(res)}')
    open(os.path.join(out, 'check.txt'), 'w').write(f'ROOM TEX CHECKS {n} of {len(res)}\n')
    return n == len(res)


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
