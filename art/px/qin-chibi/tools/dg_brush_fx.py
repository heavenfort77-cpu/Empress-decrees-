# Qin Chibi Court: DG's calligraphy attack with a shader (owner 1 Dec 08:20: "brushstroke need more flair use shader to assist";
# 08:27 "look like a slab"; 08:31 the four round-3 weak spots sent back = fix them).
# Step 1 (klad): per VARIANT and view one stroke is painted with klad's brushes on a 4x canvas: body ('ink' pen: pressed head, waist,
#   pointed flick; an 'eraser' stroke cuts a streak gap along the waist; two thin 'ink' strands fork off the tail) and hairs
#   ('flat-bristle', used while the ink dries). Each variant is one MAP texture (4 x 2 atlas of 192 px cells): R = body coverage,
#   G = hairs coverage, B = position along the stroke, A = the body blurred (a soft field the ink bleeds into).
#   Three variants (rising flick, falling stroke, fast straight dash) so stabs do not repeat; the game also changes uSeed per stab.
#   In the views that face the camera the stroke starts where it clears his body (the pressed head no longer sits on his robe).
# Step 2 (shader): shaders/ink_stroke.frag animates it from the map: write-on, wet swollen leading end with a steel glint, wet ink
#   bleeding outward in an edge tone, ink flecks thrown from the tip and a backsplash from the pressed head, drying through the hairs
#   to nothing. Hard-edged output on the sprite's pixel grid. The real GLSL is run here on headless WebGL (tools/ink_shader_render.js).
# The effect cell is drawn by the game centred on his 64 px attack cell, under him in the views that face away (dg_brush_fx.json).
# Run: python3 -I dg_brush_fx.py ROTATIONS_DIR DG_ATTACK_DIR OUTDIR NODE_MODULES_DIR [KLAD_BINARY]
import sys, os, json, subprocess, shutil, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import dg_attack as A
from move_loops import gif

HERE = os.path.dirname(os.path.abspath(__file__))
# ===== CONFIG =====
CONFIG = {
    # klad binary (built from github.com/klad-app/klad, klad-cli)
    'KLAD': '/home/claude/kladsrc/target/linux/release/klad',
    # effect cell, sprite pixels (the 64 px sprite cell sits in its middle), the paint canvas scale, atlas columns
    'CELL': 192, 'SCALE': 4, 'ATLAS_COLS': 4,
    # stroke length on screen, sprite pixels: side view, diagonal views, front view
    'LEN': {'side': 46, 'diag': 40, 'front': 30},
    # the stroke starts this far behind the dagger's tip; the flick's hook grows over the last HOOK_FROM share
    'BACK': 3, 'HOOK_FROM': 0.72,
    # variants: name, bow at the middle and hook at the end (sprite pixels; + rises on screen), length factor, pen size on the paint
    # canvas, strand spread at the tail's end (sprite pixels)
    'VARIANTS': [
        dict(name='rise', bow=9, hook=8, len=1.0, size=47, spread=5.5),
        dict(name='fall', bow=-7, hook=-7, len=1.0, size=47, spread=6.0),
        dict(name='dash', bow=3, hook=11, len=1.1, size=44, spread=5.5),
    ],
    # brush sizes on the paint canvas: the bristle hairs, the eraser that cuts the streak gap, the tail strands
    'SIZE_HAIR': 38, 'SIZE_GAP': 11, 'SIZE_STRAND': 13,
    # the hairs are painted from this share of the stroke to its end
    'HAIR_FROM': 0.2,
    # pen pressure along the stroke (position 0-1, pressure): sharp entry, pressed head, quick lift to the waist, a thinning flick that
    # ends in a point (owner 1 Dec 08:27: round 2 read as a slab)
    'PRESS': [(0.0, 0.12), (0.07, 1.0), (0.2, 0.68), (0.5, 0.6), (0.78, 0.36), (1.0, 0.04)],
    # streak gap (owner 08:31: 1 px gaps were hard to see): cut from GAP[0] to GAP[1] of the stroke, GAP[2] sprite pixels off its centre
    'GAP': (0.24, 0.66, 1.0),
    # tail strands (owner 08:31: the split tail was hard to see): two thin strokes forking from this share to past the end
    'STRAND_FROM': 0.6, 'STRAND_TO': 1.04,
    # front views: the stroke's start moves forward until at most this share of the pressed head (a disc of HEAD_R pixels) lies on his
    # body in the hit frame (owner 08:31: the pressed head sat on his robe)
    'HEAD_ON_BODY_MAX': 0.2, 'HEAD_R': 5,
    # blur of the body for the bleed field, sprite pixels (sigma)
    'BLEED_SIGMA': 1.6,
    # preview: number of progress steps over one attack
    'STEPS': 15,
    # shader uniforms (progress = share of the attack interval; DG's frames: wind-up to 0.18, strike to 0.29, hit to 0.56, recover to 0.78)
    'UNIFORMS': {
        # write-on starts with the strike frame and ends just after it
        'uW0': 0.17, 'uW1': 0.31,
        # the ink starts drying in the hit frame and is gone at the end of the attack
        'uD0': 0.52,
        # the steel glint on the writing end lasts until here
        'uGlintTo': 0.34,
        # write-on pace: 1 = eased in and out, 0 = even
        'uEase': 1.0,
        # wet leading end: length along the stroke (share) and how much it lowers the ink threshold
        'uLeadW': 0.28, 'uLeadSwell': 0.3,
        # ink threshold in the body and at the tail; where the tail hands over to the hairs (0.98 = almost nowhere: the split tail is
        # painted into the map now; the value must stay below 1.0, the shader's smoothstep needs uFlyFrom < 1); what drying adds; the
        # edge tone's band
        'uThrBody': 0.5, 'uThrTail': 0.5, 'uFlyFrom': 0.98, 'uDryGain': 0.52, 'uEdge': 0.25,
        # hair-driven gaps in the body are off (the gap is painted into the map now): start position and coverage limit
        'uGapFrom': 0.24, 'uGap': 0.0,
        # the tail hairs are kept only where the soft field is above this
        'uTailField': 0.06,
        # from this much drying on, the edge pixels take the dry tone
        'uDryTone': 0.2,
        # ink bleed: soft-field level the edge tone starts from and reaches when the ink is wettest (lower = wider)
        'uBleedFrom': 0.5, 'uBleedTo': 0.4,
        # flecks: life (progress), reach (pixels), fall (pixels), spread (radians)
        'uFleckLife': 0.5, 'uFleckSpeed': 22.0, 'uFleckGrav': 5.0, 'uFleckSpread': 1.2,
        # fleck size (owner 08:31: 1-3 px flecks were too small): smallest radius and the extra a fresh fleck can have, pixels
        'uFleckR0': 1.2, 'uFleckR1': 0.9,
        # backsplash from the pressed head: reach (pixels)
        'uSplashSpeed': 9.0,
    },
    # colours: ink (the sprites' outline), edge tone and dry tone (the hall's lacquer shadows sh2 and sh4), glint (DG's blade core)
    'COLOURS': {'uInk': (0, 1, 5), 'uMid': (47, 30, 45), 'uDryCol': (94, 64, 56), 'uGlint': (230, 233, 230)},
    # checks: the stroke at its fullest must be at least this long (side view), start within this many pixels of the dagger's tip
    # (side and back views), and cover at least this many pixels
    'MIN_LEN': 38, 'TIP_NEAR': 5, 'MIN_PIXELS': 150, 'DRY_MIN_STEPS': 3,
    # not a slab (side view, at its fullest): head at least this many times the waist (40-60 % along); length over mean thickness
    'HEAD_OVER_WAIST': 2.0, 'SLENDER_MIN': 8.0,
    # readable at 1x: the waist's streak gap and the gap between tail strands must be at least this wide somewhere, pixels
    'GAP_MIN': 2.0,
    # readable at 1x: the largest fleck must cover at least this many pixels on some step
    'FLECK_MIN': 9,
    # variants: every pair must differ in at least this share of its pixels at the fullest step (side view), percent
    'VARIANT_DIFF_MIN': 30,
}

def klad(*a):
    r = subprocess.run([CONFIG['KLAD'], *[str(x) for x in a]], capture_output=True, text=True)
    if r.returncode: raise SystemExit('klad ' + ' '.join(str(x) for x in a[:3]) + ': ' + r.stderr[-300:])

def path(o, u, L, V, n=240, off_end=0.0, t0=0.0, t1=1.0):
    # the stroke's centre line: bowed, with a hooked flick; off_end = sideways offset reached at t1 (for the strands and the gap)
    nrm = np.array([-u[1], u[0]]); nrm = nrm if nrm[1] <= 0 else -nrm; ts = np.linspace(t0, t1, n)
    hook = np.clip((ts - CONFIG['HOOK_FROM']) / (1 - CONFIG['HOOK_FROM']), 0, 1.2) ** 2 * V['hook']
    side = off_end * np.clip((ts - t0) / max(t1 - t0, 1e-6), 0, 1)
    return ts, o + np.outer(ts * L - CONFIG['BACK'], u) + np.outer(V['bow'] * np.sin(np.pi * np.clip(ts, 0, 1)) + hook + side, nrm), nrm

def press(t):
    P = CONFIG['PRESS']
    for (a, pa), (b, pb) in zip(P, P[1:]):
        if a <= t <= b: return pa + (pb - pa) * (t - a) / (b - a)
    return P[-1][1]

def pts_arg(ts, pts, pr, step=12):
    S = CONFIG['SCALE']; k = slice(None, None, step)
    return '--points=' + ' '.join(f'{p[0] * S:.1f},{p[1] * S:.1f},{pr(t):.2f}' for t, p in zip(ts[k], pts[k]))

def export(doc):
    png = doc[:-5] + '_4x.png'; klad('export', doc, '-o', png)
    a = np.array(Image.open(png).convert('RGBA'))[..., 3].astype(float) / 255; os.remove(png)
    C = CONFIG['CELL']; S = CONFIG['SCALE']; return a.reshape(C, S, C, S).mean((1, 3))

def new_doc(doc):
    W = CONFIG['CELL'] * CONFIG['SCALE']
    if os.path.exists(doc): shutil.rmtree(doc) if os.path.isdir(doc) else os.remove(doc)
    klad('new', doc, '--width', W, '--height', W)

def paint_body(doc, o, u, L, V):
    new_doc(doc); ts, pts, nrm = path(o, u, L, V)
    klad('stroke', doc, 'l1', '--brush', 'ink', '--size', V['size'], '--color', '#000000', pts_arg(ts, pts, press))
    g0, g1, goff = CONFIG['GAP']; tg, pg, _ = path(o, u, L, V, n=60, t0=g0, t1=g1)
    klad('stroke', doc, 'l1', '--brush', 'eraser', '--size', CONFIG['SIZE_GAP'], pts_arg(tg, pg + nrm * goff, lambda t: 1.0, step=6))
    for sgn in (1, -1):
        tsn, psn, _ = path(o, u, L, V, n=60, off_end=sgn * V['spread'], t0=CONFIG['STRAND_FROM'], t1=CONFIG['STRAND_TO'])
        span = CONFIG['STRAND_TO'] - CONFIG['STRAND_FROM']
        klad('stroke', doc, 'l1', '--brush', 'ink', '--size', CONFIG['SIZE_STRAND'], '--color', '#000000',
             pts_arg(tsn, psn, lambda t: 0.85 - 0.75 * (t - CONFIG['STRAND_FROM']) / span, step=6))
    return export(doc), ts, pts, nrm

def paint_hair(doc, o, u, L, V):
    new_doc(doc); ts, pts, _ = path(o, u, L, V, t0=CONFIG['HAIR_FROM'])
    klad('stroke', doc, 'l1', '--brush', 'flat-bristle', '--size', CONFIG['SIZE_HAIR'], '--color', '#000000', pts_arg(ts, pts, press))
    return export(doc)

def runs(mask, p, nrm, reach=9.0):
    # ink runs and the gaps between them along the line through p across the stroke (sprite pixels, 0.25 px samples)
    C = CONFIG['CELL']; on = []
    for s in np.arange(-reach, reach, 0.25):
        x, y = int(p[0] + nrm[0] * s), int(p[1] + nrm[1] * s); on.append(0 <= x < C and 0 <= y < C and bool(mask[y, x]))
    on = np.array(on); idx = np.where(on)[0]
    if len(idx) == 0: return 0, 0.0
    seg = on[idx[0]:idx[-1] + 1]; n = 1 + int((np.diff(seg.astype(int)) == 1).sum())
    best = cur = 0
    for v in seg:
        cur = 0 if v else cur + 1; best = max(best, cur)
    return n, best * 0.25

def main(rot, atk, outdir, node_modules, kbin=None):
    if kbin: CONFIG['KLAD'] = kbin
    out = os.path.join(outdir, 'dg_brush_fx'); src = os.path.join(out, 'klad_src')
    if os.path.isdir(src): shutil.rmtree(src)
    os.makedirs(src, exist_ok=True)
    meta = json.load(open(os.path.join(atk, 'dg_attack.json'))); ms = meta['ms']; total = sum(ms); hit_i = meta['tags'].index('hit')
    sheet64 = np.array(Image.open(os.path.join(atk, 'dg_attack_8dir_1x.png')).convert('RGBA'))
    C = CONFIG['CELL']; off = (C - 64) // 2; cols = CONFIG['ATLAS_COLS']; rowsN = (len(D.ORDER) + cols - 1) // cols
    N = CONFIG['STEPS']; steps = [(i + 0.5) / N for i in range(N)]
    uni = dict(CONFIG['UNIFORMS']); uni.update({k: [v / 255 for v in c] for k, c in CONFIG['COLOURS'].items()})
    res = []; variants = []; frames = {}; geo = {}; gl_ok = True; gl_note = ''
    yy, xx = np.mgrid[0:C, 0:C]
    for vn, V in enumerate(CONFIG['VARIANTS']):
        atlas = np.zeros((C * rowsN, C * cols, 4), np.uint8); views = []
        for vi, view in enumerate(D.ORDER):
            f = np.array(A.CONFIG['NORTH_DIR'] if view == 'north' else D.DIRS[view]['f'], float)
            kind = 'diag' if view == 'north' else 'side' if abs(f[1]) < 0.1 else 'front' if abs(f[0]) < 0.1 else 'diag'
            u = f / np.linalg.norm(f); L = CONFIG['LEN'][kind] * V['len']
            tip0 = np.array(A.CONFIG['HAND'][view], float) + off + u * A.CONFIG['BLADE'][kind]
            body_a = np.zeros((C, C), bool); body_a[off:off + 64, off:off + 64] = sheet64[vi * 64:(vi + 1) * 64, hit_i * 64:(hit_i + 1) * 64, 3] > 0
            under = view in A.CONFIG['BEHIND']; o = tip0.copy(); moved = 0
            if not under:
                # start where the pressed head clears his body
                while moved < 24:
                    hc = o + u * (0.07 * L - CONFIG['BACK']); disc = (xx + 0.5 - hc[0]) ** 2 + (yy + 0.5 - hc[1]) ** 2 <= CONFIG['HEAD_R'] ** 2
                    if (disc & body_a).sum() / disc.sum() <= CONFIG['HEAD_ON_BODY_MAX']: break
                    o = o + u; moved += 1
            body, ts, pts, nrm = paint_body(os.path.join(src, f'{V["name"]}_{view}_body.klad'), o, u, L, V)
            hair = paint_hair(os.path.join(src, f'{V["name"]}_{view}_hair.klad'), o, u, L, V)
            P = np.stack([xx + 0.5, yy + 0.5], -1).reshape(-1, 2)
            near = np.argmin(((P[:, None, :] - pts[None, ::4, :]) ** 2).sum(-1), 1); along = ts[::4][near].reshape(C, C)
            kx = np.arange(-5, 6); kern = np.exp(-kx ** 2 / (2 * CONFIG['BLEED_SIGMA'] ** 2)); kern /= kern.sum()
            soft = np.apply_along_axis(lambda v: np.convolve(v, kern, 'same'), 1, np.apply_along_axis(lambda v: np.convolve(v, kern, 'same'), 0, body))
            cell = np.zeros((C, C, 4), np.uint8)
            cell[..., 0] = np.round(body * 255); cell[..., 1] = np.round(hair * 255); cell[..., 2] = np.round(along * 255); cell[..., 3] = np.round(np.clip(soft, 0, 1) * 255)
            cell[cell[..., 3] < 4] = 0
            r, c = divmod(vi, cols); atlas[r * C:(r + 1) * C, c * C:(c + 1) * C] = cell
            d_end = pts[-1] - pts[-8]; d_end /= np.linalg.norm(d_end)
            views.append(dict(name=view, rect=[c / cols, r / rowsN, 1 / cols, 1 / rowsN], tip=[float(pts[-1][0]), float(pts[-1][1])], start=[float(pts[0][0]), float(pts[0][1])],
                              dir=[float(d_end[0]), float(d_end[1])], under=under))
            geo[(vn, view)] = dict(tip0=tip0, o=o, u=u, L=L, ts=ts, pts=pts, nrm=nrm, body=body_a, moved=moved, under=under, mapB=along)
        mp = f'dg_brush_map_{V["name"]}.png'; Image.fromarray(atlas).save(os.path.join(out, mp))
        vj = os.path.join(out, f'_fx_{V["name"]}.json'); uni_v = dict(uni, uSeed=float(vn * 17))
        json.dump(dict(cell=C, uniforms=uni_v, views=views, steps=steps), open(vj, 'w'))
        fr = os.path.join(out, f'_frames_{V["name"]}.png')
        r_ = subprocess.run(['xvfb-run', '-a', 'node', os.path.join(HERE, 'ink_shader_render.js'), vj, os.path.join(out, mp), fr], capture_output=True, text=True, env=dict(os.environ, NODE_PATH=node_modules))
        line = (r_.stdout.strip().split('\n') or ['FAIL no output'])[-1]; gl_ok &= r_.returncode == 0 and line.startswith('PASS'); gl_note = line[5:] + r_.stderr[-200:]
        if r_.returncode: print('FAIL GLSL: ' + gl_note); return False
        frames[vn] = np.array(Image.open(fr).convert('RGBA')); os.remove(fr); os.remove(vj)
        variants.append(dict(name=V['name'], map=mp, views=views, atlas=[atlas.shape[1], atlas.shape[0]]))
    json.dump(dict(cell=C, sprite_frame=64, offset=off, interval_s=meta['interval_s'], uniforms=uni, variants=variants,
                   colours={k: '#%02x%02x%02x' % tuple(c) for k, c in CONFIG['COLOURS'].items()},
                   note='per stab: pick the next variant and set uSeed to a new number; draw one quad of cell x cell sprite pixels centred on the 64 px sprite cell with shaders/ink_stroke.frag; uP = time since the attack began / interval; under = draw before the sprite'),
              open(os.path.join(out, 'dg_brush_fx.json'), 'w'), indent=1)
    NV = len(variants); F = np.concatenate([frames[v] for v in range(NV)], 0); a = F[..., 3]
    res.append((gl_ok, f'GLSL ({NV} variants): ' + gl_note))
    res.append((max(variants[0]['atlas']) <= 1024, f"map textures: {NV} of {variants[0]['atlas'][0]} x {variants[0]['atlas'][1]} px (max 1024 each)"))
    res.append((not (set(np.unique(a)) - {0, 255}), 'shader output: 0 semi-transparent pixels'))
    allowed = {tuple(c) for c in CONFIG['COLOURS'].values()}; used = {tuple(int(v) for v in p[:3]) for p in F[a > 0]}
    res.append((used <= allowed and len(used) == 4, f'shader output colours: {len(used)} used, {len(used - allowed)} outside the four in CONFIG'))
    cellA = lambda vn, vi, k: frames[vn][vi * C:(vi + 1) * C, k * C:(k + 1) * C, 3] > 0
    allc = [(vn, vi, k) for vn in range(NV) for vi in range(8) for k in range(N)]
    edge = sum(1 for q in allc for m in [cellA(*q)] if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any())
    res.append((edge == 0, f'effect pixels on a cell edge: {edge} of {len(allc)} cells'))
    cnt = np.array([[[cellA(vn, vi, k).sum() for k in range(N)] for vi in range(8)] for vn in range(NV)]); pk = cnt.argmax(2)
    t_hit0, t_hit1 = sum(ms[:hit_i]) / total, sum(ms[:hit_i + 1]) / total
    okp = all(t_hit0 - 0.5 / N <= steps[k] <= t_hit1 + 0.5 / N for k in pk.ravel())
    res.append((okp, f'the stroke is fullest inside the hit frame ({t_hit0:.2f}-{t_hit1:.2f}) in all {NV * 8} variant views: fullest at {min(steps[k] for k in pk.ravel()):.2f}-{max(steps[k] for k in pk.ravel()):.2f}'))
    quiet = all(cnt[vn, vi, k] == 0 for vn, vi, k in allc if steps[k] < CONFIG['UNIFORMS']['uW0'])
    res.append((quiet and cnt[:, :, -1].max() <= 6, f'nothing is drawn during the wind-up, and at most {int(cnt[:, :, -1].max())} pixels are left on the last step (max 6)'))
    e = D.ORDER.index('east'); slab = []; lens = []; gaps = []; splits = []
    for vn in range(NV):
        g = geo[(vn, 'east')]; m = cellA(vn, e, pk[vn, e]); ys, xs = np.where(m); al = (np.stack([xs, ys], 1) + 0.5 - g['o']) @ g['u']; ln = float(al.max() - al.min()); lens.append(ln)
        th = [float((m & (g['mapB'] >= b0) & (g['mapB'] < b0 + 0.1)).sum() / (0.1 * g['L'])) for b0 in np.arange(0, 1, 0.1)]
        head_t, waist_t = max(th[0], th[1]), (th[4] + th[5]) / 2; slab.append((head_t / max(waist_t, 0.01), ln / (sum(th) / len(th))))
        ix = lambda t: int(np.argmin(np.abs(g['ts'] - t)))
        gaps.append(max(runs(m, g['pts'][ix(t)], g['nrm'])[1] for t in np.arange(0.3, 0.62, 0.02)))
        splits.append(max((runs(m, g['pts'][ix(t)], g['nrm'], 12.0) for t in np.arange(0.8, 1.0, 0.02)), key=lambda r: (r[0] >= 2, r[1])))
    res.append((min(lens) >= CONFIG['MIN_LEN'] and cnt[:, e].max(1).min() >= CONFIG['MIN_PIXELS'], f"east at its fullest: {' / '.join(f'{v:.0f}' for v in lens)} px long (min {CONFIG['MIN_LEN']}), {' / '.join(str(int(v)) for v in cnt[:, e].max(1))} pixels (min {CONFIG['MIN_PIXELS']})"))
    res.append((all(h >= CONFIG['HEAD_OVER_WAIST'] and s >= CONFIG['SLENDER_MIN'] for h, s in slab), f"not a slab (east, per variant): head / waist {' / '.join(f'{h:.1f}' for h, _ in slab)} (min {CONFIG['HEAD_OVER_WAIST']}); length / mean thickness {' / '.join(f'{s:.1f}' for _, s in slab)} (min {CONFIG['SLENDER_MIN']})"))
    res.append((min(gaps) >= CONFIG['GAP_MIN'], f"streak gap in the waist (east, per variant): {' / '.join(f'{v:.1f}' for v in gaps)} px wide (min {CONFIG['GAP_MIN']})"))
    res.append((all(n >= 2 and w >= CONFIG['GAP_MIN'] for n, w in splits), f"split tail (east, per variant): {' / '.join(f'{n} strands, {w:.1f} px apart' for n, w in splits)} (min 2 strands, {CONFIG['GAP_MIN']} px)"))
    # flecks: the largest piece of ink not connected to the stroke's biggest piece, over the steps after the write-on
    def biggest_loose(m):
        lab = np.zeros(m.shape, int); sizes = []
        for y0, x0 in zip(*np.where(m)):
            if lab[y0, x0]: continue
            st = [(y0, x0)]; lab[y0, x0] = len(sizes) + 1; n = 0
            while st:
                y, x = st.pop(); n += 1
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        y2, x2 = y + dy, x + dx
                        if 0 <= y2 < C and 0 <= x2 < C and m[y2, x2] and not lab[y2, x2]: lab[y2, x2] = len(sizes) + 1; st.append((y2, x2))
            sizes.append(n)
        sizes.sort(); return sizes[-2] if len(sizes) > 1 else 0
    fl = [max(biggest_loose(cellA(vn, e, k)) for k in range(N) if CONFIG['UNIFORMS']['uW1'] < steps[k] < CONFIG['UNIFORMS']['uD0'] + 0.1) for vn in range(NV)]
    res.append((min(fl) >= CONFIG['FLECK_MIN'], f"largest fleck (east, per variant): {' / '.join(str(v) for v in fl)} pixels (min {CONFIG['FLECK_MIN']})"))
    onb = []; near = 0.0
    for (vn, view), g in geo.items():
        vi = D.ORDER.index(view); m = cellA(vn, vi, pk[vn, vi]); ys, xs = np.where(m)
        if g['under']: near = max(near, float(np.hypot(xs + 0.5 - g['tip0'][0], ys + 0.5 - g['tip0'][1]).min())); continue
        if g['moved'] == 0: near = max(near, float(np.hypot(xs + 0.5 - g['tip0'][0], ys + 0.5 - g['tip0'][1]).min()))
        hc = g['o'] + g['u'] * (0.07 * g['L'] - CONFIG['BACK']); disc = (xx + 0.5 - hc[0]) ** 2 + (yy + 0.5 - hc[1]) ** 2 <= CONFIG['HEAD_R'] ** 2
        onb.append(float((disc & g['body']).sum() / disc.sum()))
    mv = sorted({(view, g['moved']) for (vn, view), g in geo.items() if g['moved']})
    res.append((max(onb) <= CONFIG['HEAD_ON_BODY_MAX'] and near <= CONFIG['TIP_NEAR'], f"pressed head on his body: at most {100 * max(onb):.0f} % (max {100 * CONFIG['HEAD_ON_BODY_MAX']:.0f} %); start moved forward in {', '.join(f'{v} {n} px' for v, n in mv) or 'no view'}; elsewhere it starts {near:.1f} px from the dagger's tip at worst (max {CONFIG['TIP_NEAR']})"))
    dif = []
    for i in range(NV):
        for j in range(i + 1, NV):
            a_, b_ = cellA(i, e, pk[i, e]), cellA(j, e, pk[j, e]); dif.append(100 * (a_ ^ b_).sum() / (a_ | b_).sum())
    res.append((min(dif) >= CONFIG['VARIANT_DIFF_MIN'], f"variants differ (east, fullest step, every pair): {' / '.join(f'{v:.0f}' for v in dif)} % of pixels (min {CONFIG['VARIANT_DIFF_MIN']})"))
    dryc = tuple(CONFIG['COLOURS']['uDryCol']); midc = tuple(CONFIG['COLOURS']['uMid']); glint = tuple(CONFIG['COLOURS']['uGlint'])
    has = lambda col, k: any(((frames[vn][vi * C:(vi + 1) * C, k * C:(k + 1) * C, :3] == col).all(2) & cellA(vn, vi, k)).any() for vn in range(NV) for vi in range(8))
    nd = sum(has(dryc, k) for k in range(N)); nm = sum(has(midc, k) for k in range(N)); gs = [k for k in range(N) if has(glint, k)]
    res.append((nd >= CONFIG['DRY_MIN_STEPS'] and nm >= CONFIG['DRY_MIN_STEPS'], f"the drying ink shows on {nd} steps and the bleed edge tone on {nm} steps (min {CONFIG['DRY_MIN_STEPS']} each)"))
    res.append((len(gs) > 0 and all(steps[k] < CONFIG['UNIFORMS']['uGlintTo'] for k in gs), f'the steel glint shows on {len(gs)} step(s), all while the stroke is being written'))
    # composites with DG's attack frames for the previews (the frame on screen at each step's time)
    cum = np.cumsum(ms) / total
    def comp(vn, vi, k):
        fi = min(int(np.searchsorted(cum, steps[k], side='right')), len(ms) - 1)
        spr = np.zeros((C, C, 4), np.uint8); spr[off:off + 64, off:off + 64] = sheet64[vi * 64:(vi + 1) * 64, fi * 64:(fi + 1) * 64]
        eff = frames[vn][vi * C:(vi + 1) * C, k * C:(k + 1) * C]
        lo, hi = (eff, spr) if D.ORDER[vi] in A.CONFIG['BEHIND'] else (spr, eff); c = lo.copy(); mm = hi[..., 3] > 0; c[mm] = hi[mm]; return c
    Image.fromarray(np.concatenate([np.concatenate([comp(vn, vi, k) for k in range(N)], 1) for vn in range(NV) for vi in range(8)], 0)).save(os.path.join(out, 'dg_brush_fx_with_dg_1x.png'))
    step_ms = round(total / N)
    def gif_runs(fr, path_, scale):
        # equal neighbouring frames become one frame held longer (the GIF writer drops repeats, which broke its own read-back check)
        fr2 = [fr[0]]; ms2 = [step_ms]
        for f_ in fr[1:]:
            if (f_ == fr2[-1]).all(): ms2[-1] += step_ms
            else: fr2.append(f_); ms2.append(step_ms)
        return gif(fr2, path_, ms2, scale)
    crop = lambda im: im[40:C - 40, 8:C - 8]
    g1 = gif_runs([comp(vn, e, k) for vn in range(NV) for k in range(N)], os.path.join(out, 'dg_brush_fx-east-3-stabs-5x.gif'), 5)
    g0 = gif_runs([comp(vn, 0, k) for vn in range(NV) for k in range(N)], os.path.join(out, 'dg_brush_fx-south-3-stabs-5x.gif'), 5)
    g2 = gif_runs([np.vstack([np.hstack([crop(comp(vn, i, k)) for i in r]) for r in ((0, 1, 2, 3), (4, 5, 6, 7))]) for vn in range(NV) for k in range(N)], os.path.join(out, 'dg_brush_fx-8dir-3-stabs-2x.gif'), 2)
    ok = bool(g0 and g1 and g2); res.append((ok, f'gifs: every decoded frame equals the composite: {ok}'))
    for ok_, l in res: print(('PASS ' if ok_ else 'FAIL ') + l)
    k = sum(bool(ok_) for ok_, _ in res); print(f'BRUSH FX CHECKS {k} of {len(res)} PASS')
    return k == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:6]) else 1)
