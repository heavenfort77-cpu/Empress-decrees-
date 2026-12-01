# Qin Chibi Court: hit effects for the machines and guards (PX53), the approved HLD-flat route of PX50/PX51 (owner 1 Dec 11:16, 12:51):
# flat colours on the pixel grid, the target white 1 frame then the gold tint (hit_fx_sample.CONFIG), a hit-stop by weight.
# Three effects, drawn in code (no pixelfx render: npm install was refused this session), each at its game size:
#   slam  = the gold men's fist slam: a flat dust ring on the floor expanding to the slam's game radius (CONFIG.GIANT slam radius 4 m)
#   roar  = the tiger machine's roar: two rings around it expanding to the roar's game radius (roar radius 6 m), its throat-fire colour
#   volley = the 弩手's lobbed volley: three bolts drop into the marked circle (volley radius 1.6 m), a small flat spark where each lands
# Run: python3 -I machine_hit_fx.py OUTDIR      (paths relative to art/px/qin-chibi; exit 1 on any FAIL)
import sys, os, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import glyph_flash as G
import hit_fx_sample as HS
import hit_fx_all as HA
import champ_attack2 as C2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ===== CONFIG =====
CONFIG = {
    # game scale: 1 m = 36 px across and 24 px down the screen (low top-down camera; the hall's 36 x 24 buffer px per metre)
    'PX_M': (36, 24),
    # game radii in metres (index.html CONFIG: giant slam radius 4, tiger roar radius 6, guard volley radius 1.6)
    'R_SLAM': 4.0, 'R_ROAR': 6.0, 'R_VOLLEY': 1.6,
    # ring frames: share of the game radius and line thickness (px) per frame, 33 ms each (Otherworld normal hit core 33-67 ms,
    # PX51 kept sparks to at most 133 ms); the last frame is broken into arcs as it fades
    'RING': [(0.35, 6), (0.7, 4), (1.0, 3), (1.0, 2)], 'RING_MS': 33,
    # roar: a second ring trails the first by this many frames (a sound wave reads as two rings)
    'ROAR_TRAIL': 1,
    # roar colour: the tiger's throat fire blended toward this warm light until 3:1 against the floor
    'ROAR_LIGHT': (255, 236, 150),
    # broken last frame: arc length and gap, degrees
    'ARC': (24, 12),
    # hit-stop by weight (ms at 60 fps): light 33 and medium 67 as PX51; heavy 100 for the giant's slam (6 frames: guides give 6+ for
    # heavy blows; a GUESS, no measured reference for a heavy hit-stop); the roar deals no damage, so no hit-stop and no white/tint
    'HITSTOP_MS': {'slam': 100, 'volley': 33, 'roar': 0},
    # volley: bolt length px, how many 33 ms frames each bolt is seen falling before it lands, landing stagger (frames), fall angle
    # (degrees from vertical, toward the shooter's facing), landing points as shares of the mark radius (x, y)
    'BOLT_LEN': 6, 'BOLT_FALL': 2, 'BOLT_STAGGER': 1, 'BOLT_ANGLE': 30, 'BOLT_LAND': [(0.0, 0.0), (-0.55, 0.35), (0.5, -0.4)],
    # small spark at each landing: arm and diagonal (px), ms per frame (2 frames, as PX50's spark)
    'SPARK_ARM': 3, 'SPARK_DIAG': 2, 'SPARK_MS': [33, 33],
    # where DG stands from the attacker's anchor, metres east (slam: inside the 4 m ring; roar: inside 6 m; volley: in the mark)
    'DG_AT': {'slam': 2.5, 'roar': 4.0, 'volley': 4.0},
    # canvas: the hall tiled to this size (px), attacker anchor (x, y), preview crop per effect (x0, y0, x1, y1)
    'CANVAS': (480, 320), 'ANCHOR': (150, 230),
    # the floor patch of out/env_1x.png (rows y0..y1, columns x0..x1): 4 x 2 whole tiles with no prop on them
    'FLOOR_PATCH': (94, 190, 108, 180),
    'CROP': {'slam': (0, 0, 480, 320), 'roar': (0, 60, 480, 320), 'volley': (60, 100, 400, 280)},
    # preview step (ms) and idle frames before and after (ms)
    'STEP_MS': 20, 'IDLE_MS': [160, 300],
    # minimum contrast of every effect colour against the hall floor (owner's art gate)
    'CONTRAST_MIN': 3.0,
}
SRC = {'slam': 'out/px41/gold_bell_slam', 'roar': 'out/px39/tiger_roar', 'volley': 'out/px37/nu_volley'}
EAST, WEST = D.ORDER.index('east'), D.ORDER.index('west')
def q(ms): return max(1, int(round(ms / CONFIG['STEP_MS'])))

def ellipse_ring(rx, thick, broken=False):
    ry = rx * CONFIG['PX_M'][1] / CONFIG['PX_M'][0]; R = int(math.ceil(rx)) + 2; Ry = int(math.ceil(ry)) + 2
    yy, xx = np.mgrid[-Ry:Ry + 1, -R:R + 1].astype(float)
    # distance to the ellipse measured along x (screen px): the ring is thick px wide at its sides
    d = np.sqrt((xx / rx) ** 2 + (yy / ry) ** 2) * rx
    m = np.abs(d - rx + thick / 2) < thick / 2
    if broken:
        ang = (np.degrees(np.arctan2(yy / ry, xx / rx)) + 360) % 360; a, g = CONFIG['ARC']; m &= (ang % (a + g)) < a
    return m, (R, Ry)

def spark(col):
    L, Dg = CONFIG['SPARK_ARM'], CONFIG['SPARK_DIAG']; S = 2 * (L + 3) + 2; c0 = S // 2 - 1; out = []
    for broken in (False, True):
        a = np.zeros((S, S, 4), np.uint8); pts = []
        for k in range(1, L + 1):
            if broken and k < L - 1: continue
            o = k + (2 if broken else 0); pts += [(c0, c0 - o), (c0, c0 + 1 + o), (c0 - o, c0), (c0 + 1 + o, c0)]
        for k in range(1, Dg + 1):
            if broken and k < Dg: continue
            o = k + (1 if broken else 0); pts += [(c0 - o, c0 - o), (c0 - o, c0 + 1 + o), (c0 + 1 + o, c0 - o), (c0 + 1 + o, c0 + 1 + o)]
        if not broken: pts += [(c0, c0), (c0 + 1, c0), (c0, c0 + 1), (c0 + 1, c0 + 1)]
        for y, x in pts: a[y, x] = (*col, 255)
        out.append(a)
    return out, c0

def load_attack(key):
    d = os.path.join(ROOT, SRC[key]); stem = os.path.basename(d)
    meta = json.load(open(os.path.join(d, stem + '.json'))); sh = np.array(Image.open(os.path.join(d, stem + '_8dir_1x.png')).convert('RGBA'))
    F = meta['frame']; cells = [sh[EAST * F:(EAST + 1) * F, i * F:(i + 1) * F] for i in range(len(meta['ms']))]
    return meta, cells

def hall_canvas():
    h = np.array(Image.open(os.path.join(ROOT, 'out/env_1x.png')).convert('RGBA')); W, H = CONFIG['CANVAS']
    # a prop-free patch of the approved hall floor (whole 36 x 24 px tiles, clear of the pillar, its shadow and the brazier) tiled
    # to the canvas, so the effects are read on the plain floor
    y0, y1, x0, x1 = CONFIG['FLOOR_PATCH']; fl = h[y0:y1, x0:x1]; reps = (H // fl.shape[0] + 1, W // fl.shape[1] + 1, 1)
    return np.tile(fl, reps)[:H, :W].copy(), tuple(int(v) for v in np.median(fl.reshape(-1, 4)[:, :3], 0))

def main(outdir):
    os.makedirs(outdir, exist_ok=True); results = []
    def chk(name, ok, info): results.append((name, ok)); print(('PASS' if ok else 'FAIL') + f' {name}: {info}')
    base, floor = hall_canvas(); AX, AY = CONFIG['ANCHOR']; pxm = CONFIG['PX_M']
    dgs = np.array(Image.open(os.path.join(ROOT, 'out/px13/dg_8dir_idle4_run8_1x.png')).convert('RGBA')); dg = dgs[WEST * 64:(WEST + 1) * 64, 0:64]
    dg_feet = int(np.where(dg[..., 3].any(1))[0].max()); dgm = dg[..., 3] > 0
    tint = HS.K2.hx(HS.CONFIG['TINT'])
    dust = HA.lift(floor, floor)
    meta_r, cells_r = load_attack('roar')
    lit = set(map(tuple, cells_r[meta_r['strike']][cells_r[meta_r['strike']][..., 3] > 0][:, :3])) - set(map(tuple, cells_r[-1][cells_r[-1][..., 3] > 0][:, :3]))
    fire = max(lit, key=lambda c: (c[0] - c[2], sum(c))) if lit else (240, 140, 40)
    # the throat fire blended toward a warm light (not white: white made it the dust ring's colour) until it clears the floor
    roar_col = next((cc for t in np.linspace(0, 1, 41) for cc in [tuple(int(round(v + (w - v) * t)) for v, w in zip(fire, CONFIG['ROAR_LIGHT']))]
                     if G.ratio(cc, floor) >= CONFIG['CONTRAST_MIN'] + 0.05), tuple(CONFIG['ROAR_LIGHT']))
    meta_v, cells_v = load_attack('volley')
    pal_v = [tuple(int(v) for v in c) for c in np.unique(cells_v[-1][cells_v[-1][..., 3] > 0][:, :3], axis=0)]
    bronze = max((c for c in pal_v if c[0] > c[2] + 30), key=sum, default=(200, 150, 80)); bolt_col = HA.lift(bronze, floor)
    sparks, c0 = spark(bolt_col)
    game = {}; previews = {}
    for key in ('slam', 'roar', 'volley'):
        meta, cells = (meta_r, cells_r) if key == 'roar' else (meta_v, cells_v) if key == 'volley' else load_attack('slam')
        F = meta['frame']; ax0, ay0 = AX - (F - 1) // 2, AY - meta['ground']
        dgx = AX + int(round(CONFIG['DG_AT'][key] * pxm[0])) - 32; dgy = AY - dg_feet
        ms = meta['ms']; st = meta['strike']; hs = CONFIG['HITSTOP_MS'][key]
        tl = [len(ms) - 1] * q(CONFIG['IDLE_MS'][0])
        for i in range(st): tl += [i] * q(ms[i])
        # melee and ring hits hold attacker and target at contact; the volley's bolts are in flight, so the hit (flash, target-only
        # hit-stop) starts when the first bolt lands, BOLT_FALL frames after the release
        contact = len(tl); tl += [st] * (q(hs) if hs and key != 'volley' else 0)
        for i in range(st, len(ms)): tl += [i] * q(ms[i])
        tl += [len(ms) - 1] * q(CONFIG['IDLE_MS'][1])
        hit = contact + (CONFIG['BOLT_FALL'] * q(CONFIG['RING_MS']) if key == 'volley' else 0)
        w_end = hit + q(HS.CONFIG['WHITE_MS']); t_end = w_end + q(HS.CONFIG['TINT_MS'])
        frames = []; fxs = []; fx_layer_all = []
        # effect frames (the game sheet), timed from contact
        eff = []
        if key in ('slam', 'roar'):
            R = CONFIG['R_SLAM' if key == 'slam' else 'R_ROAR'] * pxm[0]; col = dust if key == 'slam' else roar_col
            rings = [ellipse_ring(f * R, t, broken=(i == len(CONFIG['RING']) - 1)) for i, (f, t) in enumerate(CONFIG['RING'])]
            n = len(rings) + (CONFIG['ROAR_TRAIL'] if key == 'roar' else 0)
            for i in range(n):
                parts = [rings[i]] if i < len(rings) else []
                if key == 'roar' and 0 <= i - CONFIG['ROAR_TRAIL'] < len(rings) - 1: parts.append(rings[i - CONFIG['ROAR_TRAIL']])
                eff.append([(m, ctr, col) for m, ctr in parts])
            # centre: both are game circles around the unit's own spot (slam ring, roar circle), so the ring shows the area that hits
            centre = (AX, AY)
        else:
            Rv = CONFIG['R_VOLLEY'] * pxm[0]; mx, my = AX + int(round(CONFIG['DG_AT']['volley'] * pxm[0])), AY
            lands = [(mx + int(round(u * Rv)), my + int(round(v * Rv * pxm[1] / pxm[0]))) for u, v in CONFIG['BOLT_LAND']]
            # the first bolt lands on DG's body (at his chest height above his feet: a lob comes down on him, not on the floor)
            ys, xs = np.where(dgm); lands[0] = (dgx + int(np.median(xs)), dgy + int(np.percentile(ys, 60)))
            fall, stg = CONFIG['BOLT_FALL'], CONFIG['BOLT_STAGGER']; ang = math.radians(CONFIG['BOLT_ANGLE'])
            n = fall + stg * (len(lands) - 1) + len(CONFIG['SPARK_MS'])
            for i in range(n):
                parts = []
                for b, (lx, ly) in enumerate(lands):
                    k = i - b * stg
                    if 0 <= k < fall:
                        # the bolt falls from up-left (shot from the west) along a steep line, its tip reaching the landing point at k = fall
                        dd = (fall - k) * 10; tx, ty = lx - dd * math.sin(ang), ly - dd * math.cos(ang)
                        L = CONFIG['BOLT_LEN']; pts = [(int(round(ty - j * math.cos(ang))), int(round(tx - j * math.sin(ang)))) for j in range(L)]
                        parts.append(('pts', pts, bolt_col))
                    elif 0 <= k - fall < len(sparks): parts.append(('spr', sparks[k - fall], (lx - c0, ly - c0)))
                eff.append(parts)
            centre = (mx, my)
        e_ms = [CONFIG['RING_MS']] * len(eff) if key != 'volley' else [CONFIG['RING_MS']] * len(eff)
        e_cum = np.cumsum([q(m) for m in e_ms])
        for n_, fi in enumerate(tl):
            cv = base.copy(); fl = np.zeros_like(cv)
            def put(img, x, y, layer=None):
                ys_, xs_ = np.where(img[..., 3] > 0); yy, xx = ys_ + y, xs_ + x
                ok = (yy >= 0) & (yy < cv.shape[0]) & (xx >= 0) & (xx < cv.shape[1]); cv[yy[ok], xx[ok]] = img[ys_[ok], xs_[ok]]
                if layer is not None: layer[yy[ok], xx[ok]] = img[ys_[ok], xs_[ok]]
            def paint(mask, ctr, col, at):
                ys_, xs_ = np.where(mask); yy, xx = ys_ - ctr[1] + at[1], xs_ - ctr[0] + at[0]
                ok = (yy >= 0) & (yy < cv.shape[0]) & (xx >= 0) & (xx < cv.shape[1]); cv[yy[ok], xx[ok]] = (*col, 255); fl[yy[ok], xx[ok]] = (*col, 255)
            k = n_ - contact; ei = int(np.searchsorted(e_cum, k, side='right')) if k >= 0 and k < e_cum[-1] else None
            # floor rings first (under the characters)
            if ei is not None and key in ('slam', 'roar'):
                for m, ctr, col in eff[ei]: paint(m, ctr, col, centre)
            put(cells[fi], ax0, ay0)
            d = dg.copy()
            if hs and hit <= n_ < w_end: d[dgm] = (255, 255, 255, 255)
            elif hs and w_end <= n_ < t_end: d[dgm] = (*tint, 255)
            put(d, dgx, dgy, fl if hs and hit <= n_ < t_end else None)
            if ei is not None and key == 'volley':
                for p in eff[ei]:
                    if p[0] == 'pts':
                        for y, x in p[1]:
                            if 0 <= y < cv.shape[0] and 0 <= x < cv.shape[1]: cv[y, x] = (*p[2], 255); fl[y, x] = (*p[2], 255)
                    else: put(p[1], p[2][0], p[2][1], fl)
            frames.append(cv); fxs.append(fl)
        x0, y0, x1, y1 = CONFIG['CROP'][key]; crop = [f[y0:y1, x0:x1] for f in frames]
        ok_g = C2.gif_runs(crop, os.path.join(outdir, f'{key}-hit-3x.gif'), [CONFIG['STEP_MS']] * len(crop), 3)
        pick = list(range(max(0, contact - 2), min(len(crop), contact + int(e_cum[-1]) + 3), 2))
        strip = np.hstack([crop[i] for i in pick]); Image.fromarray(strip).save(os.path.join(outdir, f'{key}-hit-frames-1x.png'))
        # game sheet: the effect frames alone, one cell each, pivot = centre (rings) or the landing point (volley frames are drawn per bolt)
        if key != 'volley':
            cells_e = []
            for parts in eff:
                Rm = max(c[0] for _, c, _ in parts) if parts else 0; Rym = max(c[1] for _, c, _ in parts) if parts else 0
                W2, H2 = 2 * int(CONFIG['R_SLAM' if key == 'slam' else 'R_ROAR'] * pxm[0]) + 6, 2 * int(CONFIG['R_SLAM' if key == 'slam' else 'R_ROAR'] * pxm[1]) + 6
                a = np.zeros((H2, W2, 4), np.uint8)
                for m, ctr, col in parts:
                    ys_, xs_ = np.where(m); a[ys_ - ctr[1] + H2 // 2, xs_ - ctr[0] + W2 // 2] = (*col, 255)
                cells_e.append(a)
            Image.fromarray(np.hstack(cells_e)).save(os.path.join(outdir, f'{key}_ring_1x.png'))
            game[key] = dict(cell=[W2, H2], pivot=[W2 // 2, H2 // 2], frames=len(cells_e), ms=e_ms, hitstop_ms=hs, radius_m=CONFIG['R_SLAM' if key == 'slam' else 'R_ROAR'],
                             colour='#%02x%02x%02x' % (dust if key == 'slam' else roar_col), white_tint=bool(hs))
            fx_layer_all.append(np.hstack(cells_e))
        else:
            # the bolt as it falls (tip at the bottom right), the same line the preview draws
            L = CONFIG['BOLT_LEN']; ang = math.radians(CONFIG['BOLT_ANGLE'])
            pts = [(int(round(j * math.cos(ang))), int(round(j * math.sin(ang)))) for j in range(L)]
            a = np.zeros((max(p_[0] for p_ in pts) + 1, max(p_[1] for p_ in pts) + 1, 4), np.uint8)
            for y, x in pts: a[y, x] = (*bolt_col, 255)
            Image.fromarray(a).save(os.path.join(outdir, 'volley_bolt_1x.png')); Image.fromarray(np.hstack(sparks)).save(os.path.join(outdir, 'volley_spark_1x.png'))
            game[key] = dict(bolt='volley_bolt_1x.png', bolt_angle_deg=CONFIG['BOLT_ANGLE'], fall_frames=CONFIG['BOLT_FALL'], stagger_frames=CONFIG['BOLT_STAGGER'],
                             spark='volley_spark_1x.png', spark_cell=sparks[0].shape[0], spark_pivot=[c0, c0], spark_ms=CONFIG['SPARK_MS'], hitstop_ms=hs, hitstop_on='target only, from the first landing',
                             land_share=CONFIG['BOLT_LAND'], radius_m=CONFIG['R_VOLLEY'], colour='#%02x%02x%02x' % bolt_col, white_tint=True)
        previews[key] = (frames, fxs, hit, w_end, t_end, ok_g, eff, centre, dgx, dgy)
    json.dump(game, open(os.path.join(outdir, 'machine_hit_fx.json'), 'w'), indent=1)
    # ---------- checks ----------
    allfx = np.concatenate([f.reshape(-1, 4) for k in previews for f in previews[k][1]]); semi = int(((allfx[:, 3] > 0) & (allfx[:, 3] < 255)).sum())
    chk('effects', semi == 0, f'0 semi-alpha in every effect pixel: {semi}')
    cols = {'dust ring': dust, 'roar ring': roar_col, 'bolt and spark': bolt_col}
    chk('contrast', all(G.ratio(c, floor) >= CONFIG['CONTRAST_MIN'] for c in cols.values()),
        ', '.join(f'{k} #%02x%02x%02x %.1f:1' % (*c, G.ratio(c, floor)) for k, c in cols.items()) + f' against the floor #%02x%02x%02x (min {CONFIG["CONTRAST_MIN"]})' % floor)
    for key in ('slam', 'roar'):
        eff = previews[key][6]; rads = [max((c[0] for _, c, _ in parts), default=0) for parts in eff[:len(CONFIG['RING'])]]
        want = CONFIG['R_SLAM' if key == 'slam' else 'R_ROAR'] * pxm[0]
        m_last, c_last = ellipse_ring(want, 1)
        xs_r = np.where(m_last.any(0))[0]; ys_r = np.where(m_last.any(1))[0]; wpx, hpx = xs_r.max() - xs_r.min() + 1, ys_r.max() - ys_r.min() + 1
        grows = all(b >= a for a, b in zip(rads, rads[1:])) and rads[0] < rads[-1]
        size_ok = abs(wpx - 2 * want) <= 2 and abs(hpx - 2 * want * pxm[1] / pxm[0]) <= 2
        chk(f'{key} ring', grows and size_ok, f'grows {rads[0]}..{rads[-1]} px (half-width box); full ring {wpx} x {hpx} px = the game radius {want / pxm[0]:.1f} m at 36 x 24 px per m '
            f'({2 * want:.0f} x {2 * want * pxm[1] / pxm[0]:.0f}); thinner each frame {[t for _, t in CONFIG["RING"]]}')
    tot = {k: len(previews[k][6]) * CONFIG['RING_MS'] for k in previews}
    chk('timing', all(CONFIG['RING_MS'] <= 67 for _ in [0]) and tot['slam'] <= 133 and tot['roar'] <= 167 and q(HS.CONFIG['WHITE_MS']) == 1 and q(HS.CONFIG['TINT_MS']) == 2,
        f"frames {CONFIG['RING_MS']} ms; slam ring {tot['slam']} ms (max 133 as PX51), roar {tot['roar']} ms (max 167: two rings), volley {tot['volley']} ms over 3 staggered bolts; "
        f"hit-stop slam {CONFIG['HITSTOP_MS']['slam']} (GUESS) / volley {CONFIG['HITSTOP_MS']['volley']} / roar 0 (no damage)")
    # volley: every bolt lands inside the mark ellipse; the first lands on DG
    Rv = CONFIG['R_VOLLEY'] * pxm[0]; mx, my = previews['volley'][7]; dgx, dgy = previews['volley'][8], previews['volley'][9]
    lands = [(mx + int(round(u * Rv)), my + int(round(v * Rv * pxm[1] / pxm[0]))) for u, v in CONFIG['BOLT_LAND'][1:]]
    inside = all(((x - mx) / Rv) ** 2 + ((y - my) / (Rv * pxm[1] / pxm[0])) ** 2 <= 1 for x, y in lands)
    ys, xs = np.where(dgm); l0 = (dgx + int(np.median(xs)), dgy + int(np.percentile(ys, 60))); on_dg = bool(dgm[l0[1] - dgy, l0[0] - dgx])
    chk('volley contact', inside and on_dg, f'bolts 2-3 land inside the {CONFIG["R_VOLLEY"]} m mark: {inside}; bolt 1 lands on DG: {on_dg}')
    # white then tint on DG at contact for the damaging hits; none for the roar
    wt = []
    for key in previews:
        frames, fxs, contact, w_end, t_end = previews[key][:5]; dgx_, dgy_ = previews[key][8], previews[key][9]
        # DG's pixels, less those under an effect drawn over him (a spark or bolt landing on him)
        efc = np.array([dust, roar_col, bolt_col])
        def sub(f):
            p_ = f[dgy_:dgy_ + 64, dgx_:dgx_ + 64][dgm][:, :3]; return p_[~(p_[:, None, :] == efc[None]).all(-1).any(1)]
        white = (sub(frames[contact])[:, :3] == 255).all(); tinted = (sub(frames[w_end])[:, :3] == np.array(tint)).all()
        wt.append((key, bool(white), bool(tinted)))
    ok_wt = all((w and t) if CONFIG['HITSTOP_MS'][k] else (not w and not t) for k, w, t in wt)
    chk('target flash', ok_wt, '; '.join(f'{k}: white {w}, tint {t}' for k, w, t in wt) + ' (roar: none, it deals no damage)')
    chk('gif', all(previews[k][5] for k in previews), 'real-time GIFs equal their frames')
    n_ok = sum(1 for _, o in results if o)
    open(os.path.join(outdir, 'check.txt'), 'w').write('\n'.join(('PASS ' if o else 'FAIL ') + nm for nm, o in results) + f'\nMACHINE HIT FX CHECKS {n_ok} of {len(results)}\n')
    print(f'MACHINE HIT FX CHECKS {n_ok} of {len(results)}')
    return n_ok == len(results)

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
