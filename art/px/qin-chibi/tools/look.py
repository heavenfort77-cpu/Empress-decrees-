# 6x review sheet of an 8-direction strip on the hall floor colour. Run: python3 look.py STRIP_PNG OUT_PNG
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGBA'); bg = Image.new('RGBA', im.size, (160, 100, 83, 255)); bg.alpha_composite(im)
a = bg.crop((0, 0, 256, 64)).resize((1536, 384), Image.NEAREST); b = bg.crop((256, 0, 512, 64)).resize((1536, 384), Image.NEAREST)
o = Image.new('RGB', (1536, 768)); o.paste(a, (0, 0)); o.paste(b, (0, 384)); o.save(sys.argv[2])
