# Qin Chibi Court: hit effect sample, round 1 (owner 1 Dec 11:16: "HLD flat" hit style, glyph "move to impact").
# 法甲's approved cut (PX43) lands on an approved guard 卒 (PX26) in the approved hall. Measured references (FX-REFERENCE-STUDY.md):
# Hyper Light Drifter: the hit target turns white 1 frame, then a flat red silhouette about 33 ms, no particles on a plain hit;
# Otherworld Legends: normal-hit core 33-67 ms; its sound word sits at the impact. Here: target white then tint, a small flat spark
# at the hit point (33-67 ms), a hit-stop at contact (attacker and target hold; the impact effects run), the suit glyph at the impact.
# Run: python3 -I hit_fx_sample.py PX43_DIR PX26_DIR PX49_DIR HALL_PNG OUTDIR
import sys, os, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import champ_kit2 as K2
import champ_attack2 as C2
import glyph_flash as G

# ===== CONFIG =====
CONFIG = {
    # game timings at 60 fps (ms): target white, then tint; hit-stop at contact (sword = medium weapon: guides give 4-6 frames, HLD about 4)
    'WHITE_MS': 17, 'TINT_MS': 33, 'HITSTOP_MS': 67,
    # hurt tint after the white frame: HLD's red (#ef0506) measured 1.4:1 on our red-brown floor (round 1) and vanished; gold ramp tone 6
    # (#f1c76c) measured 2.997:1 against the floor (just under 3); #f6cb6e = that gold with its value raised 2 %: 3.08:1 against the
    # floor, 1.53:1 against the white frame (searched in the gold hue; lead's pick)
    'TINT': '#f6cb6e',
    # spark at the hit point: arm lengths (px) of frame A (full) and frame B (broken off), ms each (total inside the 33-67 ms normal-hit range)
    'SPARK_ARM': 5, 'SPARK_DIAG': 3, 'SPARK_MS': [33, 33],
    # spark colour: the attacker school's ramp tone (6 = lightest)
    'SPARK_TONE': 6,
    # preview clock step (ms): GIF frames under 20 ms are slowed by browsers, so the preview runs at 50 fps; the game uses the ms above
    'STEP_MS': 20,
    # preview: idle before and after the attack (ms), slow-motion factor, crop box in the hall (x0, y0, x1, y1), sprite feet row
    'IDLE_MS': [200, 360], 'SLOW': 5, 'CROP': (60, 70, 230, 175), 'FEET_Y': 160,
    # where the attacker stands (sprite cell left x); the guard is placed so the blade tip reaches GUARD_REACH px into its body
    'FA_X': 90, 'GUARD_REACH': 4,
}
EAST, WEST = D.ORDER.index('east'), D.ORDER.index('west')

def q(ms): return max(1, int(round(ms / CONFIG['STEP_MS'])))

def main(px43, px26, px49, hall_png, outdir):
    os.makedirs(outdir, exist_ok=True); results = []
    def chk(name, ok, info): results.append((name, ok)); print(('PASS' if ok else 'FAIL') + f' {name}: {info}')
    hall = np.array(Image.open(hall_png).convert('RGBA'))
    fa = np.array(Image.open(os.path.join(px43, 'fa_attack', 'fa_attack_8dir_1x.png')).convert('RGBA')); fam = json.load(open(os.path.join(px43, 'fa_attack', 'fa_attack.json')))
    gd = np.array(Image.open(os.path.join(px26, 'guard_zu_8dir_1x.png')).convert('RGBA')); GW = gd.shape[0]
    guard = gd[:, WEST * GW:(WEST + 1) * GW]
    gl = json.load(open(os.path.join(px49, 'fa_glyph', 'fa_glyph.json'))); gsheet = np.array(Image.open(os.path.join(px49, 'fa_glyph', 'fa_glyph_1x.png')).convert('RGBA')); GC = gl['cell']
    gcells = [gsheet[:, i * GC:(i + 1) * GC] for i in range(gl['frames'])]
    fa_cells = [fa[EAST * 64:(EAST + 1) * 64, i * 64:(i + 1) * 64] for i in range(len(fam['ms']))]
    stand, strike = fa_cells[-1], fa_cells[fam['strike']]
    def feet(a): return int(np.where(a[..., 3].any(1))[0].max())
    fy = CONFIG['FEET_Y'] - feet(stand); gy = CONFIG['FEET_Y'] - feet(guard); fx = CONFIG['FA_X']
    # blade tip on the strike frame = the rightmost pixel the strike adds to the standing sprite
    add = (strike[..., 3] > 0) & ~(stand[..., 3] > 0); ys, xs = np.where(add); tip_x = int(xs.max()); tip_y = int(ys[xs == tip_x].mean())
    gm = guard[..., 3] > 0; gys, gxs = np.where(gm)
    # the guard's body front (west side), ignoring the spear: the leftmost column of its widest rows
    body_rows = gm.sum(1) >= 0.6 * gm.sum(1).max(); front = int(min(np.where(gm[r])[0].min() for r in np.where(body_rows)[0]))
    gx = fx + tip_x - front - CONFIG['GUARD_REACH'] + 1
    hit = (fx + tip_x, fy + tip_y)
    sch = K2.make_ramp(G.CONFIG['SCHOOL']['fa'], n=7); spark_col = sch[CONFIG['SPARK_TONE']]
    tint = K2.hx(CONFIG['TINT'])
    # spark frames (flat, one colour): A = cross + diagonals from a 2x2 core; B = the arm ends broken off and pushed out
    S = 2 * (CONFIG['SPARK_ARM'] + 3) + 2; c0 = S // 2 - 1
    def spark(broken):
        a = np.zeros((S, S, 4), np.uint8); L = CONFIG['SPARK_ARM']; Dg = CONFIG['SPARK_DIAG']; pts = []
        for k in range(1, L + 1):
            if broken and k < L - 1: continue
            o = k + (2 if broken else 0); pts += [(c0, c0 - o), (c0, c0 + 1 + o), (c0 - o, c0), (c0 + 1 + o, c0)]
        for k in range(1, Dg + 1):
            if broken and k < Dg: continue
            o = k + (1 if broken else 0); pts += [(c0 - o, c0 - o), (c0 - o, c0 + 1 + o), (c0 + 1 + o, c0 - o), (c0 + 1 + o, c0 + 1 + o)]
        if not broken: pts += [(c0, c0), (c0 + 1, c0), (c0, c0 + 1), (c0 + 1, c0 + 1)]
        for y, x in pts:
            if 0 <= y < S and 0 <= x < S: a[y, x] = (*spark_col, 255)
        return a
    sparks = [spark(False), spark(True)]
    # timeline (preview steps): idle, windup, [contact] hit-stop, strike, hit, recover, stand, idle
    ms = fam['ms']; tl = []
    tl += [('fa', len(ms) - 1)] * q(CONFIG['IDLE_MS'][0]) + [('fa', 0)] * q(ms[0])
    contact = len(tl); tl += [('fa', fam['strike'])] * q(CONFIG['HITSTOP_MS'])
    for i in range(fam['strike'], len(ms)): tl += [('fa', i)] * q(ms[i])
    tl += [('fa', len(ms) - 1)] * q(CONFIG['IDLE_MS'][1])
    stop = range(contact, contact + q(CONFIG['HITSTOP_MS']))
    w_end = contact + q(CONFIG['WHITE_MS']); t_end = w_end + q(CONFIG['TINT_MS'])
    sp_cum = np.cumsum([q(m) for m in CONFIG['SPARK_MS']]); g_cum = np.cumsum([q(m) for m in gl['ms']])
    frames = []; fx_only = []; ring_vs = []; glyph_over_attacker = 0; glyph_over_face = 0; gface = None
    grows = np.where(gm.any(1))[0]; face_rows = (int(grows.min()), int(grows.min()) + 14)
    for n, (_, fi) in enumerate(tl):
        cv = hall.copy(); fxl = np.zeros_like(cv)
        def put(img, x, y, layer=None):
            h, w = img.shape[:2]; m = img[..., 3] > 0; ys_, xs_ = np.where(m); yy, xx = ys_ + y, xs_ + x
            ok = (yy >= 0) & (yy < cv.shape[0]) & (xx >= 0) & (xx < cv.shape[1])
            cv[yy[ok], xx[ok]] = img[ys_[ok], xs_[ok]]
            if layer is not None: layer[yy[ok], xx[ok]] = img[ys_[ok], xs_[ok]]
            return yy[ok], xx[ok]
        # depth: the guard stands to the right on the same row; draw the attacker first, the guard over it
        ay, ax = put(fa_cells[fi], fx, fy)
        g = guard.copy()
        if contact <= n < w_end: g[gm] = (255, 255, 255, 255)
        elif w_end <= n < t_end: g[gm] = (*tint, 255)
        put(g, gx, gy, fxl if contact <= n < t_end else None)
        if contact <= n < contact + sp_cum[-1]:
            si = int(np.searchsorted(sp_cum, n - contact, side='right')); put(sparks[si], hit[0] - c0, hit[1] - c0, fxl)
        if contact <= n < contact + g_cum[-1]:
            gi = int(np.searchsorted(g_cum, n - contact, side='right')); ox, oy = gl['impact_offset']; ox += gl['impact_side']
            yy, xx = put(gcells[gi], hit[0] + ox, hit[1] + oy, fxl)
            amask = np.zeros(cv.shape[:2], bool); amask[ay, ax] = True; glyph_over_attacker += int(amask[yy, xx].sum())
            # the glyph's outline must read over the target's flash: ink ring pixels against white / tint (checked below)
            if contact <= n < t_end: ring_vs.append(min(G.ratio(tuple(int(v) for v in p_[:3]), (255, 255, 255) if n < w_end else tint) for p_ in gcells[gi][gcells[gi][..., 3] > 0] if tuple(int(v) for v in p_[:3]) == G.INK) if (gcells[gi][..., :3] == np.array(G.INK)).all(-1).any() else 0.0)
            if gi == 1:
                fm = np.zeros(cv.shape[:2], bool); fr = guard[face_rows[0]:face_rows[1]]; fyy, fxx = np.where(fr[..., 3] > 0); fm[fyy + face_rows[0] + gy, fxx + gx] = True
                gface = int(fm[yy, xx].sum()); glyph_over_face = gface
        frames.append(cv); fx_only.append(fxl)
    x0, y0, x1, y1 = CONFIG['CROP']; crop = [f[y0:y1, x0:x1] for f in frames]
    ok_g = C2.gif_runs(crop, os.path.join(outdir, 'hit-fx-sample-3x.gif'), [CONFIG['STEP_MS']] * len(crop), 3)
    ok_s = C2.gif_runs(crop, os.path.join(outdir, 'hit-fx-sample-slow-x5-3x.gif'), [CONFIG['STEP_MS'] * CONFIG['SLOW']] * len(crop), 3)
    pick = list(range(contact - 2, contact + q(CONFIG['HITSTOP_MS']) + 8))
    strip = np.hstack([crop[i] for i in pick]); Image.fromarray(strip).resize((strip.shape[1] * 3, strip.shape[0] * 3), Image.NEAREST).save(os.path.join(outdir, 'hit-fx-sample-frames-3x.png'))
    Image.fromarray(crop[contact + 1]).resize(((x1 - x0) * 4, (y1 - y0) * 4), Image.NEAREST).save(os.path.join(outdir, 'hit-fx-contact-4x.png'))
    # game sheets: the spark (2 frames) and the hurt tint colour
    Image.fromarray(np.hstack(sparks)).save(os.path.join(outdir, 'hit_spark_fa_1x.png'))
    json.dump(dict(spark_cell=S, spark_pivot=[c0, c0], spark_ms=CONFIG['SPARK_MS'], white_ms=CONFIG['WHITE_MS'], tint_ms=CONFIG['TINT_MS'], tint='#%02x%02x%02x' % tint,
                   hitstop_ms=CONFIG['HITSTOP_MS'], note='at contact: target silhouette white then tint; spark pivot on the hit point; attacker and target hold for hitstop_ms; glyph per fa_glyph.json at the hit point'),
              open(os.path.join(outdir, 'hit_fx_fa.json'), 'w'), indent=1)
    # checks
    allfx = np.concatenate([f.reshape(-1, 4) for f in fx_only]); semi = int(((allfx[:, 3] > 0) & (allfx[:, 3] < 255)).sum())
    floor = tuple(int(v) for v in np.median(hall[hall.shape[0] // 2:].reshape(-1, 4)[:, :3], 0))
    touch = gm[max(0, tip_y + fy - gy - 1):tip_y + fy - gy + 2, max(0, hit[0] - gx - 1):hit[0] - gx + 2].any()
    sp_px = [int((s_[..., 3] > 0).sum()) for s_ in sparks]
    chk('effects', semi == 0, f'0 semi-alpha in every effect pixel of {len(frames)} frames: {semi}')
    chk('timing', q(CONFIG['WHITE_MS']) == 1 and q(CONFIG['TINT_MS']) == 2 and sum(CONFIG['SPARK_MS']) <= 67 and q(CONFIG['HITSTOP_MS']) >= 3,
        f'white {CONFIG["WHITE_MS"]} ms (1 frame at 60 fps), tint {CONFIG["TINT_MS"]} ms, spark {sum(CONFIG["SPARK_MS"])} ms (Otherworld normal hit 33-67), hit-stop {CONFIG["HITSTOP_MS"]} ms; preview steps {q(CONFIG["WHITE_MS"])}/{q(CONFIG["TINT_MS"])}/{q(CONFIG["HITSTOP_MS"])} of 20 ms')
    chk('contact', bool(touch), f'blade tip ({hit[0]}, {hit[1]}) lies on the guard: {bool(touch)}; guard placed {CONFIG["GUARD_REACH"]} px inside the reach')
    chk('spark', G.ratio(spark_col, floor) >= 3.0 and 3 <= sp_px[1] and sp_px[0] <= 64,
        f'flat one colour {"#%02x%02x%02x" % spark_col}, {G.ratio(spark_col, floor):.1f}:1 against the floor; {sp_px[0]} then {sp_px[1]} px')
    chk('tint', G.ratio(tint, floor) >= 3.0 and G.ratio(tint, (255, 255, 255)) >= 1.5, f'hurt tint {"#%02x%02x%02x" % tint}: {G.ratio(tint, floor):.1f}:1 against the floor (min 3), {G.ratio(tint, (255, 255, 255)):.2f}:1 against the white frame (min 1.5)')
    chk('glyph over flash', len(ring_vs) > 0 and min(ring_vs) >= 3.0, f'ink outline of the glyph against the white and tint flash under it: min {min(ring_vs) if ring_vs else 0:.1f}:1 over {len(ring_vs)} frames (min 3)')
    chk('glyph', glyph_over_attacker == 0, f'法 at the impact, pixels over 法甲 in any frame: {glyph_over_attacker}; over the guard\'s head rows on the hold frame: {glyph_over_face} (info)')
    chk('gif', ok_g and ok_s, 'real-time and x5 slow GIFs equal their frames')
    n_ok = sum(1 for _, o in results if o)
    # info, not a check: 法甲's slash width against his height (HLD slash 1.8x its character's height)
    sw = int(add.any(0).sum()); sh = int(stand[..., 3].any(1).sum())
    print(f'INFO slash: 法甲 strike frame adds {sw} px of width on a {sh} px tall sprite = {sw / sh:.2f}x height (HLD 1.8x)')
    open(os.path.join(outdir, 'check.txt'), 'w').write('\n'.join(('PASS ' if o else 'FAIL ') + nm for nm, o in results) + f'\nHIT FX CHECKS {n_ok} of {len(results)}\n')
    print(f'HIT FX CHECKS {n_ok} of {len(results)}'); return n_ok == len(results)

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:6]) else 1)
