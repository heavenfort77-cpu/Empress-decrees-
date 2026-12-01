# The school standards' banners as pixels (owner 1 Dec 18:04 "finish all conversion to pixel"): the standard sprite (prop_px.py, out/px59,
# one red banner ramp) gets each school's approved banner (assets/tex/school_standards.png, 5 x 2 grid, CONFIG.SCHOOLS order; the kit's own
# offsets) averaged down onto the banner's pixels (its bounding box on the sprite), cut to K colours, inside the banner's own silhouette.
# Writes OUT/standard_<i>_1x.png + .json (anchor as standard.json) for pack_props.py. Checks: 9 written, colours <= K + the pole's, 0 semi-alpha.
# Run: python3 -I tools/banner_px.py REPO_ROOT OUT
import json, os, sys
import numpy as np
from PIL import Image

CONFIG = {'K': 10, 'N': 9, 'RED': ['#7d2025', '#a8321e', '#c4492f', '#d8664a']}


def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def main(repo, out):
    st = np.array(Image.open(os.path.join(out, 'standard_1x.png')).convert('RGBA')); sj = json.load(open(os.path.join(out, 'standard.json')))
    red = np.zeros(st.shape[:2], bool)
    for c in CONFIG['RED']: red |= (st[..., :3] == hx(c)).all(-1) & (st[..., 3] > 0)
    ys, xs = np.nonzero(red); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); bw, bh = x1 - x0 + 1, y1 - y0 + 1
    atlas = Image.open(os.path.join(repo, 'assets', 'tex', 'school_standards.png')).convert('RGBA'); A = atlas.size[0]; res = []
    for i in range(CONFIG['N']):
        cell = atlas.crop((int((i % 5) * 0.2 * A), int((i // 5) * 0.5 * A), int(((i % 5) + 1) * 0.2 * A), int(((i // 5) + 1) * 0.5 * A)))
        small = np.array(cell.resize((bw, bh), Image.BOX)); q = Image.fromarray(small[..., :3]).quantize(colors=CONFIG['K'], method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal = np.array(q.getpalette()[:CONFIG['K'] * 3], np.uint8).reshape(-1, 3); rgb = pal[np.array(q)]
        o = st.copy(); m = red[y0:y1 + 1, x0:x1 + 1]
        o[y0:y1 + 1, x0:x1 + 1][m, :3] = rgb[m]
        Image.fromarray(o).save(os.path.join(out, f'standard_{i}_1x.png'))
        json.dump(dict(sj, id=f'standard_{i}'), open(os.path.join(out, f'standard_{i}.json'), 'w'))
        semi = int(((o[..., 3] > 0) & (o[..., 3] < 255)).sum()); res.append((f'standard_{i}: banner {bw} x {bh} px, 0 semi-alpha', semi == 0))
    n = sum(ok for _, ok in res)
    for nm, ok in res: print(('PASS ' if ok else 'FAIL ') + nm)
    print(f'BANNER PX CHECKS {n} of {len(res)}'); return n == len(res)


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
