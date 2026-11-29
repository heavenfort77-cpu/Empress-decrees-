# Assassin hero sprite, 32x48, hand-placed rows (no outline: klad adds it).
# Usage: python3 hero.py  -> hero_rows.json (rows + legend) and hero_flat.png preview
import json, sys
from PIL import Image

W, H = 32, 48
PAL = {
    'K': '#1e1620',  # outline
    'A': '#9aa8bd', 'R': '#6e7c95', 'Q': '#4d5772', 'D': '#343a52',  # robe grey-blue
    'C': '#e6dcc4', 'c': '#b8aa8e',  # cream collar / bindings
    'V': '#c4492f', 'v': '#96322a', 'X': '#64221f',  # vermilion sash
    'J': '#4a4558', 'H': '#2e2a38', 'h': '#201c28',  # hair
    'S': '#f0d2b4', 's': '#d8ae90', 'z': '#b8876c', 'b': '#d6907e',  # skin, blush
    'I': '#2a1c22', 'L': '#f4f0e6',  # iris, catchlight
    'Y': '#e2c98e', 'y': '#bc9a5e', 'G': '#7b633c',  # scroll, bronze
    'M': '#dfe4ec', 'm': '#8f99aa',  # dagger steel
    'T': '#4a4656', 't': '#353240',  # trousers
    'F': '#3a3040', 'f': '#2a2230',  # boots
}

def base():
    g = [['.'] * W for _ in range(H)]
    def put(y, x, s):
        for i, ch in enumerate(s):
            if ch != ' ':
                g[y][x + i] = ch
    return g, put

def draw(breath=0):
    g, put0 = base()
    DY = 2
    def put(y, x, sg):
        for i, ch in enumerate(sg):
            if ch != ' ':
                g[y + DY][x + i] = ch
    o = breath  # 1 = inhale: head, chest, arms and scroll up one row; sash and below planted
    up = [
        (1, 15, 'AR'), (2, 14, 'AARQ'), (3, 14, 'VVvX'),
        (4, 12, 'JHHHHhh'), (4, 19, 'vX'),
        (5, 11, 'JJHHHHHhh'), (5, 20, 'vX'),
        (6, 10, 'JHHHHHHHhhh'), (6, 21, 'vX'),
        (7, 9, 'JHHHHHHHHhhh'), (8, 9, 'H'),
        (8, 10, 'HSSSSSSHHhh'),
        (9, 10, 'ShKSKhsHHhh'),
        (10, 10, 'SILSILszHhh'),
        (11, 10, 'SSSzSsszHhh'),
        (12, 10, 'SSSzzssHhh'),
        (13, 11, 'SSSssHh'),
        # torso with wide sleeves; seam Q between left arm and chest
        (16, 8, 'AARRRCCcRRQQQ'),
        (17, 7, 'AAARQRRCcRRQQQD'),
        (18, 7, 'AARRQARRCcRQQQD'),
        (19, 6, 'AAARRQARRRCcQQQD'),
        (20, 6, 'AARRRQARRRRCQQD'),
        (21, 6, 'AARRRQARRRRRQQD'),
        (22, 6, 'ARRRRQARRRRRQQD'),
        (23, 6, 'ARRRRQARRRRQQQD'),
        (24, 5, 'ARRRRQQARRRRQQQD'),
        (25, 5, 'QQQQQDQARRRQQQD'),
        # scroll under the right arm, dagger tip out of its end
        (20, 15, 'YYYYYYYYYYYG'), (21, 15, 'yyyyyyyyyyyGY'), (22, 15, 'yyyyyyyyyyyGy'), (23, 15, 'GGGGGGGGGGGG'),
        (21, 28, 'MM'), (22, 28, 'm'),
        # right upper arm and forearm over the scroll
        (17, 21, 'D'), (18, 21, 'QD'), (19, 21, 'QD'), (20, 20, 'QQD'),
        (21, 16, 'Ss'), (21, 18, 'RQQQQD'), (22, 16, 'sz'), (22, 18, 'QQQQDD'),
        # scarf round the neck
        (14, 10, 'CCCCCCccQ'), (15, 11, 'CCCccQQ'),
    ]
    for y, x, sg in up:
        put(y - o, x, sg)
    # scarf tail flies right and lags the breath by a frame
    tl = o
    for y, x, sg in [(14, 19, 'Cc'), (15, 18, 'CCcQ'), (16 - tl, 21, 'CcQ'), (17 - tl, 23, 'cQ'), (18 - tl, 24, 'Q')]:
        put(y - o, x, sg)
    if o:  # chest stretches by a row instead of opening a gap above the sash
        put(25, 5, 'QQQQQDQARRRQQQD')
    # hand at the left cuff, sash
    put(26, 6, 'Ss'); put(27, 6, 'sz')
    put(26, 10, 'VVVVVVvvvX'); put(27, 10, 'vvvvvvXXXX')
    # back leg (two steps darker), drawn before the skirt
    for y, x, sg in [(32, 14, 'tt'), (33, 14, 'tt'), (34, 15, 'ttt'), (35, 15, 'ttt'), (36, 16, 'tttf'), (37, 16, 'tttf'),
                     (38, 17, 'tttf'), (39, 17, 'tttf'), (40, 18, 'ttff'), (41, 18, 'cccc'), (42, 18, 'fffff'),
                     (43, 18, 'ffffff'), (44, 18, 'ffffff')]:
        put(y, x, sg)
    # skirt, split at the front
    for y, x, sg in [(28, 10, 'AARRRRRRQQQD'), (29, 10, 'AARRRRRRRQQQD'), (30, 9, 'AARRRRQRRRQQQD'), (31, 9, 'AARRRRQRRRRQQQD'),
                     (32, 8, 'AARRRQ  RRRRQQQD'), (33, 7, 'AARRRQ   ARRQQQD'), (34, 7, 'AARRQ     ARRQQD'),
                     (35, 6, 'vvvvvX      vvvvXX')]:
        put(y, x, sg)
    # sash tails over the skirt; swing one px on the exhale
    sw = 1 - o
    for y, x, sg in [(28, 12, 'Vv'), (29, 12, 'Vv'), (30, 11 + sw, 'Vv'), (31, 11 + sw, 'vX'), (32, 11 + sw, 'v')]:
        put(y, x, sg)
    # front leg forward-left
    for y, x, sg in [(36, 7, 'TTTt'), (37, 6, 'TTTt'), (38, 6, 'TTTt'), (39, 5, 'TTTt'), (40, 5, 'TTTt'), (41, 5, 'CCCc'),
                     (42, 4, 'FFFFf'), (43, 3, 'FFFFFf'), (44, 3, 'FFFFFf')]:
        put(y, x, sg)
    return g

def to_png(g, path, scale=1):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            ch = g[y][x]
            if ch != '.':
                hx = PAL[ch]
                im.putpixel((x, y), tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    im.resize((W * scale, H * scale), Image.NEAREST).save(path)

if __name__ == '__main__':
    frames = [draw(0), draw(1)]
    json.dump({'pal': PAL, 'frames': [[''.join(r) for r in f] for f in frames]}, open('/home/claude/work/hero_rows.json', 'w'))
    sheet = Image.new('RGBA', (W * 2 * 8 + 8, H * 8), (60, 50, 50, 255))
    for i, f in enumerate(frames):
        to_png(f, '/tmp/f.png', 8)
        sheet.paste(Image.open('/tmp/f.png'), (i * (W * 8 + 8), 0), Image.open('/tmp/f.png'))
    sheet.save('/home/claude/work/hero_flat8.png')
    print('ok')
