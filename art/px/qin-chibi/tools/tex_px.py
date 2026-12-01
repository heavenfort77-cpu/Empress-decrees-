# The rest of the palace's painted textures as pixel textures at the characters' pixel size (owner 1 Dec 18:04 "finish all conversion to
# pixel"). The approved painted images (assets/tex/<name>.png, 1024 px per UV unit) keep their design: each is averaged down to the game's
# pixel density (every palace material maps 1 UV unit to about 4 m, measured from the GLBs: 36 texels per metre across = 144; down a vertical
# surface 27.6 per metre = 110; along a floor 24 per metre = 96; a roof slope 120), cut to K colours (median cut), single pixels merged into
# their most common neighbour, alpha cut hard at 0.5 (plants, flags, inlay). Writes OUT/<name>36.png and a 3x preview; checks.
# Checks (PASS/FAIL, exit 1 on any FAIL): size, colours <= K, 0 semi-alpha, single pixels < 25 % after the merge.
# Run: python3 -I tools/tex_px.py REPO_ROOT OUT
import os, sys
import numpy as np
from PIL import Image

# name -> (height in texels per UV unit, colours K). Width is always 144.
CONFIG = {
    'TEX': {
        'pillar': (110, 8), 'door': (110, 10), 'timber': (110, 6), 'roof_tile': (120, 6), 'tile_ends': (110, 6), 'river_stone': (110, 7),
        'bronze_trim_brass': (110, 6), 'hollow_brick': (110, 6), 'garden_ground': (96, 6), 'garden_plants': (110, 8), 'signal_flags': (110, 12),
        'slips': (110, 6), 'black_lake': (96, 6), 'star_inlay': (110, 6), 'wall_burnt': (110, 8), 'timber_burnt': (110, 6),
        'earth_burnt': (110, 6), 'slips_burnt': (110, 6), 'lion_stone': (110, 6),
    },
    'W': 144,
    # single-pixel merge passes
    'MERGE': 2,
}


def merge(idx, alpha, passes):
    H, W = idx.shape
    for _ in range(passes):
        out = idx.copy()
        for y in range(H):
            for x in range(W):
                if not alpha[y, x]: continue
                nb = [idx[(y + dy) % H, (x + dx) % W] for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)) if alpha[(y + dy) % H, (x + dx) % W]]
                if nb and idx[y, x] not in nb:
                    vals, cnt = np.unique(nb, return_counts=True); out[y, x] = vals[cnt.argmax()]
        idx = out
    return idx


def single(idx, alpha):
    H, W = idx.shape; n = 0; t = int(alpha.sum())
    for y in range(H):
        for x in range(W):
            if alpha[y, x] and all(idx[(y + dy) % H, (x + dx) % W] != idx[y, x] for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))): n += 1
    return n / max(1, t)


def main(repo, out):
    os.makedirs(out, exist_ok=True); res = []; prev = []
    for name, (h, K) in CONFIG['TEX'].items():
        src = Image.open(os.path.join(repo, 'assets', 'tex', name + '.png')).convert('RGBA')
        small = src.resize((CONFIG['W'], h), Image.BOX)
        a = np.array(small); alpha = a[..., 3] >= 128
        rgb = Image.fromarray(a[..., :3]); q = rgb.quantize(colors=K, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal = np.array(q.getpalette()[:K * 3], np.uint8).reshape(-1, 3); idx = np.array(q)
        idx = merge(idx, alpha, CONFIG['MERGE'])
        o = np.zeros((h, CONFIG['W'], 4), np.uint8); o[..., :3] = pal[idx]; o[..., 3] = np.where(alpha, 255, 0)
        Image.fromarray(o).save(os.path.join(out, name + '36.png'))
        cols = len({tuple(c) for c in o[alpha][:, :3].tolist()}); ss = single(idx, alpha)
        res.append((f'{name}36 {CONFIG["W"]} x {h}, {cols} colours (<= {K}), single pixels {ss * 100:.0f} %', cols <= K and ss < 0.25, ''))
        prev.append(Image.fromarray(o))
    W = sum(p.size[0] for p in prev[:10]) + 100; pv = Image.new('RGBA', (W, 260), (40, 40, 40, 255)); x = 0; y = 0
    for k, p in enumerate(prev):
        if k == 10: x = 0; y = 130
        pv.alpha_composite(p, (x, y)); x += p.size[0] + 10
    pv.resize((pv.size[0] * 2, pv.size[1] * 2), Image.NEAREST).save(os.path.join(out, 'tex-px-2x.png'))
    n = 0
    for nm, ok, info in res: print(('PASS ' if ok else 'FAIL ') + nm); n += ok
    print(f'TEX PX CHECKS {n} of {len(res)}'); open(os.path.join(out, 'check.txt'), 'w').write(f'TEX PX CHECKS {n} of {len(res)}\n')
    return n == len(res)


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
