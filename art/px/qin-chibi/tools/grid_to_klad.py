# Writes a rendered sprite grid (the .npy a *_render.py script saves, plus its palette.txt) into a klad pixel document and checks
# that klad's own PNG export equals the grid pixel for pixel. One PASS/FAIL line per sheet; exit code 1 on any FAIL.
# Run: python3 -I grid_to_klad.py OUTDIR [KLAD_BINARY]      (every *_grid.npy in OUTDIR becomes NAME.klad and NAME_klad_1x.png)
import sys, os, glob, subprocess
import numpy as np
from PIL import Image

# ===== CONFIG =====
CONFIG = {
    # klad binary (built from github.com/klad-app/klad, klad-cli)
    'KLAD': '/home/claude/kladsrc/target/linux/release/klad',
}
# one legend character per colour used in a sheet
# (PX48: Greek letters added for sheets over 87 colours; klad's pixel grid takes them, tested: export equal to the grid)
CH = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!@#$%^&*()-_+[]{}<>?/|~:;,' + 'αβγδεζηθικλμνξοπρστυφχψωΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def to_klad(sheet, names, doc, png, K):
    subprocess.run(['rm', '-rf', doc])
    subprocess.run([K, 'new', doc, '--pixel', f'{sheet.shape[1]}x{sheet.shape[0]}'], check=True, capture_output=True)
    used = sorted(set(sheet[sheet >= 0].tolist()))
    if len(used) > len(CH): raise SystemExit(f'{len(used)} colours: more than the legend holds')
    ch = {v: CH[n] for n, v in enumerate(used)}
    for i in used:
        subprocess.run([K, 'palette', doc, '--add', names[i], '--name', f'c{i}'], check=True, capture_output=True)
    txt = '\n'.join([f'{ch[i]}=c{i}' for i in used] + [''] + [''.join('.' if v < 0 else ch[v] for v in row) for row in sheet]) + '\n'
    subprocess.run([K, 'pixel', doc, 'l1', '--grid', '-'], input=txt, check=True, capture_output=True, text=True)
    subprocess.run([K, 'export', doc, '-o', png], check=True, capture_output=True)
    return len(used)

def main(out, K):
    names = open(os.path.join(out, 'palette.txt')).read().split('\n')
    rgb = np.array([hx(c) for c in names], np.uint8); fails = 0; total = 0
    for f in sorted(glob.glob(os.path.join(out, '*_grid.npy'))):
        g = np.load(f); stem = f[:-len('_grid.npy')]; png = stem + '_klad_1x.png'
        n = to_klad(g, names, stem + '.klad', png, K)
        ref = np.zeros(g.shape + (4,), np.uint8); m = g >= 0; ref[m, :3] = rgb[g[m]]; ref[m, 3] = 255
        got = np.array(Image.open(png).convert('RGBA'))
        same = got.shape == ref.shape and bool((got == ref).all())
        semi = int(((got[..., 3] > 0) & (got[..., 3] < 255)).sum())
        ok = same and semi == 0; total += 1; fails += 0 if ok else 1
        print(('PASS ' if ok else 'FAIL ') + f"klad {os.path.basename(stem)}: {g.shape[1]} x {g.shape[0]} px, {n} colours, export equals the grid: {same}, semi-transparent pixels {semi}")
    print(f'KLAD CHECKS {total - fails} of {total} PASS')
    return fails == 0

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else CONFIG['KLAD']) else 1)
