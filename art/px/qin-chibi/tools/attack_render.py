# Qin Chibi Court: attack animations for the approved parts-model characters (guards first; gold men and the tiger machine use the same frame tables).
# The approved scripts are imported and NOT edited. An attack is a table of key poses, each held for a number of milliseconds: the weapon turned and
# moved about the hand, the arms re-posed by two-bone IK to the new hand, the upper body leaned or twisted about the waist, the whole unit lunged.
# Every frame is rendered by the approved renderer and checked with the approved sheet checks. Timing: the frames before the strike add up to the
# game's own tell (index.html CONFIG windup), so what the player sees is what the game waits for.
# Run: python3 -I attack_render.py OUTDIR SUBJECT [views|checks]     SUBJECT = zu_thrust | nu_volley | dun_shove | wu_cut | che_charge
import sys, os, re, math, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champ_render import sph, cap
from move_loops import rigid, ik, gif as _gif

# ===== CONFIG =====
CONFIG = {
    # the game file whose windups set the tells (repo root index.html)
    'GAME': os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'index.html'),
    # check: the strike frame must differ from the tell's last frame in at least this share of the joined pixels in the side (east) view,
    # so the release reads at 1x (my pick), percent
    'STRIKE_DIFF_MIN': 10,
    # smear on the strike frame: radius at the hand end and at the tip, model units
    'SMEAR_R': (1.3, 0.5),
}
ORDER = ('south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west')

def game_windup(group, move):
    # the windup (tell) of a move as the game has it, read from index.html: the line "<move>: { ... windup: X" inside the named CONFIG block
    src = open(CONFIG['GAME'], encoding='utf-8').read(); i = src.index(group)
    m = re.search(r'\b' + move + r': \{[^}]*?windup: ([0-9.]+)', src[i:])
    return float(m.group(1))

def rotx(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def roty(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def move_parts(parts, names, R, frm, to):
    return [rigid(p, R, frm, to) if p[0] in names else p for p in parts]

# ---------- guards ----------
GUARD_BASE = {'zu': ('tread', 'wheel', 'axle', 'chassis', 'apron'), 'nu': ('tread', 'wheel', 'axle', 'chassis', 'apron'),
              'dun': ('tread', 'wheel', 'axle', 'chassis', 'apron'), 'wu': ('tread', 'wheel', 'axle', 'chassis', 'apron'),
              'che': ('tread', 'wheel', 'axle', 'scythe', 'chassis', 'carbox', 'rail', 'dash', 'ram', 'lance', 'tall', 'apron', 'parasol', 'pole', 'ge')}
# the approved arms of the guard types (guard_types_render.py model(), ARMS: right hand, right elbow, left hand, left elbow)
GUARD_ARMS = {'nu': ((-6.5, 23.8, 11.4), (-16.5, 24.5, 4.0), (6.0, 30.3, 13.2), (16.5, 27.0, 5.5)),
              'dun': ((-3.5, 25.0, 14.6), (-18.0, 25.5, 3.5), (11.0, 26.0, 13.0), (18.4, 26.0, 4.2)),
              'wu': ((-19.5, 30.0, 8.0), (-18.5, 24.0, 1.0), (14.5, 20.0, 6.5), (17.4, 24.5, 0.5)),
              'che': ((-5.5, 24.0, 9.6), (-16.5, 24.5, 3.0), (5.5, 24.0, 9.6), (16.5, 24.5, 3.0))}
HEAD = ('face', 'hair', 'nape', 'braid', 'crown', 'crownpin', 'crownband', 'tallplume', 'knot', 'knottie', 'ear', 'socket', 'eye', 'brow', 'nose', 'mouth',
        'chinseam', 'moustache', 'brim', 'cheek', 'crest', 'tuft')
# each move: the module, the kind, the weapon parts, the weapon tip at rest (for the smear), which hands follow the weapon, the game's CONFIG move name,
# and the key poses: ms, w = (slide along the shaft, rotate about x, about y, move x, y, z) of the weapon about the right hand, lean (deg forward),
# twist (deg about the vertical, + = turn toward its left), head (deg, the head turns back toward the front), lunge (z), tag
def guard_moves():
    R = -1
    return {
        # 卒 line thrust: the spear comes down level, slides through the hand to a two-thirds grip, is drawn back (the tell), then driven forward
        # thick: the level shaft is drawn 1.25 units thick instead of 0.95 (a level 0.95 shaft runs diagonally in the diagonal front views and broke
        # into single pixels, 32-36 % against the 32 % limit); the frames with the spear upright keep the approved shaft
        'zu_thrust': dict(kind='zu', wpn=r'spear(shaft|tassel|blade)$', tip=(R * 16.5, 79.0, 9.6), hands='R', move='thrust', smear=True, lean_shift=0.25,
                          smear_name='spearsmear',
                          thick=('spearshaft', (R * 16.5, 3.0, 6.5), (R * 16.5, 66.0, 9.0), 1.25, (9.0, 1.2, 'hub')), frames=[
            # (a 45-degree spear broke into single pixels, 34-37 %: the spear goes from upright to level in one step and back)
            (100, dict(w=(0, 0, 0, 0, 3, -2), lean=-3), 'windup'),
            (150, dict(w=(24, 86, 0, 0, 5, -6), lean=-6), 'windup'),
            (250, dict(w=(24, 88, 0, 0, 5, -8), lean=-9), 'windup'),
            (50, dict(w=(24, 90, 0, 0, 4, 1.5), lean=8, lunge=1.5), 'strike'),
            (120, dict(w=(24, 91, 0, 0, 4, 2.5), lean=9, lunge=1.5), 'hit'),
            (150, dict(w=(24, 86, 0, 0, 5, 0), lean=4, lunge=1), 'recover'),
            (120, dict(w=(0, 0, 0, 0, 2, 1), lean=1), 'recover'),
            (160, dict(), 'stand')]),
        # 弩手 volley: he turns side-on so the crossbow held across his body points ahead, leans back to lob the bolt (the tell), looses, kicks back
        'nu_volley': dict(kind='nu', wpn=r'(tiller|bow[ab]|bowtip[ab]|string|bolt)$', tip=None, hands='', move='volley', smear=False, frames=[
            (150, dict(twist=30, head=-12, lean=-3), 'windup'),
            (200, dict(twist=62, head=-30, lean=-8), 'windup'),
            (450, dict(twist=70, head=-34, lean=-11), 'windup'),
            (60, dict(twist=72, head=-34, lean=-18, loose=True), 'strike'),
            (120, dict(twist=68, head=-32, lean=-15, loose=True), 'hit'),
            (150, dict(twist=35, head=-15, lean=-5), 'recover'),
            (200, dict(), 'stand')]),
        # 盾 shove: shield pulled in and shoulder turned back (the tell), then the whole unit drives the shield forward
        'dun_shove': dict(kind='dun', wpn=r'shield(boss)?$', tip=None, hands='L', move='shove', smear=False, lean_shift=0.25, frames=[
            (150, dict(w=(0, 0, 0, 0, 0, -3), lean=-4, twist=10), 'windup'),
            (350, dict(w=(0, 0, 0, 0, -1, -5), lean=-8, twist=18), 'windup'),
            # the shield leads (owner 1 Dec: the shove read weakest from the side): at the strike he turns 25-30 degrees toward his right, so
            # the shield on his left arm swings out ahead of his body in the side views
            (50, dict(w=(0, 0, 0, 0, 1, 6), lean=12, twist=-25, lunge=5), 'strike'),
            (120, dict(w=(0, 0, 0, 0, 1, 7), lean=14, twist=-30, lunge=6), 'hit'),
            (150, dict(w=(0, 0, 0, 0, 0, 2), lean=4, lunge=2), 'recover'),
            (200, dict(), 'stand')]),
        # 伍长 cut: the raised sword goes up and back over the shoulder (the tell), then cuts down and forward
        # the sword's guard is renamed tallswordguard so the body-height check leaves it out with the sword (raised over the head it is not body)
        'wu_cut': dict(kind='wu', wpn=r'(tallsword|tallswordguard)$', tip=(R * 23.5, 58.0, 12.0), hands='R', move='cut', smear=True, lean_shift=0.25,
                       smear_name='tallsmear', rename={'swordguard': 'tallswordguard'}, frames=[
            (150, dict(hand=(R * 15.0, 40.0, 4.0), w=(0, -20, 0, 0, 0, 0)), 'windup'),
            (150, dict(hand=(R * 14.0, 45.0, 1.0), w=(0, -55, 0, 0, 0, 0), lean=-6), 'windup'),
            (200, dict(hand=(R * 14.0, 46.0, 0.0), w=(0, -70, 0, 0, 0, 0), lean=-8), 'windup'),
            (50, dict(hand=(R * 12.0, 30.0, 12.0), w=(0, 60, 0, 0, 0, 0), lean=10), 'strike'),
            (120, dict(hand=(R * 11.0, 25.0, 12.0), w=(0, 100, 0, 0, 0, 0), lean=14, lunge=3), 'hit'),
            (150, dict(hand=(R * 15.0, 28.0, 9.0), w=(0, 40, 0, 0, 0, 0), lean=5, lunge=1), 'recover'),
            (200, dict(), 'stand')]),
        # 车 line charge: the chariot rears on its back wheels and the driver leans back (the tell), then it drops and lunges with the ram level
        'che_charge': dict(kind='che', wpn=None, tip=None, hands='', move='charge', smear=False, lean_shift=0.25, frames=[
            (150, dict(pitch=-2, phase=0.0), 'windup'),
            (250, dict(pitch=-6, lean=-8, phase=1 / 6), 'windup'),
            (500, dict(pitch=-8, lean=-10, phase=2 / 6), 'windup'),
            (60, dict(pitch=2, lean=10, lunge=6, phase=3 / 6), 'strike'),
            (120, dict(pitch=2, lean=12, lunge=8, phase=4 / 6), 'hit'),
            (150, dict(lean=3, lunge=3, phase=5 / 6), 'recover'),
            (200, dict(), 'stand')]),
    }

def tip_at(spec, arms, off, pose):
    # where the weapon tip is in a pose (same placement as model_at: slide, turn about the hand, carry the hand)
    sl, ax, ay, tx, ty, tz = pose.get('w') or (0, 0, 0, 0, 0, 0)
    hand = np.array(arms[spec['hands'] or 'R'][2]) + off; R = roty(ay) @ rotx(ax)
    to = (np.array(pose['hand']) + off) if pose.get('hand') is not None else hand + (tx, ty, tz)
    return R @ (np.array(spec['tip']) + off + (0, -sl, 0) - hand) + to

def lerp(a, b, t, spec, arms, off, key):
    # in-between of two pose values (a missing weapon move = none; a missing hand = where the weapon move puts it)
    if key == 'w':
        a = np.array(a if a is not None else (0, 0, 0, 0, 0, 0), float); b = np.array(b if b is not None else (0, 0, 0, 0, 0, 0), float)
        return tuple(a + (b - a) * t)
    return None if (a is None and b is None) else tuple(np.array(a if a is not None else b, float) + (np.array(b if b is not None else a, float) - np.array(a if a is not None else b, float)) * t)

def guard_subject(name):
    spec = guard_moves()[name]; kind = spec['kind']
    if kind == 'zu':
        import guard_render as Mo
        base_model = lambda phase=None: Mo.model(phase=phase)
        arms = {'R': ((-13.6, 32.0, 0.0), (-17.4, 25.0, 1.0), (-16.5, 21.0, 7.5)), 'L': ((13.6, 32.0, 0.0), (17.4, 24.5, 0.5), (14.5, 20.0, 6.5))}
        upm = 'plate'; check = lambda k, g, M, r: Mo.sheet_checks('zu', k, g, M, r)
        still = os.path.join('px26', 'guard_8dir_1x.png')
    else:
        import guard_types_render as Mo
        base_model = lambda phase=None: Mo.model(kind, phase=phase)
        hr, er, hl, el = GUARD_ARMS[kind]
        arms = {'R': ((-13.6, 32.0, 0.0), er, hr), 'L': ((13.6, 32.0, 0.0), el, hl)}
        upm = 'robe' if kind == 'nu' else 'plate'; check = lambda k, g, M, r: Mo.sheet_checks(kind, k, g, M, r)
        still = None
    off = np.array([0.0, 1.0, -6.0]) if kind == 'che' else np.zeros(3)
    waist = np.array([0.0, 11.5, 0.0]) + off
    basenames = GUARD_BASE[kind]
    def model_at(pose):
        M = base_model(phase=pose.get('phase')); parts = M['parts']
        if not pose: return M
        # parts renamed so the approved checks read them as the weapon they belong to (the name changes nothing drawn)
        parts = [(spec['rename'].get(p[0], p[0]),) + tuple(p[1:]) for p in parts] if spec.get('rename') else parts
        hand_new = {}
        if spec['wpn']:
            names = {p[0] for p in parts if re.match(spec['wpn'], p[0])}
            sl, ax, ay, tx, ty, tz = pose.get('w', (0, 0, 0, 0, 0, 0))
            if spec.get('thick') and abs(ax) >= 60:
                tn, ta, tb, tr, (rg, rw, rm) = spec['thick']; ta = np.array(ta) + off; tb = np.array(tb) + off
                parts = [(p[0], cap(ta, tb, tr), p[2], Mo.rings(ta, tb, rg, rw, rm)) if p[0] == tn else p for p in parts]
            hand = np.array(arms[spec['hands'] or 'R'][2]) + off
            R = roty(ay) @ rotx(ax)
            to = (np.array(pose['hand']) + off) if 'hand' in pose else hand + (tx, ty, tz)
            # slide along the shaft first (the shaft moves down through the hand), then turn about the hand, then carry the hand to its new place
            parts = move_parts(parts, names, np.eye(3), (0.0, 0.0, 0.0), (0.0, -sl, 0.0))
            parts = move_parts(parts, names, R, hand, to)
            for t in spec['hands']: hand_new[t] = to
            if spec['smear'] and pose.get('smear_prev') is not None:
                # the smear follows the blade's path: tips of the weapon at in-between poses from the frame before to this one, joined by short
                # segments that thicken toward the blade. Named like the weapon (spear..., tall...) so the approved body-height check leaves it
                # out, as it leaves out the weapon.
                a, b = pose['smear_prev'], pose; K = 6; tips = []
                for t in np.linspace(0.0, 1.0, K):
                    tips.append(tip_at(spec, arms, off, {k: lerp(a.get(k), b.get(k), t, spec, arms, off, k) for k in ('w', 'hand')}))
                r0, r1 = CONFIG['SMEAR_R']
                for i in range(K - 1):
                    w0 = r1 + (r0 - r1) * i / (K - 1); w1 = r1 + (r0 - r1) * (i + 1) / (K - 1)
                    parts = parts + [(spec.get('smear_name', 'smear') + str(i), cap(tips[i], tips[i + 1], w0, w1), 'edge', None)]
        if pose.get('loose'):
            # the bolt is gone (it flies as an effect), the string has snapped forward along the tiller
            parts = [p for p in parts if p[0] != 'bolt']
            parts = move_parts(parts, {'string'}, np.eye(3), (0, 0, 0), (-2.0, -0.4, 1.2))
        # arms re-posed to the new hands: same bones, radii and materials as the approved arm
        for t, hn in hand_new.items():
            sh, el, hd = arms[t]; sh = np.array(sh) + off; l1 = np.linalg.norm(np.array(el) - np.array(sh[:3] - off)); l2 = np.linalg.norm(np.array(hd) - np.array(el))
            s = 1 if t == 'L' else -1
            e = ik(sh, hn, l1, l2, (s * 1.0, -0.4, -1.0))
            new = {'uparm' + t: (cap(sh, e, 3.0, 2.6), upm, None), 'elbow' + t: (sph(e, 2.6), 'hub', None),
                   'forearm' + t: (cap(e, hn, 2.7, 2.4), 'armor', Mo.rings(e, hn, 2.6, 0.8, 'cord')), 'hand' + t: (sph(hn, 2.8), 'plate', None)}
            parts = [(p[0],) + new[p[0]] if p[0] in new else p for p in parts]
        upper = {p[0] for p in parts if not p[0].startswith(basenames)}
        head = {p[0] for p in parts if re.sub(r'[LR]$', '', p[0]) in HEAD}
        if pose.get('head'): parts = move_parts(parts, head, roty(-pose['head']), waist, waist)
        if pose.get('twist'): parts = move_parts(parts, upper, roty(-pose['twist']), waist, waist)
        if pose.get('lean') and spec.get('lean_shift'):
            # lean drawn as a slide of the upper body (lean x lean_shift units forward): a rotation re-samples the lamellar and the face at an
            # angle and added about 3 % single pixels in the diagonal views (measured on the 卒)
            parts = move_parts(parts, upper, np.eye(3), (0, 0, 0), (0, 0, pose['lean'] * spec['lean_shift']))
        elif pose.get('lean'): parts = move_parts(parts, upper, rotx(pose['lean']), waist, waist)
        if pose.get('pitch'):
            rear = np.array([0.0, 2.0, -22.0])
            parts = [rigid(p, rotx(pose['pitch']), rear, rear) for p in parts]
        if pose.get('lunge'):
            parts = [rigid(p, np.eye(3), (0, 0, 0), (0, 0, pose['lunge'])) for p in parts]
        return dict(parts=parts, eyes=M.get('eyes', []))
    def compose(M, r): return Mo.compose(M, r, 'zu')
    return Mo, spec, model_at, check, compose, game_windup('GUARD', spec['move'])

def tidy_weapon(g, r, M, rx):
    # orphan merge on the weapon only (pixel-vfx bake rule): a weapon pixel with no same-colour neighbour takes the most common colour of its
    # weapon neighbours. A long thin shaft seen on the diagonal draws as a staircase of lone pixels; the body keeps its approved pixels.
    if not rx: return g
    keep = np.array([bool(re.match(rx, p[0])) or 'smear' in p[0] for p in M['parts']])
    sh = Mo_ground_shift(g, r); pid = np.roll(r['pid'], sh, axis=0); hit = np.roll(r['hit'], sh, axis=0)
    wp = hit & keep[np.clip(pid, 0, len(keep) - 1)]; N = g.shape[0]; out = g.copy()
    for y, x in zip(*np.where(wp & (g > 0))):
        nb = [g[y + dy, x + dx] for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)) if 0 <= y + dy < N and 0 <= x + dx < N]
        if g[y, x] in nb: continue
        ww = [g[y + dy, x + dx] for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))
              if 0 <= y + dy < N and 0 <= x + dx < N and wp[y + dy, x + dx] and g[y + dy, x + dx] > 0]
        if ww: out[y, x] = max(set(ww), key=ww.count)
    return out

def Mo_ground_shift(g, r):
    # how far compose rolled the render down to the ground row
    return int(np.where((g >= 0).any(1))[0].max() - np.where(r['hit'].any(1))[0].max() - 1)

# ---------- gold men (十二金人): slam and sweep for the approved bell bearer ('bell') and the eleven ----------
# Neither move lifts a fist over the head: the approved sheet check holds every frame to 172-198 px tall and inside the 224 px frame.
# slam (game: CONFIG giant.slam, a ring around itself) = a stomp: the right leg lifts and stamps, both fists are driven down, the body dips.
# sweep (giant.sweep, a line ahead) = the right arm and what it holds swing across the front, the body winding up to its right first.
# Loads hung from a fist keep hanging (they ride the fist without turning); held weapons and staffs turn with the fist.
# Pose keys: arm = (pitch, yaw) of the right arm about its shoulder (pitch - = forward and up, yaw - = out to its right, + = across to its left);
# arms = pitch of both arms; staff = (slide down through the fist, extra turn about x) for the right hand's staff; leg = (lift, forward) of the right
# leg block; rise = body up (+) or down (-); shift = body sideways (+ = toward its left leg); lean; twist; tag
GOLD_RIGHT = r'(mallet|mallethead|hammer|hammerhead|ladle|ladlebowl)$'
def gold_moves():
    return {
        'slam': [
            # the men without tall headgear stand 172-175 px, just over the 172 px minimum: a back-lean (seen from behind) or a deep impact dip
            # took them to 165-171 px (run 46453414630). So the wind-up rises with the lifted leg instead of leaning back, and the impact dips
            # 2 units with a small forward lean; the fists, the stamping leg and the dust effect carry the impact
            # NO leg lift (open question for the owner): the approved compose() puts each frame's lowest pixel on the ground row, and in the side
            # views the near foot draws about 17 px lower than the far one, so lifting the near foot 18 units dropped the whole giant about
            # 14 px (run 46453414630). The slam is the fists: up and forward, then driven down, the body rising and settling; the dust ring
            # effect carries the impact
            (200, dict(arms=-20, rise=1), 'windup'),
            # owner 1 Dec (the leans read small): the lean cannot grow (seen from the front it lowers the head, from behind it raises it, and
            # the men span the whole 172-198 px window), so the fists rise higher and are driven down harder instead
            # (a -70 wind-up tilted the staffs back off the frame, run 46515401901: the wind-up stays at -55, the drive down is harder)
            (300, dict(arms=-45, rise=2), 'windup'),
            (500, dict(arms=-55, rise=2), 'windup'),
            (60, dict(rise=0, arms=20, lean=3), 'strike'),
            (160, dict(arms=26, lean=3), 'hit'),
            (220, dict(arms=6, lean=2), 'recover'),
            (250, dict(), 'stand')],
        'sweep': [
            # staff = (0, extra turn): the staff keeps its approved grip and leans (extra turn + arm pitch) = 30 degrees forward of upright
            # (at 55-60 degrees the staffs, the halberd most, ran off the 224 px frame)
            # no back-lean in the wind-up (seen from behind it took the short-headed men under the 172 px minimum, run 46453414630)
            (200, dict(twist=-10, arm=(-15, -15)), 'windup'),
            # in the wind-up the staff stays upright (turned back by the arm's pitch): tilted and turned out to its right it ran off the frame
            # the raised fist slides up the shaft (the staff slides down through it by 18-22 units; the fist rises 28-33), so a raised staff
            # stands no taller than the approved still (the halberd stood 211 px) and its foot is lifted about 10 units off the floor
            # (a foot left on the floor ahead of the feet drew below the ground row: 199-201 px).
            # staff_ji: the halberd reaches 128 units above the fist; upright it stood 203-208 px in the west views and leaning 35-45 degrees
            # it ran off the frame in the front views, so it slides 40 units and leans 20 degrees (top about 187 units)
            (400, dict(twist=-12, arm=(-45, -18), staff=(18, 45), staff_ji=(48, 65)), 'windup'),
            (600, dict(twist=-15, arm=(-50, -22), staff=(22, 50), staff_ji=(48, 70)), 'windup'),
            # forward lean 4 degrees (6-7 took the chain man to 170-171 px seen from the front, run 46460380918)
            # owner 1 Dec (the leans read small): the body turns through further (twist 35-40, no effect on the height) and the arm swings wider
            (60, dict(twist=35, arm=(-50, 45), staff=(22, 80), staff_ji=(40, 80), lean=4), 'strike'),
            (160, dict(twist=40, arm=(-45, 60), staff=(18, 75), staff_ji=(40, 75), lean=4), 'hit'),
            (220, dict(twist=8, arm=(-20, 15), staff=(5, 50), staff_ji=(20, 50), lean=3), 'recover'),
            (250, dict(), 'stand')],
    }

def gold_subject(name):
    import gold_render as G
    import move_loops as ML
    _, man, mv = name.split('_')
    if man != 'bell': import gold_men_render as GM
    base_model = (lambda: GM.model(man)) if man != 'bell' else G.model
    LD = ML.GOLD_LOADS[man]
    legs = ('boot', 'toecap', 'heel', 'ankle', 'shin', 'greave', 'greaveridge', 'knee', 'kneeboss', 'kneepin', 'thigh')
    arm = lambda t: (rf'(uparm|elbow|elbowpin|vambrace|cuff|fist){t}$', rf'knuckle{t}\d$')
    SH = {'L': np.array([53.0, 136.0, 0.0]), 'R': np.array([-53.0, 136.0, 0.0])}
    hips = np.array([0.0, 60.0, 0.0])
    spec = dict(kind='gold', wpn=None, tip=None, hands='', move=mv, smear=False, frames=gold_moves()[mv],
                still=os.path.join('px27', 'goldman_awake_grid.npy') if man == 'bell' else os.path.join('px34', f'gold_{man}_grid.npy'))
    def side_of(nm, plant_names, hang):
        if any(re.match(rx, nm) for rx in arm('R')) or re.match(GOLD_RIGHT, nm) or nm in plant_names: return 'R'
        if any(re.match(rx, nm) for rx in arm('L')): return 'L'
        for names, pv in hang:
            if nm in names: return 'hR' if pv[0] < 0 else 'hL'
        return None
    def model_at(pose):
        M = base_model(); parts = M['parts']
        if not pose: return M
        plant_names = set(); staff_axis = []
        for rx, e0, a1 in LD['plant']:
            ns = {p[0] for p in parts if re.match(rx, p[0])}; plant_names |= ns; staff_axis.append((ns, np.array(e0), np.array(a1)))
        hang = [({p[0] for p in parts if re.match(rx, p[0])}, np.array(pv)) for rx, pv in LD['hang']]
        side = {p[0]: side_of(p[0], plant_names, hang) for p in parts}
        # arm turns about the shoulders
        RA = {'L': np.eye(3), 'R': np.eye(3)}
        if 'arms' in pose: RA = {'L': rotx(pose['arms']), 'R': rotx(pose['arms'])}
        if 'arm' in pose: RA['R'] = roty(pose['arm'][1]) @ rotx(pose['arm'][0])
        # staffs: slide down through the fist, an extra turn about the fist, then the arm's turn
        fistR = np.array((-58.0, 76.0, 15.0))
        if pose.get('staff'):
            sl, ex = pose['staff_ji'] if (man == 'ji' and 'staff_ji' in pose) else pose['staff']
            for ns, e0, a1 in staff_axis:
                parts = move_parts(parts, ns, np.eye(3), (0, 0, 0), (0, -sl, 0))
                parts = move_parts(parts, ns, rotx(ex), fistR, fistR)
        new = []
        for p in parts:
            s = side[p[0]]
            if s in ('L', 'R'): new.append(rigid(p, RA[s], SH[s], SH[s]))
            elif s in ('hL', 'hR'):
                # a hung load rides its fist without turning: carried by where the arm's turn puts its pivot
                t = 'L' if s == 'hL' else 'R'; pv = [pv for names, pv in hang if p[0] in names][0]
                new.append(rigid(p, np.eye(3), (0, 0, 0), RA[t] @ (pv - SH[t]) + SH[t] - pv))
            else: new.append(p)
        parts = new
        if pose.get('leg'):
            lf, fw = pose['leg']
            parts = [rigid(p, np.eye(3), (0, 0, 0), (0, lf, fw)) if (p[0][:-1] in legs and p[0][-1] == 'R') else p for p in parts]
        upper = {p[0] for p in parts if not (p[0][:-1] in legs and p[0][-1] in 'LR')}
        if pose.get('twist'): parts = move_parts(parts, upper, roty(pose['twist']), hips, hips)
        if pose.get('lean'): parts = move_parts(parts, upper, rotx(pose['lean']), hips, hips)
        if pose.get('rise') or pose.get('shift'):
            parts = move_parts(parts, upper, np.eye(3), (0, 0, 0), (pose.get('shift', 0), pose.get('rise', 0), 0))
        return dict(parts=parts, eyes=[])
    def check(k, g, M, r): return G.sheet_checks(name, k, g)
    def compose(M, r): return G.compose(M, r, 'awake')
    return G, spec, model_at, check, compose, game_windup('giant: {', mv)

# ---------- the tiger machine (Tiger Demon): claw, pounce, roar ----------
# The approved standing model (tiger_render.py, approved by the owner's 17:07 note) with its four legs rebuilt from new paw and body positions
# by the tiger's own two-bone IK and hock rule, with the approved radii, materials and rings. Body parts turn and move together (pitch about the
# middle of the back); the head turns about the neck; the jaw drops about its hinge. Game numbers: CONFIG MOVES claw, pounce, roar.
# Pose keys: pitch (deg, + = nose up), dy (body up/down), dz (whole tiger forward), paw = {leg: (dy, dz)} offsets of a paw from where it stands
# (leg = fL fR hL hR), head (deg, + = up), jaw (deg open), glow (throat core lit)
def tiger_moves():
    return {
        # claw (tell 0.45 s): the right forepaw rises high with the body rocked back, then rakes down and forward
        'claw': [
            (150, dict(pitch=4, paw={'fR': (16, 8)}, head=-3), 'windup'),
            (300, dict(pitch=9, dy=2, paw={'fR': (30, 14)}, head=-6, jaw=10), 'windup'),
            # no lunge inside the cell: the standing tiger is already 116 of the 128 px wide from the side (a 2-8 unit lunge ran off the cell);
            # the game moves the tiger itself
            (50, dict(pitch=-2, paw={'fR': (10, 26)}, head=2, jaw=18), 'strike'),
            (120, dict(pitch=-3, paw={'fR': (0, 22)}, head=0, jaw=12), 'hit'),
            (150, dict(pitch=-1, paw={'fR': (0, 10)}, jaw=4), 'recover'),
            (200, dict(), 'stand')],
        # pounce (tell 0.5 s, then a 0.18 s dash in the game): crouches low and gathers its hind legs, then stretches out, forepaws reaching
        'pounce': [
            (150, dict(dy=-3, pitch=-2, paw={'hL': (0, 3), 'hR': (0, 3)}), 'windup'),
            (350, dict(dy=-7, pitch=-4, head=-6, paw={'hL': (0, 6), 'hR': (0, 6), 'fL': (0, -2), 'fR': (0, -2)}, jaw=6), 'windup'),
            (60, dict(dy=2, pitch=3, head=4, jaw=16, paw={'fL': (8, 14), 'fR': (6, 12), 'hL': (0, -10), 'hR': (2, -12)}), 'strike'),
            (120, dict(dy=-2, pitch=-2, jaw=12, paw={'fL': (0, 14), 'fR': (0, 12), 'hL': (0, -4), 'hR': (0, -6)}), 'hit'),
            (150, dict(dy=-1, jaw=4, paw={'fL': (0, 6), 'fR': (0, 6)}), 'recover'),
            (200, dict(), 'stand')],
        # roar (tell 0.7 s): draws in with the head low, rears its chest with the head lifting and the jaw opening, then roars forward with the
        # throat core lit (the game's slow ring)
        'roar': [
            (200, dict(pitch=-2, head=-8, jaw=4), 'windup'),
            (500, dict(pitch=7, dy=2, head=22, jaw=20), 'windup'),
            (80, dict(pitch=-2, head=-6, jaw=36, glow=True), 'strike'),
            (300, dict(pitch=-3, head=-8, jaw=36, glow=True), 'hit'),
            (200, dict(pitch=-1, head=-2, jaw=10), 'recover'),
            (200, dict(), 'stand')],
    }

def tiger_subject(name):
    import tiger_render as T
    mv = name.split('_')[1]; C = T.CONFIG; PZ = T.POSES['stand']
    F, Hd = PZ['front'], PZ['hind']; D = C['WALK_DUTY']; Tz = C['WALK_STRIDE'] * D
    offs = {('L', 'h'): 0.0, ('L', 'f'): 0.25, ('R', 'h'): 0.5, ('R', 'f'): 0.75}
    def stand_z(tag, leg):
        # where each paw stands in the approved standing pose (the walk at STAND_PHASE with every paw planted)
        u = (C['STAND_PHASE'] + offs[(tag, leg)]) % 1.0
        return (F['paw'][2] - 1.5 if leg == 'f' else Hd['paw'][2]) + Tz * (0.5 - u)
    def tik(a, c, l1, l2, bend):
        dz, dy = c[2] - a[2], c[1] - a[1]; d = min(math.hypot(dz, dy), l1 + l2 - 0.05)
        base = math.atan2(dy, dz); al = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
        cands = [(a[2] + l1 * math.cos(base + sg * al), a[1] + l1 * math.sin(base + sg * al)) for sg in (1, -1)]
        z, y = max(cands, key=lambda q: bend * q[0]); return ((a[0] + c[0]) / 2, y, z)
    legnames = ('fup', 'felbow', 'flow', 'fpaw', 'fclaw', 'hthigh', 'hknee', 'hshank', 'hhock', 'hcannon', 'hpaw', 'hclaw')
    HEAD = r'(skull|forehead|ruff[LR]|muzzle|lip|nose|mouth|jaw|chin|ear[LR]|earin[LR]|socket[LR]|eye[LR]|brow[LR]|cheekbar[LR]|fang[LR]|lowfang[LR])$'
    JAW = r'(jaw|chin|lowfang[LR])$'
    spec = dict(kind='tiger', wpn=None, tip=None, hands='', move=mv, smear=False, frames=tiger_moves()[mv],
                still=os.path.join('px25', 'tiger_awake_8dir_1x.png'))
    flat = lambda p: (0,) + tuple(p[1:])
    def legs(pitch, dy, dz, paw):
        # the four legs: tops ride the body (turned about the back's middle, moved), paws where the pose puts them, joints by the tiger's IK
        P = []; piv = np.array([0.0, 36.0, 0.0]); R = rotx(-pitch)
        for s, tag in ((1, 'L'), (-1, 'R')):
            m = lambda p: np.array((s * p[0], p[1], p[2]), float)
            ft = R @ (m(F['top']) - piv) + piv + (0, dy, dz); ht = R @ (m(Hd['top']) - piv) + piv + (0, dy, dz)
            fy, fz = paw.get('f' + tag, (0, 0)); hy, hz = paw.get('h' + tag, (0, 0))
            zf = stand_z(tag, 'f') + fz + dz; zh = stand_z(tag, 'h') + hz + dz
            fp = (s * F['paw'][0], F['paw'][1] + fy, zf); fw = (s * F['wrist'][0], F['wrist'][1] + fy, zf - 3.0)
            fe = tik(ft, fw, *C['LEG_FORE'], bend=-1); fe = (s * F['elbow'][0], fe[1], fe[2])
            hp = (s * Hd['paw'][0], Hd['paw'][1] + hy, zh); ha = (s * Hd['ankle'][0], Hd['ankle'][1] + hy, zh - 3.5)
            uy, uz = ht[1] - ha[1], ht[2] - ha[2]; n = math.hypot(uy, uz); ddy, ddz = uy / n, uz / n - C['HOCK_BACK']; n = math.hypot(ddy, ddz)
            hh = (s * Hd['hock'][0], ha[1] + C['HOCK_LEN'] * ddy / n, ha[2] + C['HOCK_LEN'] * ddz / n)
            hk = tik(ht, hh, *C['LEG_HIND'], bend=1); hk = (s * Hd['knee'][0], hk[1], hk[2])
            ft, ht = tuple(ft), tuple(ht)
            P += [('fup' + tag, cap(ft, fe, 6.6, 4.4), 'plate', T.rings(flat(ft), flat(fe), 5, 1.3, 'inlay')), ('felbow' + tag, sph(fe, 4.0), 'hub', None),
                  ('flow' + tag, cap(fe, fw, 4.0, 3.4), 'plate', T.rings(flat(fe), flat(fw), 4.5, 1.1, 'core')), ('fpaw' + tag, ell_(fp, (5.8, 3.3, 7.0)), 'plate', None)]
            for c in (-3.2, 0, 3.2):
                P.append(('fclaw%s%d' % (tag, c * 10), cap((fp[0] + c, fp[1] - 0.6, fp[2] + 6.0), (fp[0] + c, fp[1] - 2.4, fp[2] + 9.6), 1.2, 0.4), 'edge', None))
            P += [('hthigh' + tag, cap(ht, hk, 7.8, 4.6), 'plate', T.rings(flat(ht), flat(hk), 5.5, 1.4, 'inlay')), ('hknee' + tag, sph(hk, 3.8), 'hub', None),
                  ('hshank' + tag, cap(hk, hh, 3.9, 3.1), 'plate', T.rings(flat(hk), flat(hh), 4.5, 1.0, 'core')), ('hhock' + tag, sph(hh, 3.3), 'hub', None),
                  ('hcannon' + tag, cap(hh, ha, 3.0, 3.1), 'plate', None), ('hpaw' + tag, ell_(hp, (5.6, 3.3, 6.8)), 'plate', None)]
            for c in (-3.0, 0, 3.0):
                P.append(('hclaw%s%d' % (tag, c * 10), cap((hp[0] + c, hp[1] - 0.6, hp[2] + 5.8), (hp[0] + c, hp[1] - 2.4, hp[2] + 9.4), 1.2, 0.4), 'edge', None))
        return P
    def model_at(pose):
        M = T.model('stand')
        if not pose: return M
        pitch, dy, dz = pose.get('pitch', 0.0), pose.get('dy', 0.0), pose.get('dz', 0.0); lift = PZ['lift']
        new = {p[0]: p for p in legs(pitch, dy, dz, pose.get('paw', {}))}
        parts = [new.get(p[0], p) if p[0].startswith(legnames) and p[0] != 'tailblade' else p for p in M['parts']]
        body = {p[0] for p in parts if not p[0].startswith(legnames)}
        head = {p[0] for p in parts if re.match(HEAD, p[0])}; jaw = {p[0] for p in parts if re.match(JAW, p[0])}
        if pose.get('jaw'):
            hinge = np.array([0.0, 37.0 + lift, 44.5]); parts = move_parts(parts, jaw, rotx(pose['jaw']), hinge, hinge)
        if pose.get('head'):
            neck = np.array([0.0, 42.0 + lift, 37.0]); parts = move_parts(parts, head, rotx(-pose['head']), neck, neck)
        if pose.get('glow'): parts = [(p[0], p[1], 'eye', p[3]) if p[0] == 'throat' else p for p in parts]
        piv = np.array([0.0, 36.0 + lift, 0.0])
        parts = move_parts(parts, body, rotx(-pitch), piv, piv + (0, dy, dz))
        return dict(parts=parts, eyes=M.get('eyes', []))
    def check(k, g, M, r): return T.sheet_checks(name, k, g)
    def compose(M, r): return T.compose(M, r, 'awake')
    return T, spec, model_at, check, compose, game_windup('MOVES', mv)

def ell_(c, r):
    from champ_render import ell
    return ell(c, r)

def main(out, name, views=None):
    Mo, spec, model_at, check, compose, tell = (gold_subject if name.startswith('gold_') else tiger_subject if name.startswith('tiger_') else guard_subject)(name)
    N = Mo.CONFIG['FRAME']; F = len(spec['frames']); only_checks = views == 'checks'
    views = list(range(8)) if (views is None or only_checks) else views
    out = os.path.join(out, name); os.makedirs(out, exist_ok=True)
    sheet = np.full((N * len(views), N * F), -1, int); bad = 0; names = None; lines = []; prev_tip = None
    # the smear on the strike frame follows the blade from its pose on the frame before
    poses = []; prev = {}
    for ms, pose, tag in spec['frames']:
        pose = dict(pose)
        if tag == 'strike' and spec['smear']: pose['smear_prev'] = prev
        prev = {k: v for k, v in pose.items() if k != 'smear_prev'}
        poses.append(pose)
    for f, pose in enumerate(poses):
        M = model_at(dict(pose))
        for i, k in enumerate(views):
            r = Mo.render(M, 45 * k); g, names = compose(M, r)
            if pose: g = tidy_weapon(g, r, M, spec['wpn'])
            sheet[i * N:(i + 1) * N, f * N:(f + 1) * N] = g
            line, nb = check(k, g, M, r)
            if nb: bad += 1; print(f'frame {f}: ' + line, flush=True)
    total = F * len(views); res = []
    res.append((bad == 0, f"{name} frames: {total - bad} of {total} pass the approved sheet's checks ({F} frames x {len(views)} directions)"))
    tags = [t for _, _, t in spec['frames']]; si = tags.index('strike'); wms = sum(ms for ms, _, _ in spec['frames'][:si])
    res.append((abs(wms - 1000 * tell) < 1 and wms >= 400, f"{name} tell: the frames before the strike last {wms} ms; the game's {spec['move']} windup is {tell:.2f} s (index.html); fairness floor 400 ms"))
    if 2 in views:
        e = views.index(2); a = sheet[e * N:(e + 1) * N, (si - 1) * N:si * N]; b = sheet[e * N:(e + 1) * N, si * N:(si + 1) * N]
        d = 100 * (a != b).sum() / ((a >= 0) | (b >= 0)).sum()
        res.append((d >= CONFIG['STRIKE_DIFF_MIN'], f"{name} strike reads: {d:.0f} % of the side view changes from the tell's last frame to the strike (min {CONFIG['STRIKE_DIFF_MIN']} %)"))
    # the last frame is the approved standing sprite, pixel for pixel, so the attack returns to idle without a jump
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'); ref = None
    refs = ([os.path.join(base, spec['still'])] if spec.get('still') else
            [os.path.join(base, 'px26', 'guard_zu_grid.npy')] if spec['kind'] == 'zu' else [os.path.join(base, 'px31', f"guard_{spec['kind']}_grid.npy")])
    for p in refs:
        if os.path.exists(p): ref = np.load(p) if p.endswith('.npy') else np.array(Image.open(p).convert('RGBA'))
    if ref is not None and len(views) == 8:
        last = np.hstack([sheet[i * N:(i + 1) * N, (F - 1) * N:F * N] for i in range(8)])
        # a saved grid is compared index for index; an approved PNG sheet colour for colour
        if ref.ndim == 3: last = Mo.to_png(last, names)
        same = last.shape == ref.shape and bool((last == ref).all())
        res.append((same, f"{name} returns: the last frame equals the approved standing sheet in all 8 directions: {same}"))
    for ok, line in res: print(('PASS ' if ok else 'FAIL ') + line, flush=True)
    meta = dict(frame=N, ground=Mo.CONFIG['GROUND'], rows=[ORDER[k] for k in views], ms=[ms for ms, _, _ in spec['frames']], tags=tags,
                strike=si, tell_s=tell, note='frame anchor = column (N-1)/2 at the ground row; rows = directions, columns = frames')
    open(os.path.join(out, f'{name}.json'), 'w').write(json.dumps(meta, ensure_ascii=False, indent=1))
    np.save(os.path.join(out, f'{name}_grid.npy'), sheet.astype(np.int16)); open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(names))
    png = Mo.to_png(sheet, names); Image.fromarray(png).save(os.path.join(out, f'{name}_{len(views)}dir_1x.png'))
    cell = lambda i, f: png[i * N:(i + 1) * N, f * N:(f + 1) * N]
    ms = [m for m, _, _ in spec['frames']]
    if 2 in views:
        e = views.index(2); sc = 4 if N <= 128 else 2
        gif_ms([cell(e, f) for f in range(F)], os.path.join(out, f'{name}-east-{sc}x.gif'), ms, sc)
    if len(views) == 8:
        sc2 = 2 if N <= 128 else 1
        gif_ms([np.vstack([np.hstack([cell(i, f) for i in row]) for row in ((0, 1, 2, 3), (4, 5, 6, 7))]) for f in range(F)], os.path.join(out, f'{name}-8dir-{sc2}x.gif'), ms, sc2)
    n_ok = sum(ok for ok, _ in res)
    print(f"ATTACK CHECKS {n_ok} of {len(res)} PASS")
    return n_ok == len(res)

def gif_ms(frames, path, ms, scale):
    # the shared exact-palette writer (move_loops.gif); a GIF whose decoded frames differ from the sheet stops the run
    if not _gif(frames, path, ms, scale): raise SystemExit(f'GIF colours differ from the sheet: {path}')

if __name__ == '__main__':
    v = None
    if len(sys.argv) > 3: v = 'checks' if sys.argv[3] == 'checks' else [int(x) for x in sys.argv[3].split(',')]
    sys.exit(0 if main(sys.argv[1], sys.argv[2], v) else 1)
