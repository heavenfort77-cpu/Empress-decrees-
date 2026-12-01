# Qin Chibi Court: the "crab" buff creature (GDD: a neutral creature that never attacks and gives a boon to the last hitter; working name).
# Owner 30 Nov 15:50: built by the same three-skill route as the Tiger Demon machine. Own design in Qin bronze: a walking 鼎 (ding):
# a lidded bronze cauldron with its two upright ears, coals glowing behind a grille in its belly, on six jointed legs, with two pincers
# and eyes on stalks. Game size: body radius 0.7 m (CONFIG.CRAB.r), lower than a character.
# cocolito method 2: a parts model of signed-distance shapes sphere-traced at sprite size; renderer block copied from guard_render.py.
# Run: python3 -I crab_render.py OUTDIR [views|all]     (needs numpy, Pillow, champ_render.py beside it)
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champ_render import sph, ell, cap, box, cut

# ===== CONFIG =====
CONFIG = {
    # frame size, pixels (the characters use 64)
    'FRAME': 96,
    # model scale: sprite pixels per model unit
    'SCALE': 1.0,
    # camera pitch down from level, degrees (the cast's "low top-down" view)
    'PITCH': 22,
    # height of the view centre above the ground, model units
    'VIEW_Y': 16.0,
    # light direction in camera space: x right, y up, z toward the viewer (upper left, front, like the cast)
    'LIGHT': (-0.55, 0.62, 0.56),
    # how much a cast shadow darkens (1 = none)
    'SHADOW': 0.55,
    # strength of the per-pixel tone jitter that gives the painted, broken look (0 = clean bands)
    'JITTER': 0.07,
    # depth step that draws an ink line between two parts, model units; smaller steps get the part's darkest tone
    'INK_STEP': 3.0, 'LINE_STEP': 1.2,
    # row of the lowest pixel in the frame
    'GROUND': 84,
    # size: 36 px per metre across; the game's crab is 1.4 m across its body (CONFIG.CRAB.r 0.7), legs and pincers beyond that; lower than DG
    'DG_H': 63, 'DG_W': 40, 'H_MIN': 30, 'H_MAX': 56, 'W_MIN': 36, 'W_MAX': 84,
    # largest share of pixels with no same-colour neighbour (the tiger machine's sheets measure 26-30 %, out/px25/check.txt)
    'SINGLE_MAX': 32,
}
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
# Ramps (dark to light): the tiger machine's and the guard's, unchanged.
RAMPS = {
    'bronze':  ['#2f1e2d', '#432a26', '#5e3d27', '#76512c', '#97723d', '#b98c45', '#d6aa55', '#f1c76c', '#fbe3a0'],
    'patina':  ['#1b1f2a', '#24303a', '#2f4f4a', '#3f6658', '#4f7a6c', '#6b9480', '#8fb09a', '#b5cdb4', '#d6e3cb'],
    'lacquer': ['#110d19', '#1b0f20', '#241626', '#2f1e2d', '#36232c', '#432a36', '#4b4561', '#705265', '#81809b'],
    'gold':    ['#563629', '#76512c', '#a98041', '#c19348', '#daa953', '#f1c76c', '#f6dc84', '#fdecae', '#fff6d6'],
    'silver':  ['#3c364f', '#57546d', '#81809b', '#8c97a7', '#aeb2b7', '#cbd2e4', '#dfe5ee', '#eff3f4', '#ffffff'],
    'fire':    ['#7d2025', '#a8321e', '#b8401e', '#c84923', '#e8742a', '#f6aa48', '#f6aa48', '#fde49a', '#fde49a'],
    'water':   ['#141a36', '#1a2a4e', '#1f3d6b', '#24568c', '#2a74b0', '#2e94d4', '#2ea8e8', '#7fcdf2', '#d2eefb'],
}
INK = '#000105'
ORDER = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']

def rings(axis_pt0, axis_pt1, gap, w, mat2):
    # bands along a part
    a, b = np.array(axis_pt0, float), np.array(axis_pt1, float)
    def f(P):
        t = ((P - a) @ (b - a)) / np.linalg.norm(b - a)
        m = np.full(len(P), '', object); m[np.mod(t, gap) < w] = mat2
        return m
    return f
def disc(c, r, h):
    # a flat ring or band: a short upright cylinder (centre, radius, half height)
    c = np.array(c, float)
    return lambda P: np.maximum(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) - r, np.abs(P[:, 1] - c[1]) - h)
LOOKS = {
    'awake': {'plate': 'bronze', 'core': 'lacquer', 'inlay': 'lacquer', 'hub': 'gold', 'edge': 'silver', 'eye': 'fire', 'wood': 'lacquer'},
}

def model(pose='stand', phase=None):
    P = []
    def add(name, f, mat, pat=None): P.append((name, f, mat, pat))
    def both(name, mk, mat, pat=None):
        for s, tag in ((1, 'L'), (-1, 'R')): add(name + tag, mk(s), mat, pat)
    # ----- the cauldron body: a round bronze bowl with band inlay, a gold rim, a domed lid with a knob, the ding's two upright ears -----
    add('bowl', ell((0, 16, 0), (19, 9.5, 14.5)), 'plate', rings((0, 6, 0), (0, 26, 0), 5.0, 1.2, 'inlay'))
    add('rim', disc((0, 20.5, 0), 19.6, 1.3), 'hub')
    add('lid', ell((0, 22.5, 0), (16, 6.5, 12)), 'plate', rings((-20, 0, 0), (20, 0, 0), 6.5, 1.1, 'inlay'))
    add('knob', sph((0, 30.0, 0), 2.8), 'hub')
    add('knobneck', disc((0, 28.0, 0), 3.6, 0.7), 'core')
    both('ear', lambda s: box((s * 17.5, 26.0, 0), (1.5, 4.2, 4.2), 1.0), 'hub')
    both('earhole', lambda s: box((s * 17.5, 26.6, 0), (2.4, 1.6, 1.8), 0.4), 'core')
    # ----- the belly grille with coals behind it (the boon it carries), and a beast-mask boss above it -----
    add('grille', box((0, 13.5, 13.4), (7.5, 2.6, 1.2), 0.8), 'eye')
    for i, cx in enumerate((-5.0, -1.7, 1.7, 5.0)):
        add('bar%d' % i, cap((cx, 10.6, 14.9), (cx, 16.4, 14.6), 0.75), 'core')
    add('mask', ell((0, 19.0, 14.2), (4.4, 2.6, 1.8)), 'hub')
    # ----- eyes on stalks -----
    both('stalk', lambda s: cap((s * 6.0, 22.0, 10.5), (s * 7.5, 29.5, 13.0), 1.1), 'core')
    both('eye', lambda s: sph((s * 7.6, 30.4, 13.3), 2.3), 'eye')
    # ----- six legs: a short upper leg out and up to a gold knee, a long lower leg down to a silver point -----
    for s, tag in ((1, 'L'), (-1, 'R')):
        for i, zz in enumerate((-9.0, 0.0, 9.0)):
            hip = (s * 16.5, 13.0, zz * 0.9); knee = (s * 27.0, 20.5, zz * 1.45); foot = (s * 33.0, 1.6, zz * 1.75)
            add('legup%s%d' % (tag, i), cap(hip, knee, 3.0, 2.5), 'plate', rings(hip, knee, 4.0, 1.0, 'inlay'))
            add('legknee%s%d' % (tag, i), sph(knee, 2.9), 'hub')
            add('leglow%s%d' % (tag, i), cap(knee, (foot[0], 7.0, foot[2]), 2.4, 1.7), 'plate')
            add('legtip%s%d' % (tag, i), cap((foot[0], 7.0, foot[2]), foot, 1.7, 0.6), 'edge')
    # ----- two pincers in front: a ringed arm, a gold elbow, a heavy bronze claw with two silver fingers, held open -----
    for s, tag in ((1, 'L'), (-1, 'R')):
        sh = (s * 12.0, 13.5, 11.5); el = (s * 21.0, 15.5, 19.0); cl = (s * 18.0, 13.5, 27.5)
        add('parm' + tag, cap(sh, el, 3.0, 2.7), 'core', rings(sh, el, 3.6, 1.3, 'plate'))
        add('pelbow' + tag, sph(el, 3.1), 'hub')
        add('pclaw' + tag, ell(cl, (6.0, 5.4, 7.0)), 'plate')
        add('pfingup' + tag, cap((cl[0] - s * 1.0, cl[1] + 3.2, cl[2] + 5.0), (cl[0] - s * 5.0, cl[1] + 2.6, cl[2] + 13.0), 2.3, 0.5), 'edge')
        add('pfinglow' + tag, cap((cl[0] - s * 1.0, cl[1] - 2.6, cl[2] + 5.0), (cl[0] - s * 4.2, cl[1] - 3.2, cl[2] + 11.5), 1.9, 0.5), 'edge')
    return dict(parts=P, eyes=[])

def render(M, yaw_deg):
    N = CONFIG['FRAME']; sc = CONFIG['SCALE']; ph = math.radians(CONFIG['PITCH']); yw = math.radians(yaw_deg)
    parts = M['parts']; c, s = math.cos(yw), math.sin(yw)
    R = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    right = np.array([1.0, 0, 0]); up = np.array([0, math.cos(ph), -math.sin(ph)]); fwd = np.array([0, -math.sin(ph), -math.cos(ph)])
    ii, jj = np.meshgrid(np.arange(N), np.arange(N))
    sx = (ii.ravel() - (N - 1) / 2) / sc; sy = ((N - 1) / 2 - jj.ravel()) / sc + CONFIG['VIEW_Y']
    O = sx[:, None] * right + sy[:, None] * up - 140.0 * fwd
    def dist(Pc):
        Pm = Pc @ R.T
        return np.stack([f(Pm) for _, f, _, _ in parts], 1), Pm
    t = np.zeros(len(O)); live = np.ones(len(O), bool)
    for _ in range(90):
        if not live.any(): break
        D, _ = dist(O[live] + t[live, None] * fwd); d = D.min(1)
        tt = t[live]; done = (d < 0.25) | (tt > 280)
        tt = np.where(done, tt, tt + np.maximum(d * 0.9, 0.2)); t[live] = tt
        idx = np.where(live)[0]; live[idx[done]] = False
    Pc = O + t[:, None] * fwd
    hit = t < 280
    D, Pm = dist(Pc[hit]); pid_h = D.argmin(1); ok = D.min(1) < 0.7
    hidx = np.where(hit)[0]; hit[hidx[~ok]] = False; hidx = hidx[ok]; pid_h = pid_h[ok]; Pm = Pm[ok]; Ph = Pc[hidx]
    e = 0.35; nrm = np.zeros((len(hidx), 3))
    for a in range(3):
        dv = np.zeros(3); dv[a] = e
        nrm[:, a] = dist(Ph + dv)[0].min(1) - dist(Ph - dv)[0].min(1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-6)
    L = np.array(CONFIG['LIGHT']); L = L / np.linalg.norm(L)
    ndl = nrm @ L
    ts = np.full(len(hidx), 1.2); shadow = np.zeros(len(hidx), bool)
    for _ in range(30):
        d = dist(Ph + nrm * 0.6 + ts[:, None] * L)[0].min(1)
        shadow |= (d < 0.15) & (ts < 40); ts += np.maximum(d, 0.4)
    spec = np.clip(nrm @ ((L + np.array([0, 0, 1.0])) / np.linalg.norm(L + np.array([0, 0, 1.0]))), 0, 1) ** 12
    lightv = 0.16 + 0.56 * np.clip(ndl, 0, 1) ** 1.25 + 0.10 * np.clip(nrm[:, 1], 0, 1) + spec * 0.30
    lightv = np.where(ndl < 0, 0.16 + 0.10 * (1 + ndl), lightv)
    lightv = np.where(shadow, lightv * CONFIG['SHADOW'], lightv)
    mats = np.array([p[2] for p in parts], object)[pid_h]
    for k, (_, _, _, pat) in enumerate(parts):
        m = pid_h == k
        if pat is None or not m.any(): continue
        mm = pat(Pm[m]); cur = mats[m]; cur[mm != ''] = mm[mm != '']; mats[m] = cur
    out = dict(hit=np.zeros((N, N), bool), mat=np.full((N, N), '', object), light=np.zeros((N, N)), depth=np.full((N, N), 1e9), pid=np.full((N, N), -1, int))
    yy, xx = hidx // N, hidx % N
    out['hit'][yy, xx] = True; out['mat'][yy, xx] = mats; out['light'][yy, xx] = lightv; out['depth'][yy, xx] = t[hidx]; out['pid'][yy, xx] = pid_h
    out.update(R=R, right=right, up=up, fwd=fwd)
    return out

def compose(M, r, look):
    N = CONFIG['FRAME']; LK = LOOKS[look]
    names = [INK] + [c for rn in RAMPS for c in RAMPS[rn]]
    base = {rn: 1 + i * 9 for i, rn in enumerate(RAMPS)}
    g = np.full((N, N), -1, int); tone = np.zeros((N, N), int)
    yy, xx = np.mgrid[0:N, 0:N]
    jit = ((np.sin(xx * 12.9898 + yy * 78.233) * 43758.5453) % 1.0 - 0.5) * 2 * CONFIG['JITTER']
    lv = np.clip(r['light'] + jit, 0, 1)
    tone = np.clip((lv * 9).astype(int), 0, 8)
    hit = r['hit']; pid = r['pid']; dep = r['depth']
    # bevel: the lit edge of a nearer part against a farther part below or to the right gets one tone more
    for dy, dx in ((1, 0), (0, 1)):
        nb_pid = np.roll(pid, (-dy, -dx), (0, 1)); nb_dep = np.roll(dep, (-dy, -dx), (0, 1)); nb_hit = np.roll(hit, (-dy, -dx), (0, 1))
        m = hit & nb_hit & (nb_pid != pid) & (nb_dep - dep > CONFIG['LINE_STEP'])
        tone[m] = np.minimum(8, tone[m] + 1)
    for y, x in zip(*np.where(hit)): g[y, x] = base[LK[r['mat'][y, x]]] + tone[y, x]
    # inner lines: at a depth step the farther pixel turns ink (big step) or its ramp's darkest tone (small step)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb_pid = np.roll(pid, (-dy, -dx), (0, 1)); nb_dep = np.roll(dep, (-dy, -dx), (0, 1)); nb_hit = np.roll(hit, (-dy, -dx), (0, 1))
        step = dep - nb_dep
        big = hit & nb_hit & (nb_pid != pid) & (step > CONFIG['INK_STEP']); g[big] = 0
        small = hit & nb_hit & (nb_pid != pid) & (step > 0.0) & (step <= CONFIG['INK_STEP']) & (g != 0)
        for y, x in zip(*np.where(small)): g[y, x] = base[LK[r['mat'][y, x]]]
    # eye lights: a bright core and a warm rim, only where the eye part is visible
    if LK['eye'] == 'fire':
        for k, p in enumerate(M['parts']):
            if p[0].startswith('eye'):
                m = pid == k
                g[m] = base[LK['eye']] + 6
                ys, xs = np.where(m)
                if len(ys) and p[0].startswith('eye'): g[int(round(ys.mean())), int(round(xs.mean()))] = base[LK['eye']] + 8
    a = g >= 0; ol = np.zeros_like(a)
    ol[1:] |= a[:-1]; ol[:-1] |= a[1:]; ol[:, 1:] |= a[:, :-1]; ol[:, :-1] |= a[:, 1:]
    g[ol & ~a] = 0
    rows = np.where((g >= 0).any(1))[0]
    g = np.roll(g, CONFIG['GROUND'] - rows.max(), axis=0)
    return g, names

def to_png(g, names):
    rgb = np.array([hx(c) for c in names], np.uint8); out = np.zeros(g.shape + (4,), np.uint8); m = g >= 0
    out[m, :3] = rgb[g[m]]; out[m, 3] = 255; return out

def stats(g):
    a = g >= 0; ys, xs = np.where(a); N = g.shape[0]
    single = sum(1 for y, x in zip(ys, xs) if not any(0 <= y + dy < N and 0 <= x + dx < N and g[y + dy, x + dx] == g[y, x] for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))))
    edge = sum(1 for y, x in zip(ys, xs) if any(not (0 <= y + dy < N and 0 <= x + dx < N) or g[y + dy, x + dx] < 0 for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))))
    ink = sum(1 for y, x in zip(ys, xs) if g[y, x] == 0 and any(not (0 <= y + dy < N and 0 <= x + dx < N) or g[y + dy, x + dx] < 0 for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))))
    return dict(h=int(ys.max() - ys.min() + 1), w=int(xs.max() - xs.min() + 1), low=int(ys.max()), top=int(ys.min()), left=int(xs.min()), right=int(xs.max()),
                colours=len(set(g[a].tolist())), single=100 * single / a.sum(), ink=100 * ink / max(1, edge))



def sheet_checks(name, k, g):
    N = CONFIG['FRAME']; s = stats(g); bad = []
    if s['low'] != CONFIG['GROUND']: bad.append('ground row %d' % s['low'])
    if s['top'] <= 0 or s['left'] <= 0 or s['right'] >= N - 1: bad.append('touches the frame edge')
    if s['ink'] < 94: bad.append('outline %d%%' % s['ink'])
    if not (CONFIG['H_MIN'] <= s['h'] <= CONFIG['H_MAX']): bad.append('height %d outside %d-%d' % (s['h'], CONFIG['H_MIN'], CONFIG['H_MAX']))
    if not (CONFIG['W_MIN'] <= s['w'] <= CONFIG['W_MAX']): bad.append('width %d outside %d-%d' % (s['w'], CONFIG['W_MIN'], CONFIG['W_MAX']))
    if s['single'] > CONFIG['SINGLE_MAX']: bad.append('single pixels %d%%' % s['single'])
    return ('PASS ' if not bad else 'FAIL ') + f"{name} {ORDER[k]}: {s['w']} x {s['h']} px (DG {CONFIG['DG_W']} x {CONFIG['DG_H']}), colours {s['colours']}, single {s['single']:.0f}%, ink edge {s['ink']:.0f}%" + ('' if not bad else '  <- ' + ', '.join(bad)), len(bad)

def main(out, views=None):
    os.makedirs(out, exist_ok=True); N = CONFIG['FRAME']
    views = views or list(range(8)); fails = 0; total = 0; names = None
    M = model(); sheet = np.full((N, N * len(views)), -1, int)
    for i, k in enumerate(views):
        g, names = compose(M, render(M, 45 * k), 'awake'); sheet[:, i * N:(i + 1) * N] = g
        line, nb = sheet_checks('crab', k, g); print(line); fails += 1 if nb else 0; total += 1
    Image.fromarray(to_png(sheet, names)).save(os.path.join(out, f'crab_{len(views)}dir_1x.png'))
    np.save(os.path.join(out, 'crab_grid.npy'), sheet)
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(names))
    print(f"CHECKS {total - fails} of {total} PASS")
    return fails == 0

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else None
    sys.exit(0 if main(sys.argv[1], v) else 1)
