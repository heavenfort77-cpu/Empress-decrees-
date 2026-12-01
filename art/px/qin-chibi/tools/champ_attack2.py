# Qin Chibi Court: the other eight champions' basic attacks in all 8 directions (owner 1 Dec 09:24 "do up on rest of characters as
# well", after 法甲's attack was approved 08:20). Frames add up to each kit's attack interval in index.html (CONFIG.KITS.<kit>.attack).
#  - Champions built by champ_kit2.py (儒 阴阳 杂 名 纵横 农): the weapon layers are taken out before they are stamped on the body
#    (champ_kit2.build xform hook) and posed per frame: a swing turns the weapon about the hand in the vertical plane of the facing
#    (an affine read of the layer, 4x4 samples per pixel, most common colour); a throw or cast moves the orb or wheel off the hand and
#    hides it once released; the bow is pushed and an arrow is nocked. The body's head and chest rows lean (the run's row-shift lean).
#    Then the same outline pass as the standing sprite (champ_kit2.finish), so the stand frame equals the approved standing sheet.
#  - 儒's close cut: 法甲's approved route (champ_attack.view_frames) on 儒's body (法's body recoloured), his bow laid back on.
#  - 墨 and 道 (their own PixelLab sprites): the body leans and recoils; 墨's bolt is a projectile sprite, 道's open-hand strike throws a
#    water wave drawn as an effect sheet over the frames.
#  - Projectiles (bolt, arrow, token, orbs, wheel) are their own small sheets: the game moves them from the release point in each json.
# Run: python3 -I champ_attack2.py OUTDIR [names]      names: ru_cut ru_shot yy_dark yy_light za ming zh nong mo dao
import sys, os, re, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import champ_kit2 as K2
import champ_attack as CA
from move_loops import gif

HERE = os.path.dirname(os.path.abspath(__file__))
# ===== CONFIG =====
CONFIG = {
    # the game file whose kit attack intervals set each attack's length
    'GAME': os.path.join(HERE, '..', '..', '..', '..', 'index.html'),
    # the champions' base sprites (PixelLab) and builder bases
    'BASES': os.path.join(HERE, 'kit_bases'),
    # chest rows below the chin row that lean with the chest (the head rows are 0 to the chin row)
    'CHEST_ROWS': 12,
    # swing: ground depth scale of a 3D forward move on screen (24 of 36 px per metre); a weapon seen end-on keeps at least this share
    'K_GROUND': 0.667, 'DET_MIN': 0.25,
    # a swung weapon goes in front of the body (facing the camera) or behind it (facing away) past this angle, degrees
    'SWING_DEPTH_AT': 60,
    # seen from the front or back a swing toward or away from the camera hardly reads: there it turns toward the weapon hand's side,
    # tipped this much toward the facing (as 法甲's north views cut on the sword side)
    'FRONT_SWING_TIP': 0.35,
    # the drawn arm: shoulder = this share of the way from the body's centre to the hand, at this many rows under the chin; the painted
    # arm is erased within ERASE_R pixels of the shoulder-hand line, only when the hand is at least ERASE_MIN_SIDE pixels off centre
    'SHOULDER_K': 0.7, 'SHOULDER_ROW': 7, 'ERASE_R': 4.0, 'ERASE_MIN_SIDE': 5,
    # seen from the front or back the arm reaches toward the camera (or away) more than to the side: (side, facing) weights (a
    # sideways reach carried the wide champions' items off the frame)
    'FRONT_ARM': (0.6, 1.0),
    # smear on a swing's strike frame: band width across the tip's path, pixels
    'SMEAR_W': 3,
    # check: the strike frame must change at least this share of the side view's pixels against the frame before (my pick), percent
    'STRIKE_DIFF_MIN': 10,
    # projectile cells, pixels (24 was too small for an orb with its trail)
    'PROJ_CELL': 32,
    # 道's water wave colours: the court water-blue ramp approved on the guards (dark, mid #2ea8e8, light)
    'WATER': [(20, 62, 110), (46, 168, 232), (186, 232, 250)],
    # preview: metres to pixels along x, projectile speed when the kit gives none (m/s, a GUESS for the preview only)
    'PX_M': 36, 'PREVIEW_SPEED': 16,
}

# frames: (ms, tag, lean (head, chest) toward the facing in pixels, dip (head, chest) in pixels, weapon pose)
# weapon pose: swing a = degrees about the hand in the facing's vertical plane (0 = as held, + = forward and down), smear = arc on
# this frame; move = (along the facing, up) pixels for the released item; hide = the item has left the hand; nock = arrow on the bow
CHAMPS = {
    # 农 耒 plough-hoe: raised back, chopped down in front (kit nong, 0.8 s)
    'nong': dict(kit='nong', name='农', how='swing', frames=[
        (300, 'windup', (-1, -1), (0, 0), dict(a=-35)), (60, 'strike', (2, 1), (1, 0), dict(a=80, smear=True)),
        (160, 'hit', (2, 1), (1, 1), dict(a=125)), (160, 'recover', (1, 0), (0, 0), dict(a=40)), (120, 'stand', (0, 0), (0, 0), {})]),
    # 纵横 符节 token shot: the envoy's staff levelled at the target, the token leaves its tip (kit zongheng, 0.8 s)
    'zh': dict(kit='zongheng', name='纵横', how='swing', proj='token', frames=[
        (220, 'windup', (-1, -1), (0, 0), dict(a=-20)), (60, 'strike', (2, 1), (0, 0), dict(a=75, release=True)),
        (200, 'hit', (1, 1), (0, 0), dict(a=75)), (200, 'recover', (0, 0), (0, 0), dict(a=35)), (120, 'stand', (0, 0), (0, 0), {})]),
    # The casting, throwing and bow arm (owner 1 Dec 09:53: the arms are painted into the bodies, so the items moved only a few
    # pixels): arm = (forward, up, reach) is drawn from the shoulder in the champion's own sleeve and skin colours, the item rides in
    # its hand; the painted arm is erased where it hangs outside the torso.
    # 杂 议 orb: raised, thrust out and released (kit za, 0.8 s)
    'za': dict(kit='za', name='杂', how='move', item='R', proj='orb', frames=[
        (250, 'windup', (-1, -1), (0, 0), dict(arm=(-0.2, 1.0, 0.85))), (60, 'strike', (2, 1), (0, 0), dict(arm=(1.0, 0.35, 1.0), release=True)),
        (200, 'hit', (2, 1), (0, 0), dict(arm=(1.0, 0.2, 1.0), hide=True)), (170, 'recover', (1, 0), (0, 0), dict(arm=(0.5, -0.7, 0.9), hide=True)), (120, 'stand', (0, 0), (0, 0), {})]),
    # 阴阳 两仪: the dark orb (右, 阴) and the light orb (左, 阳) in turn (kit yinyang, 1.0 s)
    'yy_dark': dict(kit='yinyang', name='阴阳 阴', how='move', item='R', proj='orb', tone='dark', frames=[
        (300, 'windup', (-1, -1), (0, 0), dict(arm=(-0.2, 1.0, 0.85))), (80, 'strike', (2, 1), (0, 0), dict(arm=(1.0, 0.35, 1.0), release=True)),
        (250, 'hit', (2, 1), (0, 0), dict(arm=(1.0, 0.2, 1.0), hide=True)), (220, 'recover', (1, 0), (0, 0), dict(arm=(0.5, -0.7, 0.9), hide=True)), (150, 'stand', (0, 0), (0, 0), {})]),
    'yy_light': dict(kit='yinyang', name='阴阳 阳', how='move', item='L', proj='orb', tone='light', frames=[
        (300, 'windup', (-1, -1), (0, 0), dict(arm=(-0.2, 1.0, 0.85))), (80, 'strike', (2, 1), (0, 0), dict(arm=(1.0, 0.35, 1.0), release=True)),
        (250, 'hit', (2, 1), (0, 0), dict(arm=(1.0, 0.2, 1.0), hide=True)), (220, 'recover', (1, 0), (0, 0), dict(arm=(0.5, -0.7, 0.9), hide=True)), (150, 'stand', (0, 0), (0, 0), {})]),
    # 名 轮不蹍地 wheel: drawn back, thrown, caught on the stand frame (kit ming, 1.0 s; the wheel's flight out and back is the game's)
    'ming': dict(kit='ming', name='名', how='move', item='R', proj='wheel', frames=[
        (300, 'windup', (-1, -1), (0, 0), dict(arm=(-1.0, 0.4, 0.95))), (80, 'strike', (2, 1), (0, 0), dict(arm=(1.0, 0.3, 1.0), release=True)),
        (250, 'hit', (2, 1), (0, 0), dict(arm=(1.0, 0.0, 1.0), hide=True)), (220, 'recover', (1, 0), (0, 0), dict(arm=(0.4, -0.8, 0.9), hide=True)), (150, 'stand', (0, 0), (0, 0), {})]),
    # 儒 射 arrow (beyond closeR): the bow held out at arm's length with an arrow nocked, loosed (kit ru, 0.8 s; owner 09:53: the bow
    # was hidden behind him from the side)
    'ru_shot': dict(kit='ru', name='儒 射', how='bow', item='L', proj='arrow', frames=[
        (280, 'windup', (-1, -1), (0, 0), dict(arm=(1.0, 0.35, 1.0), nock=True)), (60, 'strike', (1, 0), (0, 0), dict(arm=(1.0, 0.35, 1.0), release=True)),
        (180, 'hit', (1, 0), (0, 0), dict(arm=(1.0, 0.3, 1.0))), (160, 'recover', (0, 0), (0, 0), dict(arm=(0.5, -0.4, 0.9))), (120, 'stand', (0, 0), (0, 0), {})]),
    # 儒 佩剑 cut (within closeR): 法甲's approved cut on 儒's body (kit ru, 0.8 s; frames are CA.CHAMPS['fa']'s)
    'ru_cut': dict(kit='ru', name='儒 剑', how='cut', item='L'),
    # 墨 连弩 repeating crossbow: braced, loosed with a kick back (kit mo, 0.6 s); the bolt is a projectile sprite
    # (his crossbow sits at chest height: only the rows down to chin + 6 lean (8 split it in the east view); the head dips with
    # the chest, never less, or a row opens between them)
    # (owner 09:53: the recoil was small: a 3 px kick and a muzzle flash at the crossbow's front)
    'mo': dict(kit='mo', name='墨', how='base', base='mo', proj='bolt', chest_rows=6, effect='flash', frames=[
        (180, 'windup', (1, 1), (1, 1), {}), (50, 'strike', (-3, -2), (0, 0), dict(release=True)),
        (150, 'hit', (-1, -1), (0, 0), {}), (130, 'recover', (-1, 0), (0, 0), {}), (90, 'stand', (0, 0), (0, 0), {})]),
    # 道 水 open-hand strike: gathered, pushed out, a water wave rolls off the palm (kit dao, 0.8 s)
    'dao': dict(kit='dao', name='道', how='base', base='dao', effect='wave', frames=[
        (250, 'windup', (-1, -1), (1, 1), {}), (60, 'strike', (3, 2), (0, 0), dict(release=True)),
        (200, 'hit', (3, 2), (0, 0), {}), (170, 'recover', (1, 1), (0, 0), {}), (120, 'stand', (0, 0), (0, 0), {})]),
}
# which champ_kit2 character carries each champion (mo and dao: the builder character on the same body gives the hand points)
BUILD = {'nong': 'nong', 'zh': 'zh', 'za': 'za', 'yy_dark': 'yy', 'yy_light': 'yy', 'ming': 'ming', 'ru_shot': 'ru', 'ru_cut': 'ru', 'mo': 'nong', 'dao': 'yy'}

def kit_attack(kit):
    src = open(CONFIG['GAME'], encoding='utf-8').read(); i = src.index('KITS: {'); j = src.index('\n    ' + kit + ': {', i)
    m = re.search(r'attack: \{[^}]*\}', src[j:]).group(0)
    g = lambda k: (float(re.search(k + r': ([0-9.]+)', m).group(1)) if re.search(k + r': ([0-9.]+)', m) else None)
    return dict(interval=g('interval'), speed=g('speed'), range=g('range'))

_bases = None
def bases():
    global _bases
    if _bases is None:
        K2.FOLDER.update(eval(open(os.path.join(CONFIG['BASES'], 'bases.txt')).read())); _bases = {k: K2.Base(k, CONFIG['BASES']) for k in K2.FOLDER}
    return _bases

def parts(name, k):
    # the champion without weapons (stacked, before the outline pass), its weapon layers, the pose numbers, and the standing sprite
    cap = {}
    def xf(front, back, ctx): cap.update(front=front.copy(), back=back.copy(), ctx=ctx); return K2.layer(), K2.layer()
    raw, B, hd = K2.build(bases(), name, k, xform=xf, raw=True); full, _ = K2.build(bases(), name, k)
    return raw, B, hd, cap['front'], cap['back'], cap['ctx'], full

def stack(*layers):
    out = K2.layer()
    for l in layers: K2.stamp(out, l)
    return out

def lean_rows(img, chin, lh, lc, dh=0, dc=0, rows=None):
    # head rows 0..chin move (lh, dh), chest rows chin+1..chin+rows move (lc, dc); the rows below stay
    out = img.copy(); r1 = chin + (rows or CONFIG['CHEST_ROWS']); out[:r1 + 1] = 0
    D.shift_rows(img, out, chin + 1, r1, lc, dc); D.shift_rows(img, out, 0, chin, lh, dh)
    return out

def comps(L):
    a = L[..., 3] > 0; lab = np.zeros(a.shape, int); n = 0
    for y0, x0 in zip(*np.where(a)):
        if lab[y0, x0]: continue
        n += 1; st = [(y0, x0)]; lab[y0, x0] = n
        while st:
            y, x = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < 64 and 0 <= xx < 64 and a[yy, xx] and not lab[yy, xx]: lab[yy, xx] = n; st.append((yy, xx))
    return lab, n

def pick(L, hand):
    # the item nearest the hand (its connected piece in the layer): mask
    lab, n = comps(L)
    if n == 0: return np.zeros(L.shape[:2], bool)
    best = min(range(1, n + 1), key=lambda i: np.hypot(*(np.array(np.where(lab == i)).mean(1)[::-1] - np.array(hand[:2]))))
    return lab == best

SUB = [(i + 0.5) / 4 - 0.5 for i in range(4)]
def warp(L, inv):
    # read layer L through inv (output pixel centre -> source point), 4x4 samples per pixel, most common colour, kept if 8 of 16 hit
    out = K2.layer(); a = L[..., 3] > 0
    if not a.any(): return out
    for y in range(1, 63):
        for x in range(1, 63):
            votes = {}; hits = 0
            for sy in SUB:
                for sx in SUB:
                    px, py = inv(x + 0.5 + sx, y + 0.5 + sy); ix, iy = int(math.floor(px)), int(math.floor(py))
                    if 0 <= ix < 64 and 0 <= iy < 64 and a[iy, ix]:
                        c = tuple(int(v) for v in L[iy, ix]); votes[c] = votes.get(c, 0) + 1; hits += 1
            if hits >= 8: out[y, x] = max(votes, key=votes.get)
    return out

def swing_coef(a_deg, f):
    # screen offset (dx, dy) of a weapon point from the hand -> (dx + b*dy, c*dy) for a turn of a degrees in the facing's vertical plane
    a = math.radians(a_deg); fs = np.array(f, float) / np.linalg.norm(f)
    b = -math.sin(a) * fs[0]; c = math.cos(a) - CONFIG['K_GROUND'] * fs[1] * math.sin(a)
    if abs(c) < CONFIG['DET_MIN']: c = CONFIG['DET_MIN'] * (1 if c >= 0 else -1)
    return b, c

def wline(img, p0, p1, w, ramp):
    # champ_kit2.line, with the width laid across the line's minor axis (a level staff stays 2 px thick; a steep one is drawn exactly
    # as champ_kit2.line draws it)
    n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1])) * 2) + 1; steep = abs(p1[1] - p0[1]) >= abs(p1[0] - p0[0])
    for i in range(n + 1):
        t = i / n; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        for k in range(w):
            ti = len(ramp) - 2 - k * 2 if w > 1 else len(ramp) - 3; c = ramp[max(0, min(len(ramp) - 1, ti))]
            if steep: K2.put(img, x + k - w // 2, y, c)
            else: K2.put(img, x, y + k - w // 2, c)

def redraw(kind, ctx, side, a_deg, f, smear_from=None):
    # the swung weapon drawn again from champ_kit2.build's own numbers (weapons 'hoe' and 'staff', lines 343-349 there), each point
    # moved by the swing; a = 0 gives the standing weapon pixel for pixel (checked). Returns the inked layer and the tip's new place.
    hxp, hyp, dep = ctx['hands'][side]; out = ctx['rx'] if side == 'R' else -ctx['rx']; fx = ctx['fx']; ground = ctx['ground']; R = K2.RAMPS
    b, c = swing_coef(a_deg, f); h = (hxp, hyp)
    M = lambda P, b=b, c=c: (h[0] + (P[0] - h[0]) + b * (P[1] - h[1]), h[1] + c * (P[1] - h[1]))
    p = K2.layer(); ident = abs(b) < 1e-9 and abs(c - 1) < 1e-9; subs = [0.0] if ident else [-1 / 3, 0.0, 1 / 3]
    def mput(x, y, col):
        for sy in subs:
            for sx in subs: K2.put(p, *M((x + sx, y + sy)), col)
    if kind == 'hoe':
        top = (hxp + out * 3 + fx * 4, hyp - 24); wline(p, M((hxp + out * 1 - fx * 3, hyp + 8)), M(top), 2, R['wood'])
        sg = (1 if fx >= 0 else -1) * (1 if abs(fx) > 0.3 else out)
        for i in range(6):
            for j in range(4): mput(hxp + out * 3 + fx * 4 + (i - 1) * sg, hyp - 25 + j, R['gold'][5 - j])
        tip = (hxp + out * 3 + fx * 4 + 1.5 * sg, hyp - 23.5)
    elif kind == 'staff':
        top = (hxp + out * 1, hyp - 27); wline(p, M((hxp + out * 1, hyp - 26)), M((hxp + out * 1, ground - 1)), 2, R['wood'])
        cx_, cy_ = M(top); K2.disc(p, cx_, cy_, 1.6, R['gold'])
        for i in range(5): mput(hxp + out * 3, hyp - 25 + i, R['vermilion'][3 + i % 2]); mput(hxp + out * 4, hyp - 24 + i, R['vermilion'][2 + i % 2])
        tip = top
    if smear_from is not None:
        # the tip's path from the frame before: a band of the weapon's lightest colour, drawn under the weapon
        light = max((tuple(int(v) for v in q[:3]) for q in p[p[..., 3] > 0]), key=lambda q: 0.3 * q[0] + 0.59 * q[1] + 0.11 * q[2]); band = K2.layer()
        for s_ in np.linspace(0, 1, 40):
            b2, c2 = swing_coef(smear_from + (a_deg - smear_from) * s_, f); t = (tip[0] - h[0], tip[1] - h[1])
            q = np.array([h[0] + t[0] + b2 * t[1], h[1] + c2 * t[1]]); r = q - np.array(h); r = r / max(1e-6, np.linalg.norm(r))
            for d in np.linspace(-CONFIG['SMEAR_W'] / 2, CONFIG['SMEAR_W'] / 2, 7): K2.put(band, *(q - r * d), light)
        band[p[..., 3] > 0] = 0; p = stack(band, p)
    return K2.inked(p), M(tip)

def shift(L, mask, dx, dy):
    out = L.copy(); out[mask] = 0; ys, xs = np.where(mask)
    for y, x in zip(ys, xs):
        yy, xx = y + dy, x + dx
        if 0 <= yy < 64 and 0 <= xx < 64: out[yy, xx] = L[y, x]
    return out

def palette(*imgs):
    s = set()
    for im in imgs: s |= {tuple(int(v) for v in p[:3]) for p in im[im[..., 3] > 0]}
    return s

def snap(c, pal):
    P = np.array(sorted(pal)); return tuple(int(v) for v in P[np.argmin(((P - np.array(c)) ** 2).sum(1))])

def frame_checks(tagname, frames, stand, ground, pal):
    fails = []; ys0 = np.where(stand[..., 3] > 0)[0]; n0 = comps(stand)[1]
    for i, f in enumerate(frames):
        a = f[..., 3] > 0; ys, xs = np.where(a)
        if ys.max() != ground: fails.append(f'{tagname}{i} lowest pixel on row {ys.max()}, ground is {ground}')
        if ys.min() < ys0.min(): fails.append(f'{tagname}{i} rises above the standing sprite')
        if xs.min() == 0 or xs.max() == 63: fails.append(f'{tagname}{i} touches the side of the frame')
        if set(np.unique(f[..., 3])) - {0, 255}: fails.append(f'{tagname}{i} semi-alpha')
        extra = palette(f) - pal
        if extra: fails.append(f'{tagname}{i} {len(extra)} colours outside the champion\'s own')
        lab, n = comps(f)
        if n > n0: fails.append(f'{tagname}{i} {n} separate pieces (the standing sprite has {n0})')
    return fails

def view_frames(key, k):
    C = CHAMPS[key]; view = D.ORDER[k]; f = np.array(D.DIRS[view]['f'], float); fs = f / np.linalg.norm(f); rel = None
    raw, B, hd, front, back, ctx, full = parts(BUILD[key], k); hands = ctx['hands']; chin = B['chin']; ground = B['ground']
    sx = int(np.sign(f[0]))
    if C['how'] == 'base':
        img0 = np.array(Image.open(os.path.join(CONFIG['BASES'], C['base'], view + '.png')).convert('RGBA')); chin = bases()[C['base']].parts(k)['chin']
        ground = int(np.where(img0[..., 3].any(1))[0].max()); hand = hands['R']
        if sx == 0: sx = 1 if hand[0] > B['cx'] else -1
        out = []; u = fwd_dir(fs, hand, B)
        # the front of what he holds: the sprite pixel furthest along the facing within 6 rows of the hand
        ys, xs = np.where(img0[..., 3] > 0); band = np.abs(ys - hand[1]) <= 6; pr = (xs[band] + 0.5) * u[0] + (ys[band] + 0.5) * u[1]
        j = int(pr.argmax()); tip = (float(xs[band][j] + 0.5 + u[0] * 2), float(ys[band][j] + 0.5 + u[1] * 2))
        for ms, tag, (lh, lc), (dh, dc), w in C['frames']:
            out.append(img0.copy() if tag == 'stand' else lean_rows(img0, chin, lh * sx, lc * sx, dh, dc, C.get('chest_rows')))
            if w.get('release'): rel = tip if C.get('effect') == 'flash' else (float(hand[0] + fs[0] * 6), float(hand[1] + fs[1] * 4 - 3))
        return out, img0, ground, palette(img0), rel, dict(hand=[float(hand[0]), float(hand[1])], chin=chin, tip=list(tip))
    item = C.get('item', 'R'); hand = hands[item]
    if sx == 0: sx = 1 if hand[0] > B['cx'] else -1
    pal = palette(full, front, back, raw) | {tuple(K2.CONFIG['INK'][:3])}
    if C['how'] == 'cut':
        # 法甲's approved cut on 儒's body without the bow; the bow is laid back on each frame
        spec = dict(CA.CHAMPS['fa']); frames = CA.view_frames(spec, view, raw, PIECE)[0]
        out = [full.copy() if fr_tag == 'stand' else K2.finish(stack(back, fr, front), B, hd) for fr, fr_tag in zip(frames, [x[-1] for x in spec['frames']])]
        return out, full, ground, pal | palette(*out), None, dict(hand=[float(hands['R'][0]), float(hands['R'][1])], chin=chin)
    out = []; prev_a = 0.0
    sel_f = pick(front, hand) if (front[..., 3] > 0).any() else np.zeros((64, 64), bool)
    sel_b = pick(back, hand) if (back[..., 3] > 0).any() else np.zeros((64, 64), bool)
    if C['how'] != 'swing':
        # the item nearest the hand, in whichever layer holds it
        df = np.hypot(*(np.array(np.where(sel_f)).mean(1)[::-1] - hand[:2])) if sel_f.any() else 1e9
        db = np.hypot(*(np.array(np.where(sel_b)).mean(1)[::-1] - hand[:2])) if sel_b.any() else 1e9
        if df <= db: sel_b = np.zeros((64, 64), bool)
        else: sel_f = np.zeros((64, 64), bool)
        if C.get('tone'):
            # 阴阳: the two orbs lie close together from the side, so the orb is chosen by its tone (darkest or lightest piece)
            sel_f, sel_b = pick_tone(front, back, C['tone'])
    for ms, tag, (lh, lc), (dh, dc), w in C['frames']:
        if tag == 'stand': out.append(full.copy()); continue
        body = lean_rows(raw, chin, lh * sx, lc * sx, dh, dc); F2, B2 = front.copy(), back.copy(); extra = K2.layer()
        if C['how'] == 'swing':
            a = w.get('a', 0.0); kind = K2.CHARS[BUILD[key]]['weapons'][0][0]
            fsw = f if abs(fs[0]) > 0.1 else np.array([1.0 if hand[0] > B['cx'] else -1.0, CONFIG['FRONT_SWING_TIP'] * np.sign(fs[1])])
            W, tip_at = redraw(kind, ctx, item, a, fsw, prev_a if w.get('smear') else None); infront = (front[..., 3] > 0).any()
            if abs(a) >= CONFIG['SWING_DEPTH_AT'] and abs(fs[1]) > 0.3: infront = fs[1] > 0
            F2, B2 = (W, K2.layer()) if infront else (K2.layer(), W)
            if w.get('release'): rel = (float(tip_at[0]), float(tip_at[1]))
            prev_a = a
        else:
            arm = w.get('arm'); m = sel_f if sel_f.any() else sel_b; src = F2 if sel_f.any() else B2; near = ctx['hands'][item][2] >= -0.3
            sh = shoulder(hand, B, chin); u = fwd_dir(fs, hand, B, CONFIG['FRONT_ARM']); d = arm[0] * u + arm[1] * np.array([0.0, -1.0]); d /= np.linalg.norm(d)
            L0 = float(np.hypot(hand[0] - sh[0], hand[1] - sh[1]))
            body = lean_rows(erase_arm(raw, sh, hand, B, chin), chin, lh * sx, lc * sx, dh, dc)
            itm = K2.layer(); itm[m] = src[m]; F2[sel_f] = 0; B2[sel_b] = 0
            ys, xs = np.where(m); c0 = np.array([xs.mean() + 0.5, ys.mean() + 0.5]); r_it = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2
            # the reach shortens until the item (and its ink) stays inside the frame (wide champions seen from the front)
            reach = arm[2]
            while True:
                nh = sh + d * L0 * reach; target = nh if C['how'] == 'bow' else nh + d * (r_it + 1.0)
                x_lo = xs.min() + target[0] - c0[0] - 1; x_hi = xs.max() + target[0] - c0[0] + 1
                if w.get('nock'): x_lo = min(x_lo, target[0] + min(-4 * u[0], 9 * u[0]) - 1); x_hi = max(x_hi, target[0] + max(-4 * u[0], 9 * u[0]) + 1)
                if (2 <= x_lo and x_hi <= 61) or reach <= 0.3: break
                reach -= 0.05
            dx, dy = int(round(target[0] - c0[0])), int(round(target[1] - c0[1]))
            layer_ = draw_arm(raw, sh, nh, hand, chin)
            if not w.get('hide'): layer_ = stack(layer_, shift(itm, itm[..., 3] > 0, dx, dy))
            if w.get('release'): rel = (float(target[0]), float(target[1]))
            if w.get('nock'):
                # an arrow on the bow along the facing: shaft in the bow's dark wood, head in the champion's lightest metal
                wood = sorted(palette(itm), key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])
                shaft = wood[len(wood) // 3]; headc = max(pal, key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]); arr = K2.layer()
                for s_ in np.arange(-4, 9, 0.5):
                    x, y = int(round(target[0] + u[0] * s_)), int(round(target[1] + u[1] * s_))
                    if 1 <= x < 63 and 1 <= y < 63: arr[y, x] = (*(headc if s_ >= 7 else shaft), 255)
                layer_ = stack(layer_, K2.inked(arr)); rel = (float(target[0] + u[0] * 8), float(target[1] + u[1] * 8))
            if near or fs[1] > 0.3: F2 = stack(F2, layer_)
            else: B2 = stack(layer_, B2)
        out.append(K2.finish(stack(B2, body, F2), B, hd))
    return out, full, ground, pal, rel, dict(hand=[float(hand[0]), float(hand[1])], chin=chin)

def pick_tone(front, back, tone):
    lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]; best = None
    for li, L in enumerate((front, back)):
        lab, n = comps(L)
        for i in range(1, n + 1):
            px = [tuple(int(v) for v in L[y, x, :3]) for y, x in zip(*np.where(lab == i))]; px = [c for c in px if lum(c) > 30] or px
            v = float(np.mean([lum(c) for c in px])); key = v if tone == 'dark' else -v
            if best is None or key < best[0]: best = (key, li, lab == i)
    z = np.zeros((64, 64), bool)
    return (best[2], z) if best[1] == 0 else (z, best[2])

def fwd_dir(fs, hand, B, front=None):
    # the facing on screen (ground squashed); seen from the front or back, toward the hand's side, tipped toward the facing
    # (front = (side, facing) weights for those views; default FRONT_SWING_TIP)
    side, tip = front or (1.0, CONFIG['FRONT_SWING_TIP'])
    if abs(fs[0]) > 0.1: u = np.array([fs[0], fs[1] * CONFIG['K_GROUND']])
    else: u = np.array([side * (1.0 if hand[0] > B['cx'] else -1.0), tip * np.sign(fs[1])])
    return u / np.linalg.norm(u)

def shoulder(hand, B, chin):
    return np.array([B['cx'] + (hand[0] - B['cx']) * CONFIG['SHOULDER_K'], chin + CONFIG['SHOULDER_ROW']])

def erase_arm(raw, sh, hand, B, chin):
    # the painted arm where it hangs outside the torso (body pixels thinner than the core, near the shoulder-hand line, on the hand's
    # side); where the arm lies over the torso (side views) it stays
    al = raw[..., 3] > 0; core = K2.dilate(K2.erode(al, 3), 3); out = raw.copy()
    if abs(hand[0] - B['cx']) < CONFIG['ERASE_MIN_SIDE']: return out
    ys, xs = np.where(al & ~core); P = np.stack([xs + 0.5, ys + 0.5], 1); a = np.array(sh); b = np.array(hand[:2]); ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1.2); dist = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
    side = (xs + 0.5 - B['cx']) * np.sign(hand[0] - B['cx']) > 2
    kill = (dist <= CONFIG['ERASE_R']) & side & (ys > chin)
    out[ys[kill], xs[kill]] = 0
    return out

def draw_arm(raw, sh, nh, hand, chin):
    # sleeve in the colours the painted sleeve has around the hand, hand in the face's skin colour, inked
    al = raw[..., 3] > 0; ys, xs = np.where(al); lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    near = (np.hypot(xs - hand[0], ys - hand[1]) <= 6)
    cols = {}
    for y, x in zip(ys[near], xs[near]):
        c = tuple(int(v) for v in raw[y, x, :3])
        if lum(c) > 30 and K2.hue_class(c) != 'skin': cols[c] = cols.get(c, 0) + 1
    top = sorted(sorted(cols, key=cols.get, reverse=True)[:6], key=lum) or [tuple(int(v) for v in raw[ys[0], xs[0], :3])]
    skin = {}
    for y, x in zip(ys[ys <= chin], xs[ys <= chin]):
        c = tuple(int(v) for v in raw[y, x, :3])
        if K2.hue_class(c) == 'skin': skin[c] = skin.get(c, 0) + 1
    sk = sorted(sorted(skin, key=skin.get, reverse=True)[:2], key=lum) or [top[-1]]
    L = K2.layer(); wline(L, tuple(sh), tuple(nh), 3, top)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): K2.put(L, nh[0] + dx, nh[1] + dy, sk[-1] if dx + dy < 0 else sk[0])
    return K2.inked(L)

def flash_layer(tag, tip, pal):
    # 墨's muzzle flash at the crossbow's front: a star on the strike frame, a small puff on the hit frame, his own lightest colours
    L = K2.layer(); hot = snap((255, 236, 170), pal); warm = snap((232, 168, 70), pal)
    if tag == 'strike':
        for dx, dy, c in [(0, 0, hot), (1, 0, hot), (-1, 0, hot), (0, 1, hot), (0, -1, hot), (2, 0, warm), (-2, 0, warm), (0, 2, warm), (0, -2, warm),
                          (2, 2, warm), (-2, -2, warm), (2, -2, warm), (-2, 2, warm), (3, 0, warm), (-3, 0, warm)]: K2.put(L, tip[0] + dx, tip[1] + dy, c)
    elif tag == 'hit':
        for dx, dy, c in [(0, 0, warm), (1, 0, warm), (0, -1, warm), (1, -1, hot)]: K2.put(L, tip[0] + dx, tip[1] + dy, c)
    return K2.inked(L) if L[..., 3].any() else L

PIECE = None
def ru_piece():
    # the turned sword piece for 儒's cut: his own south view's sword (as 法甲's cut takes 法甲's)
    raw, B, hd, front, back, ctx, full = parts('ru', 0); spec = CA.CHAMPS['fa']
    pm, po, pu, pL = CA.find_blade(raw, *spec['line'][spec['piece']]); return (raw, pm, po, pu, pL)

def wave_layer(view, tag, hand, f):
    # 道's water wave: an arc ahead of the palm, growing and breaking up over the strike, hit and recover frames
    L = K2.layer(); fs = np.array(f, float) / np.linalg.norm(f); u = np.array([fs[0], fs[1] * CONFIG['K_GROUND']]); u /= np.linalg.norm(u)
    n = np.array([-u[1], u[0]]); W = CONFIG['WATER']
    spec = {'strike': (4, 4, 1.0), 'hit': (8, 7, 1.0), 'recover': (12, 9, 0.55)}.get(tag)
    if not spec: return L
    dist, half, keep = spec; c0 = np.array(hand[:2]) + u * dist
    for t in np.linspace(-1, 1, 41):
        if keep < 1 and (int((t + 1) * 6) % 2): continue
        p = c0 + n * half * t - u * (half * 0.45) * t * t
        for r, col in ((0.0, W[2]), (1.0, W[1]), (-1.0, W[1])):
            q = p + u * r; x, y = int(round(q[0])), int(round(q[1]))
            if 1 <= x < 63 and 1 <= y < 63: L[y, x] = (*col, 255)
    return K2.inked(L) if L[..., 3].any() else L

def proj_sheet(key, kind, full_views, fronts):
    # 8 directions (rows: dg_move8 order) of the projectile; wheel: 4 spin frames in one row
    P = CONFIG['PROJ_CELL']; pal = set(); rows = []
    for k in range(8): pal |= palette(full_views[k])
    lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    def line_sprite(u, length, shaft, headc, tail):
        L = np.zeros((P, P, 4), np.uint8); c = np.array([P / 2, P / 2])
        for s_ in np.arange(-length / 2, length / 2 + 0.01, 0.5):
            x, y = int(round(c[0] + u[0] * s_)), int(round(c[1] + u[1] * s_)); col = headc if s_ >= length / 2 - 1.5 else (tail if s_ <= -length / 2 + 1.5 else shaft)
            L[y, x] = (*col, 255)
        return L
    def ink(L):
        a = L[..., 3] > 0; ol = np.zeros_like(a)
        ol[1:] |= a[:-1]; ol[:-1] |= a[1:]; ol[:, 1:] |= a[:, :-1]; ol[:, :-1] |= a[:, 1:]
        L[ol & ~a] = (*K2.CONFIG['INK'][:3], 255); return L
    cells = []
    if kind in ('bolt', 'arrow', 'token'):
        shaft = snap((120, 82, 45), pal); headc = snap((215, 215, 220), pal); tail = snap((170, 45, 35), pal); gold = snap((215, 170, 60), pal)
        for name in D.ORDER:
            f = np.array(D.DIRS[name]['f'], float); u = np.array([f[0], f[1] * CONFIG['K_GROUND']]); u /= np.linalg.norm(u)
            if kind == 'token':
                L = np.zeros((P, P, 4), np.uint8); c = np.array([P / 2, P / 2]); n = np.array([-u[1], u[0]])
                for s_ in np.arange(-2.5, 2.6, 0.5):
                    for r in (-1, 0, 1):
                        q = c + u * s_ + n * r; L[int(round(q[1])), int(round(q[0]))] = (*(gold if r != 0 or abs(s_) > 1 else shaft), 255)
                for s_ in np.arange(3.5, 7.1, 0.5):
                    q = c - u * s_ + n * (0.6 * math.sin(s_ * 1.7)); L[int(round(q[1])), int(round(q[0]))] = (*tail, 255)
            else:
                L = line_sprite(u, 9 if kind == 'bolt' else 13, shaft, headc, tail)
            cells.append(ink(L))
        sheet = np.concatenate(cells, 0)
    elif kind == 'orb':
        hand_item = CHAMPS[key].get('item', 'R'); src = fronts[0]
        m = src['mask']; L0 = src['layer']; ys, xs = np.where(m); oc = np.array([xs.mean(), ys.mean()])
        orb = np.zeros((P, P, 4), np.uint8)
        for y, x in zip(ys, xs):
            yy, xx = int(y - oc[1] + P / 2), int(x - oc[0] + P / 2)
            if 0 <= yy < P and 0 <= xx < P: orb[yy, xx] = L0[y, x]
        cols = sorted(palette(orb) - {tuple(K2.CONFIG['INK'][:3])}, key=lum); mid = cols[len(cols) // 2]; lo = cols[max(0, len(cols) // 4)]
        r = (ys.max() - ys.min() + 1) / 2
        for name in D.ORDER:
            f = np.array(D.DIRS[name]['f'], float); u = np.array([f[0], f[1] * CONFIG['K_GROUND']]); u /= np.linalg.norm(u)
            L = np.zeros((P, P, 4), np.uint8)
            for d, rr, col in ((r + 2.5, 1.3, mid), (r + 5.0, 0.9, lo), (r + 7.0, 0.6, lo)):
                cx, cy = P / 2 - u[0] * d, P / 2 - u[1] * d
                for yy in range(P):
                    for xx in range(P):
                        if (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= rr * rr: L[yy, xx] = (*col, 255)
            L = ink(L); oa = orb[..., 3] > 0; L[oa] = orb[oa]; cells.append(L)
        sheet = np.concatenate(cells, 0)
    elif kind == 'wheel':
        src = fronts[0]; m = src['mask']; L0 = src['layer']; ys, xs = np.where(m); oc = np.array([xs.mean() + 0.5, ys.mean() + 0.5])
        W0 = K2.layer(); W0[m] = L0[m]
        for deg in (0, 22.5, 45, 67.5):
            a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
            def inv(x, y, ca=ca, sa=sa):
                dx, dy = x - 32, y - 32; return oc[0] + ca * dx + sa * dy, oc[1] - sa * dx + ca * dy
            R = warp(W0, inv); cells.append(R[32 - P // 2:32 + P // 2, 32 - P // 2:32 + P // 2])
        sheet = np.concatenate(cells, 1)
    return sheet, pal | {tuple(K2.CONFIG['INK'][:3])}

def gif_runs(frames, path, ms, scale):
    # equal neighbouring frames become one frame held longer (the GIF writer drops repeats, which broke its own read-back check)
    fr2 = [frames[0]]; ms2 = [ms[0]]
    for f_, m_ in zip(frames[1:], ms[1:]):
        if (f_ == fr2[-1]).all(): ms2[-1] += m_
        else: fr2.append(f_); ms2.append(m_)
    return gif(fr2, path, ms2, scale)

def save_sheet(out, stem, sheet, meta):
    # one sheet per folder (grid_to_klad.py reads the folder's palette.txt)
    os.makedirs(out, exist_ok=True)
    Image.fromarray(sheet).save(os.path.join(out, f'{stem}_1x.png'))
    cols = sorted(palette(sheet), key=lambda c: (c != tuple(K2.CONFIG['INK'][:3]), c)); idx = {c: i for i, c in enumerate(cols)}
    grid = np.full(sheet.shape[:2], -1, np.int16)
    for y, x in zip(*np.where(sheet[..., 3] > 0)): grid[y, x] = idx[tuple(int(v) for v in sheet[y, x, :3])]
    np.save(os.path.join(out, f'{stem}_grid.npy'), grid); open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join('#%02x%02x%02x' % c for c in cols))
    json.dump(meta, open(os.path.join(out, f'{stem}.json'), 'w'), indent=1)

def run(key, outdir):
    global PIECE
    C = CHAMPS[key]; out = os.path.join(outdir, f'{key}_attack'); os.makedirs(out, exist_ok=True); res = []; fails = []; rows = []; meta_views = []
    if C['how'] == 'cut': PIECE = ru_piece(); F = CA.CHAMPS['fa']['frames']; ms = [fr[0] for fr in F]; tags = [fr[-1] for fr in F]
    else: ms = [fr[0] for fr in C['frames']]; tags = [fr[1] for fr in C['frames']]
    fulls = []; fronts = []; same = 0; wave_rows = []; redraw_same = 0
    for k, view in enumerate(D.ORDER):
        frames, full, ground, pal, rel, info = view_frames(key, k); fulls.append(full)
        if C['how'] == 'cut':
            raw, B, hd, front, back, ctx, _ = parts(BUILD[key], k); same += int((K2.finish(stack(back, raw, front), B, hd) == full).all())
        if C['how'] not in ('base', 'cut'):
            raw, B, hd, front, back, ctx, _ = parts(BUILD[key], k); same += int((K2.finish(stack(back, raw, front), B, hd) == full).all())
            if C['how'] == 'swing':
                W0, _ = redraw(K2.CHARS[BUILD[key]]['weapons'][0][0], ctx, C.get('item', 'R'), 0.0, D.DIRS[view]['f']); redraw_same += int((W0 == stack(back, front)).all())
            hand = ctx['hands'][C.get('item', 'R')]
            sf = pick(front, hand) if (front[..., 3] > 0).any() else None; sb = pick(back, hand) if (back[..., 3] > 0).any() else None
            if sf is not None and (sb is None or np.hypot(*(np.array(np.where(sf)).mean(1)[::-1] - hand[:2])) <= np.hypot(*(np.array(np.where(sb)).mean(1)[::-1] - hand[:2]))):
                fronts.append(dict(mask=sf, layer=front))
            else: fronts.append(dict(mask=sb, layer=back))
        fails += frame_checks(f'{view} {key} ', frames, full, ground, pal)
        if not (frames[-1] == full).all(): fails.append(f'{view}: the last frame is not the standing sprite')
        if C.get('effect') == 'wave':
            f = D.DIRS[view]['f']; wv = [wave_layer(view, t, info['hand'], f) for t in tags]; wave_rows.append(np.concatenate(wv, 1))
        elif C.get('effect') == 'flash':
            wv = [flash_layer(t, info['tip'], pal) for t in tags]; wave_rows.append(np.concatenate(wv, 1))
        rows.append(np.concatenate(frames, 1)); meta_views.append(dict(view=view, release=rel, **info))
    sheet = np.concatenate(rows, 0); FN = len(ms); kit = kit_attack(C['kit'])
    bad = {' '.join(l.split()[:2]) + l.split()[2][-1:] for l in fails}
    res.append((not fails, f"{key}: {FN * 8 - len({l.split()[0] + l.split()[2] for l in fails})} of {FN * 8} frames pass (ground row, not above the standing sprite, off the frame sides, no semi-alpha, only the champion's own colours, no more pieces than the standing sprite); every last frame is the standing sprite"))
    if C['how'] != 'base': res.append((same == 8, f"{key}: the untouched weapons stacked on the bare body reproduce the standing sprite exactly in {same} of 8 views"))
    if C['how'] == 'swing': res.append((redraw_same == 8, f"{key}: the weapon redrawn at rest equals the standing weapon pixel for pixel in {redraw_same} of 8 views"))
    res.append((sum(ms) == round(kit['interval'] * 1000), f"{key} timing: the frames last {sum(ms)} ms; the kit's attack interval is {kit['interval']:.2f} s (index.html)"))
    e = D.ORDER.index('east'); si = tags.index('strike')
    a = sheet[e * 64:(e + 1) * 64, (si - 1) * 64:si * 64]; b = sheet[e * 64:(e + 1) * 64, si * 64:(si + 1) * 64]
    m = (a[..., 3] > 0) | (b[..., 3] > 0); dv = 100 * ((a != b).any(2) & m).sum() / m.sum()
    res.append((dv >= CONFIG['STRIKE_DIFF_MIN'], f"{key} strike reads: {dv:.0f} % of the side view changes from the wind-up to the strike (min {CONFIG['STRIKE_DIFF_MIN']} %)"))
    for l in fails: print('  ' + l)
    meta = dict(frame=64, rows=D.ORDER, ms=ms, tags=tags, strike=si, interval_s=kit['interval'], views=meta_views,
                note='rows = directions, columns = frames; release = where the projectile leaves (pixels in the 64 px cell) on the strike frame')
    save_sheet(out, f'{key}_attack_8dir', sheet, meta)
    cell = lambda img, i, kk, c=64: img[i * c:(i + 1) * c, kk * c:(kk + 1) * c]
    comp_rows = sheet
    if C.get('effect'):
        ek = C['effect']; wsheet = np.concatenate(wave_rows, 0); wa = wsheet[..., 3] > 0
        allowed = (set(CONFIG['WATER']) if ek == 'wave' else palette(*fulls)) | {tuple(K2.CONFIG['INK'][:3])}
        res.append((not (set(np.unique(wsheet[..., 3])) - {0, 255}) and palette(wsheet) <= allowed and wa.any(),
                    f"{key} {ek}: {int(wa.sum())} pixels over the attack frames, 0 semi-alpha, colours = " + ('the court water ramp + ink' if ek == 'wave' else "the champion's own")))
        save_sheet(os.path.join(out, ek), f'{key}_{ek}_8dir', wsheet, dict(frame=64, rows=D.ORDER, tags=tags, ms=ms, note='effect over the attack cell (under it in the views facing away)'))
        comp_rows = sheet.copy()
        for i, view in enumerate(D.ORDER):
            for kk in range(FN):
                s_ = cell(sheet, i, kk); w_ = cell(wsheet, i, kk); lo, hi = (w_, s_) if view in ('north', 'north-east', 'north-west') else (s_, w_)
                c_ = lo.copy(); mm = hi[..., 3] > 0; c_[mm] = hi[mm]; comp_rows[i * 64:(i + 1) * 64, kk * 64:(kk + 1) * 64] = c_
    g1 = gif_runs([cell(comp_rows, e, kk) for kk in range(FN)], os.path.join(out, f'{key}_attack-east-6x.gif'), ms, 6)
    g2 = gif_runs([np.vstack([np.hstack([cell(comp_rows, i, kk) for i in r]) for r in ((0, 1, 2, 3), (4, 5, 6, 7))]) for kk in range(FN)], os.path.join(out, f'{key}_attack-8dir-3x.gif'), ms, 3)
    res.append((bool(g1 and g2), f"{key} gifs: every decoded frame equals the sheet: {bool(g1 and g2)}"))
    if C.get('proj'):
        ps, ppal = proj_sheet(key, C['proj'], fulls, fronts); pa = ps[..., 3] > 0; Pc = CONFIG['PROJ_CELL']
        edge = pa[:, 0].any() or pa[:, -1].any() or pa[0].any() or pa[-1].any() or any(pa[i * Pc].any() or pa[i * Pc - 1].any() for i in range(1, ps.shape[0] // Pc)) or any(pa[:, i * Pc].any() or pa[:, i * Pc - 1].any() for i in range(1, ps.shape[1] // Pc))
        semi = bool(set(np.unique(ps[..., 3])) - {0, 255}); outside = len(palette(ps) - ppal)
        okp = pa.any() and not semi and not outside and not edge
        res.append((okp, f"{key} projectile '{C['proj']}': {ps.shape[1] // Pc} x {ps.shape[0] // Pc} cells of {Pc} px; semi-alpha {semi}; {len(palette(ps))} colours, {outside} not from the champion's own sprite; pixel on a cell edge {bool(edge)}"))
        save_sheet(os.path.join(out, C['proj']), f"{key}_{C['proj']}", ps, dict(cell=Pc, kind=C['proj'], rows=D.ORDER if C['proj'] != 'wheel' else None, spin_deg=[0, 22.5, 45, 67.5] if C['proj'] == 'wheel' else None,
                                                     speed_mps=kit['speed'], range_m=kit['range'], note='rows = flight directions (dg_move8 order); wheel = 4 spin frames'))
    for ok, l in res: print(('PASS ' if ok else 'FAIL ') + l)
    n = sum(bool(ok) for ok, _ in res); print(f'{key} ATTACK CHECKS {n} of {len(res)} PASS')
    return n == len(res), n, len(res)

def main(outdir, names):
    tot = 0; ok_all = True
    for key in names:
        ok, n, m = run(key, outdir); ok_all &= ok; tot += ok
    print(f'CHAMPION ATTACKS {tot} of {len(names)} PASS ALL CHECKS')
    return ok_all

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2:] or list(CHAMPS)) else 1)
