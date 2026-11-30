# Qin Chibi Court: the Tiger Demon and the gold statues (十二金人) built from the owner's two PixelLab rhino battle mechs
# (owner 30 Nov 14:41 and 14:48: the mechs are the reference for both). Same reuse method as the champions: the mech's own
# painted pixels with its materials remapped; the rhino horn cut; tiger ears, face marks and stripes drawn in code.
# Run: python3 mech_kit.py BASES_DIR OUTDIR
import sys, os, math, colorsys
import numpy as np
from PIL import Image

# ===== CONFIG =====
CONFIG = {
    # ink colour
    'INK': (0, 1, 5),
    # opening radius that cuts the horn and other thin spikes off the head, pixels
    'HORN_OPEN': 2,
    # share of the sprite height (from the top) searched for the head
    'HEAD_SHARE': 0.5,
    # tiger stripes: spacing and thickness in pixels, and how many ramp steps darker a stripe is
    'STRIPE_GAP': 6.0, 'STRIPE_W': 1.6, 'STRIPE_DARK': 3,
}
ORDER = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
RAMPS = {
    # fresh brass-gold bronze (awake), verdigris (asleep), statue gold, black lacquer, vermilion
    'bronze':  [hx(c) for c in ['#2f1e2d', '#432a26', '#5e3d27', '#76512c', '#97723d', '#b98c45', '#d6aa55', '#f1c76c', '#fbe3a0']],
    'patina':  [hx(c) for c in ['#1b1f2a', '#24303a', '#2f4f4a', '#3f6658', '#4f7a6c', '#6b9480', '#8fb09a', '#b5cdb4', '#d6e3cb']],
    'gold':    [hx(c) for c in ['#432a26', '#6a4529', '#8a6130', '#b08a3c', '#cfa94a', '#e6c45e', '#f6dc84', '#fdecae', '#fff6d6']],
    'lacquer': [hx(c) for c in ['#110d19', '#1b0f20', '#241626', '#2f1e2d', '#36232c', '#432a36', '#4b4561', '#705265', '#81809b']],
    'vermilion': [hx(c) for c in ['#2f1e2d', '#40282d', '#5d2620', '#7d2025', '#a8321e', '#c84923', '#e8742a', '#f6aa48', '#fde49a']],
}
# What to build: name, base mech, material map, extras.
BUILDS = {
    'tiger_awake':  dict(base='mech64', plate='bronze', trim='lacquer', tiger=True, eyes=True),
    'tiger_asleep': dict(base='mech64', plate='patina', trim='lacquer', tiger=True, eyes=False),
    'gold_statue':  dict(base='mech48', plate='gold', trim='bronze', tiger=False, eyes=False, cut_horn=True),
}

def hue_class(c):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
    if v < 0.13: return 'ink'
    if s < 0.25 or 0.45 < h < 0.95: return 'plate'          # greys, blue-greys, purples: the armour
    if (h < 0.2) and v > 0.72 and s > 0.3 and (h > 0.09 or s < 0.6): return 'eye'   # amber eye lights
    return 'trim'                                           # browns and reds: shield face, joints
def lum(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def erode(m, r=1):
    for _ in range(r):
        n = m.copy(); n[1:] &= m[:-1]; n[:-1] &= m[1:]; n[:, 1:] &= m[:, :-1]; n[:, :-1] &= m[:, 1:]; n[0] = n[-1] = False; n[:, 0] = n[:, -1] = False; m = n
    return m
def dilate(m, r=1):
    for _ in range(r):
        n = m.copy(); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; m = n
    return m

def remap(a, cls, mapping):
    out = a.copy(); idx = np.full(a.shape[:2], -1, int)
    for role, rname in mapping.items():
        m = cls == role; cols = {}
        for y, x in zip(*np.where(m)):
            c = tuple(int(v) for v in a[y, x, :3]); cols[c] = cols.get(c, 0) + 1
        ramp = RAMPS[rname]; tot = sum(cols.values()) or 1; acc = 0; table = {}
        for c in sorted(cols, key=lum):
            table[c] = min(len(ramp) - 1, int((acc + cols[c] / 2) / tot * len(ramp))); acc += cols[c]
        for y, x in zip(*np.where(m)):
            i = table[tuple(int(v) for v in a[y, x, :3])]; out[y, x, :3] = ramp[i]; idx[y, x] = i
    return out, idx

def build(a, spec, k):
    N = a.shape[0]; yaw = math.radians(45 * k); fx, fy = math.sin(yaw), math.cos(yaw); rx = -fy
    al = a[..., 3] > 0
    cls = np.full((N, N), '', object)
    for y, x in zip(*np.where(al)): cls[y, x] = hue_class(tuple(int(v) for v in a[y, x, :3]))
    rows = np.where(al.any(1))[0]; top, low = int(rows.min()), int(rows.max()); hrow = top + int((low - top) * CONFIG['HEAD_SHARE'])
    out, idx = remap(a, cls, {'plate': spec['plate'], 'trim': spec['trim']})
    plate = RAMPS[spec['plate']]
    eyes = [(y, x) for y, x in zip(*np.where(cls == 'eye')) if y < hrow]
    if spec.get('tiger') or spec.get('cut_horn'):
        # the horn and other thin spikes on the head: what an opening of the silhouette removes in the head rows
        keep = dilate(erode(al, CONFIG['HORN_OPEN']), CONFIG['HORN_OPEN']) & al
        spike = al & ~keep; spike[hrow:] = False
        # only light armour spikes go (the horn), never the shield rim or cannon
        for y, x in zip(*np.where(spike)):
            if cls[y, x] in ('plate', 'ink'): out[y, x] = 0
        al = out[..., 3] > 0
    if spec.get('tiger'):
        cx = float(np.where(al[top:hrow])[1].mean())
        if eyes:
            ey = int(round(np.mean([e[0] for e in eyes]))); ex = float(np.mean([e[1] for e in eyes]))
        else:
            ey, ex = None, cx
        # body and limb stripes: dark bands slanting down and outward from the spine line, on armour only
        g, w, d = CONFIG['STRIPE_GAP'], CONFIG['STRIPE_W'], CONFIG['STRIPE_DARK']
        for y, x in zip(*np.where((cls == 'plate') & al)):
            if ey is not None and abs(y - ey) < 5 and abs(x - ex) < 7: continue          # the face gets its own marks
            if ((abs(x - cx) * 0.75 + y * 0.9) % g) < w and idx[y, x] >= 2:
                out[y, x, :3] = plate[max(0, idx[y, x] - d)]
        # ears: two rounded ears on top of the head
        hx_ = np.where(al[top:top + 12].any(0))[0]
        hc = ex if eyes else float(np.where(al[top:top + 8])[1].mean())
        for sgn in (-1, 1):
            exx = hc + sgn * (5 * abs(rx) + 1.5 * abs(fx)) - fx * 2
            col = np.where(al[:, int(round(exx))])[0] if 0 <= int(round(exx)) < N else []
            ty = (int(col.min()) if len(col) else top) 
            ty = min(ty, top + 6)
            for j, half in enumerate((0, 1, 1)):
                for i in range(-half, half + 1):
                    yy, xx = ty - 3 + j + 1, int(round(exx)) + i
                    if 1 <= yy < N and 1 <= xx < N - 1: out[yy, xx, :3] = plate[6 if (i <= 0 and j < 2) else 4]; out[yy, xx, 3] = 255
            yy, xx = ty - 1, int(round(exx))
            if 1 <= yy < N and 1 <= xx < N - 1: out[yy, xx, :3] = RAMPS['lacquer'][3]
        if eyes and fy > -0.3:
            # face marks: three brow stripes, a pale muzzle with a dark nose and two fangs
            for dxs in (-3, 0, 3):
                for j in range(3):
                    yy, xx = ey - 5 + j + (1 if dxs else 0), int(round(ex + dxs))
                    if 0 <= yy < N and 0 <= xx < N and al[yy, xx]: out[yy, xx, :3] = plate[1]
            mx_, my_ = int(round(ex + fx * 2)), ey + 3
            for j in range(4):
                for i in range(-2, 3):
                    yy, xx = my_ + j, mx_ + i
                    if 0 <= yy < N and 0 <= xx < N and al[yy, xx] and not (j == 3 and abs(i) == 2): out[yy, xx, :3] = plate[8 if j < 2 else 7]
            for i in (-1, 0, 1):
                if al[my_, mx_ + i]: out[my_, mx_ + i, :3] = plate[0]
            if al[my_ + 1, mx_]: out[my_ + 1, mx_, :3] = plate[1]
            for i in (-2, 2):
                if 0 <= my_ + 3 < N and al[my_ + 3, mx_ + i]: out[my_ + 3, mx_ + i, :3] = (255, 250, 236)
                if 0 <= my_ + 4 < N and al[my_ + 4, mx_ + i]: out[my_ + 4, mx_ + i, :3] = (239, 243, 244)
        if eyes:
            for (y, x) in eyes:
                out[y, x, :3] = (253, 228, 154) if spec.get('eyes') else plate[1]
                if spec.get('eyes'):
                    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < N and 0 <= xx < N and al[yy, xx] and (yy, xx) not in eyes and lum(out[yy, xx, :3]) > 40: out[yy, xx, :3] = (232, 116, 42)
    elif eyes:
        for (y, x) in eyes: out[y, x, :3] = plate[2]          # a statue has no eye lights
    # close the outline; drop specks
    al = out[..., 3] > 0; edge = al & ~erode(al)
    for y, x in zip(*np.where(edge)):
        if lum(out[y, x, :3]) > 30: out[y, x, :3] = CONFIG['INK']
    seen = np.zeros_like(al); ys, xs = np.where(al); s0 = (int(ys[len(ys) // 2]), int(xs[len(xs) // 2])); st = [s0]; seen[s0] = True
    while st:
        y, x = st.pop()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                yy, xx = y + dy, x + dx
                if 0 <= yy < N and 0 <= xx < N and al[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; st.append((yy, xx))
    out[~seen] = 0
    return out

def measure(a):
    N = a.shape[0]; al = a[..., 3] > 0; ys, xs = np.where(al); key = (a[..., 0].astype(int) << 16) | (a[..., 1].astype(int) << 8) | a[..., 2]; key[~al] = -1
    single = sum(1 for y, x in zip(ys, xs) if not any(0 <= y + dy < N and 0 <= x + dx < N and key[y + dy, x + dx] == key[y, x] for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))))
    edge = al & ~erode(al); ink = sum(1 for y, x in zip(*np.where(edge)) if lum(a[y, x, :3]) <= 30)
    return dict(h=int(ys.max() - ys.min() + 1), w=int(xs.max() - xs.min() + 1), low=int(ys.max()), colours=len(set(key[al].tolist())), single=100 * single / al.sum(),
                ink=100 * ink / max(1, edge.sum()), semi=int(((a[..., 3] > 0) & (a[..., 3] < 255)).sum()))

def main(root, out):
    os.makedirs(out, exist_ok=True); total = 0
    for name, spec in BUILDS.items():
        frames = []; fails = []; ms = []; m0s = []
        for k, d in enumerate(ORDER):
            a = np.array(Image.open(os.path.join(root, spec['base'], d + '.png')).convert('RGBA'))
            s = build(a, spec, k); frames.append(s); m = measure(s); m0 = measure(a); ms.append(m); m0s.append(m0)
            f = []
            if m['low'] != m0['low']: f.append('feet row')
            if abs(m['h'] - m0['h']) > 6: f.append('height %d vs %d' % (m['h'], m0['h']))
            if m['ink'] < 94: f.append('outline %d%%' % m['ink'])
            if m['semi']: f.append('semi-alpha')
            if f: fails.append(d + ': ' + ', '.join(f))
        Image.fromarray(np.concatenate(frames, 1)).save(os.path.join(out, f'{name}_8dir_1x.png'))
        print(('PASS ' if not fails else 'FAIL ') + f"{name}: h {min(m['h'] for m in ms)}-{max(m['h'] for m in ms)} (mech {min(m['h'] for m in m0s)}-{max(m['h'] for m in m0s)}) colours {min(m['colours'] for m in ms)}-{max(m['colours'] for m in ms)} (mech {min(m['colours'] for m in m0s)}-{max(m['colours'] for m in m0s)}) single {min(m['single'] for m in ms):.0f}-{max(m['single'] for m in ms):.0f}% (mech {min(m['single'] for m in m0s):.0f}-{max(m['single'] for m in m0s):.0f}%)")
        for l in fails: print('   ', l)
        total += len(fails)
    return total == 0

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
