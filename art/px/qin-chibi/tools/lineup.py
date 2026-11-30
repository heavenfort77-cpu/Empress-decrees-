# Review sheet: every built character in 8 directions at 3x on the hall floor colour. Run: python3 lineup.py OUTDIR name...
import sys
from PIL import Image
out = sys.argv[1]; names = sys.argv[2:]
s = Image.new('RGBA', (512, 64 * len(names)), (160, 100, 83, 255))
for i, n in enumerate(names): s.alpha_composite(Image.open(f'{out}/{n}_8dir_1x.png').convert('RGBA'), (0, 64 * i))
s.resize((1536, 192 * len(names)), Image.NEAREST).convert('RGB').save(f'{out}/lineup_look.png')
