# Qin Chibi Court: the Tiger Demon as a four-legged bronze machine (owner 30 Nov 15:14: his mechanical-tiger picture, his Qin research
# note, larger than the characters, same tone as the rest). cocolito method 2: a 3D model made of simple parts, rendered at sprite size.
# Design rules taken from the research note: segmented bronze castings over a dark lacquer core, stripes as black inlay bands,
# gold hubs at the joints, patina asleep and fresh brass-gold awake, a multiple-bolt crossbow on the back and bronze blades on the flanks
# in place of the picture's guns (gunpowder is later than Qin), eye lights in fire colours, no neon lines.
# Run: python3 tiger_render.py OUTDIR      (needs numpy, Pillow, champ_render.py beside it, the klad CLI for the .klad files)
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champ_render import sph, ell, cap, box, cut

# ===== CONFIG =====
CONFIG = {
    # frame size, pixels (the characters use 64)
    'FRAME': 128,
    # model scale: sprite pixels per model unit
    'SCALE': 1.0,
    # camera pitch down from level, degrees (the cast's "low top-down" view)
    'PITCH': 22,
    # light direction in camera space: x right, y up, z toward the viewer (upper left, front, like the cast)
    'LIGHT': (-0.55, 0.62, 0.56),
    # how far the body is carried above the first leg layout, model units
    'LIFT': 7.0,
    # how much a cast shadow darkens (1 = none)
    'SHADOW': 0.55,
    # strength of the per-pixel tone jitter that gives the painted, broken look (0 = clean bands)
    'JITTER': 0.07,
    # depth step that draws an ink line between two parts, model units; smaller steps get the part's darkest tone
    'INK_STEP': 3.0, 'LINE_STEP': 1.2,
    # row of the lowest pixel in the frame
    'GROUND': 120,
    # tiger stripes: spacing and width along the body, model units
    'STRIPE_GAP': 7.0, 'STRIPE_W': 2.4,
}
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
# Ramps (dark to light), the same families as the cast and the mech sprites: purple-maroon shadows, warm lights.
RAMPS = {
    'bronze':  ['#2f1e2d', '#432a26', '#5e3d27', '#76512c', '#97723d', '#b98c45', '#d6aa55', '#f1c76c', '#fbe3a0'],
    'patina':  ['#1b1f2a', '#24303a', '#2f4f4a', '#3f6658', '#4f7a6c', '#6b9480', '#8fb09a', '#b5cdb4', '#d6e3cb'],
    'lacquer': ['#110d19', '#1b0f20', '#241626', '#2f1e2d', '#36232c', '#432a36', '#4b4561', '#705265', '#81809b'],
    'gold':    ['#563629', '#76512c', '#a98041', '#c19348', '#daa953', '#f1c76c', '#f6dc84', '#fdecae', '#fff6d6'],
    'silver':  ['#3c364f', '#57546d', '#81809b', '#8c97a7', '#aeb2b7', '#cbd2e4', '#dfe5ee', '#eff3f4', '#ffffff'],
    'fire':    ['#7d2025', '#a8321e', '#b8401e', '#c84923', '#e8742a', '#f6aa48', '#f6aa48', '#fde49a', '#fde49a'],
}
INK = '#000105'
ORDER = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
# Looks: which ramp each material uses.
LOOKS = {
    'awake':  {'plate': 'bronze', 'core': 'lacquer', 'inlay': 'lacquer', 'hub': 'gold', 'edge': 'silver', 'eye': 'fire', 'wood': 'lacquer'},
    'asleep': {'plate': 'patina', 'core': 'lacquer', 'inlay': 'lacquer', 'hub': 'patina', 'edge': 'patina', 'eye': 'lacquer', 'wood': 'lacquer'},
}

def stripes(axis='z', off=0.0):
    # black inlay bands across a plate (a tiger's stripes), thinner toward the belly
    def f(P):
        g, w = CONFIG['STRIPE_GAP'], CONFIG['STRIPE_W']
        t = P[:, 2] if axis == 'z' else P[:, 1]
        m = np.full(len(P), '', object)
        on = (np.mod(t + off + 0.25 * np.abs(P[:, 0]), g) < w) & (P[:, 1] > 22 if axis == 'z' else True)
        m[on] = 'inlay'
        return m
    return f
def rings(axis_pt0, axis_pt1, gap, w, mat2):
    # bands around a limb or the neck and tail
    a, b = np.array(axis_pt0, float), np.array(axis_pt1, float)
    def f(P):
        t = ((P - a) @ (b - a)) / np.linalg.norm(b - a)
        m = np.full(len(P), '', object); m[np.mod(t, gap) < w] = mat2
        return m
    return f

def model():
    P = []; LIFT = np.array([0.0, CONFIG['LIFT'], 0.0])
    def add(name, f, mat, pat=None, leg=False):
        # everything but the legs is carried LIFT units higher (long legs under the body, as on the reference machine)
        if not leg:
            f0, p0 = f, pat
            f = lambda Q, f0=f0: f0(Q - LIFT)
            pat = (lambda Q, p0=p0: p0(Q - LIFT)) if p0 is not None else None
        P.append((name, f, mat, pat))
    def both(name, mk, mat, pat=None, leg=False):
        for s, tag in ((1, 'L'), (-1, 'R')): add(name + tag, mk(s), mat, pat, leg)
    # dark core and belly
    add('core', cap((0, 33, -27), (0, 35, 22), 10.5, 11.5), 'core')
    # body plates, overlapping from the chest back
    add('chest', ell((0, 37, 19), (13.0, 13.0, 12.0)), 'plate', stripes('z', 2))
    add('back1', ell((0, 42, 7), (12.4, 7.6, 9.5)), 'plate', stripes('z', 0))
    add('back2', ell((0, 42, -7), (12.0, 7.2, 9.5)), 'plate', stripes('z', 3))
    add('back3', ell((0, 41, -21), (12.6, 8.0, 10.5)), 'plate', stripes('z', 1))
    both('flank', lambda s: ell((s * 9.5, 33, -3), (4.6, 7.5, 14.0)), 'plate', stripes('z', 4))
    # shoulders and haunches with gold hubs
    both('shoulder', lambda s: ell((s * 10.5, 34, 18), (6.6, 11.0, 9.5)), 'plate', stripes('z', 5))
    both('shub', lambda s: sph((s * 17.2, 32.5, 18), 4.6), 'hub')
    both('shubc', lambda s: sph((s * 21.0, 32.5, 18), 2.0), 'core')
    both('haunch', lambda s: ell((s * 9.6, 33, -23), (6.8, 11.5, 11.0)), 'plate', stripes('z', 0))
    both('hhub', lambda s: sph((s * 16.6, 31.5, -23), 4.8), 'hub')
    both('hhubc', lambda s: sph((s * 20.6, 31.5, -23), 2.1), 'core')
    # front legs: upper, knee hub, lower, paw, claws
    both('fup', lambda s: cap((s * 12.0, 36, 18), (s * 12.5, 22, 22), 5.2, 4.2), 'plate', rings((0, 36, 18), (0, 22, 22), 5, 1.3, 'inlay'), leg=True)
    both('fknee', lambda s: sph((s * 12.8, 22, 22), 4.2), 'hub', leg=True)
    both('fkneec', lambda s: sph((s * 16.0, 22, 22), 1.7), 'core', leg=True)
    both('flow', lambda s: cap((s * 12.5, 22, 22), (s * 12.5, 6.5, 18.5), 3.8, 3.3), 'plate', rings((0, 22, 22), (0, 6.5, 18.5), 4.5, 1.1, 'core'), leg=True)
    both('fpaw', lambda s: ell((s * 12.5, 3.0, 21.5), (5.2, 3.1, 6.8)), 'plate', leg=True)
    for c in (-3.0, 0, 3.0):
        both('fclaw%d' % (c * 10), lambda s, c=c: cap((s * 12.5 + c, 2.4, 27.4), (s * 12.5 + c, 0.6, 31.0), 1.2, 0.4), 'edge', leg=True)
    # hind legs: thigh, knee hub, shank back to the hock, cannon bone down, paw, claws
    both('hthigh', lambda s: cap((s * 11.0, 36, -23), (s * 11.5, 24, -15), 5.8, 4.6), 'plate', rings((0, 36, -23), (0, 24, -15), 5, 1.3, 'inlay'), leg=True)
    both('hknee', lambda s: sph((s * 12.0, 24, -15), 4.2), 'hub', leg=True)
    both('hkneec', lambda s: sph((s * 15.2, 24, -15), 1.7), 'core', leg=True)
    both('hshank', lambda s: cap((s * 11.5, 24, -15), (s * 11.5, 12, -28), 3.8, 3.2), 'plate', leg=True)
    both('hhock', lambda s: sph((s * 11.5, 12, -28), 3.4), 'hub', leg=True)
    both('hcannon', lambda s: cap((s * 11.5, 12, -28), (s * 11.5, 5.0, -24.5), 3.1, 3.0), 'plate', rings((0, 12, -28), (0, 5, -24.5), 3, 0.9, 'core'), leg=True)
    both('hpaw', lambda s: ell((s * 11.5, 3.0, -21.5), (5.0, 3.1, 6.6)), 'plate', leg=True)
    for c in (-2.8, 0, 2.8):
        both('hclaw%d' % (c * 10), lambda s, c=c: cap((s * 11.5 + c, 2.4, -16.0), (s * 11.5 + c, 0.6, -12.4), 1.2, 0.4), 'edge', leg=True)
    # neck with collar rings and the throat core (the roar)
    add('neck', cap((0, 38, 26), (0, 42, 37), 9.0, 8.2), 'core', rings((0, 38, 26), (0, 42, 37), 4, 1.6, 'plate'))
    add('throat', sph((0, 31.5, 31), 3.2), 'hub')
    # head: broad skull, cheek ruffs, short muzzle, dropped jaw, nose, round ears, eyes, fangs
    add('skull', ell((0, 45, 43), (11.6, 10.0, 10.6)), 'plate', stripes('y', 1))
    both('ruff', lambda s: ell((s * 11.4, 41.0, 42.0), (3.6, 6.2, 6.8)), 'plate', stripes('y', 3))
    add('muzzle', ell((0, 41.6, 52.6), (5.8, 4.0, 5.0)), 'hub')
    add('jaw', box((0, 35.0, 50.5), (4.6, 1.5, 5.4), 1.2), 'plate')
    add('mouth', box((0, 37.6, 51.0), (4.2, 1.2, 5.0), 0.6), 'eye')
    add('nose', ell((0, 43.6, 57.2), (2.4, 1.6, 1.3)), 'core')
    both('ear', lambda s: ell((s * 8.2, 55.0, 40.5), (3.8, 4.4, 2.2)), 'plate')
    both('earin', lambda s: ell((s * 8.2, 54.8, 42.2), (2.2, 2.8, 1.2)), 'core')
    both('eye', lambda s: ell((s * 6.4, 47.0, 51.2), (2.3, 1.7, 2.3)), 'eye')
    both('brow', lambda s: cap((s * 3.2, 49.6, 52.6), (s * 9.6, 50.2, 48.6), 1.4), 'inlay')
    both('fang', lambda s: cap((s * 3.8, 39.4, 56.0), (s * 3.8, 34.2, 56.6), 1.2, 0.35), 'edge')
    # tail: ringed segments curling up, ending in a bronze blade
    tp = [(0, 38, -33), (0, 40, -42), (0, 45, -49), (0, 52, -53), (0, 59, -52), (0, 64, -47)]
    for i in range(len(tp) - 1):
        add('tail%d' % i, cap(tp[i], tp[i + 1], 2.8 - i * 0.25, 2.6 - i * 0.25), 'plate' if i % 2 == 0 else 'core', rings(tp[i], tp[i + 1], 3.2, 1.0, 'inlay') if i % 2 == 0 else None)
    add('tailblade', cap((0, 64, -47), (0, 72, -38), 1.9, 0.3), 'edge')
    # back: the multiple-bolt crossbow (连弩) on a gold mount, in place of guns
    add('mount', sph((0, 48, 2), 4.4), 'hub')
    add('stock', box((0, 51.4, 3), (2.0, 1.6, 15.5), 0.7), 'wood')
    both('prod', lambda s: cap((s * 1.5, 52.2, 15.5), (s * 19.5, 50.0, 7.5), 1.5, 0.9), 'plate')
    both('prodtip', lambda s: cap((s * 19.5, 50.0, 7.5), (s * 21.5, 51.5, 10.5), 0.9, 0.5), 'hub')
    add('rack', box((0, 54.6, -3), (3.8, 1.5, 6.5), 0.6), 'hub')
    for c in (-2.4, 0, 2.4):
        add('bolt%d' % (c * 10), cap((c, 54.2, 4), (c, 54.2, 21), 0.75, 0.35), 'edge')
    # flanks: a long bronze blade (铍) on each side in a socket, pointing forward
    both('socket', lambda s: box((s * 16.6, 26.5, -2), (1.7, 2.8, 6.5), 0.7), 'plate')
    both('blade', lambda s: cap((s * 16.8, 26.5, 4), (s * 17.2, 26.0, 40), 1.9, 0.3), 'edge')
    eyes = [(-5.0, 46.6, 54.9), (5.0, 46.6, 54.9)]
    return dict(parts=P, eyes=eyes)

def render(M, yaw_deg):
    N = CONFIG['FRAME']; sc = CONFIG['SCALE']; ph = math.radians(CONFIG['PITCH']); yw = math.radians(yaw_deg)
    parts = M['parts']; c, s = math.cos(yw), math.sin(yw)
    R = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    right = np.array([1.0, 0, 0]); up = np.array([0, math.cos(ph), -math.sin(ph)]); fwd = np.array([0, -math.sin(ph), -math.cos(ph)])
    ii, jj = np.meshgrid(np.arange(N), np.arange(N))
    sx = (ii.ravel() - (N - 1) / 2) / sc; sy = ((N - 1) / 2 - jj.ravel()) / sc + 34.0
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
            if p[0].startswith('eye') or p[0] == 'mouth':
                m = pid == k
                g[m] = base['fire'] + (5 if p[0].startswith('eye') else 2)
                ys, xs = np.where(m)
                if len(ys) and p[0].startswith('eye'): g[int(round(ys.mean())), int(round(xs.mean()))] = base['fire'] + 8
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

def main(out, views=None):
    os.makedirs(out, exist_ok=True); M = model(); N = CONFIG['FRAME']
    print('parts', len(M['parts']))
    views = views or list(range(8)); rs = {}
    for k in views: rs[k] = render(M, 45 * k)
    fails = 0
    for look in LOOKS:
        sheet = np.full((N, N * len(views)), -1, int); lines = []
        for i, k in enumerate(views):
            g, names = compose(M, rs[k], look); sheet[:, i * N:(i + 1) * N] = g; s = stats(g)
            bad = []
            if s['low'] != CONFIG['GROUND']: bad.append('ground row')
            if s['top'] <= 0 or s['left'] <= 0 or s['right'] >= N - 1: bad.append('touches the frame edge')
            if s['ink'] < 94: bad.append('outline %d%%' % s['ink'])
            if max(s['h'], s['w']) < 80: bad.append('not larger than a 64 px character')
            lines.append(('PASS ' if not bad else 'FAIL ') + f"{look} {ORDER[k]}: {s['w']} x {s['h']} px, colours {s['colours']}, single {s['single']:.0f}%, ink edge {s['ink']:.0f}%" + ('' if not bad else '  <- ' + ', '.join(bad)))
            fails += len(bad)
        Image.fromarray(to_png(sheet, names)).save(os.path.join(out, f'tiger_{look}_{len(views)}dir_1x.png'))
        np.save(os.path.join(out, f'tiger_{look}_grid.npy'), sheet)
        print('\n'.join(lines))
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(names))
    return fails == 0

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    sys.exit(0 if main(sys.argv[1], v) else 1)
