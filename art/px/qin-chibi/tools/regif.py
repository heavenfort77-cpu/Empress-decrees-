# Rebuilds the preview GIFs of a move sheet with the exact-palette writer (move_loops.gif). The sheets themselves are not touched.
# Cause (30 Nov 22:3x): Pillow's ADAPTIVE conversion from RGBA changed the colours of every GIF made by move_loops.py and the PX26 loop.
# Run: python3 -I regif.py SHEET.png FRAME_PX MS OUT_PREFIX [east_scale] [all_scale] [views]     views = e (east only), 8 (two rows of four), se-e
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from move_loops import gif

def main(sheet, N, ms, prefix, se=4, sa=2, what='e,8'):
    png = np.array(Image.open(sheet).convert('RGBA')); F = png.shape[1] // N
    cell = lambda i, f: png[i * N:(i + 1) * N, f * N:(f + 1) * N]; ok = True; made = []
    for w in what.split(','):
        if w == 'e':
            p = f'{prefix}-east-{se}x.gif'; ok &= gif([cell(2, f) for f in range(F)], p, ms, se)
        elif w == 'se-e':
            p = f'{prefix}-se-e-{se}x.gif'; ok &= gif([np.hstack([cell(1, f), cell(2, f)]) for f in range(F)], p, ms, se)
        else:
            p = f'{prefix}-8dir-{sa}x.gif'
            ok &= gif([np.vstack([np.hstack([cell(i, f) for i in row]) for row in ((0, 1, 2, 3), (4, 5, 6, 7))]) for f in range(F)], p, ms, sa)
        made.append(os.path.basename(p))
    print(('PASS ' if ok else 'FAIL ') + f"gif {', '.join(made)}: {F} frames, every decoded frame equals the sheet: {ok}")
    return ok

if __name__ == '__main__':
    a = sys.argv
    sys.exit(0 if main(a[1], int(a[2]), int(a[3]), a[4], int(a[5]) if len(a) > 5 else 4, int(a[6]) if len(a) > 6 else 2, a[7] if len(a) > 7 else 'e,8') else 1)
