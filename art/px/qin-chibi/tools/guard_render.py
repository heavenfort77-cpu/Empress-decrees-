# Qin Chibi Court: the 皇家 guard 卒 (foot soldier), a bronze soldier on treads in the court's black and water-blue
# (docs/BURNING-PALACE.md; owner 30 Nov 15:47: same route and skills as the Tiger Demon machine). cocolito method 2: a small 3D parts
# model (signed-distance shapes) sphere-traced at sprite size. The renderer block is copied from tiger_render.py (PX25) unchanged
# except the eye light (any glowing ramp) and the view height (CONFIG VIEW_Y).
# Run: python3 -I guard_render.py OUTDIR [views|all] [nowalk]     (needs numpy, Pillow, champ_render.py beside it)
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champ_render import sph, ell, cap, box, cut

# ===== CONFIG =====
CONFIG = {
    # frame size, pixels (the characters use 64; the spear needs the room above the head)
    'FRAME': 96,
    # model scale: sprite pixels per model unit
    'SCALE': 0.94,
    # camera pitch down from level, degrees (the cast's "low top-down" view)
    'PITCH': 22,
    # height of the view centre above the ground, model units
    'VIEW_Y': 36.0,
    # light direction in camera space: x right, y up, z toward the viewer (upper left, front, like the cast)
    'LIGHT': (-0.55, 0.62, 0.56),
    # how much a cast shadow darkens (1 = none)
    'SHADOW': 0.55,
    # strength of the per-pixel tone jitter that gives the painted, broken look (0 = clean bands)
    'JITTER': 0.07,
    # depth step that draws an ink line between two parts, model units; smaller steps get the part's darkest tone
    'INK_STEP': 3.0, 'LINE_STEP': 1.2,
    # row of the lowest pixel in the frame
    'GROUND': 90,
    # DG's measured sprite height, pixels (pixellab/characters/Idle south.png); the soldier's body without the spear must be near it
    'DG_H': 63, 'BODY_H_MIN': 54, 'BODY_H_MAX': 68,
    # tread links: spacing and width along the tread, model units
    'LINK_GAP': 6.0, 'LINK_W': 2.0,
    # move loop: frames, tread link travel per frame (pixels), body rumble (pixels), spear tip sway (pixels)
    'MOVE_FRAMES': 6, 'LINK_STEP': 2.0, 'RUMBLE': 0.6, 'SPEAR_SWAY': 1.0,
    # milliseconds per frame of the move loop: a GUESS (DG's run uses 66 ms; no tread-vehicle timing reference yet)
    'MOVE_MS': 66,
    # lamellar armour: plate row height and plate width, model units
    'ROW': 5.0, 'COL': 4.2, 'CORD_W': 0.7,
    # largest share of pixels with no same-colour neighbour (the tiger machine's sheets measure 26-30 %, out/px25/check.txt)
    'SINGLE_MAX': 32,
}
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
# Ramps (dark to light). bronze, lacquer, gold, silver, patina, fire: the tiger machine's, unchanged.
# water: new for the court's water-blue, built around the apex effect colour #2ea8e8 (docs/VFX.md) with the cast's blue-violet shadows.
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
# Looks: which ramp each material uses.
LOOKS = {
    'zu': {'plate': 'bronze', 'core': 'lacquer', 'inlay': 'lacquer', 'hub': 'gold', 'edge': 'silver', 'eye': 'water', 'wood': 'lacquer',
           'armor': 'lacquer', 'cord': 'water', 'water': 'water'},
}

def rings(axis_pt0, axis_pt1, gap, w, mat2):
    # bands around a limb, or links along a tread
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
def links(z0):
    # tread links: bands along the top of the tread that carry on down its front face and up its back face
    def f(P):
        z, y = P[:, 2], P[:, 1]
        t = z - np.sign(z) * (y - 8.6) * (np.abs(z) > 9.5) - z0
        m = np.full(len(P), '', object); m[np.mod(t, CONFIG['LINK_GAP']) < CONFIG['LINK_W']] = 'core'
        return m
    return f
def lamellar(y0):
    # rows of small plates: a water-blue cord line along each row, dark seams between plates, every second row shifted half a plate
    def f(P):
        row, col = CONFIG['ROW'], CONFIG['COL']
        k = np.floor((P[:, 1] - y0) / row)
        m = np.full(len(P), '', object)
        m[np.mod(P[:, 0] + (k % 2) * col / 2, col) < 0.8] = 'inlay'
        m[np.mod(P[:, 1] - y0, row) < CONFIG['CORD_W']] = 'cord'
        return m
    return f

def model(pose='stand', phase=None):
    # phase = None: standing; phase 0..1: that point of the move loop (treads roll, the body rumbles, the spear sways)
    P = []
    fr = 0.0 if phase is None else phase * CONFIG['MOVE_FRAMES']
    bob = 0.0 if phase is None else CONFIG['RUMBLE'] * math.sin(2 * math.pi * phase)
    sway = 0.0 if phase is None else CONFIG['SPEAR_SWAY'] * math.sin(2 * math.pi * phase - 1.2)
    L = np.array([0.0, bob, 0.0])
    def add(name, f, mat, pat=None, base=False):
        # everything above the tread base rides the rumble
        if not base:
            f0, p0 = f, pat
            f = lambda Q, f0=f0: f0(Q - L)
            pat = (lambda Q, p0=p0: p0(Q - L)) if p0 is not None else None
        P.append((name, f, mat, pat))
    def both(name, mk, mat, pat=None, base=False):
        for s, tag in ((1, 'L'), (-1, 'R')): add(name + tag, mk(s), mat, pat, base)
    # ----- tread base: two bronze-linked treads, three gold-hubbed wheels a side, a lacquer chassis, a bronze front apron -----
    # the links seen from above ride forward over the wheels: the band pattern moves toward the front by LINK_STEP per frame
    z0 = -200.0 + CONFIG['LINK_STEP'] * fr
    both('tread', lambda s: box((s * 10.5, 5.2, 0), (3.4, 3.4, 11.0), 1.8), 'plate', links(z0), base=True)
    for z in (-8.5, 0, 8.5):
        both('wheel%d' % z, lambda s, z=z: sph((s * 14.6, 5.2, z), 2.7), 'hub', base=True)
        both('axle%d' % z, lambda s, z=z: sph((s * 16.6, 5.2, z), 1.1), 'core', base=True)
    add('chassis', box((0, 7.0, 0), (6.5, 3.5, 9.5), 1.0), 'core', base=True)
    add('apron', box((0, 8.0, 10.6), (5.6, 2.6, 0.9), 0.6), 'plate', rings((-20, 0, 0), (20, 0, 0), 3.2, 0.8, 'inlay'), base=True)
    # ----- waist: a bronze turntable with a gold band -----
    add('waist', cap((0, 11.5, 0), (0, 15.0, 0), 7.2, 6.4), 'plate')
    add('waistband', disc((0, 13.4, 0), 7.6, 0.7), 'hub')
    # ----- armour: black lacquer lamellar with water-blue cords: a short skirt, the cuirass, shoulder guards -----
    add('skirt', cap((0, 16.0, 0), (0, 21.0, 0), 9.6, 8.6), 'armor', lamellar(14.0))
    add('hem', disc((0, 15.6, 0), 10.2, 0.7), 'plate')
    add('cuirass', ell((0, 28.5, 0), (9.8, 11.5, 7.6)), 'armor', lamellar(14.0))
    add('belt', disc((0, 22.0, 0), 9.9, 1.1), 'water')
    add('buckle', sph((0, 22.0, 9.6), 1.9), 'hub')
    add('boss', sph((0, 31.0, 7.2), 2.2), 'hub')
    both('pauldron', lambda s: ell((s * 12.2, 34.2, 0), (4.8, 4.0, 5.8)), 'armor', lamellar(14.0))
    both('shub', lambda s: sph((s * 16.0, 33.6, 0), 2.1), 'hub')
    # ----- arms: bronze with gold elbow hubs and black bracers; the right hand holds the spear upright, the left is a fist at the belt -----
    R = -1; Lf = 1
    hand_r = (R * 16.5, 21.0, 7.5); elbow_r = (R * 17.4, 25.0, 1.0)
    add('uparmR', cap((R * 13.6, 32.0, 0), elbow_r, 3.0, 2.6), 'plate')
    add('elbowR', sph(elbow_r, 2.6), 'hub')
    add('forearmR', cap(elbow_r, hand_r, 2.7, 2.4), 'armor', rings(elbow_r, hand_r, 2.6, 0.8, 'cord'))
    add('handR', sph(hand_r, 2.8), 'plate')
    hand_l = (Lf * 14.5, 20.0, 6.5); elbow_l = (Lf * 17.4, 24.5, 0.5)
    add('uparmL', cap((Lf * 13.6, 32.0, 0), elbow_l, 3.0, 2.6), 'plate')
    add('elbowL', sph(elbow_l, 2.6), 'hub')
    add('forearmL', cap(elbow_l, hand_l, 2.7, 2.4), 'armor', rings(elbow_l, hand_l, 2.6, 0.8, 'cord'))
    add('handL', sph(hand_l, 2.8), 'plate')
    # ----- spear (矛): a lacquer shaft with gold bands, a water-blue tassel, a long bronze-age blade in silver edge tones -----
    butt = (R * 16.5, 3.0, 6.5); neck = (R * 16.5 + sway * 0.6, 66.0, 9.0); tip = (R * 16.5 + sway, 79.0, 9.6)
    add('spearshaft', cap(butt, neck, 0.95), 'wood', rings(butt, neck, 9.0, 1.2, 'hub'))
    add('speartassel', ell((neck[0], 63.5, 9.0), (2.4, 2.6, 2.4)), 'water')
    add('spearblade', cap(neck, tip, 2.1, 0.3), 'edge')
    # ----- neck scarf in water-blue -----
    add('scarf', ell((0, 39.6, 0.4), (6.8, 3.0, 6.2)), 'water')
    both('scarfend', lambda s: cap((s * 2.2, 38.5, 5.6), (s * 3.2, 34.0, 7.6), 1.5, 1.0), 'water')
    # ----- head: a big round bronze face (chibi, like the cast), a black lacquer hair cap, the Qin soldier's side top-knot with a blue tie,
    # eye lights in the court's water-blue, a plain mouth slit and a nose bump -----
    add('face', ell((0, 48.6, 1.2), (9.4, 8.8, 8.8)), 'plate')
    add('hair', ell((0, 53.4, -2.6), (9.9, 6.4, 8.4)), 'armor')
    add('nape', ell((0, 47.5, -6.6), (7.6, 6.0, 3.6)), 'armor')
    add('braid', cap((0, 52.0, -10.6), (0, 44.5, -9.6), 1.5, 1.1), 'inlay')
    add('knot', sph((3.6, 62.0, -2.0), 3.3), 'armor')
    add('knottie', cap((3.4, 58.6, -2.0), (3.5, 59.4, -2.0), 2.7), 'water')
    both('ear', lambda s: sph((s * 9.4, 48.0, 0.5), 1.7), 'plate')
    both('socket', lambda s: ell((s * 3.7, 48.6, 8.7), (2.2, 1.8, 1.4)), 'inlay')
    both('eye', lambda s: ell((s * 3.7, 48.5, 9.3), (1.6, 1.3, 1.1)), 'eye')
    both('brow', lambda s: cap((s * 1.8, 51.0, 9.2), (s * 5.8, 51.6, 7.8), 0.8), 'inlay')
    add('nose', sph((0, 46.4, 9.9), 1.1), 'plate')
    add('mouth', box((0, 43.6, 8.9), (2.2, 0.35, 0.8), 0.3), 'inlay')
    add('chinseam', cap((-5.5, 42.4, 6.0), (5.5, 42.4, 6.0), 0.6), 'inlay')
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
    if LK['eye'] in ('fire', 'water'):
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


def body_height(M, r, g_low):
    # sprite rows covered by everything but the spear (the outline adds one row above)
    keep = [k for k, p in enumerate(M['parts']) if not p[0].startswith('spear')]
    ys = np.where(np.isin(r['pid'], keep).any(1))[0]
    return int(ys.max() - ys.min() + 2)

def sheet_checks(name, k, g, M, r):
    N = CONFIG['FRAME']; s = stats(g); bad = []
    if s['low'] != CONFIG['GROUND']: bad.append('ground row %d' % s['low'])
    if s['top'] <= 0 or s['left'] <= 0 or s['right'] >= N - 1: bad.append('touches the frame edge')
    if s['ink'] < 94: bad.append('outline %d%%' % s['ink'])
    bh = body_height(M, r, s['low'])
    if not (CONFIG['BODY_H_MIN'] <= bh <= CONFIG['BODY_H_MAX']): bad.append('body height %d outside %d-%d' % (bh, CONFIG['BODY_H_MIN'], CONFIG['BODY_H_MAX']))
    if s['single'] > CONFIG['SINGLE_MAX']: bad.append('single pixels %d%%' % s['single'])
    return ('PASS ' if not bad else 'FAIL ') + f"{name} {ORDER[k]}: {s['w']} x {s['h']} px with the spear, body {bh} px (DG {CONFIG['DG_H']}), colours {s['colours']}, single {s['single']:.0f}%, ink edge {s['ink']:.0f}%" + ('' if not bad else '  <- ' + ', '.join(bad)), len(bad)

def main(out, views=None, walk=True):
    os.makedirs(out, exist_ok=True); N = CONFIG['FRAME']
    views = views or list(range(8)); fails = 0; total = 0; names = None
    M = model(); sheet = np.full((N, N * len(views)), -1, int)
    for i, k in enumerate(views):
        r = render(M, 45 * k); g, names = compose(M, r, 'zu'); sheet[:, i * N:(i + 1) * N] = g
        line, nb = sheet_checks('zu', k, g, M, r); print(line); fails += 1 if nb else 0; total += 1
    Image.fromarray(to_png(sheet, names)).save(os.path.join(out, f'guard_zu_{len(views)}dir_1x.png'))
    np.save(os.path.join(out, 'guard_zu_grid.npy'), sheet)
    if walk:
        # move loop: rows = directions, columns = frames. Checks per frame: the usual ones; then the loop rule from the grids themselves.
        F = CONFIG['MOVE_FRAMES']; sheet = np.full((N * len(views), N * F), -1, int); wf = 0
        for f in range(F):
            M = model(phase=f / F)
            for i, k in enumerate(views):
                r = render(M, 45 * k); g, names = compose(M, r, 'zu'); sheet[i * N:(i + 1) * N, f * N:(f + 1) * N] = g
                line, nb = sheet_checks('move f%d' % f, k, g, M, r)
                if nb: print(line); wf += 1
        print(('PASS ' if not wf else 'FAIL ') + f"move: {F} frames x {len(views)} directions, {F * len(views) - wf} of {F * len(views)} frames pass")
        fails += 1 if wf else 0; total += 1
        # the treads must change between neighbouring frames in every direction (they roll), and the frames must not all be equal
        still = sum(1 for i in range(len(views)) for f in range(F) if np.array_equal(sheet[i * N:(i + 1) * N, f * N:(f + 1) * N], sheet[i * N:(i + 1) * N, ((f + 1) % F) * N:((f + 1) % F + 1) * N]))
        print(('PASS ' if not still else 'FAIL ') + f"move: neighbouring frames differ in {F * len(views) - still} of {F * len(views)} pairs")
        fails += 1 if still else 0; total += 1
        per = CONFIG['LINK_GAP'] / CONFIG['LINK_STEP']; ok = abs(F / per - round(F / per)) < 1e-9 and CONFIG['LINK_STEP'] < CONFIG['LINK_GAP'] / 2
        print(('PASS ' if ok else 'FAIL ') + f"move: links travel {CONFIG['LINK_STEP']:.1f} px per frame, link spacing {CONFIG['LINK_GAP']:.0f} px, {F} frames = {F / per:.0f} whole link periods (loops cleanly; step under half the spacing, so it reads forward); {CONFIG['MOVE_MS']} ms per frame is a GUESS")
        fails += 0 if ok else 1; total += 1
        Image.fromarray(to_png(sheet, names)).save(os.path.join(out, f'guard_zu_move_{len(views)}dir_{F}f_1x.png'))
        np.save(os.path.join(out, 'guard_zu_move_grid.npy'), sheet)
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(names))
    print(f"CHECKS {total - fails} of {total} PASS")
    return fails == 0

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else None
    sys.exit(0 if main(sys.argv[1], v, walk='nowalk' not in sys.argv) else 1)
