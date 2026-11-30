# Qin Chibi Court: DG idle 4 + run 8 in all 8 directions, built from the owner's PixelLab rotations (code route, owner 30 Nov 10:27).
# Method: Briar Prince kit (legs half a cycle apart from LEG_KEYS, lean, dip on the down frames); the painted upper body stays as drawn.
# Run: python3 dg_move8.py ROTATIONS_DIR ROBE_OPTIONS_PNG OUTDIR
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
    # thigh and shin length, pixels
    'LEG': (7.5, 8.0),
    # body dip per frame of each half cycle, pixels down (the sprites have no headroom, so the body never rises)
    'DIP': (0, 1, 0, 0),
    # forward lean at full side view: pixel shift of the head rows and the chest rows
    'LEAN': (2, 1),
    # hem swing at the lowest robe row at full side view, pixels
    'HEM_SWING': 2,
    # how much a step toward or away from the camera moves the foot on screen (low top-down camera)
    'DEPTH': 0.5,
    # half distance between the hips when seen from the front, pixels
    'HIP_W': 5,
    # hip height above the ground row, pixels
    'HIP_UP': 15,
}
# Per direction: facing on screen (x right, y down), last robe row, hip centre column, feet box columns, head end row, chest end row.
DIRS = {
    'south':      dict(f=(0, 1),   robe=53, cx=31, feet=(19, 43), head=25, chest=38),
    'south-east': dict(f=(.7, .7), robe=53, cx=32, feet=(21, 44), head=26, chest=38),
    'east':       dict(f=(1, 0),   robe=54, cx=32, feet=(24, 42), head=26, chest=39),
    'north-east': dict(f=(.7, -.7), robe=53, cx=30, feet=(20, 40), head=26, chest=38),
    'north':      dict(f=(0, -1),  robe=53, cx=31, feet=(19, 43), head=25, chest=38),
    'north-west': dict(f=(-.7, -.7), robe=54, cx=32, feet=(29, 43), head=26, chest=38),
    'west':       dict(f=(-1, 0),  robe=54, cx=31, feet=(22, 40), head=26, chest=39),
    'south-west': dict(f=(-.7, .7), robe=53, cx=31, feet=(20, 43), head=26, chest=38),
}
ORDER = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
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
    o = np.array(Image.open(opt_png).convert('RGB'))[::4, ::4]
    w = o.shape[1] // 3
    a, c = o[:, :w].reshape(-1, 3), o[:, 2 * w:3 * w].reshape(-1, 3)
    m = {}
    for p, q in zip(map(tuple, a), map(tuple, c)):
        if p != q: m.setdefault(p, {}).setdefault(q, 0); m[p][q] += 1
    return {p: max(d, key=d.get) for p, d in m.items()}

def relight(a, m):
    out = a.copy(); keys = np.array(list(m), int)
    for y, x in zip(*np.where(a[..., 3] > 0)):
        p = tuple(int(v) for v in a[y, x, :3])
        if p in m: out[y, x, :3] = m[p]
        else:
            r, g, b = p
            if b > r + 12 and b >= g and max(p) > 60:
                k = keys[np.argmin(((keys - p) ** 2).sum(1))]
                out[y, x, :3] = np.clip(np.array(p) + np.array(m[tuple(k)]) - k, 0, 255)
    return out

def strip_feet(base, d):
    # remove the painted legs and boots below the robe inside the feet box; wood and bronze (scroll, dagger) stay
    b = base.copy(); x0, x1 = d['feet']
    for y in range(d['robe'] + 1, 64):
        for x in range(x0, x1 + 1):
            r, g, bl, al = (int(v) for v in b[y, x])
            if al and not (r > 95 and r > g + 15 and g > bl): b[y, x] = 0
    # drop ink left alone by the removal (fewer than 2 coloured neighbours)
    a = b[..., 3] > 0
    for y in range(d['robe'] + 1, 64):
        for x in range(1, 63):
            if a[y, x] and tuple(b[y, x, :3]) == (0, 0, 0):
                n = sum(1 for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and 0 <= y + dy < 64 and a[y + dy, x + dx] and tuple(b[y + dy, x + dx, :3]) != (0, 0, 0))
                if n < 1: b[y, x] = 0
    return b

def leg_points(t, s):
    # side-view foot offset from the hip: forward (pixels) and down (pixels)
    L1, L2 = CONFIG['LEG']
    kf, kd = L1 * math.sin(math.radians(-t)), L1 * math.cos(math.radians(t))
    return (kf, kd), (kf + L2 * math.sin(math.radians(-(t + s))), kd + L2 * math.cos(math.radians(t + s)))

def draw_leg(img, d, side, t, s, ground, dark):
    fx, fy = d['f']; D = CONFIG['DEPTH']
    hipx = d['cx'] + side * CONFIG['HIP_W'] * abs(fy) + side * 1 * abs(fx) * 0
    hipy = ground - CONFIG['HIP_UP']
    (kf, kd), (ff, fd) = leg_points(t, s)
    P = lambda fwd, down: (hipx + fwd * fx, hipy + down + fwd * fy * D)
    pts = []
    for (a, b) in ((P(0, 0), P(kf, kd)), (P(kf, kd), P(ff, fd))):
        for i in range(15): pts.append((a[0] + (b[0] - a[0]) * i / 14, a[1] + (b[1] - a[1]) * i / 14))
    for (x, y) in pts:
        for dx in (-1, 0, 1):
            xx, yy = int(round(x)) + dx, int(round(y))
            if 0 <= yy < 63 and 0 <= xx < 64: img[yy, xx] = LEGC[0] if (dx < 1 or dark) else LEGC[1]
    bx, by = P(ff, fd); bx, by = int(round(bx)), min(int(round(by)), 61)
    side_view = abs(fx) > 0.5
    toe = 1 if fx >= 0 else -1
    for j in range(4):
        rng = range(-2, 5) if side_view else range(-3, 4)
        for i in rng:
            if side_view and j == 0 and i > 2: continue
            xx = bx + (i * toe if side_view else i); yy = by - 3 + j
            if 0 <= yy < 63 and 0 <= xx < 64:
                c = BOOT[2] if (j == 3 and (fy >= 0 or side_view)) else (BOOT[1] if j == 1 and not dark else BOOT[0])
                img[yy, xx] = c
    return by

def outline(img):
    a = img[..., 3] > 0
    ol = np.zeros_like(a)
    ol[1:] |= a[:-1]; ol[:-1] |= a[1:]; ol[:, 1:] |= a[:, :-1]; ol[:, :-1] |= a[:, 1:]
    img[ol & ~a] = INK

def shift_rows(src, dst, r0, r1, dx, dy):
    for y in range(r0, r1 + 1):
        for x in np.where(src[y, :, 3] > 0)[0]:
            yy, xx = y + dy, x + dx
            if 0 <= yy < 64 and 0 <= xx < 64: dst[yy, xx] = src[y, x]

def legs_layer(d, phases, ground):
    fx, fy = d['f']
    jobs = []
    for side, ph in ((-1, phases[0]), (1, phases[1])):
        t, s = run_leg(ph) if ph is not None else (4 * side, 0)
        (_, _), (ff, fd) = leg_points(t, s)
        jobs.append((fd + ff * fy * CONFIG['DEPTH'], side, t, s))
    jobs.sort()   # the foot lower on screen is nearer: draw it last
    img = np.zeros((64, 64, 4), np.uint8)
    for i, (_, side, t, s) in enumerate(jobs):
        one = np.zeros_like(img); draw_leg(one, d, side, t, s, ground, dark=(i == 0)); outline(one)
        m = one[..., 3] > 0; img[m] = one[m]
    return img

def frame(base, body_src, d, kind, k, ground):
    fx, fy = d['f']; C = CONFIG
    if kind == 'run':
        legs = legs_layer(d, (k, k + 4), ground)
        low = np.where(legs[..., 3].any(1))[0].max()
        if low != ground: legs = np.roll(legs, ground - low, axis=0)   # one foot always on the ground row
        dip = C['DIP'][k % 4]
        body = np.zeros_like(base)
        for r in range(d['chest'] + 1, d['robe'] + 1):
            g = max(0.0, (r - (d['robe'] - 7)) / 8)
            shift_rows(body_src, body, r, r, int(round(C['HEM_SWING'] * fx * g * math.sin(2 * math.pi * k / 8))), dip)
        shift_rows(body_src, body, d['robe'] + 1, 63, 0, dip)
        shift_rows(body_src, body, d['head'] + 1, d['chest'], int(round(C['LEAN'][1] * fx)), dip)
        shift_rows(body_src, body, 0, d['head'], int(round(C['LEAN'][0] * fx)), dip)
    else:
        legs = legs_layer(d, (None, None), ground)
        low = np.where(legs[..., 3].any(1))[0].max()
        if low != ground: legs = np.roll(legs, ground - low, axis=0)
        b = (0, 1, 0, 0)[k]; h = (0, 1, 1, 0)[k]   # breath: chest settles a pixel, the head follows and stays a frame longer
        body = np.zeros_like(base)
        shift_rows(body_src, body, d['chest'] + 1, 63, 0, 0)
        shift_rows(body_src, body, d['head'] + 1, d['chest'], 0, b)
        shift_rows(body_src, body, 0, d['head'], 0, h)
    out = legs.copy(); m = body[..., 3] > 0; out[m] = body[m]
    out[ground + 1:] = 0   # a prop tip that dips with the body stops at the ground row
    return out

def checks(name, frames, base, ground):
    fails = []
    pal = set(map(tuple, base[base[..., 3] > 0])) | set(BOOT) | set(LEGC) | {INK}
    ys0, xs0 = np.where(base[..., 3] > 0)
    for i, f in enumerate(frames):
        a = f[..., 3] > 0; ys, xs = np.where(a)
        if ys.max() != ground: fails.append(f'{name}{i} lowest pixel on row {ys.max()}, ground is {ground}')
        if ys.min() < ys0.min(): fails.append(f'{name}{i} rises above the source sprite')
        if xs.min() == 0 or xs.max() == 63: fails.append(f'{name}{i} touches the side of the frame')
        if set(np.unique(f[..., 3])) - {0, 255}: fails.append(f'{name}{i} semi-alpha')
        extra = set(map(tuple, f[a])) - pal
        if extra: fails.append(f'{name}{i} {len(extra)} colours outside the palette')
        seen = np.zeros_like(a); st = [(ys[0], xs[0])]; seen[ys[0], xs[0]] = True
        while st:
            y, x = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < 64 and 0 <= xx < 64 and a[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
        if seen.sum() != a.sum(): fails.append(f'{name}{i} {int(a.sum() - seen.sum())} px not attached')
    return fails

def main(rot, opts, out):
    os.makedirs(out, exist_ok=True)
    rm = robe_map(opts) if CONFIG['ROBE_STEPS'] == 2 else None
    allf = []; bad = 0
    for name in ORDER:
        d = DIRS[name]
        base = np.array(Image.open(os.path.join(rot, name + '.png')).convert('RGBA'))
        if rm: base = relight(base, rm)
        ground = int(np.where(base[..., 3].any(1))[0].max())
        body = strip_feet(base, d)
        fr = [frame(base, body, d, 'idle', i, ground) for i in range(4)] + [frame(base, body, d, 'run', k, ground) for k in range(8)]
        fails = checks(name + ' idle', fr[:4], base, ground) + checks(name + ' run', fr[4:], base, ground)
        print('PASS' if not fails else 'FAIL', name)
        for l in fails: print('  ', l)
        bad += len(fails); allf.append(np.concatenate(fr, 1))
    sheet = np.concatenate(allf, 0)
    Image.fromarray(sheet).save(os.path.join(out, 'dg_8dir_idle4_run8_1x.png'))
    print('sheet 768 x 512: rows', ', '.join(ORDER), '; columns idle 0-3, run 0-7')
    print('timing: run', int(round(1000 * 2 / CONFIG['CAD'] / 8)), 'ms/frame, idle', int(1000 * CONFIG['IDLE_S'] / 4), 'ms/frame; fail lines', bad)
    return bad == 0

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
