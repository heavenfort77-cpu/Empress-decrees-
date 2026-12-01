# Qin Chibi Court: the champions' basic attacks in all 8 directions, from their pixel sprites (the DG route, dg_attack.py).
# PX43 route (the PX42 erase-and-redraw failed by eye): a champion whose weapon is painted into the sprite (法甲's sword) has the blade FOUND
# in each view (a line read off the sprite, refined to the blade's own axis), cut out of the body, and the painted blade of one view (PIECE)
# is turned about the guard as a pixel-art rotation (4x4 samples per pixel, most common colour), so the swing keeps the painted look.
# The swing is posed in 3D (blade directions as mixes of his facing, his sword side and up) and projected with the sprites' low top-down
# view, so the eight views show one cut: raised on the sword side, cut down across the front, held, recovered. Each blade pixel is drawn
# over the body or hidden behind it by its depth. The head and chest rows lean back, then into the cut (the run's row-shift lean).
# The frames add up to the kit's attack interval in index.html (CONFIG.KITS.<school>.attack.interval). The glyph that flashes on the hit is
# its own effect sheet, drawn over the sprite by the game.
# Run: python3 -I champ_attack.py OUTDIR NAME     NAME = fa (more champions are rows of CHAMPS)
import sys, os, re, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
from move_loops import gif

HERE = os.path.dirname(os.path.abspath(__file__))
# ===== CONFIG =====
CONFIG = {
    # the game file whose kit attack intervals set the swing's length
    'GAME': os.path.join(HERE, '..', '..', '..', '..', 'index.html'),
    # check: the strike frame must change at least this share of the side view's pixels against the frame before (my pick), percent
    'STRIKE_DIFF_MIN': 10,
    # the painted blade is cut from this many pixels past the hand outward (the hand, guard and pommel stay on the body)
    'GRIP_KEEP': 4.0,
    # half-widths of the band around the blade's line used to find its axis (three passes, wide to tight), sprite pixels
    'FIND_R': (3.5, 3.0, 2.6),
    # screen projection of a 3D direction: ground depth and height scales against screen x (ground 24 of 36 px per metre; height is my
    # estimate from the sprites' low top-down view)
    'K_GROUND': 0.667, 'K_UP': 0.9,
    # a blade seen end-on is never drawn shorter than this, pixels
    'MIN_LEN': 8,
    # how far the hand sits toward the sword side, in blade-depth pixels (decides whether the blade passes in front of the body)
    'HAND_SIDE': 6.0,
    # arc smear: only the last part of the sweep is drawn (from this share of the arc); the band is SMEAR_WIDE of the blade's length at
    # its leading end and thins to nothing at its tail; the leading SMEAR_HOT share of the band is the palest steel, the rest a mid steel
    'SMEAR_ARC': 0.35, 'SMEAR_WIDE': 0.4, 'SMEAR_HOT': 0.3,
}
# Screen facing per view (x right, y down), as dg_move8.DIRS.
FACE = {k: v['f'] for k, v in D.DIRS.items()}
# A champion: sprite folder; kit key in index.html; piece = the view whose painted blade is turned for every view; blade = its length in
# 3D, pixels; line = the painted weapon per view as (hand, tip) read off the 64 px sprite (refined in code), or None where it is hidden
# behind the body (the hand is then given as 'hand'); frames: ms, lean (head, chest rows toward the facing), blade direction as weights of
# (facing, sword side, up) or 'rest', smear from the frame before, tag
CHAMPS = {
    # 法甲: bronze sword, melee (docs/SUITS.md "Attack: bronze sword, melee"), his own PixelLab sprite (pixellab/export2)
    'fa': dict(base=os.path.join(HERE, 'kit_bases', 'fa'), kit='fa', piece='south', blade=24,
               line={'south': ((45, 44), (61, 24)), 'south-east': ((41, 40), (54.5, 20)), 'east': None,
                     'north-east': ((18.5, 40), (10, 19)), 'north': ((16, 40), (2.5, 21)), 'north-west': ((20, 42.5), (9.5, 26)),
                     'west': None, 'south-west': ((42, 42.5), (56, 26))},
               hand={'east': (34, 40), 'west': (27, 41)},
               # per-view poses where the shared cut would hide the blade behind him (north views: the cut comes down on the sword side;
               # side views: the far or sheathed hand is not painted, so the wind-up is raised behind the head)
               alt={'north': {'windup': (-0.3, -0.3, 0.9), 'strike': (0.6, 0.6, 0.3), 'hit': (0.5, 0.75, -0.3), 'recover': (0.4, 0.7, 0.2)},
                    'south-east': {'hit': (0.9, -0.2, 0.15)},
                    'north-east': {'strike': (0.4, 0.7, 0.2), 'hit': (0.3, 0.85, -0.35), 'recover': (0.2, 0.8, 0.2)},
                    'east': {'windup': (-0.75, 0.2, 0.65)}, 'west': {'windup': (-0.75, 0.2, 0.65)}},
               # per-view shift of the blade's root for a frame, pixels (only where the hand is not painted)
               lift={'east': {'windup': (-2, -12)}, 'west': {'windup': (2, -12)}},
               frames=[(250, (-1, -1), (-0.35, 0.45, 0.85), False, 'windup'),
                       (60, (2, 1), (0.9, 0.1, 0.25), True, 'strike'),
                       (150, (2, 1), (0.8, -0.7, 0.25), False, 'hit'),
                       (200, (1, 0), (0.7, 0.3, 0.4), False, 'recover'),
                       (140, (0, 0), 'rest', False, 'stand')]),
}

def kit_interval(kit):
    src = open(CONFIG['GAME'], encoding='utf-8').read(); i = src.index('KITS: {'); j = src.index('\n    ' + kit + ': {', i)
    return float(re.search(r'attack: \{[^}]*?interval: ([0-9.]+)', src[j:]).group(1))

def find_blade(base, hand, tip):
    # the painted blade: opaque pixels in a band around the hand-tip line, past GRIP_KEEP; the line is refit to the pixels' own axis
    ys, xs = np.where(base[..., 3] > 0); P = np.stack([xs, ys], 1).astype(float); g = np.array(hand, float); t = np.array(tip, float)
    for r in CONFIG['FIND_R']:
        u = (t - g) / np.linalg.norm(t - g); n = np.array([-u[1], u[0]]); a = (P - g) @ u; c = (P - g) @ n
        m = (np.abs(c) <= r) & (a >= CONFIG['GRIP_KEEP']) & (a <= np.linalg.norm(t - g) + 4)
        Q = P[m]; mu = Q.mean(0); _, v = np.linalg.eigh(np.cov((Q - mu).T)); d = v[:, 1]; d = d if d @ u > 0 else -d
        g = mu + d * ((g - mu) @ d); t = mu + d * ((Q - mu) @ d).max()
    mask = np.zeros(base.shape[:2], bool); mask[ys[m], xs[m]] = True
    u = (t - g) / np.linalg.norm(t - g)
    return mask, g + u * CONFIG['GRIP_KEEP'], u, float(np.linalg.norm(t - g) - CONFIG['GRIP_KEEP'])

def cut(base, mask):
    # the body without its painted blade; the outline comes back where the blade crossed the body's edge
    # the body without its painted blade: after the cut only the largest connected piece stays (loose tip and edge pixels go with the blade)
    out = base.copy(); out[mask] = 0; a = out[..., 3] > 0; lab = np.zeros(a.shape, int); best = (0, 0); k = 0
    for y0, x0 in zip(*np.where(a)):
        if lab[y0, x0]: continue
        k += 1; st = [(y0, x0)]; lab[y0, x0] = k; n = 0
        while st:
            y, x = st.pop(); n += 1
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < 64 and 0 <= xx < 64 and a[yy, xx] and not lab[yy, xx]: lab[yy, xx] = k; st.append((yy, xx))
        best = max(best, (n, k))
    out[lab != best[1]] = 0
    return out

SUB = [(i + 0.5) / 4 - 0.5 for i in range(4)]
def turn_piece(img, body, piece, o, v, depth_of, snap):
    # draw the painted blade (piece = image, mask, origin, axis, length) from o along the screen vector v: every output pixel takes the
    # most common colour of its 4x4 sub-samples mapped back into the piece (stretched along the blade for foreshortening)
    pimg, pmask, po, pu, pL = piece; pn = np.array([-pu[1], pu[0]])
    L = float(np.linalg.norm(v)); u = v / L; n = np.array([-u[1], u[0]]); drawn = np.zeros(img.shape[:2], bool)
    x0, x1 = int(min(o[0], o[0] + v[0])) - 4, int(max(o[0], o[0] + v[0])) + 5; y0, y1 = int(min(o[1], o[1] + v[1])) - 4, int(max(o[1], o[1] + v[1])) + 5
    for y in range(max(1, y0), min(63, y1)):
        for x in range(max(1, x0), min(63, x1)):
            votes = {}; hits = 0; asum = 0.0
            for sy in SUB:
                for sx in SUB:
                    q = np.array([x + sx, y + sy]) - o; a = (q @ u) * pL / L; c = q @ n
                    s = po + pu * a + pn * c; px, py = int(round(s[0])), int(round(s[1]))
                    if 0 <= px < 64 and 0 <= py < 64 and pmask[py, px]:
                        k = tuple(int(t) for t in pimg[py, px, :3]); votes[k] = votes.get(k, 0) + 1; hits += 1; asum += a
            if hits < 8: continue
            if depth_of(asum / hits) <= 0 and body[y, x, 3] > 0: continue
            img[y, x, :3] = snap(max(votes, key=votes.get)); img[y, x, 3] = 255; drawn[y, x] = True
    return drawn

def smear_band(img, body, o, vs, depth_of, pale, mid, L3):
    # the blade's path between two frames as one filled band along the outer part of the blade: thin at the tail, wide and pale at the lead
    K = len(vs); k0 = int(K * CONFIG['SMEAR_ARC'])
    for k in range(k0, K):
        v, b = vs[k]; t = (k - k0) / (K - 1 - k0); c = pale if t >= 1 - CONFIG['SMEAR_HOT'] else mid
        for r in np.arange(1.0 - CONFIG['SMEAR_WIDE'] * t, 1.0, 0.02):
            x, y = int(round(o[0] + v[0] * r)), int(round(o[1] + v[1] * r))
            if not (0 < x < 63 and 0 < y < 63): continue
            if depth_of(r * L3, b) <= 0 and body[y, x, 3] > 0: continue
            img[y, x, :3] = c; img[y, x, 3] = 255

def ink_around(img, new):
    a = img[..., 3] > 0; ol = np.zeros_like(new)
    ol[1:] |= new[:-1]; ol[:-1] |= new[1:]; ol[:, 1:] |= new[:, :-1]; ol[:, :-1] |= new[:, 1:]
    img[ol & ~a] = D.INK

def lean(base, dd, dx_head, dx_chest, dip=0):
    out = base.copy(); out[:dd['chest'] + 1] = 0
    D.shift_rows(base, out, 0, dd['head'], dx_head, dip); D.shift_rows(base, out, dd['head'] + 1, dd['chest'], dx_chest, dip)
    return out

def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)
def slerp(a, b, t):
    w = math.acos(max(-1, min(1, float(a @ b))))
    return a if w < 1e-6 else (math.sin((1 - t) * w) * a + math.sin(t * w) * b) / math.sin(w)

def view_frames(C, view, base, piece):
    # one view of a champion's cut (split out of main in PX48 so 儒 can reuse it); returns the frames and whether the blade was found
    F = C['frames']; L3 = C['blade']; dd = D.DIRS[view]; ground = int(np.where(base[..., 3].any(1))[0].max()); found = 0
    pL = piece[4]
    f2 = unit(FACE[view]); side2 = np.array([f2[1], -f2[0]]); sx = int(np.sign(FACE[view][0]))
    if C['line'][view] is not None:
        mask, o, u0, l0 = find_blade(base, *C['line'][view]); bare = cut(base, mask); found = 1
    else: bare = base; o = np.array(C['hand'][view], float)
    pal = np.array(sorted({tuple(int(v) for v in p[:3]) for p in base[base[..., 3] > 0]}))
    snap = lambda c: tuple(int(v) for v in pal[np.argmin(((pal - np.array(c)) ** 2).sum(1))])
    lum = pal @ np.array([0.3, 0.59, 0.11]); steel = pal[(pal.max(1) - pal.min(1)) < 24]
    sl = steel @ np.array([0.3, 0.59, 0.11]); pale = tuple(int(v) for v in steel[np.argmax(sl)])
    mid = tuple(int(v) for v in steel[np.argmin(np.abs(sl - 0.62 * sl.max()))])
    def proj(b):
        # 3D direction (facing, side, up weights) to a screen vector of the blade's length, and its ground depth toward the camera
        g = f2 * b[0] + side2 * b[1]
        v = np.array([g[0], g[1] * CONFIG['K_GROUND'] - b[2] * CONFIG['K_UP']]) * L3
        if np.linalg.norm(v) < CONFIG['MIN_LEN']: v = unit(v) * CONFIG['MIN_LEN']
        return v, g[1]
    frames = []; prev = None
    for ms, (lh, lc), w, smear, tag in F:
        if tag == 'stand': frames.append(base.copy()); continue
        w = C.get('alt', {}).get(view, {}).get(tag, w); og = o
        o = og + np.array(C.get('lift', {}).get(view, {}).get(tag, (0, 0)), float)
        img = lean(bare, dd, lh * sx, lc * sx); b = unit(w); v, gy = proj(b)
        # keep the tip inside the frame and above the ground row
        s = 1.0
        while s > 0.3 and not (2 <= o[0] + v[0] * s <= 61 and 2 <= o[1] + v[1] * s <= ground - 2): s -= 0.05
        v = v * s
        before = img[..., 3] > 0
        hand_d = side2[1] * CONFIG['HAND_SIDE']
        if smear and prev is not None:
            vs = []
            for k in range(41):
                bk = unit(slerp(prev, b, k / 40)); vk, gk = proj(bk); vs.append((vk * s, gk))
            smear_band(img, bare, o, vs, lambda a, g: hand_d + g * a, pale, mid, L3)
        turn_piece(img, bare, piece, o, v, lambda a: hand_d + gy * a * L3 / pL, snap)
        ink_around(img, (img[..., 3] > 0) & ~before)
        frames.append(img); prev = b; o = og
    return frames, found

def main(outdir, name):
    C = CHAMPS[name]; out = os.path.join(outdir, f'{name}_attack'); os.makedirs(out, exist_ok=True)
    F = C['frames']; rows = []; fails = []; res = []
    load = lambda v: np.array(Image.open(os.path.join(C['base'], v + '.png')).convert('RGBA'))
    pb = load(C['piece']); pm, po, pu, pL = find_blade(pb, *C['line'][C['piece']]); piece = (pb, pm, po, pu, pL)
    found = 0
    for view in D.ORDER:
        base = load(view); ground = int(np.where(base[..., 3].any(1))[0].max())
        frames, fd = view_frames(C, view, base, piece); found += fd
        fails += D.checks(view + ' attack', frames, base, ground)
        rows.append(np.concatenate(frames, 1))
    sheet = np.concatenate(rows, 0); FN = len(F)
    bad_frames = {l.split()[0] + ' ' + l.split()[1] for l in fails}
    res.append((not fails, f"{name}_attack frames: {FN * 8 - len(bad_frames)} of {FN * 8} pass dg_move8's checks (ground row, never above the source, "
                           f"off the frame sides, no semi-alpha, only the sprite's own colours, one attached piece); every last frame is the standing sprite"))
    want = sum(v is not None for v in C['line'].values())
    res.append((found == want, f"{name}_attack blade found and cut in {found} of {want} views that show it"))
    iv = kit_interval(C['kit']); tot = sum(fr[0] for fr in F)
    res.append((tot == round(iv * 1000), f"{name}_attack timing: the frames last {tot} ms; the kit's attack interval is {iv:.2f} s (index.html)"))
    e = D.ORDER.index('east'); si = [fr[-1] for fr in F].index('strike')
    a = sheet[e * 64:(e + 1) * 64, (si - 1) * 64:si * 64]; b = sheet[e * 64:(e + 1) * 64, si * 64:(si + 1) * 64]
    m = (a[..., 3] > 0) | (b[..., 3] > 0); dv = 100 * ((a != b).any(2) & m).sum() / m.sum()
    res.append((dv >= CONFIG['STRIKE_DIFF_MIN'], f"{name}_attack strike reads: {dv:.0f} % of the side view changes from the wind-up to the strike (min {CONFIG['STRIKE_DIFF_MIN']} %)"))
    for l in fails: print('  ' + l)
    for ok, l in res: print(('PASS ' if ok else 'FAIL ') + l)
    Image.fromarray(sheet).save(os.path.join(out, f'{name}_attack_8dir_1x.png'))
    cols = sorted({tuple(int(v) for v in p[:3]) for p in sheet[sheet[..., 3] > 0]}, key=lambda c: (c != (0, 0, 0), c))
    idx = {c: i for i, c in enumerate(cols)}; grid = np.full(sheet.shape[:2], -1, np.int16)
    for y, x in zip(*np.where(sheet[..., 3] > 0)): grid[y, x] = idx[tuple(int(v) for v in sheet[y, x, :3])]
    np.save(os.path.join(out, f'{name}_attack_grid.npy'), grid)
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join('#%02x%02x%02x' % c for c in cols))
    json.dump(dict(frame=64, rows=D.ORDER, ms=[fr[0] for fr in F], tags=[fr[-1] for fr in F], strike=si, interval_s=iv,
                   note='rows = directions, columns = frames; anchor = the 64 px sprite cell'), open(os.path.join(out, f'{name}_attack.json'), 'w'), indent=1)
    cell = lambda i, k: sheet[i * 64:(i + 1) * 64, k * 64:(k + 1) * 64]; ms = [fr[0] for fr in F]
    g1 = gif([cell(e, k) for k in range(FN)], os.path.join(out, f'{name}_attack-east-6x.gif'), ms, 6)
    g0 = gif([cell(0, k) for k in range(FN)], os.path.join(out, f'{name}_attack-south-6x.gif'), ms, 6)
    g2 = gif([np.vstack([np.hstack([cell(i, k) for i in r]) for r in ((0, 1, 2, 3), (4, 5, 6, 7))]) for k in range(FN)], os.path.join(out, f'{name}_attack-8dir-3x.gif'), ms, 3)
    ok = bool(g0 and g1 and g2)
    res.append((ok, f"{name}_attack gifs: every decoded frame equals the sheet: {ok}")); print(('PASS ' if ok else 'FAIL ') + res[-1][1])
    n = sum(ok for ok, _ in res); print(f"ATTACK CHECKS {n} of {len(res)} PASS")
    return n == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
