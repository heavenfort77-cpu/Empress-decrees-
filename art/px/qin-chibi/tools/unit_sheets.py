# Hunt machines to pixel sheets, step 2 (GB10): each 4x frame of tools/unit_render.mjs through prop_px.convert (4 x 4 block mode, ink outline),
# laid into square cells (the feet centre at column cell // 2), as still / move / attack sheets in the PX25-PX41 format for tools/pack_units.py.
# The attack clip's frame times are its own (1.02 s over 6 frames); the strike frame (3) and the tell are GUESSES from the clip's shape.
# Checks (PASS/FAIL, exit 1 on any FAIL): every frame inside its cell, 0 semi-alpha, per direction the feet within 2 px of one row in every move frame.
# Run: python3 -I tools/unit_sheets.py RENDER_DIR OUT
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prop_px

CONFIG = {'STRIKE': 3, 'ATTACK_MS': 170}


def main(rdir, out):
    res = []
    for uid in sorted(os.listdir(rdir)):
        fj = os.path.join(rdir, uid, 'frame.json')
        if not os.path.exists(fj): continue
        F = json.load(open(fj)); w, h = F['W'] // 4, F['H'] // 4; cell = max(w, h); padx = (cell - w) // 2; pady = cell - h
        def cellimg(clip, d, f):
            img = prop_px.convert(os.path.join(rdir, uid, f'{clip}_{d}_{f}_4x.png')); c = np.zeros((cell, cell, 4), np.uint8); c[pady:pady + h, padx:padx + w] = img; return c
        n = dict(F['clips']); o = os.path.join(out, uid); os.makedirs(o, exist_ok=True); foot = {}
        still = np.concatenate([cellimg('idle', d, 0) for d in range(8)], 1); Image.fromarray(still).save(os.path.join(o, f'{uid}_still_8dir_1x.png'))
        for clip in ('move', 'attack'):
            rows = [np.concatenate([cellimg(clip, d, f) for f in range(n[clip])], 1) for d in range(8)]
            sh = np.concatenate(rows, 0); Image.fromarray(sh).save(os.path.join(o, f'{uid}_{clip}_8dir_1x.png'))
            for r in range(8):
                for f in range(n[clip]):
                    a = sh[r * cell:(r + 1) * cell, f * cell:(f + 1) * cell, 3] > 0; ys = np.nonzero(a.any(1))[0]
                    if len(ys) and clip == 'move': foot.setdefault(r, []).append(int(ys.max()))
                    xs = np.nonzero(a.any(0))[0]
                    if len(xs) and (xs.min() == 0 or xs.max() == cell - 1 or ys.min() == 0): res.append((f'{uid} {clip} dir {r} frame {f} inside its cell', False, ''))
            semi = int(((sh[..., 3] > 0) & (sh[..., 3] < 255)).sum()); res.append((f'{uid} {clip}: 0 semi-alpha', semi == 0, f'{semi}'))
        ms = [CONFIG['ATTACK_MS']] * n['attack']
        json.dump({'frame': cell, 'ground': cell - 1, 'ms': ms, 'strike': CONFIG['STRIKE'], 'tell_s': sum(ms[:CONFIG['STRIKE']]) / 1000,
                   'note': 'rendered from the approved 3D rig (apex/' + uid + '.glb) attack clip; strike frame and tell are GUESSES'}, open(os.path.join(o, f'{uid}_attack.json'), 'w'))
        spread = max(max(v) - min(v) for v in foot.values())
        res.append((f'{uid}: per direction the feet within 2 px of one row over the move frames (widest {spread} px; the attack may leave the ground)', spread <= 2, ''))
        prev = Image.fromarray(np.concatenate([still, np.zeros((0, still.shape[1], 4), np.uint8)], 0)); prev.resize((prev.size[0] * 3, prev.size[1] * 3), Image.NEAREST).save(os.path.join(o, f'{uid}-still-8dir-3x.png'))
    n_ok = sum(1 for r in res if r[1]); fails = [r for r in res if not r[1]]
    for r in fails: print('FAIL', r[0], r[2])
    print(f'UNIT SHEET CHECKS {n_ok} of {len(res)}'); open(os.path.join(out, 'check.txt'), 'w').write(f'UNIT SHEET CHECKS {n_ok} of {len(res)}\n')
    return not fails


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
