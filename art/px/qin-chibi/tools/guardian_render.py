# Qin Chibi Court: the bronze guardian beast (石狮 hazard; owner 24 Nov 21:03: the lions become segmented bronze guardian beasts),
# PX57, ONE sample, round 1. Route: the approved Tiger Demon machine's parts model and renderer (tiger_render.py, PX25, approved
# 30 Nov 17:07), imported, not edited: the beast is the tiger's body re-dressed in the wrapper (stripes taken off for plain bronze plates
# with silver inlay bands, a large mane with gold curls, no crossbow or flank blades), standing on a lacquer plinth.
# Two poses: idle (standing guard) and the strike tell (the 石狮 hazard's 0.6 s windup: both forepaws raised, claws out).
# Run: python3 -I guardian_render.py OUTDIR [views|all]
import sys, os, re, math, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tiger_render as T
from champ_render import sph, ell, cap, box

# ===== CONFIG =====
CONFIG = {
    # size against the tiger machine (it flanks the big doors; a GUESS: no size in the GDD beyond its 3.5 m strike)
    'SCALE': 0.8, 'FRAME': 112, 'GROUND': 106,
    # check: longest side range (px): larger than a 64 px character, smaller than the tiger (116+)
    'SIZE': (66, 108),
    # parts left off: the back crossbow and the flank blades
    'DROP': r'^(pedestal|tiller|prod2?[LR]|prodtip[LR]|string[LR]|nut|magazine|bolt-?\d+|blade[LR])$',
    # mane: centre, radii (model units); gold curl knobs around the face: count, ring radius, knob radius
    'MANE': ((0.0, 44.0, 38.5), (15.5, 15.0, 8.0)), 'CURLS': (10, 13.0, 2.4),
    # plinth: half sizes (x, y, z) and its gold band height (model units); it sits under the paws
    'PLINTH': (17.0, 3.2, 36.0), 'BAND': 1.0,
    # silver inlay band spacing and width on the body plates (model units), instead of the tiger's lacquer stripes
    'INLAY': (6.0, 1.1),
}
T.CONFIG['SCALE'] = CONFIG['SCALE']; T.CONFIG['FRAME'] = CONFIG['FRAME']; T.CONFIG['GROUND'] = CONFIG['GROUND']
# strike tell: both forepaws raised high and forward, claws out (the body stays level; hind legs as standing)
T.POSES['tell'] = dict(T.POSES['stand'], front=dict(top=(12.0, 36, 18), elbow=(12.6, 33, 30), wrist=(12.6, 37, 40), paw=(12.6, 37.5, 44.5), claw=1))
T.BUILDS = [('idle', 'stand', 'awake'), ('tell', 'tell', 'awake')]
_model = T.model
def model(pose='stand', phase=None):
    M = _model(pose, phase); parts = []
    for name, f, mat, pat in M['parts']:
        if re.match(CONFIG['DROP'], name) or (name in ('socketL', 'socketR') and mat == 'plate'): continue
        if mat == 'plate' and name in ('chest', 'back1', 'back2', 'back3', 'skull', 'ruffL', 'ruffR'):
            # plain bronze plates with silver inlay bands across the body (z bands), not the tiger's lacquer stripes
            g, w = CONFIG['INLAY']; pat = (lambda Q, g=g, w=w: np.where(np.mod(Q[:, 2], g) < w, 'edge', '').astype(object))
        parts.append((name, f, mat, pat))
    c, r = CONFIG['MANE']; parts.append(('mane', ell(c, r), 'plate', None))
    n, R, kr = CONFIG['CURLS']
    for i in range(n):
        a = 2 * math.pi * i / n; parts.append(('curl%d' % i, sph((R * math.cos(a), c[1] + 0.9 * R * math.sin(a), c[2] + 4.0), kr), 'hub', None))
    hx_, hy, hz = CONFIG['PLINTH']; parts.append(('plinth', box((0.0, -hy, 0.0), (hx_, hy, hz), 0.6), 'core', None))
    parts.append(('plinthband', box((0.0, -0.2 - CONFIG['BAND'] / 2, 0.0), (hx_ + 0.2, CONFIG['BAND'] / 2, hz + 0.2), 0.2), 'hub', None))
    return dict(M, parts=parts)
T.model = model
_stats = T.stats
def sheet_checks(name, k, g, extra=(), low_ok=False):
    s = _stats(g); bad = list(extra); N = CONFIG['FRAME']
    if s['low'] != CONFIG['GROUND']: bad.append('ground row %d' % s['low'])
    if s['top'] <= 0 or s['left'] <= 0 or s['right'] >= N - 1: bad.append('touches the frame edge')
    if s['ink'] < 94: bad.append('outline %d%%' % s['ink'])
    lo, hi = CONFIG['SIZE']
    if not lo <= max(s['h'], s['w']) <= hi: bad.append(f'longest side {max(s["h"], s["w"])} outside {lo}-{hi} px')
    return ('PASS ' if not bad else 'FAIL ') + f"guardian {name} {T.ORDER[k]}: {s['w']} x {s['h']} px, colours {s['colours']}, single {s['single']:.0f}%, ink edge {s['ink']:.0f}%" + ('' if not bad else '  <- ' + ', '.join(bad)), len(bad)
T.sheet_checks = sheet_checks

if __name__ == '__main__':
    out = sys.argv[1]; v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else None
    ok = T.main(out, v, walk=False)
    for p in glob.glob(os.path.join(out, 'tiger_*')): os.replace(p, p.replace('tiger_', 'guardian_'))
    sys.exit(0 if ok else 1)
