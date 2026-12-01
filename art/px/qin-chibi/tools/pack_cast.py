# Pack each champion's approved and current sheets into one game atlas (game batch GB2, docs/GAME-BATCH-PLAN.md): idle 4 + run 8 (out/px52) and the
# basic attack sheets (out/px43 法甲, out/px48 the eight others; 儒 and 阴阳 have two), 64 px cells, 16 cells per atlas row (1024 px wide).
# Cell index in the atlas = direction * F + frame, F = 12 + 5 x attack variants; directions S, SE, E, NE, N, NW, W, SW.
# Writes assets/px/cast/<school>.png and <school>.json (frames, timings, attack variants with their frame times and strike frame, release points).
# Checks (PASS/FAIL, exit 1 on any FAIL): every packed cell equals its source cell byte for byte; atlas within 1024 x 1024; 0 semi-alpha.
# Run: python3 -I tools/pack_cast.py OUT_ROOT REPO_ROOT   (OUT_ROOT = art/px/qin-chibi/out)
import json, os, sys
import numpy as np
from PIL import Image

CONFIG = {
    # school id in the game -> art name and attack sheets (folder under OUT_ROOT, sheet stem)
    'CAST': {
        'ru': ('ru', [('px48/ru_cut_attack', 'ru_cut_attack_8dir'), ('px48/ru_shot_attack', 'ru_shot_attack_8dir')]),
        'dao': ('dao', [('px48/dao_attack', 'dao_attack_8dir')]),
        'fa': ('fa', [('px43/fa_attack', 'fa_attack_8dir')]),
        'mo': ('mo', [('px48/mo_attack', 'mo_attack_8dir')]),
        'yinyang': ('yy', [('px48/yy_dark_attack', 'yy_dark_attack_8dir'), ('px48/yy_light_attack', 'yy_light_attack_8dir')]),
        'za': ('za', [('px48/za_attack', 'za_attack_8dir')]),
        'ming': ('ming', [('px48/ming_attack', 'ming_attack_8dir')]),
        'zongheng': ('zh', [('px48/zh_attack', 'zh_attack_8dir')]),
        'nong': ('nong', [('px48/nong_attack', 'nong_attack_8dir')]),
        'kaymuse': ('kaymuse', []),
    },
    # cell size, px
    'CELL': 64,
    # atlas cells per row
    'ACOLS': 16,
    # largest atlas side, px (owner rule 37: textures 1024 max)
    'MAX': 1024,
}


def main(out_root, repo):
    C = CONFIG; cell = C['CELL']; res = []
    dst = os.path.join(repo, 'assets', 'px', 'cast'); os.makedirs(dst, exist_ok=True)
    for sid, (art, atks) in C['CAST'].items():
        mv = np.array(Image.open(os.path.join(out_root, 'px52', f'{art}_8dir_idle4_run8_1x.png')).convert('RGBA'))
        mj = json.load(open(os.path.join(out_root, 'px52', f'{art}_8dir_idle4_run8.json')))
        sheets = []
        for folder, stem in atks:
            a = np.array(Image.open(os.path.join(out_root, folder, stem + '_1x.png')).convert('RGBA'))
            jf = os.path.join(out_root, folder, stem + '.json')
            # 法甲's PX43 sheet keeps its JSON under the folder's name (fa_attack.json)
            if not os.path.exists(jf): jf = os.path.join(out_root, folder, folder.split('/')[-1] + '.json')
            sheets.append((stem, a, json.load(open(jf))))
        # hit 3 + death 6 after the attacks (cast_hurt8.py, out/px62; owner 1 Dec 18:04 "finish all conversion to pixel"; NOT approved)
        hurt = np.array(Image.open(os.path.join(out_root, 'px62', f'{art}_8dir_hit3_death6_1x.png')).convert('RGBA'))
        hj = json.load(open(os.path.join(out_root, 'px62', f'{art}_8dir_hit3_death6.json')))
        A0 = 12 + 5 * len(sheets); F = A0 + 9; n = 8 * F; rows = -(-n // C['ACOLS'])
        W, H = C['ACOLS'] * cell, rows * cell
        atlas = np.zeros((H, W, 4), np.uint8); src = []
        for d in range(8):
            for f in range(F):
                if f < 12: s = mv[d * cell:(d + 1) * cell, f * cell:(f + 1) * cell]
                elif f >= A0: s = hurt[d * cell:(d + 1) * cell, (f - A0) * cell:(f - A0 + 1) * cell]
                else:
                    k, j = divmod(f - 12, 5); s = sheets[k][1][d * cell:(d + 1) * cell, j * cell:(j + 1) * cell]
                i = d * F + f; r, c = divmod(i, C['ACOLS'])
                atlas[r * cell:(r + 1) * cell, c * cell:(c + 1) * cell] = s; src.append((i, s))
        Image.fromarray(atlas).save(os.path.join(dst, sid + '.png'))
        back = np.array(Image.open(os.path.join(dst, sid + '.png')).convert('RGBA'))
        same = all((back[(i // C['ACOLS']) * cell:(i // C['ACOLS'] + 1) * cell, (i % C['ACOLS']) * cell:(i % C['ACOLS'] + 1) * cell] == s).all() for i, s in src)
        semi = int(((back[..., 3] > 0) & (back[..., 3] < 255)).sum())
        meta = {'school': sid, 'art': art, 'cell': cell, 'cols': C['ACOLS'], 'rows': rows, 'perDir': F, 'idle': [0, 4], 'run': [4, 8], 'idleMs': mj['idle_ms'], 'runMs': mj['run_ms'],
                'attacks': [{'name': stem, 'first': 12 + 5 * k, 'ms': j['ms'], 'strike': j['strike'], 'interval_s': j.get('interval_s'),
                             'release': [v.get('release') for v in j.get('views', [])] or None} for k, (stem, a, j) in enumerate(sheets)],
                'hit': [A0, 3], 'death': [A0 + 3, 6], 'hitMs': hj['hit_ms'], 'deathMs': hj['death_ms'],
                'note': 'cell index = direction * perDir + frame; directions S, SE, E, NE, N, NW, W, SW; packed by art/px/qin-chibi/tools/pack_cast.py from out/px52 and the attack sheets'}
        json.dump(meta, open(os.path.join(dst, sid + '.json'), 'w'), indent=1)
        ok = same and W <= C['MAX'] and H <= C['MAX'] and semi == 0
        res.append((ok, f'{sid}: {W} x {H} px, {n} cells ({F} per direction, {len(sheets)} attack sheets), cells equal the sources: {same}, semi-alpha {semi}'))
    for ok, line in res: print(('PASS ' if ok else 'FAIL ') + line)
    n_ok = sum(1 for ok, _ in res if ok); print(f'PACK CAST CHECKS {n_ok} of {len(res)}')
    sys.exit(0 if n_ok == len(res) else 1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
