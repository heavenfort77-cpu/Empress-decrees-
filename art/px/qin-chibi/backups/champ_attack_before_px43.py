# Qin Chibi Court: the champions' basic attacks in all 8 directions, from their pixel sprites (the DG route, dg_attack.py).
# A champion whose weapon is painted into the sprite (法甲's sword) has it erased along its line where it stands clear of the body; a weapon of
# the same length is then drawn in code in the sprite's own steel colours and swung about the grip: raised back in the wind-up, cut down and
# forward on the strike with an arc smear, held, recovered. The head and chest rows lean back, then into the cut (the run's row-shift lean).
# The frames add up to the kit's attack interval in index.html (CONFIG.KITS.<school>.attack.interval). The glyph that flashes on the hit is
# its own effect sheet (glyph_flash.py), drawn over the sprite by the game.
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
    # how far either side of the painted blade's line its pixels are erased, sprite pixels; the first GRIP_KEEP pixels from the grip stay
    # (the hand and hilt)
    'ERASE_R': 1.6, 'GRIP_KEEP': 4,
}
# Screen facing per view (x right, y down), as dg_move8.DIRS.
FACE = {k: v['f'] for k, v in D.DIRS.items()}
# A champion: sprite folder; kit key in index.html; the painted weapon per view as (grip, tip) read off the 64 px sprite on a pixel grid, or
# (grip, None) where it is hidden behind the body (the swing brings it into view; blade length = SWING_LEN); views whose drawn weapon goes
# behind the body (drawn only where it clears it); frames: ms, lean (head, chest rows toward the facing), grip shift (px toward the facing),
# blade direction as an angle from the facing in degrees (0 = straight ahead; the turn runs the way that puts the wind-up above the grip) or
# 'rest', smear, tag
CHAMPS = {
    # 法甲: bronze sword, melee (docs/SUITS.md "Attack: bronze sword, melee"), his own PixelLab sprite (pixellab/export2)
    'fa': dict(base=os.path.join(HERE, 'kit_bases', 'fa'), kit='fa', weapon='sword', swing_len=22,
               grip={'south': ((42.5, 44), (61, 24)), 'south-east': ((40, 40), (54, 21)), 'east': ((44, 40), None),
                     'north-east': ((18, 40), (10.5, 20)), 'north': ((16, 39), (3, 21)), 'north-west': ((19, 41), (10, 26)),
                     'west': ((20, 40), None), 'south-west': ((40.5, 42.5), (56, 27))},
               behind=('north-east', 'north', 'north-west'),
               frames=[(250, (-1, -1), -1, -140, False, 'windup'),
                       (60, (2, 1), 2, 10, True, 'strike'),
                       (150, (2, 1), 2, 45, False, 'hit'),
                       (200, (1, 0), 1, 80, False, 'recover'),
                       (140, (0, 0), 0, 'rest', False, 'stand')]),
}

def kit_interval(kit):
    src = open(CONFIG['GAME'], encoding='utf-8').read(); i = src.index('KITS: {'); j = src.index('\n    ' + kit + ': {', i)
    return float(re.search(r'attack: \{[^}]*?interval: ([0-9.]+)', src[j:]).group(1))

def seg_dist(P, a, b):
    a, b = np.array(a, float), np.array(b, float); ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t

def erase_weapon(base, grip, tip):
    # the painted blade's pixels: within ERASE_R of the grip-tip line and past GRIP_KEEP pixels from the grip; returns the sprite without them
    # and the blade's own colours (bright = core, middle = edge)
    ys, xs = np.where(base[..., 3] > 0); P = np.stack([xs, ys], 1).astype(float)
    d, t = seg_dist(P, grip, tip); L = np.linalg.norm(np.array(tip) - np.array(grip))
    m = (d <= CONFIG['ERASE_R']) & (t * L >= CONFIG['GRIP_KEEP'])
    cols = [tuple(int(v) for v in base[y, x, :3]) for y, x in zip(ys[m], xs[m])]
    out = base.copy(); out[ys[m], xs[m]] = 0
    # the body's edge where the blade crossed it gets the outline back
    a = out[..., 3] > 0; ol = np.zeros_like(a)
    ol[1:] |= a[:-1]; ol[:-1] |= a[1:]; ol[:, 1:] |= a[:, :-1]; ol[:, :-1] |= a[:, 1:]
    hole = np.zeros_like(a); hole[ys[m], xs[m]] = True
    out[ol & ~a & hole] = D.INK
    lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    blade = sorted({c for c in cols if c != tuple(D.INK[:3])}, key=lum)
    return out, (blade[-1], blade[len(blade) // 2]) if blade else ((200, 200, 200), (140, 140, 140))

def line_px(o, u, n):
    return [(int(round(o[0] + u[0] * t)), int(round(o[1] + u[1] * t))) for t in range(1, n + 1)]

def draw_blade(img, body, grip, u, n, core, edge, behind, smear_from=None):
    before = img[..., 3] > 0; drawn = np.zeros(before.shape, bool); perp = np.array([-u[1], u[0]])
    def put(x, y, c):
        if not (0 < x < 63 and 0 < y < 63): return
        if behind and body[y, x, 3] > 0: return
        img[y, x, :3] = c; img[y, x, 3] = 255; drawn[y, x] = True
    if smear_from is not None:
        # arc smear: the blade's path from the frame before, a pale band at two thirds to full length
        a0 = math.atan2(smear_from[1], smear_from[0]); a1 = math.atan2(u[1], u[0]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(1, 12):
            a = a0 + da * k / 12; v = (math.cos(a), math.sin(a))
            for r in range(int(n * 0.6), n + 1): put(int(round(grip[0] + v[0] * r)), int(round(grip[1] + v[1] * r)), core)
    pts = line_px(grip, u, n)
    for x, y in pts[:-1]: put(int(round(x + perp[0])), int(round(y + perp[1])), edge)
    for x, y in pts: put(x, y, core)
    a = img[..., 3] > 0; new = drawn & ~before; ol = np.zeros_like(a)
    ol[1:] |= new[:-1]; ol[:-1] |= new[1:]; ol[:, 1:] |= new[:, :-1]; ol[:, :-1] |= new[:, 1:]
    img[ol & ~a] = D.INK

def fit_len(grip, u, n, ground):
    # shorten the blade so its tip stays inside the frame and above the ground row (seen end-on it is foreshortened)
    while n > 4:
        x, y = grip[0] + u[0] * n, grip[1] + u[1] * n
        if 1 < x < 62 and 1 < y < ground - 1: break
        n -= 1
    return n

def lean(base, dd, dx_head, dx_chest, dip=0):
    out = base.copy(); out[:dd['chest'] + 1] = 0
    D.shift_rows(base, out, 0, dd['head'], dx_head, dip); D.shift_rows(base, out, dd['head'] + 1, dd['chest'], dx_chest, dip)
    return out

def main(outdir, name):
    C = CHAMPS[name]; out = os.path.join(outdir, f'{name}_attack'); os.makedirs(out, exist_ok=True)
    F = C['frames']; rows = []; fails = []; res = []
    for view in D.ORDER:
        dd = D.DIRS[view]; base = np.array(Image.open(os.path.join(C['base'], view + '.png')).convert('RGBA'))
        ground = int(np.where(base[..., 3].any(1))[0].max()); f = np.array(FACE[view], float); sx = int(np.sign(f[0]))
        grip, tip = C['grip'][view]
        if tip is not None: bare, (core, edge) = erase_weapon(base, grip, tip); n0 = int(round(np.linalg.norm(np.array(tip) - np.array(grip))))
        else:
            bare = base; n0 = C['swing_len']
            # hidden blade: its colours come from a view that shows it (the south view)
            g2, t2 = C['grip']['south']; _, (core, edge) = erase_weapon(np.array(Image.open(os.path.join(C['base'], 'south.png')).convert('RGBA')), g2, t2)
        pal = np.array(sorted({tuple(int(v) for v in p[:3]) for p in base[base[..., 3] > 0]}))
        snap = lambda c: tuple(int(v) for v in pal[np.argmin(((pal - np.array(c)) ** 2).sum(1))])
        core, edge = snap(core), snap(edge)
        frames = []; prev_u = None
        for ms, (lh, lc), gs, mix, smear, tag in F:
            if tag == 'stand': frames.append(base.copy()); continue
            img = lean(bare, dd, lh * sx, lc * sx)
            if mix == 'rest': u = (np.array(tip) - np.array(grip)) if tip is not None else f
            else:
                fn = f / np.linalg.norm(f); rot = lambda a: np.array([fn[0] * math.cos(a) - fn[1] * math.sin(a), fn[0] * math.sin(a) + fn[1] * math.cos(a)])
                sgn = 1 if rot(math.radians(-140))[1] < rot(math.radians(140))[1] else -1
                u = rot(sgn * math.radians(mix))
            u = np.array(u, float); u /= np.linalg.norm(u)
            g = (grip[0] + f[0] * gs, grip[1] + f[1] * gs * 0.5)
            n = fit_len(g, u, n0, ground)
            draw_blade(img, bare, g, u, n, core, edge, view in C['behind'], smear_from=prev_u if smear else None)
            frames.append(img); prev_u = u
        fails += D.checks(view + ' attack', frames, base, ground)
        rows.append(np.concatenate(frames, 1))
    sheet = np.concatenate(rows, 0); FN = len(F)
    bad_frames = {(l.split()[0], l.split()[1]) for l in fails}
    res.append((not fails, f"{name}_attack frames: {FN * 8 - len(bad_frames)} of {FN * 8} pass dg_move8's checks (ground row, never above the source, "
                           f"off the frame sides, no semi-alpha, only the sprite's own colours, one attached piece); every last frame is the standing sprite"))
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
    g2 = gif([np.vstack([np.hstack([cell(i, k) for i in r]) for r in ((0, 1, 2, 3), (4, 5, 6, 7))]) for k in range(FN)], os.path.join(out, f'{name}_attack-8dir-3x.gif'), ms, 3)
    res.append((g1 and g2, f"{name}_attack gifs: every decoded frame equals the sheet: {g1 and g2}")); print(('PASS ' if g1 and g2 else 'FAIL ') + res[-1][1])
    n = sum(ok for ok, _ in res); print(f"ATTACK CHECKS {n} of {len(res)} PASS")
    return n == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
