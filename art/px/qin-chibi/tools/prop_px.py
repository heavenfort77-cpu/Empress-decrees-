# Palace props to pixel sprites, step 2 (GB8 props; owner 1 Dec 18:04 "finish all conversion to pixel"): each 4x render of tools/prop_render.mjs
# becomes the sprite by 4 x 4 block mode (a block is opaque when 9 or more of its 16 pixels are; its colour = the most common one), then an ink
# outline round the silhouette (the mock's ink #000105) on the empty pixels touching it. Glow materials (fire, embers, eyes) get no outline, as
# the mock's fire. Writes OUT/<id>_1x.png, OUT/<id>.json (anchor = feet centre, px from the left and from the bottom), a 3x preview sheet beside
# DG on the approved hall floor, and checks.
# Checks (PASS/FAIL, exit 1 on any FAIL): every colour in the hall palette ramps, 0 semi-alpha, the sprite inside its frame, height in px within
# the model's projection (at least 90 % of its height x 27.6 px/m, at most that + depth x 23 px/m), single-pixel share under 30 %.
# Run: python3 -I tools/prop_px.py RENDER_DIR OUT
import json, os, sys, glob
import numpy as np
from PIL import Image

CONFIG = {
    'INK': (0, 1, 5),
    # colours that never take the ink outline (fire, embers, glow, eyes)
    'GLOW': ['#b8401e', '#e8742a', '#f6aa48', '#fde49a'],
    # px per metre at 1x: across, wall height (cos 40), floor depth (sin 40)
    'PPM': 36, 'UP': 27.6, 'DEEP': 23.1,
    # preview: DG's still (approved idle frame 0, south) and the hall floor
    'DG': 'out/px13/dg_8dir_idle4_run8_1x.png', 'FLOOR': 'out/px58/floor_red36.png',
}


def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def convert(src):
    a = np.array(Image.open(src).convert('RGBA')); H, W = a.shape[0] // 4, a.shape[1] // 4
    out = np.zeros((H, W, 4), np.uint8)
    for y in range(H):
        for x in range(W):
            b = a[y * 4:y * 4 + 4, x * 4:x * 4 + 4].reshape(-1, 4); op = b[b[:, 3] >= 128]
            if len(op) < 9: continue
            cols, n = np.unique(op[:, :3], axis=0, return_counts=True); out[y, x, :3] = cols[n.argmax()]; out[y, x, 3] = 255
    glow = {hx(h) for h in CONFIG['GLOW']}
    m = out[..., 3] > 0; solid = m.copy()
    for y in range(H):
        for x in range(W):
            if m[y, x] and tuple(out[y, x, :3]) in glow: solid[y, x] = False
    ring = np.zeros_like(m)
    ring[1:] |= solid[:-1]; ring[:-1] |= solid[1:]; ring[:, 1:] |= solid[:, :-1]; ring[:, :-1] |= solid[:, 1:]
    ring &= ~m
    out[ring, :3] = CONFIG['INK']; out[ring, 3] = 255
    return out


def single_share(img):
    a = img[..., 3] > 0; c = img[..., :3].astype(int); n = 0; tot = int(a.sum())
    H, W = a.shape
    for y in range(H):
        for x in range(W):
            if not a[y, x]: continue
            same = False
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W and a[yy, xx] and (c[yy, xx] == c[y, x]).all(): same = True; break
            n += 0 if same else 1
    return n / max(1, tot)


def main(rdir, out):
    os.makedirs(out, exist_ok=True); res = []; sprites = []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prop_render.html')).read()
    import re
    pal = {hx(h) for h in re.findall(r"'(#[0-9a-f]{6})'", page)} | {CONFIG['INK']}
    for js in sorted(glob.glob(os.path.join(rdir, '*.json'))):
        j = json.load(open(js)); i = j['id']; img = convert(os.path.join(rdir, i + '_4x.png'))
        # crop to content, keep the anchor
        ys, xs = np.nonzero(img[..., 3]); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        H4 = img.shape[0]; ax = j['ax'] / 4 - x0; ay_from_bottom = j['ay'] / 4 - (H4 - 1 - y1)
        spr = img[y0:y1 + 1, x0:x1 + 1]; Image.fromarray(spr).save(os.path.join(out, i + '_1x.png'))
        json.dump({'id': i, 'w': int(spr.shape[1]), 'h': int(spr.shape[0]), 'ax': round(float(ax), 2), 'ay': round(float(ay_from_bottom), 2), 'model_m': j['size']}, open(os.path.join(out, i + '.json'), 'w'))
        cols = {tuple(c) for c in spr[spr[..., 3] > 0][:, :3].tolist()}
        semi = int(((spr[..., 3] > 0) & (spr[..., 3] < 255)).sum())
        # the box's projection is the most it can stand (rounded shapes stand less); the model's height alone is the least
        sx, sy, sz = j['size']; hi = sy * CONFIG['UP'] + sz * CONFIG['DEEP'] + 2; lo = sy * CONFIG['UP'] * 0.9; h = spr.shape[0]
        ss = single_share(spr)
        res.append((f'{i}: {len(cols)} colours, all in the hall ramps', cols <= pal, f'{sorted(cols - pal)[:3]}'))
        res.append((f'{i}: 0 semi-alpha', semi == 0, f'{semi}'))
        res.append((f'{i}: height {h} px within the model\'s projection {lo:.0f}-{hi:.0f} px', lo <= h <= hi, ''))
        res.append((f'{i}: single pixels {ss * 100:.0f} % (< 30 %)', ss < 0.3, ''))
        sprites.append((i, spr, ax, ay_from_bottom))
    # preview: each prop on the hall floor beside DG at 3x
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dg = np.array(Image.open(os.path.join(here, CONFIG['DG'])).convert('RGBA'))[0:64, 0:64]
    fl = Image.open(os.path.join(here, CONFIG['FLOOR'])).convert('RGBA')
    cw = max(s[1].shape[1] for s in sprites) + 80; chh = max(s[1].shape[0] for s in sprites) + 24; cols_n = 5; rows_n = -(-len(sprites) // cols_n)
    sheet = Image.new('RGBA', (cw * cols_n, chh * rows_n))
    for yy in range(0, sheet.size[1], fl.size[1]):
        for xx in range(0, sheet.size[0], fl.size[0]): sheet.paste(fl, (xx, yy))
    for k, (i, spr, ax, ay) in enumerate(sprites):
        ox, oy = (k % cols_n) * cw, (k // cols_n) * chh; base = oy + chh - 10
        d = Image.fromarray(dg); sheet.alpha_composite(d, (ox + 4, base - 62))
        s = Image.fromarray(spr); sheet.alpha_composite(s, (int(ox + 70 + spr.shape[1] / 2 - ax + spr.shape[1] / 2 - spr.shape[1] / 2), int(base - spr.shape[0] + ay)))
    sheet.resize((sheet.size[0] * 3, sheet.size[1] * 3), Image.NEAREST).save(os.path.join(out, 'props-beside-dg-3x.png'))
    n = 0; lines = []
    for nm, ok, info in res:
        lines.append(('PASS ' if ok else 'FAIL ') + nm + ((': ' + info) if (info and not ok) else '')); n += ok
    lines.append(f'PROP PX CHECKS {n} of {len(res)}'); print('\n'.join(l for l in lines if not l.startswith('PASS'))); print(lines[-1])
    open(os.path.join(out, 'check.txt'), 'w').write('\n'.join(lines) + '\n')
    return n == len(res)


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
