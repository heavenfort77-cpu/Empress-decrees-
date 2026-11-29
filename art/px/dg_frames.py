# DG frames, batch PX5 (owner 29 Nov 16:18: more detail while drawing run/attack/hit/death: robe folds, sash knot, scarf edge, isolated pixels
# 7-9%, robe one step darker so it holds 1.5:1 or better against the red floor; the approved idle and its source stay kept).
# Method (pixel-art-standard): every frame is edited from the approved idle's own pixels (assets/px/dg_idle.png frame 0): the robe ramp is
# shifted one step darker, folds, sash knot and scarf edge are added as single pixels from the ramps already in use, and the run poses move
# the approved parts (lean, bob, sheared legs, trailing scarf and hem). Nothing is resampled.
# Run: python3 dg_frames.py OUT_DIR   (needs Pillow and numpy; writes dg_detail.png, dg_run.png, sheets at 6x, a GIF, the floor test, stats.json)
import sys, os, json
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'style-qin-court'))
from qin_court_px import sprite_stats, cr, RPAL  # noqa: E402

CONFIG = {
    # The approved idle sheet (two 32 x 48 frames; frame 0 is the base).
    'idle': os.path.join(HERE, '..', '..', 'assets', 'px', 'dg_idle.png'),
    # Frame size, px.
    'fw': 32, 'fh': 48,
    # Robe ramp, light to dark, as in the approved idle; one step darker = each tone takes the next; the new deepest tone is added.
    'robe': ['#9aa8bd', '#6e7c95', '#4d5772', '#343a52'], 'robeDeep': '#262a3e',
    # Rows of the parts in the idle frame: upper body (head to sash), robe skirt, legs (front leg x < legSplit).
    'upper': (0, 29), 'skirt': (30, 37), 'legs': (38, 47), 'legSplit': 12,
    # Run: three poses, then the same three with the legs swapped (6 frames). Per pose: lean = px the head leans forward (shear down to the waist),
    # bob (y), each leg's thigh shear t and shin shear s per row (+ = back) and the shin's offset dx, dy at the knee; hem flutter; scarf trail.
    'run': [
        # contact: front foot reaches forward, back leg toes off behind
        {'lean': 2, 'bob': 0, 'front': {'t': -0.5, 's': -0.15, 'dx': 0, 'dy': 0}, 'back': {'t': 0.4, 's': 0.5, 'dx': 0, 'dy': 0}, 'hem': 1, 'scarf': 1},
        # down: front leg takes the weight (knee bent by the bob), back foot kicks up behind
        {'lean': 2, 'bob': 1, 'front': {'t': -0.2, 's': 0.1, 'dx': 0, 'dy': -1}, 'back': {'t': 0.3, 's': 0.0, 'dx': 3, 'dy': -3}, 'hem': 0, 'scarf': 2},
        # pass / up (airborne): front leg pushes off behind, back knee drives forward with the foot tucked under
        {'lean': 2, 'bob': -1, 'front': {'t': 0.35, 's': 0.45, 'dx': 0, 'dy': -1}, 'back': {'t': -0.45, 's': 0.2, 'dx': 0, 'dy': -3}, 'hem': 1, 'scarf': 1},
    ],
    # Seconds per run frame (6 frames, a 0.6 s stride).
    'runFrameS': 0.1,
    # Ink outline.
    'ink': '#1e1620',
}

def hx(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
INK = hx(CONFIG['ink'])
ROBE = [hx(c) for c in CONFIG['robe']]; DEEP = hx(CONFIG['robeDeep'])
SASH_HI, SASH, SASH_DK = hx('#c4492f'), hx('#96322a'), hx('#64221f')
SCARF_HI, SCARF, SCARF_SH = hx('#f4f0e6'), hx('#e6dcc4'), hx('#b8aa8e')
EMPTY = (0, 0, 0, 0)

def load():
    a = np.array(Image.open(CONFIG['idle']).convert('RGBA'))[:, :CONFIG['fw']].copy()
    return a

def px(a, x, y, c):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c, 255)

def get(a, x, y): return tuple(a[y, x, :3]) if a[y, x, 3] else None

def detail(a):
    """The detail pass on frame 0: robe one step darker, folds, sash knot with tails, scarf edge and fringe, hem trim."""
    a = a.copy(); H, W = a.shape[:2]
    m = {ROBE[0]: ROBE[1], ROBE[1]: ROBE[2], ROBE[2]: ROBE[3], ROBE[3]: DEEP}
    for y in range(H):
        for x in range(W):
            c = get(a, x, y)
            if c in m: a[y, x, :3] = m[c]
    robe = lambda x, y: get(a, x, y) in (ROBE[1], ROBE[2], ROBE[3], DEEP)
    # Folds on the skirt: deep diagonal creases, a lit pixel on the upper-left side of each (light from the upper left).
    for (x0, y0, x1, y1) in ((15, 31, 13, 36), (19, 30, 20, 35), (10, 32, 9, 35)):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
            if robe(x, y): px(a, x, y, DEEP)
            if i % 2 == 0 and robe(x - 1, y) and get(a, x - 1, y) != DEEP: px(a, x - 1, y, ROBE[1])
    # Folds on the torso: two short creases under the arm and at the chest.
    for (x, y) in ((11, 20), (12, 21), (10, 23), (11, 24), (17, 19), (18, 20)):
        if robe(x, y): px(a, x, y, DEEP)
    for (x, y) in ((10, 20), (9, 23), (16, 19)):
        if robe(x, y): px(a, x, y, ROBE[0])
    # Sash knot at the front (x 12-13) with two tails hanging over the skirt.
    for (x, y, c) in ((12, 28, SASH_HI), (13, 28, SASH), (12, 29, SASH_DK), (13, 29, SASH_DK), (11, 28, SASH),
                      (12, 30, SASH), (12, 31, SASH_DK), (11, 32, SASH), (14, 30, SASH), (14, 31, SASH), (15, 32, SASH_DK)):
        px(a, x, y, c)
    # Scarf: a lit top edge, a shaded under edge, frayed fringe pixels at the hanging ends.
    for x in range(10, 14):
        if get(a, x, 16) == SCARF: px(a, x, 16, SCARF_HI)
    for x in range(9, 13):
        if get(a, x, 17) == SCARF: px(a, x, 17, SCARF_SH) if x % 2 else None
    for (x, y, c) in ((21, 18, SCARF_HI), (22, 20, SCARF), (21, 22, SCARF_HI)):
        if get(a, x, y) is not None: px(a, x, y, c)
    # Hem trim: cinnabar dots along the dark hem (embroidered border).
    for x in range(6, 25):
        if get(a, x, 37) == SASH and x % 3 == 0: px(a, x, 37, SASH_HI)
    return a

def leg_fill(a, x0, x1):
    """The leg's own pixels (outline stripped) between columns x0..x1-1 in the leg rows, as a list of rows of (x, colour)."""
    y0, y1 = CONFIG['legs']; rows = []
    for y in range(y0, y1 + 1):
        r = []
        for x in range(x0, x1):
            c = get(a, x, y)
            if c is not None and c != INK: r.append((x, c))
        rows.append(r)
    return rows

KNEE = 4
def place_leg(dst, rows, p, bob):
    """A leg from the hip down in two pieces of its own pixels: the thigh (rows above the knee) sheared by t per row, then the shin and foot
    from the knee, moved by dx, dy and sheared by s per row (+ = back). A shin moved up and back reads as a bent knee."""
    y0 = CONFIG['legs'][0] + bob
    for i, r in enumerate(rows[:KNEE]):
        sx = round(p['t'] * i)
        for (x, c) in r: px(dst, x + sx, y0 + i, c)
    kx = round(p['t'] * KNEE)
    for j, r in enumerate(rows[KNEE:]):
        sx = kx + p['dx'] + round(p['s'] * j)
        for (x, c) in r: px(dst, x + sx, y0 + KNEE + p['dy'] + j, c)
    # Fill the knee joint when the shin moved away from the thigh: the thigh's last row repeated down to the shin's first.
    last = rows[KNEE - 1]
    for k in range(p['dy'], 0):
        pass
    if p['dy'] < 0 or p['dx']:
        for (x, c) in last: px(dst, x + kx + p['dx'] // 2, y0 + KNEE + min(0, p['dy']) - 1, c)

def outline(dst, mask):
    """Ink around the pixels in mask that touch empty pixels (4-neighbour), drawn into empty pixels only."""
    H, W = mask.shape
    for y in range(H):
        for x in range(W):
            if dst[y, x, 3]: continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W and mask[yy, xx]: dst[y, x] = (*INK, 255); break

def run_frame(base, f):
    H, W = base.shape[:2]; out = np.zeros_like(base)
    legs = np.zeros_like(base)
    sp = CONFIG['legSplit']
    front, back = leg_fill(base, 0, sp), leg_fill(base, sp, W)
    place_leg(legs, back, f['back'], f['bob'])
    place_leg(legs, front, f['front'], f['bob'])
    outline(legs, legs[..., 3] > 0)
    out[:] = legs
    # Skirt and upper body: lean and bob; the skirt's lower rows trail back (+x) by the hem flutter.
    u0, u1 = CONFIG['upper']; s0, s1 = CONFIG['skirt']
    for y in range(s0, s1 + 1):
        tr = f['hem'] if y >= s1 - 2 else 0
        for x in range(W):
            if base[y, x, 3]: px(out, x + tr, y + f['bob'], tuple(base[y, x, :3]))
    for y in range(u0, u1 + 1):
        for x in range(W):
            if base[y, x, 3]:
                c = tuple(base[y, x, :3])
                # The scarf's hanging ends (right of x 20, rows 18-24) trail back by the scarf offset.
                tx = f['scarf'] if (x >= 21 and 18 <= y <= 24 and c in (SCARF, SCARF_SH, SCARF_HI)) else 0
                px(out, x - round(f['lean'] * (u1 - y) / u1) + tx, y + f['bob'], c)
    # Close the outline where the trailing parts uncovered a gap.
    op = out[..., 3] > 0; ink = np.all(out[..., :3] == INK, axis=-1)
    outline(out, op & ~ink)
    return out

def contrast_floor(a):
    floor = hx(RPAL['r3'])
    return {'#%02x%02x%02x' % c: round(cr(c, floor), 2) for c in (ROBE[1], ROBE[2], ROBE[3])}

def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    base = load(); det = detail(base)
    Image.fromarray(det).save(f'{out}/dg_detail.png')
    poses = CONFIG['run'] + [dict(f, front=f['back'], back=f['front'], hem=1 - f['hem'], scarf=3 - f['scarf']) for f in CONFIG['run']]
    frames = [run_frame(det, f) for f in poses]
    sheet = np.concatenate(frames, axis=1); Image.fromarray(sheet).save(f'{out}/dg_run.png')
    big = Image.fromarray(sheet).resize((sheet.shape[1] * 6, sheet.shape[0] * 6), Image.NEAREST); big.save(f'{out}/dg_run_6x.png')
    # Same scale side by side: approved idle | detail pass | run frames, on the red hall floor colour, 6x.
    floor = hx(RPAL['r3']); row = np.concatenate([base, det] + frames, axis=1)
    bg = np.zeros((row.shape[0] + 4, row.shape[1] + 8 * 4, 4), np.uint8); bg[..., :3] = floor; bg[..., 3] = 255
    x = 2
    for f in [base, det] + frames:
        m = f[..., 3] > 0; bg[2:2 + 48, x:x + 32][m] = f[m]; x += 36
    Image.fromarray(bg).resize((bg.shape[1] * 6, bg.shape[0] * 6), Image.NEAREST).save(f'{out}/dg_compare_6x.png')
    gif = [Image.fromarray(np.where(f[..., 3:4] > 0, f, np.array([*floor, 255], np.uint8))).resize((32 * 6, 48 * 6), Image.NEAREST) for f in frames]
    gif[0].save(f'{out}/dg_run_6x.gif', save_all=True, append_images=gif[1:], duration=int(CONFIG['runFrameS'] * 1000), loop=0)
    st = {'approved_idle': sprite_stats(Image.fromarray(base)), 'detail': sprite_stats(Image.fromarray(det)),
          'run': [sprite_stats(Image.fromarray(f)) for f in frames], 'robe_vs_red_floor': contrast_floor(det)}
    json.dump(st, open(f'{out}/stats.json', 'w'), indent=1)
    ok = lambda f: 7 <= f['iso_pct'] <= 9 and f['pieces_ok'] and f['semi'] == 0 and f['feet_row'] == 47 - 0
    print('detail', st['detail']); print('run', [(r['iso_pct'], r['colours'], r['h'], r['feet_row'], r['pieces_ok']) for r in st['run']]); print('contrast', st['robe_vs_red_floor'])

if __name__ == '__main__':
    main()
