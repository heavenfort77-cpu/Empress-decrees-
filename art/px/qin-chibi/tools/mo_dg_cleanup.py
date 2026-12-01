# Qin Chibi Court: 墨甲 clean-up and DG's dagger tip (PX56, the open items in STUDY.md "Open"), round 1, ONE sample each.
# 墨甲 (his PixelLab sprite, pixellab/characters/Idle_2; prompt: "bronze face mask with narrow dark eye slits", "dark brown lacquered
# plates with a bronze rivet on each"): the generated face is skin with eyes, so the face becomes the bronze mask with a dark slit; the
# colours are cut to 28 for the whole sheet (k-means on his own colours; no new colours); a bronze rivet set on the plate rows. The silhouette is not touched. The source sprite is not replaced: this writes a sample sheet.
# DG: his scroll shows "a short bronze dagger tip" in the prompt but not in the sprite: dg_attack.blade (approved route of PX40/PX41)
# draws the first share of the blade out of the scroll end on the still. Scroll in the same hand in every view: NOT done (needs his arms
# redrawn per view; owner's call).
# Run: python3 -I mo_dg_cleanup.py OUTDIR
import sys, os, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import tiger_render as T
import dg_attack as DA

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ===== CONFIG =====
CONFIG = {
    'MO': 'pixellab/characters/Idle_2/Idle/rotations', 'DG': 'out/px13/dg_8dir_idle4_run8_1x.png',
    # Qin ramps the colours are snapped to (tiger_render RAMPS) plus the hall's vermilion pair
    'RAMPS': ('bronze', 'lacquer', 'gold', 'fire'), 'EXTRA': ('#7d2025', '#a8321e'),
    # colours kept for the whole 8-view sheet (hero standard 26-28), outline ink included
    'N_COLOURS': 28,
    # an outline pixel: every channel at or below this
    'INK_MAX': 20,
    # skin: pink-peach (red well over green, green only a little over blue: bronze and gold have green far over blue), light;
    # searched only in the head (upper HEAD_SHARE of the sprite's rows)
    'SKIN': dict(rg=20, gb_max=40, r=150), 'HEAD_SHARE': 0.42,
    # eye whites inside the face: all channels at or above this
    'EYE_MIN': 200,
    # rivet grid on the plates: every RIV_DX columns, every RIV_DY rows (alternate rows offset by half), plate = the darkest PLATE_TONES bronze tones
    'RIV_DX': 4, 'RIV_DY': 3, 'PLATE_LUM': 70,
    # k-means restarts (the lowest colour error is kept)
    'KMEANS_SEEDS': 4,
    # DG's dagger tip: share of the attack blade shown out of the scroll end on the still
    'TIP_SHARE': 0.3,
}
ORDER = D.ORDER
def hx(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def lab(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]; m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]; l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)
def lum(c): return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

def stats(img):
    a = img[..., 3] > 0; cols = set(map(tuple, img[a][:, :3])); single = 0
    for y, x in zip(*np.where(a)):
        c = tuple(img[y, x, :3]); same = any(0 <= y + dy < 64 and 0 <= x + dx < 64 and img[y + dy, x + dx, 3] and tuple(img[y + dy, x + dx, :3]) == c for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)))
        single += not same
    return len(cols), 100.0 * single / a.sum()

def is_skin(r, g, b):
    S = CONFIG['SKIN']; return r - g >= S['rg'] and 0 <= g - b <= S['gb_max'] and r >= S['r']

def mask_face(img, f):
    out = img.copy(); a = img[..., 3] > 0; rows = np.where(a.any(1))[0]; top, bot = rows.min(), rows.max(); hb = int(top + CONFIG['HEAD_SHARE'] * (bot - top))
    S = CONFIG['SKIN']; bronze = [hx(c) for c in T.RAMPS['bronze']]; slit = hx(T.RAMPS['lacquer'][0]); n_skin = 0; n_slit = 0
    face = np.zeros(a.shape, bool)
    for y in range(top, hb + 1):
        for x in np.where(a[y])[0]:
            r, g, b = (int(v) for v in img[y, x, :3])
            if is_skin(r, g, b): face[y, x] = True
    if f[1] < -0.3 or not face.any(): return out, 0, 0, face
    ys, xs = np.where(face); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    # eye row: the row of the face box with the most eye whites (or the lightest row)
    box = img[y0:y1 + 2, x0:x1 + 1]; wh = ((box[..., :3] >= CONFIG['EYE_MIN']).all(-1) & (box[..., 3] > 0)).sum(1)
    ey = y0 + int(wh.argmax())
    lums = sorted(lum(hx(c)) for c in T.RAMPS['bronze'])
    for y, x in zip(ys, xs):
        L = lum(img[y, x, :3]); out[y, x, :3] = min(bronze, key=lambda c: abs(lum(c) - L * 0.9)); n_skin += 1
    for x in range(x0, x1 + 1):
        if a[ey, x] and (face[ey, x] or (img[ey, x, :3] >= CONFIG['EYE_MIN']).all()): out[ey, x, :3] = slit; n_slit += 1
    return out, n_skin, n_slit, face

def main(outdir):
    os.makedirs(outdir, exist_ok=True); lines = []; res = []
    def chk(name, ok, info): res.append(ok); lines.append(('PASS ' if ok else 'FAIL ') + f'{name}: {info}')
    mo = [np.array(Image.open(os.path.join(ROOT, CONFIG['MO'], v + '.png')).convert('RGBA')) for v in ORDER]
    for m in mo: m[m[..., 3] < 128] = 0; m[m[..., 3] > 0, 3] = 255
    before = [stats(m) for m in mo]
    # 1) colours cut to N for the whole sheet by k-means in OKLab on his OWN colours, each centre snapped to the nearest colour he already
    #    uses (no new colours; outline ink kept). Round 1 snapped to the Qin ramps and merged lone pixels: it turned the lamellar grid and
    #    the face to mush (lead's look), so the ramps are only the mask's source now.
    from scipy.cluster.vq import kmeans2
    allpx = np.concatenate([m[m[..., 3] > 0][:, :3] for m in mo]); isink = (allpx <= CONFIG['INK_MAX']).all(1)
    u, cnt = np.unique(allpx[~isink], axis=0, return_counts=True); UL = lab(u); best = None
    for seed in range(CONFIG['KMEANS_SEEDS']):
        cen, _ = kmeans2(np.repeat(UL, np.minimum(cnt, 50), axis=0), CONFIG['N_COLOURS'] - 1, seed=seed, minit='++', iter=30)
        pal = u[np.unique(np.argmin(((UL[:, None] - cen[None]) ** 2).sum(-1), 0))]
        e = (((UL[:, None] - lab(pal)[None]) ** 2).sum(-1).min(1) * cnt).sum()
        if best is None or e < best[0]: best = (e, pal)
    keep = best[1]; KL = lab(keep)
    # one outline colour: his most used near-black
    iu, ic = np.unique(allpx[isink], axis=0, return_counts=True); ink_c = tuple(int(v) for v in iu[ic.argmax()])
    clean = []
    for m in mo:
        o = m.copy(); a = o[..., 3] > 0; px = o[a][:, :3]; ik = (px <= CONFIG['INK_MAX']).all(1)
        o[a, :3] = np.where(ik[:, None], np.array(ink_c), keep[np.argmin(((lab(px)[:, None] - KL[None]) ** 2).sum(-1), 1)]); clean.append(o)
    # 2) the face becomes the bronze mask with an eye slit: skin pixels take the palette's bronze tone nearest their lightness (bronze =
    #    palette colours with green far over blue), the eye row becomes the darkest palette colour across the face
    bronze_p = [tuple(int(v) for v in c) for c in keep if int(c[1]) - int(c[2]) > CONFIG['SKIN']['gb_max'] and c[0] > c[1]]
    dark = tuple(int(v) for v in keep[np.argmin([lum(c) for c in keep])])
    skins = []; slits = []
    for v, o in zip(ORDER, clean):
        f = D.DIRS[v]['f']; a = o[..., 3] > 0; rows = np.where(a.any(1))[0]; hb = int(rows.min() + CONFIG['HEAD_SHARE'] * (rows.max() - rows.min()))
        face = np.zeros(a.shape, bool)
        for y in range(rows.min(), hb + 1):
            for x in np.where(a[y])[0]:
                if is_skin(*(int(t) for t in o[y, x, :3])): face[y, x] = True
        if f[1] < -0.3 or face.sum() < 4: skins.append(0); slits.append(0); continue
        ys, xs = np.where(face); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        box = o[y0:y1 + 1, x0:x1 + 1]; eyes = (((box[..., :3] >= CONFIG['EYE_MIN']).all(-1)) | ((box[..., :3] <= 70).all(-1))) & (box[..., 3] > 0)
        ey = y0 + int(eyes.sum(1).argmax())
        for y, x in zip(ys, xs):
            L = lum(o[y, x, :3]); o[y, x, :3] = min(bronze_p, key=lambda c: abs(lum(c) - L))
        n = 0
        for x in range(x0, x1 + 1):
            if a[ey, x] and (face[ey, x] or eyes[ey - y0, x - x0]): o[ey, x, :3] = dark; n += 1
        skins.append(int(face.sum())); slits.append(n)
    # 3) a bronze rivet on the plate rows: a light palette bronze set on a staggered grid where a pixel and its left and right neighbours are dark plate
    plate = {tuple(int(v) for v in c) for c in keep if lum(c) < CONFIG['PLATE_LUM'] and int(c[0]) >= int(c[2])}
    riv = max(bronze_p, key=lum); rivets = []
    for o in clean:
        a = o[..., 3] > 0; rows = np.where(a.any(1))[0]; body0 = int(rows.min() + CONFIG['HEAD_SHARE'] * (rows.max() - rows.min())); n = 0
        for y in range(body0, rows.max() - 2):
            if y % CONFIG['RIV_DY'] != 1: continue
            off = (CONFIG['RIV_DX'] // 2) * ((y // CONFIG['RIV_DY']) % 2)
            for x in range(1, 63):
                if (x + off) % CONFIG['RIV_DX']: continue
                if all(a[y, x + dx] and tuple(int(t) for t in o[y, x + dx, :3]) in plate for dx in (-1, 0, 1)): o[y, x, :3] = riv; n += 1
        rivets.append(n)
    after = [stats(o) for o in clean]
    sheet_cols = len({tuple(p) for o in clean for p in o[o[..., 3] > 0][:, :3]})
    chk('mo silhouette', all(((c[..., 3] > 0) == (m[..., 3] > 0)).all() for c, m in zip(clean, mo)), 'alpha identical to his sprite in all 8 views')
    chk('mo colours', sheet_cols <= CONFIG['N_COLOURS'] + 1, f'{sheet_cols} colours for the whole 8-view sheet (was {len({tuple(p) for m in mo for p in m[m[..., 3] > 0][:, :3]})}); per view ' + ', '.join(f'{b[0]}->{a_[0]}' for b, a_ in zip(before, after)))
    chk('mo lone pixels', all(a_[1] < b[1] for b, a_ in zip(before, after)), 'single-pixel share per view ' + ', '.join(f'{b[1]:.0f}->{a_[1]:.0f}%' for b, a_ in zip(before, after)))
    front = [i for i, v in enumerate(ORDER) if D.DIRS[v]['f'][1] > -0.3]
    def head_rows(c): r = np.where(c[..., 3].any(1))[0]; return int(r.min() + CONFIG['HEAD_SHARE'] * (r.max() - r.min()))
    left = [sum(1 for y, x in zip(*np.where(c[..., 3] > 0)) if is_skin(*(int(v) for v in c[y, x, :3])) and y <= head_rows(c)) for c in clean]
    chk('mo mask', all(skins[i] > 0 and slits[i] >= 3 and left[i] == 0 for i in front if skins[i] > 0) and sum(skins[i] > 0 for i in front) >= 3,
        'face px turned to bronze / slit px per view: ' + ', '.join(f'{ORDER[i]} {skins[i]}/{slits[i]}' for i in front) + '; skin px left in the head ' + str([left[i] for i in front]))
    chk('mo rivets', all(rivets[i] >= 6 for i in range(8)), 'rivets per view ' + str(rivets))
    # DG's dagger tip
    dgs = np.array(Image.open(os.path.join(ROOT, CONFIG['DG'])).convert('RGBA')); dg_b, dg_a = [], []; tips = []
    for i, v in enumerate(ORDER):
        b = dgs[64 * i:64 * i + 64, 0:64].copy(); o = b.copy(); DA.blade(o, b, v, CONFIG['TIP_SHARE'], False)
        tips.append(int(((o != b).any(-1)).sum())); dg_b.append(b); dg_a.append(o)
    pal_ok = all(set(map(tuple, o[o[..., 3] > 0][:, :3])) <= set(map(tuple, b[b[..., 3] > 0][:, :3])) for b, o in zip(dg_b, dg_a))
    chk('dg tip', all(t >= 2 for i, t in enumerate(tips) if ORDER[i] not in DA.CONFIG['BEHIND']) and pal_ok,
        'tip px per view ' + str(tips) + f' (north views drawn only where clear of his body); his own colours only: {pal_ok}')
    # files
    Image.fromarray(np.concatenate(clean, 1)).save(os.path.join(outdir, 'mo_clean_8dir_1x.png'))
    Image.fromarray(np.concatenate(dg_a, 1)).save(os.path.join(outdir, 'dg_tip_8dir_1x.png'))
    bg = (150, 84, 72, 255)
    def pair(top, bot, path):
        W = Image.new('RGBA', (512, 128), bg); W.alpha_composite(Image.fromarray(np.concatenate(top, 1)), (0, 0)); W.alpha_composite(Image.fromarray(np.concatenate(bot, 1)), (0, 64))
        W.resize((2048, 512), Image.NEAREST).save(path)
    pair(mo, clean, os.path.join(outdir, 'mo-before-top-after-bottom-4x.png')); pair(dg_b, dg_a, os.path.join(outdir, 'dg-before-top-tip-bottom-4x.png'))
    json.dump(dict(colours_before=[b[0] for b in before], colours_after=[a_[0] for a_ in after], single_before=[round(b[1], 1) for b in before],
                   single_after=[round(a_[1], 1) for a_ in after], sheet_colours=sheet_cols, rivets=rivets, dg_tip_px=tips), open(os.path.join(outdir, 'measure.json'), 'w'), indent=1)
    lines.append(f'CLEANUP CHECKS {sum(res)} of {len(res)}'); print('\n'.join(lines)); open(os.path.join(outdir, 'check.txt'), 'w').write('\n'.join(lines) + '\n')
    return all(res)

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
