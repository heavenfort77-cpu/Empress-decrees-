# Qin Chibi Court: DG's lunge frame for the skill 一去 (owner 1 Dec 09:14: the lunge preview slid his attack frames; he had no lunge
# frames). One frame per direction from his PixelLab rotations by dg_attack.py's own method: the head and chest rows lean further into
# the facing than in the stab, the body sinks a pixel in the front and back views, and the dagger is fully out as a pale streak.
# The landing uses dg_attack's hit frame. Run: python3 -I dg_lunge.py ROTATIONS_DIR ROBE_OPTIONS_PNG OUTDIR
import sys, os, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import dg_attack as A

# ===== CONFIG =====
CONFIG = {
    # lean in pixels toward the facing: head rows, chest rows (the stab's strike frame uses 2, 1)
    'LEAN': (4, 2),
    # check: the lunge frame must differ from the stab's strike frame in at least this share of the side view's pixels (my pick), percent
    'DIFF_MIN': 8,
}

def main(rot, opts, outdir):
    out = os.path.join(outdir, 'dg_lunge'); os.makedirs(out, exist_ok=True)
    rm = D.robe_map(opts) if D.CONFIG['ROBE_STEPS'] == 2 else None; cells = []; fails = []; strikes = []
    for name in D.ORDER:
        d = D.DIRS[name]; base = np.array(Image.open(os.path.join(rot, name + '.png')).convert('RGBA'))
        if rm is not None: base = D.relight(base, rm)
        ground = int(np.where(base[..., 3].any(1))[0].max()); sx = int(np.sign(d['f'][0])); push = 1 if (sx == 0 and d['f'][1] > 0) else 0
        img = A.lean(base, d, CONFIG['LEAN'][0] * sx, CONFIG['LEAN'][1] * sx, push); A.blade(img, base, name, 1.0, True)
        st = A.lean(base, d, 2 * sx, 1 * sx, push); A.blade(st, base, name, 0.6, True); strikes.append(st)
        fails += D.checks(name + ' lunge', [img], base, ground); cells.append(img)
    sheet = np.concatenate(cells, 1); res = []
    res.append((not fails, f"dg_lunge frames: {8 - len({l.split()[0] for l in fails})} of 8 pass dg_move8's checks (ground row, never above the source, off the frame sides, no semi-alpha, only his own colours, one attached piece)"))
    e = D.ORDER.index('east'); a, b = cells[e], strikes[e]; m = (a[..., 3] > 0) | (b[..., 3] > 0); dv = 100 * ((a != b).any(2) & m).sum() / m.sum()
    res.append((dv >= CONFIG['DIFF_MIN'], f"dg_lunge differs from the stab's strike frame in {dv:.0f} % of the side view (min {CONFIG['DIFF_MIN']} %)"))
    for l in fails: print('  ' + l)
    for ok, l in res: print(('PASS ' if ok else 'FAIL ') + l)
    Image.fromarray(sheet).save(os.path.join(out, 'dg_lunge_8dir_1x.png'))
    cols = sorted({tuple(int(v) for v in p[:3]) for p in sheet[sheet[..., 3] > 0]}, key=lambda c: (c != (0, 0, 0), c))
    idx = {c: i for i, c in enumerate(cols)}; grid = np.full(sheet.shape[:2], -1, np.int16)
    for y, x in zip(*np.where(sheet[..., 3] > 0)): grid[y, x] = idx[tuple(int(v) for v in sheet[y, x, :3])]
    np.save(os.path.join(out, 'dg_lunge_grid.npy'), grid); open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join('#%02x%02x%02x' % c for c in cols))
    json.dump(dict(frame=64, columns=D.ORDER, note='one row: columns = directions; shown while the lunge moves him, then dg_attack hit frame on landing'), open(os.path.join(out, 'dg_lunge.json'), 'w'), indent=1)
    n = sum(ok for ok, _ in res); print(f'LUNGE CHECKS {n} of {len(res)} PASS'); return n == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
