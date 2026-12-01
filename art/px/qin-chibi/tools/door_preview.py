# Pillow-only preview of the door layers (for looking before the klad export). Run: python3 door_preview.py HALL_DIR OUT_PNG [locked]
import sys, numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import door_piece as D
a = sys.argv[1:]
hm = D.load_hall(a[0])
door = D.build(hm, len(a) > 2)
rgb = np.array([[int(hm.PAL[n][i:i + 2], 16) for i in (1, 3, 5)] for n in hm.NAMES], np.uint8)
img = np.zeros((hm.H, hm.W, 3), np.uint8)
for g in (hm.floor, hm.wall, door, hm.pillar):
    m = g >= 0; img[m] = rgb[g[m]]
Image.fromarray(img).crop((90, 0, 300, 120)).resize((840, 480), Image.NEAREST).save(a[1])
