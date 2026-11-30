# Qin Chibi Court: DG movement sample (east view) built from the owner's PixelLab sprite.
# Method: Briar Prince kit (idle 4 frames = small rise + chin lift; run 8 frames, legs half a cycle apart, lean, lift pattern).
# Run: python3 dg_move.py EAST_PNG ROBE_OPTIONS_PNG OUTDIR
import sys, math, os
import numpy as np
from PIL import Image

# ===== CONFIG =====
CONFIG = {
    # robe choice: 0 = as generated, 2 = two steps lighter (assumed pick, owner has not confirmed)
    'ROBE_STEPS': 2,
    # run cadence, steps per second (art/tools/suit_blender.py RUN['dg'].cad)
    'CAD': 3.8,
    # idle loop length, seconds
    'IDLE_S': 1.0,
    # ground row of the feet in the 64 px frame
    'GROUND': 62,
    # hip point hidden under the robe (x, y) in the east sprite
    'HIP': (32, 47),
    # thigh and shin length, pixels
    'LEG': (7.5, 8.0),
    # body lift per frame of each half cycle, pixels (Briar RUN_LIFT pattern; 1 px is the most the 64 px frame allows: the sprite has 2 px of headroom)
    'LIFT': (0, -1, 0, 1),
    # forward lean: pixel shift of the head rows and the chest rows
    'LEAN': (2, 1),
    # first row of the robe hem block that swings with the legs
    'HEM_ROW': 47,
    # last row of the head block, last row of the chest block
    'HEAD_END': 26, 'CHEST_END': 39,
    # last robe row (legs are drawn below and behind it)
    'ROBE_END': 54,
    # hem swing at the lowest robe row, pixels
    'HEM_SWING': 2,
    # hair cord tail box (x0, y0, x1, y1): it follows the head one frame late
    'TAIL': (14, 10, 20, 22),
}
# One leg's (thigh, shin) angles in degrees at phases of the 8-frame cycle (Briar LEG_KEYS; thigh < 0 is forward).
LEG_KEYS = [(0.0, (-40, 30)), (1.3, (-32, 52)), (2.7, (38, 12)), (5.0, (-26, 92)), (8.0, (-40, 30))]
INK = (0, 0, 0, 255)
BOOT = [(27, 18, 32, 255), (47, 30, 45, 255), (132, 130, 140, 255)]
LEGC = [(36, 42, 62, 255), (52, 62, 86, 255)]

def run_leg(ph):
    ph %= 8
    for (p0, a0), (p1, a1) in zip(LEG_KEYS, LEG_KEYS[1:]):
        if p0 <= ph <= p1:
            f = (ph - p0) / (p1 - p0)
            return a0[0] * (1 - f) + a1[0] * f, a0[1] * (1 - f) + a1[1] * f
    return LEG_KEYS[0][1]

def robe_map(opt_png):
    # colour map from the owner's option sheet: panel 1 (as generated) -> panel 3 (two steps lighter)
    o = np.array(Image.open(opt_png).convert('RGB'))[::4, ::4]
    w = o.shape[1] // 3
    a, c = o[:, :w].reshape(-1, 3), o[:, 2 * w:3 * w].reshape(-1, 3)
    m = {}
    for p, q in zip(map(tuple, a), map(tuple, c)):
        if p != q: m.setdefault(p, {}).setdefault(q, 0); m[p][q] += 1
    return {p: max(d, key=d.get) for p, d in m.items()}

def relight(a, m):
    out = a.copy(); miss = 0
    keys = np.array(list(m), int)
    for y, x in zip(*np.where(a[..., 3] > 0)):
        p = tuple(int(v) for v in a[y, x, :3])
        if p in m: out[y, x, :3] = m[p]
        else:
            r, g, b = p
            # robe pixels not on the option sheet (other view): blue-grey cloth takes the nearest mapped colour's shift
            if b > r + 12 and b >= g and max(p) > 60:
                k = keys[np.argmin(((keys - p) ** 2).sum(1))]
                d = np.array(m[tuple(k)]) - k
                out[y, x, :3] = np.clip(np.array(p) + d, 0, 255); miss += 1
    return out, miss

def shift_rows(src, dst, r0, r1, dx, dy, xr=None):
    # copy rows r0..r1 of src into dst moved by (dx, dy); xr limits the columns
    blk = src[r0:r1 + 1].copy()
    if xr: 
        keep = np.zeros(blk.shape[:2], bool); keep[:, xr[0]:xr[1] + 1] = True; blk[~keep] = 0
    H, W = dst.shape[:2]
    for y in range(blk.shape[0]):
        for x in range(W):
            if blk[y, x, 3]:
                yy, xx = r0 + y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W: dst[yy, xx] = blk[y, x]

def draw_leg(img, hip, t, s, gy):
    L1, L2 = CONFIG['LEG']
    kx = hip[0] + L1 * math.sin(math.radians(-t)); ky = hip[1] + L1 * math.cos(math.radians(t))
    fx = kx + L2 * math.sin(math.radians(-(t + s))); fy = ky + L2 * math.cos(math.radians(t + s))
    pts = []
    for (x0, y0, x1, y1) in ((hip[0], hip[1], kx, ky), (kx, ky, fx, fy)):
        n = 14
        for i in range(n + 1):
            pts.append((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n))
    for (x, y) in pts:
        for dx in (-1, 0, 1):
            xx, yy = int(round(x)) + dx, int(round(y))
            if 0 <= yy <= gy and 0 <= xx < 64: img[yy, xx] = LEGC[0] if dx < 1 else LEGC[1]
    # boot: 7 x 4, toe forward; tilts by dropping the heel or the toe one pixel
    bx, by = int(round(fx)), min(int(round(fy)), gy)
    tilt = t + s
    for j in range(4):
        for i in range(-2, 5):
            if j == 0 and i > 2: continue
            yy = by - 3 + j + (1 if (tilt > 60 and i > 1) else 0) - (1 if (tilt < -15 and i > 1) else 0)
            xx = bx + i
            if 0 <= yy <= gy and 0 <= xx < 64:
                img[yy, xx] = BOOT[2] if (j == 3 and i > -2) else (BOOT[1] if j == 1 and i < 3 else BOOT[0])
    return by

def outline(img, region_rows):
    a = img[..., 3] > 0
    ol = np.zeros_like(a)
    ol[1:] |= a[:-1]; ol[:-1] |= a[1:]; ol[:, 1:] |= a[:, :-1]; ol[:, :-1] |= a[:, 1:]
    ol &= ~a
    ol[:region_rows] = False
    img[ol] = INK

def run_frame(base, k):
    C = CONFIG; G = C['GROUND']
    legs = np.zeros_like(base)
    tF, sF = run_leg(k); tB, sB = run_leg(k + 4)
    lift = C['LIFT'][k % 4]
    hip = (C['HIP'][0], C['HIP'][1] - lift)
    # far leg first, then the near leg over it
    f1 = draw_leg(legs, (hip[0] + 1, hip[1]), tB, sB, G - 1)
    f2 = draw_leg(legs, hip, tF, sF, G - 1)
    low = np.where(legs[..., 3].any(1))[0].max()
    if lift <= 0 and low < G - 1:   # a stance frame keeps one foot on the ground row
        legs = np.roll(legs, G - 1 - low, axis=0)
    outline(legs, 0)
    out = legs.copy()
    body = np.zeros_like(base)
    # hem: graded shear, the lowest rows follow the legs most (front edge forward with the leading knee, back edge trails)
    for r in range(C['HEM_ROW'], C['ROBE_END'] + 1):
        g = (r - C['HEM_ROW'] + 1) / (C['ROBE_END'] - C['HEM_ROW'] + 1)
        shift_rows(base, body, r, r, int(round(C['HEM_SWING'] * g * math.sin(2 * math.pi * k / 8))), -lift)
    shift_rows(base, body, C['CHEST_END'] + 1, C['HEM_ROW'] - 1, 0, -lift)
    shift_rows(base, body, C['HEAD_END'] + 1, C['CHEST_END'], C['LEAN'][1], -lift)
    # head block; the hair cord tail (columns < 21) trails one pixel and lags the lift by a frame
    shift_rows(base, body, 0, C['HEAD_END'], C['LEAN'][0], -lift)
    tail = np.zeros_like(base); tail[C['TAIL'][1]:C['TAIL'][3] + 1, C['TAIL'][0]:C['TAIL'][2] + 1] = base[C['TAIL'][1]:C['TAIL'][3] + 1, C['TAIL'][0]:C['TAIL'][2] + 1]
    lag = -C['LIFT'][(k - 1) % 4]
    if lag != -lift:
        for y, x in zip(*np.where(tail[..., 3] > 0)):
            body[y - lift, x + C['LEAN'][0]] = 0
        shift_rows(tail, body, 0, 63, C['LEAN'][0], lag)
    m = body[..., 3] > 0
    out[m] = body[m]
    return out

def idle_frame(base, i):
    C = CONFIG
    b = (0, 1, 0, -1)[i]
    out = np.zeros_like(base)
    shift_rows(base, out, C['CHEST_END'] + 1, 63, 0, 0)
    if b == 1:     # rise: chest and head up one pixel, the row under the chest is repeated
        shift_rows(base, out, 0, C['CHEST_END'], 0, -1)
        out[C['CHEST_END']] = base[C['CHEST_END']]
    elif b == -1:  # settle: the head drops one pixel onto the scarf
        shift_rows(base, out, C['HEAD_END'] + 1, C['CHEST_END'], 0, 0)
        shift_rows(base, out, 0, C['HEAD_END'], 0, 1)
    else:
        shift_rows(base, out, 0, C['CHEST_END'], 0, 0)
    return out

def checks(name, frames, base):
    G = CONFIG['GROUND']; fails = []
    pal = set(map(tuple, base[base[..., 3] > 0])) | set(BOOT) | set(LEGC) | {INK}
    for i, f in enumerate(frames):
        a = f[..., 3] > 0
        ys, xs = np.where(a)
        if ys.max() > G: fails.append(f'{name}{i} below ground row {ys.max()}')
        if xs.min() == 0 or xs.max() == 63 or ys.min() == 0: fails.append(f'{name}{i} touches the frame edge')
        if set(np.unique(f[..., 3])) - {0, 255}: fails.append(f'{name}{i} semi-alpha')
        extra = set(map(tuple, f[a])) - pal
        if extra: fails.append(f'{name}{i} {len(extra)} colours outside the palette')
        if name == 'run' and CONFIG['LIFT'][i % 4] <= 0 and ys.max() != G: fails.append(f'{name}{i} stance foot not on row {G} ({ys.max()})')
        if name == 'idle' and ys.max() != G: fails.append(f'{name}{i} feet moved ({ys.max()})')
        # one connected piece (8-neighbour flood)
        seen = np.zeros_like(a); st = [(ys[0], xs[0])]; seen[ys[0], xs[0]] = True
        while st:
            y, x = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < 64 and 0 <= xx < 64 and a[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
        if seen.sum() != a.sum(): fails.append(f'{name}{i} {int(a.sum() - seen.sum())} px not attached')
    h = [int(np.where(f[..., 3].any(1))[0].max() - np.where(f[..., 3].any(1))[0].min() + 1) for f in frames]
    print(('PASS' if not fails else 'FAIL'), name, len(frames), 'frames, heights', min(h), '-', max(h))
    for l in fails: print('  ', l)
    return not fails

def main(east, opts, out):
    os.makedirs(out, exist_ok=True)
    base = np.array(Image.open(east).convert('RGBA'))
    if CONFIG['ROBE_STEPS'] == 2:
        base, miss = relight(base, robe_map(opts)); print('robe: two steps lighter,', miss, 'px by nearest colour')
    idle = [idle_frame(base, i) for i in range(4)]
    run = [run_frame(base, k) for k in range(8)]
    ok = checks('idle', idle, base) & checks('run', run, base)
    sheet = np.concatenate(idle + run, 1)
    Image.fromarray(sheet).save(os.path.join(out, 'dg_east_idle4_run8_1x.png'))
    run_ms = int(round(1000 * 2 / CONFIG['CAD'] / 8)); idle_ms = int(1000 * CONFIG['IDLE_S'] / 4)
    print('timing: run', run_ms, 'ms/frame, idle', idle_ms, 'ms/frame')
    np.save(os.path.join(out, 'frames.npy'), np.stack(idle + run))
    return ok

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
