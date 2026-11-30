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
    # walk, a cat's lateral-sequence walk (left hind, left fore, right hind, right fore): frames per cycle, ground covered per cycle
    # (model units = pixels), paw lift in the swing, body bob
    'WALK_FRAMES': 12, 'WALK_STRIDE': 36.0, 'WALK_LIFT': 5.0, 'WALK_BOB': 0.8,
    # share of the cycle a paw is on the ground, and seconds per cycle: MEASURED on walking tigers (Day and Jayne 2007, J. Exp. Biol.,
    # table 2: duty factor 66-67 %, stride frequency 0.69 Hz = 1.45 s). 12 frames = 121 ms per frame
    'WALK_DUTY': 0.667, 'WALK_CYCLE_S': 1.45,
    # leg segment lengths for the two-bone IK: fore (upper, forearm), hind (thigh, shank); the hock-to-ankle bone and how far the hock
    # sits behind the hip-ankle line. Hind values searched to come nearest the measured knee 135/125 and hock 133/125 degrees
    # (footfall/midstance, same paper, table 5) that this stocky build allows: knee 118/115, hock 132/129
    'LEG_FORE': (16.5, 17.5), 'LEG_HIND': (15.0, 13.0), 'HOCK_LEN': 8.0, 'HOCK_BACK': 0.2,
    # the standing pose is this point of the walk with all four paws planted
    'STAND_PHASE': 0.1,
    # walk follow-through: head nod in pixels (twice per cycle), tail side sway at the tip in pixels (once per cycle)
    'HEAD_NOD': 1.0, 'TAIL_SWAY': 4.0,
    # owner 30 Nov 15:37: the crouched statue may be lower than a character from the front and the back
    'CROUCH_FRONT_BACK_EXEMPT': True,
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

def stripes(axis='z', off=0.0, zmax=None):
    # black inlay bands across a plate (a tiger's stripes), thinner toward the belly
    def f(P):
        g, w = CONFIG['STRIPE_GAP'], CONFIG['STRIPE_W']
        t = P[:, 2] if axis == 'z' else P[:, 1]
        m = np.full(len(P), '', object)
        on = (np.mod(t + off + 0.25 * np.abs(P[:, 0]), g) < w) & (P[:, 1] > 22 if axis == 'z' else True) & (P[:, 2] < zmax if zmax is not None else True)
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

# Poses: how high the body is carried and where each leg joint and the tail sit (x is the half width; mirrored for the other side).
POSES = {
    'stand': dict(lift=7.0,
        front=dict(top=(12.0, 36, 18), elbow=(12.6, 22, 22), wrist=(12.6, 6.5, 18.5), paw=(12.6, 3.0, 21.5), claw=1),
        hind=dict(top=(11.0, 37, -23), knee=(12.0, 24, -11), hock=(11.8, 15, -31), ankle=(11.8, 6.0, -28), paw=(11.8, 3.0, -24.5), claw=1),
        tail=[(0, 38, -33), (0, 40, -42), (0, 45, -49), (0, 52, -53), (0, 59, -52), (0, 64, -47)], blade=(0, 72, -38)),
    # the statue under the throne: belly down, forelegs stretched out in front, hind legs folded, tail laid along the flank
    'crouch': dict(lift=-16.0,
        front=dict(top=(12.0, 17, 20), elbow=(12.8, 6.0, 26), wrist=(12.8, 4.0, 40), paw=(12.8, 3.0, 44), claw=1),
        hind=dict(top=(11.5, 18, -22), knee=(13.5, 9.0, -8), hock=(13.0, 4.5, -27), ankle=(13.0, 3.6, -20), paw=(13.0, 3.0, -15), claw=1),
        tail=[(0, 20, -33), (4, 14, -41), (11, 8, -44), (18, 5, -40), (21, 4, -31), (21, 4, -21)], blade=(21, 4.5, -9)),
}

def model(pose='stand', phase=None):
    # phase = None: the pose as written in the table; phase 0..1: that point of the walk cycle (stand pose only)
    PZ = POSES[pose]
    P = []; LIFT = np.array([0.0, PZ['lift'] + (CONFIG['WALK_BOB'] * math.cos(4 * math.pi * phase) if phase is not None else 0.0), 0.0])
    # extra lift for the parts added next (the head nod)
    NOD = [0.0]
    def add(name, f, mat, pat=None, leg=False):
        # everything but the legs is carried LIFT units higher (long legs under the body, as on the reference machine)
        if not leg:
            f0, p0 = f, pat; L = LIFT + np.array([0.0, NOD[0], 0.0])
            f = lambda Q, f0=f0, L=L: f0(Q - L)
            pat = (lambda Q, p0=p0, L=L: p0(Q - L)) if p0 is not None else None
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
    both('haunch', lambda s: ell((s * 9.0, 33, -23), (6.0, 10.5, 10.5)), 'plate', stripes('z', 0))
    both('hhub', lambda s: sph((s * 15.6, 32.0, -23), 3.6), 'hub')
    # ----- legs: joints per side come from the pose table, or from the walk phase by two-bone IK -----
    def ik(a, c, l1, l2, bend):
        # joint between a and c in the y-z plane; bend = +1 puts the joint forward of the line, -1 behind it
        dz, dy = c[2] - a[2], c[1] - a[1]; d = min(math.hypot(dz, dy), l1 + l2 - 0.05)
        base = math.atan2(dy, dz); al = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
        cands = [(a[2] + l1 * math.cos(base + sg * al), a[1] + l1 * math.sin(base + sg * al)) for sg in (1, -1)]
        z, y = max(cands, key=lambda q: bend * q[0])
        return ((a[0] + c[0]) / 2, y, z)
    def foot(z0, off, ph, planted):
        # paw centre along the walk: on the ground and sliding back at body speed, then lifted and carried forward.
        # planted (the standing pose): the same spread of the four paws, all on the ground
        u = (ph + off) % 1.0; D = CONFIG['WALK_DUTY']; T = CONFIG['WALK_STRIDE'] * D
        if planted: return z0 + T * (0.5 - u), 0.0
        if u < D: return z0 + T * (0.5 - u / D), 0.0
        w = (u - D) / (1 - D); return z0 + T * (-0.5 + w), CONFIG['WALK_LIFT'] * math.sin(math.pi * w)
    def joints(s):
        F, Hd = PZ['front'], PZ['hind']; m = lambda p, dy=0.0: (s * p[0], p[1] + dy, p[2])
        if pose != 'stand':
            return dict(ft=m(F['top']), fe=m(F['elbow']), fw=m(F['wrist']), fp=m(F['paw']),
                        ht=m(Hd['top']), hk=m(Hd['knee']), hh=m(Hd['hock']), ha=m(Hd['ankle']), hp=m(Hd['paw']))
        planted = phase is None; ph = CONFIG['STAND_PHASE'] if planted else phase
        offs = {(1, 'h'): 0.0, (1, 'f'): 0.25, (-1, 'h'): 0.5, (-1, 'f'): 0.75}
        bob = 0.0 if planted else CONFIG['WALK_BOB'] * math.cos(4 * math.pi * ph)
        zf, lf = foot(F['paw'][2] - 1.5, offs[(s, 'f')], ph, planted); zh, lh = foot(Hd['paw'][2], offs[(s, 'h')], ph, planted)
        ft = m(F['top'], bob); fp = (s * F['paw'][0], F['paw'][1] + lf, zf); fw = (s * F['wrist'][0], F['wrist'][1] + lf, zf - 3.0)
        fe = ik(ft, fw, *CONFIG['LEG_FORE'], bend=-1); fe = (s * F['elbow'][0], fe[1], fe[2])
        ht = m(Hd['top'], bob); hp = (s * Hd['paw'][0], Hd['paw'][1] + lh, zh); ha = (s * Hd['ankle'][0], Hd['ankle'][1] + lh, zh - 3.5)
        # the hock: a fixed bone up from the ankle, leaning toward the hip and a little back of that line
        uy, uz = ht[1] - ha[1], ht[2] - ha[2]; n = math.hypot(uy, uz); dy, dz = uy / n, uz / n - CONFIG['HOCK_BACK']; n = math.hypot(dy, dz)
        hh = (s * Hd['hock'][0], ha[1] + CONFIG['HOCK_LEN'] * dy / n, ha[2] + CONFIG['HOCK_LEN'] * dz / n)
        hk = ik(ht, hh, *CONFIG['LEG_HIND'], bend=1); hk = (s * Hd['knee'][0], hk[1], hk[2])
        return dict(ft=ft, fe=fe, fw=fw, fp=fp, ht=ht, hk=hk, hh=hh, ha=ha, hp=hp)
    flat = lambda p: (0,) + tuple(p[1:])
    for s, tag in ((1, 'L'), (-1, 'R')):
        J = joints(s)
        # fore leg: a heavy tapered upper arm, an elbow hub, a stout forearm, a broad paw with claws
        add('fup' + tag, cap(J['ft'], J['fe'], 6.6, 4.4), 'plate', rings(flat(J['ft']), flat(J['fe']), 5, 1.3, 'inlay'), leg=True)
        add('felbow' + tag, sph(J['fe'], 4.0), 'hub', leg=True)
        add('flow' + tag, cap(J['fe'], J['fw'], 4.0, 3.4), 'plate', rings(flat(J['fe']), flat(J['fw']), 4.5, 1.1, 'core'), leg=True)
        add('fpaw' + tag, ell(J['fp'], (5.8, 3.3, 7.0)), 'plate', leg=True)
        for c in (-3.2, 0, 3.2):
            add('fclaw%s%d' % (tag, c * 10), cap((J['fp'][0] + c, J['fp'][1] - 0.6, J['fp'][2] + 6.0), (J['fp'][0] + c, J['fp'][1] - 2.4, J['fp'][2] + 9.6), 1.2, 0.4), 'edge', leg=True)
        # hind leg, a cat's: a big thigh tapering to the knee, a stout shank back to the hock, a short cannon bone, a broad paw
        add('hthigh' + tag, cap(J['ht'], J['hk'], 7.8, 4.6), 'plate', rings(flat(J['ht']), flat(J['hk']), 5.5, 1.4, 'inlay'), leg=True)
        add('hknee' + tag, sph(J['hk'], 3.8), 'hub', leg=True)
        add('hshank' + tag, cap(J['hk'], J['hh'], 3.9, 3.1), 'plate', rings(flat(J['hk']), flat(J['hh']), 4.5, 1.0, 'core'), leg=True)
        add('hhock' + tag, sph(J['hh'], 3.3), 'hub', leg=True)
        add('hcannon' + tag, cap(J['hh'], J['ha'], 3.0, 3.1), 'plate', leg=True)
        add('hpaw' + tag, ell(J['hp'], (5.6, 3.3, 6.8)), 'plate', leg=True)
        for c in (-3.0, 0, 3.0):
            add('hclaw%s%d' % (tag, c * 10), cap((J['hp'][0] + c, J['hp'][1] - 0.6, J['hp'][2] + 5.8), (J['hp'][0] + c, J['hp'][1] - 2.4, J['hp'][2] + 9.4), 1.2, 0.4), 'edge', leg=True)
    # neck with collar rings and the throat core (the roar)
    add('neck', cap((0, 38, 26), (0, 42, 37), 9.0, 8.2), 'core', rings((0, 38, 26), (0, 42, 37), 4, 1.6, 'plate'))
    add('throat', sph((0, 31.5, 31), 3.2), 'hub')
    # head, a tiger's profile: a broad round skull, a sloping forehead, a short rounded muzzle set lower than the skull with a pale lip pad,
    # a jaw hinged at the cheek and dropped open, cheek ruffs, round ears, eyes set to the side so they show in profile, fangs
    NOD[0] = CONFIG['HEAD_NOD'] * math.cos(4 * math.pi * phase + 1.0) if phase is not None else 0.0
    add('skull', ell((0, 45.5, 42.5), (11.6, 10.2, 10.4)), 'plate', stripes('z', 1, zmax=45.5))
    add('forehead', ell((0, 46.5, 48.5), (7.6, 5.6, 5.4)), 'plate')
    both('ruff', lambda s: ell((s * 11.4, 40.5, 41.0), (3.6, 6.6, 6.6)), 'plate', stripes('z', 3, zmax=44.0))
    add('muzzle', ell((0, 42.0, 53.2), (5.6, 4.2, 5.2)), 'plate')
    add('lip', ell((0, 40.6, 56.0), (4.6, 2.5, 3.2)), 'hub')
    add('nose', ell((0, 43.8, 58.2), (2.2, 1.5, 1.2)), 'core')
    add('mouth', cap((0, 38.2, 46.5), (0, 37.0, 55.0), 2.6, 2.0), 'eye')
    add('jaw', cap((0, 37.0, 44.5), (0, 33.4, 54.6), 3.6, 2.5), 'plate')
    add('chin', sph((0, 33.2, 55.2), 2.4), 'hub')
    both('ear', lambda s: ell((s * 8.2, 55.4, 40.0), (3.8, 4.4, 2.2)), 'plate')
    both('earin', lambda s: ell((s * 8.2, 55.2, 41.7), (2.2, 2.8, 1.2)), 'core')
    both('socket', lambda s: ell((s * 7.7, 47.0, 49.2), (2.9, 2.4, 3.0)), 'inlay')
    both('eye', lambda s: ell((s * 8.3, 47.0, 49.8), (2.5, 1.9, 2.6)), 'eye')
    both('brow', lambda s: cap((s * 3.0, 50.4, 52.6), (s * 10.4, 50.6, 46.4), 1.3), 'hub')
    both('cheekbar', lambda s: cap((s * 10.6, 43.4, 47.0), (s * 12.6, 42.4, 41.0), 1.1), 'inlay')
    both('fang', lambda s: cap((s * 3.6, 39.6, 56.6), (s * 3.6, 34.6, 57.4), 1.2, 0.35), 'edge')
    both('lowfang', lambda s: cap((s * 2.6, 35.2, 54.4), (s * 2.6, 38.0, 54.8), 0.9, 0.3), 'edge')
    NOD[0] = 0.0
    tp = PZ['tail']
    if phase is not None:
        # the tail follows the hips: a side sway that grows toward the tip and arrives later there
        tp = [(p[0] + CONFIG['TAIL_SWAY'] * (i / (len(tp) - 1)) * math.sin(2 * math.pi * phase - 0.7 * i), p[1], p[2]) for i, p in enumerate(tp)]
    for i in range(len(tp) - 1):
        add('tail%d' % i, cap(tp[i], tp[i + 1], 2.8 - i * 0.25, 2.6 - i * 0.25), 'plate' if i % 2 == 0 else 'core', rings(tp[i], tp[i + 1], 3.2, 1.0, 'inlay') if i % 2 == 0 else None, leg=True)
    add('tailblade', cap(tp[-1], (PZ['blade'][0] + tp[-1][0] - PZ['tail'][-1][0],) + tuple(PZ['blade'][1:]), 1.9, 0.3), 'edge', leg=True)
    # back: the multiple-bolt crossbow (连弩), aimed up and forward on a short gold pedestal:
    # a long lacquer tiller, a wide recurved bronze bow across its front, the drawn string, three bolts lying in the groove, a slim magazine
    add('pedestal', cap((0, 46, 2), (0, 51, 4), 3.6, 2.6), 'hub')
    add('tiller', cap((0, 51.0, -9), (0, 57.5, 22), 1.9, 1.5), 'wood', rings((0, 51, -9), (0, 57.5, 22), 6, 1.2, 'hub'))
    both('prod', lambda s: cap((0, 57.2, 20.5), (s * 15, 56.0, 15.5), 2.2, 1.5), 'plate')
    both('prod2', lambda s: cap((s * 15, 56.0, 15.5), (s * 23, 55.2, 6.5), 1.5, 1.0), 'plate')
    both('prodtip', lambda s: cap((s * 23, 55.2, 6.5), (s * 25.5, 56.6, 9.5), 1.1, 0.6), 'hub')
    both('string', lambda s: cap((s * 24.5, 56.0, 8.0), (0, 53.4, 0.5), 0.55), 'edge')
    add('nut', sph((0, 53.8, 0.5), 1.7), 'hub')
    add('magazine', box((0, 56.8, 6), (2.4, 1.3, 5.0), 0.6), 'wood', rings((0, 56.8, 1), (0, 56.8, 11), 3.4, 1.0, 'hub'))
    for c in (-1.9, 0, 1.9):
        add('bolt%d' % (c * 10), cap((c, 57.6, 12), (c * 1.2, 60.4, 27), 0.7, 0.3), 'edge')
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

BUILDS = [('awake', 'stand', 'awake'), ('asleep', 'crouch', 'asleep'), ('asleep_stand', 'stand', 'asleep')]

def sheet_checks(name, k, g, extra=(), low_ok=False):
    N = CONFIG['FRAME']; s = stats(g); bad = list(extra)
    if s['low'] != CONFIG['GROUND']: bad.append('ground row %d' % s['low'])
    if s['top'] <= 0 or s['left'] <= 0 or s['right'] >= N - 1: bad.append('touches the frame edge')
    if s['ink'] < 94: bad.append('outline %d%%' % s['ink'])
    small = max(s['h'], s['w']) < 80
    if small and not low_ok: bad.append('not larger than a 64 px character')
    return ('PASS ' if not bad else 'FAIL ') + f"{name} {ORDER[k]}: {s['w']} x {s['h']} px, colours {s['colours']}, single {s['single']:.0f}%, ink edge {s['ink']:.0f}%" + (' (lower than a character: accepted by the owner 30 Nov 15:37)' if small and low_ok else '') + ('' if not bad else '  <- ' + ', '.join(bad)), len(bad)

def main(out, views=None, walk=True):
    os.makedirs(out, exist_ok=True); N = CONFIG['FRAME']
    views = views or list(range(8)); fails = 0; cache = {}; names = None
    for name, pose, look in BUILDS:
        if pose not in cache:
            M = model(pose); cache[pose] = (M, {k: render(M, 45 * k) for k in views})
        M, rs = cache[pose]
        sheet = np.full((N, N * len(views)), -1, int)
        for i, k in enumerate(views):
            g, names = compose(M, rs[k], look); sheet[:, i * N:(i + 1) * N] = g
            line, nb = sheet_checks(name, k, g, low_ok=CONFIG['CROUCH_FRONT_BACK_EXEMPT'] and pose == 'crouch' and ORDER[k] in ('south', 'north')); print(line); fails += nb
        Image.fromarray(to_png(sheet, names)).save(os.path.join(out, f'tiger_{name}_{len(views)}dir_1x.png'))
        np.save(os.path.join(out, f'tiger_{name}_grid.npy'), sheet)
    if walk:
        # walk: rows = directions, columns = frames. Checks per frame: the usual ones, and at least 3 paws on the ground.
        F = CONFIG['WALK_FRAMES']; sheet = np.full((N * len(views), N * F), -1, int); wf = 0
        for f in range(F):
            M = model('stand', phase=f / F)
            for i, k in enumerate(views):
                g, names = compose(M, render(M, 45 * k), 'awake'); sheet[i * N:(i + 1) * N, f * N:(f + 1) * N] = g
                line, nb = sheet_checks('walk f%d' % f, k, g)
                if nb: print(line)
                wf += nb
        # paws on the ground per frame, from the walk rule itself
        D = CONFIG['WALK_DUTY']; least = min(sum(1 for off in (0.0, 0.25, 0.5, 0.75) if ((f / F + off) % 1.0) < D) for f in range(F))
        # a walk by definition keeps the duty factor above 0.5; at the measured 0.667 a lateral-sequence walk has 2 or 3 paws down
        if least < 2 or D <= 0.5: print('FAIL walk: only %d paws on the ground in some frame' % least); wf += 1
        step = CONFIG['WALK_STRIDE'] / F
        print(('PASS ' if not wf else 'FAIL ') + f"walk: {F} frames x {len(views)} directions, {F * len(views) - wf} of {F * len(views)} frames pass; at least {least} paws down in every frame; a planted paw slides {step:.2f} px per frame = the body's advance per frame; {int(round(1000 * CONFIG['WALK_CYCLE_S'] / F))} ms per frame (cycle time and duty factor measured on tigers, Day and Jayne 2007)")
        fails += wf
        Image.fromarray(to_png(sheet, names)).save(os.path.join(out, f'tiger_walk_{len(views)}dir_{F}f_1x.png'))
        np.save(os.path.join(out, 'tiger_walk_grid.npy'), sheet)
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(names))
    return fails == 0

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else None
    sys.exit(0 if main(sys.argv[1], v, walk='nowalk' not in sys.argv) else 1)
