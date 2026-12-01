# Qin Chibi Court: DG's calligraphy attack with a shader (owner 1 Dec 08:20: "brushstroke need more flair use shader to assist").
# Step 1 (klad): one stroke per view is painted with klad's brushes on a 4x canvas, twice: the 'ink' pen (body) and 'flat-bristle'
#   (hairs). They become a MAP texture (4 x 2 atlas of 160 px cells): R = body coverage, G = hairs coverage, B = position along the
#   stroke, A = the body blurred (a soft field the ink bleeds into). The stroke has more shape than PX44: thin entry, press, swell, a long flick that hooks at the end.
# Step 2 (shader): shaders/ink_stroke.frag animates it from the map: write-on from head to tip, a wet swollen leading end with a steel
#   glint, bristle streaks in the tail and in the drying ink, wet ink bleeding outward in an edge tone, ink flecks thrown from the tip
#   and a backsplash from the pressed head, drying away to nothing. Hard-edged output
#   on the sprite's pixel grid. The real GLSL is run here on headless WebGL (tools/ink_shader_render.js) to make the preview frames.
# The effect cell is drawn by the game centred on his 64 px attack cell, under him in the views that face away (dg_brush_fx.json).
# Run: python3 -I dg_brush_fx.py ROTATIONS_DIR DG_ATTACK_DIR OUTDIR NODE_MODULES_DIR [KLAD_BINARY]
import sys, os, json, subprocess, shutil, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import dg_attack as A
from move_loops import gif

HERE = os.path.dirname(os.path.abspath(__file__))
# ===== CONFIG =====
CONFIG = {
    # klad binary (built from github.com/klad-app/klad, klad-cli)
    'KLAD': '/home/claude/kladsrc/target/linux/release/klad',
    # effect cell, sprite pixels (the 64 px sprite cell sits in its middle), the paint canvas scale, atlas columns
    'CELL': 192, 'SCALE': 4, 'ATLAS_COLS': 4,
    # stroke length on screen, sprite pixels: side view, diagonal views, front view
    'LEN': {'side': 46, 'diag': 40, 'front': 30},
    # the stroke starts this far behind the dagger's tip; bows this far at its middle; the flick hooks this far over its last HOOK_FROM share
    'BACK': 3, 'BOW': 9, 'HOOK': 8, 'HOOK_FROM': 0.72,
    # brush sizes on the paint canvas: the ink pen and the bristle hairs
    'SIZE_INK': 46, 'SIZE_HAIR': 34,
    # the hairs are painted from this share of the stroke to its end
    'HAIR_FROM': 0.2,
    # blur of the body for the bleed field, sprite pixels (sigma)
    'BLEED_SIGMA': 1.6,
    # pen pressure along the stroke (position 0-1, pressure): sharp entry, pressed head, quick lift to a thin waist, a thinning flick
    # that ends in a point (owner 1 Dec 08:27: round 2 read as a slab: it was 9-12 px thick for most of its length)
    'PRESS': [(0.0, 0.12), (0.07, 1.0), (0.2, 0.6), (0.5, 0.48), (0.78, 0.36), (1.0, 0.04)],
    # preview: number of progress steps over one attack
    'STEPS': 15,
    # shader uniforms (progress = share of the attack interval; DG's frames: wind-up to 0.18, strike to 0.29, hit to 0.56, recover to 0.78)
    'UNIFORMS': {
        # write-on starts with the strike frame and ends just after it
        'uW0': 0.17, 'uW1': 0.31,
        # the ink starts drying in the hit frame and is gone at the end of the attack
        'uD0': 0.52,
        # the steel glint on the writing end lasts until here
        'uGlintTo': 0.34,
        # wet leading end: length along the stroke (share) and how much it lowers the ink threshold
        'uLeadW': 0.28, 'uLeadSwell': 0.3,
        # ink threshold in the body and at the tail; where the tail's flying white starts; what drying adds; the edge tone's band
        'uThrBody': 0.5, 'uThrTail': 0.5, 'uFlyFrom': 0.5,
        # streak gaps inside the body: start position, and the hairs coverage under which a pixel is left empty
        'uGapFrom': 0.24, 'uGap': 0.12,
        # the tail hairs are kept only where the soft field is above this
        'uTailField': 0.06,
        # from this much drying on, the edge pixels take the dry tone
        'uDryTone': 0.2, 'uDryGain': 0.52, 'uEdge': 0.25,
        # ink bleed: soft-field level the edge tone starts from and reaches when the ink is wettest (lower = wider)
        'uBleedFrom': 0.5, 'uBleedTo': 0.36,
        # flecks: life (progress), reach (pixels), fall (pixels), spread (radians)
        'uFleckLife': 0.5, 'uFleckSpeed': 20.0, 'uFleckGrav': 4.0, 'uFleckSpread': 1.3,
        # backsplash from the pressed head: reach (pixels)
        'uSplashSpeed': 8.0,
    },
    # colours: ink (the sprites' outline), edge tone and dry tone (the hall's lacquer shadows sh2 and sh4), glint (DG's blade core)
    'COLOURS': {'uInk': (0, 1, 5), 'uMid': (47, 30, 45), 'uDryCol': (94, 64, 56), 'uGlint': (230, 233, 230)},
    # checks: the stroke at its fullest must be at least this long (side view), start within this many pixels of the dagger's tip,
    # and cover at least this many pixels (PX44's full stroke was about 110 in the side view)
    'MIN_LEN': 38, 'TIP_NEAR': 5, 'MIN_PIXELS': 150, 'DRY_MIN_STEPS': 3,
    # not a slab (side view, at its fullest): the pressed head must be at least this many times as thick as the waist (40-60 % along);
    # the last fifth must be thinner than the waist; length over mean thickness at least this
    'HEAD_OVER_WAIST': 2.0, 'SLENDER_MIN': 8.0,
}

def klad(*a):
    r = subprocess.run([CONFIG['KLAD'], *[str(x) for x in a]], capture_output=True, text=True)
    if r.returncode: raise SystemExit('klad ' + ' '.join(str(x) for x in a[:3]) + ': ' + r.stderr[-300:])

def path(o, u, L, n=240):
    # the stroke's centre line: bowed, with a hooked flick at the end (sprite pixels); the bow and hook rise on screen
    nrm = np.array([-u[1], u[0]]); nrm = nrm if nrm[1] <= 0 else -nrm; ts = np.linspace(0, 1, n)
    hook = np.clip((ts - CONFIG['HOOK_FROM']) / (1 - CONFIG['HOOK_FROM']), 0, 1) ** 2 * CONFIG['HOOK']
    return ts, o + np.outer(ts * L - CONFIG['BACK'], u) + np.outer(CONFIG['BOW'] * np.sin(np.pi * ts) + hook, nrm)

def press(t):
    P = CONFIG['PRESS']
    for (a, pa), (b, pb) in zip(P, P[1:]):
        if a <= t <= b: return pa + (pb - pa) * (t - a) / (b - a)
    return P[-1][1]

def paint(doc, ts, pts, brush, size):
    S = CONFIG['SCALE']; W = CONFIG['CELL'] * S
    if os.path.exists(doc): shutil.rmtree(doc) if os.path.isdir(doc) else os.remove(doc)
    klad('new', doc, '--width', W, '--height', W)
    k = slice(None, None, 12)
    klad('stroke', doc, 'l1', '--brush', brush, '--size', size, '--color', '#000000',
         '--points=' + ' '.join(f'{p[0] * S:.1f},{p[1] * S:.1f},{press(t):.2f}' for t, p in zip(ts[k], pts[k])))
    png = doc[:-5] + '_4x.png'; klad('export', doc, '-o', png)
    a = np.array(Image.open(png).convert('RGBA'))[..., 3].astype(float) / 255; os.remove(png)
    C = CONFIG['CELL']; return a.reshape(C, S, C, S).mean((1, 3))

def main(rot, atk, outdir, node_modules, kbin=None):
    if kbin: CONFIG['KLAD'] = kbin
    out = os.path.join(outdir, 'dg_brush_fx'); src = os.path.join(out, 'klad_src'); os.makedirs(src, exist_ok=True)
    meta = json.load(open(os.path.join(atk, 'dg_attack.json'))); ms = meta['ms']; total = sum(ms)
    sheet64 = np.array(Image.open(os.path.join(atk, 'dg_attack_8dir_1x.png')).convert('RGBA'))
    C = CONFIG['CELL']; off = (C - 64) // 2; cols = CONFIG['ATLAS_COLS']; rowsN = (len(D.ORDER) + cols - 1) // cols
    atlas = np.zeros((C * rowsN, C * cols, 4), np.uint8); views = []; geo = {}
    for vi, view in enumerate(D.ORDER):
        f = np.array(A.CONFIG['NORTH_DIR'] if view == 'north' else D.DIRS[view]['f'], float)
        kind = 'diag' if view == 'north' else 'side' if abs(f[1]) < 0.1 else 'front' if abs(f[0]) < 0.1 else 'diag'
        u = f / np.linalg.norm(f); L = CONFIG['LEN'][kind]
        tip0 = np.array(A.CONFIG['HAND'][view], float) + off + u * A.CONFIG['BLADE'][kind]
        ts, pts = path(tip0, u, L)
        body = paint(os.path.join(src, f'{view}_ink.klad'), ts, pts, 'ink', CONFIG['SIZE_INK'])
        hk = ts >= CONFIG['HAIR_FROM']
        hair = paint(os.path.join(src, f'{view}_hair.klad'), ts[hk], pts[hk], 'flat-bristle', CONFIG['SIZE_HAIR'])
        ys, xs = np.mgrid[0:C, 0:C]; P = np.stack([xs + 0.5, ys + 0.5], -1).reshape(-1, 2)
        near = np.argmin(((P[:, None, :] - pts[None, ::4, :]) ** 2).sum(-1), 1); along = ts[::4][near].reshape(C, C)
        cell = np.zeros((C, C, 4), np.uint8)
        kx = np.arange(-5, 6); kern = np.exp(-kx ** 2 / (2 * CONFIG['BLEED_SIGMA'] ** 2)); kern /= kern.sum()
        soft = np.apply_along_axis(lambda v: np.convolve(v, kern, 'same'), 1, np.apply_along_axis(lambda v: np.convolve(v, kern, 'same'), 0, body))
        cell[..., 0] = np.round(body * 255); cell[..., 1] = np.round(hair * 255); cell[..., 2] = np.round(along * 255); cell[..., 3] = np.round(np.clip(soft, 0, 1) * 255)
        cell[cell[..., 3] < 4] = 0
        r, c = divmod(vi, cols); atlas[r * C:(r + 1) * C, c * C:(c + 1) * C] = cell
        d_end = pts[-1] - pts[-8]; d_end /= np.linalg.norm(d_end)
        views.append(dict(name=view, rect=[c / cols, r / rowsN, 1 / cols, 1 / rowsN], tip=[float(pts[-1][0]), float(pts[-1][1])], start=[float(pts[0][0]), float(pts[0][1])], dir=[float(d_end[0]), float(d_end[1])],
                          under=view in A.CONFIG['BEHIND']))
        geo[view] = (tip0, u)
    Image.fromarray(atlas).save(os.path.join(out, 'dg_brush_map.png'))
    N = CONFIG['STEPS']; steps = [(i + 0.5) / N for i in range(N)]
    uni = dict(CONFIG['UNIFORMS']); uni.update({k: [v / 255 for v in c] for k, c in CONFIG['COLOURS'].items()})
    fxj = os.path.join(out, 'dg_brush_fx.json')
    json.dump(dict(cell=C, sprite_frame=64, offset=off, atlas=[atlas.shape[1], atlas.shape[0]], interval_s=meta['interval_s'], uniforms=uni, views=views, steps=steps,
                   colours={k: '#%02x%02x%02x' % tuple(c) for k, c in CONFIG['COLOURS'].items()},
                   note='draw one quad of cell x cell sprite pixels centred on the 64 px sprite cell with shaders/ink_stroke.frag; uP = time since the attack began / interval; under = draw before the sprite'),
              open(fxj, 'w'), indent=1)
    fr = os.path.join(out, 'dg_brush_fx_frames_1x.png')
    r = subprocess.run(['xvfb-run', '-a', 'node', os.path.join(HERE, 'ink_shader_render.js'), fxj, os.path.join(out, 'dg_brush_map.png'), fr],
                       capture_output=True, text=True, env=dict(os.environ, NODE_PATH=node_modules))
    gl_line = (r.stdout.strip().split('\n') or ['FAIL no output'])[-1]; res = [(r.returncode == 0 and gl_line.startswith('PASS'), 'GLSL: ' + gl_line[5:] + r.stderr[-200:])]
    if r.returncode: print('FAIL ' + res[0][1]); return False
    F = np.array(Image.open(fr).convert('RGBA')); a = F[..., 3]
    res.append((max(atlas.shape[:2]) <= 1024, f'map texture {atlas.shape[1]} x {atlas.shape[0]} px (max 1024)'))
    res.append((not (set(np.unique(a)) - {0, 255}), 'shader output: 0 semi-transparent pixels'))
    allowed = {tuple(c) for c in CONFIG['COLOURS'].values()}; used = {tuple(int(v) for v in p[:3]) for p in F[a > 0]}
    res.append((used <= allowed and len(used) == 4, f'shader output colours: {len(used)} used, {len(used - allowed)} outside the four in CONFIG'))
    cellA = lambda vi, k: a[vi * C:(vi + 1) * C, k * C:(k + 1) * C] > 0
    edge = any(m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any() for vi in range(8) for k in range(N) for m in [cellA(vi, k)])
    res.append((not edge, 'no effect pixel on a cell edge in any view or step'))
    cnt = np.array([[cellA(vi, k).sum() for k in range(N)] for vi in range(8)]); pk = cnt.argmax(1)
    t_hit0, t_hit1 = sum(ms[:2]) / total, sum(ms[:3]) / total
    okp = all(t_hit0 - 0.5 / N <= steps[k] <= t_hit1 + 0.5 / N for k in pk)
    res.append((okp, f'the stroke is fullest inside the hit frame ({t_hit0:.2f}-{t_hit1:.2f}) in all 8 views: fullest at {min(steps[k] for k in pk):.2f}-{max(steps[k] for k in pk):.2f}'))
    quiet = all(cnt[vi, k] == 0 for vi in range(8) for k in range(N) if steps[k] < CONFIG['UNIFORMS']['uW0'])
    res.append((quiet and cnt[:, -1].max() <= 6, f'nothing is drawn during the wind-up, and at most {int(cnt[:, -1].max())} pixels are left on the last step (max 6)'))
    e = D.ORDER.index('east'); m = cellA(e, pk[e]); ys, xs = np.where(m); tip0, u = geo['east']
    ln = float(((np.stack([xs, ys], 1) + 0.5 - tip0) @ u).max() - ((np.stack([xs, ys], 1) + 0.5 - tip0) @ u).min())
    res.append((ln >= CONFIG['MIN_LEN'] and cnt[e].max() >= CONFIG['MIN_PIXELS'], f'east at its fullest: {ln:.0f} px long (min {CONFIG["MIN_LEN"]}), {int(cnt[e].max())} pixels (min {CONFIG["MIN_PIXELS"]})'))
    # thickness along the stroke in the side view: effect pixels per position bin (from the map's B channel) over the bin's length
    r_, c_ = divmod(e, cols); mapB = atlas[r_ * C:(r_ + 1) * C, c_ * C:(c_ + 1) * C, 2] / 255.0; Ls = CONFIG['LEN']['side']
    th = [float((m & (mapB >= b0) & (mapB < b0 + 0.1)).sum() / (0.1 * Ls)) for b0 in np.arange(0, 1, 0.1)]
    head_t, waist_t, end_t = max(th[0], th[1]), (th[4] + th[5]) / 2, (th[8] + th[9]) / 2; slender = ln / (sum(th) / len(th))
    oks = head_t >= CONFIG['HEAD_OVER_WAIST'] * waist_t and end_t < waist_t and slender >= CONFIG['SLENDER_MIN']
    res.append((oks, f"not a slab (east): thickness along the stroke {' '.join(f'{v:.1f}' for v in th)} px; head {head_t:.1f} / waist {waist_t:.1f} = {head_t / max(waist_t, 0.01):.1f} (min {CONFIG['HEAD_OVER_WAIST']}); end {end_t:.1f} thinner than the waist; length / mean thickness {slender:.1f} (min {CONFIG['SLENDER_MIN']})"))
    worst = 0.0
    for vi, view in enumerate(D.ORDER):
        ys, xs = np.where(cellA(vi, pk[vi])); worst = max(worst, float(np.hypot(xs + 0.5 - geo[view][0][0], ys + 0.5 - geo[view][0][1]).min()))
    res.append((worst <= CONFIG['TIP_NEAR'], f"starts at the dagger's tip: nearest stroke pixel {worst:.1f} px from it at worst (max {CONFIG['TIP_NEAR']})"))
    dryc = tuple(CONFIG['COLOURS']['uDryCol']); midc = tuple(CONFIG['COLOURS']['uMid'])
    has = lambda col, k: any(((F[vi * C:(vi + 1) * C, k * C:(k + 1) * C, :3] == col).all(2) & cellA(vi, k)).any() for vi in range(8))
    nd = sum(has(dryc, k) for k in range(N)); nm = sum(has(midc, k) for k in range(N))
    res.append((nd >= CONFIG['DRY_MIN_STEPS'] and nm >= CONFIG['DRY_MIN_STEPS'], f"the drying ink shows on {nd} steps and the bleed edge tone on {nm} steps (min {CONFIG['DRY_MIN_STEPS']} each)"))
    glint = tuple(CONFIG['COLOURS']['uGlint'])
    gl_steps = [k for k in range(N) if any(((F[vi * C:(vi + 1) * C, k * C:(k + 1) * C, :3] == glint).all(2) & cellA(vi, k)).any() for vi in range(8))]
    res.append((len(gl_steps) > 0 and all(steps[k] < CONFIG['UNIFORMS']['uGlintTo'] for k in gl_steps), f'the steel glint shows on {len(gl_steps)} step(s), all while the stroke is being written'))
    # composite with DG's attack frames for the previews (the frame on screen at each step's time)
    cum = np.cumsum(ms) / total; comp = np.zeros_like(F)
    for vi, view in enumerate(D.ORDER):
        for k in range(N):
            fi = int(np.searchsorted(cum, steps[k], side='right')); fi = min(fi, len(ms) - 1)
            spr = np.zeros((C, C, 4), np.uint8); spr[off:off + 64, off:off + 64] = sheet64[vi * 64:(vi + 1) * 64, fi * 64:(fi + 1) * 64]
            eff = F[vi * C:(vi + 1) * C, k * C:(k + 1) * C]
            lo, hi = (eff, spr) if view in A.CONFIG['BEHIND'] else (spr, eff); c = lo.copy(); mm = hi[..., 3] > 0; c[mm] = hi[mm]
            comp[vi * C:(vi + 1) * C, k * C:(k + 1) * C] = c
    Image.fromarray(comp).save(os.path.join(out, 'dg_brush_fx_with_dg_1x.png'))
    cc = lambda i, k: comp[i * C:(i + 1) * C, k * C:(k + 1) * C]; step_ms = round(total / N)
    def gif_runs(frames, path_, scale):
        # equal neighbouring frames become one frame held longer (the GIF writer drops repeats, which broke its own read-back check)
        fr2 = [frames[0]]; ms2 = [step_ms]
        for f_ in frames[1:]:
            if (f_ == fr2[-1]).all(): ms2[-1] += step_ms
            else: fr2.append(f_); ms2.append(step_ms)
        return gif(fr2, path_, ms2, scale)
    g1 = gif_runs([cc(e, k) for k in range(N)], os.path.join(out, 'dg_brush_fx-east-5x.gif'), 5)
    g0 = gif_runs([cc(0, k) for k in range(N)], os.path.join(out, 'dg_brush_fx-south-5x.gif'), 5)
    crop = lambda im: im[40:C - 40, 8:C - 8]
    g2 = gif_runs([np.vstack([np.hstack([crop(cc(i, k)) for i in r]) for r in ((0, 1, 2, 3), (4, 5, 6, 7))]) for k in range(N)], os.path.join(out, 'dg_brush_fx-8dir-2x.gif'), 2)
    ok = bool(g0 and g1 and g2); res.append((ok, f'gifs: every decoded frame equals the composite: {ok}'))
    for ok_, l in res: print(('PASS ' if ok_ else 'FAIL ') + l)
    k = sum(bool(ok_) for ok_, _ in res); print(f'BRUSH FX CHECKS {k} of {len(res)} PASS')
    return k == len(res)

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:6]) else 1)
