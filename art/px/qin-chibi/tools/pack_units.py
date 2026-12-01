# Pack the enemies' and neutrals' sheets into palette-indexed game pages (game batch GB6, docs/GAME-BATCH-PLAN.md): the five guard types, the
# Tiger Demon, the crab, the deer (Wanderer) and the twelve gold men.
# Every frame is trimmed to its own opaque pixels and shelf-packed into pages of at most 1024 x 1024 (owner rule 37). A page stores colour
# indexes (8-bit grey PNG, 0 = transparent) into one shared palette, so a page costs one byte per texel on the GPU (R8) instead of four. The
# pixels drawn are the sheets' own pixels, unchanged (check below).
# Writes assets/px/units/page_<group>_<n>.png and units.json: palette, pages, per key the cells [page, x, y, w, h, ox, oy] (ox, oy = offset of the
# trimmed rect's bottom-left from the feet anchor, px, y up) and the animations (first cell, frames, frame ms, strike frame, tell s).
# Cell index of a key = anim.first + direction * frames + frame; directions S, SE, E, NE, N, NW, W, SW.
# Checks (PASS/FAIL, exit 1 on any FAIL): every cell rebuilt from its page and the palette equals its source cell's opaque pixels exactly; every
# page within 1024 x 1024; palette within 255 colours; 0 semi-alpha in the sources.
# Run: python3 -I tools/pack_units.py OUT_ROOT REPO_ROOT   (OUT_ROOT = art/px/qin-chibi/out)
import json, os, sys
import numpy as np
from PIL import Image

MEN = ['bell', 'drum', 'chime', 'axe', 'ding', 'lamp', 'sword', 'jie', 'mirror', 'ji', 'sheng', 'chain']


def gold(n):
    # The bell bearer (approved PX27) keeps his first files; the other eleven are PX34 (awake), PX35 (asleep), PX36 (move with swinging loads), PX41 (attacks).
    if n == 'bell':
        return {'cell': 224, 'still': 'px27/goldman_awake_8dir_1x.png', 'asleep': 'px27/goldman_asleep_8dir_1x.png', 'move': 'px36/gold/gold_move_8dir_1x.png',
                'moveMs': 133, 'attacks': [('slam', 'px41/gold_bell_slam/gold_bell_slam'), ('sweep', 'px41/gold_bell_sweep/gold_bell_sweep')]}
    return {'cell': 224, 'still': f'px34/gold_{n}_8dir_1x.png', 'asleep': f'px35/gold_{n}_asleep_8dir_1x.png', 'move': f'px36/gold_{n}/gold_{n}_move_8dir_1x.png',
            'moveMs': 133, 'attacks': [('slam', f'px41/gold_{n}_slam/gold_{n}_slam'), ('sweep', f'px41/gold_{n}_sweep/gold_{n}_sweep')]}


CONFIG = {
    # key -> sources. still/asleep = 8 directions in one row; move and attacks = rows are directions, columns frames. moveMs = the preview's ms per
    # move frame (check.txt of each loop). Guard keys are the game's types (wz = 伍长, art 'wu').
    'UNITS': dict({
        'zu': {'cell': 96, 'still': 'px26/guard_zu_8dir_1x.png', 'move': 'px26/guard_zu_move_8dir_6f_1x.png', 'moveMs': 66, 'attacks': [('thrust', 'px37/zu_thrust/zu_thrust')]},
        'nu': {'cell': 96, 'still': 'px31/guard_nu_8dir_1x.png', 'move': 'px32/nu/nu_move_8dir_1x.png', 'moveMs': 66, 'attacks': [('volley', 'px37/nu_volley/nu_volley')]},
        'dun': {'cell': 96, 'still': 'px31/guard_dun_8dir_1x.png', 'move': 'px32/dun/dun_move_8dir_1x.png', 'moveMs': 66, 'attacks': [('shove', 'px41/dun_shove/dun_shove')]},
        'che': {'cell': 96, 'still': 'px31/guard_che_8dir_1x.png', 'move': 'px32/che/che_move_8dir_1x.png', 'moveMs': 66, 'attacks': [('charge', 'px37/che_charge/che_charge')]},
        'wz': {'cell': 96, 'still': 'px31/guard_wu_8dir_1x.png', 'move': 'px32/wu/wu_move_8dir_1x.png', 'moveMs': 66, 'attacks': [('cut', 'px37/wu_cut/wu_cut')]},
        'tiger': {'cell': 128, 'still': 'px25/tiger_awake_8dir_1x.png', 'asleep': 'px25/tiger_asleep_8dir_1x.png', 'move': 'px25/tiger_walk_8dir_12f_1x.png', 'moveMs': 121,
                  'attacks': [('claw', 'px39/tiger_claw/tiger_claw'), ('pounce', 'px39/tiger_pounce/tiger_pounce'), ('roar', 'px39/tiger_roar/tiger_roar')]},
        'crab': {'cell': 96, 'still': 'px28/crab_8dir_1x.png', 'move': 'px32/crab/crab_move_8dir_1x.png', 'moveMs': 60, 'attacks': []},
        'wanderer': {'cell': 96, 'still': 'px30/wanderer_8dir_1x.png', 'move': 'px32/deer/deer_move_8dir_1x.png', 'moveMs': 92, 'attacks': []},
        # GB10: the hunt machines rendered from their approved 3D rigs (tools/unit_render.mjs + unit_sheets.py, out/px61; NOT approved); the cubs use them
        'stalker': {'cell': 116, 'still': 'px61/stalker/stalker_still_8dir_1x.png', 'move': 'px61/stalker/stalker_move_8dir_1x.png', 'moveMs': 128, 'attacks': [('attack', 'px61/stalker/stalker_attack')]},
        'howler': {'cell': 118, 'still': 'px61/howler/howler_still_8dir_1x.png', 'move': 'px61/howler/howler_move_8dir_1x.png', 'moveMs': 128, 'attacks': [('attack', 'px61/howler/howler_attack')]},
    }, **{'gold_' + n: gold(n) for n in MEN}),
    # page groups: keys drawn together share pages (one draw per page); the twelve men's asleep cells share their own pages (twelve statues, few draws)
    'GROUPS': [('guards', ['zu', 'nu', 'dun', 'che', 'wz']), ('beasts', ['tiger', 'crab', 'wanderer']), ('minions', ['stalker', 'howler'])] + [('gold_' + n, ['gold_' + n]) for n in MEN],
    # largest page side, px (owner rule 37)
    'MAX': 1024,
    # gap between packed rects, px (nearest filtering: 1 keeps neighbours from bleeding)
    'GAP': 1,
}
DIRS = 8


def load(out_root, rel):
    a = np.array(Image.open(os.path.join(out_root, rel)).convert('RGBA'))
    return a


def cells_of(U, out_root):
    # list of (anim, dir, frame, rgba cell) in key order: still, move, attacks..., asleep
    c = U['cell']; out = []; anims = []
    st = load(out_root, U['still'])
    anims.append(('still', 1, [250], None, None))
    for d in range(DIRS): out.append(('still', d, 0, st[0:c, d * c:(d + 1) * c]))
    mv = load(out_root, U['move']); n = mv.shape[1] // c
    anims.append(('move', n, [U['moveMs']] * n, None, None))
    for d in range(DIRS):
        for f in range(n): out.append(('move', d, f, mv[d * c:(d + 1) * c, f * c:(f + 1) * c]))
    for name, stem in U['attacks']:
        a = load(out_root, stem + '_8dir_1x.png'); j = json.load(open(os.path.join(out_root, stem + '.json')))
        n = a.shape[1] // c; assert n == len(j['ms']), stem
        anims.append(('atk_' + name, n, j['ms'], j['strike'], j['tell_s']))
        for d in range(DIRS):
            for f in range(n): out.append(('atk_' + name, d, f, a[d * c:(d + 1) * c, f * c:(f + 1) * c]))
    if 'asleep' in U:
        s = load(out_root, U['asleep'])
        anims.append(('asleep', 1, [250], None, None))
        for d in range(DIRS): out.append(('asleep', d, 0, s[0:c, d * c:(d + 1) * c]))
    return anims, out


def main(out_root, repo):
    C = CONFIG; res = []; dst = os.path.join(repo, 'assets', 'px', 'units'); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(dst):
        if f.startswith('page_') and f.endswith('.png'): os.remove(os.path.join(dst, f))
    pal = {}; data = {}; semi = 0
    for key, U in C['UNITS'].items():
        anims, cells = cells_of(U, out_root); data[key] = (anims, cells)
        for _, _, _, s in cells:
            semi += int(((s[..., 3] > 0) & (s[..., 3] < 255)).sum())
            op = s[..., 3] >= 128
            for col in map(tuple, s[op][:, :3].tolist()):
                if col not in pal: pal[col] = len(pal) + 1
    res.append(('palette within 255 colours', len(pal) <= 255, f'{len(pal)} colours'))
    res.append(('0 semi-alpha in the sources', semi == 0, f'{semi} px'))
    lut = np.zeros((256, 256, 256), np.uint8) if len(pal) <= 255 else None
    for col, i in pal.items(): lut[col] = i
    meta = {'palette': ['#%02x%02x%02x' % c for c, _ in sorted(pal.items(), key=lambda t: t[1])], 'pages': [], 'units': {}}
    M = C['MAX']; G = C['GAP']; checks = []
    for gname, keys in C['GROUPS']:
        # every cell of the group: trim, then sort by height for shelf packing; asleep cells of the gold men go to the shared group
        items = []
        for key in keys:
            anims, cells = data[key]; c = C['UNITS'][key]['cell']
            # feet row per direction: the lowest opaque row over the still and move cells (attacks keep it so a lunge never jumps)
            foot = []
            for d in range(DIRS):
                fy = -1
                for an, dd, _, s in cells:
                    if dd != d or an not in ('still', 'move'): continue
                    ys = np.nonzero((s[..., 3] >= 128).any(axis=1))[0]
                    if len(ys): fy = max(fy, int(ys.max()))
                foot.append(fy)
            for i, (an, d, f, s) in enumerate(cells):
                op = s[..., 3] >= 128
                if not op.any(): items.append((key, i, an, None, 0, 0, 0, 0, c, foot[d])); continue
                ys, xs = np.nonzero(op); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
                items.append((key, i, an, s[y0:y1 + 1, x0:x1 + 1], int(x0), int(y0), int(x1 - x0 + 1), int(y1 - y0 + 1), c, foot[d]))
        asleep = [t for t in items if t[2] == 'asleep' and t[0].startswith('gold_')]
        rest = [t for t in items if not (t[2] == 'asleep' and t[0].startswith('gold_'))]
        for sub, lst in ((gname, rest), ('gold_asleep', asleep)):
            if not lst: continue
            pack(sub, lst, meta, dst, lut, M, G, checks)
    # the shared asleep group is packed once per man above; merge: pack all gold asleep together instead
    for key, (anims, cells) in data.items():
        U = meta['units'].setdefault(key, {'cells': [None] * len(cells), 'anims': {}})
        first = 0
        for an, n, ms, strike, tell in anims:
            U['anims'][an] = {'first': first, 'n': n, 'ms': ms}
            if strike is not None: U['anims'][an]['strike'] = strike; U['anims'][an]['tell'] = tell
            first += n * DIRS
        U['cell'] = C['UNITS'][key]['cell']
    for key, i, page, x, y, w, h, ox, oy in checks:
        meta['units'][key]['cells'][i] = [page, x, y, w, h, ox, oy]
    missing = sum(1 for k in meta['units'] for c in meta['units'][k]['cells'] if c is None)
    res.append(('every cell has a place', missing == 0, f'{missing} missing'))
    for p in meta['pages']:
        im = Image.open(os.path.join(dst, p['file'])); res.append((f"{p['file']} within {M} px", im.size[0] <= M and im.size[1] <= M, f'{im.size[0]} x {im.size[1]}'))
    # rebuild every cell from its page and the palette; compare with the source's opaque pixels
    P = np.array([[0, 0, 0]] + [list(c) for c, _ in sorted(pal.items(), key=lambda t: t[1])], np.uint8)
    pages = [np.array(Image.open(os.path.join(dst, p['file']))) for p in meta['pages']]
    bad = 0; tot = 0
    for key, (anims, cells) in data.items():
        for i, (an, d, f, s) in enumerate(cells):
            pg, x, y, w, h, ox, oy = meta['units'][key]['cells'][i]; tot += 1
            op = s[..., 3] >= 128
            if w == 0: bad += int(op.any()); continue
            idx = pages[pg][y:y + h, x:x + w]
            ys, xs = np.nonzero(op); x0, y0 = xs.min(), ys.min()
            want = op[y0:y0 + h, x0:x0 + w]
            ok = ((idx > 0) == want).all() and (P[idx[want]] == s[y0:y0 + h, x0:x0 + w][want][:, :3]).all() and op.sum() == want.sum()
            bad += 0 if ok else 1
    res.append(('every cell rebuilt from page + palette equals its source', bad == 0, f'{tot - bad} of {tot}'))
    tex = sum(Image.open(os.path.join(dst, p['file'])).size[0] * Image.open(os.path.join(dst, p['file'])).size[1] for p in meta['pages'])
    meta['note'] = 'packed by art/px/qin-chibi/tools/pack_units.py; cell = [page, x, y, w, h, ox, oy] (x, y = top-left in the page, y down; ox, oy = bottom-left of the rect from the feet anchor, px, y up)'
    json.dump(meta, open(os.path.join(dst, 'units.json'), 'w'), separators=(',', ':'))
    print(f'pages {len(meta["pages"])}, texels {tex} ({tex / 1048576:.2f} MB as R8)')
    n = 0
    for name, ok, info in res:
        print(('PASS ' if ok else 'FAIL ') + name + ': ' + info); n += ok
    print(f'UNIT PACK CHECKS {n} of {len(res)}')
    return 0 if n == len(res) else 1


GOLD_ASLEEP = []


def pack(gname, lst, meta, dst, lut, M, G, checks):
    # shelf packing by height; the gold men's asleep cells are gathered across all men and packed at the end of the twelfth group
    if gname == 'gold_asleep':
        GOLD_ASLEEP.extend(lst)
        if len(GOLD_ASLEEP) < 12 * DIRS: return
        lst = GOLD_ASLEEP
    lst = sorted(lst, key=lambda t: -t[7])
    pages = []; cur = None
    def new():
        p = {'img': np.zeros((M, M), np.uint8), 'x': 0, 'y': 0, 'sh': 0, 'w': 0, 'h': 0}; pages.append(p); return p
    cur = new()
    for t in lst:
        key, i, an, s, x0, y0, w, h, cell, foot = t
        if s is None: checks.append((key, i, -1, 0, 0, 0, 0, 0, 0)); continue
        if cur['x'] + w > M: cur['x'] = 0; cur['y'] += cur['sh'] + G; cur['sh'] = 0
        if cur['y'] + h > M: cur = new()
        p = cur; px, py = p['x'], p['y']
        op = s[..., 3] >= 128; rgb = s[..., :3]
        blk = np.where(op, lut[rgb[..., 0], rgb[..., 1], rgb[..., 2]], 0).astype(np.uint8)
        p['img'][py:py + h, px:px + w] = blk
        p['x'] += w + G; p['sh'] = max(p['sh'], h); p['w'] = max(p['w'], px + w); p['h'] = max(p['h'], py + h)
        ox = x0 - cell // 2; oy = foot - (y0 + h - 1)
        checks.append((key, i, ('PENDING', id(p)), px, py, w, h, ox, oy))
    for p in pages:
        k = len(meta['pages']); W = 1 << max(0, int(p['w'] - 1).bit_length()); H = 1 << max(0, int(p['h'] - 1).bit_length())
        fn = f'page_{gname}_{k}.png'
        Image.fromarray(p['img'][:H, :W], 'L').save(os.path.join(dst, fn), optimize=True)
        meta['pages'].append({'file': fn, 'w': W, 'h': H, 'group': gname})
        for j, c in enumerate(checks):
            if c[2] == ('PENDING', id(p)): checks[j] = (c[0], c[1], k) + c[3:]


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
