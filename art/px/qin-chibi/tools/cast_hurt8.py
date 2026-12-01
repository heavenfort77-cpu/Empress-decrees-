# The nine champions and Kaymuse: hit flinch (3 frames) and death (6 frames), 8 directions (owner 1 Dec 18:04 "finish all conversion to pixel";
# round 1, NOT approved). Route = DG's PX54 (tools/dg_hurt8.py, painted pixels moved, nothing repainted), its functions reused unedited; the rows
# that move are found from each sprite's own ground row with cast_move8.py's offsets (head ends HEAD_UP rows above the ground, chest CHEST_UP,
# robe LEG_ROWS), as the cast's run was made. Source: each school's idle frame 0 per direction (out/px52).
# Out: OUT/<art>_8dir_hit3_death6_1x.png (+ .json), the same layout as PX54; checks per school (dg_hurt8.checks: ground row, inside the cell,
# 0 semi-alpha, own colours, no new loose pixels).
# Run: python3 -I tools/cast_hurt8.py OUT
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dg_hurt8 as H
import dg_move8 as D
import cast_move8 as CM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTS = ['ru', 'dao', 'fa', 'mo', 'yy', 'za', 'ming', 'zh', 'nong', 'kaymuse']


def one(art, out):
    src = np.array(Image.open(os.path.join(ROOT, 'out', 'px52', f'{art}_8dir_idle4_run8_1x.png')).convert('RGBA'))
    C = H.CONFIG; rows = []; bad = 0; lines = []
    for i, v in enumerate(D.ORDER):
        base = src[64 * i:64 * i + 64, 0:64].copy(); ground = int(np.where(base[..., 3].any(1))[0].max())
        f = D.DIRS[v]['f']; fx = f[0]
        d = {'f': f, 'head': ground - CM.CONFIG['HEAD_UP'], 'chest': ground - CM.CONFIG['CHEST_UP'], 'robe': ground - CM.CONFIG['LEG_ROWS']}
        hit = [H.shift_upper(base, d, h, c, fx if abs(fx) > 0.3 else 0) if (h or c) else base.copy() for h, c in C['HIT']]
        if abs(fx) <= 0.3:
            hit = []
            for h, c in C['HIT']:
                o = np.zeros_like(base); D.shift_rows(base, o, d['chest'] + 1, 63, 0, 0); D.shift_rows(base, o, d['head'] + 1, d['chest'], 0, min(1, c)); D.shift_rows(base, o, 0, d['head'], 0, min(1, h)); hit.append(o)
        rh, rc = C['DEATH_RECOIL']; s1, s2 = C['DEATH_SINK']
        rec = hit[0] if abs(fx) <= 0.3 else H.shift_upper(base, d, rh, rc, fx)
        k1, k2 = H.place(H.sink(base, d, s1, ground), ground), H.place(H.sink(base, d, s2, ground), ground)
        if abs(fx) > 0.3: tip = H.place(H.rot_nearest(k2, C['TIP_DEG'] * (-1 if fx > 0 else 1)), ground)
        else:
            rr = np.where(k2[..., 3].any(1))[0]; keep = np.round(np.linspace(rr.min(), rr.max(), int(len(rr) * (1 + C['LIE_ROWS']) / 2))).astype(int); tip = H.place(k2[keep], ground)
        lie0, lie1 = H.lie(base, d, ground), H.lie(base, d, ground, C['SETTLE'])
        # a body (with its weapon or headgear) too long to lie sideways in the 64 px cell lies along the camera's line instead (front-view lie)
        wide = lambda a: (lambda xs: len(xs) and (xs.min() == 0 or xs.max() == 63))(np.nonzero((a[..., 3] > 0).any(0))[0])
        if wide(lie0) or wide(lie1) or wide(tip):
            d0 = dict(d, f=(0.0, f[1])); lie0, lie1 = H.lie(base, d0, ground), H.lie(base, d0, ground, C['SETTLE'])
            rr = np.where(k2[..., 3].any(1))[0]; keep = np.round(np.linspace(rr.min(), rr.max(), int(len(rr) * (1 + C['LIE_ROWS']) / 2))).astype(int); tip = H.place(k2[keep], ground)
            lines.append(f'NOTE {art} {v}: too long to lie sideways in 64 px, lies along the camera line')
        # nearest rotation can leave a few pixels of the tip frame cut off from the body: those loose bits (5 px or fewer, more than the still has)
        # are dropped, never repainted
        from scipy import ndimage
        lab, nl = ndimage.label(tip[..., 3] > 0, structure=np.ones((3, 3)))
        if nl > 1:
            sz = np.bincount(lab.ravel())[1:]; big = sz.argmax() + 1; base_n = ndimage.label(base[..., 3] > 0, structure=np.ones((3, 3)))[1]
            if nl > base_n:
                for k in range(1, nl + 1):
                    if k != big and sz[k - 1] <= 5: tip[lab == k] = 0
        death = [rec, k1, k2, tip, lie0, lie1]
        fl = H.checks(v + ' hit', hit, base, ground) + H.checks(v + ' death', death, base, ground)
        if not (hit[-1] == base).all(): fl.append(f'{v} hit last frame differs from the still')
        bad += len(fl); lines.append(('PASS ' if not fl else 'FAIL ') + f'{art} {v}' + ('' if not fl else ': ' + '; '.join(fl[:3])))
        rows.append(np.concatenate(hit + death, 1))
    sheet = np.concatenate(rows, 0); Image.fromarray(sheet).save(os.path.join(out, f'{art}_8dir_hit3_death6_1x.png'))
    json.dump(dict(frame=[64, 64], rows=D.ORDER, cols={'hit': [0, 2], 'death': [3, 8]}, hit_ms=C['HIT_MS'], death_ms=C['DEATH_MS'],
                   note='hit ends on the still; death ends lying on the ground row (hold the last frame); timings are GUESSES (as PX54)', source=f'out/px52/{art}_8dir_idle4_run8_1x.png'),
              open(os.path.join(out, f'{art}_8dir_hit3_death6.json'), 'w'), indent=1)
    return bad, lines, sheet


def main(out):
    os.makedirs(out, exist_ok=True); allbad = 0; lines = []; sheets = []
    for a in ARTS:
        b, l, s = one(a, out); allbad += b; lines += l; sheets.append(s)
    ok = sum(1 for l in lines if l.startswith('PASS')); n = sum(1 for l in lines if not l.startswith('NOTE'))
    lines.append(f'CAST HURT CHECKS {ok} of {n} (school x direction)'); print('\n'.join(l for l in lines if l.startswith('FAIL'))); print(lines[-1])
    open(os.path.join(out, 'check.txt'), 'w').write('\n'.join(lines) + '\n')
    # preview: the south row of every school, hit and death, 3x
    pv = np.concatenate([s[0:64] for s in sheets], 0); im = Image.new('RGBA', (pv.shape[1], pv.shape[0]), (150, 84, 72, 255)); im.alpha_composite(Image.fromarray(pv))
    im.resize((im.size[0] * 2, im.size[1] * 2), Image.NEAREST).save(os.path.join(out, 'cast-hit-death-south-2x.png'))
    return allbad == 0


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
