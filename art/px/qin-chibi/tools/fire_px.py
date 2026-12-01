# The 鼎's fire as pixels (owner 1 Dec 18:04 "finish all conversion to pixel"; replaces the 3D flame and glow cards over the lit 鼎 sprite):
# the approved hall mock's four tongues (hall_mock.py: dark red edge, orange body, yellow core) in 4 frames, the tongues swaying and their
# heights breathing, with three embers rising. Anchored on the lit 鼎 sprite (out/px59/ding_lit): its coal bed centre is 30 px above the feet.
# Writes OUT/fire_<i>_1x.png + .json (ax, ay = the 鼎's feet anchor in the fire sprite's frame, as prop_px.py writes) for pack_props.py.
# Checks: colours = the mock's four fire tones, 0 semi-alpha, every frame differs from the last.
# Run: python3 -I tools/fire_px.py OUT
import json, math, os, sys
import numpy as np
from PIL import Image

CONFIG = {
    # sprite size, px; the fire's base row (its bottom) is MOUTH_UP px above the 鼎's feet anchor, centred on it
    'W': 40, 'H': 34, 'MOUTH_UP': 30,
    # tongues: (x offset from centre, height, half width) from the mock, scaled to the 鼎's coal bed (mock bowl 40 px, here 36)
    'TONGUES': [(-9, 13, 5), (-3, 24, 6), (5, 19, 5), (11, 11, 4)],
    # frames, sway px, height breathing (share)
    'FRAMES': 4, 'SWAY': 1.5, 'BREATH': 0.12,
    'FI': ['#b8401e', '#e8742a', '#f6aa48', '#fde49a'],
}


def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def frame(k):
    C = CONFIG; W, H = C['W'], C['H']; a = np.zeros((H, W, 4), np.uint8); ph = k * 2 * math.pi / C['FRAMES']; cx = W // 2
    for y in range(H):
        for x in range(W):
            best = 0.0
            for j, (ox, hg, wid) in enumerate(C['TONGUES']):
                hgt = hg * (1 + C['BREATH'] * math.sin(ph + j * 1.7)); kk = (H - 1 - y) / hgt
                if kk > 1: continue
                half = wid * (1 - kk ** 1.6) + 1
                d = abs(x - cx - ox - 2 * math.sin(kk * 3 + ox) - C['SWAY'] * kk * math.sin(ph + j)) / half
                if d < 1: best = max(best, (1 - d) * (1 - 0.5 * kk))
            if best <= 0: continue
            n = 0 if best < 0.25 else 1 if best < 0.5 else 2 if best < 0.7 else 3
            a[y, x, :3] = hx(C['FI'][n]); a[y, x, 3] = 255
    for (ex, ey) in ((-6, 4), (9, 7), (2, 1)):
        y = (ey - k * 2) % 8; x = cx + ex
        if 0 <= y < H and not a[y, x, 3]: a[y, x, :3] = hx(C['FI'][2]); a[y, x, 3] = 255
    return a


def main(out):
    os.makedirs(out, exist_ok=True); C = CONFIG; res = []; prev = None; fi = {hx(h) for h in C['FI']}
    for k in range(C['FRAMES']):
        a = frame(k); Image.fromarray(a).save(os.path.join(out, f'fire_{k}_1x.png'))
        json.dump({'id': f'fire_{k}', 'w': C['W'], 'h': C['H'], 'ax': C['W'] / 2, 'ay': -C['MOUTH_UP'], 'model_m': [0, 0, 0]}, open(os.path.join(out, f'fire_{k}.json'), 'w'))
        cols = {tuple(c) for c in a[a[..., 3] > 0][:, :3].tolist()}
        res.append((f'fire_{k}: colours are the mock fire tones, 0 semi-alpha', cols <= fi and not ((a[..., 3] > 0) & (a[..., 3] < 255)).any()))
        if prev is not None: res.append((f'fire_{k} differs from fire_{k - 1}', not (a == prev).all()))
        prev = a
    n = sum(ok for _, ok in res)
    for nm, ok in res: print(('PASS ' if ok else 'FAIL ') + nm)
    print(f'FIRE PX CHECKS {n} of {len(res)}'); return n == len(res)


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
