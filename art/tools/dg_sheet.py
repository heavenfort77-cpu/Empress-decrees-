# DG's flat colour sheet for his 3D model (material sDG; rows as art/tools/suit_blender.py ROWS['sDG']): 256 x 256, 16 px bands.
# Colours from DG v4 (art/px/dg-v4/pal4.py) so the 3D DG keeps the approved look. Run: python3 dg_sheet.py OUT.png
import sys
from PIL import Image
BANDS = [('skin', '#f0c4a0'), ('hair', '#2a2633'), ('scarf', '#ece6d8'), ('sash', '#9a3040'), ('trouser', '#7a6c5e'), ('wrap', '#d8d0bc'),
         ('shoe', '#3a3238'), ('scroll', '#d6b070'), ('blade', '#dfe4ec'), ('dark', '#1e1620'), ('cord', '#a83a46'), ('skin_dark', '#c99878')]
im = Image.new('RGB', (256, 256), (0, 0, 0))
for i, (n, h) in enumerate(BANDS):
    c = tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))
    for y in range(16 * i, 16 * i + 16):
        for x in range(256): im.putpixel((x, y), c)
im.save(sys.argv[1] if len(sys.argv) > 1 else 'dg_sheet.png')
