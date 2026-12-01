# Qin Chibi Court: champions redrawn in code from the PixelLab anchor (DG and 墨甲), cocolito method 2:
# a small 3D model (list of simple parts) rendered at sprite size, one sample per pixel, tones from the anchor's ramps, ink outline.
# One model gives all 8 directions. The grids are written into klad (pixel layer) and exported from there.
# Run: python3 champ_render.py NAME OUTDIR      (NAME = a key of CHAMPS; needs numpy, Pillow, the klad CLI)
import sys, os, math, subprocess
import numpy as np
from PIL import Image

# ===== CONFIG =====
CONFIG = {
    # klad binary
    'KLAD': '/home/claude/kladsrc/target/linux/release/klad',
    # frame size, pixels (PixelLab anchor: 64)
    'FRAME': 64,
    # camera pitch down from level, degrees (anchor view "low top-down")
    'PITCH': 18,
    # light direction in camera space: x right, y up, z toward the viewer (anchor: upper left, front)
    'LIGHT': (-0.55, 0.62, 0.56),
    # tone thresholds on the light value (deep, shadow, base, light, highlight)
    'BANDS': (-0.12, 0.22, 0.58, 0.9),
    # height of the tallest view with outline, pixels (anchor 58-63)
    'HEIGHT': 61,
    # row of the lowest pixel (anchor 61-62)
    'GROUND': 62,
    # depth step that draws an ink line between two parts, model units
    'INK_STEP': 4.0,
}
# Ramps taken from the anchor sprites' own colours (dark to light): purple shadows, warm lights.
RAMPS = {
    'lac':    ['#110d19', '#1b0f20', '#2f1e2d', '#4b4561', '#705265'],
    'cloth':  ['#57546d', '#888d99', '#aeb2b7', '#dcd3bd', '#f2ecd9'],
    'silver': ['#3c364f', '#57546d', '#8c97a7', '#cbd2e4', '#eff3f4'],
    'bronze': ['#5e3d27', '#76512c', '#97723d', '#c19348', '#f1c76c'],
    'skin':   ['#924b36', '#d27763', '#e98f74', '#f0b58d', '#f9cda8'],
    'boot':   ['#110d19', '#1b0f20', '#241626', '#2f1e2d', '#432a26'],
}
INK = '#000105'
ORDER = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']

# ---------- shapes (signed distance, vectorised over points P of shape (N, 3); x right, y up, z = the character's front) ----------
def sph(c, r): return lambda P: np.linalg.norm(P - c, axis=1) - r
def ell(c, r):
    r = np.array(r, float)
    return lambda P: (np.linalg.norm((P - c) / r, axis=1) - 1) * r.min()
def cap(a, b, r1, r2=None):
    a, b = np.array(a, float), np.array(b, float); r2 = r1 if r2 is None else r2
    def f(P):
        ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        return np.linalg.norm(P - (a + t[:, None] * ab), axis=1) - (r1 + t * (r2 - r1))
    return f
def box(c, h, rd=0.5):
    c, h = np.array(c, float), np.array(h, float)
    def f(P):
        q = np.abs(P - c) - h
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - rd
    return f
def cone(y0, y1, r0, r1, zs=0.85):
    def f(P):
        t = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1)
        rad = np.hypot(P[:, 0], P[:, 2] / zs) - (r0 + t * (r1 - r0))
        return np.maximum(rad * zs, np.maximum(y0 - P[:, 1], P[:, 1] - y1))
    return f
def cut(f, g): return lambda P: np.maximum(f(P), -g(P))

# ---------- surface patterns: return (ramp name or None, tone shift) per point ----------
def lamellar(row, y0, cord, plate=3.0):
    # rows of small plates: a dark lace line between rows with a cord stitch on each plate, a seam between plates, a lit top edge
    def f(P):
        u = np.arctan2(P[:, 0], P[:, 2]) * 9.0; v = P[:, 1] - y0
        mat = np.full(len(P), '', object); sh = np.zeros(len(P), int)
        k = np.floor(v / row); uu = np.mod(u + (k % 2) * plate / 2, plate); vv = np.mod(v, row)
        lace = vv < 1.0
        sh[lace] = -2
        mat[lace & (uu > plate * 0.35) & (uu < plate * 0.35 + 1.0)] = cord
        seam = ~lace & (uu < 0.85)
        sh[seam] = -1
        sh[~lace & ~seam & (vv > row - 1.1)] = 1
        return mat, sh
    return f
def band(y0, y1, mat2):
    def f(P):
        mat = np.full(len(P), '', object); mat[(P[:, 1] >= y0) & (P[:, 1] <= y1)] = mat2
        return mat, np.zeros(len(P), int)
    return f
def both(*fs):
    def f(P):
        mat = np.full(len(P), '', object); sh = np.zeros(len(P), int)
        for g in fs:
            m, s = g(P); k = m != ''; mat[k] = m[k]; sh[k] = 0; sh[~k] += s[~k] * (mat[~k] == '')
        return mat, sh
    return f
def apron(half, mat2, inner):
    # front panel of the skirt in cloth, a dark fold line down its middle
    def f(P):
        m, s = inner(P); a = np.arctan2(P[:, 0], P[:, 2])
        k = np.abs(a) < half; m[k] = mat2; s[k] = 0; s[k & (np.abs(a) < 0.07)] = -2; s[k & (np.abs(np.abs(a) - half) < 0.06)] = -2
        return m, s
    return f

# ---------- champions as data: parts (name, shape, ramp, pattern), eye points, height ----------
def fa():
    hy = 38.0
    helm = cut(sph((0, hy, 0), 12.3), box((0, hy - 5.0, 11), (9.0, 7.2, 8), 1.0))
    P = [
        ('bootL', ell((4.6, 1.9, 1.6), (3.0, 2.1, 4.4)), 'boot', None),
        ('bootR', ell((-4.6, 1.9, 1.6), (3.0, 2.1, 4.4)), 'boot', None),
        ('legL', cap((4.2, 10, 0), (4.6, 3.2, 0.4), 3.0), 'lac', band(4.2, 5.4, 'silver')),
        ('legR', cap((-4.2, 10, 0), (-4.6, 3.2, 0.4), 3.0), 'lac', band(4.2, 5.4, 'silver')),
        ('skirt', cone(8.0, 19.0, 11.2, 8.4), 'lac', apron(0.42, 'cloth', lamellar(2.75, 8.0, 'cloth'))),
        ('torso', ell((0, 23.2, 0), (9.2, 7.6, 7.2)), 'lac', both(band(17.6, 19.4, 'silver'), lamellar(3.4, 19.4, 'cloth'))),
        ('collar', ell((0, 29.6, 0.6), (5.6, 2.2, 5.0)), 'cloth', None),
        ('capL', ell((10.8, 27.8, 0), (4.9, 4.2, 5.2)), 'lac', band(22.0, 25.4, 'silver')),
        ('capR', ell((-10.8, 27.8, 0), (4.9, 4.2, 5.2)), 'lac', band(22.0, 25.4, 'silver')),
        ('uarmL', cap((10.8, 26, 0), (12.4, 20, 1.2), 3.1), 'cloth', None),
        ('uarmR', cap((-10.8, 26, 0), (-12.6, 20, 2.0), 3.1), 'cloth', None),
        ('farmL', cap((12.4, 20, 1.2), (12.0, 15.6, 3.0), 2.9), 'lac', band(15.0, 16.6, 'silver')),
        ('farmR', cap((-12.6, 20, 2.0), (-12.4, 16.2, 5.0), 2.9), 'lac', band(15.4, 17.0, 'silver')),
        ('handL', sph((11.8, 14.0, 3.6), 2.4), 'skin', None),
        ('handR', sph((-12.4, 14.6, 5.8), 2.4), 'skin', None),
        # jian: straight double-edged bronze sword, point down and forward in the right hand
        ('guard', box((-12.5, 13.2, 6.6), (2.6, 0.5, 1.0), 0.4), 'bronze', None),
        ('grip', cap((-12.3, 17.4, 4.6), (-12.5, 13.4, 6.4), 1.0), 'boot', None),
        ('blade', cap((-12.5, 13.0, 6.8), (-13.6, 1.2, 13.0), 1.25, 0.5), 'silver', None),
        ('head', sph((0, hy, 0), 11.4), 'skin', None),
        ('helm', helm, 'lac', band(hy + 1.0, hy + 2.8, 'silver')),
        ('ridge', cap((0, hy + 12.3, -7.5), (0, hy + 12.5, 5.5), 1.1), 'silver', None),
        ('cheekL', ell((10.3, hy - 5.4, 0.6), (2.2, 5.2, 3.8)), 'lac', band(hy - 10.6, hy - 9.0, 'silver')),
        ('cheekR', ell((-10.3, hy - 5.4, 0.6), (2.2, 5.2, 3.8)), 'lac', band(hy - 10.6, hy - 9.0, 'silver')),
        ('neckguard', ell((0, hy - 8.4, -4.6), (10.4, 3.6, 8.0)), 'lac', lamellar(2.4, hy - 12.0, 'cloth')),
        # 獬豸 horn: rises from the brow and hooks forward
        ('horn1', cap((0, hy + 9.0, 7.0), (0, hy + 18.5, 7.4), 2.4, 1.7), 'bronze', None),
        ('horn2', cap((0, hy + 18.5, 7.4), (0, hy + 20.4, 11.4), 1.7, 0.8), 'bronze', None),
    ]
    eyes = [(-4.3, hy - 3.6, 10.4), (4.3, hy - 3.6, 10.4)]
    return dict(parts=P, eyes=eyes, eye='narrow', mouth=(0, hy - 8.2, 9.6), title='法甲 廷尉')

CHAMPS = {'fa': fa}

# ---------- renderer ----------
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def render(model, yaw_deg, scale):
    N = CONFIG['FRAME']; ph = math.radians(CONFIG['PITCH']); yw = math.radians(yaw_deg)
    parts = model['parts']
    c, s = math.cos(yw), math.sin(yw)
    R = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])            # camera space -> model space
    right = np.array([1.0, 0, 0]); up = np.array([0, math.cos(ph), -math.sin(ph)]); fwd = np.array([0, -math.sin(ph), -math.cos(ph)])
    ii, jj = np.meshgrid(np.arange(N), np.arange(N))
    sx = (ii.ravel() - (N - 1) / 2) / scale; sy = ((N - 1) / 2 - jj.ravel()) / scale + 29.0
    O = sx[:, None] * right + sy[:, None] * up - 80.0 * fwd
    def dist(Pc):
        Pm = Pc @ R.T
        D = np.stack([f(Pm) for _, f, _, _ in parts], 1)
        return D, Pm
    t = np.zeros(len(O)); hit = np.zeros(len(O), bool)
    for _ in range(70):
        D, _ = dist(O + t[:, None] * fwd); d = D.min(1)
        hit = d < 0.25
        t = np.where(hit | (t > 170), t, t + np.maximum(d * 0.9, 0.2))
    Pc = O + t[:, None] * fwd
    D, Pm = dist(Pc); pid = D.argmin(1); hit = (D.min(1) < 0.6) & (t < 170)
    e = 0.35; nrm = np.zeros((len(O), 3))
    for a in range(3):
        dv = np.zeros(3); dv[a] = e
        nrm[:, a] = dist(Pc + dv)[0].min(1) - dist(Pc - dv)[0].min(1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-6)
    L = np.array(CONFIG['LIGHT']); L = L / np.linalg.norm(L)
    ndl = nrm @ L
    # hard cast shadow: march from the surface toward the light
    ts = np.full(len(O), 1.2); shadow = np.zeros(len(O), bool)
    for _ in range(26):
        d = dist(Pc + nrm * 0.6 + ts[:, None] * L)[0].min(1)
        shadow |= (d < 0.15) & (ts < 30)
        ts += np.maximum(d, 0.35)
    b = CONFIG['BANDS']
    tone = np.digitize(ndl, b)                                   # 0..4
    tone = np.where(shadow, np.minimum(tone, 1), tone)
    mats = np.array([p[2] for p in parts], object)[pid]
    for k, (_, _, _, pat) in enumerate(parts):
        m = hit & (pid == k)
        if pat is None or not m.any(): continue
        mm, sh = pat(Pm[m])
        cur = mats[m]; cur[mm != ''] = mm[mm != '']; mats[m] = cur
        tone[m] = np.clip(tone[m] + sh, 0, 4)
    depth = np.where(hit, t, 1e9).reshape(N, N); hit2 = hit.reshape(N, N)
    return dict(hit=hit2, mat=mats.reshape(N, N), tone=tone.reshape(N, N), depth=depth, pid=np.where(hit, pid, -1).reshape(N, N),
                R=R, right=right, up=up, fwd=fwd, scale=scale)

def project(r, pm):
    # model point -> pixel (x, y) and its depth along the view
    pc = np.array(pm) @ r['R']                                    # model -> camera (R is orthonormal)
    N = CONFIG['FRAME']
    x = pc @ r['right'] * r['scale'] + (N - 1) / 2
    y = (N - 1) / 2 - (pc @ r['up'] - 29.0) * r['scale']
    return int(round(x)), int(round(y)), (pc + 80.0 * r['fwd']) @ r['fwd']

def compose(model, r):
    N = CONFIG['FRAME']
    names = [INK] + [c for ramp in RAMPS.values() for c in ramp]
    idx = {c: i for i, c in enumerate(names)}
    g = np.full((N, N), -1, int)
    for y in range(N):
        for x in range(N):
            if r['hit'][y, x]: g[y, x] = idx[RAMPS[r['mat'][y, x]][int(r['tone'][y, x])]]
    # inner lines: at a depth step the farther pixel turns ink (big step) or its ramp's deepest tone (small step, other part)
    for y in range(N):
        for x in range(N):
            if not r['hit'][y, x]: continue
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < N and 0 <= xx < N and r['hit'][yy, xx] and r['pid'][yy, xx] != r['pid'][y, x]:
                    step = r['depth'][y, x] - r['depth'][yy, xx]
                    if step > CONFIG['INK_STEP']: g[y, x] = 0
                    elif step > 1.2 and g[y, x] != 0: g[y, x] = idx[RAMPS[r['mat'][y, x]][0]]
    # face: eyes and mouth stamped at the screen position of model points, only where the head's skin is visible there
    head = [k for k, p in enumerate(model['parts']) if p[0] == 'head'][0]
    white = idx[RAMPS['silver'][4]]; dark = 0; lid = idx[RAMPS['skin'][1]]
    def skin(x, y): return 0 <= x < N and 0 <= y < N and r['pid'][y, x] == head
    for e in model['eyes']:
        x, y, _ = project(r, e)
        if not (skin(x, y) and skin(x + 1, y) and skin(x - 1, y)): continue
        side = 1 if (np.array(e) @ r['R'])[0] >= 0 else -1
        iris = idx[RAMPS['lac'][2]]
        for dx in (-1, 0, 1):
            if skin(x + dx, y - 1): g[y - 1, x + dx] = dark            # heavy upper lid: a narrow, cold eye
        if skin(x + side, y - 2): g[y - 2, x + side] = idx[RAMPS['boot'][3]]   # brow, raised at the outer end
        if skin(x, y): g[y, x] = dark
        if skin(x - side, y): g[y, x - side] = iris
        if skin(x + side, y): g[y, x + side] = white
        if skin(x, y + 1): g[y + 1, x] = lid
        if skin(x - side, y + 1): g[y + 1, x - side] = lid
    mx, my, _ = project(r, model['mouth'])
    if skin(mx, my) and skin(mx - 1, my) and skin(mx + 1, my) and skin(mx, my + 1):
        g[my, mx] = idx[RAMPS['skin'][0]]; g[my, mx - 1] = idx[RAMPS['skin'][0]]
    # clean-up: a tone pixel with no neighbour of its own colour takes its most common neighbour (keeps rivets: highlight tones stay)
    keep = {idx[rm[4]] for rm in RAMPS.values()} | {0, white}
    g2 = g.copy()
    for y in range(1, N - 1):
        for x in range(1, N - 1):
            v = g[y, x]
            if v < 0 or v in keep: continue
            nb = [g[y + dy, x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx)]
            if v not in nb:
                c = [n for n in nb if n > 0]
                if c: g2[y, x] = max(set(c), key=c.count)
    g = g2
    # ink outline outside the figure
    a = g >= 0; ol = np.zeros_like(a)
    ol[1:] |= a[:-1]; ol[:-1] |= a[1:]; ol[:, 1:] |= a[:, :-1]; ol[:, :-1] |= a[:, 1:]
    g[ol & ~a] = 0
    return g, names

def fit(model):
    # scale so the tallest of the 8 views (with outline) equals CONFIG HEIGHT
    sc = 1.0
    for _ in range(3):
        h = 0
        for k in range(8):
            g, _ = compose(model, render(model, 45 * k, sc))
            rows = np.where((g >= 0).any(1))[0]; h = max(h, rows.max() - rows.min() + 1)
        if h == CONFIG['HEIGHT']: break
        sc *= CONFIG['HEIGHT'] / max(h, 1)
    return sc

def stats(g, names):
    a = g >= 0; ys, xs = np.where(a); N = g.shape[0]
    single = 0
    for y, x in zip(ys, xs):
        v = g[y, x]; n = 0
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < N and 0 <= xx < N and g[yy, xx] == v: n += 1
        single += (n == 0)
    edge = 0; edge_ink = 0
    for y, x in zip(ys, xs):
        if any(not (0 <= y + dy < N and 0 <= x + dx < N) or g[y + dy, x + dx] < 0 for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))):
            edge += 1; edge_ink += (g[y, x] == 0)
    runs = []
    for y in range(N):
        row = g[y]; k = 0
        while k < N:
            if row[k] < 0: k += 1; continue
            j = k
            while j < N and row[j] == row[k]: j += 1
            runs.append(j - k); k = j
    return dict(h=int(ys.max() - ys.min() + 1), w=int(xs.max() - xs.min() + 1), low=int(ys.max()), colours=len(set(g[a].tolist())),
                single=100 * single / a.sum(), ink_edge=100 * edge_ink / edge, run=float(np.mean(runs)), px=int(a.sum()), cx=float(xs.mean()))

def to_png(g, names):
    rgb = np.array([hexrgb(c) for c in names], np.uint8)
    out = np.zeros(g.shape + (4,), np.uint8); m = g >= 0
    out[m, :3] = rgb[g[m]]; out[m, 3] = 255
    return out

CH = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
def to_klad(sheet, names, doc, png):
    K = CONFIG['KLAD']
    subprocess.run(['rm', '-rf', doc])
    subprocess.run([K, 'new', doc, '--pixel', f'{sheet.shape[1]}x{sheet.shape[0]}'], check=True, capture_output=True)
    used = sorted(set(sheet[sheet >= 0].tolist()))
    for i in used:
        subprocess.run([K, 'palette', doc, '--add', names[i], '--name', f'c{i}'], check=True, capture_output=True)
    txt = '\n'.join([f'{CH[i]}=c{i}' for i in used] + [''] + [''.join('.' if v < 0 else CH[v] for v in row) for row in sheet]) + '\n'
    subprocess.run([K, 'pixel', doc, 'l1', '--grid', '-'], input=txt, check=True, capture_output=True, text=True)
    subprocess.run([K, 'export', doc, '-o', png], check=True, capture_output=True)

def main(name, out):
    os.makedirs(out, exist_ok=True)
    model = CHAMPS[name]()
    sc = fit(model)
    grids = []; fails = []
    for k, d in enumerate(ORDER):
        g, names = compose(model, render(model, 45 * k, sc))
        rows = np.where((g >= 0).any(1))[0]
        g = np.roll(g, CONFIG['GROUND'] - rows.max(), axis=0)
        s = stats(g, names); grids.append(g)
        line = f"{d}: h {s['h']} w {s['w']} colours {s['colours']} single {s['single']:.0f}% ink edge {s['ink_edge']:.0f}% run {s['run']:.2f} centre x {s['cx']:.1f}"
        bad = []
        if not 56 <= s['h'] <= 63: bad.append('height outside 56-63')
        if s['low'] != CONFIG['GROUND']: bad.append('feet row')
        if s['ink_edge'] < 94: bad.append('outline not closed')
        if (g[0] >= 0).any() or (g[:, 0] >= 0).any() or (g[:, -1] >= 0).any(): bad.append('touches the frame edge')
        print(('PASS ' if not bad else 'FAIL ') + line + ('' if not bad else '  <- ' + ', '.join(bad)))
        fails += bad
    sheet = np.concatenate(grids, 1)
    png = os.path.join(out, f'{name}_8dir_1x.png')
    to_klad(sheet, names, os.path.join(out, f'{name}_8dir.klad'), png)
    ref = to_png(sheet, names); got = np.array(Image.open(png).convert('RGBA'))
    print('klad export equals the grid:', bool((ref == got).all()), '; semi-alpha pixels', int(((got[..., 3] > 0) & (got[..., 3] < 255)).sum()), '; scale', round(sc, 3))
    return not fails

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
