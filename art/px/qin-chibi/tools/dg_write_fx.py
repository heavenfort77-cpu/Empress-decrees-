# Qin Chibi Court: DG's skill and ult as calligraphy (design: docs/DG-KIT.md "PX46", owner 1 Dec 09:02 "yes to all").
# Skill 一去 (the Map Dagger lunge, key E): one long 勒 (horizontal stroke) laid on the floor along the lunge: pressed head where he
#   starts, thin level body with a streak gap, pressed stop where he lands. ONE map (painted level with klad); the shader reads it turned
#   and stretched along the lunge (uM0, uMx, uMy), so it serves any aim angle and the 长锋 range upgrade.
# Ult 不复还 (key R): he writes 永 on the floor in front of him (owner 1 Dec 09:14) in eight strokes (永字八法: 侧 勒 努 趯 策 掠 啄 磔); the eight characters
#   壮士一去兮不复还 are written one per stroke in two columns beside him (brush-written bitmaps from the LXGW WenKai kai font, OFL-1.1). ONE map painted in place; B = (stroke + position) / 8.
# Both use shaders/ink_stroke.frag (write-on, wet lead with a steel glint, bleed, flecks, drying) run on headless WebGL for the previews.
# Run: python3 -I dg_write_fx.py ROTATIONS_DIR DG_ATTACK_DIR OUTDIR NODE_MODULES_DIR [skill|ult|all]
import sys, os, json, subprocess, shutil, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import dg_brush_fx as B
from move_loops import gif

HERE = os.path.dirname(os.path.abspath(__file__))
# ===== CONFIG =====
CONFIG = {
    # the game file whose DG_KIT.strike values set the skill's length and lunge time
    'GAME': os.path.join(HERE, '..', '..', '..', '..', 'index.html'),
    # floor scale: screen pixels per metre along x and along depth (STUDY.md: 1 m = 36 x 24)
    'PX_M': (36.0, 24.0),
    # the pixel font for the poem's characters and its size
    # the poem's characters, brush-written: bitmaps baked by tools/bake_poem.py from the LXGW WenKai kai font (OFL-1.1), one cell per character
    'POEM_PNG': os.path.join(HERE, '..', 'fonts', 'poem_kai_24px.png'), 'POEM_CELL': 26,
    # colours as in dg_brush_fx.py
    'COLOURS': B.CONFIG['COLOURS'],
    'SKILL': {
        # map size in sprite pixels (the map file is 2x this), margin before and after the stroke, paint scale
        'MAP': (256, 48), 'MARGIN': 16, 'SCALE': 4,
        # pen and hair sizes on the paint canvas, eraser size for the streak gap
        'SIZE_INK': 60, 'SIZE_HAIR': 52, 'SIZE_GAP': 12,
        # the pressed ends are round: the stroke's line stops this far inside the lunge's ends so the ink ends where the lunge does
        'END_INSET': 5,
        # pen pressure along the 勒: pressed head, lift, thin level body, pressed stop with a small return
        'PRESS': [(0.0, 0.6), (0.02, 1.0), (0.07, 1.0), (0.13, 0.7), (0.5, 0.68), (0.87, 0.7), (0.93, 1.0), (0.98, 1.0), (1.0, 0.6)],
        # (measured 1 Dec: klad's ink pen draws size x 0.245 x pressure^1.5 sprite pixels wide at paint scale 4)
        # the stroke runs this far past where he lands, metres (owner 09:14: aimed down the screen it was hidden behind him; the stab
        # hits around his landing spot, radius 1.2 m, so the pressed stop marks the stab ahead of his feet)
        'EXTEND_M': 0.8,
        # the body rises this much at its middle (sprite pixels; a level stroke leans up a little); streak gap from-to (share)
        'RISE': 1.5, 'GAP': (0.16, 0.78),
        # how long the ink lasts after the lunge begins, seconds
        'LIFE_S': 0.9,
        # preview: effect cell and number of steps
        'CELL': 288, 'STEPS': 18,
        # the bleed field is capped here so the ink is fully gone on the last step
        'FIELD_MAX': 0.97,
        # preview aims: name, aim angle on the floor in degrees (0 = east, 90 = south), range factor (1.36 = three 长锋 picks), start x, y
        'AIMS': [('east', 0, 1.0, 40, 150), ('south', 90, 1.0, 128, 70), ('north-east', -45, 1.0, 60, 190), ('aim-20', 20, 1.0, 40, 110), ('east-long', 0, 1.36, 30, 150)],
        # shader uniforms that differ from the attack's: write-on over the lunge, drying, glint, lead, flecks
        'UNIFORMS': {'uW0': 0.001, 'uD0': 0.5, 'uLeadW': 0.16, 'uFleckSpeed': 26.0, 'uFleckSpread': 1.6, 'uSplashSpeed': 10.0, 'uSeed': 3.0},
        # checks: both pressed ends at least this many times the waist; length within this many pixels of the lunge
        'END_OVER_WAIST': 1.6, 'LEN_TOL': 8,
        # the body must be at least this many ink rows thick at the waist (owner 09:14: 3 px read as a thin line); aimed at the camera at
        # least this share of the ink must show beside his body
        'WAIST_MIN': 4.0, 'SOUTH_VISIBLE_MIN': 0.35,
        # the streak gap must stay at least this wide (pixels) in the diagonal aims too (owner 09:24: it vanished there at 2 px)
        'GAP_MIN': 2.0,
    },
    'ULT': {
        # effect cell (sprite pixels), paint scale, where his feet stand in the cell, the 永's box on the floor (width, depth in pixels),
        # and how far below his feet the box starts: the 永 is written on the floor IN FRONT of him (toward the camera). Centred on him,
        # his body hid the dot, the 勒 and the top of the 努 (first render, 1 Dec); owner's call, see STUDY.md "PX47"
        'CELL': 224, 'SCALE': 4, 'FEET': (80, 78), 'BOX': (128, 84), 'BOX_TOP': 3,
        # the bleed field is capped here so the ink is fully gone on the last step
        'FIELD_MAX': 0.97,
        # pen and hair sizes on the paint canvas
        'SIZE_INK': 38, 'SIZE_HAIR': 34,
        # the eight strokes in writing order: name, points in the box (0-1, y down; three points = a curve), pressure along it
        'STROKES': [
            ('侧', [(0.45, 0.02), (0.56, 0.15)], [(0, 0.3), (0.6, 1.0), (1, 0.55)]),
            ('勒', [(0.27, 0.31), (0.55, 0.27)], [(0, 0.75), (0.2, 0.5), (1, 0.8)]),
            ('努', [(0.55, 0.27), (0.56, 0.58), (0.55, 0.90)], [(0, 0.9), (0.5, 0.6), (1, 0.75)]),
            ('趯', [(0.55, 0.90), (0.41, 0.76)], [(0, 0.9), (1, 0.05)]),
            ('策', [(0.08, 0.57), (0.38, 0.42)], [(0, 0.85), (1, 0.12)]),
            ('掠', [(0.38, 0.42), (0.30, 0.70), (0.05, 0.88)], [(0, 0.8), (0.5, 0.5), (1, 0.05)]),
            ('啄', [(0.90, 0.26), (0.63, 0.47)], [(0, 0.9), (1, 0.1)]),
            ('磔', [(0.60, 0.46), (0.76, 0.68), (0.97, 0.90)], [(0, 0.3), (0.45, 0.7), (0.85, 1.0), (1, 0.15)]),
        ],
        # the poem line, one character per stroke. Owner 09:14: 12 px characters were small: each is enlarged to 24 px with the Scale2x
        # pixel-art rule (single-size pixels, smoothed diagonals) and the line is written the traditional way, top to bottom in two
        # columns of four, right column first: left x of the right column, top y, column pitch and row pitch in pixels
        'POEM': '壮士一去兮不复还', 'COLS': (180, 4, 28, 27),
        # writing takes WRITE_S seconds, the ink is gone at LIFE_S; preview steps
        'WRITE_S': 1.6, 'LIFE_S': 2.4, 'STEPS': 30,
        # shader uniforms that differ from the attack's
        'UNIFORMS': {'uW0': 0.001, 'uLeadW': 0.05, 'uFleckSpeed': 26.0, 'uFleckLife': 0.3, 'uSeed': 5.0, 'uEase': 0.0},
        # his writing pose (owner 09:24: his own frames, not the attack's): per stroke he plays dg_write_pose press, drag, lift at these
        # shares of the stroke's time, facing south-west, south or south-east by where the stroke lies (pixels from him)
        'POSE_SPLIT': (0.3, 0.8), 'POSE_SIDE': 18,
    },
}

def strike_cfg():
    import re
    src = open(CONFIG['GAME'], encoding='utf-8').read(); i = src.index('DG_KIT: {'); m = re.search(r"strike: \{[^}]*\}", src[i:]).group(0)
    g = lambda k: float(re.search(k + r": ([0-9.]+)", m).group(1))
    return g('range'), g('dashS'), g('radius')

def press_of(P):
    def f(t):
        for (a, pa), (b, pb) in zip(P, P[1:]):
            if a <= t <= b: return pa + (pb - pa) * (t - a) / max(b - a, 1e-9)
        return P[-1][1]
    return f

def klad_stroke(doc, brush, size, pts, pr, S, erase=False):
    arg = '--points=' + ' '.join(f'{p[0] * S:.1f},{p[1] * S:.1f},{pr(t):.2f}' for t, p in zip(np.linspace(0, 1, len(pts)), pts))
    B.klad('stroke', doc, 'l1', '--brush', brush, '--size', size, *([] if erase else ['--color', '#000000']), arg)

def new_doc(doc, w, h):
    if os.path.exists(doc): shutil.rmtree(doc) if os.path.isdir(doc) else os.remove(doc)
    B.klad('new', doc, '--width', w, '--height', h)

def export(doc, w, h, S, keep=1):
    # mean coverage per cell of S / keep paint pixels (keep 2 = a map at twice the sprite resolution)
    png = doc[:-5] + '_x.png'; B.klad('export', doc, '-o', png)
    a = np.array(Image.open(png).convert('RGBA'))[..., 3].astype(float) / 255; os.remove(png); k = S // keep
    return a.reshape(h * keep, k, w * keep, k).mean((1, 3))

def blur(a, sigma):
    kx = np.arange(-int(4 * sigma) - 1, int(4 * sigma) + 2); kern = np.exp(-kx ** 2 / (2 * sigma ** 2)); kern /= kern.sum()
    return np.apply_along_axis(lambda v: np.convolve(v, kern, 'same'), 1, np.apply_along_axis(lambda v: np.convolve(v, kern, 'same'), 0, a))

def curve(pts, n=24):
    P = np.array(pts, float); t = np.linspace(0, 1, n)[:, None]
    if len(P) == 2: return P[0] + (P[1] - P[0]) * t
    c = 2 * P[1] - 0.5 * (P[0] + P[2]); return (1 - t) ** 2 * P[0] + 2 * (1 - t) * t * c + t ** 2 * P[2]

def run_gl(out, name, cell, uniforms, views, steps, map_png, node_modules):
    vj = os.path.join(out, f'_{name}.json'); fr = os.path.join(out, f'_{name}_frames.png')
    json.dump(dict(cell=cell, uniforms=uniforms, views=views, steps=steps), open(vj, 'w'))
    r = subprocess.run(['xvfb-run', '-a', 'node', os.path.join(HERE, 'ink_shader_render.js'), vj, map_png, fr], capture_output=True, text=True, env=dict(os.environ, NODE_PATH=node_modules))
    line = (r.stdout.strip().split('\n') or ['FAIL no output'])[-1]; os.remove(vj)
    if r.returncode: raise SystemExit('FAIL GLSL: ' + line + r.stderr[-300:])
    F = np.array(Image.open(fr).convert('RGBA')); os.remove(fr); return F, line

def base_uniforms(extra):
    u = dict(B.CONFIG['UNIFORMS']); u.update({k: [v / 255 for v in c] for k, c in CONFIG['COLOURS'].items()}); u.update(extra); return u

def gif_runs(fr, path_, step_ms, scale):
    fr2 = [fr[0]]; ms2 = [step_ms]
    for f_ in fr[1:]:
        if (f_ == fr2[-1]).all(): ms2[-1] += step_ms
        else: fr2.append(f_); ms2.append(step_ms)
    return gif(fr2, path_, ms2, scale)

def common_checks(res, F, name, last_max=6):
    a = F[..., 3]; allowed = {tuple(c) for c in CONFIG['COLOURS'].values()}; used = {tuple(int(v) for v in p[:3]) for p in F[a > 0]}
    res.append((not (set(np.unique(a)) - {0, 255}), f'{name}: 0 semi-transparent pixels'))
    res.append((used <= allowed, f'{name} colours: {len(used)} used, {len(used - allowed)} outside the four in CONFIG'))

def largest(m):
    # the biggest connected piece of a mask (the stroke without its flecks)
    lab = np.zeros(m.shape, int); best = (0, 0); k = 0; h, w = m.shape
    for y0, x0 in zip(*np.where(m)):
        if lab[y0, x0]: continue
        k += 1; st = [(y0, x0)]; lab[y0, x0] = k; n = 0
        while st:
            y, x = st.pop(); n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    y2, x2 = y + dy, x + dx
                    if 0 <= y2 < h and 0 <= x2 < w and m[y2, x2] and not lab[y2, x2]: lab[y2, x2] = k; st.append((y2, x2))
        best = max(best, (n, k))
    return lab == best[1]

def over(lo, hi):
    c = lo.copy(); m = hi[..., 3] > 0; c[m] = hi[m]; return c

def skill(rot, atk, out, node_modules):
    K = CONFIG['SKILL']; res = []; rng, dash_s, radius = strike_cfg(); S = K['SCALE']; W, H = K['MAP']; mg = K['MARGIN']
    src = os.path.join(out, 'klad_src'); os.makedirs(src, exist_ok=True)
    ts = np.linspace(0, 1, 60); ins = K['END_INSET']; line = np.stack([mg + ins + ts * (W - 2 * mg - 2 * ins), H / 2 - K['RISE'] * np.sin(np.pi * ts)], 1); pr = press_of(K['PRESS'])
    doc = os.path.join(src, 'skill_le_body.klad'); new_doc(doc, W * S, H * S); klad_stroke(doc, 'ink', K['SIZE_INK'], line, pr, S)
    g0, g1 = K['GAP']; kk = (ts >= g0) & (ts <= g1); klad_stroke(doc, 'eraser', K['SIZE_GAP'], line[kk] + np.array([0, 0.8]), lambda t: 1.0, S, erase=True)
    body = export(doc, W, H, S, keep=2)
    doc = os.path.join(src, 'skill_le_hair.klad'); new_doc(doc, W * S, H * S); klad_stroke(doc, 'flat-bristle', K['SIZE_HAIR'], line[ts >= 0.08], lambda t: 0.9, S)
    hair = export(doc, W, H, S, keep=2)
    mp = np.zeros((H * 2, W * 2, 4), np.uint8); xs = (np.arange(W * 2) + 0.5) / 2; along = np.clip((xs - mg) / (W - 2 * mg), 0, 1)
    mp[..., 0] = np.round(body * 255); mp[..., 1] = np.round(hair * 255); mp[..., 2] = np.round(along * 255)[None, :]; mp[..., 3] = np.round(np.clip(blur(body, 3.2), 0, K['FIELD_MAX']) * 255); mp[mp[..., 3] < 4] = 0
    map_png = os.path.join(out, 'dg_skill_le_map.png'); Image.fromarray(mp).save(map_png)
    C = K['CELL']; N = K['STEPS']; steps = [(i + 0.5) / N for i in range(N)]; kx, kz = CONFIG['PX_M']; kg = kz / kx; views = []; geo = []
    w1 = dash_s / K['LIFE_S']
    for name, deg, rf, ax, ay in K['AIMS']:
        d = np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))]); n = np.array([-d[1], d[0]]); Lg = (rng * rf + K['EXTEND_M']) * kx; Ll = rng * rf * kx
        A = np.array([ax, ay], float); Bp = A + np.array([d[0] * Lg, d[1] * Lg * kg]); sx = (1 - 2 * mg / W) / Lg; m0 = mg / W
        M = [m0 - sx * (d[0] * A[0] + d[1] * A[1] / kg), 0.5 - (n[0] * A[0] + n[1] * A[1] / kg) / H, sx * d[0], n[0] / H, sx * d[1] / kg, n[1] / H / kg]
        sd = (Bp - A) / np.linalg.norm(Bp - A)
        views.append(dict(name=name, rect=[0, 0, 1, 1], tip=[float(Bp[0]), float(Bp[1])], start=[float(A[0]), float(A[1])], dir=[float(sd[0]), float(sd[1])], m=M))
        geo.append((name, deg, rf, A, Bp, sd, A + np.array([d[0] * Ll, d[1] * Ll * kg])))
    uni = base_uniforms(dict(K['UNIFORMS'], uW1=round(w1, 3), uGlintTo=round(w1 + 0.03, 3)))
    F, gl_line = run_gl(out, 'skill', C, uni, views, steps, map_png, node_modules)
    res.append((gl_line.startswith('PASS'), 'skill GLSL: ' + gl_line[5:])); common_checks(res, F, 'skill')
    res.append((max(mp.shape[:2]) <= 1024, f'skill map {mp.shape[1]} x {mp.shape[0]} px (max 1024), one map for every aim and range'))
    cellA = lambda vi, k: F[vi * C:(vi + 1) * C, k * C:(k + 1) * C, 3] > 0
    cnt = np.array([[cellA(vi, k).sum() for k in range(N)] for vi in range(len(views))]); pk = cnt.argmax(1)
    edge = sum(1 for vi in range(len(views)) for k in range(N) for m in [cellA(vi, k)] if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any())
    res.append((edge == 0 and cnt[:, -1].max() <= 6, f'skill: {edge} cells with a pixel on the cell edge; at most {int(cnt[:, -1].max())} pixels left on the last step (max 6)'))
    lens = []
    for vi, (name, deg, rf, A, Bp, sd, Land) in enumerate(geo):
        ys, xs_ = np.where(largest(cellA(vi, pk[vi]))); al = (np.stack([xs_, ys], 1) + 0.5 - A) @ sd; want = float(np.linalg.norm(Bp - A))
        lens.append((name, float(al.max() - al.min()), want))
    okl = all(abs(l - w) <= K['LEN_TOL'] for _, l, w in lens)
    res.append((okl, 'skill length on screen (largest ink piece) against the lunge plus the reach of the stab (' + f'{rng:.0f} m): ' + ', '.join(f'{n} {l:.0f}/{w:.0f} px' for n, l, w in lens) + f" (within {K['LEN_TOL']})"))
    # thickness along the east stroke (rows covered per column, mean per tenth)
    m = largest(cellA(0, pk[0])); A, Bp = geo[0][3], geo[0][4]; colw = m.sum(0)[int(A[0]):int(Bp[0])]; th = [float(c.mean()) for c in np.array_split(colw, 10)]
    waist = (th[4] + th[5]) / 2; okk = th[0] >= K['END_OVER_WAIST'] * waist and th[9] >= K['END_OVER_WAIST'] * waist
    okk = okk and waist >= K['WAIST_MIN']
    res.append((okk, f"skill 勒 shape (east): ink rows per tenth {' '.join(f'{v:.1f}' for v in th)}; waist {waist:.1f} (min {K['WAIST_MIN']}); head {th[0] / waist:.1f} x and stop {th[9] / waist:.1f} x the waist (min {K['END_OVER_WAIST']})"))
    gapw = []
    for vi, (name, deg, rf, A, Bp, sd, Land) in enumerate(geo):
        if name not in ('north-east', 'aim-20', 'east'): continue
        m = largest(cellA(vi, pk[vi])); nrm = np.array([-sd[1], sd[0]]); best = 0.0
        for t in np.arange(0.25, 0.7, 0.02):
            p0 = A + (Bp - A) * t; on = []
            for q in np.arange(-6, 6, 0.25):
                x, y = int(p0[0] + nrm[0] * q), int(p0[1] + nrm[1] * q); on.append(0 <= x < C and 0 <= y < C and bool(m[y, x]))
            on = np.array(on); idx = np.where(on)[0]
            if len(idx) < 2: continue
            seg = on[idx[0]:idx[-1] + 1]; cur = run = 0
            for v in seg:
                cur = 0 if v else cur + 1; run = max(run, cur)
            best = max(best, run * 0.25)
        gapw.append((name, best))
    res.append((min(w for _, w in gapw) >= K['GAP_MIN'], 'skill streak gap, widest across the waist: ' + ', '.join(f'{n} {w:.1f} px' for n, w in gapw) + f" (min {K['GAP_MIN']})"))
    fullw = [steps[k] for k in pk]; res.append((all(w1 <= s <= K['UNIFORMS']['uD0'] + 0.08 for s in fullw), f'skill is fullest after the lunge and before the drying: {min(fullw):.2f}-{max(fullw):.2f} (lunge ends {w1:.2f})'))
    # previews: DG lunges along the stroke (his strike frame while moving, hit frame on landing, then standing); the ink is under him
    meta = json.load(open(os.path.join(atk, 'dg_attack.json'))); sheet64 = np.array(Image.open(os.path.join(atk, 'dg_attack_8dir_1x.png')).convert('RGBA'))
    lunge = np.array(Image.open(os.path.join(os.path.dirname(out), 'dg_lunge', 'dg_lunge_8dir_1x.png')).convert('RGBA'))
    def sprite(vi, k):
        name, deg, rf, A, Bp, sd, Land = geo[vi]; p = steps[k]; vrow = int(round((deg % 360) / 45)) % 8
        # dg_move8 order starts at south and turns toward east: south, south-east, east, north-east, north, north-west, west, south-west
        row = {0: 2, 1: 1, 2: 0, 3: 7, 4: 6, 5: 5, 6: 4, 7: 3}[vrow]
        fi = 2 if p < w1 + 0.2 else 4; pos = A + (Land - A) * min(p / w1, 1.0); li = min(int(p / w1 * 3), 2)
        base = np.array(Image.open(os.path.join(rot, D.ORDER[row] + '.png')).convert('RGBA')); gy = int(np.where(base[..., 3].any(1))[0].max())
        spr = np.zeros((C, C, 4), np.uint8); x0 = int(round(pos[0])) - 32; y0 = int(round(pos[1])) - gy; cell = lunge[row * 64:(row + 1) * 64, li * 64:(li + 1) * 64] if p < w1 else sheet64[row * 64:(row + 1) * 64, fi * 64:(fi + 1) * 64]
        xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + 64, C), min(y0 + 64, C); spr[ya:yb, xa:xb] = cell[ya - y0:yb - y0, xa - x0:xb - x0]
        return spr
    comp = lambda vi, k: over(F[vi * C:(vi + 1) * C, k * C:(k + 1) * C], sprite(vi, k))
    si = [g[0] for g in geo].index('south'); m_ = cellA(si, pk[si]); vis = float((m_ & ~(sprite(si, pk[si])[..., 3] > 0)).sum() / m_.sum())
    res.append((vis >= K['SOUTH_VISIBLE_MIN'], f"skill aimed at the camera: {100 * vis:.0f} % of the ink shows beside his body at its fullest (min {100 * K['SOUTH_VISIBLE_MIN']:.0f} %)"))
    step_ms = round(K['LIFE_S'] * 1000 / N); oks = True
    for vi, g in enumerate(geo):
        oks &= bool(gif_runs([comp(vi, k) for k in range(N)], os.path.join(out, f'dg_skill_le-{g[0]}-3x.gif'), step_ms, 3))
    res.append((oks, f'skill gifs: every decoded frame equals the composite: {oks}'))
    Image.fromarray(np.concatenate([np.concatenate([comp(vi, k) for k in range(0, N, 2)], 1) for vi in range(len(geo))], 0)).save(os.path.join(out, 'dg_skill_le_with_dg_1x.png'))
    json.dump(dict(map='dg_skill_le_map.png', map_px=[W, H], margin=mg, life_s=K['LIFE_S'], range_m=rng, lunge_s=dash_s, uniforms=uni,
                   note='floor effect under the characters: uM0, uMx, uMy from the lunge start, aim and range (formula in dg_write_fx.py skill()); uP = time since the lunge began / life_s'),
              open(os.path.join(out, 'dg_skill_le.json'), 'w'), indent=1)
    return res

def ult(rot, atk, out, node_modules):
    K = CONFIG['ULT']; res = []; C = K['CELL']; S = K['SCALE']; fx, fy = K['FEET']; bw, bh = K['BOX']
    src = os.path.join(out, 'klad_src'); os.makedirs(src, exist_ok=True); NS = len(K['STROKES'])
    to_px = lambda p: np.array([fx + (p[0] - 0.5) * bw, fy + K['BOX_TOP'] + p[1] * bh])
    yy, xx = np.mgrid[0:C, 0:C]; P = np.stack([xx + 0.5, yy + 0.5], -1).reshape(-1, 2)
    body = np.zeros((C, C)); pos = np.zeros((C, C)); segs = []; hair_doc = os.path.join(src, 'ult_yong_hair.klad'); new_doc(hair_doc, C * S, C * S)
    for i, (nm, pts, prs) in enumerate(K['STROKES']):
        cv = np.array([to_px(p) for p in curve(pts)]); pr = press_of(prs)
        doc = os.path.join(src, f'ult_yong_{i + 1}.klad'); new_doc(doc, C * S, C * S); klad_stroke(doc, 'ink', K['SIZE_INK'], cv[::3], pr, S)
        cov = export(doc, C, C, S); klad_stroke(hair_doc, 'flat-bristle', K['SIZE_HAIR'], cv[::3], lambda t: 0.9, S)
        near = np.argmin(((P[:, None, :] - cv[None, :, :]) ** 2).sum(-1), 1).reshape(C, C) / (len(cv) - 1)
        win = cov > body; body[win] = cov[win]; pos[win] = (i + 0.02 + 0.96 * near[win]) / NS
        segs.append(dict(name=nm, a=cv[0], b=cv[-1]))
    hair = export(hair_doc, C, C, S)
    mp = np.zeros((C, C, 4), np.uint8); mp[..., 0] = np.round(body * 255); mp[..., 1] = np.round(hair * 255); mp[..., 2] = np.round(pos * 255); mp[..., 3] = np.round(np.clip(blur(body, 1.6), 0, K['FIELD_MAX']) * 255)
    # the poem: one character per stroke, written at the start of its stroke (B = the stroke's first value); solid, no bleed field beyond itself
    pm = np.array(Image.open(CONFIG['POEM_PNG']).convert('L')) > 127; pc = CONFIG['POEM_CELL']; cx0, cy0, cpx, cpy = K['COLS']; chars = []
    for i, ch in enumerate(K['POEM']):
        g = pm[:, i * pc:(i + 1) * pc]
        ys, xs = np.where(g); x0 = cx0 - (i // 4) * cpx; ry = cy0 + (i % 4) * cpy
        for y, x in zip(ys, xs):
            # written on with its stroke: top to bottom, left to right within the character (B runs through stroke i's share)
            q = (0.8 * (y - ys.min()) / max(1, ys.max() - ys.min()) + 0.2 * (x - xs.min()) / max(1, xs.max() - xs.min()))
            mp[ry + y, x0 + x] = (255, 150, int(round((i + 0.02 + 0.96 * q) / NS * 255)), int(round(K['FIELD_MAX'] * 255)))
        chars.append((ch, [(ry + y, x0 + x) for y, x in zip(ys, xs)]))
    mp[mp[..., 3] < 4] = 0
    map_png = os.path.join(out, 'dg_ult_yong_map.png'); Image.fromarray(mp).save(map_png)
    N = K['STEPS']; steps = [(i + 0.5) / N for i in range(N)]; w1 = K['WRITE_S'] / K['LIFE_S']
    tip = segs[-1]['b']; d_end = segs[-1]['b'] - segs[-1]['a']; d_end = d_end / np.linalg.norm(d_end)
    uni = base_uniforms(dict(K['UNIFORMS'], uW1=round(w1, 3), uGlintTo=round(w1 + 0.01, 3), uD0=round(w1 + 0.06, 3)))
    views = [dict(name='ult', rect=[0, 0, 1, 1], tip=[float(tip[0]), float(tip[1])], start=[float(segs[0]['a'][0]), float(segs[0]['a'][1])], dir=[float(d_end[0]), float(d_end[1])])]
    F, gl_line = run_gl(out, 'ult', C, uni, views, steps, map_png, node_modules)
    res.append((gl_line.startswith('PASS'), 'ult GLSL: ' + gl_line[5:])); common_checks(res, F, 'ult')
    res.append((max(mp.shape[:2]) <= 1024, f'ult map {mp.shape[1]} x {mp.shape[0]} px (max 1024)'))
    cellA = lambda k: F[:C, k * C:(k + 1) * C, 3] > 0; cnt = np.array([cellA(k).sum() for k in range(N)])
    edge = sum(1 for k in range(N) for m in [cellA(k)] if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any())
    res.append((edge == 0 and cnt[-1] <= 6, f'ult: {edge} steps with a pixel on the cell edge; {int(cnt[-1])} pixels left on the last step (max 6)'))
    band = lambda i: (body > 0.55) & (pos >= i / NS) & (pos < (i + 1) / NS)
    first = []
    for i in range(NS):
        b = band(i); first.append(next((k for k in range(N) if (cellA(k) & b).sum() >= 0.5 * b.sum()), None))
    gaps_ = [first[i + 1] - first[i] for i in range(NS - 1)] if all(f is not None for f in first) else [0]
    oko = all(f is not None for f in first) and all(first[i] < first[i + 1] for i in range(NS - 1)) and max(gaps_) - min(gaps_) <= 2
    res.append((oko, 'ult strokes appear in writing order, each at least half written by step: ' + ' '.join(f"{K['STROKES'][i][0]} {first[i]}" for i in range(NS)) + f' (of {N}; must rise, and the steps between strokes may differ by at most 2: even pace)'))
    sfull = [next((k for k in range(N) if (cellA(k) & band(i)).sum() >= 0.9 * band(i).sum()), None) for i in range(NS)]
    cfirst = [next((k for k in range(N) if sum(cellA(k)[y, x] for y, x in px) >= 0.9 * len(px)), None) for ch, px in chars]
    okc = all(c is not None for c in cfirst + sfull) and all(cfirst[i] <= sfull[i] + 1 for i in range(NS)) and all(cfirst[i] < cfirst[i + 1] for i in range(NS - 1))
    res.append((okc, 'ult characters are written one per stroke, each done no later than one step after its stroke: ' + ' '.join(f'{chars[i][0]} {cfirst[i]}/{sfull[i]}' for i in range(NS))))
    pkk = int(cnt.argmax()); allc = all(sum(cellA(pkk)[y, x] for y, x in px) >= 0.9 * len(px) for ch, px in chars)
    res.append((allc and w1 - 0.05 <= steps[pkk] <= w1 + 0.15, f'ult is fullest at {steps[pkk]:.2f} (writing ends {w1:.2f}) with all 8 characters and {int(cnt[pkk])} pixels'))
    # his writing pose: per stroke his stab frames toward the floor, turned to the side the stroke lies on; the ink is all under him
    meta = json.load(open(os.path.join(atk, 'dg_attack.json'))); sheet64 = np.array(Image.open(os.path.join(atk, 'dg_attack_8dir_1x.png')).convert('RGBA')); tg = meta['tags']
    wp = np.array(Image.open(os.path.join(os.path.dirname(out), 'dg_write_pose', 'dg_write_pose_8dir_1x.png')).convert('RGBA'))
    face = []
    for sg in segs:
        mx = (sg['a'][0] + sg['b'][0]) / 2 - fx; face.append('south-west' if mx < -K['POSE_SIDE'] else 'south-east' if mx > K['POSE_SIDE'] else 'south')
    stroke_s = K['WRITE_S'] / 1.05 / NS
    def comp(k):
        t = steps[k] * K['LIFE_S']; i = int(t / stroke_s); row = D.ORDER.index(face[min(i, NS - 1)])
        cell = sheet64[row * 64:(row + 1) * 64, tg.index('stand') * 64:(tg.index('stand') + 1) * 64]
        if i < NS:
            ph = (t - i * stroke_s) / stroke_s; wi = 0 if ph < K['POSE_SPLIT'][0] else 1 if ph < K['POSE_SPLIT'][1] else 2
            cell = wp[row * 64:(row + 1) * 64, wi * 64:(wi + 1) * 64]
        else: row = D.ORDER.index('south'); cell = sheet64[row * 64:(row + 1) * 64, tg.index('stand') * 64:(tg.index('stand') + 1) * 64]
        base = np.array(Image.open(os.path.join(rot, D.ORDER[row] + '.png')).convert('RGBA')); gy = int(np.where(base[..., 3].any(1))[0].max())
        spr = np.zeros((C, C, 4), np.uint8); spr[fy - gy:fy - gy + 64, fx - 32:fx + 32] = cell
        return over(F[:C, k * C:(k + 1) * C], spr)
    poses = len({(int(steps[k] * K['LIFE_S'] / stroke_s), comp(k)[fy - 64:fy + 2, fx - 32:fx + 32].tobytes()) for k in range(N)})
    res.append((len(set(face)) == 3, f"ult writing pose: he faces {', '.join(sorted(set(face)))} by stroke ({' '.join(face[i][6:] or 's' for i in range(NS))})"))
    step_ms = round(K['LIFE_S'] * 1000 / N)
    ok = bool(gif_runs([comp(k) for k in range(N)], os.path.join(out, 'dg_ult_yong-4x.gif'), step_ms, 4))
    res.append((ok, f'ult gif: every decoded frame equals the composite: {ok}'))
    Image.fromarray(np.concatenate([np.concatenate([comp(k) for k in ks], 1) for ks in (range(1, 20, 5), range(19, 30, 3))], 0)).save(os.path.join(out, 'dg_ult_yong_with_dg_1x.png'))
    kx, kz = CONFIG['PX_M']
    hits = [dict(stroke=s['name'], char=K['POEM'][i], facing=face[i], from_m=[round(float((s['a'][0] - fx) / kx), 2), round(float((s['a'][1] - fy) / kz), 2)],
                 to_m=[round(float((s['b'][0] - fx) / kx), 2), round(float((s['b'][1] - fy) / kz), 2)], done_s=round(float(stroke_s * (i + 1)), 2)) for i, s in enumerate(segs)]
    json.dump(dict(map='dg_ult_yong_map.png', cell=C, feet=[fx, fy], write_s=K['WRITE_S'], life_s=K['LIFE_S'], uniforms=uni, strokes=hits,
                   note='floor effect, all of it drawn under him; uP = time since the cast / life_s; strokes = each stroke as a line in metres from his feet (x right, y toward the camera) and the time it is fully written: the hit shapes'),
              open(os.path.join(out, 'dg_ult_yong.json'), 'w'), indent=1)
    return res

def main(rot, atk, outdir, node_modules, which='all'):
    out = os.path.join(outdir, 'dg_write_fx'); os.makedirs(out, exist_ok=True); res = []
    if which in ('skill', 'all'): res += skill(rot, atk, out, node_modules)
    if which in ('ult', 'all'): res += ult(rot, atk, out, node_modules)
    for ok_, l in res: print(('PASS ' if ok_ else 'FAIL ') + l)
    k = sum(bool(ok_) for ok_, _ in res); print(f'WRITE FX CHECKS {k} of {len(res)} PASS')
    return k == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:6]) else 1)
