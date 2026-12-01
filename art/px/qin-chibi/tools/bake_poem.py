# Bakes the poem of DG's ult (壮士一去兮不复还) as brush-written pixel bitmaps from the LXGW WenKai kai font (楷书 forms, OFL-1.1;
# owner 1 Dec 09:24: the pixel-font characters were blocky, not brush-written). Each character is drawn at 4x and cut to 1x by mean
# coverage (CUT, lower than 0.5 so the thin brush strokes keep at least 1 px). Only the bitmap PNG is kept in the repo, never the font.
# Run: python3 -I bake_poem.py FONT_TTF OUT_PNG      (font: github.com/lxgw/LxgwWenKai fonts/TTF/LXGWWenKai-Medium.ttf)
import sys
import numpy as np
from PIL import Image, ImageFont, ImageDraw

# ===== CONFIG =====
CONFIG = {
    # the line, the character size in pixels, the cell per character (pixels), and the coverage cut
    'POEM': '壮士一去兮不复还', 'PX': 24, 'CELL': 26, 'CUT': 0.22,
}

def main(font, out):
    C = CONFIG; ft = ImageFont.truetype(font, C['PX'] * 4); n = C['CELL']; row = np.zeros((n, n * len(C['POEM'])), bool)
    for i, ch in enumerate(C['POEM']):
        im = Image.new('L', (n * 4, n * 4), 0); d = ImageDraw.Draw(im); bb = d.textbbox((0, 0), ch, font=ft)
        d.text(((n * 4 - (bb[2] - bb[0])) / 2 - bb[0], (n * 4 - (bb[3] - bb[1])) / 2 - bb[1]), ch, font=ft, fill=255)
        row[:, i * n:(i + 1) * n] = (np.array(im) / 255.0).reshape(n, 4, n, 4).mean((1, 3)) >= C['CUT']
    Image.fromarray(np.where(row, 255, 0).astype(np.uint8)).save(out)
    print(f"baked {len(C['POEM'])} characters, {n} px cells, {int(row.sum())} pixels")

if __name__ == '__main__':
    main(*sys.argv[1:3])
