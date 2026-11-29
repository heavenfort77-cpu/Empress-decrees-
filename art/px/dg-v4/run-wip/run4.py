# DG v4 run, sample 1 (owner 18:09 go). Upper body = the approved v4 idle's own pixels (lean: head and shoulders 1 px forward,
# bob per pose); legs drawn by hand per pose (contact, down, up), far leg in its darker ramp steps and drawn first; second
# half of the cycle = the same poses with the legs swapped. Each leg gets its own ink outline before the body goes on top.
import sys
sys.path.insert(0, '.')
from dg4 import G
NEAR = {'T': 'T', 'w': 'w', 'W': 'W', 'v': 'v', 'B': 'B', 'b': 'b', 't': 't'}
FAR = {'T': 't', 'w': 'v', 'W': 'v', 'v': 'v', 'B': 'b', 'b': 'b', 't': 't'}
POSE = {
 # reach: the near foot lands well forward (heel), the leg nearly straight
 'reach_fwd': [(37,8,'TTTTt'),(38,7,'TTTTt'),(39,6,'TTTt'),(40,5,'WWwv'),(41,4,'Wwwv'),(42,4,'Wwwv'),(43,3,'Wwv'),(44,1,'BBBB'),(45,1,'BBBBb'),(46,2,'bbbb')],
 # fold: the leg behind, knee bent, the shin kicked up and back
 'fold_back': [(37,14,'TTTt'),(38,15,'TTTt'),(39,16,'TTTt'),(40,17,'TTt'),(40,20,'Wwv'),(39,21,'Wwv'),(38,22,'Wwv'),(37,23,'BBb'),(36,24,'BB')],
 # pass: the standing leg under the body, knee a little bent, foot flat
 'stand': [(37,11,'TTTT'),(38,11,'TTTT'),(39,10,'TTTt'),(40,10,'WWwv'),(41,10,'Wwwv'),(42,10,'Wwwv'),(43,10,'Wwwv'),(44,8,'BBBBb'),(45,7,'BBBBBb'),(46,7,'bbbbbb')],
 # drive: the other knee drives forward and up, the shin tucked under
 'drive': [(37,12,'TTTt'),(38,10,'TTTTt'),(39,9,'TTTt'),(40,9,'WWv'),(41,10,'Wwv'),(42,11,'Wwv'),(43,12,'BBB'),(44,13,'Bb')],
}
CYCLE = [('reach_fwd', 'fold_back', 0), ('stand', 'drive', -1), ('fold_back', 'reach_fwd', 0), ('drive', 'stand', -1)]
SCARF = [[(22, 22, 'vw'), (23, 23, 'wv'), (24, 25, 'v')], [(22, 22, 'vww'), (23, 24, 'wv'), (24, 26, 'v')]]

def blank(): return [['.'] * 32 for _ in range(48)]

def leg(canvas, runs, cmap, dy):
    for (y, x, s) in runs:
        for i, ch in enumerate(s):
            yy, xx = y + dy, x + i
            if 0 <= yy < 48 and 0 <= xx < 32: canvas[yy][xx] = cmap[ch]

def outline(c):
    out = [r[:] for r in c]
    for y in range(48):
        for x in range(32):
            if c[y][x] != '.': continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < 48 and 0 <= xx < 32 and c[yy][xx] not in '.0': out[y][x] = '0'; break
    return out

def frame(near, far, bob, k):
    legs = blank()
    leg(legs, POSE[far], FAR, 0)
    leg(legs, POSE[near], NEAR, 0)
    legs = outline(legs)
    c = [r[:] for r in legs]
    # upper body rows 0-36 from the approved idle: rows 0-26 lean 1 px forward (left), every row moves by the bob
    for y in range(0, 37):
        sx = -2 if y <= 16 else -1 if y <= 26 else 0
        for x in range(32):
            ch = G[y][x]
            if ch == '.': continue
            # the idle's own scarf tail is replaced by the run's flying tail
            if 22 <= y <= 24 and x >= 22 and ch in 'vwW': continue
            yy, xx = y + bob, x + sx
            if 0 <= yy < 48 and 0 <= xx < 32: c[yy][xx] = ch
    for (y, x, s) in SCARF[k % 2]:
        for i, ch in enumerate(s):
            yy, xx = y + bob, x + i
            if c[yy][xx] == '.': c[yy][xx] = ch
    c = outline_add(c)
    return [''.join(r) for r in c]

def outline_add(c):
    # close the outline where the lean and the scarf opened it (ink into empty pixels touching a coloured pixel)
    return outline(c)

FRAMES = [frame(n, f, b, k) for k, (n, f, b) in enumerate(CYCLE)]

if __name__ == '__main__':
    from PIL import Image
    from pal4 import PAL
    sheet = Image.new('RGBA', (32 * len(FRAMES), 48))
    for k, F in enumerate(FRAMES):
        for y, r in enumerate(F):
            for x, ch in enumerate(r):
                if ch != '.': sheet.putpixel((32 * k + x, y), tuple(int(PAL[ch][1][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    sheet.save('run_draft.png')
    bg = Image.new('RGBA', sheet.size, (168, 101, 82, 255)); bg.alpha_composite(sheet)
    bg.resize((bg.width * 5, bg.height * 5), Image.NEAREST).save('run_view.png')
