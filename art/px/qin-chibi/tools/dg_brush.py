# Qin Chibi Court: DG's attack as calligraphy (owner 1 Dec 07:58: "for DG use brushstrokes for his attack as calligraphy style").
# Each stab writes one ink stroke along his facing, starting at the dagger's tip (the blade stays visible and writes the stroke), painted with klad's brushes (klad stroke: the 'ink' pen for the pressed head and
# body, 'flat-bristle' for the dry flying-white tail) on a 4x canvas, then baked to pixels: 4x4 mean coverage, hard cut, two of DG's own
# colours (ink, wash), lone pixels removed. It is an EFFECT sheet in 128 px cells drawn by the game around his 64 px attack cell
# (dg_attack.py, same rows, same frames, same milliseconds): press (strike), full stroke with dry tail and ink flecks (hit), dry remains
# (recover); nothing on the wind-up and stand frames. In the views that face away the stroke is drawn UNDER him.
# Run: python3 -I dg_brush.py ROTATIONS_DIR ROBE_OPTIONS_PNG DG_ATTACK_DIR OUTDIR [KLAD_BINARY]
import sys, os, json, subprocess, shutil, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import dg_attack as A
from move_loops import gif

# ===== CONFIG =====
CONFIG = {
    # klad binary (built from github.com/klad-app/klad, klad-cli)
    'KLAD': '/home/claude/kladsrc/target/linux/release/klad',
    # effect cell, sprite pixels (the 64 px sprite cell sits in its middle), and the paint canvas scale
    'CELL': 128, 'SCALE': 4,
    # stroke length on screen, sprite pixels: side view, diagonal views, front view
    'LEN': {'side': 26, 'diag': 23, 'front': 18},
    # the stroke starts this far behind the dagger's tip and bows this far off the straight line at its middle, sprite pixels
    'BACK': 3, 'BOW': 4,
    # brush sizes on the paint canvas: the ink pen, the dry bristle tail, the dry remains, the flecks
    'SIZE_INK': 34, 'SIZE_DRY': 30, 'SIZE_REMAIN': 26, 'SIZE_FLECK': 9,
    # ink pen pressure along the stroke (position 0-1, pressure): pressed head, full body, lifting tail
    'PRESS': [(0.0, 0.7), (0.12, 1.0), (0.4, 0.9), (0.62, 0.4), (0.72, 0.05)],
    # share of the stroke written on the strike frame; where the dry tail starts; where the dry remains start
    'STRIKE_SHARE': 0.6, 'DRY_FROM': 0.5, 'REMAIN_FROM': 0.15, 'PEN_TO': 0.72,
    # a pixel is kept when this share of it is covered: full strokes, dry remains
    'CUT': 0.5, 'CUT_REMAIN': 0.45,
    # ink flecks past the tip on the hit frame: (along as a share of the length, across in sprite pixels)
    'FLECKS': [(1.08, -2.0), (1.16, 1.5), (0.95, 4.0)],
    # the two colours, snapped to DG's own sprite colours: ink, and the wash used for the dry remains and tail edge
    'C_INK': (0, 1, 5), 'C_WASH': (52, 62, 86),
    # coverage under which a kept pixel of the tail half is wash instead of ink
    'WASH_UNDER': 0.7,
    # which frames carry which stage
    'STAGE': {'strike': 'strike', 'hit': 'hit', 'recover': 'remain'},
    # checks: the hit stroke must be at least this long (side view) and start within this many pixels of the dagger's tip
    'MIN_LEN': 20, 'HAND_NEAR': 5,
}

def klad(*a):
    r = subprocess.run([CONFIG['KLAD'], *[str(x) for x in a]], capture_output=True, text=True)
    if r.returncode: raise SystemExit('klad ' + ' '.join(str(x) for x in a[:3]) + ': ' + r.stderr[-300:])
    return r.stdout

def path_pts(o, u, L, t0, t1, n=14):
    # points along the bowed stroke between shares t0 and t1 of its length (sprite pixels)
    nrm = np.array([-u[1], u[0]]); nrm = nrm if nrm[1] <= 0 else -nrm
    ts = np.linspace(t0, t1, n)
    return ts, [o + u * (t * L - CONFIG['BACK']) + nrm * CONFIG['BOW'] * math.sin(math.pi * min(max(t, 0), 1)) for t in ts]

def press(t):
    P = CONFIG['PRESS']
    for (a, pa), (b, pb) in zip(P, P[1:]):
        if a <= t <= b: return pa + (pb - pa) * (t - a) / (b - a)
    return P[-1][1]

def paint(doc, o, u, L, stage):
    S = CONFIG['SCALE']; W = CONFIG['CELL'] * S
    if os.path.exists(doc): shutil.rmtree(doc) if os.path.isdir(doc) else os.remove(doc)
    klad('new', doc, '--width', W, '--height', W)
    fmt = lambda ts, ps, pr: ' '.join(f'{p[0] * S:.1f},{p[1] * S:.1f},{pr(t):.2f}' for t, p in zip(ts, ps))
    if stage in ('strike', 'hit'):
        end = CONFIG['STRIKE_SHARE'] if stage == 'strike' else CONFIG['PEN_TO']
        ts, ps = path_pts(o, u, L, 0.0, end)
        # on the strike frame the pen is still pressed at the stroke's leading end
        klad('stroke', doc, 'l1', '--brush', 'ink', '--size', CONFIG['SIZE_INK'], '--color', '#000000',
             '--points=' + fmt(ts, ps, (lambda t: max(press(t), 0.55)) if stage == 'strike' else press))
    if stage == 'hit':
        ts, ps = path_pts(o, u, L, CONFIG['DRY_FROM'], 1.04)
        klad('stroke', doc, 'l1', '--brush', 'flat-bristle', '--size', CONFIG['SIZE_DRY'], '--color', '#000000', '--points=' + fmt(ts, ps, lambda t: 0.9))
        nrm = np.array([-u[1], u[0]])
        for al, ac in CONFIG['FLECKS']:
            p = (o + u * (al * L - CONFIG['BACK']) + nrm * ac) * S
            klad('stroke', doc, 'l1', '--brush', 'ink', '--size', CONFIG['SIZE_FLECK'], '--color', '#000000', '--points=' + f'{p[0]:.1f},{p[1]:.1f},1 {p[0] + 2:.1f},{p[1] + 1:.1f},1')
    if stage == 'remain':
        ts, ps = path_pts(o, u, L, CONFIG['REMAIN_FROM'], 1.0)
        klad('stroke', doc, 'l1', '--brush', 'flat-bristle', '--size', CONFIG['SIZE_REMAIN'], '--color', '#000000', '--points=' + fmt(ts, ps, lambda t: 0.9))
    png = doc[:-5] + '_4x.png'; klad('export', doc, '-o', png)
    return np.array(Image.open(png).convert('RGBA'))[..., 3].astype(float) / 255

def bake(cov4, o, u, L, stage, ink, wash):
    S = CONFIG['SCALE']; C = CONFIG['CELL']; cov = cov4.reshape(C, S, C, S).mean((1, 3))
    keep = cov >= (CONFIG['CUT_REMAIN'] if stage == 'remain' else CONFIG['CUT'])
    # lone pixels (no neighbour in 8 directions) go, except the flecks' own
    p = np.pad(keep, 1); nb = sum(p[1 + dy:C + 1 + dy, 1 + dx:C + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))
    keep &= nb > 0
    ys, xs = np.where(keep); al = ((np.stack([xs, ys], 1) + 0.5 - o) @ u + CONFIG['BACK']) / L
    img = np.zeros((C, C, 4), np.uint8)
    for y, x, a in zip(ys, xs, al):
        dry = cov[y, x] < CONFIG['WASH_UNDER'] and (stage == 'remain' or a >= CONFIG['DRY_FROM'])
        img[y, x] = (*(wash if dry else ink), 255)
    return img

def main(rot, opts, atk, outdir, kbin=None):
    if kbin: CONFIG['KLAD'] = kbin
    out = os.path.join(outdir, 'dg_brush'); src = os.path.join(out, 'klad_src'); os.makedirs(src, exist_ok=True)
    meta = json.load(open(os.path.join(atk, 'dg_attack.json'))); tags = meta['tags']; ms = meta['ms']
    sheet64 = np.array(Image.open(os.path.join(atk, 'dg_attack_8dir_1x.png')).convert('RGBA'))
    C = CONFIG['CELL']; off = (C - 64) // 2; res = []; rows = []; comp_rows = []; lens = {}; near = {}; cnt = {}
    for vi, view in enumerate(D.ORDER):
        base = np.array(Image.open(os.path.join(rot, view + '.png')).convert('RGBA'))
        pal = np.array(sorted({tuple(int(v) for v in p[:3]) for p in base[base[..., 3] > 0]}))
        snap = lambda c: tuple(int(v) for v in pal[np.argmin(((pal - np.array(c)) ** 2).sum(1))])
        ink, wash = snap(CONFIG['C_INK']), snap(CONFIG['C_WASH'])
        f = np.array(A.CONFIG['NORTH_DIR'] if view == 'north' else D.DIRS[view]['f'], float)
        kind = 'diag' if view == 'north' else 'side' if abs(f[1]) < 0.1 else 'front' if abs(f[0]) < 0.1 else 'diag'
        u = f / np.linalg.norm(f); L = CONFIG['LEN'][kind]; o = np.array(A.CONFIG['HAND'][view], float) + off + u * A.CONFIG['BLADE'][kind]
        under = view in A.CONFIG['BEHIND']; cells = []; comps = []
        for fi, tag in enumerate(tags):
            eff = np.zeros((C, C, 4), np.uint8); stage = CONFIG['STAGE'].get(tag)
            if stage:
                eff = bake(paint(os.path.join(src, f'{view}_{stage}.klad'), o, u, L, stage), o, u, L, stage, ink, wash)
                ys, xs = np.where(eff[..., 3] > 0); al = (np.stack([xs, ys], 1) + 0.5 - o) @ u
                cnt[(view, stage)] = len(ys)
                if stage == 'hit': lens[view] = float(al.max() - al.min()); near[view] = float(np.hypot(xs + 0.5 - o[0], ys + 0.5 - o[1]).min())
            cells.append(eff)
            spr = np.zeros((C, C, 4), np.uint8); spr[off:off + 64, off:off + 64] = sheet64[vi * 64:(vi + 1) * 64, fi * 64:(fi + 1) * 64]
            lo, hi = (eff, spr) if under else (spr, eff); c = lo.copy(); m = hi[..., 3] > 0; c[m] = hi[m]; comps.append(c)
        rows.append(np.concatenate(cells, 1)); comp_rows.append(np.concatenate(comps, 1))
    sheet = np.concatenate(rows, 0); comp = np.concatenate(comp_rows, 0); a = sheet[..., 3]
    res.append((not (set(np.unique(a)) - {0, 255}), 'dg_brush: 0 semi-transparent pixels'))
    cols = {tuple(int(v) for v in p[:3]) for p in sheet[a > 0]}
    res.append((len(cols) <= 4, f'dg_brush colours: {len(cols)} (ink and wash, each snapped to that view\'s own sprite colours; max 4)'))
    edge = a[:, ::C].any() or a[:, C - 1::C].any() or a[::C].any() or a[C - 1::C].any()
    res.append((not edge, 'dg_brush: no stroke pixel on a cell edge'))
    okl = lens['east'] >= CONFIG['MIN_LEN'] and lens['west'] >= CONFIG['MIN_LEN']
    res.append((okl, f"dg_brush length on the hit frame: east {lens['east']:.0f} px, west {lens['west']:.0f} px (min {CONFIG['MIN_LEN']}); all views {min(lens.values()):.0f}-{max(lens.values()):.0f} px"))
    res.append((max(near.values()) <= CONFIG['HAND_NEAR'], f"dg_brush starts at the dagger's tip: nearest stroke pixel {max(near.values()):.1f} px from it at worst (max {CONFIG['HAND_NEAR']})"))
    grow = all(cnt[(v, 'strike')] < cnt[(v, 'hit')] and cnt[(v, 'remain')] < cnt[(v, 'hit')] and cnt[(v, 'remain')] > 0 for v in D.ORDER)
    res.append((grow, 'dg_brush stages: in all 8 views the strike and the remains have fewer pixels than the full stroke, and the remains are not empty'))
    res.append((len(tags) == 5 and sum(ms) == round(meta['interval_s'] * 1000), f"dg_brush timing: same {len(tags)} frames and {sum(ms)} ms as dg_attack (interval {meta['interval_s']:.2f} s)"))
    Image.fromarray(sheet).save(os.path.join(out, 'dg_brush_8dir_1x.png')); Image.fromarray(comp).save(os.path.join(out, 'dg_brush_with_dg_8dir_1x.png'))
    pc = sorted(cols, key=lambda c: (c != min(cols), c)); idx = {c: i for i, c in enumerate(pc)}; grid = np.full(sheet.shape[:2], -1, np.int16)
    for y, x in zip(*np.where(a > 0)): grid[y, x] = idx[tuple(int(v) for v in sheet[y, x, :3])]
    np.save(os.path.join(out, 'dg_brush_grid.npy'), grid); open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join('#%02x%02x%02x' % c for c in pc))
    json.dump(dict(frame=C, sprite_frame=64, offset=off, rows=D.ORDER, ms=ms, tags=tags, under=list(A.CONFIG['BEHIND']),
                   note='effect sheet: rows = directions, columns = dg_attack frames; draw each 128 px cell centred on the 64 px sprite cell, under the sprite in the views listed in under'),
              open(os.path.join(out, 'dg_brush.json'), 'w'), indent=1)
    cell = lambda i, k: comp[i * C:(i + 1) * C, k * C:(k + 1) * C]; e = D.ORDER.index('east'); n = len(tags)
    g1 = gif([cell(e, k) for k in range(n)], os.path.join(out, 'dg_brush-east-6x.gif'), ms, 6)
    g0 = gif([cell(0, k) for k in range(n)], os.path.join(out, 'dg_brush-south-6x.gif'), ms, 6)
    g2 = gif([np.vstack([np.hstack([cell(i, k) for i in r]) for r in ((0, 1, 2, 3), (4, 5, 6, 7))]) for k in range(n)], os.path.join(out, 'dg_brush-8dir-3x.gif'), ms, 3)
    ok = bool(g0 and g1 and g2); res.append((ok, f'dg_brush gifs: every decoded frame equals the sheet: {ok}'))
    for f_ in os.listdir(src):
        if f_.endswith('_4x.png'): os.remove(os.path.join(src, f_))
    for ok_, l in res: print(('PASS ' if ok_ else 'FAIL ') + l)
    k = sum(ok_ for ok_, _ in res); print(f'BRUSH CHECKS {k} of {len(res)} PASS')
    return k == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:6]) else 1)
