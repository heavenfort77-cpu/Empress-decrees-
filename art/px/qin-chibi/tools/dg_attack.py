# Qin Chibi Court: DG's basic dagger attack in all 8 directions, from the owner's PixelLab rotations (the same source and robe as dg_move8.py).
# 图穷匕见: the dagger comes out of the map scroll. The painted body is kept: the head and chest rows lean back, then into the stab (the run's
# row-shift lean), and the blade is drawn in code from the scroll hand toward the facing, in DG's own scarf and steel colours, with a smear on
# the strike frame. The frames add up to the game's attack interval (CONFIG.DG_KIT.attack.interval), so one swing fits one hit.
# Run: python3 -I dg_attack.py ROTATIONS_DIR ROBE_OPTIONS_PNG OUTDIR
import sys, os, re, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
from move_loops import gif

# ===== CONFIG =====
CONFIG = {
    # the game file whose DG_KIT.attack.interval sets the length of the swing
    'GAME': os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'index.html'),
    # where the blade starts in each view (the scroll hand or the scroll's leading end, read off the 64 px sprites), sprite pixels.
    # north (owner 1 Dec: the stab was hidden behind him): the blade comes up over his right shoulder (NORTH_DIR), drawn where it clears his body
    'HAND': {'south': (38, 41), 'south-east': (44, 41), 'east': (49, 35), 'north-east': (44, 32), 'north': (45, 36),
             'north-west': (20, 30), 'west': (15, 35), 'south-west': (35, 43)},
    # full blade length on screen: side view, diagonal views, front view (seen end-on it is short), pixels
    # (front 9: owner 1 Dec, the front stab read small at 7)
    'BLADE': {'side': 10, 'diag': 8, 'front': 9},
    # facing north the blade rises over his right shoulder instead of pointing away (screen x right, y down)
    'NORTH_DIR': (0.55, -0.85),
    # views that face away from the camera: the blade is drawn only where it clears his body
    'BEHIND': ('north-east', 'north-west', 'north'),
    # colours, all taken from DG's own sprite: blade core, blade edge, smear, hilt
    'C_CORE': (230, 233, 230), 'C_EDGE': (160, 164, 171), 'C_SMEAR': (197, 200, 203), 'C_HILT': (93, 38, 32),
    # frames: ms, lean (pixels toward the facing, head rows / chest rows), blade share out, smear; the sum must be the attack interval
    'FRAMES': [(80, (-1, -1), 0.0, False, 'windup'), (50, (2, 1), 0.6, True, 'strike'), (120, (2, 1), 1.0, False, 'hit'),
               (100, (1, 0), 0.4, False, 'recover'), (100, (0, 0), 0.0, False, 'stand')],
    # check: the strike frame must change at least this share of the side view's pixels against the frame before (my pick), percent
    'STRIKE_DIFF_MIN': 10,
}

def game_interval():
    src = open(CONFIG['GAME'], encoding='utf-8').read(); i = src.index('DG_KIT: {')
    return float(re.search(r'attack: \{[^}]*?interval: ([0-9.]+)', src[i:]).group(1))

def line_px(o, u, n):
    # whole pixels along a ray from o in direction u, n steps (one per pixel of length)
    return [(int(round(o[0] + u[0] * t)), int(round(o[1] + u[1] * t))) for t in range(1, n + 1)]

def snap(c, pal):
    # the nearest colour of this view's own sprite (each view's palette is checked on its own)
    return tuple(int(v) for v in pal[np.argmin(((pal - np.array(c)) ** 2).sum(1))])

def ink_around(img, new):
    # ink only on empty pixels next to the new blade pixels (the sprite keeps its own outline; a second ring added a row under the feet)
    a = img[..., 3] > 0; ol = np.zeros_like(new)
    ol[1:] |= new[:-1]; ol[:-1] |= new[1:]; ol[:, 1:] |= new[:, :-1]; ol[:, :-1] |= new[:, 1:]
    img[ol & ~a] = D.INK

def blade(img, body, name, share, smear):
    o = CONFIG['HAND'][name]
    if o is None or share <= 0: return
    pal = np.array(sorted({tuple(int(v) for v in p[:3]) for p in body[body[..., 3] > 0]}))
    C = {k: snap(CONFIG[k], pal) for k in ('C_CORE', 'C_EDGE', 'C_SMEAR', 'C_HILT')}
    before = img[..., 3] > 0; drawn = np.zeros(before.shape, bool)
    f = np.array(CONFIG['NORTH_DIR'] if name == 'north' else D.DIRS[name]['f'], float); u = f / np.linalg.norm(f)
    kind = 'diag' if name == 'north' else 'side' if abs(f[1]) < 0.1 else 'front' if abs(f[0]) < 0.1 else 'diag'
    n = max(1, int(round(CONFIG['BLADE'][kind] * share))); perp = np.array([-u[1], u[0]])
    def put(x, y, c):
        if not (0 < x < 63 and 0 < y < 63): return
        if name in CONFIG['BEHIND'] and body[y, x, 3] > 0: return
        img[y, x, :3] = c; img[y, x, 3] = 255; drawn[y, x] = True
    # a stab's motion runs along the blade: on the strike frame the whole blade is the pale streak (a smear beside it read as a second prong)
    pts = line_px(o, u, n)
    for x, y in pts[:-1]:
        ex, ey = int(round(x + perp[0])), int(round(y + perp[1])); put(ex, ey, C['C_SMEAR'] if smear else C['C_EDGE'])
    for x, y in pts: put(x, y, C['C_SMEAR'] if smear else C['C_CORE'])
    if kind == 'front' and share >= 1.0:
        # seen end-on the blade is short: a glint at its tip on the hit frame
        tx, ty = pts[-1]
        for dx, dy in ((1, 0), (-1, 0), (0, 1)): put(tx + dx, ty + dy, C['C_CORE'])
    put(int(o[0]), int(o[1]), C['C_HILT'])
    ink_around(img, drawn & ~before)

def lean(base, d, dx_head, dx_chest, dip=0):
    # the run's row-shift lean (head rows, chest rows); seen from the front or back (no sideways facing) the head and chest dip instead
    out = base.copy(); out[:d['chest'] + 1] = 0
    D.shift_rows(base, out, 0, d['head'], dx_head, dip); D.shift_rows(base, out, d['head'] + 1, d['chest'], dx_chest, dip)
    return out

def main(rot, opts, outdir):
    out = os.path.join(outdir, 'dg_attack'); os.makedirs(out, exist_ok=True)
    rm = D.robe_map(opts) if D.CONFIG['ROBE_STEPS'] == 2 else None
    rows = []; fails = []; res = []; F = CONFIG['FRAMES']
    for name in D.ORDER:
        d = D.DIRS[name]; base = np.array(Image.open(os.path.join(rot, name + '.png')).convert('RGBA'))
        if rm is not None: base = D.relight(base, rm)
        ground = int(np.where(base[..., 3].any(1))[0].max()); sx = int(np.sign(d['f'][0]))
        frames = []
        for ms, (lh, lc), share, smear, tag in F:
            # seen from the front or back the chest dips 1 px in the wind-up and pushes 1 px toward the facing on the strike and hit
            # (facing north a push up opened a one-row gap across his back: no push there)
            push = 1 if (sx == 0 and tag == 'windup') else (1 if (sx == 0 and d['f'][1] > 0 and tag in ('strike', 'hit')) else 0)
            img = (lean(base, d, lh * sx, lc * sx, push) if tag != 'stand' else base.copy())
            blade(img, base, name, share, smear)
            frames.append(img)
        fails += D.checks(name + ' attack', frames, base, ground)
        if not (frames[-1] == base).all(): fails.append(f'{name}: the last frame is not his standing sprite')
        rows.append(np.concatenate(frames, 1))
    sheet = np.concatenate(rows, 0)
    res.append((not fails, f"dg_attack frames: {len(F) * 8 - len({l.split()[0] + l.split()[2] for l in fails if 'attack' in l})} of {len(F) * 8} pass dg_move8's checks "
                           f"(ground row, never above the source, off the frame sides, no semi-alpha, only his own colours, one attached piece) and every last frame is his standing sprite"))
    iv = game_interval(); tot = sum(ms for ms, *_ in F)
    res.append((tot == round(iv * 1000), f"dg_attack timing: the frames last {tot} ms; the game's DG_KIT.attack.interval is {iv:.2f} s (index.html), so one swing fits one hit"))
    e = D.ORDER.index('east'); si = [t for *_, t in F].index('strike')
    a = sheet[e * 64:(e + 1) * 64, (si - 1) * 64:si * 64]; b = sheet[e * 64:(e + 1) * 64, si * 64:(si + 1) * 64]
    m = (a[..., 3] > 0) | (b[..., 3] > 0); dd = 100 * ((a != b).any(2) & m).sum() / m.sum()
    res.append((dd >= CONFIG['STRIKE_DIFF_MIN'], f"dg_attack strike reads: {dd:.0f} % of the side view changes from the windup to the strike (min {CONFIG['STRIKE_DIFF_MIN']} %)"))
    for l in fails: print('  ' + l)
    for ok, l in res: print(('PASS ' if ok else 'FAIL ') + l)
    Image.fromarray(sheet).save(os.path.join(out, 'dg_attack_8dir_1x.png'))
    # klad grid: the sheet as palette indices (the palette = every colour used, ink first)
    cols = sorted({tuple(int(v) for v in p[:3]) for p in sheet[sheet[..., 3] > 0]}, key=lambda c: (c != (0, 0, 0), c))
    idx = {c: i for i, c in enumerate(cols)}; grid = np.full(sheet.shape[:2], -1, np.int16)
    for y, x in zip(*np.where(sheet[..., 3] > 0)): grid[y, x] = idx[tuple(int(v) for v in sheet[y, x, :3])]
    np.save(os.path.join(out, 'dg_attack_grid.npy'), grid)
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join('#%02x%02x%02x' % c for c in cols))
    json.dump(dict(frame=64, rows=D.ORDER, ms=[ms for ms, *_ in F], tags=[t for *_, t in F], strike=si, interval_s=iv,
                   note='rows = directions, columns = frames; anchor = the sprite cell as in dg_8dir_idle4_run8_1x.png'),
              open(os.path.join(out, 'dg_attack.json'), 'w'), indent=1)
    cell = lambda i, f: sheet[i * 64:(i + 1) * 64, f * 64:(f + 1) * 64]; ms = [m_ for m_, *_ in F]
    g1 = gif([cell(e, f) for f in range(len(F))], os.path.join(out, 'dg_attack-east-6x.gif'), ms, 6)
    g2 = gif([np.vstack([np.hstack([cell(i, f) for i in r]) for r in ((0, 1, 2, 3), (4, 5, 6, 7))]) for f in range(len(F))], os.path.join(out, 'dg_attack-8dir-3x.gif'), ms, 3)
    res.append((g1 and g2, f"dg_attack gifs: every decoded frame equals the sheet: {g1 and g2}"))
    print(('PASS ' if g1 and g2 else 'FAIL ') + res[-1][1])
    n = sum(ok for ok, _ in res); print(f"ATTACK CHECKS {n} of {len(res)} PASS")
    return n == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
