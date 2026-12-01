# Qin Chibi Court: DG's own frames for the skill and the ult, from his PixelLab rotations by dg_attack.py's method (row-shift lean and
# dip, the dagger drawn in code in his own colours).
# Lunge (skill 一去; owner 1 Dec 09:24: one frame was too few): launch (crouch back), fly (stretched, blade out as a streak), reach
#   (furthest lean, blade bright); the landing uses dg_attack's hit frame.
# Writing pose (ult 不复还; owner 09:24: it reused the attack frames): press (bent to the floor, dagger pointing down), drag (dagger laid
#   along the floor toward the facing), lift (rising, dagger up). Played once per stroke of 永.
# Run: python3 -I dg_lunge.py ROTATIONS_DIR ROBE_OPTIONS_PNG OUTDIR
import sys, os, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import dg_attack as A

# ===== CONFIG =====
CONFIG = {
    # frames: name, head rows (lean, dip), chest rows (lean, dip) in pixels, blade direction as (along the facing, down the screen) or
    # 'face' (along the facing), blade share out, smear. The lean runs toward the facing; seen from the front or back (no sideways
    # facing) it runs toward his dagger hand instead (first try: those views changed only 1-2 % against his stab)
    'LUNGE': [('launch', (-1, 2), (0, 1), 'face', 0.3, False), ('fly', (4, 0), (2, 0), 'face', 1.0, True), ('reach', (5, 0), (3, 0), 'face', 1.0, False)],
    'WRITE': [('press', (2, 3), (1, 2), (0.35, 1.0), 1.0, False), ('drag', (3, 3), (2, 2), (1.0, 0.55), 1.0, True), ('lift', (-1, 1), (-1, 1), (0.5, -0.6), 0.8, False)],
    # blade length on screen for the writing pose, pixels
    'WRITE_BLADE': 9,
    # checks: every new frame must differ from DG's stab (dg_attack strike frame) in at least this share of the view (my pick), percent
    'DIFF_MIN': 8,
}

def blade_dir(img, body, name, o, u, n, smear):
    # dg_attack.blade with a free direction: core line, edge beside it, hilt at the hand, ink only on empty pixels around new pixels
    pal = np.array(sorted({tuple(int(v) for v in p[:3]) for p in body[body[..., 3] > 0]}))
    C = {k: A.snap(A.CONFIG[k], pal) for k in ('C_CORE', 'C_EDGE', 'C_SMEAR', 'C_HILT')}
    before = img[..., 3] > 0; drawn = np.zeros(before.shape, bool); u = np.array(u, float) / np.linalg.norm(u); perp = np.array([-u[1], u[0]])
    def put(x, y, c):
        if not (0 < x < 63 and 0 < y < 63): return
        if name in A.CONFIG['BEHIND'] and body[y, x, 3] > 0: return
        img[y, x, :3] = c; img[y, x, 3] = 255; drawn[y, x] = True
    pts = A.line_px(o, u, n)
    for x, y in pts[:-1]: put(int(round(x + perp[0])), int(round(y + perp[1])), C['C_SMEAR'] if smear else C['C_EDGE'])
    for x, y in pts: put(x, y, C['C_SMEAR'] if smear else C['C_CORE'])
    put(int(o[0]), int(o[1]), C['C_HILT']); A.ink_around(img, drawn & ~before)

def frames(base, name, spec):
    d = D.DIRS[name]; f = np.array(A.CONFIG['NORTH_DIR'] if name == 'north' else d['f'], float); sx = int(np.sign(d['f'][0])); out = []
    if sx == 0: sx = 1 if A.CONFIG['HAND'][name][0] > 32 else -1
    for tag, (lh, dh), (lc, dc), bd, share, smear in spec:
        dip = dc
        img = base.copy(); img[:d['chest'] + 1] = 0
        D.shift_rows(base, img, d['head'] + 1, d['chest'], lc * sx, dc); D.shift_rows(base, img, 0, d['head'], lh * sx, dh)
        if bd == 'face': A.blade(img, base, name, share, smear)
        else:
            fs = f / np.linalg.norm(f); u = (fs[0] * bd[0] + (0 if abs(fs[0]) > 0.1 else 0.0), bd[1] + fs[1] * 0.2 * bd[0])
            o = np.array(A.CONFIG['HAND'][name], float) + np.array([0, dip])
            blade_dir(img, base, name, o, u, max(2, int(round(CONFIG['WRITE_BLADE'] * share))), smear)
        out.append(img)
    return out

def save(out, name, cells, tags):
    os.makedirs(out, exist_ok=True); sheet = np.concatenate([np.concatenate(r, 1) for r in cells], 0)
    Image.fromarray(sheet).save(os.path.join(out, f'{name}_8dir_1x.png'))
    cols = sorted({tuple(int(v) for v in p[:3]) for p in sheet[sheet[..., 3] > 0]}, key=lambda c: (c != (0, 0, 0), c))
    idx = {c: i for i, c in enumerate(cols)}; grid = np.full(sheet.shape[:2], -1, np.int16)
    for y, x in zip(*np.where(sheet[..., 3] > 0)): grid[y, x] = idx[tuple(int(v) for v in sheet[y, x, :3])]
    np.save(os.path.join(out, f'{name}_grid.npy'), grid); open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join('#%02x%02x%02x' % c for c in cols))
    json.dump(dict(frame=64, rows=D.ORDER, tags=tags, note='rows = directions, columns = frames'), open(os.path.join(out, f'{name}.json'), 'w'), indent=1)

def main(rot, opts, outdir):
    rm = D.robe_map(opts) if D.CONFIG['ROBE_STEPS'] == 2 else None; res = []
    for kind, spec in (('dg_lunge', CONFIG['LUNGE']), ('dg_write_pose', CONFIG['WRITE'])):
        rows = []; fails = []; diffs = []
        for name in D.ORDER:
            d = D.DIRS[name]; base = np.array(Image.open(os.path.join(rot, name + '.png')).convert('RGBA'))
            if rm is not None: base = D.relight(base, rm)
            ground = int(np.where(base[..., 3].any(1))[0].max()); sx = int(np.sign(d['f'][0])); push = 1 if (sx == 0 and d['f'][1] > 0) else 0
            fr = frames(base, name, spec); fails += D.checks(f'{name} {kind}', fr, base, ground); rows.append(fr)
            st = A.lean(base, d, 2 * sx, 1 * sx, push); A.blade(st, base, name, 0.6, True)
            for img in fr:
                m = (img[..., 3] > 0) | (st[..., 3] > 0); diffs.append(100 * ((img != st).any(2) & m).sum() / m.sum())
        n = len(spec) * 8; bad = len({l.split()[0] + l.split()[2] for l in fails})
        res.append((not fails, f"{kind} frames: {n - bad} of {n} pass dg_move8's checks (ground row, never above the source, off the frame sides, no semi-alpha, only his own colours, one attached piece)"))
        res.append((min(diffs) >= CONFIG['DIFF_MIN'], f"{kind}: every frame differs from his stab's strike frame by {min(diffs):.0f}-{max(diffs):.0f} % (min {CONFIG['DIFF_MIN']} %)"))
        for l in fails: print('  ' + l)
        save(os.path.join(outdir, kind), kind, rows, [s[0] for s in spec])
    for ok, l in res: print(('PASS ' if ok else 'FAIL ') + l)
    k = sum(ok for ok, _ in res); print(f'POSE CHECKS {k} of {len(res)} PASS'); return k == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
