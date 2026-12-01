# Qin Chibi Court: every remaining pixel character built from the owner's own PixelLab sprites (owner 30 Nov 12:53:
# "use, reuse and edit for all pixel characters"). Bases: DG, 墨甲, 法甲, 道甲 (8 directions each).
# A character = one base's body with its materials remapped, another base's head (face kept, hair or helmet repainted),
# plus a crest and a weapon drawn in code. Run: python3 champ_kit2.py BASES_DIR OUTDIR [name ...]
import sys, os, math, colorsys
import numpy as np
from PIL import Image

# ===== CONFIG =====
CONFIG = {
    # how far a transplanted head sinks into the collar, pixels
    'HEAD_SINK': 1,
    # skull dome that replaces a cut topknot: the row it starts from (rows above the chin), its height and its roundness (2 = ellipse, higher = squarer)
    'DOME_ROW': 12, 'DOME_H': 8.0, 'DOME_N': 2.5,
    # widest gap between a transplanted head and the collar that is bridged with a neck, pixels
    'NECK_MAX': 9,
    # ink colour
    'INK': (0, 1, 5),
    # tones per generated ramp
    'TONES': 7,
}
ORDER = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def make_ramp(mid, n=None, lo=0.30, hi=1.28):
    # dark to light around one colour: shadows lean purple-maroon, lights lean warm (the anchor's rule)
    n = n or CONFIG['TONES']; r, g, b = [v / 255 for v in hx(mid)]; h, s, v = colorsys.rgb_to_hsv(r, g, b); out = []
    for i in range(n):
        t = i / (n - 1); k = lo + (hi - lo) * t
        hh = h + ((0.78 - h + 0.5) % 1 - 0.5) * 0.22 * (1 - t) ** 2 + ((0.11 - h + 0.5) % 1 - 0.5) * 0.12 * t ** 2
        ss = min(1, s * (1.05 - 0.45 * t ** 2)); vv = min(1, v * k)
        out.append(tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(hh % 1, ss, vv)))
    return out
RAMPS = {
    'lac_black': [hx(c) for c in ['#110d19', '#1b0f20', '#241626', '#2f1e2d', '#36232c', '#4b4561', '#705265']],
    'lac_brown': [hx(c) for c in ['#40282d', '#432a26', '#563629', '#5e3d27', '#6a4529', '#76512c', '#90612f']],
    'silver':    [hx(c) for c in ['#3c364f', '#57546d', '#81809b', '#8c97a7', '#aeb2b7', '#cbd2e4', '#eff3f4']],
    'gold':      [hx(c) for c in ['#563629', '#76512c', '#896538', '#a98041', '#c19348', '#daa953', '#f1c76c']],
    'offwhite':  [hx(c) for c in ['#57546d', '#81809b', '#888d99', '#aeb2b7', '#c5c8cb', '#dcd3bd', '#f2ecd9']],
    'skin':      [hx(c) for c in ['#924b36', '#c47561', '#d27763', '#e98f74', '#f0b58d', '#f8bc9a', '#f9cda8']],
    # school cloth and cord colours from the SUITS table (art/tools/suit_blender.py)
    'ochre': make_ramp('#a57036'), 'paleblue': make_ramp('#8fa6cf', hi=1.2), 'purple': make_ramp('#6649a5'), 'green': make_ramp('#369d6d'),
    'blue': make_ramp('#3467b8'), 'straw': make_ramp('#9c8a5e', lo=0.4, hi=1.25), 'blacksilk': make_ramp('#33293a', lo=0.38, hi=1.45), 'vermilion': make_ramp('#a8321e'),
    'jade': make_ramp('#8fc9a8', hi=1.15), 'wood': make_ramp('#7a5230'),
}

def hue_class(c):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
    if v < 0.13: return 'ink'
    if 0.02 < h < 0.09 and v > 0.75 and s < 0.55 and s > 0.15: return 'skin'
    if s < 0.25: return 'n_dark' if v < 0.38 else ('n_mid' if v < 0.72 else 'n_light')
    if h < 0.03 or h > 0.9: return 'red'
    if h < 0.095: return 'orange'
    if h < 0.19: return 'yellow'
    if h < 0.47: return 'green'
    if h < 0.72: return 'blue'
    return 'purple'
# What each colour class is on each base sprite (its material role).
ROLES = {
    'mo':  {'orange': 'plate', 'red': 'cloth', 'yellow': 'metal', 'purple': 'plate'},
    'fa':  {'n_dark': 'plate', 'purple': 'plate', 'blue': 'plate', 'n_mid': 'metal', 'n_light': 'cloth', 'yellow': 'gold', 'orange': 'gold', 'red': 'belt'},
    'dao': {'yellow': 'robe', 'orange': 'robe', 'red': 'robe', 'n_light': 'plate', 'n_mid': 'plate', 'blue': 'plate'},
    'dg':  {},
}
FOLDER = {}

def lum(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def erode(m, r=1):
    for _ in range(r):
        n = m.copy(); n[1:] &= m[:-1]; n[:-1] &= m[1:]; n[:, 1:] &= m[:, :-1]; n[:, :-1] &= m[:, 1:]; n[0] = n[-1] = False; n[:, 0] = n[:, -1] = False; m = n
    return m
def dilate(m, r=1):
    for _ in range(r):
        n = m.copy(); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; m = n
    return m

def classes(a):
    g = np.full((64, 64), '', object)
    for y, x in zip(*np.where(a[..., 3] > 0)): g[y, x] = hue_class(tuple(int(v) for v in a[y, x, :3]))
    return g

def remap(a, mask, role_of, mapping, any_role=None):
    # pixels of one material keep their light-to-dark order: ranked by brightness (weighted by pixel count) onto the new ramp
    out = a.copy(); px = {}
    for y, x in zip(*np.where(mask)):
        c = tuple(int(v) for v in a[y, x, :3]); r = any_role or role_of.get(hue_class(c))
        if any_role is None and hue_class(c) == 'ink': continue
        if r in mapping: px.setdefault(r, {}).setdefault(c, 0); px[r][c] += 1
    table = {}
    for r, cols in px.items():
        ramp = RAMPS[mapping[r]]; tot = sum(cols.values()); acc = 0
        for c in sorted(cols, key=lum):
            table[(r, c)] = ramp[min(len(ramp) - 1, int((acc + cols[c] / 2) / tot * len(ramp)))]; acc += cols[c]
    for y, x in zip(*np.where(mask)):
        c = tuple(int(v) for v in a[y, x, :3]); r = any_role or role_of.get(hue_class(c))
        if (r, c) in table: out[y, x, :3] = table[(r, c)]
    return out

class Base:
    def __init__(self, key, root):
        self.key = key; self.img = [np.array(Image.open(os.path.join(root, FOLDER[key], d + '.png')).convert('RGBA')) for d in ORDER]
        self.cls = [classes(a) for a in self.img]
        chins = []
        for a, g in zip(self.img, self.cls):
            sk = (g == 'skin'); sk[34:] = False
            cols = np.where(a[..., 3].any(0))[0]; mid = (cols.min() + cols.max()) // 2; sk[:, :mid - 9] = False; sk[:, mid + 10:] = False
            if sk.sum() > 12: chins.append(int(np.where(sk.any(1))[0].max()))
        top = min(int(np.where(a[..., 3].any(1))[0].min()) for a in self.img)
        self.chin = int(np.median(chins)) if chins else top + 24
    def parts(self, k):
        a = self.img[k]; al = a[..., 3] > 0; chin = self.chin
        cx = float(np.where(al[chin + 3:chin + 11])[1].mean())
        hrow = al[chin - 10:chin - 4]; hx_ = np.where(hrow.any(0))[0]
        hcx = float(np.where(hrow)[1].mean()); hw = min(14, (hx_.max() - hx_.min()) / 2 + 1)
        head = np.zeros_like(al)
        for y in range(0, chin + 1):
            for x in range(64):
                if al[y, x] and (y <= chin - 5 or abs(x - hcx) <= hw): head[y, x] = True
        return dict(a=a, al=al, cls=self.cls[k], chin=chin, cx=cx, hcx=hcx, head=head, body=al & ~head, ground=int(np.where(al.any(1))[0].max()))

def layer(): return np.zeros((64, 64, 4), np.uint8)
def put(img, x, y, c):
    x, y = int(math.floor(x + 0.5)), int(math.floor(y + 0.5))   # round half up: Python's round() sends x.5 to the even column and leaves gaps
    if 1 <= y < 63 and 2 <= x < 62: img[y, x, :3] = c; img[y, x, 3] = 255
def line(img, p0, p1, w, ramp, taper=False, tone=None):
    n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1])) * 2) + 1
    for i in range(n + 1):
        t = i / n; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        ww = max(1, int(round(w * (1 - 0.6 * t)))) if taper else w
        for k in range(ww):
            ti = tone if tone is not None else (len(ramp) - 2 - k * 2 if ww > 1 else len(ramp) - 3)
            put(img, x + k - ww // 2, y, ramp[max(0, min(len(ramp) - 1, ti))])
def disc(img, cx, cy, r, ramp, ring=False):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x - cx, y - cy)
            if d <= r + 0.3 and (not ring or d >= r - 1.2):
                t = ((x - cx) * -0.6 + (y - cy) * -0.7) / max(r, 1)      # lit from the upper left
                put(img, x, y, ramp[max(0, min(len(ramp) - 1, int(3 + t * 3)))])
def inked(part):
    a = part[..., 3] > 0; ol = dilate(a) & ~a; out = part.copy(); out[ol, :3] = CONFIG['INK']; out[ol, 3] = 255; return out
def stamp(dst, src, dx=0, dy=0):
    for y, x in zip(*np.where(src[..., 3] > 0)):
        yy, xx = y + dy, x + dx
        if 0 <= yy < 64 and 0 <= xx < 64: dst[yy, xx] = src[y, x]

def make_head(P, base_key, spec):
    a = layer(); a[P['head']] = P['a'][P['head']]; al = P['head'].copy(); g = P['cls']
    skin = (g == 'skin') & al
    face = dilate(skin, 2) & al
    hm = spec.get('head_map', {})
    if base_key in ('dg', 'dao'):
        val = np.zeros((64, 64)); sat = np.zeros((64, 64))
        for y, x in zip(*np.where(al)): _, sat[y, x], val[y, x] = colorsys.rgb_to_hsv(*[v / 255 for v in a[y, x, :3]])
        junk = al & ~face & (((sat < 0.22) & (val > 0.45)) | ((g == 'red') & (val > 0.3)) | ((g == 'blue') & (val > 0.42)) | (g == 'n_light'))    # scarf, cord, band, pin, collar
        hair = al & ~face & ~junk
        if spec.get('cut_topknot'):                               # replace the topknot by a full round skull (no dent where the knot was)
            whole = hair | face; r0 = P['chin'] - CONFIG['DOME_ROW']
            xs = np.where(whole[r0])[0]
            if len(xs) > 8:
                aw = (xs.max() - xs.min()) / 2 + 0.5; cxh = (xs.max() + xs.min()) / 2; bh = CONFIG['DOME_H']; n = CONFIG['DOME_N']
                yy, xx = np.mgrid[0:64, 0:64]
                dome = (yy <= r0) & ((np.abs(xx - cxh) / aw) ** n + (np.clip(r0 - yy, 0, None) / bh) ** n <= 1.0)
                hair[:r0 + 1] &= dome[:r0 + 1]                    # the knot and anything else above the skull line goes
                add = dome & ~whole
                inner = erode(hair & ~add, 1)                     # new skull pixels take the colour of the nearest inner hair pixel below them (never the old outline)
                for y in range(r0, -1, -1):
                    for x in np.where(add[y])[0]:
                        src = None
                        for k_ in range(1, 12):
                            for dx_ in (0, -1, 1, -2, 2):
                                y2, x2 = y + k_, x + dx_
                                if 0 <= y2 < 64 and 0 <= x2 < 64 and inner[y2, x2] and lum(a[y2, x2, :3]) >= 14: src = a[y2, x2].copy(); break
                            if src is not None: break
                        a[y, x] = src if src is not None else np.array([27, 15, 32, 255], np.uint8)
                edge_old = hair & ~add & ~inner & dome              # the old outline now inside the dome becomes hair too
                for y, x in zip(*np.where(edge_old)):
                    if lum(a[y, x, :3]) < 14:
                        for k_ in range(1, 6):
                            if y + k_ < 64 and inner[y + k_, x] and lum(a[y + k_, x, :3]) >= 14: a[y, x] = a[y + k_, x].copy(); break
                hair |= add; al = al | add
        hair = (dilate(erode(hair)) & hair) | (hair & dilate(face))
        a[al & ~face & ~hair] = 0
        if 'hair' in hm:
            inner = hair & erode(hair | face)
            a = remap(a, inner, {}, {'hair': hm['hair']}, any_role='hair')
            if spec.get('brow_band'):
                ramp = RAMPS[spec['brow_band']]
                for x in range(64):
                    col = np.where(skin[:, x])[0]
                    if len(col):
                        y = int(col.min()) - 1; n = 0
                        while y >= 0 and n < 2:
                            if hair[y, x]: a[y, x, :3] = ramp[5 - n * 2 - (x % 4 == 3)]; n += 1
                            y -= 1
        m = a[..., 3] > 0                                         # close holes left inside the hair
        bg = np.zeros_like(m); bg[0] = ~m[0]; bg[:, 0] = ~m[:, 0]; bg[:, -1] = ~m[:, -1]; bg[P['chin']] = ~m[P['chin']]
        for _ in range(70): bg = dilate(bg) & ~m
        hole = ~m & ~bg; hole[P['chin']:] = False
        fill = RAMPS[hm['hair']][2] if 'hair' in hm else (27, 15, 32)
        a[hole, :3] = fill; a[hole, 3] = 255
    else:
        if base_key == 'mo' and spec.get('mask_to_skin'):          # the bronze mask under the brim becomes a face
            wid = al.sum(1); rows = np.where(wid > 0)[0]; brim = max(rows[:22], key=lambda y: wid[y])
            mk = al.copy(); mk[:brim + 2] = False
            a = remap(a, mk & (np.abs(np.arange(64)[None, :] - P['hcx']) < 8), ROLES['mo'], {'metal': 'skin'})
            al2 = al.copy(); al2[brim + 2:] = False
            a = remap(a, al2 & ~face, ROLES[base_key], hm)
        else:
            a = remap(a, al & ~face, ROLES[base_key], hm)
    a = edit_face(a, P, skin, spec, spec.get('_fx', 0), spec['_fy'])
    if spec.get('lips'):
        ys, xs = np.where(skin)
        if len(ys) > 20 and spec['_fy'] > 0.3:
            my = int(ys.max()) - 2; mx = int(round(xs[ys >= ys.max() - 4].mean()))
            put(a, mx, my, RAMPS['vermilion'][4]); put(a, mx - 1, my, RAMPS['vermilion'][3])
    return a

def edit_face(a, P, skin, spec, fx, fy):
    # Make a shared face its own: facial hair, eye colour, brows. Rows are counted up from the chin row (the PixelLab faces keep them in every view).
    ops = spec.get('face', ()); chin = P['chin']
    if not ops or fy < -0.3: return a
    if abs(fx) > 0.9:                     # a profile's own chin row (it sits a row higher than in the other views)
        rows = [y for y in range(chin - 6, chin + 1) if skin[y].sum() >= 3]
        if not rows: return a
        chin = max(rows)
    lidrow, eyerow, browrow, mouthrow = chin - 7, chin - 6, chin - 9, chin - 2
    span = np.where(skin[eyerow - 2:eyerow + 3].any(0))[0]
    if len(span) < 6: return a
    x0, x1 = int(span.min()), int(span.max())
    skin_cols = [tuple(int(v) for v in a[y, x, :3]) for y, x in zip(*np.where(skin))]
    mid = max(set(skin_cols), key=skin_cols.count)
    dark = (27, 15, 32); hairc = (47, 30, 45); hl = (75, 69, 97)
    def segs(row):
        xs = [x for x in range(x0 + 1, x1) if a[row, x, 3] and lum(a[row, x, :3]) < 75]
        out = []
        for x in xs:
            if out and x - out[-1][1] <= 1: out[-1][1] = x
            else: out.append([x, x])
        return [s_ for s_ in out if s_[1] - s_[0] >= 1][:2]
    eyes = segs(lidrow); brows = segs(browrow)
    if not eyes: return a
    prof = abs(fx) > 0.9; side = 1 if fx > 0.3 else (-1 if fx < -0.3 else 0)
    mx = [x for x in range(x0 + 1, x1) if a[mouthrow, x, 3] and skin[mouthrow, x] and lum(a[mouthrow, x, :3]) < lum(mid) - 14]
    if prof:                              # in profile the mouth sits just inside the front edge of the face
        fr = np.where(skin[mouthrow])[0]
        if not len(fr): return a
        mc = int(fr.max()) - 1 if side > 0 else int(fr.min()) + 1
    elif mx: mc = int(round(sum(mx) / len(mx)))
    else: mc = int(round(sum((e[0] + e[1]) / 2 for e in eyes) / len(eyes) + side * (2 if len(eyes) == 1 else 1)))
    def put_(x, y, c):
        if 0 <= y < 64 and 0 <= x < 64: a[y, x, :3] = c; a[y, x, 3] = 255
    for op in ops:
        if op == 'moustache_beard':       # 儒: a scholar's moustache and a long chin beard
            xs = range(mc - 2, mc + 3) if not prof else (range(mc - 1, mc + 2) if side > 0 else range(mc - 1, mc + 2))
            for x in xs: put_(x, mouthrow - 1, hairc if x != mc else dark)
            if not prof: put_(mc - 3, mouthrow, dark); put_(mc + 3, mouthrow, dark)
            for j, hw in enumerate((1, 1, 1, 0, 0)):          # beard: three wide at the chin, a point below it
                for i in range(-hw, hw + 1): put_(mc + i, chin - 1 + j, hl if (hw and i == -hw and j < 2 and not prof) else (hairc if j < 3 else dark))
        elif op == 'thin_moustache':      # 纵横: a thin split moustache with dropping ends
            for sgn in (-1, 1):
                if prof and sgn != side: continue
                put_(mc + sgn * 1, mouthrow - 1, dark); put_(mc + sgn * 2, mouthrow - 1, dark); put_(mc + sgn * 3, mouthrow, dark)
        elif op == 'slant_brows':         # 纵横: brows rise toward the outside
            for b_ in brows:
                c0 = (b_[0] + b_[1]) / 2; outer = (1 if c0 > (x0 + x1) / 2 else -1) if not prof else -side
                for x in range(b_[0], b_[1] + 1):
                    if (x - c0) * outer > 0:
                        col = a[browrow, x].copy(); a[browrow, x, :3] = mid; put_(x, browrow - 1, tuple(int(v) for v in col[:3]))
        elif op == 'amber_eyes':          # 杂: bright amber eyes with a white catch, brows lifted (alert)
            iris = (193, 147, 72); white = (239, 243, 244)
            for e in eyes:
                c0 = (e[0] + e[1]) / 2; inner = (-1 if c0 > (x0 + x1) / 2 else 1) if not prof else side
                xs = list(range(e[0], e[1] + 1))
                for x in xs: put_(x, eyerow, iris)
                put_(xs[0] if inner < 0 else xs[-1], eyerow, dark)            # pupil at the inner end
                put_(xs[-1] if inner < 0 else xs[0], eyerow, white)           # catch light at the outer end
            for b_ in brows:
                for x in range(b_[0], b_[1] + 1):
                    col = a[browrow, x].copy(); a[browrow, x, :3] = mid; put_(x, browrow - 1, tuple(int(v) for v in col[:3]))
    return a

def make_body(P, base_key, spec):
    a = layer(); a[P['body']] = P['a'][P['body']]; chin = P['chin']
    if spec.get('trim'):                                          # cut the old weapon: what lies past the arms, and what is not joined sideways to the body
        al = a[..., 3] > 0; core = dilate(erode(al, 4), 4) & al
        sh = np.where(core[chin - 2:chin + 13].any(0))[0]; lo, hi = int(sh.min()), int(sh.max()); pad = spec.get('trim_pad', 8); c0 = (lo + hi) // 2
        for y in range(64):
            row = al[y]
            if not row.any(): continue
            keep = np.zeros(64, bool)
            if row[lo:hi + 1].any():
                xs = np.where(row[lo:hi + 1])[0] + lo; l, r = xs.min(), xs.max()
                while l > 0 and row[l - 1]: l -= 1
                while r < 63 and row[r + 1]: r += 1
                keep[max(l, lo - pad):min(r, hi + pad) + 1] = True
            a[y, ~keep] = 0
        k = dilate(erode(a[..., 3] > 0)) & (a[..., 3] > 0); a[~k] = 0
    al_ = a[..., 3] > 0
    if spec.get('split'):
        # a robe of two halves split at the centre seam (owner 1 Dec 09:53, 阴阳: half black, half white; the dark orb in the right hand
        # against the white half, the light orb in the left hand against the black half). The character's right half takes the
        # 'right' map. Seen from the side only the near half shows; turned, the seam sits off centre toward the turn.
        fx, fy = spec['_fx'], spec['_fy']; rx = -fy; xs_ = np.arange(64)[None, :].repeat(64, 0)
        sh = np.where(al_[chin - 2:chin + 9].any(0))[0]; R = (sh.max() - sh.min()) / 2 + 1 if len(sh) else 12; cx0 = P['cx']
        if abs(rx) < 0.3: right = np.full((64, 64), fx > 0)
        else:
            seam = cx0 + fx * R if fy >= 0 else cx0 - fx * R; right = (xs_ + 0.5 - seam) * np.sign(rx) > 0
        rmask = al_ & right
        a_r = remap(a, rmask, ROLES[base_key], dict(spec.get('body_map', {}), **spec['split']))
        a = remap(a, al_ & ~right, ROLES[base_key], spec.get('body_map', {})); a[rmask] = a_r[rmask]
    else:
        a = remap(a, al_, ROLES[base_key], spec.get('body_map', {}))
    cx = int(round(P['cx']))
    for off in sorted(spec.get('slim', ()), key=lambda o: -abs(o)):
        c = cx + off
        if off < 0: a[chin - 3:, 1:c + 1] = a[chin - 3:, 0:c].copy(); a[chin - 3:, 0] = 0
        else: a[chin - 3:, c:63] = a[chin - 3:, c + 1:64].copy(); a[chin - 3:, 63] = 0
    return a

def build(bases, name, k, xform=None, raw=False):
    # xform (PX48 attacks): called with the weapon layers (front, back) and the pose numbers before they are stamped; returns new
    # (front, back). None = the standing sprite, unchanged.
    S = dict(CHARS[name]); yaw = math.radians(45 * k); fx, fy = math.sin(yaw), math.cos(yaw); S['_fy'] = fy; S['_fx'] = fx
    rx, ry = -fy, fx                                              # the character's right on screen, and how near the viewer it is
    B = bases[S['body']].parts(k); hb = S.get('head') or S['body']; H = bases[hb].parts(k)
    body = make_body(B, S['body'], S); head = make_head(H, hb, S)
    # a transplanted head goes where the body's own head was: head centre on head centre, chin row on chin row
    dy = (B['chin'] - H['chin'] + CONFIG['HEAD_SINK'] + S.get('head_dy', 0)) if hb != S['body'] else 0; dx = int(round(B['hcx'] - H['hcx'])) if hb != S['body'] else 0
    hd = layer(); stamp(hd, head, dx, dy)
    if hb != S['body']:                                           # neck: each central column of the head runs down until it meets the body
        hmask = hd[..., 3] > 0; bmask = body[..., 3] > 0; c0 = int(round(B['hcx']))
        for x in range(c0 - 4, c0 + 5):
            col = np.where(hmask[:H['chin'] + dy + 1, x])[0]
            if not len(col): continue
            y0 = int(col.max()); below = np.where(bmask[y0 + 1:, x])[0]
            if len(below) and 0 < below[0] <= CONFIG['NECK_MAX']:
                src = hd[y0, x].copy()
                if lum(src[:3]) < 30 and y0 > 0 and hmask[y0 - 1, x]: src = hd[y0 - 1, x].copy()
                for y in range(y0, y0 + 1 + int(below[0])):
                    if not hmask[y, x] or y == y0: hd[y, x] = src
    hm = hd[..., 3] > 0; hys, hxs = np.where(hm); dtop = int(hys.min()); dcx = float(hxs[hys <= dtop + 9].mean())
    sh = np.where((body[B['chin'] - 2:B['chin'] + 9, :, 3] > 0).any(0))[0]; R = (sh.max() - sh.min()) / 2 + 1 if len(sh) else 12
    cx = B['cx']; ground = B['ground']; hy = B['chin'] + 19
    hands = {'R': (cx + rx * R + fx * 2, hy + ry * 2, ry), 'L': (cx - rx * R + fx * 2, hy - ry * 2, -ry)}
    back, front = layer(), layer()
    def tgt(depth): return front if depth >= -0.3 else back
    for w in S.get('weapons', ()):
        p = layer(); kind, side = w[0], w[1]; hxp, hyp, dep = hands[side]; out = rx if side == 'R' else -rx
        if kind == 'bow':        # tall recurved bow held upright
            for i in range(-11, 12):
                bx = hxp + out * (4 - 3.4 * (i / 11) ** 2) + fx * 1
                put(p, bx, hyp - 4 + i, RAMPS['wood'][4]); put(p, bx - out, hyp - 4 + i, RAMPS['wood'][2])
        elif kind == 'orb':      # one glowing orb above the hand
            disc(p, hxp + out * 2, hyp - 7, 3, RAMPS[w[2] if len(w) > 2 else 'offwhite'])
        elif kind == 'wheel':    # bronze throwing wheel held out at the side, face to the front
            disc(p, hxp + out * 5, hyp - 1, 6, RAMPS['gold'], ring=True); disc(p, hxp + out * 5, hyp - 1, 1.2, RAMPS['gold'])
            for t in range(4): line(p, (hxp + out * 5, hyp - 1), (hxp + out * 5 + 5 * math.cos(t * math.pi / 2 + 0.6), hyp - 1 + 5 * math.sin(t * math.pi / 2 + 0.6)), 1, RAMPS['gold'], tone=2)
        elif kind == 'staff':    # envoy's staff with a tassel, held upright
            line(p, (hxp + out * 1, hyp - 26), (hxp + out * 1, ground - 1), 2, RAMPS['wood']); disc(p, hxp + out * 1, hyp - 27, 1.6, RAMPS['gold'])
            for i in range(5): put(p, hxp + out * 3, hyp - 25 + i, RAMPS['vermilion'][3 + i % 2]); put(p, hxp + out * 4, hyp - 24 + i, RAMPS['vermilion'][2 + i % 2])
        elif kind == 'hoe':      # heavy bronze hoe, shaft over the shoulder side, blade up
            line(p, (hxp + out * 1 - fx * 3, hyp + 8), (hxp + out * 3 + fx * 4, hyp - 24), 2, RAMPS['wood'])
            for i in range(6):
                for j in range(4): put(p, hxp + out * 3 + fx * 4 + (i - 1) * (1 if fx >= 0 else -1) * (1 if abs(fx) > 0.3 else out), hyp - 25 + j, RAMPS['gold'][5 - j])
        stamp(tgt(dep), inked(p))
    # two orbs for 阴阳: dark on the right hand, light on the left
    cr = layer(); c = S.get('crest')
    if c == 'board' or c == 'crown':       # flat board cap (儒, rising to the back) / the 冕 crown board with bead strings (Kaymuse)
        ramp = RAMPS['lac_brown' if c == 'board' else 'blacksilk']; half = 6 if abs(fx) < 0.3 else 7
        rise = 2.0 if c == 'board' else 0.0
        for i in range(-half, half + 1):
            y0 = dtop - 2 + int(round((i / half) * fx * rise)) - (2 if c == 'board' else 0)
            put(cr, dcx + i, y0, ramp[6] if c == 'board' else ramp[5]); put(cr, dcx + i, y0 + 1, ramp[4] if c == 'board' else ramp[3]); put(cr, dcx + i, y0 + 2, ramp[2]) if (c == 'board' or abs(i) < 3) else None
            if abs(i) < 3:
                for j in range(3, 6 if c == 'board' else 4): put(cr, dcx + i, y0 + j, ramp[2 if j < 5 else 1])
        if c == 'board':
            put(cr, dcx + half * (1 if fx >= 0 else -1), dtop - 2 + int(round(fx * rise * (1 if fx >= 0 else -1))), RAMPS['gold'][5])
        else:
            ends = []
            if fy > 0.3 or abs(fx) > 0.3: ends.append(1)
            if fy < -0.3 or abs(fx) > 0.3: ends.append(-1)
            for e in ends:                 # bead strings: across the front (and back) edge when seen from the front or back, one string at each end from the side
                if abs(fx) < 0.3: xs_ = [dcx + b for b in (-4, -2, 0, 2, 4)] if e == (1 if fy > 0 else -1) else []
                else: xs_ = [dcx + e * (1 if fx > 0 else -1) * half, dcx + e * (1 if fx > 0 else -1) * (half - 2)]
                for bx in xs_:
                    for j in range(4): put(cr, bx, dtop + j, RAMPS['jade'][5 if j % 2 == 0 else 2])
    elif c == 'twinplume':                 # two tall plumes rising in a V (纵横)
        for sgn in (-1, 1):
            line(cr, (dcx + sgn * rx * 2 + fx * 1, dtop + 2), (dcx + sgn * rx * 5 + sgn * 0.8 - fx * 2, dtop - 9), 2, RAMPS['green'], taper=True)
    elif c == 'plume':                     # one long plume swept back and down (名)
        p0 = (dcx + fx * 1, dtop + 1); p1 = (dcx - fx * 6, dtop - 5 + abs(fx) * 1); p2 = (dcx - fx * 12, dtop + 6 - fy * 3)
        line(cr, p0, p1, 3, RAMPS['purple']); line(cr, p1, p2, 3, RAMPS['purple'], taper=True)
    elif c == 'cap':                       # the soft retainer's cap rises a little above the skull (杂)
        ramp = RAMPS['paleblue']
        for j in range(6):
            half = (3.0, 4.5, 5.5, 6.5, 7.0, 7.0)[j]
            for i in range(int(-half), int(half) + 1): put(cr, dcx + i, dtop - 5 + j, ramp[max(1, 5 - j // 2 - (i > 2))])
    elif c == 'disc':                      # sun disc between the crescent horns (阴阳)
        disc(cr, dcx + fx * 3, dtop + 5 - fy * 0, 2.2, RAMPS['gold'])
    cr = inked(cr)
    if S.get('orbs'):
        for side, rampn in (('R', 'lac_black'), ('L', 'offwhite')):
            hxp, hyp, dep = hands[side]; out_ = rx if side == 'R' else -rx
            p = layer(); disc(p, hxp + out_ * 2 + fx * 3, hyp - 8, 3, RAMPS[rampn]); stamp(tgt(dep), inked(p))
    if xform: front, back = xform(front, back, dict(hands=hands, rx=rx, ry=ry, fx=fx, fy=fy, ground=ground, cx=cx, chin=B['chin'], hy=hy))
    out = layer(); stamp(out, back)
    if fy < -0.3 and c in ('plume',): pass
    stamp(out, body)
    crest_behind = (c == 'disc' and fy < -0.3)
    if crest_behind: stamp(out, cr)
    stamp(out, hd)
    if not crest_behind: stamp(out, cr)
    stamp(out, front)
    if raw: return out, B, hd
    return finish(out, B, hd), B

def finish(out, B, hd):
    # the outline pass and the one-piece cut on the stacked sprite (split out of build in PX48 so attack frames get the same pass)
    out = out.copy(); cx = B['cx']; ground = B['ground']
    al = out[..., 3] > 0; edge = al & ~erode(al)
    for y, x in zip(*np.where(edge)):
        if lum(out[y, x, :3]) > 30: out[y, x, :3] = CONFIG['INK']
    seen = np.zeros_like(al); ys, xs = np.where(al); s0 = (int(B['chin'] + 8), int(round(cx)))
    if not al[s0]: s0 = (int(ys[len(ys) // 2]), int(xs[len(xs) // 2]))
    st = [s0]; seen[s0] = True
    hp = np.where(hd[..., 3] > 0); h0 = (int(hp[0][len(hp[0]) // 2]), int(hp[1][len(hp[0]) // 2])); st.append(h0); seen[h0] = True
    while st:
        y, x = st.pop()
        for ddy in (-1, 0, 1):
            for ddx in (-1, 0, 1):
                yy, xx = y + ddy, x + ddx
                if 0 <= yy < 64 and 0 <= xx < 64 and al[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
    out[~seen] = 0; out[ground + 1:] = 0
    return out

# ---------- the cast as data ----------
CHARS = {
    'ru':   dict(title='儒甲 君子', body='fa', head='dao', cut_topknot=True, crest='board', head_dy=-2, face=('moustache_beard',),
                 body_map={'plate': 'lac_brown', 'metal': 'gold', 'cloth': 'ochre', 'gold': 'gold', 'belt': 'ochre'}, weapons=[('bow', 'L')]),
    'yy':   dict(title='阴阳甲 太极', body='dao', head='fa', crest='disc', orbs=True, split={'robe': 'offwhite', 'plate': 'silver'},
                 body_map={'robe': 'blacksilk', 'plate': 'lac_black'}, head_map={'plate': 'lac_black', 'metal': 'silver', 'gold': 'silver', 'cloth': 'silver'}),
    'za':   dict(title='杂甲 门客', body='fa', head='dao', cut_topknot=True, trim=True, head_dy=-1, crest='cap', face=('amber_eyes',), head_map={'hair': 'paleblue'},
                 body_map={'plate': 'lac_brown', 'metal': 'gold', 'cloth': 'paleblue', 'gold': 'gold', 'belt': 'paleblue'}, weapons=[('orb', 'R', 'paleblue')]),
    'ming': dict(title='名甲 辩者', body='fa', trim=True, crest='plume',
                 body_map={'plate': 'lac_brown', 'metal': 'silver', 'cloth': 'purple', 'gold': 'silver', 'belt': 'purple'},
                 head_map={'plate': 'lac_brown', 'metal': 'silver', 'gold': 'silver', 'cloth': 'silver'}, weapons=[('wheel', 'R')]),
    'zh':   dict(title='纵横甲 说客', body='fa', head='dao', cut_topknot=True, face=('thin_moustache', 'slant_brows'), trim=True, crest='twinplume', head_map={'hair': 'lac_brown'}, brow_band='gold',
                 body_map={'metal': 'gold', 'cloth': 'green', 'gold': 'gold', 'belt': 'green'}, weapons=[('staff', 'R')]),
    'nong': dict(title='农甲 耕者', body='mo', trim=True, mask_to_skin=True, head_map={'metal': 'straw'},
                 body_map={'cloth': 'blue'}, weapons=[('hoe', 'R')]),
    'kaymuse': dict(title='Kaymuse', body='dao', head='dg', crest='crown', lips=True,
                    body_map={'robe': 'blacksilk', 'plate': 'blacksilk'}),
}

def measure(a):
    al = a[..., 3] > 0; ys, xs = np.where(al); key = (a[..., 0].astype(int) << 16) | (a[..., 1].astype(int) << 8) | a[..., 2]; key[~al] = -1
    single = sum(1 for y, x in zip(ys, xs) if not any(0 <= y + dy < 64 and 0 <= x + dx < 64 and key[y + dy, x + dx] == key[y, x] for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))))
    edge = al & ~erode(al); ink = sum(1 for y, x in zip(*np.where(edge)) if lum(a[y, x, :3]) <= 30)
    return dict(h=int(ys.max() - ys.min() + 1), w=int(xs.max() - xs.min() + 1), low=int(ys.max()), top=int(ys.min()), colours=len(set(key[al].tolist())),
                single=100 * single / al.sum(), ink=100 * ink / max(1, edge.sum()), semi=int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum()),
                side=bool(al[:, 0].any() or al[:, 63].any()))

def main(root, out, names):
    os.makedirs(out, exist_ok=True)
    bases = {k: Base(k, root) for k in FOLDER}
    print('chin rows:', {k: b.chin for k, b in bases.items()})
    total = 0
    for name in names:
        strip = np.zeros((64, 512, 4), np.uint8); fails = []; ms = []
        for k, d in enumerate(ORDER):
            s, B = build(bases, name, k); strip[:, k * 64:(k + 1) * 64] = s; m = measure(s); ms.append(m)
            f = []
            if not 54 <= m['h'] <= 63: f.append('height %d' % m['h'])
            if m['low'] != B['ground']: f.append('feet row')
            if m['ink'] < 94: f.append('outline %d%%' % m['ink'])
            if m['semi']: f.append('semi-alpha')
            if m['side']: f.append('touches the side')
            if f: fails.append(d + ': ' + ', '.join(f))
        Image.fromarray(strip).save(os.path.join(out, f'{name}_8dir_1x.png'))
        print(('PASS ' if not fails else 'FAIL ') + f"{name}: h {min(m['h'] for m in ms)}-{max(m['h'] for m in ms)} colours {min(m['colours'] for m in ms)}-{max(m['colours'] for m in ms)} single {min(m['single'] for m in ms):.0f}-{max(m['single'] for m in ms):.0f}%")
        for l in fails: print('   ', l)
        total += len(fails)
    return total == 0

if __name__ == '__main__':
    FOLDER.update(eval(open(os.path.join(sys.argv[1], 'bases.txt')).read()))
    sys.exit(0 if main(sys.argv[1], sys.argv[2], sys.argv[3:] or list(CHARS)) else 1)
