# Qin Chibi Court: DG hit flinch (3 frames) and death (6 frames) in all 8 directions (PX54, lead's "do it all" list), round 1.
# Route: the approved code route of dg_move8.py (painted pixels moved, nothing repainted): the source is DG's approved idle frame 0 from
# out/px13/dg_8dir_idle4_run8_1x.png (robe two steps lighter, as approved there). Hit = head and chest rows pushed back from the blow
# (away from his facing), then back to the still. Death = recoil, buckle (the body sinks over the legs), sink deeper, tip, lie, settle.
# Lying = the standing sprite turned a quarter (exact pixel rotation, toward his back) for the side and diagonal views, or shortened on
# screen (rows dropped, nearest) for the front and back views, where he falls toward or away from the camera; it rests on the ground row.
# Run: python3 -I dg_hurt8.py OUTDIR
import sys, os, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ===== CONFIG =====
CONFIG = {
    # the approved idle sheet (frame 0 of each row = the still)
    'SRC': 'out/px13/dg_8dir_idle4_run8_1x.png',
    # hit flinch: (head px back, chest px back) per frame; the last frame is the still; ms per frame (a GUESS: 2-3 frames read as a flinch at 60 fps)
    'HIT': [(2, 1), (1, 1), (0, 0)], 'HIT_MS': [50, 50, 60],
    # death: recoil (head, chest px back), then the body's sink in px for the buckle frames; ms per frame (GUESSES, no measured reference)
    'DEATH_RECOIL': (2, 1), 'DEATH_SINK': (4, 8), 'DEATH_MS': [80, 100, 120, 80, 150, 400],
    # tip frame: rotation in degrees toward the back (nearest neighbour; one short frame), lying: quarter turn
    'TIP_DEG': 45,
    # front and back views: share of the rows kept when he lies along the camera's line
    'LIE_ROWS': 0.45,
    # settle: the lying body drops this many px of its upper side (a slump), last frame
    'SETTLE': 1,
}
ORDER = D.ORDER

def shift_upper(base, d, head_px, chest_px, fx):
    out = np.zeros_like(base)
    D.shift_rows(base, out, d['chest'] + 1, 63, 0, 0)
    D.shift_rows(base, out, d['head'] + 1, d['chest'], int(round(-chest_px * fx)), 0)
    D.shift_rows(base, out, 0, d['head'], int(round(-head_px * fx)), 0)
    return out

def sink(base, d, px, ground):
    # the body above the robe's last row sinks px; the legs under it are covered (kneeling): rows below the robe are dropped by px
    out = np.zeros_like(base); r = d['robe']
    D.shift_rows(base, out, 0, r, 0, px)
    D.shift_rows(base, out, r + 1 + px, 63, 0, 0)
    return out

def place(img, ground):
    # crop to content and stand it on the ground row, centred on the cell's middle column
    ys, xs = np.where(img[..., 3] > 0); c = img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.zeros((64, 64, 4), np.uint8); h, w = c.shape[:2]; x0 = 32 - w // 2; y0 = ground - h + 1
    out[max(0, y0):y0 + h, max(0, x0):x0 + w] = c[max(0, -y0):, max(0, -x0):][:64 - max(0, y0), :64 - max(0, x0)]
    return out

def rot_nearest(img, deg):
    # nearest-neighbour rotation about the centre (keeps the palette exactly)
    a = math.radians(deg); H, W = img.shape[:2]; S = int(math.ceil(math.hypot(H, W))) + 2
    yy, xx = np.mgrid[0:S, 0:S].astype(float); cy = cx = S / 2
    sx = (xx - cx) * math.cos(a) + (yy - cy) * math.sin(a) + W / 2; sy = -(xx - cx) * math.sin(a) + (yy - cy) * math.cos(a) + H / 2
    ix, iy = np.round(sx).astype(int), np.round(sy).astype(int); ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
    out = np.zeros((S, S, 4), np.uint8); out[ok] = img[iy[ok], ix[ok]]; return out

def lie(base, d, ground, settle=0):
    fx, fy = d['f']
    if abs(fx) > 0.3:
        # a quarter turn toward his back: head ends on the side opposite his facing
        k = 1 if fx > 0 else -1; img = np.rot90(base, k)
    else:
        rows = np.where(base[..., 3].any(1))[0]; keep = np.round(np.linspace(rows.min(), rows.max(), max(2, int(len(rows) * CONFIG['LIE_ROWS'])))).astype(int)
        # seen from the front or back the lying body keeps its head up-screen, shortened along the camera line
        img = base[keep]
    if settle:
        img = img.copy(); ys = np.where(img[..., 3].any(1))[0]; top = ys.min()
        # slump: the upper half of the lying body drops settle px
        mid = (ys.min() + ys.max()) // 2; up = img[:mid].copy(); img[:mid] = 0
        img[settle:mid + settle] = np.where(up[..., 3:4] > 0, up, img[settle:mid + settle])
    return place(img, ground)

def checks(name, frames, base, ground):
    fails = []; pal = set(map(tuple, base[base[..., 3] > 0][:, :3]))
    from scipy import ndimage
    def loose(a):
        lab, n = ndimage.label(a, structure=np.ones((3, 3)))
        if n <= 1: return 0
        sz = np.bincount(lab.ravel())[1:]; return int(sz.sum() - sz.max())
    n0 = loose(base[..., 3] > 0)
    for i, f in enumerate(frames):
        a = f[..., 3] > 0; ys, xs = np.where(a)
        if ys.max() != ground: fails.append(f'{name}{i} lowest pixel on row {ys.max()}, ground is {ground}')
        if xs.min() == 0 or xs.max() == 63 or (ys.min() == 0 and np.where(base[..., 3].any(1))[0].min() > 0): fails.append(f'{name}{i} touches the edge of the cell')
        if set(np.unique(f[..., 3])) - {0, 255}: fails.append(f'{name}{i} semi-alpha')
        if set(map(tuple, f[a][:, :3])) - pal: fails.append(f'{name}{i} colours outside his palette')
        if loose(a) > n0: fails.append(f'{name}{i} {loose(a) - n0} px not attached')
    return fails

def main(out):
    os.makedirs(out, exist_ok=True); src = np.array(Image.open(os.path.join(ROOT, CONFIG['SRC'])).convert('RGBA'))
    rows = []; lines = []; bad = 0
    for i, v in enumerate(ORDER):
        d = D.DIRS[v]; fx, fy = d['f']; base = src[64 * i:64 * i + 64, 0:64].copy()
        ground = int(np.where(base[..., 3].any(1))[0].max())
        hit = [shift_upper(base, d, h, c, fx if abs(fx) > 0.3 else 0) if (h or c) else base.copy() for h, c in CONFIG['HIT']]
        # front and back views: the blow pushes him straight back along the camera line: head and chest drop 1 px instead
        if abs(fx) <= 0.3:
            hit = []
            for h, c in CONFIG['HIT']:
                o = np.zeros_like(base); D.shift_rows(base, o, d['chest'] + 1, 63, 0, 0); D.shift_rows(base, o, d['head'] + 1, d['chest'], 0, min(1, c)); D.shift_rows(base, o, 0, d['head'], 0, min(1, h)); hit.append(o if (h or c) else base.copy())
        rh, rc = CONFIG['DEATH_RECOIL']; s1, s2 = CONFIG['DEATH_SINK']
        rec = hit[0] if abs(fx) <= 0.3 else shift_upper(base, d, rh, rc, fx)
        k1, k2 = sink(base, d, s1, ground), sink(base, d, s2, ground)
        k1, k2 = place(k1, ground), place(k2, ground)
        if abs(fx) > 0.3: tip = place(rot_nearest(k2, CONFIG['TIP_DEG'] * (-1 if fx > 0 else 1)), ground)
        else:
            # front and back views: the tip is the sunk body shortened halfway toward the lying share
            rows_ = np.where(k2[..., 3].any(1))[0]; keep = np.round(np.linspace(rows_.min(), rows_.max(), int(len(rows_) * (1 + CONFIG['LIE_ROWS']) / 2))).astype(int); tip = place(k2[keep], ground)
        death = [rec, k1, k2, tip, lie(base, d, ground), lie(base, d, ground, CONFIG['SETTLE'])]
        fr = hit + death
        if not (hit[-1] == base).all(): lines.append(f'   {v} hit last frame differs from the still'); bad += 1
        fl = checks(v + ' hit', hit, base, ground) + checks(v + ' death', death, base, ground)
        bad += len(fl); lines += ['   ' + l for l in fl]; lines.insert(len(lines) - len(fl), ('PASS ' if not fl else 'FAIL ') + v)
        rows.append(np.concatenate(fr, 1))
    sheet = np.concatenate(rows, 0); Image.fromarray(sheet).save(os.path.join(out, 'dg_8dir_hit3_death6_1x.png'))
    meta = dict(frame=[64, 64], rows=ORDER, cols={'hit': [0, 2], 'death': [3, 8]}, hit_ms=CONFIG['HIT_MS'], death_ms=CONFIG['DEATH_MS'],
                note='hit ends on the still; death ends lying on the ground row (hold the last frame); timings are GUESSES', source=CONFIG['SRC'])
    json.dump(meta, open(os.path.join(out, 'dg_8dir_hit3_death6.json'), 'w'), indent=1)
    bg = (150, 84, 72, 255)
    def g(frames_cols, ms, path):
        fr = []
        for c in frames_cols:
            im = Image.new('RGBA', (512, 64), bg); im.alpha_composite(Image.fromarray(np.concatenate([rows[r][:, 64 * c:64 * c + 64] for r in range(8)], 1))); fr.append(im.resize((1536, 192), Image.NEAREST).convert('RGB'))
        fr[0].save(path, save_all=True, append_images=fr[1:], duration=ms, loop=0)
    g([0, 1, 2], CONFIG['HIT_MS'], os.path.join(out, 'dg-hit-8dir-3x.gif')); g([3, 4, 5, 6, 7, 8], CONFIG['DEATH_MS'], os.path.join(out, 'dg-death-8dir-3x.gif'))
    big = Image.new('RGBA', sheet.shape[1::-1], bg); big.alpha_composite(Image.fromarray(sheet)); big.resize((sheet.shape[1] * 3, sheet.shape[0] * 3), Image.NEAREST).save(os.path.join(out, 'dg-hit-death-8dir-3x.png'))
    n_ok = sum(1 for l in lines if l.startswith('PASS')); lines.append(f'HURT CHECKS {n_ok} of 8 directions (each: hit 3 + death 6 on the ground row, inside the cell, 0 semi-alpha, his own colours, no new loose pixels; hit ends on the still)')
    print('\n'.join(lines)); open(os.path.join(out, 'check.txt'), 'w').write('\n'.join(lines) + '\n')
    return bad == 0

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
