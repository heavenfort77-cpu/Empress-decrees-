# Qin Chibi Court: play-size preview of the champions' basic attacks facing east in the approved hall, each looping at its own kit
# interval, projectiles flying from their release points (a PREVIEW of the game's flight: speed from the kit, or champ_attack2's
# PREVIEW_SPEED where the kit gives none). Run: python3 -I attack_preview.py PX43_DIR PX48_DIR HALL_PNG OUT_DIR
import sys, os, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import champ_attack2 as C2
from move_loops import gif

# ===== CONFIG =====
CONFIG = {
    # the lineup: attack key, folder (px43 = 法甲, approved; px48 = the rest), projectile kind or None
    'LINEUP': [('fa', 'px43', None), ('ru_cut', 'px48', None), ('ru_shot', 'px48', 'arrow'), ('yy_dark', 'px48', 'orb'), ('za', 'px48', 'orb'),
               ('ming', 'px48', 'wheel'), ('zh', 'px48', 'token'), ('nong', 'px48', None), ('mo', 'px48', 'bolt'), ('dao', 'px48', None)],
    # columns, column pitch, the two rows' sprite top in the canvas (pixels), canvas = the hall repeated across
    'COLS': 5, 'PITCH': 124, 'ROWS_Y': (52, 120), 'HALL_TILES': 2,
    # the rows of the canvas each preview GIF shows (top, bottom)
    'ROW_CROPS': ((44, 118), (112, 186)),
    # preview clock: step in ms, length in ms; a projectile is shown until it has flown this far, pixels
    'STEP_MS': 40, 'LEN_MS': 2000, 'FLY_MAX': 96,
}

def main(px43, px48, hall_png, outdir):
    os.makedirs(outdir, exist_ok=True); hall = Image.open(hall_png).convert('RGBA'); H = hall.height
    canvas0 = Image.new('RGBA', (hall.width * CONFIG['HALL_TILES'], H))
    for i in range(CONFIG['HALL_TILES']): canvas0.alpha_composite(hall, (i * hall.width, 0))
    e = D.ORDER.index('east'); items = []
    for n, (key, src, proj) in enumerate(CONFIG['LINEUP']):
        d = os.path.join(px43 if src == 'px43' else px48, f'{key}_attack'); meta = json.load(open(os.path.join(d, f'{key}_attack.json' if src == 'px43' else f'{key}_attack_8dir.json')))
        sheet = np.array(Image.open(os.path.join(d, f'{key}_attack_8dir_1x.png')).convert('RGBA'))
        wave = [os.path.join(d, e_, f'{key}_{e_}_8dir_1x.png') for e_ in ('wave', 'flash')]; wave = [w_ for w_ in wave if os.path.exists(w_)]; wave = np.array(Image.open(wave[0]).convert('RGBA')) if wave else None
        ps = None; rel = None; speed = None
        if proj:
            pm = json.load(open(os.path.join(d, proj, f'{key}_{proj}.json'))); pimg = np.array(Image.open(os.path.join(d, proj, f'{key}_{proj}_1x.png')).convert('RGBA')); P = pm['cell']
            ps = [pimg[:, i * P:(i + 1) * P] for i in range(pimg.shape[1] // P)] if proj == 'wheel' else [pimg[e * P:(e + 1) * P]]
            speed = (pm.get('speed_mps') or C2.CONFIG['PREVIEW_SPEED']) * C2.CONFIG['PX_M']; rel = meta['views'][e]['release']
        x0 = 4 + (n % CONFIG['COLS']) * CONFIG['PITCH']; y0 = CONFIG['ROWS_Y'][n // CONFIG['COLS']]
        items.append(dict(key=key, sheet=sheet, wave=wave, ms=meta['ms'], tags=meta['tags'], ps=ps, rel=rel, speed=speed, proj=proj, x0=x0, y0=y0))
    frames = []
    for t in range(0, CONFIG['LEN_MS'], CONFIG['STEP_MS']):
        cv = canvas0.copy()
        for it in sorted(items, key=lambda q: q['y0']):
            tot = sum(it['ms']); tt = t % tot; cum = np.cumsum(it['ms']); fi = int(np.searchsorted(cum, tt, side='right')); fi = min(fi, len(it['ms']) - 1)
            cell = it['sheet'][e * 64:(e + 1) * 64, fi * 64:(fi + 1) * 64]
            if it['wave'] is not None:
                w = it['wave'][e * 64:(e + 1) * 64, fi * 64:(fi + 1) * 64]; cell = cell.copy(); m = w[..., 3] > 0; cell[m] = w[m]
            cv.alpha_composite(Image.fromarray(np.ascontiguousarray(cell)), (it['x0'], it['y0']))
            if it['ps'] is not None and it['rel'] is not None:
                si = it['tags'].index('strike'); t_rel = sum(it['ms'][:si]); dt = (tt - t_rel) / 1000.0
                if dt >= 0:
                    dist = it['speed'] * dt
                    if it['proj'] == 'wheel':
                        out_ = CONFIG['FLY_MAX']; dist = dist if dist <= out_ else max(0.0, 2 * out_ - dist)
                        show = dt * it['speed'] <= 2 * out_
                    else: show = dist <= CONFIG['FLY_MAX']
                    if show:
                        p = it['ps'][int(t / CONFIG['STEP_MS']) % len(it['ps'])]; P = p.shape[0]
                        x = int(it['x0'] + it['rel'][0] + dist - P / 2); y = int(it['y0'] + it['rel'][1] - P / 2)
                        cv.alpha_composite(Image.fromarray(np.ascontiguousarray(p)), (x, y))
        frames.append(np.array(cv))
    # one GIF per row: the whole lineup has more colours than one GIF palette holds (262)
    ok = True
    for r, (y_a, y_b) in enumerate(CONFIG['ROW_CROPS']):
        ok &= C2.gif_runs([f[y_a:y_b] for f in frames], os.path.join(outdir, f'champion-attacks-east-in-hall-row{r + 1}-2x.gif'), [CONFIG['STEP_MS']] * len(frames), 2)
    Image.fromarray(frames[10]).resize((canvas0.width * 3, H * 3), Image.NEAREST).save(os.path.join(outdir, 'champion-attacks-east-in-hall-3x.png'))
    print(('PASS' if ok else 'FAIL') + f' preview gif: {len(frames)} frames of {CONFIG["STEP_MS"]} ms, every decoded frame equals its source: {ok}')
    return ok

if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:5]) else 1)
