# Pack the palace prop sprites (tools/prop_px.py, out/px59) into one palette-indexed page for the game (GB8 props), in the table format of
# pack_units.py: assets/px/props/props.json (palette, pages, per sprite id one cell [page, x, y, w, h, ox, oy]; ox, oy = the rect's bottom-left
# from the feet anchor, px, y up) and page_props_<n>.png (8-bit grey, 0 = transparent).
# Checks (PASS/FAIL, exit 1 on any FAIL): every sprite rebuilt from its page and the palette equals its source; pages within 1024 px; palette
# within 255 colours.
# Run: python3 -I tools/pack_props.py SPRITE_DIR REPO_ROOT
import glob, json, os, sys
import numpy as np
from PIL import Image

CONFIG = {'MAX': 1024, 'GAP': 1}


def main(src, repo):
    dst = os.path.join(repo, 'assets', 'px', 'props'); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(dst):
        if f.startswith('page_'): os.remove(os.path.join(dst, f))
    items = []; pal = {}
    for js in sorted(glob.glob(os.path.join(src, '*.json'))):
        j = json.load(open(js)); a = np.array(Image.open(os.path.join(src, j['id'] + '_1x.png')).convert('RGBA'))
        for c in map(tuple, a[a[..., 3] >= 128][:, :3].tolist()):
            if c not in pal: pal[c] = len(pal) + 1
        items.append((j, a))
    lut = {c: i for c, i in pal.items()}
    items.sort(key=lambda t: -t[1].shape[0])
    M, G = CONFIG['MAX'], CONFIG['GAP']; page = np.zeros((M, M), np.uint8); x = y = sh = 0; W = H = 0; meta = {'units': {}}
    for j, a in items:
        h, w = a.shape[:2]
        if x + w > M: x = 0; y += sh + G; sh = 0
        if y + h > M: raise SystemExit('FAIL props do not fit one page')
        op = a[..., 3] >= 128
        for yy in range(h):
            for xx in range(w):
                if op[yy, xx]: page[y + yy, x + xx] = lut[tuple(a[yy, xx, :3].tolist())]
        meta['units'][j['id']] = {'cells': [[0, x, y, w, h, -int(round(j['ax'])), -int(round(j['ay']))]], 'anims': {'still': {'first': 0, 'n': 1, 'ms': [250]}}, 'cell': max(w, h)}
        x += w + G; sh = max(sh, h); W = max(W, x); H = max(H, y + h)
    PW = 1 << int(W - 1).bit_length(); PH = 1 << int(H - 1).bit_length()
    Image.fromarray(page[:PH, :PW], 'L').save(os.path.join(dst, 'page_props_0.png'), optimize=True)
    meta['palette'] = ['#%02x%02x%02x' % c for c, _ in sorted(pal.items(), key=lambda t: t[1])]
    meta['pages'] = [{'file': 'page_props_0.png', 'w': PW, 'h': PH, 'group': 'props'}]
    meta['note'] = 'packed by art/px/qin-chibi/tools/pack_props.py from out/px59 (tools/prop_render.mjs + prop_px.py)'
    json.dump(meta, open(os.path.join(dst, 'props.json'), 'w'), separators=(',', ':'))
    P = np.array([[0, 0, 0]] + [list(c) for c, _ in sorted(pal.items(), key=lambda t: t[1])], np.uint8)
    back = np.array(Image.open(os.path.join(dst, 'page_props_0.png'))); bad = 0
    for j, a in items:
        _, x0, y0, w, h, _, _ = meta['units'][j['id']]['cells'][0]; idx = back[y0:y0 + h, x0:x0 + w]; op = a[..., 3] >= 128
        if not (((idx > 0) == op).all() and (P[idx[op]] == a[..., :3][op]).all()): bad += 1
    res = [('every sprite rebuilt from page + palette equals its source', bad == 0, f'{len(items) - bad} of {len(items)}'),
           ('page within 1024 px', PW <= M and PH <= M, f'{PW} x {PH}'), ('palette within 255 colours', len(pal) <= 255, f'{len(pal)}')]
    n = 0
    for nm, ok, info in res: print(('PASS ' if ok else 'FAIL ') + nm + ': ' + info); n += ok
    print(f'PROP PACK CHECKS {n} of {len(res)}')
    return n == len(res)


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
