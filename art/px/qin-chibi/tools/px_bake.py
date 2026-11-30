# Qin Chibi Court: bake a generated 512 px image back to a 64 px sprite (PX14 sprite detail generator, step 2).
# The silhouette and outline come from the code-rendered sprite (so size, direction and outline stay ours);
# the generated picture only supplies the colours inside: block colour per sprite pixel, snapped to the anchor palette.
# Run: python3 px_bake.py GENERATED_PNG CODE_SPRITE_PNG ANCHOR_DIR OUT_PNG [x_offset]
import sys, glob, os
import numpy as np
from PIL import Image

# ===== CONFIG =====
CONFIG = {
    # upscale of the init image (64 px sprite -> 512 px)
    'SCALE': 8,
    # most colours kept per sprite (anchor: 35 to 59)
    'MAX_COLOURS': 40,
    # ink colour of the outline
    'INK': (0, 1, 5),
    # share of each 8 x 8 block read (the centre), to avoid colour bleeding from neighbours
    'CORE': 0.5,
}

def anchor_palette(d):
    cols = set()
    for f in glob.glob(os.path.join(d, '**', '*.png'), recursive=True):
        a = np.array(Image.open(f).convert('RGBA'))
        cols |= set(map(tuple, a[a[..., 3] > 0][:, :3].tolist()))
    return np.array(sorted(cols), float)

def lab(rgb):
    # sRGB -> OKLab
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]
    m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)

def bake(gen, sprite, pal, xoff=0):
    S = CONFIG['SCALE']; g = np.array(gen.convert('RGB'), float)[:, xoff:xoff + 64 * S]
    sp = np.array(sprite.convert('RGBA')); N = 64
    ink = (sp[..., 3] > 0) & (sp[..., :3].astype(int).sum(2) < 40)
    body = (sp[..., 3] > 0) & ~ink
    k = int(S * (1 - CONFIG['CORE']) / 2)
    out = np.zeros((N, N, 4), np.uint8); plab = lab(pal)
    idx = np.full((N, N), -1, int)
    for y, x in zip(*np.where(body)):
        blk = g[y * S + k:(y + 1) * S - k, x * S + k:(x + 1) * S - k].reshape(-1, 3)
        idx[y, x] = int(np.argmin(((plab - lab(np.median(blk, 0))) ** 2).sum(1)))
    # colour cap: the rarest colours move to their nearest kept colour
    used, cnt = np.unique(idx[idx >= 0], return_counts=True)
    keep = used[np.argsort(-cnt)][:CONFIG['MAX_COLOURS']]
    for u in used:
        if u not in keep: idx[idx == u] = keep[np.argmin(((plab[keep] - plab[u]) ** 2).sum(1))]
    m = idx >= 0
    out[m, :3] = pal[idx[m]].astype(np.uint8); out[m, 3] = 255
    out[ink, :3] = CONFIG['INK']; out[ink, 3] = 255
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
    return dict(h=int(ys.max() - ys.min() + 1), colours=len(set(key[al].tolist())), single=100 * single / al.sum(), run=float(np.mean(runs)))

if __name__ == '__main__':
    a = sys.argv
    out = bake(Image.open(a[1]), Image.open(a[2]), anchor_palette(a[3]), int(a[5]) if len(a) > 5 else 0)
    Image.fromarray(out).save(a[4]); m = measure(out)
    print(os.path.basename(a[4]), 'h %d colours %d single %.0f%% run %.2f' % (m['h'], m['colours'], m['single'], m['run']))
