# Qin Chibi Court: hit effects for the other ten basic attacks (owner 1 Dec 12:31 "go out with rest /vfx"), the PX50 route:
# HLD flat (owner 11:16): at the hit the target turns white 1 frame then the gold tint (hit_fx_sample.CONFIG), a flat spark at the
# hit point, a hit-stop by weapon weight, the suit glyph at the impact (glyph_flash.py impact mode).
# Sparks come from pixelfx (MIT, (c) Patch; hit-spark adapts Sprite Fusion's impact, MIT, (c) Hugo Duprez), rendered by its own
# tools/render.mjs, then baked per the pixel-vfx rules: hard alpha cut 0.5, each kept pixel snapped by lightness to the SUIT'S OWN
# flat tones (only tones >= 3:1 against the hall floor), orphan merge, trimmed to the short normal-hit window, never upscaled.
# Run: python3 -I hit_fx_all.py PFX_DIR PX48 PX26 PX49 HALL_PNG OUTDIR [keys]
#      PFX_DIR = hit-spark_0..7.png/.json (aims in dg_move8 ORDER), blunt-hit.png/.json, splash.png/.json from pixelfx render.mjs --sheet
import sys, os, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import champ_kit2 as K2
import champ_attack2 as C2
import glyph_flash as G
import hit_fx_sample as HS

# ===== CONFIG =====
CONFIG = {
    # attack key, pixelfx effect, school colour key, weight (hit-stop), how the blow lands (melee = strike frame, shot = projectile kind)
    'ATTACKS': [('ru_cut', 'hit-spark', 'ru', 'medium', 'melee'), ('ru_shot', 'hit-spark', 'ru', 'light', 'arrow'),
                ('yy_dark', 'blunt-hit', 'yy_dark', 'light', 'orb'), ('yy_light', 'blunt-hit', 'yy_light', 'light', 'orb'),
                ('za', 'blunt-hit', 'za', 'light', 'orb'), ('ming', 'hit-spark', 'ming', 'medium', 'wheel'),
                ('zh', 'hit-spark', 'zh', 'light', 'token'), ('nong', 'blunt-hit', 'nong', 'medium', 'melee'),
                ('mo', 'hit-spark', 'mo', 'light', 'bolt'), ('dao', 'splash', 'dao', 'medium', 'melee')],
    # hit-stop ms at 60 fps by weight (guides: light 2-3 frames, medium 4-6; HLD about 4): light 2 frames, medium 4 (= PX50's sword)
    'HITSTOP_MS': {'light': 33, 'medium': 67},
    # pixelfx frames kept (30 fps, 33 ms each): the hit's bright part only (Otherworld normal hit 33-67 ms core; the tail cut)
    'KEEP': {'hit-spark': [0, 1, 2], 'blunt-hit': [0, 1, 2], 'splash': [5, 6, 7, 8]},
    # the last kept frame loses its outer pixel ring (an erosion, not a dither: a dither turned every pixel into an orphan)
    'LAST_ERODE': 1,
    # lightness split (0-1 luma of the pixelfx colour) between the suit's light tone and its mid tone
    'SPLIT': 0.72,
    # contrast every effect colour must reach against the hall floor (owner's art gate 3:1)
    'CONTRAST_MIN': 3.0,
    # orphan pixels (no same-colour 4-neighbour) allowed after the merge, % of the frame's pixels (pixel-vfx gate)
    'ORPHAN_MAX': 18.0,
    # preview: shot distance from the release point to the guard's front (px), crop margin, attacker cell x, feet row
    'SHOT_DIST': 70, 'FA_X': 60, 'FEET_Y': 160, 'IDLE_MS': [160, 300], 'SLOW': 5,
}
PROJ_DIR = {'arrow': 'arrow', 'orb': 'orb', 'wheel': 'wheel', 'token': 'token', 'bolt': 'bolt'}
EAST, WEST = D.ORDER.index('east'), D.ORDER.index('west')
def q(ms): return max(1, int(round(ms / HS.CONFIG['STEP_MS'])))
def luma(c): return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255

def tones(school, floor):
    # the suit's flat tones: [light, mid]; mid = the darkest ramp tone that still reaches 3:1 against the floor (else light only)
    if school == 'yy_dark':
        dark = K2.make_ramp(G.CONFIG['SCHOOL']['yy_dark'], n=7, lo=0.38, hi=1.45)[1]; return [dark, G.OFFWHITE[6]]   # 阴: dark core, offwhite rim
    r = K2.make_ramp(G.CONFIG['SCHOOL'][school], n=7, hi=1.45 if school == 'yy_light' else 1.28)
    light = lift(r[6], floor); mid = next((r[t] for t in (3, 4, 5) if G.ratio(r[t], floor) >= CONFIG['CONTRAST_MIN'] + 0.05), None)
    return [light, mid] if mid is not None and mid != light else [light]

def lift(c, floor):
    # the school's lightest tone, blended toward white in 5 % steps until it clears the floor contrast (with 0.05 margin); hue kept
    for k in range(21):
        t = k / 20; cc = tuple(int(round(v + (255 - v) * t)) for v in c)
        if G.ratio(cc, floor) >= CONFIG['CONTRAST_MIN'] + 0.05: return cc
    return (255, 255, 255)

def frames_of(path_png, path_json):
    meta = json.load(open(path_json))['meta']['pixelfx']; im = np.array(Image.open(path_png).convert('RGBA')); W, H = meta['frameSize']; c = meta['columns']
    return [im[(i // c) * H:(i // c + 1) * H, (i % c) * W:(i % c + 1) * W] for i in range(meta['frames'])], meta

def bake(frame, tl, last):
    keep = frame[..., 3] >= 128; out = np.zeros_like(frame)
    if last:
        for _ in range(CONFIG['LAST_ERODE']):
            p = np.pad(keep, 1); core = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
            big = core.sum() > 0; keep = core if big else keep
    L = (0.2126 * frame[..., 0] + 0.7152 * frame[..., 1] + 0.0722 * frame[..., 2]) / 255
    idx = np.where(L >= CONFIG['SPLIT'], 0, 1 if len(tl) > 1 else 0)
    for k, c in enumerate(tl): m = keep & (idx == k); out[m] = (*c, 255)
    # orphan merge: a pixel with no same-colour 4-neighbour but other effect neighbours takes their most common colour
    a = out.copy(); H_, W_ = a.shape[:2]; orphans = 0
    for y, x in zip(*np.where(a[..., 3] > 0)):
        nb = [tuple(a[y + dy, x + dx]) for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)) if 0 <= y + dy < H_ and 0 <= x + dx < W_ and a[y + dy, x + dx, 3] > 0]
        if nb and tuple(a[y, x]) not in nb:
            out[y, x] = max(set(nb), key=nb.count)
    # orphan = touches other effect pixels but none of its own colour (pixel-vfx rule 2b); a pixel touching nothing is a spark, kept
    for y, x in zip(*np.where(out[..., 3] > 0)):
        nb = [(y + dy, x + dx) for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)) if 0 <= y + dy < H_ and 0 <= x + dx < W_ and out[y + dy, x + dx, 3] > 0]
        if nb and not any((out[p_] == out[y, x]).all() for p_ in nb): orphans += 1
    return out, orphans

def main(pfx, px48, px26, px49, hall_png, outdir, keys=None):
    os.makedirs(outdir, exist_ok=True); results = []; stills = []
    def chk(name, ok, info): results.append((name, ok)); print(('PASS' if ok else 'FAIL') + f' {name}: {info}')
    hall = np.array(Image.open(hall_png).convert('RGBA')); floor = tuple(int(v) for v in np.median(hall[hall.shape[0] // 2:].reshape(-1, 4)[:, :3], 0))
    gd = np.array(Image.open(os.path.join(px26, 'guard_zu_8dir_1x.png')).convert('RGBA')); GW = gd.shape[0]; guard = gd[:, WEST * GW:(WEST + 1) * GW]; gm = guard[..., 3] > 0
    body_rows = gm.sum(1) >= 0.6 * gm.sum(1).max(); front = int(min(np.where(gm[r])[0].min() for r in np.where(body_rows)[0]))
    tint = HS.K2.hx(HS.CONFIG['TINT']); fx = CONFIG['FA_X']
    src = {'hit-spark': [frames_of(os.path.join(pfx, f'hit-spark_{i}.png'), os.path.join(pfx, f'hit-spark_{i}.json')) for i in range(8)],
           'blunt-hit': [frames_of(os.path.join(pfx, 'blunt-hit.png'), os.path.join(pfx, 'blunt-hit.json'))],
           'splash': [frames_of(os.path.join(pfx, 'splash.png'), os.path.join(pfx, 'splash.json'))]}
    for key, eff, school, weight, kind in CONFIG['ATTACKS']:
        if keys and key not in keys: continue
        d = os.path.join(px48, f'{key}_attack'); meta = json.load(open(os.path.join(d, f'{key}_attack_8dir.json')))
        sheet = np.array(Image.open(os.path.join(d, f'{key}_attack_8dir_1x.png')).convert('RGBA'))
        over = None
        for sub in ('wave', 'flash'):
            p = os.path.join(d, sub, f'{key}_{sub}_8dir_1x.png')
            if os.path.exists(p): over = np.array(Image.open(p).convert('RGBA'))
        cells = [sheet[EAST * 64:(EAST + 1) * 64, i * 64:(i + 1) * 64] for i in range(len(meta['ms']))]
        ocells = [over[EAST * 64:(EAST + 1) * 64, i * 64:(i + 1) * 64] for i in range(len(meta['ms']))] if over is not None else None
        stand = cells[-1]; strike = meta['strike']; ms = meta['ms']
        feet = lambda a: int(np.where(a[..., 3].any(1))[0].max()); fy = CONFIG['FEET_Y'] - feet(stand); gy = CONFIG['FEET_Y'] - feet(guard)
        tl = tones(school, floor)
        # bake: directional sparks get one row per direction (aim along the blow); radial ones one row
        rows = src[eff]; baked_rows = []; orph = []
        for fr, pm in rows:
            row = []
            for j, k in enumerate(CONFIG['KEEP'][eff]):
                b, o = bake(fr[k], tl, j == len(CONFIG['KEEP'][eff]) - 1); row.append(b); orph.append(100 * o / max(1, int((b[..., 3] > 0).sum())))
            baked_rows.append(row)
        pm = rows[0][1]; PW, PH = pm['frameSize']; piv = pm['pivot']; height = 20 if eff == 'hit-spark' else (22 if eff == 'blunt-hit' else 0)
        centre = (piv[0], piv[1] - height)   # the effect's hit centre inside its frame
        erow = baked_rows[EAST if len(baked_rows) == 8 else 0]
        # where the blow lands
        if kind == 'melee':
            add = (cells[strike][..., 3] > 0) & ~(stand[..., 3] > 0)
            if ocells is not None: add |= ocells[strike][..., 3] > 0
            ys, xs = np.where(add); tip_x = int(xs.max()); tip_y = int(ys[xs == tip_x].mean())
            gx = fx + tip_x - front - 4 + 1; hit = (fx + tip_x, fy + tip_y); t_imp = sum(ms[:strike]); proj = None
        else:
            pj = json.load(open(os.path.join(d, kind, f'{key}_{kind}.json'))); pimg = np.array(Image.open(os.path.join(d, kind, f'{key}_{kind}_1x.png')).convert('RGBA')); P = pj['cell']
            pcells = [pimg[:, i * P:(i + 1) * P] for i in range(pimg.shape[1] // P)] if kind == 'wheel' else [pimg[EAST * P:(EAST + 1) * P]]
            rel = meta['views'][EAST]['release']; speed = (pj.get('speed_mps') or C2.CONFIG['PREVIEW_SPEED']) * C2.CONFIG['PX_M']
            gx = int(round(fx + rel[0] + CONFIG['SHOT_DIST'])) - front; hit = (gx + front + 2, int(round(fy + rel[1])))
            t_imp = sum(ms[:strike]) + 1000 * (hit[0] - (fx + rel[0])) / speed; proj = (pcells, P, rel, speed)
        gl = json.load(open(os.path.join(px49, f'{key}_glyph', f'{key}_glyph.json'))); gsheet = np.array(Image.open(os.path.join(px49, f'{key}_glyph', f'{key}_glyph_1x.png')).convert('RGBA')); GC = gl['cell']
        gcells = [gsheet[:, i * GC:(i + 1) * GC] for i in range(gl['frames'])]; g_cum = np.cumsum([q(m) for m in gl['ms']])
        e_cum = np.cumsum([q(33)] * len(erow)); hs = q(CONFIG['HITSTOP_MS'][weight])
        # clock: the attacker's time stops during the hit-stop, the impact effects run
        idle0 = CONFIG['IDLE_MS'][0]; total = idle0 + max(sum(ms), t_imp + 400) + CONFIG['IDLE_MS'][1]
        ta = 0.0; n = 0; imp_n = None; hold = 0; frames = []; fxl_all = []; over_att = 0; ring_min = 99.0; proj_last = None
        while ta < total:
            cv = hall.copy(); fxl = np.zeros_like(cv)
            def put(img, x, y, layer=None):
                m_ = img[..., 3] > 0; ys_, xs_ = np.where(m_); yy, xx = ys_ + y, xs_ + x
                ok = (yy >= 0) & (yy < cv.shape[0]) & (xx >= 0) & (xx < cv.shape[1]); cv[yy[ok], xx[ok]] = img[ys_[ok], xs_[ok]]
                if layer is not None: layer[yy[ok], xx[ok]] = img[ys_[ok], xs_[ok]]
                return yy[ok], xx[ok]
            at = ta - idle0
            fi = len(ms) - 1 if at < 0 or at >= sum(ms) else min(int(np.searchsorted(np.cumsum(ms), at, side='right')), len(ms) - 1)
            ay, ax = put(cells[fi], fx, fy)
            if ocells is not None: put(ocells[fi], fx, fy)
            if imp_n is None and at >= t_imp: imp_n = n; hold = hs
            g = guard.copy()
            if imp_n is not None and n == imp_n: g[gm] = (255, 255, 255, 255)
            elif imp_n is not None and imp_n < n <= imp_n + 2: g[gm] = (*tint, 255)
            put(g, gx, gy)
            if proj is not None and imp_n is None and at >= sum(ms[:strike]):
                pcells, P, rel, speed = proj; dist = speed * (at - sum(ms[:strike])) / 1000; pc = pcells[n % len(pcells)]
                px_, py_ = int(fx + rel[0] + dist - P / 2), int(fy + rel[1] - P / 2); put(pc, px_, py_); proj_last = px_ + int(np.where(pc[..., 3].any(0))[0].max())
            if imp_n is not None and n - imp_n < e_cum[-1]:
                ei = int(np.searchsorted(e_cum, n - imp_n, side='right')); put(erow[ei], hit[0] - centre[0], hit[1] - centre[1], fxl)
            if imp_n is not None and n - imp_n < g_cum[-1]:
                gi = int(np.searchsorted(g_cum, n - imp_n, side='right')); ox, oy = gl['impact_offset']; ox += gl['impact_side']
                yy, xx = put(gcells[gi], hit[0] + ox, hit[1] + oy, fxl)
                am = np.zeros(cv.shape[:2], bool); am[ay, ax] = True; over_att += int(am[yy, xx].sum())
                if n - imp_n <= 2 and (gcells[gi][..., :3] == np.array(G.INK)).all(-1).any():
                    ring_min = min(ring_min, G.ratio(G.INK, (255, 255, 255) if n == imp_n else tint))
            frames.append(cv); fxl_all.append(fxl); n += 1
            if hold > 0: hold -= 1
            else: ta += HS.CONFIG['STEP_MS']
        # crop around the pair
        x0 = max(0, fx - 4); x1 = min(hall.shape[1], gx + GW + 8); y0 = max(0, min(fy, gy) - 18); y1 = min(hall.shape[0], CONFIG['FEET_Y'] + 8)
        crop = [f[y0:y1, x0:x1] for f in frames]; od = os.path.join(outdir, f'{key}_hit'); os.makedirs(od, exist_ok=True)
        ok_g = C2.gif_runs(crop, os.path.join(od, f'{key}-hit-3x.gif'), [HS.CONFIG['STEP_MS']] * len(crop), 3)
        ok_s = C2.gif_runs(crop, os.path.join(od, f'{key}-hit-slow-x5-3x.gif'), [HS.CONFIG['STEP_MS'] * CONFIG['SLOW']] * len(crop), 3)
        stills.append((key, frames[imp_n + 1][y0:y1, x0:x1] if imp_n is not None else crop[0], frames[imp_n + 4][y0:y1, x0:x1] if imp_n is not None else crop[0]))
        # game sheet: rows = directions (or one row), columns = kept frames, cell = the pixelfx frame; json with centre, ms, hit-stop
        game = np.vstack([np.hstack(r) for r in baked_rows]); Image.fromarray(game).save(os.path.join(od, f'{key}_hit_1x.png'))
        json.dump(dict(effect=eff, source='pixelfx ' + pm['id'] + ' (MIT)', cell=[PW, PH], centre=list(centre), rows=(D.ORDER if len(baked_rows) == 8 else ['any']),
                       frame_ms=[33] * len(erow), hitstop_ms=CONFIG['HITSTOP_MS'][weight], white_ms=HS.CONFIG['WHITE_MS'], tint_ms=HS.CONFIG['TINT_MS'], tint=HS.CONFIG['TINT'],
                       tones=['#%02x%02x%02x' % tuple(c) for c in tl], note='centre on the hit point; rows by the blow direction; glyph per <key>_glyph.json'),
                  open(os.path.join(od, f'{key}_hit.json'), 'w'), indent=1)
        # checks
        allfx = np.concatenate([f.reshape(-1, 4) for f in fxl_all]); semi = int(((allfx[:, 3] > 0) & (allfx[:, 3] < 255)).sum())
        used = {tuple(int(v) for v in p[:3]) for p in game.reshape(-1, 4) if p[3] > 0}
        cmin = min(G.ratio(c, floor) for c in used) if used else 0
        peak = max(erow, key=lambda f: int((f[..., 3] > 0).sum())); ys, xs = np.where(peak[..., 3] > 0); sh = int(stand[..., 3].any(1).sum())
        last_px = int((erow[-1][..., 3] > 0).sum()); first_px = int((erow[0][..., 3] > 0).sum())
        if kind == 'melee': touch = bool(gm[max(0, hit[1] - gy - 1):hit[1] - gy + 2, max(0, hit[0] - gx - 1):hit[0] - gx + 2].any()); cinfo = f'blade or wave tip ({hit[0]}, {hit[1]}) on the guard: {touch}'
        else: touch = proj_last is not None and abs(proj_last - (gx + front)) <= 6; cinfo = f'projectile front last drawn at x {proj_last}, guard front {gx + front} (within 6 px: {touch})'
        tag = key
        chk(f'{tag} bake', semi == 0 and len(used) <= 2 and max(orph) <= CONFIG['ORPHAN_MAX'], f'pixelfx {eff} frames {CONFIG["KEEP"][eff]}: 0 semi-alpha ({semi}), {len(used)} flat colours {sorted("#%02x%02x%02x" % c for c in used)}, orphans max {max(orph):.0f}% (gate {CONFIG["ORPHAN_MAX"]:.0f})')
        chk(f'{tag} contrast', cmin >= CONFIG['CONTRAST_MIN'], f'every effect colour against the floor, lowest {cmin:.1f}:1 (min 3)')
        chk(f'{tag} timing', imp_n is not None and len(erow) * 33 <= 133 and last_px < first_px * 1.5, f'impact at {t_imp:.0f} ms into the attack; spark {len(erow) * 33} ms; hit-stop {CONFIG["HITSTOP_MS"][weight]} ms ({weight}); last frame {last_px} px, first {first_px}')
        chk(f'{tag} contact', touch, cinfo)
        chk(f'{tag} glyph', over_att == 0 and ring_min >= 3.0, f'glyph pixels over the attacker: {over_att}; its ink outline over the flash {ring_min:.1f}:1')
        chk(f'{tag} gif', ok_g and ok_s, 'real-time and x5 slow GIFs equal their frames')
        print(f'INFO {tag} size: peak effect {xs.max() - xs.min() + 1} x {ys.max() - ys.min() + 1} px against a {sh} px tall champion ({(ys.max() - ys.min() + 1) / sh:.2f}x height)')
    # one still of every attack: the frame after impact (tint) and 4 steps on (glyph hold, spark tail)
    if stills:
        h = max(s[1].shape[0] for s in stills); w = max(s[1].shape[1] for s in stills)
        grid = np.zeros((2 * h, w * len(stills), 4), np.uint8)
        for i, (_, a, b) in enumerate(stills): grid[:a.shape[0], i * w:i * w + a.shape[1]] = a; grid[h:h + b.shape[0], i * w:i * w + b.shape[1]] = b
        Image.fromarray(grid).resize((grid.shape[1] * 2, grid.shape[0] * 2), Image.NEAREST).save(os.path.join(outdir, 'hit-fx-all-impact-2x.png'))
    n_ok = sum(1 for _, o in results if o)
    open(os.path.join(outdir, 'check.txt'), 'w').write('\n'.join(('PASS ' if o else 'FAIL ') + nm for nm, o in results) + f'\nHIT FX ALL CHECKS {n_ok} of {len(results)}\n')
    print(f'HIT FX ALL CHECKS {n_ok} of {len(results)}'); return n_ok == len(results)

if __name__ == '__main__':
    a = sys.argv[1:]; sys.exit(0 if main(*a[:6], keys=a[6:] or None) else 1)
