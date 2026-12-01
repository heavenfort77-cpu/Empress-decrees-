# Qin Chibi Court: the other four 皇家 guard types (弩手 crossbowman, 盾 shieldbearer, 伍长 squad leader, 车 chariot), built from the
# approved 卒 (guard_render.py, approved 30 Nov 17:07; that script is not edited). Same treads, bronze face, court black and water-blue
# (docs/BURNING-PALACE.md; owner 30 Nov 15:47: same route and skills as the Tiger Demon machine). cocolito method 2: a small 3D parts
# model (signed-distance shapes) sphere-traced at sprite size. The renderer block is copied from tiger_render.py (PX25) unchanged
# except the eye light (any glowing ramp) and the view height (CONFIG VIEW_Y).
# Each type has its own silhouette (headgear, weapon, back item, build): not recolours. Stills only in this round.
# Run: python3 -I guard_types_render.py OUTDIR [views|all] [kind,kind]     (needs numpy, Pillow, champ_render.py beside it)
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
    'DG_H': 63,
    # body height limits per type, pixels, without the tall items (banner, plumes, canopy pole count as tall)
    'BODY_H': {'nu': (54, 68), 'dun': (54, 68), 'wu': (54, 68), 'che': (54, 72)},
    # least share of the outline shape that must differ between any two guard types in the south and east views, percent
    'DIFF_MIN': 15,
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
    # navy: the water ramp moved three steps down, for robe cloth and flags that must not glow like the cords
    'navy':    ['#0d1024', '#111630', '#141a36', '#1a2a4e', '#1f3d6b', '#24568c', '#2a74b0', '#2e94d4', '#7fcdf2'],
    'water':   ['#141a36', '#1a2a4e', '#1f3d6b', '#24568c', '#2a74b0', '#2e94d4', '#2ea8e8', '#7fcdf2', '#d2eefb'],
}
INK = '#000105'
ORDER = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
# Looks: which ramp each material uses.
LOOKS = {
    'zu': {'plate': 'bronze', 'core': 'lacquer', 'inlay': 'lacquer', 'hub': 'gold', 'edge': 'silver', 'eye': 'water', 'wood': 'lacquer',
           'armor': 'lacquer', 'cord': 'water', 'water': 'water', 'robe': 'navy'},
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

def links2(z0, half, top):
    # tread links for a tread of any half length: bands along the top that carry on down the front and back faces
    def f(P):
        z, y = P[:, 2], P[:, 1]
        t = z - np.sign(z) * (y - top) * (np.abs(z) > half - 1.5) - z0
        m = np.full(len(P), '', object); m[np.mod(t, CONFIG['LINK_GAP']) < CONFIG['LINK_W']] = 'core'
        return m
    return f
def face_pat(c, h, rim, mat_rim, ridge=None, glyph=None):
    # a flat board facing front (shield, flag, dash board): a rim band, optionally a centre ridge or a small square glyph
    def f(P):
        m = np.full(len(P), '', object)
        dx = np.abs(P[:, 0] - c[0]); dy = np.abs(P[:, 1] - c[1])
        if ridge: m[dx < 0.8] = ridge
        if glyph: m[(dx < 2.6) & (dy < 3.6) & ~((dx < 1.1) & (dy < 2.1))] = glyph
        m[(dx > h[0] - rim) | (dy > h[1] - rim)] = mat_rim
        return m
    return f
def canopy_pat(c, r):
    # parasol: gold rim, water-blue ribs
    def f(P):
        m = np.full(len(P), '', object)
        dx, dz = P[:, 0] - c[0], P[:, 2] - c[2]
        m[np.mod(np.arctan2(dx, dz), math.pi / 4) < 0.16] = 'cord'
        m[np.hypot(dx, dz) > r - 1.8] = 'hub'
        return m
    return f

def model(kind, phase=None):
    # kind: 'nu' 弩手, 'dun' 盾, 'wu' 伍长, 'che' 车. phase = None: standing; 0..1: a point of the move loop (treads roll, body rumbles)
    P = []
    fr = 0.0 if phase is None else phase * CONFIG['MOVE_FRAMES']
    bob = 0.0 if phase is None else CONFIG['RUMBLE'] * math.sin(2 * math.pi * phase)
    # the chariot's driver stands in the box: raised and set back
    off = np.array([0.0, 1.0, -6.0]) if kind == 'che' else np.zeros(3)
    L = np.array([0.0, bob, 0.0]) + off
    def add(name, f, mat, pat=None, base=False):
        # everything that is not part of the tread base rides the rumble (and the driver's offset)
        if not base:
            f0, p0 = f, pat
            f = lambda Q, f0=f0: f0(Q - L)
            pat = (lambda Q, p0=p0: p0(Q - L)) if p0 is not None else None
        P.append((name, f, mat, pat))
    def both(name, mk, mat, pat=None, base=False):
        for s, tag in ((1, 'L'), (-1, 'R')): add(name + tag, mk(s), mat, pat, base)
    z0 = -200.0 + CONFIG['LINK_STEP'] * fr
    R = -1; Lf = 1
    if kind == 'che':
        # ----- chariot: long treads with five wheels a side, hub blades, a lacquer box with a gold rail, a bronze ram and two lances,
        # a dash board, a parasol on a pole (after the bronze chariots of the first emperor's tomb), a dagger-axe (戈) on the right rail -----
        TH = 22.0
        both('tread', lambda s: box((s * 13.5, 5.2, 0), (3.6, 3.4, TH), 1.8), 'plate', links2(z0, TH, 8.6), base=True)
        for z in (-17, -8.5, 0, 8.5, 17):
            both('wheel%d' % z, lambda s, z=z: sph((s * 17.8, 5.2, z), 2.7), 'hub', base=True)
            both('axle%d' % z, lambda s, z=z: sph((s * 19.8, 5.2, z), 1.1), 'core', base=True)
        both('scythe', lambda s: cap((s * 19.8, 5.2, 0), (s * 27.0, 5.2, 0), 1.3, 0.2), 'edge', base=True)
        add('chassis', box((0, 7.5, 0), (9.5, 3.5, 20.0), 1.0), 'core', base=True)
        add('carbox', cut(box((0, 15.0, -5.0), (11.5, 5.0, 12.0), 0.8), box((0, 19.0, -5.0), (9.8, 5.0, 10.3), 0.5)), 'armor', lamellar(10.0), base=True)
        add('rail', cut(box((0, 20.6, -5.0), (12.0, 0.7, 12.5), 0.5), box((0, 20.6, -5.0), (9.8, 3.0, 10.3), 0.3)), 'hub', base=True)
        add('dash', box((0, 16.0, 8.2), (10.5, 6.0, 0.9), 0.6), 'plate', face_pat((0, 16.0), (11.1, 6.6), 1.4, 'hub', ridge='cord'), base=True)
        add('ram', cap((0, 9.0, 21.0), (0, 8.5, 28.5), 5.0, 1.4), 'plate', rings((0, 9.0, 21.0), (0, 8.5, 28.5), 3.0, 0.8, 'inlay'), base=True)
        both('lance', lambda s: cap((s * 9.0, 11.0, 16.0), (s * 9.0, 11.0, 30.0), 1.1, 0.3), 'edge', base=True)
        add('tallpole', cap((0, 20.0, -16.0), (0, 77.0, -16.0), 0.9), 'wood', rings((0, 20.0, -16.0), (0, 77.0, -16.0), 9.0, 1.2, 'hub'), base=True)
        add('tallcanopy', ell((0, 78.0, -11.0), (14.0, 2.2, 14.0)), 'armor', canopy_pat((0, 78.0, -11.0), 14.0), base=True)
        add('tallfinial', sph((0, 81.0, -11.0), 1.6), 'hub', base=True)
        gb, gt = (R * 10.6, 20.0, 3.0), (R * 10.6, 70.0, 4.0)
        add('tallge', cap(gb, gt, 0.9), 'wood', rings(gb, gt, 9.0, 1.2, 'hub'), base=True)
        add('tallgeblade', cap((R * 10.6, 66.0, 4.0), (R * 19.5, 63.5, 4.0), 1.8, 0.3), 'edge', base=True)
        add('tallgetip', cap(gt, (R * 10.6, 75.0, 4.2), 1.2, 0.3), 'edge', base=True)
    else:
        # ----- tread base: the approved 卒's, unchanged -----
        both('tread', lambda s: box((s * 10.5, 5.2, 0), (3.4, 3.4, 11.0), 1.8), 'plate', links2(z0, 11.0, 8.6), base=True)
        for z in (-8.5, 0, 8.5):
            both('wheel%d' % z, lambda s, z=z: sph((s * 14.6, 5.2, z), 2.7), 'hub', base=True)
            both('axle%d' % z, lambda s, z=z: sph((s * 16.6, 5.2, z), 1.1), 'core', base=True)
        add('chassis', box((0, 7.0, 0), (6.5, 3.5, 9.5), 1.0), 'core', base=True)
        add('apron', box((0, 8.0, 10.6), (5.6, 2.6, 0.9), 0.6), 'plate', rings((-20, 0, 0), (20, 0, 0), 3.2, 0.8, 'inlay'), base=True)
    # ----- waist turntable -----
    add('waist', cap((0, 11.5, 0), (0, 15.0, 0), 7.2, 6.4), 'plate')
    add('waistband', disc((0, 13.4, 0), 7.6, 0.7), 'hub')
    # ----- torso -----
    if kind == 'nu':
        # crossbowman: a dark blue robe (light troops wore no heavy armour), a small black chest plate, a cord hem
        add('skirt', cap((0, 16.0, 0), (0, 21.5, 0), 10.2, 8.2), 'robe')
        add('hem', disc((0, 15.6, 0), 10.6, 0.7), 'water')
        add('cuirass', ell((0, 28.5, 0), (9.0, 11.2, 7.0)), 'robe')
        add('chestplate', box((0, 29.5, 6.0), (4.4, 4.0, 1.0), 0.9), 'armor')
        both('shub', lambda s: sph((s * 11.0, 34.0, 0), 3.0), 'robe')
    else:
        add('skirt', cap((0, 16.0, 0), (0, 21.0, 0), 9.6, 8.6), 'armor', lamellar(14.0))
        add('hem', disc((0, 15.6, 0), 10.2, 0.7), 'plate')
        add('cuirass', ell((0, 28.5, 0), (9.8, 11.5, 7.6)), 'armor', lamellar(14.0))
        add('boss', sph((0, 31.0, 7.2), 2.2), 'hub')
        if kind == 'dun':
            # heavy shoulders with a gold rim
            both('pauldron', lambda s: ell((s * 14.4, 35.2, 0), (7.4, 5.4, 7.4)), 'armor', lamellar(14.0))
            both('prim', lambda s: disc((s * 14.4, 31.6, 0), 7.7, 0.6), 'hub')
        else:
            both('pauldron', lambda s: ell((s * 12.2, 34.2, 0), (4.8, 4.0, 5.8)), 'armor', lamellar(14.0))
            if kind == 'wu': both('prim', lambda s: disc((s * 12.2, 31.8, 0), 5.3, 0.6), 'hub')
        both('shub', lambda s: sph((s * 16.0, 33.6, 0), 2.1), 'hub')
    add('belt', disc((0, 22.0, 0), 9.9 if kind != 'nu' else 8.9, 1.1), 'water')
    add('buckle', sph((0, 22.0, 9.6 if kind != 'nu' else 8.6), 1.9), 'hub')
    # ----- arms -----
    ARMS = {
        # hand and elbow of the right arm, then of the left arm
        'nu':  ((R * 6.5, 23.8, 11.4), (R * 16.5, 24.5, 4.0), (Lf * 6.0, 30.3, 13.2), (Lf * 16.5, 27.0, 5.5)),
        'dun': ((R * 3.5, 25.0, 14.6), (R * 18.0, 25.5, 3.5), (Lf * 11.0, 26.0, 13.0), (Lf * 18.4, 26.0, 4.2)),
        'wu':  ((R * 19.5, 30.0, 8.0), (R * 18.5, 24.0, 1.0), (Lf * 14.5, 20.0, 6.5), (Lf * 17.4, 24.5, 0.5)),
        'che': ((R * 5.5, 24.0, 9.6), (R * 16.5, 24.5, 3.0), (Lf * 5.5, 24.0, 9.6), (Lf * 16.5, 24.5, 3.0)),
    }
    hand_r, elbow_r, hand_l, elbow_l = ARMS[kind]
    upm = 'robe' if kind == 'nu' else 'plate'
    for tag, s, hand, elbow in (('R', R, hand_r, elbow_r), ('L', Lf, hand_l, elbow_l)):
        add('uparm' + tag, cap((s * 13.6, 32.0, 0), elbow, 3.0, 2.6), upm)
        add('elbow' + tag, sph(elbow, 2.6), 'hub')
        add('forearm' + tag, cap(elbow, hand, 2.7, 2.4), 'armor', rings(elbow, hand, 2.6, 0.8, 'cord'))
        add('hand' + tag, sph(hand, 2.8), 'plate')
    # ----- what each type carries -----
    if kind == 'nu':
        # crossbow (弩) held across the body: lacquer tiller with gold bands, bronze bow, string, a bolt; a quiver of bolts on the back
        A = np.array([R * 12.0, 20.6, 11.5]); H = np.array([15.0, 36.0, 15.5]); d = (H - A) / np.linalg.norm(H - A)
        n = np.array([-d[1], d[0], 0.0]); n /= np.linalg.norm(n); S = A + (H - A) * 0.42
        add('tiller', cap(A, H, 1.35), 'wood', rings(A, H, 12.0, 1.6, 'hub'))
        tips = []
        for sg, tag in ((1, 'a'), (-1, 'b')):
            tipp = H + n * sg * 14.0 - d * 5.5
            add('bow' + tag, cap(H, tipp, 2.1, 1.5), 'plate')
            add('bowtip' + tag, sph(tipp, 1.1), 'hub')
            tips.append(tipp)
        add('string', cap(tips[0], tips[1], 0.6), 'edge')
        add('bolt', cap(S + np.array([0, 0, 1.0]), H + d * 3.5 + np.array([0, 0, 1.0]), 0.6, 0.3), 'edge')
        qa, qb = (7.0, 21.0, -10.6), (12.0, 42.0, -12.0)
        add('quiver', cap(qa, qb, 3.4), 'wood', rings(qa, qb, 30.0, 2.4, 'hub'))
        for dx in (-1.5, 0.0, 1.5):
            add('qbolt%d' % (dx * 2), cap((12.0 + dx, 42.0, -12.0), (13.2 + dx * 1.6, 50.0, -12.4), 0.9), 'edge')
    if kind == 'dun':
        # tall shield (盾) on the left arm: black lacquer board with waisted sides, gold rim, water-blue ridge, gold boss
        C = (9.0, 23.5, 16.5); Hh = (10.0, 16.0, 0.9)
        board = cut(cut(box(C, Hh, 1.4), sph((C[0] + 14.2, C[1], C[2]), 4.6)), sph((C[0] - 14.2, C[1], C[2]), 4.6))
        add('shield', board, 'armor', face_pat(C, (11.4, 17.4), 1.6, 'hub', ridge='cord'))
        add('shieldboss', sph((C[0], C[1] + 2.0, C[2] + 1.4), 2.5), 'hub')
    if kind == 'wu':
        # squad leader: raised bronze sword, a dark blue cape with a cord hem, a banner on a back pole
        add('tallsword', cap(hand_r, (R * 23.5, 58.0, 12.0), 1.8, 0.3), 'edge')
        add('swordguard', sph((R * 19.9, 32.8, 8.5), 1.9), 'hub')
        add('cape', ell((0, 27.0, -7.6), (9.8, 13.5, 2.8)), 'robe', lambda Q: np.where(Q[:, 1] < 17.5, 'cord', '').astype(object))
        pa, pb = (4.0, 16.0, -10.8), (4.0, 81.0, -10.8)
        add('tallpole', cap(pa, pb, 0.9), 'wood', rings(pa, pb, 9.0, 1.2, 'hub'))
        add('tallflag', box((11.0, 70.0, -10.8), (6.0, 8.0, 0.8), 0.5), 'water', face_pat((11.0, 70.0), (6.5, 8.5), 1.5, 'hub', glyph='inlay'))
        add('tallfinial', sph((4.0, 82.4, -10.8), 1.5), 'hub')
    if kind == 'che':
        # the driver's hands rest on a gold control bar
        add('bar', cap((R * 7.5, 23.6, 10.0), (Lf * 7.5, 23.6, 10.0), 0.9), 'hub')
    # ----- neck scarf in water-blue -----
    add('scarf', ell((0, 39.6, 0.4), (6.8, 3.0, 6.2)), 'water')
    both('scarfend', lambda s: cap((s * 2.2, 38.5, 5.6), (s * 3.2, 34.0, 7.6), 1.5, 1.0), 'water')
    # ----- head: the approved bronze face; headgear differs per type -----
    add('face', ell((0, 48.6, 1.2), (9.4, 8.8, 8.8)), 'plate')
    if kind == 'dun':
        # lacquer helmet with a bronze brim, cheek guards, a lamellar neck guard, a gold crest with a blue tuft
        add('hair', ell((0, 53.0, -1.0), (10.6, 7.6, 9.8)), 'armor')
        add('brim', disc((0, 52.6, -0.6), 10.9, 0.7), 'plate')
        both('cheek', lambda s: ell((s * 8.8, 46.5, 2.4), (2.2, 5.0, 4.0)), 'armor')
        add('nape', ell((0, 45.5, -6.5), (8.6, 6.5, 4.2)), 'armor', lamellar(14.0))
        add('crest', cap((0, 60.0, -1.0), (0, 64.0, -1.0), 1.6, 1.0), 'hub')
        add('tuft', sph((0, 65.6, -1.0), 2.3), 'water')
    else:
        add('hair', ell((0, 53.4, -2.6), (9.9, 6.4, 8.4)), 'armor')
        add('nape', ell((0, 47.5, -6.6), (7.6, 6.0, 3.6)), 'armor')
        add('braid', cap((0, 52.0, -10.6), (0, 44.5, -9.6), 1.5, 1.1), 'inlay')
        if kind == 'nu':
            # the long board cap (长冠): a flat lacquer board on the crown of the head, with a gold pin
            add('crown', box((0, 61.4, -2.5), (2.9, 1.4, 6.4), 1.0), 'armor')
            add('crownpin', cap((-4.2, 59.6, -1.0), (4.2, 59.6, -1.0), 0.7), 'hub')
        elif kind == 'wu':
            # the officer's cap with two pheasant tails (鹖冠), gold with dark bars
            add('crown', ell((0, 59.0, -2.0), (4.8, 3.2, 4.8)), 'armor')
            add('crownband', disc((0, 57.6, -2.0), 5.2, 0.6), 'hub')
            both('tallplume', lambda s: cap((s * 2.6, 60.0, -3.0), (s * 9.0, 73.0, -6.5), 1.6, 0.6), 'hub')
        else:
            add('knot', sph((3.6, 62.0, -2.0), 3.3), 'armor')
            add('knottie', cap((3.4, 58.6, -2.0), (3.5, 59.4, -2.0), 2.7), 'water')
    both('ear', lambda s: sph((s * 9.4, 48.0, 0.5), 1.7), 'plate')
    both('socket', lambda s: ell((s * 3.7, 48.6, 8.7), (2.2, 1.8, 1.4)), 'inlay')
    both('eye', lambda s: ell((s * 3.7, 48.5, 9.3), (1.6, 1.3, 1.1)), 'eye')
    both('brow', lambda s: cap((s * 1.8, 51.0, 9.2), (s * 5.8, 51.6, 7.8), 0.8), 'inlay')
    add('nose', sph((0, 46.4, 9.9), 1.1), 'plate')
    add('mouth', box((0, 43.6, 8.9), (2.2, 0.35, 0.8), 0.3), 'inlay')
    if kind == 'wu':
        both('moustache', lambda s: cap((s * 0.8, 44.8, 9.6), (s * 4.4, 43.4, 8.6), 0.7), 'inlay')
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


KINDS = ['nu', 'dun', 'wu', 'che']
LABEL = {'nu': '弩手 crossbowman', 'dun': '盾 shieldbearer', 'wu': '伍长 squad leader', 'che': '车 chariot'}

def body_height(M, r):
    # sprite rows covered by everything but the tall items (the outline adds one row above)
    keep = [k for k, p in enumerate(M['parts']) if not p[0].startswith('tall')]
    ys = np.where(np.isin(r['pid'], keep).any(1))[0]
    return int(ys.max() - ys.min() + 2)

def sheet_checks(kind, k, g, M, r):
    N = CONFIG['FRAME']; s = stats(g); bad = []; lo, hi = CONFIG['BODY_H'][kind]
    if s['low'] != CONFIG['GROUND']: bad.append('ground row %d' % s['low'])
    if s['top'] <= 0 or s['left'] <= 0 or s['right'] >= N - 1: bad.append('touches the frame edge')
    if s['ink'] < 94: bad.append('outline %d%%' % s['ink'])
    bh = body_height(M, r)
    if not (lo <= bh <= hi): bad.append('body height %d outside %d-%d' % (bh, lo, hi))
    if s['single'] > CONFIG['SINGLE_MAX']: bad.append('single pixels %d%%' % s['single'])
    return ('PASS ' if not bad else 'FAIL ') + f"{kind} {ORDER[k]}: {s['w']} x {s['h']} px, body {bh} px (DG {CONFIG['DG_H']}), colours {s['colours']}, single {s['single']:.0f}%, ink edge {s['ink']:.0f}%" + ('' if not bad else '  <- ' + ', '.join(bad)), len(bad)

def main(out, views=None, kinds=None):
    os.makedirs(out, exist_ok=True); N = CONFIG['FRAME']
    views = views or list(range(8)); kinds = kinds or KINDS; fails = 0; total = 0; names = None; grids = {}
    for kind in kinds:
        M = model(kind); sheet = np.full((N, N * len(views)), -1, int)
        for i, k in enumerate(views):
            r = render(M, 45 * k); g, names = compose(M, r, 'zu'); sheet[:, i * N:(i + 1) * N] = g
            line, nb = sheet_checks(kind, k, g, M, r); print(line, flush=True); fails += 1 if nb else 0; total += 1
        Image.fromarray(to_png(sheet, names)).save(os.path.join(out, f'guard_{kind}_{len(views)}dir_1x.png'))
        np.save(os.path.join(out, f'guard_{kind}_grid.npy'), sheet); grids[kind] = sheet
    # not recolours: the outline shape of every pair of types (the approved 卒 included) must differ in the south and east views
    zu = os.path.join(os.path.dirname(os.path.abspath(out)), 'px26', 'guard_zu_grid.npy')
    if len(views) == 8:
        if os.path.exists(zu): grids = dict(zu=np.load(zu), **grids)
        ks = list(grids)
        for a in range(len(ks)):
            for b in range(a + 1, len(ks)):
                d = []
                for v in (0, 2):
                    ma = grids[ks[a]][:, v * N:(v + 1) * N] >= 0; mb = grids[ks[b]][:, v * N:(v + 1) * N] >= 0
                    d.append(100 * (ma ^ mb).sum() / (ma | mb).sum())
                ok = min(d) >= CONFIG['DIFF_MIN']
                print(('PASS ' if ok else 'FAIL ') + f"shape {ks[a]} vs {ks[b]}: south {d[0]:.0f}%, east {d[1]:.0f}% of the joined outline differs (limit {CONFIG['DIFF_MIN']}%)")
                fails += 0 if ok else 1; total += 1
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(names))
    print(f"CHECKS {total - fails} of {total} PASS")
    return fails == 0

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else None
    kd = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    sys.exit(0 if main(sys.argv[1], v, kd) else 1)
