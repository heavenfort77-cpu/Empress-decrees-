# Game textures for batch PX3 (owner 29 Nov 14:57: Qin Court Pixel approved; hall textures onto the 3D rooms).
# 96 texels = 4 m at 24 texels per metre, so every 4 m world-space tiling in the game keeps the study's density exactly.
# Run: python3 game_tex.py OUT_DIR   (writes floor_red.png, floor_stone.png, wall_plaster.png, earth.png; RGB, exact study colours)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qin_court_px import tex_floor_red, tex_floor_stone, tex_wall_plaster, tex_earth, tex_img, RPAL
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
T = {'floor_red': tex_floor_red(96), 'floor_stone': tex_floor_stone(96), 'wall_plaster': tex_wall_plaster(96, 96), 'earth': tex_earth(96, 96)}
for k, g in T.items():
    im = tex_img(g, RPAL); im.save(f'{out}/{k}.png', optimize=True)
    print(k, im.size, len(set(im.getdata())))
