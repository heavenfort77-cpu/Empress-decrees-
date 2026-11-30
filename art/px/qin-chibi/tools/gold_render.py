# Qin Chibi Court: one of the 十二金人 (the twelve gold men), a bronze colossus about 5 m tall: the bell-stand bearer
# (docs/BURNING-PALACE.md; owner 30 Nov 15:47: same route and skills as the Tiger Demon machine; his references for the build:
# the rhino battle mech, pixellab/export2 Idle_3, and the 48 px mech, pixellab/export3: huge shoulders, a head sunk between them,
# thick forearms, short thick legs, big feet). Own design in Qin bronze: a crowned, bearded head, a mirror boss on the chest,
# plate skirts, a great bell (钟) in the left fist and the bell's striking beam (撞木) in the right.
# cocolito method 2: a parts model of signed-distance shapes sphere-traced at sprite size; renderer block copied from guard_render.py.
# Run: python3 -I gold_render.py OUTDIR [views|all]     (needs numpy, Pillow, champ_render.py beside it)
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champ_render import sph, ell, cap, box, cut

# ===== CONFIG =====
CONFIG = {
    # frame size, pixels (the characters use 64, the tiger machine 128)
    'FRAME': 224,
    # model scale: sprite pixels per model unit
    'SCALE': 0.84,
    # camera pitch down from level, degrees (the cast's "low top-down" view)
    'PITCH': 22,
    # height of the view centre above the ground, model units
    'VIEW_Y': 96.0,
    # light direction in camera space: x right, y up, z toward the viewer (upper left, front, like the cast)
    'LIGHT': (-0.55, 0.62, 0.56),
    # how much a cast shadow darkens (1 = none)
    'SHADOW': 0.55,
    # strength of the per-pixel tone jitter that gives the painted, broken look (0 = clean bands)
    'JITTER': 0.07,
    # depth step that draws an ink line between two parts, model units; smaller steps get the part's darkest tone
    'INK_STEP': 3.0, 'LINE_STEP': 1.2,
    # row of the lowest pixel in the frame
    'GROUND': 216,
    # size: DG's sprite is 63 px for about 1.7 m, so about 37 px per metre of height; the giant is about 5 m (owner 25 Nov) = 185 px
    'DG_H': 63, 'H_MIN': 172, 'H_MAX': 198,
    # armour plate grid on the big castings: plate width and height, model units
    'PLATE_W': 13.0, 'PLATE_H': 11.0,
    # the head is drawn this much larger than the reference mechs' sunk head, about the neck (chibi, and so the face reads at play size)
    'HEAD_K': 1.3,
    # largest share of pixels with no same-colour neighbour (the tiger machine's sheets measure 26-30 %, out/px25/check.txt)
    'SINGLE_MAX': 32,
}
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
# Ramps (dark to light): the tiger machine's, unchanged.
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
# Looks: which ramp each material uses. awake = fresh brass-gold with fire in the eyes; asleep = the statue under patina, eyes dark.
LOOKS = {
    'awake':  {'plate': 'bronze', 'core': 'lacquer', 'inlay': 'lacquer', 'hub': 'gold', 'edge': 'silver', 'eye': 'fire', 'wood': 'lacquer'},
    'asleep': {'plate': 'patina', 'core': 'lacquer', 'inlay': 'lacquer', 'hub': 'patina', 'edge': 'patina', 'eye': 'lacquer', 'wood': 'lacquer'},
}

def rings(axis_pt0, axis_pt1, gap, w, mat2):
    # bands around a limb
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
def plates(y0=0.0, mat2='inlay'):
    # a casting made of big plates: dark seams in a brick grid (every second row shifted half a plate), measured round the body
    def f(P):
        w, h = CONFIG['PLATE_W'], CONFIG['PLATE_H']
        k = np.floor((P[:, 1] - y0) / h)
        around = np.degrees(np.arctan2(P[:, 0], P[:, 2])) * 0.55
        m = np.full(len(P), '', object)
        m[np.mod(around + (k % 2) * w / 2, w) < 1.3] = mat2
        m[np.mod(P[:, 1] - y0, h) < 1.3] = mat2
        return m
    return f
def bosses(c, n, r, ring_r):
    # the rows of studs (枚) on a bell: small gold knobs round it
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        out.append(sph((c[0] + ring_r * math.sin(a), c[1], c[2] + ring_r * 0.72 * math.cos(a)), r))
    return out

def model(pose='stand', phase=None):
    P = []
    def add(name, f, mat, pat=None): P.append((name, f, mat, pat))
    def both(name, mk, mat, pat=None):
        for s, tag in ((1, 'L'), (-1, 'R')): add(name + tag, mk(s), mat, pat)
    # ----- feet and legs: big boots with gold toe caps, ringed shins with a front greave, gold knee bosses, heavy thighs -----
    both('boot', lambda s: box((s * 27, 7.5, 6), (13.5, 5.5, 21), 4.0), 'plate')
    both('toecap', lambda s: ell((s * 27, 8.5, 25), (12.5, 7.0, 7.5)), 'hub')
    both('heel', lambda s: box((s * 27, 6.0, -15), (11.5, 4.5, 4.0), 2.0), 'core')
    both('ankle', lambda s: disc((s * 26.5, 17.0, 1), 15.5, 2.0), 'hub')
    both('shin', lambda s: cap((s * 26.5, 20, 1), (s * 24.5, 50, 0), 14.0, 13.0), 'plate', rings((0, 20, 0), (0, 50, 0), 7.5, 1.3, 'inlay'))
    both('greave', lambda s: box((s * 25.5, 36, 13.0), (7.0, 13.0, 2.2), 1.6), 'plate')
    both('greaveridge', lambda s: cap((s * 25.5, 24, 15.6), (s * 25.5, 48, 15.2), 1.6), 'hub')
    both('knee', lambda s: sph((s * 24.5, 56, 5), 12.5), 'plate')
    both('kneeboss', lambda s: sph((s * 24.5, 56.5, 15.5), 5.2), 'hub')
    both('kneepin', lambda s: sph((s * 24.5, 56.5, 20.0), 2.0), 'core')
    both('thigh', lambda s: cap((s * 23.5, 62, 0), (s * 20, 88, 0), 14.5, 16.5), 'core', rings((0, 62, 0), (0, 88, 0), 9.0, 1.7, 'plate'))
    # ----- hips: a lacquer core, a wide gold belt with a beast-mask buckle, plate skirts front, back and sides -----
    add('hips', ell((0, 93, 0), (31, 13, 21)), 'core')
    add('belt', disc((0, 103, 0), 32.5, 4.0), 'hub')
    add('beltline', disc((0, 103, 0), 32.9, 0.9), 'inlay')
    add('buckle', ell((0, 103, 31.5), (8.5, 6.5, 3.5)), 'plate')
    both('buckleeye', lambda s: sph((s * 3.4, 104.5, 34.6), 1.5), 'eye')
    add('skirtfront', box((0, 84, 22.5), (12.5, 15, 2.6), 2.0), 'plate', plates(69.0))
    add('skirtfronttip', ell((0, 68.5, 23.0), (9.0, 5.0, 3.2)), 'hub')
    add('skirtback', box((0, 84, -22.5), (14.0, 15, 2.6), 2.0), 'plate', plates(69.0))
    both('skirtside', lambda s: box((s * 33.5, 86, 0), (2.8, 13, 13.0), 2.0), 'plate', plates(69.0))
    # ----- torso: a ringed lacquer waist, a great breastplate of big plates, a round gold mirror boss, a gold collar -----
    add('waist', cap((0, 106, 0), (0, 116, 0), 25.5, 27.0), 'core', rings((0, 106, 0), (0, 116, 0), 5.0, 1.8, 'plate'))
    add('chest', ell((0, 133, 0), (39, 26, 26)), 'plate', plates(107.0))
    add('chestrim', disc((0, 117.5, 0), 33.5, 1.8), 'hub')
    add('mirror', ell((0, 134, 24.0), (10.5, 10.5, 4.0)), 'hub')
    add('mirrorring', ell((0, 134, 23.2), (12.6, 12.6, 3.2)), 'inlay')
    add('mirrorpin', sph((0, 134, 28.4), 2.6), 'eye')
    add('backplate', ell((0, 136, -19), (22, 17, 8.5)), 'plate', rings((0, 119, 0), (0, 153, 0), 6.0, 1.3, 'inlay'))
    add('backring', ell((0, 138, -27.0), (5.5, 5.5, 2.5)), 'hub')
    add('collar', disc((0, 157.5, 1), 20.5, 4.5), 'hub')
    add('collarline', disc((0, 157.5, 1), 20.9, 0.9), 'inlay')
    # ----- shoulders: huge layered guards with gold rims and hubs (the reference mechs' silhouette) -----
    both('pauldron', lambda s: ell((s * 49, 150, 0), (21, 16.5, 21)), 'plate', rings((0, 135, 0), (0, 167, 0), 7.5, 1.4, 'inlay'))
    both('pauldronrim', lambda s: ell((s * 51, 138.5, 0), (20.5, 4.0, 20.5)), 'hub')
    both('pauldroncrest', lambda s: cap((s * 43, 164.5, -8), (s * 55, 164.5, 8), 3.2, 2.2), 'hub')
    both('shub', lambda s: sph((s * 67.5, 148, 0), 6.0), 'hub')
    both('shubpin', lambda s: sph((s * 72.5, 148, 0), 2.4), 'core')
    # ----- arms: ringed lacquer upper arms, gold elbows, thick bronze vambraces, big fists with knuckle bars -----
    hands = {}
    for s, tag in ((1, 'L'), (-1, 'R')):
        sh = (s * 53, 136, 0); el = (s * 60, 108, 3); fist = (s * 58, 76, 15)
        hands[tag] = fist
        add('uparm' + tag, cap(sh, el, 11.5, 10.5), 'core', rings(sh, el, 9.0, 1.7, 'plate'))
        add('elbow' + tag, sph(el, 11.0), 'hub')
        add('elbowpin' + tag, sph((el[0] + s * 9.5, el[1], el[2]), 2.6), 'core')
        add('vambrace' + tag, cap(el, (s * 58.5, 84, 12), 12.5, 15.0), 'plate', rings(el, (s * 58.5, 84, 12), 8.0, 1.4, 'inlay'))
        add('cuff' + tag, ell((s * 58.5, 86.5, 11.5), (16.0, 3.4, 16.0)), 'hub')
        add('fist' + tag, ell(fist, (12.5, 11.5, 12.5)), 'plate')
        for i, dz in enumerate((-6.0, -2.0, 2.0, 6.0)):
            add('knuckle%s%d' % (tag, i), sph((fist[0] + dz * 0.9 * (1 if s > 0 else 1), fist[1] - 3.0, fist[2] + 11.0 - abs(dz) * 0.25), 2.6), 'hub')
    # ----- left fist: the great bell (钟) on its loop: a flattened gold bell, dark mouth, rows of studs, a ringed waist -----
    bl = hands['L']; bc = (bl[0] + 2, 40, bl[2] + 2)
    add('bellloop', cap((bl[0], bl[1] - 9, bl[2]), (bc[0], bc[1] + 23, bc[2]), 2.4), 'core')
    add('bellcrown', ell((bc[0], bc[1] + 21, bc[2]), (6.5, 3.5, 5.0)), 'hub')
    add('bell', ell((bc[0], bc[1] + 2, bc[2]), (16.5, 21.0, 12.0)), 'hub', rings((0, bc[1] - 19, 0), (0, bc[1] + 23, 0), 10.5, 1.5, 'inlay'))
    add('bellmouth', ell((bc[0], bc[1] - 17.5, bc[2]), (15.5, 4.5, 11.0)), 'core')
    add('belllip', disc((bc[0], bc[1] - 13.0, bc[2]), 16.8, 1.6), 'plate')
    for j, yy in enumerate((bc[1] + 9.0, bc[1] - 1.5)):
        for i, f in enumerate(bosses((bc[0], yy, bc[2]), 10, 1.9, 16.0 if j else 14.6)): add('bellstud%d_%d' % (j, i), f, 'plate')
    # ----- right fist: the bell's striking beam (撞木), a great lacquered timber with gold caps and bands, held upright -----
    br = hands['R']; b0 = (br[0] - 1, 4.5, br[2] + 3); b1 = (br[0] - 1, 158, br[2] + 5)
    add('beam', cap(b0, b1, 5.6), 'wood', rings(b0, b1, 21.0, 3.2, 'hub'))
    add('beamhead', ell((b1[0], b1[1] + 3, b1[2]), (8.2, 7.5, 8.2)), 'hub')
    add('beamheadring', disc((b1[0], b1[1] - 3.5, b1[2]), 8.4, 1.3), 'inlay')
    add('beamfoot', ell((b0[0], b0[1] + 2.5, b0[2]), (7.6, 5.5, 7.6)), 'plate')
    # ----- head, sunk between the shoulders: a broad bronze face, heavy brows, fire-lit eyes, a square lacquer beard in ringed rows,
    # a moustache, ears with long lobes, and the flat-board crown (冕) with a gold rim on a gold cap -----
    add('head', ell((0, 173, 3), (15.5, 16.5, 15.0)), 'plate')
    add('jaw', ell((0, 165.5, 6), (13.0, 9.5, 12.5)), 'plate')
    both('ear', lambda s: ell((s * 15.6, 171, 2), (2.6, 6.0, 3.6)), 'plate')
    both('lobe', lambda s: sph((s * 15.8, 164.0, 2.5), 2.3), 'hub')
    both('socket', lambda s: ell((s * 6.2, 174.5, 15.6), (4.4, 3.1, 2.6)), 'inlay')
    both('eye', lambda s: ell((s * 6.2, 174.2, 16.9), (3.0, 2.1, 1.8)), 'eye')
    both('brow', lambda s: cap((s * 2.2, 179.2, 16.6), (s * 11.8, 180.6, 12.4), 1.9), 'hub')
    add('nose', cap((0, 177.5, 17.0), (0, 169.5, 19.6), 1.8, 2.9), 'plate')
    both('moustache', lambda s: cap((s * 1.2, 167.0, 18.2), (s * 9.5, 164.2, 14.8), 1.8, 1.0), 'core')
    add('mouth', box((0, 164.6, 17.2), (3.6, 0.6, 1.2), 0.4), 'inlay')
    add('beard', box((0, 154.5, 16.0), (7.2, 8.0, 3.4), 2.2), 'core', rings((0, 144, 0), (0, 166, 0), 4.2, 1.3, 'plate'))
    add('cap', cap((0, 187, 1), (0, 191.5, 1), 10.5, 9.0), 'hub')
    add('capline', disc((0, 188.0, 1), 11.1, 0.9), 'inlay')
    add('crownboard', box((0, 195.8, 2), (12.0, 1.2, 19.0), 0.9), 'core')
    add('crownrim', box((0, 195.8, 21.4), (12.0, 1.6, 0.9), 0.6), 'hub')
    add('crownrimback', box((0, 195.8, -17.4), (12.0, 1.6, 0.9), 0.6), 'hub')
    for i, cx in enumerate((-9.0, -4.5, 0.0, 4.5, 9.0)):
        add('crownbead%d' % i, cap((cx, 194.0, 22.2), (cx, 190.6, 22.4), 0.95), 'hub' if i % 2 == 0 else 'edge')
    add('hairpin', cap((-16.5, 189.4, 1), (16.5, 189.4, 1), 1.1), 'edge')
    # the head group, enlarged about the neck
    k = CONFIG['HEAD_K']; c = np.array([0.0, 160.0, 2.0])
    HEAD = ('head', 'jaw', 'ear', 'lobe', 'socket', 'eye', 'brow', 'nose', 'moustache', 'mouth', 'beard', 'cap', 'capline', 'crown', 'hairpin')
    for i, (name, f, mat, pat) in enumerate(P):
        if name.startswith(HEAD) and not name.startswith('capline_'):
            f2 = lambda Q, f=f: f((Q - c) / k + c) * k
            p2 = (lambda Q, pat=pat: pat((Q - c) / k + c)) if pat is not None else None
            P[i] = (name, f2, mat, p2)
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
            if p[0].startswith('eye') or p[0] in ('mirrorpin', 'buckleeyeL', 'buckleeyeR'):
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
    if s['single'] > CONFIG['SINGLE_MAX']: bad.append('single pixels %d%%' % s['single'])
    return ('PASS ' if not bad else 'FAIL ') + f"{name} {ORDER[k]}: {s['w']} x {s['h']} px ({s['h'] / CONFIG['DG_H']:.2f} x DG's {CONFIG['DG_H']}), colours {s['colours']}, single {s['single']:.0f}%, ink edge {s['ink']:.0f}%" + ('' if not bad else '  <- ' + ', '.join(bad)), len(bad)

def main(out, views=None):
    os.makedirs(out, exist_ok=True); N = CONFIG['FRAME']
    views = views or list(range(8)); fails = 0; total = 0; names = None
    M = model(); rs = {k: render(M, 45 * k) for k in views}
    for look in ('awake', 'asleep'):
        sheet = np.full((N, N * len(views)), -1, int)
        for i, k in enumerate(views):
            g, names = compose(M, rs[k], look); sheet[:, i * N:(i + 1) * N] = g
            line, nb = sheet_checks(look, k, g); print(line); fails += 1 if nb else 0; total += 1
        Image.fromarray(to_png(sheet, names)).save(os.path.join(out, f'goldman_{look}_{len(views)}dir_1x.png'))
        np.save(os.path.join(out, f'goldman_{look}_grid.npy'), sheet)
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(names))
    print(f"CHECKS {total - fails} of {total} PASS")
    return fails == 0

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else None
    sys.exit(0 if main(sys.argv[1], v) else 1)
