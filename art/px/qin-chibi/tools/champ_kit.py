# Qin Chibi Court: champions built from the owner's own PixelLab pixels (owner 30 Nov 11:4x: "Reuse my sprites' pixels").
# Body = the 墨甲 sprite with its materials remapped per school, slimmed, crossbow limbs removed.
# Head = the DG sprite's head: face kept, hair repainted as a lacquer helmet, topknot and cord removed.
# New parts drawn in code per school: helmet crest (法: the 獬豸 horn) and weapon (法: a straight jian).
# Run: python3 champ_kit.py SCHOOL PIXELLAB_CHARACTERS_DIR OUTDIR
import sys, os, math, colorsys
import numpy as np
from PIL import Image

# ===== CONFIG =====
CONFIG = {
    # rows of the DG head taken (0 .. HEAD_ROWS-1); the scarf starts below
    'HEAD_ROWS': 27,
    # how far the head sinks into the collar, pixels (gives the crest its headroom)
    'HEAD_SINK': 3,
    # half width of the column band the head owns on the body, pixels (shoulder plates outside it stay)
    'HEAD_BAND': 12,
    # opening radius that removes thin crossbow limbs sticking out of the body, pixels
    'LIMB_OPEN': 2,
    # hair width (pixels) at which the skull starts; narrower rows above it are the topknot and are removed
    'SKULL_W': 17,
    # ink colour
    'INK': (0, 1, 5),
}
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
RAMPS = {
    'lac':    ['#110d19', '#1b0f20', '#241626', '#2f1e2d', '#36232c', '#4b4561', '#705265'],
    'cloth':  ['#57546d', '#81809b', '#888d99', '#aeb2b7', '#c5c8cb', '#dcd3bd'],
    'silver': ['#3c364f', '#57546d', '#81809b', '#8c97a7', '#aeb2b7', '#cbd2e4', '#eff3f4'],
    'bronze': ['#5e3d27', '#76512c', '#97723d', '#c19348', '#f1c76c'],
}
ORDER = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
# Per school: which ramp each 墨甲 material becomes, columns removed to slim the body (offsets from the centre), crest and weapon.
SCHOOLS = {
    'fa': dict(title='法甲 廷尉', plate='lac', metal='silver', cloth='cloth', helm='lac', band='silver',
               slim=(-12, -6, 6, 12), crest='horn', weapon='jian'),
}

def group(c):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
    if v < 0.13: return 'ink'
    if s < 0.18: return 'grey'
    if 0.02 < h < 0.09 and v > 0.75 and s < 0.55: return 'skin'
    if h < 0.03 or h > 0.9: return 'cloth' if (s > 0.55 and v > 0.4) else 'plate'
    if h < 0.095: return 'cloth' if (s > 0.75 and v > 0.7) else 'plate'
    if h < 0.17: return 'metal'
    if 0.5 < h < 0.7: return 'blue'
    return 'dark'

def lum(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def remap(a, mask, which):
    # each material keeps its own light-to-dark order: colours are ranked by brightness, weighted by pixel count, onto the new ramp
    out = a.copy(); px = {}
    for y, x in zip(*np.where(mask)):
        c = tuple(int(v) for v in a[y, x, :3]); g = group(c)
        if g in which: px.setdefault(g, {}).setdefault(c, 0); px[g][c] += 1
    table = {}
    for g, cols in px.items():
        ramp = RAMPS[which[g]]; tot = sum(cols.values()); acc = 0
        for c in sorted(cols, key=lum):
            table[c] = hx(ramp[min(len(ramp) - 1, int((acc + cols[c] / 2) / tot * len(ramp)))]); acc += cols[c]
    for y, x in zip(*np.where(mask)):
        c = tuple(int(v) for v in a[y, x, :3])
        if c in table: out[y, x, :3] = table[c]
    return out

def erode(m, r):
    for _ in range(r):
        n = m.copy(); n[1:] &= m[:-1]; n[:-1] &= m[1:]; n[:, 1:] &= m[:, :-1]; n[:, :-1] &= m[:, 1:]; n[0] = n[-1] = False; n[:, 0] = n[:, -1] = False; m = n
    return m
def dilate(m, r):
    for _ in range(r):
        n = m.copy(); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; m = n
    return m
def opened(m, r): return dilate(erode(m, r), r) & m

def body_from_mo(mo, S):
    a = mo.copy(); al = a[..., 3] > 0
    rows = np.where(al.any(1))[0]; top = int(rows.min())
    neck = top + 24                                              # the head is about 40% of the height
    cx = int(round(np.where(al[neck + 2:neck + 10])[1].mean()))
    keep = opened(al, CONFIG['LIMB_OPEN'])                        # drop thin crossbow limbs, bolts and string
    a[~keep] = 0
    hb = CONFIG['HEAD_BAND']
    for y in range(0, neck + 1):                                  # remove the old helmet and mask; shoulder plates beside the head stay
        for x in range(64):
            if y < neck - 4 or abs(x - cx) <= hb: a[y, x] = 0
    sh = np.where((a[neck - 3:neck + 9, :, 3] > 0).any(0))[0]     # shoulder width: nothing below may stick out past it (the crossbow did)
    lo, hi = int(sh.min()), int(sh.max())
    a[neck + 9:, :lo] = 0; a[neck + 9:, hi + 1:] = 0
    k2 = opened(a[..., 3] > 0, 1); a[~k2] = 0
    a = remap(a, a[..., 3] > 0, {'plate': S['plate'], 'metal': S['metal'], 'cloth': S['cloth']})
    for off in sorted(S['slim'], key=lambda o: -abs(o)):          # slim the build: take out columns, outer ones first
        c = cx + off
        if off < 0: a[neck - 7:, 1:c + 1] = a[neck - 7:, 0:c].copy(); a[neck - 7:, 0] = 0
        else: a[neck - 7:, c:63] = a[neck - 7:, c + 1:64].copy(); a[neck - 7:, 63] = 0
    return a, neck, cx

def head_from_dg(dg, S):
    H = CONFIG['HEAD_ROWS']; a = np.zeros_like(dg); a[:H] = dg[:H]
    al = a[..., 3] > 0
    g = np.full((64, 64), '', object); val = np.zeros((64, 64)); sat = np.zeros((64, 64))
    for y, x in zip(*np.where(al)):
        c = tuple(int(v) for v in a[y, x, :3]); g[y, x] = group(c); h, sat[y, x], val[y, x] = colorsys.rgb_to_hsv(*[v / 255 for v in c])
    skin = g == 'skin'
    face = dilate(skin, 2) & al                                   # face zone: skin plus the eyes, brows and mouth inside it
    scarf = al & ~face & (sat < 0.2) & (val > 0.45)               # the white mourning scarf
    cord = al & ~face & (g == 'cloth')                            # the red hair cord
    hair = al & ~face & ~scarf & ~cord
    # the topknot: rows above the skull, where the hair is still narrow
    wid = hair.sum(1); rows = np.where(wid > 0)[0]
    skull = next((y for y in rows if wid[y] >= CONFIG['SKULL_W']), rows.min())
    hair[:skull] = False
    hair = dilate(erode(hair, 1), 1) & hair | (hair & dilate(face, 1))   # drop single-pixel strands, keep the hairline
    a[al & ~face & ~hair] = 0
    a = remap(a, hair & (g != 'ink'), {'plate': S['helm'], 'dark': S['helm'], 'blue': S['band'], 'metal': S['helm'], 'cloth': S['helm'], 'grey': S['helm']})
    # brow band: in every face column the two helmet pixels above the highest skin pixel become the band metal (lit from the upper left)
    ramp = RAMPS[S['band']]
    for x in range(64):
        col = np.where(skin[:, x])[0]
        if not len(col): continue
        y = int(col.min()) - 1; n = 0
        while y >= 0 and n < 2:
            if hair[y, x]: a[y, x, :3] = hx(ramp[5 - n * 2 - (x % 4 == 3)]); n += 1
            y -= 1
    # holes left inside the helmet (where the cord was) are closed with the helmet's mid tone
    m = a[..., 3] > 0
    out_bg = np.zeros_like(m); out_bg[0] = ~m[0]; out_bg[:, 0] = ~m[:, 0]; out_bg[:, -1] = ~m[:, -1]
    for _ in range(70): out_bg = dilate(out_bg, 1) & ~m
    hole = ~m & ~out_bg; hole[H:] = False
    a[hole, :3] = hx(RAMPS[S['helm']][2]); a[hole, 3] = 255; hair = hair | hole
    m = a[..., 3] > 0
    ys, xs = np.where(m)
    return a, int(ys.min()), int(ys.max()), float(xs[ys > ys.max() - 12].mean()), hair

def stamp(dst, src, dx, dy):
    for y, x in zip(*np.where(src[..., 3] > 0)):
        yy, xx = y + dy, x + dx
        if 0 <= yy < 64 and 0 <= xx < 64: dst[yy, xx] = src[y, x]

def line(img, p0, p1, w, ramp, taper=True):
    n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1])) * 2) + 1
    for i in range(n + 1):
        t = i / n; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        ww = max(1, int(round(w * (1 - 0.6 * t)))) if taper else w
        for k in range(ww):
            xx, yy = int(round(x)) + k - ww // 2, int(round(y))
            if 0 <= yy < 64 and 0 <= xx < 64:
                img[yy, xx, :3] = hx(ramp[min(len(ramp) - 1, (len(ramp) - 1) - k * 2 if ww > 1 else len(ramp) - 2)]); img[yy, xx, 3] = 255

def inked(part):
    a = part[..., 3] > 0; ol = dilate(a, 1) & ~a
    out = part.copy(); out[ol, :3] = CONFIG['INK']; out[ol, 3] = 255
    return out

def build(school, mo, dg, k):
    S = SCHOOLS[school]; yaw = math.radians(45 * k); fx, fy = math.sin(yaw), math.cos(yaw)      # facing on screen: x right, y toward the viewer
    body, neck, cx = body_from_mo(mo, S)
    head, htop, hbot, hcx, dome = head_from_dg(dg, S)
    dy = neck + CONFIG['HEAD_SINK'] - (CONFIG['HEAD_ROWS'] - 1); dx = int(round(cx - hcx))
    out = np.zeros_like(body)
    # weapon: 法 jian, straight double-edged blade, point down and forward from the right hand
    rx, ry = -fy, fx                                              # the character's right on screen (x), and its depth (toward the viewer > 0)
    hand = (cx + rx * 13 + fx * 2, neck + 21 + ry * 2)
    ground = int(np.where((mo[..., 3] > 0).any(1))[0].max())
    tip = (hand[0] + rx * 2 + fx * 7, min(hand[1] + 15, ground - 1))
    wpn = np.zeros_like(body)
    if S['weapon'] == 'jian':
        line(wpn, hand, tip, 2, RAMPS['silver'])
        line(wpn, (hand[0] - 2, hand[1]), (hand[0] + 2, hand[1]), 1, RAMPS['bronze'], taper=False)
        line(wpn, (hand[0], hand[1] - 4), (hand[0], hand[1] - 1), 1, RAMPS['lac'], taper=False)
    wpn = inked(wpn)
    if ry < -0.3: stamp(out, wpn, 0, 0)                           # far-side hand: the blade goes behind the body
    stamp(out, body, 0, 0)
    if ry >= -0.3: stamp(out, wpn, 0, 0)
    # crest: 獬豸 horn rising from the brow and hooking forward (drawn before the head when it sits on the far side)
    crest = np.zeros_like(body)
    dys, dxs = np.where(dome)
    dtop = int(dys.min()) + dy; dcx = float(dxs.mean()) + dx
    base = (dcx + fx * 5, dtop + (3 if fy >= -0.3 else 0))
    mid = (base[0] + fx * 1, max(2, base[1] - 6)); tipc = (mid[0] + fx * 4, max(1, mid[1] - 2 + abs(fx) * 1))
    if S['crest'] == 'horn':
        line(crest, base, mid, 3, RAMPS['bronze'], taper=False); line(crest, mid, tipc, 2, RAMPS['bronze'])
    crest = inked(crest)
    if fy < -0.3: stamp(out, crest, 0, 0)
    hd = np.zeros_like(body); stamp(hd, head, dx, dy)
    stamp(out, hd, 0, 0)
    if fy >= -0.3: stamp(out, crest, 0, 0)
    # close the outline: every edge pixel of the figure becomes ink unless it already is dark
    al = out[..., 3] > 0; edge = al & ~erode(al, 1)
    for y, x in zip(*np.where(edge)):
        if lum(out[y, x, :3]) > 28: out[y, x, :3] = CONFIG['INK']
    # drop specks not attached to the figure
    seen = np.zeros_like(al); ys, xs = np.where(al); st = [(int(ys[len(ys) // 2]), int(xs[len(xs) // 2]))]; seen[st[0]] = True
    while st:
        y, x = st.pop()
        for ddy in (-1, 0, 1):
            for ddx in (-1, 0, 1):
                yy, xx = y + ddy, x + ddx
                if 0 <= yy < 64 and 0 <= xx < 64 and al[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
    out[~seen] = 0
    return out

def measure(a):
    al = a[..., 3] > 0; ys, xs = np.where(al); key = (a[..., 0].astype(int) << 16) | (a[..., 1].astype(int) << 8) | a[..., 2]; key[~al] = -1
    single = sum(1 for y, x in zip(ys, xs) if not any(0 <= y + dy < 64 and 0 <= x + dx < 64 and key[y + dy, x + dx] == key[y, x] for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))))
    runs = []
    for y in range(64):
        i = 0
        while i < 64:
            if key[y, i] < 0: i += 1; continue
            j = i
            while j < 64 and key[y, j] == key[y, i]: j += 1
            runs.append(j - i); i = j
    edge = al & ~erode(al, 1); ink = sum(1 for y, x in zip(*np.where(edge)) if lum(a[y, x, :3]) <= 28)
    return dict(h=int(ys.max() - ys.min() + 1), w=int(xs.max() - xs.min() + 1), low=int(ys.max()), top=int(ys.min()), colours=len(set(key[al].tolist())),
                single=100 * single / al.sum(), run=float(np.mean(runs)), ink=100 * ink / max(1, edge.sum()), semi=int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum()))

def main(school, chars, out):
    os.makedirs(out, exist_ok=True)
    strip = np.zeros((64, 512, 4), np.uint8); bad = 0
    for k, d in enumerate(ORDER):
        mo = np.array(Image.open(os.path.join(chars, 'Idle_2/Idle/rotations', d + '.png')).convert('RGBA'))
        dg = np.array(Image.open(os.path.join(chars, 'Idle/Idle/rotations', d + '.png')).convert('RGBA'))
        s = build(school, mo, dg, k); strip[:, k * 64:(k + 1) * 64] = s; m = measure(s); m0 = measure(mo)
        f = []
        if not 56 <= m['h'] <= 63: f.append('height')
        if m['low'] != m0['low']: f.append('feet row')
        if m['top'] == 0: f.append('touches the top')
        if m['ink'] < 94: f.append('outline open')
        if m['semi']: f.append('semi-alpha')
        bad += len(f)
        print(('PASS ' if not f else 'FAIL ') + f"{d}: h {m['h']} w {m['w']} (墨甲 {m0['w']}) colours {m['colours']} single {m['single']:.0f}% run {m['run']:.2f} ink edge {m['ink']:.0f}%" + ('' if not f else '  <- ' + ', '.join(f)))
    Image.fromarray(strip).save(os.path.join(out, f'{school}_kit_8dir_1x.png'))
    return bad == 0

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
