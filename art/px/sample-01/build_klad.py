# Build hero.klad (sprite, idle) and scene.klad (hall + fire + hero) with the klad CLI, then check and export.
import json, subprocess, os, sys
K = '/home/claude/klad-src/target/linux/release/klad'
OUT = '/home/claude/work/out'
os.makedirs(OUT, exist_ok=True)

def k(*a, inp=None):
    r = subprocess.run([K, *a], input=inp, capture_output=True, text=True)
    if r.returncode:
        print('FAIL', a[:3], r.stderr[-600:]); sys.exit(1)
    return r.stdout

hero = json.load(open('/home/claude/work/hero_rows.json'))
hall = json.load(open('/home/claude/work/hall_rows.json'))
NAMES = {'K': 'ink', 'A': 'robe-4', 'R': 'robe-3', 'Q': 'robe-2', 'D': 'robe-1', 'C': 'cream-2', 'c': 'cream-1',
         'V': 'sash-3', 'v': 'sash-2', 'X': 'sash-1', 'J': 'hair-3', 'H': 'hair-2', 'h': 'hair-1',
         'S': 'skin-3', 's': 'skin-2', 'z': 'skin-1', 'b': 'blush', 'I': 'iris', 'L': 'catch',
         'Y': 'scroll-3', 'y': 'scroll-2', 'G': 'scroll-1', 'M': 'steel-2', 'm': 'steel-1',
         'T': 'cloth-2', 't': 'cloth-1', 'F': 'boot-2', 'f': 'boot-1'}

def name_palette(bundle, pal, names, prefix=''):
    for ch, hx in pal.items():
        k('palette', bundle, '--add', hx, '--name', prefix + names.get(ch, 'c' + str(ord(ch))))

def grid_text(rows, pal, names, prefix=''):
    used = sorted({c for r in rows for c in r if c != '.'})
    leg = '\n'.join(f'{c}={prefix}{names.get(c, "c" + str(ord(c)))}' for c in used)
    return leg + '\n\n' + '\n'.join(rows) + '\n'


def fix_corners(bundle, layer, frame):
    j = json.loads(k('check', bundle, layer, '--frame', str(frame), '--json'))
    cells = [f"{f['at'][0]},{f['at'][1]}" for f in j['findings']
             if f['kind'] in ('corner', 'doubled corner', 'doubled') and not f.get('minor') and f['color'] == 'ink']
    if cells:
        k('pixel', bundle, layer, '--erase', '--cells', ' '.join(cells), '--frame', str(frame))
    return len(cells)

# ---------- hero.klad: 32x48, idle = pose 0 for 10 frames, pose 1 for 10 frames, 12 fps (1.67 s breath)
hb = '/home/claude/work/hero.klad'
os.system(f'rm -rf {hb}')
k('new', hb, '--pixel', '32x48', '--frames', '20', '--fps', '12')
name_palette(hb, hero['pal'], NAMES)
k('add', hb, 'cel', '--in', 'l1', 'frame=10')
for f, start in ((0, 0), (1, 10)):
    k('pixel', hb, 'l1', '--grid', '-', '--frame', str(start), inp=grid_text(hero['frames'][f], hero['pal'], NAMES))
    k('pixel', hb, 'l1', '--color', 'ink', '--outline', '--frame', str(start))
    print('hero corners removed', start, fix_corners(hb, 'l1', start))
k('clip', hb, '--add', 'idle', '--from', '0', '--to', '19', '--loop')
print('hero check:', k('check', hb, '--all'))
k('export', hb, '--scale', '1', '-o', f'{OUT}/assassin_idle0_1x.png')
k('export', hb, '--gif', 'idle', '--scale', '6', '-o', f'{OUT}/assassin_idle_6x.gif')
k('export', hb, '--sheet', 'all', '--scale', '1', '-o', f'{OUT}/assassin_idle_sheet_1x.png')

# read the outlined frames back as text, to place them in the scene
hero_out = []
for start in (0, 10):
    j = json.loads(k('pixels', hb, 'l1', '--frame', str(start), '--json'))
    hero_out.append(j)
json.dump(hero_out, open('/home/claude/work/hero_outlined.json', 'w'))

# ---------- scene.klad: 640x360, layers hall / fire / shadow / hero, 20 frames at 12 fps
sb = '/home/claude/work/scene.klad'
os.system(f'rm -rf {sb}')
k('new', sb, '--pixel', '640x360', '--frames', '20', '--fps', '12')
name_palette(sb, hall['pal'], {}, prefix='hall-')
name_palette(sb, hero['pal'], NAMES)
k('rename', sb, 'l1', 'hall') if False else None
k('pixel', sb, 'l1', '--grid', '-', inp=grid_text(hall['hall'], hall['pal'], {}, 'hall-'))
out = k('add', sb, 'layer', 'pixel', 'name=fire'); fire = 'l2'
out = k('add', sb, 'layer', 'pixel', 'name=shadow');
out = k('add', sb, 'layer', 'pixel', 'name=hero')
ls = k('ls', sb)
ids = {}
for line in ls.splitlines():
    p = line.split()
    if len(p) > 2 and p[1] == 'pixel':
        ids[p[2]] = p[0]
print(ls)
HX, HY = 300, 156
for f in range(1, 20):
    if f % 2 == 0:
        k('add', sb, 'cel', '--in', ids['fire'], f'frame={f}')
k('add', sb, 'cel', '--in', ids['hero'], 'frame=10')
for f in range(0, 20, 2):
    k('pixel', sb, ids['fire'], '--grid', '-', '--frame', str(f), inp=grid_text(hall['fire'][(f // 2) % 4], hall['pal'], {}, 'hall-'))
# contact shadow under the feet (ellipse, one step darker than the floor path)
k('pixel', sb, ids['shadow'], '--color', 'hall-c' + str(ord('d')), '--ellipse', f'{HX + 2},{HY + 43},28,6', '--filled')
for f, start in ((0, 0), (1, 10)):
    k('pixel', sb, ids['hero'], '--grid', '-', '--frame', str(start), '--at', f'{HX},{HY}',
      inp=grid_text(hero['frames'][f], hero['pal'], NAMES))
    k('pixel', sb, ids['hero'], '--color', 'ink', '--outline', '--frame', str(start))
    print('scene corners removed', start, fix_corners(sb, ids['hero'], start))
k('clip', sb, '--add', 'scene', '--from', '0', '--to', '19', '--loop')
print('scene check hero layer:', k('check', sb, ids['hero'], '--all')[:800])
k('export', sb, '--scale', '3', '-o', f'{OUT}/hall_scene_1080p.png')
k('export', sb, '--gif', 'scene', '--scale', '2', '-o', f'{OUT}/hall_scene_720p.gif')
k('export', sb, '--scale', '1', '-o', f'{OUT}/hall_scene_native.png')
print('done')
