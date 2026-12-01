# Qin Chibi Court: the cub "Stalker" (PX55, lead's "do it all" list), round 1: the approved Tiger Demon machine (tiger_render.py, PX25,
# approved 30 Nov 17:07) rendered at a smaller scale by its own renderer, tones and walk; tiger_render.py is imported, not edited.
# Run: python3 -I cub_render.py OUTDIR [views|all] [nowalk]     (writes tiger_* files into OUTDIR, renamed cub_stalker_* at the end)
import sys, os, math, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tiger_render as T

# ===== CONFIG =====
CONFIG = {
    # size against the approved tiger (model units to pixels); a cub reads at about half the machine (a GUESS: no cub size in the GDD)
    'SCALE': 0.55,
    # frame and ground row for the smaller sprite, pixels
    'FRAME': 80, 'GROUND': 74,
    # walk cycle by dynamic similarity from the measured tiger walk (1.45 s x sqrt of the size ratio); duty and frames as the tiger
    'WALK_CYCLE_S': round(1.45 * math.sqrt(0.55), 2),
    # paw lift in the swing, model units (the tiger's 5.0; the renderer scales it with SCALE)
    'WALK_LIFT': 5.0,
    # cub proportions: the head scaled up about the neck front (a cub's head is large for its body; a GUESS of 1.3)
    'HEAD_K': 1.3, 'HEAD_PIVOT': (0.0, 41.0, 38.0),
    # parts left off the cub: the back crossbow (连弩) and the flank blades (a cub carries no weapons)
    'DROP': r'^(pedestal|tiller|prod2?[LR]|prodtip[LR]|string[LR]|nut|magazine|bolt-?\d+|blade[LR])$',
    # check: the cub's longest side must lie in this range (px): smaller than the tiger (116+), about a character's 64
    'SIZE': (40, 75),
}
for k in ('SCALE', 'FRAME', 'GROUND', 'WALK_CYCLE_S', 'WALK_LIFT'): T.CONFIG[k] = CONFIG[k]
T.BUILDS = [('awake', 'stand', 'awake')]
import re, numpy as np
HEAD = {'skull', 'forehead', 'ruffL', 'ruffR', 'muzzle', 'lip', 'nose', 'mouth', 'jaw', 'chin', 'earL', 'earR', 'earinL', 'earinR',
        'eyeL', 'eyeR', 'browL', 'browR', 'cheekbarL', 'cheekbarR', 'fangL', 'fangR', 'lowfangL', 'lowfangR'}
_model = T.model
def model(pose='stand', phase=None):
    M = _model(pose, phase); k = CONFIG['HEAD_K']; c = np.array(CONFIG['HEAD_PIVOT']); parts = []
    for name, f, mat, pat in M['parts']:
        if re.match(CONFIG['DROP'], name) or (name in ('socketL', 'socketR') and mat == 'plate'): continue
        if name in HEAD or (name in ('socketL', 'socketR') and mat == 'inlay'):
            g = lambda Q, f=f: f(c + (Q - c) / k) * k
            gp = (lambda Q, pat=pat: pat(c + (Q - c) / k)) if pat is not None else None
            parts.append((name, g, mat, gp))
        else: parts.append((name, f, mat, pat))
    eyes = [tuple(c + (np.array(e) - c) * k) for e in M['eyes']]
    return dict(M, parts=parts, eyes=eyes)
T.model = model
_stats = T.stats
def sheet_checks(name, k, g, extra=(), low_ok=False):
    s = _stats(g); bad = list(extra); N = CONFIG['FRAME']
    if s['low'] != CONFIG['GROUND']: bad.append('ground row %d' % s['low'])
    if s['top'] <= 0 or s['left'] <= 0 or s['right'] >= N - 1: bad.append('touches the frame edge')
    if s['ink'] < 94: bad.append('outline %d%%' % s['ink'])
    lo, hi = CONFIG['SIZE']
    if not lo <= max(s['h'], s['w']) <= hi: bad.append(f'longest side {max(s["h"], s["w"])} outside {lo}-{hi} px')
    return ('PASS ' if not bad else 'FAIL ') + f"cub {name} {T.ORDER[k]}: {s['w']} x {s['h']} px, colours {s['colours']}, single {s['single']:.0f}%, ink edge {s['ink']:.0f}%" + ('' if not bad else '  <- ' + ', '.join(bad)), len(bad)
T.sheet_checks = sheet_checks

if __name__ == '__main__':
    out = sys.argv[1]; v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != 'all' else None
    ok = T.main(out, v, walk='nowalk' not in sys.argv)
    for p in glob.glob(os.path.join(out, 'tiger_*')): os.replace(p, p.replace('tiger_', 'cub_stalker_'))
    sys.exit(0 if ok else 1)
