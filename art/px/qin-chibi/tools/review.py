# Review outputs for the DG movement sample: enlarged strips, GIFs at 1x on the hall floor and 4x. Run: python3 review.py OUTDIR ENV_1X_PNG
import sys, os
import numpy as np
from PIL import Image
out, env = sys.argv[1], sys.argv[2]
fr = np.load(os.path.join(out, 'frames.npy'))
bg = (160, 100, 83, 255)
def strip(frames, z):
    w = Image.new('RGBA', (64 * len(frames), 64), bg)
    for i, f in enumerate(frames): w.alpha_composite(Image.fromarray(f), (64 * i, 0))
    return w.resize((w.width * z, 64 * z), Image.NEAREST)
strip(fr[:4], 6).save(os.path.join(out, 'dg_east_idle_6x.png'))
strip(fr[4:], 4).save(os.path.join(out, 'dg_east_run_4x.png'))
def gif(frames, ms, name, z):
    ims = []
    for f in frames:
        w = Image.new('RGBA', (64, 64), bg); w.alpha_composite(Image.fromarray(f)); ims.append(w.resize((64 * z, 64 * z), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
    ims[0].save(os.path.join(out, name), save_all=True, append_images=ims[1:], duration=ms, loop=0)
gif(fr[:4], 250, 'dg_east_idle_4x.gif', 4)
gif(fr[4:], 66, 'dg_east_run_4x.gif', 4)
# play size: the hall at 1x buffer pixels, DG running east across it (speed from stride: 2 steps of 0.9 m per cycle, 36 px per m)
e = Image.open(env).convert('RGBA')
ims = []
px_per_frame = 2 * 0.9 * 36 / 8
for i in range(32):
    w = e.copy(); x = int(40 + i * px_per_frame) % (e.width - 64)
    w.alpha_composite(Image.fromarray(fr[4 + i % 8]), (x, 96)); w.alpha_composite(Image.fromarray(fr[(i // 4) % 4]), (70, 124))
    ims.append(w.resize((e.width * 2, e.height * 2), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
ims[0].save(os.path.join(out, 'dg_in_hall_run_idle_2x.gif'), save_all=True, append_images=ims[1:], duration=66, loop=0)
ims[5].convert('RGB').save(os.path.join(out, 'dg_in_hall_frame_2x.png'))
