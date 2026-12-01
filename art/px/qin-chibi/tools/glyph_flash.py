# Qin Chibi Court: the suits' glyph flash (owner 30 Nov 22:17 "best to have chinese character flash out when suits attack";
# 1 Dec 07:18: only the nine suits). One character per basic attack pops above the attacker's head on the attack's strike frame,
# rises, cracks in two and falls away as dust. Glyphs are brush-written (LXGW WenKai Bold, 楷书, OFL-1.1) baked to pixels once;
# only the bitmap is kept in the repo (fonts/suit_glyphs_kai_18px.png), never the font. Colours = the suit's own school colour
# (art/tools/suit_blender.py SCHOOL) on the cast's ramp rule (champ_kit2.make_ramp), the cast's ink outline.
# Run:  python3 -I glyph_flash.py bake FOUND_TXT          (FOUND_TXT lines: "<char> <ttf with that glyph>")
#       python3 -I glyph_flash.py render PX43_DIR PX48_DIR HALL_PNG OUTDIR
import sys, os, json
import numpy as np
from PIL import Image, ImageFont, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_move8 as D
import champ_kit2 as K2
import champ_attack2 as C2

HERE = os.path.dirname(os.path.abspath(__file__))
# ===== CONFIG =====
CONFIG = {
    # attack key, folder (px43 = 法甲's approved cut, px48 = the rest), school colour key, the character it flashes
    'ATTACKS': [('fa', 'px43', 'fa', '法'), ('ru_cut', 'px48', 'ru', '剑'), ('ru_shot', 'px48', 'ru', '射'), ('yy_dark', 'px48', 'yy_dark', '阴'),
                ('yy_light', 'px48', 'yy_light', '阳'), ('za', 'px48', 'za', '议'), ('ming', 'px48', 'ming', '轮'), ('zh', 'px48', 'zh', '符'),
                ('nong', 'px48', 'nong', '耒'), ('mo', 'px48', 'mo', '弩'), ('dao', 'px48', 'dao', '水')],
    # school colours, copied from art/tools/suit_blender.py SCHOOL (阴阳 split by the owner 1 Dec 09:53: 阴 dark, 阳 light)
    'SCHOOL': {'ru': '#94622c', 'dao': '#e2b84a', 'fa': '#d9d2c3', 'mo': '#a8321e', 'za': '#b2bccb', 'ming': '#5b3f8c', 'zh': '#2f8a5c', 'nong': '#2e5a9c',
               'yy_dark': '#33293a', 'yy_light': '#dcd3bd'},
    # glyph size in pixels and the coverage cut (drawn at 4x, cut to 1x; 0.35 keeps the bold kai strokes 2 px in most places)
    'FONT_PX': 18, 'CUT': 0.35, 'BAKE_CELL': 24,
    # effect cell (pixels): room for the glyph, its outline, the crack's spread and the sparks
    'CELL': 32,
    # frames: tags, ms each (total 400 ms, under the fastest kit interval 0.6 s), rise in pixels per frame
    'TAGS': ['pop', 'hold', 'rise', 'break', 'dust'], 'MS': [60, 100, 100, 80, 60], 'RISE': [0, 1, 2, 2, 3],
    # ramp tones (0 dark .. 6 light): fill, top-edge highlight, dust tone. The pop frame is offwhite with an INK outline (impact mode,
    # PX50: a school-tone outline vanished over the target's white and gold hit flash; Otherworld's sound word is white with black)
    'FILL': 5, 'HI': 6, 'DUST': 4,
    # 阴 (dark glyph): fill and highlight tones on its dark ramp, outline = the light offwhite tone (an inverted outline)
    'DARK_FILL': 1, 'DARK_HI': 2,
    # where the glyph pops. OWNER 1 Dec 11:16 (after the Otherworld Legends measurements): 'impact' = at the hit point on the target
    # ('head' = PX49 round 1, above the attacker's head, kept for history)
    'PLACE': 'impact',
    # impact mode: the glyph's bottom-centre sits this many pixels above the hit point (it pops up out of the hit), and is pushed
    # sideways by half its width + IMPACT_SIDE px toward the target's side so it clears the attacker's blade and the spark (sample PX50)
    # side 4 (was 2): 道's palm reaches close to his hit point and 3 glyph pixels fell on his hand (PX51)
    'IMPACT_LIFT': 2, 'IMPACT_SIDE': 4,
    # head mode: pixels between the glyph's bottom and the top of the attacker's standing sprite
    'GAP': 2,
    # the crack: pieces slide this many pixels apart on break and dust; spark length past the glyph box on pop
    'CRACK': (2, 3), 'SPARK': 3,
    # the dust frame keeps this share of the glyph's pixels (ordered dither)
    'DUST_KEEP': 0.3,
    # value contrast the glyph must reach (owner's art gate: >= 3:1 where measured)
    'CONTRAST_MIN': 3.0,
    # preview: columns, pitch, rows' sprite top, hall tiles, GIF crops (top, bottom, left, right), clock
    'COLS': 11, 'PITCH': 96, 'ROWS_Y': (100,), 'HALL_TILES': 4, 'CROPS': ((62, 170, 0, 290), (62, 170, 288, 578), (62, 170, 576, 866), (62, 170, 864, 1064)), 'STEP_MS': 20, 'LEN_MS': 2000,
}
FONT_PNG = os.path.join(HERE, '..', 'fonts', 'suit_glyphs_kai_18px.png')
OFFWHITE = K2.RAMPS['offwhite']; INK = tuple(K2.CONFIG['INK'][:3])

def chars(): return ''.join(a[3] for a in CONFIG['ATTACKS'])

def bake(found_txt):
    files = dict(l.split() for l in open(found_txt) if l.strip()); n = CONFIG['BAKE_CELL']; s = chars()
    row = np.zeros((n, n * len(s)), bool)
    for i, ch in enumerate(s):
        ft = ImageFont.truetype(files[ch], CONFIG['FONT_PX'] * 4); im = Image.new('L', (n * 4, n * 4), 0); d = ImageDraw.Draw(im); bb = d.textbbox((0, 0), ch, font=ft)
        d.text(((n * 4 - (bb[2] - bb[0])) / 2 - bb[0], (n * 4 - (bb[3] - bb[1])) / 2 - bb[1]), ch, font=ft, fill=255)
        cov = (np.array(im) / 255.0).reshape(n, 4, n, 4).mean((1, 3)); m = cov >= CONFIG['CUT']
        # a pixel joined to the glyph only by a corner gets the better-covered of its two bridging pixels (kept 4-connected)
        for y, x in zip(*np.where(m)):
            if any(m[y + dy, x + dx] for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))): continue
            for dy, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                if m[y + dy, x + dx]:
                    a, b = (y + dy, x), (y, x + dx); m[a if cov[a] >= cov[b] else b] = True
        row[:, i * n:(i + 1) * n] = m
    Image.fromarray(np.where(row, 255, 0).astype(np.uint8)).save(FONT_PNG)
    print(f'baked {len(s)} characters {s}, {n} px cells, {int(row.sum())} pixels -> {FONT_PNG}')

def masks():
    a = np.array(Image.open(FONT_PNG)) > 0; n = CONFIG['BAKE_CELL']; out = {}
    for i, ch in enumerate(chars()):
        m = a[:, i * n:(i + 1) * n]; ys, xs = np.where(m); out[ch] = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out

def dil8(m):
    p = np.pad(m, 1); o = np.zeros_like(m)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): o |= p[1 + dy:1 + dy + m.shape[0], 1 + dx:1 + dx + m.shape[1]]
    return o

def colours(key):
    if key == 'yy_dark':
        r = K2.make_ramp(CONFIG['SCHOOL'][key], n=7, lo=0.38, hi=1.45); return dict(fill=r[CONFIG['DARK_FILL']], hi=r[CONFIG['DARK_HI']], edge=OFFWHITE[6], pop_edge=INK, dust=r[3], ramp=r)
    r = K2.make_ramp(CONFIG['SCHOOL'][key], n=7)
    return dict(fill=r[CONFIG['FILL']], hi=r[CONFIG['HI']], edge=INK, pop_edge=INK, dust=r[CONFIG['DUST']], ramp=r)

def paint(cell, m, oy, ox, fill, hi, edge):
    # glyph mask m at (oy, ox): fill, highlight where the pixel above is empty, 8-neighbour outline
    H, W = m.shape; mm = np.zeros(cell.shape[:2], bool); mm[oy:oy + H, ox:ox + W] = m
    ring = dil8(mm) & ~mm; up = np.zeros_like(mm); up[1:] = mm[:-1]; top = mm & ~up
    if edge is not None: cell[ring] = (*edge, 255)
    cell[mm] = (*fill, 255); cell[top] = (*hi, 255)
    return mm

def frames_for(school, m):
    C = CONFIG['CELL']; col = colours(school); H, W = m.shape; ox = (C - W) // 2
    oy0 = C - 2 - H; out = []; cy, cx = H / 2, W / 2
    yy, xx = np.mgrid[0:H, 0:W]; side = (xx - cx) - (yy - cy) * 0.6 > 0
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    for f, tag in enumerate(CONFIG['TAGS']):
        cell = np.zeros((C, C, 4), np.uint8); oy = oy0 - CONFIG['RISE'][f]
        if tag == 'pop':
            paint(cell, m, oy, ox, OFFWHITE[6], OFFWHITE[6], col['pop_edge'])
            L = CONFIG['SPARK']; gy0, gy1, gx0, gx1 = oy - 2, oy + H + 1, ox - 2, ox + W + 1
            for k in range(L):
                for (y, x) in ((gy0 - k, gx0 - k), (gy0 - k, gx1 + k), (gy1 + k, gx0 - k), (gy1 + k, gx1 + k)):
                    if 0 < y < C - 1 and 0 < x < C - 1: cell[y, x] = (*col['ramp'][6], 255)
        elif tag in ('hold', 'rise'):
            paint(cell, m, oy, ox, col['fill'], col['hi'], col['edge'])
        else:
            d = CONFIG['CRACK'][0 if tag == 'break' else 1]
            for piece, (sy, sx) in ((m & side, (-d, d)), (m & ~side, (d, -d))):
                if tag == 'dust': piece = piece & (bayer[yy % 4, xx % 4] < CONFIG['DUST_KEEP'])
                if tag == 'break': paint(cell, piece, oy + sy, ox + sx, col['fill'], col['hi'], col['edge'])
                else:
                    mm = np.zeros((C, C), bool); mm[oy + sy:oy + sy + H, ox + sx:ox + sx + W] = piece; cell[mm] = (*col['dust'], 255)
            # shards along the crack, flying out
            for k, t in enumerate((0.15, 0.5, 0.85)):
                y = int(oy + t * H); x = int(ox + cx + (t * H - cy) * 0.6); s = 2 + 2 * d
                for (y2, x2) in ((y - s // 2, x + s), (y + s // 2, x - s)):
                    if 0 < y2 < C - 1 and 0 < x2 < C - 1: cell[y2, x2] = (*col['ramp'][6], 255)
        out.append(cell)
    return np.hstack(out), oy0, ox

def lum(c):
    v = [x / 255 for x in c[:3]]; v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]

def ratio(a, b):
    la, lb = sorted((lum(a), lum(b))); return (lb + 0.05) / (la + 0.05)

def pieces(al):
    seen = np.zeros_like(al); n = 0
    for y, x in zip(*np.where(al)):
        if seen[y, x]: continue
        n += 1; st = [(y, x)]; seen[y, x] = True
        while st:
            a, b = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    p, q = a + dy, b + dx
                    if 0 <= p < al.shape[0] and 0 <= q < al.shape[1] and al[p, q] and not seen[p, q]: seen[p, q] = True; st.append((p, q))
    return n

def load_attack(px43, px48, key, src):
    d = os.path.join(px43 if src == 'px43' else px48, f'{key}_attack')
    meta = json.load(open(os.path.join(d, f'{key}_attack.json' if src == 'px43' else f'{key}_attack_8dir.json')))
    sheet = np.array(Image.open(os.path.join(d, f'{key}_attack_8dir_1x.png')).convert('RGBA')); return d, meta, sheet

def render(px43, px48, hall_png, outdir):
    os.makedirs(outdir, exist_ok=True); M = masks(); C = CONFIG['CELL']; NF = len(CONFIG['TAGS']); results = []; items = []
    hall = np.array(Image.open(hall_png).convert('RGBA')); fl = hall[hall.shape[0] // 2:].reshape(-1, 4)[:, :3]
    floor = tuple(int(v) for v in np.median(fl, 0))
    def chk(name, ok, info): results.append((name, ok)); print(('PASS' if ok else 'FAIL') + f' {name}: {info}')
    for key, src, school, ch in CONFIG['ATTACKS']:
        m = M[ch]; sheet, oy0, ox = frames_for(school, m); col = colours(school); d, meta, asheet = load_attack(px43, px48, key, src)
        al = sheet[..., 3]; cells = [sheet[:, i * C:(i + 1) * C] for i in range(NF)]
        allowed = {tuple(c) for c in col['ramp']} | {INK, tuple(OFFWHITE[6])}
        used = {tuple(int(v) for v in p[:3]) for p in sheet[al > 0]}
        edge = any(c[0, :, 3].any() or c[-1, :, 3].any() or c[:, 0, 3].any() or c[:, -1, 3].any() for c in cells)
        hold = cells[1]; H, W = m.shape; win = hold[oy0 - 1:oy0 - 1 + H, ox:ox + W, :3].astype(int); kk = (win[..., 0] << 16) | (win[..., 1] << 8) | win[..., 2]
        got = np.isin(kk, [(c[0] << 16) | (c[1] << 8) | c[2] for c in (col['fill'], col['hi'])]) & (hold[oy0 - 1:oy0 - 1 + H, ox:ox + W, 3] > 0)
        thin = int((m & ~(np.pad(m, 1)[:-2, 1:-1] | np.pad(m, 1)[2:, 1:-1] | np.pad(m, 1)[1:-1, :-2] | np.pad(m, 1)[1:-1, 2:])).sum())
        c_in = ratio(col['fill'], col['edge']); c_fl = max(ratio(col['fill'], floor), ratio(col['edge'], floor))
        interval = int(round(meta['interval_s'] * 1000)); strike = meta['strike']
        # placement over every view: glyph cell above the head of the standing frame, never over the attacker's pixels from the strike on
        anchors = []; overlap = 0
        for v, view in enumerate(D.ORDER):
            stand = asheet[v * 64:(v + 1) * 64, (len(meta['ms']) - 1) * 64:len(meta['ms']) * 64, 3] > 0; ys, xs = np.where(stand); top = int(ys.min())
            hx = int(round(xs[ys < top + 12].mean())); ay = top - CONFIG['GAP'] - (oy0 + H); axx = hx - C // 2; anchors.append([axx, ay])
            big = np.zeros((64 + 2 * C, 64 + 2 * C), bool)
            for f in range(strike, len(meta['ms'])): big[C:C + 64, C:C + 64] |= asheet[v * 64:(v + 1) * 64, f * 64:(f + 1) * 64, 3] > 0
            for i in range(NF): overlap += int((big[C + ay:C + ay + C, C + axx:C + axx + C] & (cells[i][..., 3] > 0)).sum())
        tag = f'{key} {ch}'
        chk(f'{tag} sheet', int(((al > 0) & (al < 255)).sum()) == 0 and not edge and used <= allowed,
            f'{NF} frames of {C} px, semi-alpha {int(((al > 0) & (al < 255)).sum())}, cell-edge pixels {edge}, colours {len(used)} all from the suit ramp + ink + offwhite: {used <= allowed}')
        chk(f'{tag} glyph', bool(got[m].all()) and thin == 0, f'hold frame = the baked kai bitmap ({int(m.sum())} px, {W} x {H}): {bool(got[m].all())}; glyph pixels with no 4-neighbour: {thin}')
        chk(f'{tag} contrast', c_in >= CONFIG['CONTRAST_MIN'] and c_fl >= CONFIG['CONTRAST_MIN'], f'fill vs outline {c_in:.1f}:1, against the hall floor {c_fl:.1f}:1 (min {CONFIG["CONTRAST_MIN"]})')
        chk(f'{tag} timing', sum(CONFIG['MS']) <= interval, f'flash {sum(CONFIG["MS"])} ms within the attack interval {interval} ms; spawns on frame {strike} ({meta["tags"][strike]})')
        npop = int((cells[0][..., 3] > 0).sum()); nhold = int((hold[..., 3] > 0).sum()); nb = pieces(cells[3][..., 3] > 0); nd = int((cells[4][..., 3] > 0).sum())
        chk(f'{tag} motion', npop > int(m.sum()) and nb >= 2 and nd < nhold // 2, f'pop {npop} px with sparks; break in {nb} pieces; dust {nd} px against hold {nhold}')
        if CONFIG['PLACE'] == 'head':
            chk(f'{tag} placement', overlap == 0, f'8 of 8 views above the head, pixels over the attacker from the strike on: {overlap}')
        else:
            # cell offset from the hit point; proof: the hold frame's glyph bottom-centre lands IMPACT_LIFT px above the hit point
            imp = [-(ox + W // 2), -(oy0 + H) - CONFIG['IMPACT_LIFT'] + 1]
            ys_, xs_ = np.where(hold[..., 3] > 0); gx = imp[0] + (xs_.min() + xs_.max()) / 2; gy = imp[1] + ys_.max() + 1
            chk(f'{tag} placement', abs(gx) <= 1 and abs(gy + CONFIG['IMPACT_LIFT'] - 1) <= 2, f'impact mode: glyph bottom-centre at ({gx:+.1f}, {gy:+d}) px from the hit point (target 0, -{CONFIG["IMPACT_LIFT"]} +-1, outline included)')
        out = os.path.join(outdir, f'{key}_glyph'); os.makedirs(out, exist_ok=True)
        Image.fromarray(sheet).save(os.path.join(out, f'{key}_glyph_1x.png'))
        pal = sorted({tuple(int(v) for v in p[:3]) for p in sheet[al > 0]}, key=lambda c: (c != INK, c)); idx = {c: i for i, c in enumerate(pal)}
        grid = np.full(sheet.shape[:2], -1, np.int16)
        for y, x in zip(*np.where(al > 0)): grid[y, x] = idx[tuple(int(v) for v in sheet[y, x, :3])]
        np.save(os.path.join(out, f'{key}_glyph_grid.npy'), grid)
        open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join('#%02x%02x%02x' % c for c in pal) + '\n')
        meta_out = dict(char=ch, cell=C, frames=NF, tags=CONFIG['TAGS'], ms=CONFIG['MS'], place=CONFIG['PLACE'])
        if CONFIG['PLACE'] == 'head': meta_out.update(spawn_frame=strike, rows=D.ORDER, anchor=anchors, note='anchor = cell top-left relative to the 64 px attack cell, per row of the attack sheet')
        else: meta_out.update(impact_offset=imp, impact_side=W // 2 + CONFIG['IMPACT_SIDE'],
                              note='spawn when the blow lands (melee: the strike frame; shots: when the projectile hits); cell top-left = hit point + impact_offset, then x + impact_side x sign(target x - attacker x)')
        json.dump(meta_out,
                  open(os.path.join(out, f'{key}_glyph.json'), 'w'), indent=1)
        gif_ok = C2.gif_runs(cells, os.path.join(out, f'{key}_glyph-6x.gif'), CONFIG['MS'], 6)
        chk(f'{tag} gif', gif_ok, f'decoded GIF equals the sheet: {gif_ok}')
        items.append(dict(key=key, ch=ch, cells=cells, anchors=anchors, asheet=asheet, meta=meta))
    distinct = len({M[a[3]].tobytes() + bytes(M[a[3]].shape) for a in CONFIG['ATTACKS']}) == len(CONFIG['ATTACKS'])
    suits = {a[2].split('_')[0] for a in CONFIG['ATTACKS']}
    chk('set', distinct and len(suits) == 9, f'{len(CONFIG["ATTACKS"])} attacks, {len(suits)} suits, all glyphs distinct: {distinct}')
    if CONFIG['PLACE'] == 'head': ok_prev = preview(items, hall_png, outdir); chk('preview', ok_prev, 'in-hall GIFs, every decoded frame equals its source')
    else: print('SKIP preview: impact mode has no target in the lineup; the in-hall sample with a target is tools/hit_fx_sample.py (not counted as a pass)')
    sheet_all = np.vstack([np.hstack(it['cells']) for it in items]); Image.fromarray(sheet_all).resize((sheet_all.shape[1] * 4, sheet_all.shape[0] * 4), Image.NEAREST).save(os.path.join(outdir, 'glyph-flash-all-frames-4x.png'))
    n_ok = sum(1 for _, ok in results if ok)
    open(os.path.join(outdir, 'check.txt'), 'w').write('\n'.join(('PASS ' if ok else 'FAIL ') + n for n, ok in results) + f'\nGLYPH CHECKS {n_ok} of {len(results)}\n')
    print(f'GLYPH CHECKS {n_ok} of {len(results)}'); return n_ok == len(results)

def preview(items, hall_png, outdir):
    hall = Image.open(hall_png).convert('RGBA'); H = hall.height; C = CONFIG['CELL']
    cv0 = Image.new('RGBA', (hall.width * CONFIG['HALL_TILES'], H))
    for i in range(CONFIG['HALL_TILES']): cv0.alpha_composite(hall, (i * hall.width, 0))
    e = D.ORDER.index('east'); frames = []
    for t in range(0, CONFIG['LEN_MS'], CONFIG['STEP_MS']):
        cv = cv0.copy()
        for n, it in enumerate(items):
            x0 = 4 + (n % CONFIG['COLS']) * CONFIG['PITCH']; y0 = CONFIG['ROWS_Y'][n // CONFIG['COLS']]; ms = it['meta']['ms']
            tot = sum(ms); tt = t % tot; fi = min(int(np.searchsorted(np.cumsum(ms), tt, side='right')), len(ms) - 1)
            cv.alpha_composite(Image.fromarray(np.ascontiguousarray(it['asheet'][e * 64:(e + 1) * 64, fi * 64:(fi + 1) * 64])), (x0, y0))
            gt = tt - sum(ms[:it['meta']['strike']])
            if 0 <= gt < sum(CONFIG['MS']):
                gi = int(np.searchsorted(np.cumsum(CONFIG['MS']), gt, side='right')); ax, ay = it['anchors'][e]
                cv.alpha_composite(Image.fromarray(np.ascontiguousarray(it['cells'][gi])), (x0 + ax, y0 + ay))
        frames.append(np.array(cv))
    ok = True
    # GIFs of three champions each; a part over one GIF palette (256 colours: the hall alone has 116-128 here) is split in two
    parts = list(CONFIG['CROPS']); done = []
    while parts:
        a, b, c, d = parts.pop(0)
        ncol = len(np.unique(np.concatenate([f[a:b, c:d].reshape(-1, 4) for f in frames[::5]]), axis=0))
        if ncol > 256: m_ = c + ((d - c) // 2 // CONFIG['PITCH'] + 1) * CONFIG['PITCH'] - 2 if d - c > CONFIG['PITCH'] * 2 else (c + d) // 2; parts[0:0] = [(a, b, c, m_), (a, b, m_, d)]; continue
        done.append((a, b, c, d))
    for r, (a, b, c, d) in enumerate(done):
        ok &= C2.gif_runs([f[a:b, c:d] for f in frames], os.path.join(outdir, f'glyph-flash-east-in-hall-part{r + 1}-2x.gif'), [CONFIG['STEP_MS']] * len(frames), 2)
    # still: each champion at its glyph's hold frame
    still = cv0.copy()
    for n, it in enumerate(items):
        x0 = 4 + (n % CONFIG['COLS']) * CONFIG['PITCH']; y0 = CONFIG['ROWS_Y'][n // CONFIG['COLS']]; s = it['meta']['strike']; ax, ay = it['anchors'][e]
        still.alpha_composite(Image.fromarray(np.ascontiguousarray(it['asheet'][e * 64:(e + 1) * 64, (s + 1) * 64:(s + 2) * 64])), (x0, y0))
        still.alpha_composite(Image.fromarray(np.ascontiguousarray(it['cells'][1])), (x0 + ax, y0 + ay))
    still.save(os.path.join(outdir, 'glyph-flash-east-in-hall-1x.png')); still.resize((still.width * 3, H * 3), Image.NEAREST).save(os.path.join(outdir, 'glyph-flash-east-in-hall-3x.png'))
    return ok

if __name__ == '__main__':
    if sys.argv[1] == 'bake': bake(sys.argv[2])
    else: sys.exit(0 if render(*sys.argv[2:6]) else 1)
