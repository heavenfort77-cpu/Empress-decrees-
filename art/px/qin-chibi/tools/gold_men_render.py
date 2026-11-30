# Qin Chibi Court: the other gold men (十二金人), built from the approved bell bearer (gold_render.py, approved 30 Nov 17:07; not edited).
# Each man keeps the approved body, armour, tones and renderer and gets his own head, chest motif and what he carries, so the twelve are
# one family but not recolours. A man is DATA: the approved parts he drops and the parts he adds. One sample first (owner rule 4).
# Run: python3 -I gold_men_render.py OUTDIR [views|all] [name,name]     (needs numpy, Pillow, gold_render.py and champ_render.py beside it)
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gold_render as G
from champ_render import sph, ell, cap, box

# ===== CONFIG =====
CONFIG = {
    # least share of the outline shape that must differ from the approved bell bearer and from every other man, south and east views, percent
    'DIFF_MIN': 15,
}
# head parts are enlarged about the neck exactly like the approved head (gold_render CONFIG HEAD_K)
HEAD_C = np.array([0.0, 160.0, 2.0])
def head(f):
    k = G.CONFIG['HEAD_K']
    return lambda Q: f((Q - HEAD_C) / k + HEAD_C) * k

FIST_L = (58, 76, 15); FIST_R = (-58, 76, 15)

def drum_bearer():
    # 鼓: a clean-shaven guard in a round lacquer helmet with a gold brow band, cheek flaps and a short spike; a square plate on the chest;
    # a great lacquer drum with gold bands and a bronze head hung from the left fist; a long gold-headed mallet in the right fist,
    # leaning out past the shoulder
    drop = ('bell', 'bellmouth', 'belllip', 'bellstud', 'beam', 'beard', 'moustache', 'cap', 'capline', 'crown', 'hairpin', 'mirror')
    keep = ('bellloop', 'bellcrown')
    add = []
    add.append(('helm', head(ell((0, 181.5, 1.0), (16.2, 10.5, 15.6))), 'core', None))
    add.append(('helmband', head(G.disc((0, 184.0, 2.0), 16.4, 1.5)), 'hub', None))
    for s, t in ((1, 'L'), (-1, 'R')):
        add.append(('helmflap' + t, head(ell((s * 14.8, 168.5, 3.5), (3.0, 9.0, 7.0))), 'core', None))
    add.append(('helmspike', head(cap((0, 191.0, 1.0), (0, 202.0, 1.0), 3.2, 1.2)), 'hub', None))
    add.append(('chinstrap', head(cap((-11.5, 160.5, 11.0), (11.5, 160.5, 11.0), 1.5)), 'hub', None))
    add.append(('chestplate', box((0, 134, 24.5), (9.5, 9.5, 2.5), 1.5), 'hub', None))
    add.append(('chestinset', box((0, 134, 26.0), (6.0, 6.0, 2.0), 1.0), 'core', None))
    add.append(('chestpin', sph((0, 134, 28.6), 2.6), 'eye', None))
    dc = (FIST_L[0] + 2, 40.0, FIST_L[2] + 2)
    add.append(('drum', ell(dc, (21.0, 21.0, 16.0)), 'wood', G.rings((0, 0, -30), (0, 0, 30), 9.0, 1.8, 'hub')))
    add.append(('drumhead', ell((dc[0], dc[1], dc[2] + 13.5), (15.5, 15.5, 3.4)), 'plate', None))
    add.append(('drumboss', sph((dc[0], dc[1], dc[2] + 17.0), 3.2), 'hub', None))
    m0 = (FIST_R[0] - 1, 62.0, FIST_R[2] + 6); m1 = (FIST_R[0] - 16, 176.0, FIST_R[2] - 12)
    add.append(('mallet', cap(m0, m1, 3.6), 'wood', G.rings(m0, m1, 19.0, 3.0, 'hub')))
    add.append(('mallethead', ell((m1[0], m1[1] + 5.0, m1[2]), (11.0, 9.0, 11.0)), 'hub', None))
    return drop, keep, add

MEN = {'drum': drum_bearer}

def model(name):
    drop, keep, add = MEN[name]()
    parts = [p for p in G.model()['parts'] if p[0].startswith(keep) or not p[0].startswith(drop)]
    return dict(parts=parts + add, eyes=[])

def main(out, views=None, names=None):
    os.makedirs(out, exist_ok=True); N = G.CONFIG['FRAME']
    views = views or list(range(8)); names = names or list(MEN); fails = 0; total = 0; pal = None; grids = {}
    for name in names:
        M = model(name); sheet = np.full((N, N * len(views)), -1, int)
        for i, k in enumerate(views):
            g, pal = G.compose(M, G.render(M, 45 * k), 'awake'); sheet[:, i * N:(i + 1) * N] = g
            line, nb = G.sheet_checks(name, k, g); print(line, flush=True); fails += 1 if nb else 0; total += 1
        Image.fromarray(G.to_png(sheet, pal)).save(os.path.join(out, f'gold_{name}_{len(views)}dir_1x.png'))
        np.save(os.path.join(out, f'gold_{name}_grid.npy'), sheet); grids[name] = sheet
    ref = os.path.join(os.path.dirname(os.path.abspath(out)), 'px27')
    if len(views) == 8:
        import glob
        for f in sorted(glob.glob(os.path.join(ref, '*awake*grid.npy')))[:1]: grids = dict(bell=np.load(f), **grids)
        ks = list(grids)
        for a in range(len(ks)):
            for b in range(a + 1, len(ks)):
                d = []
                for v in (0, 2):
                    ma = grids[ks[a]][:, v * N:(v + 1) * N] >= 0; mb = grids[ks[b]][:, v * N:(v + 1) * N] >= 0
                    d.append(100 * (ma ^ mb).sum() / (ma | mb).sum())
                ok = min(d) >= CONFIG['DIFF_MIN']
                print(('PASS ' if ok else 'FAIL ') + f"shape {ks[a]} vs {ks[b]}: south {d[0]:.0f}%, east {d[1]:.0f}% of the joined outline differs (limit {CONFIG['DIFF_MIN']}%)")
                fails += 0 if ok else 1; total += 1
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(pal))
    print(f"CHECKS {total - fails} of {total} PASS")
    return fails == 0

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else None
    nm = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    sys.exit(0 if main(sys.argv[1], v, nm) else 1)
