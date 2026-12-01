# Qin Chibi Court: idle 4 + run 8 in all 8 directions for the nine champions and Kaymuse (PX52, lead's request 1 Dec, game batch path).
# Route: the owner-approved code route of dg_move8.py (30 Nov 10:27 "keep the code route (upper body static) for all 8 directions"),
# copied, not edited: the painted upper body stays as drawn and only shifts (lean, dip, hem swing); the legs move in code, half a cycle
# apart, from dg_move8.LEG_KEYS (Briar Prince kit). Difference from DG: the champions' legs are their own painted legs (greaves, boots),
# sheared about the hem row toward each foot's offset and lifted in the swing, instead of DG's code-drawn trousers; no new colours.
# Run: python3 -I cast_move8.py OUTDIR [names]      (paths below are relative to art/px/qin-chibi)
import sys, os, math, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ===== CONFIG =====
CONFIG = {
    # source of each character's 8 approved standing views: a 512 x 64 strip (rows of dg_move8.ORDER) or a PixelLab rotations folder
    'SRC': {
        'ru': 'out/px17/ru_8dir_1x.png', 'yy': 'out/px17/yy_8dir_1x.png', 'za': 'out/px17/za_8dir_1x.png', 'ming': 'out/px17/ming_8dir_1x.png',
        'zh': 'out/px17/zh_8dir_1x.png', 'nong': 'out/px17/nong_8dir_1x.png', 'kaymuse': 'out/px17/kaymuse_8dir_1x.png',
        'fa': 'pixellab/export2/characters/Idle/Idle/rotations', 'dao': 'pixellab/export2/characters/Idle_2/Idle/rotations',
        'mo': 'pixellab/characters/Idle_2/Idle/rotations'},
    # run values per school from art/tools/suit_blender.py RUN (cad = steps per second, lean = body lean, bob = vertical bob)
    # kaymuse has no RUN row (she stands in the GDD): 阴阳's glide is used, a GUESS
    'RUN': {'ru': (3.5, 0.08, 0.03), 'dao': (6.0, 0.1, 0.0), 'fa': (3.6, 0.06, 0.025), 'mo': (4.0, 0.22, 0.02), 'yy': (3.5, 0.1, 0.015),
            'za': (3.6, 0.13, 0.035), 'ming': (3.7, 0.05, 0.04), 'zh': (3.4, 0.1, 0.035), 'nong': (3.9, 0.18, 0.025), 'kaymuse': (3.5, 0.1, 0.015)},
    # DG's values that map to dg_move8's pixels: lean 0.16 = LEAN (2, 1) px; bob at or above this gives DG's 1 px dip on the down frame
    'DG_LEAN': 0.16, 'BOB_DIP_MIN': 0.02,
    # rows of painted leg above the ground row that move with the feet (DG's visible legs: 8-9 rows under the robe)
    'LEG_ROWS': 9,
    # foot reach of dg_move8's leg (thigh + shin, px) that the painted legs are scaled from
    'LEG_REACH': 15.5,
    # head and chest end rows above the ground row (DG: head ends 36-37 rows above, chest 23-24), used for the lean
    'HEAD_UP': 36, 'CHEST_UP': 23,
    # idle loop length, seconds (DG's)
    'IDLE_S': 1.0,
    # rows above the floor searched for the gap between the feet
    'SPLIT_ROWS': 5,
    # pole detection: widest pole (columns) and how far above the leg rows it must reach unbroken
    'POLE_W': 3, 'POLE_UP': 6,
    # largest loose bit of outline (px) left where the legs part that is removed
    'INK_BITS': 2,
}
ORDER = D.ORDER

def views(name):
    p = os.path.join(ROOT, CONFIG['SRC'][name])
    if p.endswith('.png'):
        s = np.array(Image.open(p).convert('RGBA')); return [s[:, 64 * i:64 * i + 64].copy() for i in range(8)]
    return [np.array(Image.open(os.path.join(p, v + '.png')).convert('RGBA')) for v in ORDER]

def foot(ph):
    # side-view foot offset from dg_move8's leg: forward px and lift px (0 = on the ground), scaled to the painted leg rows
    t, s = D.run_leg(ph); (_, _), (ff, fd) = D.leg_points(t, s)
    k = CONFIG['LEG_ROWS'] / CONFIG['LEG_REACH']; full = sum(D.CONFIG['LEG'])
    return ff * k, max(0.0, full - fd) * k

def frame(base, f, kind, k, ground, lean_px, dip):
    fx, fy = f; L0 = ground - CONFIG['LEG_ROWS']; head = ground - CONFIG['HEAD_UP']; chest = ground - CONFIG['CHEST_UP']
    if kind == 'idle':
        b = (0, 1, 0, 0)[k]; h = (0, 1, 1, 0)[k]
        out = np.zeros_like(base)
        D.shift_rows(base, out, chest + 1, 63, 0, 0); D.shift_rows(base, out, head + 1, chest, 0, b); D.shift_rows(base, out, 0, head, 0, h)
        return out
    # the split between the two legs: the middle of the widest empty column run in the lowest SPLIT_ROWS rows (between the feet);
    # where the feet touch (side views), the leg mass centre
    ys, xs = np.where(base[L0 + 1:ground + 1, :, 3] > 0); cx = xs.mean() if len(xs) else 31.5
    occ = base[ground - CONFIG['SPLIT_ROWS'] + 1:ground + 1, :, 3].any(0); filled = np.where(occ)[0]
    if len(filled):
        best = (0, None); x = filled[0]
        while x <= filled[-1]:
            if not occ[x]:
                x1 = x
                while not occ[x1 + 1]: x1 += 1
                if x1 - x + 1 > best[0]: best = (x1 - x + 1, (x + x1) / 2)
                x = x1 + 1
            else: x += 1
        if best[1] is not None: cx = best[1]
    # the two legs: columns left and right of the leg mass centre; each foot at its own phase (half a cycle apart)
    legs = np.zeros_like(base); order = []
    # a pole planted on the floor beside the legs (纵横's staff): a run of at most POLE_W columns, apart from the leg mass, filled from
    # POLE_UP rows above the leg rows down to the floor; it stays where it is painted
    al = base[..., 3] > 0; pole = np.zeros(64, bool); r = ground - 1; x = 0
    while x < 64:
        if al[r, x]:
            x1 = x
            while x1 + 1 < 64 and al[r, x1 + 1]: x1 += 1
            if x1 - x + 1 <= CONFIG['POLE_W'] and al[L0 - CONFIG['POLE_UP']:ground, x:x1 + 1].any(1).all(): pole[x:x1 + 1] = True
            x = x1 + 1
        else: x += 1
    for y in range(L0 + 1, ground + 1): legs[y, pole] = base[y, pole]
    for side, ph in ((-1, k), (1, k + 4)):
        fw, lift = foot(ph)
        m = np.zeros(base.shape[:2], bool); m[L0 + 1:ground + 1] = base[L0 + 1:ground + 1, :, 3] > 0; m[:, pole] = False
        cols = np.arange(64)[None, :].repeat(64, 0); m &= (cols < cx) if side < 0 else (cols >= cx)
        low = int(np.where(m.any(1))[0].max()) if m.any() else ground
        order.append((fw * fy, side, fw, lift, m, ground - low))
    order.sort(key=lambda o: o[0])
    # the lower foot ends on the ground row (each painted leg is stretched down to it, so a foot that sat a row higher in the still
    # can carry the weight); when both are up, the body drops by the smaller lift. No depth term on screen y: a painted foot cannot go
    # below the ground row, so steps toward or away from the camera read through the lift and the draw order only.
    low_lift = min(o[3] for o in order)
    for _, side, fw, lift, m, drop in order:
        hx, hy = fw * fx, drop - (lift - low_lift)
        # inverse map (no holes): each target row samples the source row it came from
        for yy in range(L0 + 1, ground + 1):
            t = (yy - L0) / (ground - L0); y = int(round(yy - t * hy)); dx = int(round(t * hx))
            if not (L0 < y <= ground): continue
            for x in np.where(m[y])[0]:
                xx = x + dx
                if 0 <= xx < 64: legs[yy, xx] = base[y, x]
    body = np.zeros_like(base)
    for r in range(chest + 1, L0 + 1):
        g = max(0.0, (r - (L0 - 7)) / 8)
        D.shift_rows(base, body, r, r, int(round(D.CONFIG['HEM_SWING'] * fx * g * math.sin(2 * math.pi * k / 8))), dip[k % 4])
    D.shift_rows(base, body, head + 1, chest, int(round(lean_px[1] * fx)), dip[k % 4])
    D.shift_rows(base, body, 0, head, int(round(lean_px[0] * fx)), dip[k % 4])
    out = legs.copy(); m = body[..., 3] > 0; out[m] = body[m]; out[ground + 1:] = 0
    # outline ink left alone where the two legs part (dg_move8.strip_feet drops lone ink the same way): a part of at most
    # INK_BITS pixels in the leg rows that touches nothing else is removed
    from scipy import ndimage
    lab, n = ndimage.label(out[..., 3] > 0, structure=np.ones((3, 3)))
    if n > 1:
        sz = np.bincount(lab.ravel())
        for i in range(1, n + 1):
            ys = np.where(lab == i)[0]
            if sz[i] <= CONFIG['INK_BITS'] and ys.min() > L0: out[lab == i] = 0
    return out

def loose(a):
    # pixels not 8-connected to the largest part
    from scipy import ndimage
    lab, n = ndimage.label(a, structure=np.ones((3, 3)))
    if n <= 1: return 0
    sz = np.bincount(lab.ravel())[1:]; return int(sz.sum() - sz.max())

def checks(name, fr, base, ground):
    # dg_move8's checks (ground row, no rise, no side edge, 0 semi-alpha, own palette, all pixels attached) on the champion's own palette
    fails = []
    pal = set(map(tuple, base[base[..., 3] > 0])); ys0, _ = np.where(base[..., 3] > 0)
    for i, f in enumerate(fr):
        a = f[..., 3] > 0; ys, xs = np.where(a)
        if ys.max() != ground: fails.append(f'{name}{i} lowest pixel on row {ys.max()}, ground is {ground}')
        if ys.min() < ys0.min(): fails.append(f'{name}{i} rises above the source sprite')
        if xs.min() == 0 or xs.max() == 63: fails.append(f'{name}{i} touches the side of the frame')
        if set(np.unique(f[..., 3])) - {0, 255}: fails.append(f'{name}{i} semi-alpha')
        if set(map(tuple, f[a])) - pal: fails.append(f'{name}{i} colours outside its own palette')
        n0, n1 = loose(base[..., 3] > 0), loose(a)
        if n1 > n0: fails.append(f'{name}{i} {n1 - n0} px not attached (the approved still has {n0} loose px)')
    return fails

def build(name, out):
    cad, lean, bob = CONFIG['RUN'][name]
    lean_px = (int(round(D.CONFIG['LEAN'][0] * lean / CONFIG['DG_LEAN'])), int(round(D.CONFIG['LEAN'][1] * lean / CONFIG['DG_LEAN'])))
    dip = D.CONFIG['DIP'] if bob >= CONFIG['BOB_DIP_MIN'] else (0, 0, 0, 0)
    rows = []; results = []; notes = []
    for v, base in zip(ORDER, views(name)):
        base = base.copy(); base[base[..., 3] < 128] = 0; base[base[..., 3] > 0, 3] = 255
        ground = int(np.where(base[..., 3].any(1))[0].max()); f = D.DIRS[v]['f']
        lp = lean_px
        while True:
            fr = [frame(base, f, 'idle', i, ground, lp, dip) for i in range(4)] + [frame(base, f, 'run', k, ground, lp, dip) for k in range(8)]
            edge = any((np.where(x[..., 3].any(0))[0][[0, -1]] == [0, 63]).any() for x in fr)
            if not edge or lp == (0, 0): break
            # the lean would push a weapon off the 64 px cell: lean one px less in this view
            lp = (max(0, lp[0] - 1), max(0, lp[1] - 1))
        if lp != lean_px: notes.append(f'{v} lean {lp} px (cell edge)')
        same = bool((fr[0] == base).all())
        fails = checks(v + ' idle', fr[:4], base, ground) + checks(v + ' run', fr[4:], base, ground)
        if not same: fails.append(f'{v} idle0 differs from the approved still')
        results.append((v, fails)); rows.append(np.concatenate(fr, 1))
    sheet = np.concatenate(rows, 0)
    Image.fromarray(sheet).save(os.path.join(out, f'{name}_8dir_idle4_run8_1x.png'))
    meta = dict(frame=[64, 64], rows=ORDER, cols={'idle': [0, 3], 'run': [4, 11]}, idle_ms=int(1000 * CONFIG['IDLE_S'] / 4),
                run_ms=int(round(1000 * 2 / cad / 8)), cad=cad, lean=lean, bob=bob, lean_px=lean_px, dip=list(dip),
                source=CONFIG['SRC'][name], timing_guess=(name == 'kaymuse'), notes=notes)
    json.dump(meta, open(os.path.join(out, f'{name}_8dir_idle4_run8.json'), 'w'), indent=1)
    gif = [Image.fromarray(np.concatenate([rows[i][:, 64 * c:64 * c + 64] for i in range(8)], 1)).resize((512 * 3, 192), Image.NEAREST) for c in range(4, 12)]
    gif[0].save(os.path.join(out, f'{name}-run-8dir-3x.gif'), save_all=True, append_images=gif[1:], duration=meta['run_ms'], loop=0, disposal=2)
    return results, meta

def main(out, names=None):
    os.makedirs(out, exist_ok=True); names = names or list(CONFIG['SRC'])
    lines = []; n_ok = 0
    for n in names:
        res, meta = build(n, out); bad = [l for _, fl in res for l in fl]
        ok = not bad; n_ok += ok
        lines.append(f"{'PASS' if ok else 'FAIL'} {n}: 8 directions x (idle 4 + run 8); idle frame 0 = the approved still; run {meta['run_ms']} ms/frame (cad {meta['cad']}), "
                     f"idle {meta['idle_ms']} ms, lean {meta['lean_px']} px, dip {meta['dip']}" + (' (timing GUESS)' if meta['timing_guess'] else '') + ('; ' + ', '.join(meta['notes']) if meta['notes'] else ''))
        lines += ['   ' + l for l in bad[:12]] + ([f'   ... {len(bad) - 12} more'] if len(bad) > 12 else [])
    lines.append(f'CAST MOVE CHECKS {n_ok} of {len(names)}')
    print('\n'.join(lines)); open(os.path.join(out, 'check.txt'), 'w').write('\n'.join(lines) + '\n')
    return n_ok == len(names)

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2:] or None) else 1)
