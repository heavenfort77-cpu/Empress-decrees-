# Qin Chibi Court: move loops for the approved guard types, the deer (Wanderer), the crab and the gold man.
# The approved scripts are imported and NOT edited: each loop takes the approved standing model, moves or re-poses its leg parts
# and renders with that script's own renderer, tones and checks, so a loop frame is the approved sprite in another pose.
# In the game the frame should follow the DISTANCE travelled (one cycle = STRIDE pixels), so planted feet and tread links hold at any speed;
# the milliseconds below are for the preview GIFs and for a unit moving at the loop's own speed.
# Run: python3 -I move_loops.py OUTDIR SUBJECT [views]     SUBJECT = nu | dun | wu | che | deer | crab | gold | gold_<man>     (needs numpy, Pillow)
# gold_<man> (PX35) = one of the other eleven gold men (gold_men_render.py MEN) in the bell bearer's stomp: same legs, same timing; his head, motif and load ride on the body.
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from champ_render import sph, cap

# ===== CONFIG =====
CONFIG = {
    # --- guard types: the approved 卒's tread loop (guard_render.py: 6 frames, links travel 2 units per frame, 0.6 px rumble) ---
    # milliseconds per frame of the preview; in the game the frame follows distance (one frame = 1.88 px of travel)
    'GUARD_MS': 66,
    # --- deer: lateral-sequence walk scaled from the tiger machine's measured walk (Day and Jayne 2007: 1.45 s, duty 0.667)
    # by dynamic similarity (Alexander and Jayes 1983: equal Froude number = equal relative stride and duty factor):
    # stride = 1.06 leg lengths (the tiger's 36 px on 34 px legs), cycle time x sqrt(leg length ratio) ---
    'DEER_FRAMES': 12, 'DEER_DUTY': 0.667,
    # stride per cycle, model units. Similarity gives 26 (1.06 x the 24.4 unit front leg); 21 is used: the longest tested stride at which
    # the straight front leg still reaches both ends of its stance and every frame passes the approved sheet's single-pixel limit
    'DEER_STRIDE': 21.0,
    # cycle seconds: 1.45 x sqrt(20.0 px deer leg / 34 px tiger leg)
    'DEER_CYCLE_S': 1.11,
    # hoof lift in the swing; hip drop so the straight leg can reach its stance ends (1.22 units = exactly 1 px, so the body's pixels
    # stay the approved ones); body bob (0: a part-pixel bob re-samples the body and added single pixels)
    'DEER_LIFT': 2.5, 'DEER_DROP': 1.22, 'DEER_BOB': 0.0,
    # (the lower legs are drawn 0.3 units thicker in the walk than in the approved stand, 2.7 px against 2.2 px: slanted 2 px legs
    # break into single pixels and put 4 of 96 frames over the limit)
    # --- crab: walks SIDEWAYS (toward its own left) in two alternating sets of three legs; the pattern is the fiddler crab's
    # alternating rhythm (Barnes 1975), the duty factor, stride and cycle time are GUESSES (no measured timing found) ---
    'CRAB_FRAMES': 8, 'CRAB_DUTY': 0.625, 'CRAB_STRIDE': 16.0, 'CRAB_CYCLE_S': 0.48, 'CRAB_LIFT': 3.5, 'CRAB_BOB': 0.5,
    # --- gold man: a slow stiff-legged stomp (design: "slowly hunts", docs/BURNING-PALACE.md). Each short leg moves as one block.
    # Cycle time by dynamic similarity from a human walk (about 1.06 s on 0.9 m legs: general knowledge, NOT a measured plate)
    # x sqrt(2.05 m / 0.9 m); the stride is what the hip plates can cover, far shorter than a similar walk: a GUESS in that sense ---
    'GOLD_FRAMES': 12, 'GOLD_DUTY': 0.667, 'GOLD_STRIDE': 21.0, 'GOLD_CYCLE_S': 1.6, 'GOLD_LIFT': 4.0, 'GOLD_BOB': 1.0, 'GOLD_SWAY': 1.5,
}

def foot(u, D, T):
    # one foot along a cycle: on the ground sliding back T (stance, share D of the cycle), then lifted and carried forward (swing).
    # returns (offset along the travel direction, lift 0..1)
    u = u % 1.0
    if u < D: return T * (0.5 - u / D), 0.0
    w = (u - D) / (1 - D); return T * (-0.5 + w), math.sin(math.pi * w)

def ik(a, c, l1, l2, hint):
    # the joint between a and c for bone lengths l1, l2, bent toward the hint direction
    a, c, hint = np.array(a, float), np.array(c, float), np.array(hint, float)
    d = c - a; n = np.linalg.norm(d); u = d / n; n = min(n, l1 + l2 - 0.05)
    x = (l1 * l1 - l2 * l2 + n * n) / (2 * n); h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    p = hint - u * (hint @ u); p /= np.linalg.norm(p)
    return a + u * x + p * h

def shifted(part, v):
    name, f, mat, pat = part; v = np.array(v, float)
    return (name, lambda Q, f=f: f(Q - v), mat, (lambda Q, pat=pat: pat(Q - v)) if pat is not None else None)

def swap(parts, new):
    # replace parts by name, keeping their place in the list (and so their draw identity)
    return [(p[0],) + new[p[0]] if p[0] in new else p for p in parts]

# ---------- subjects: each returns (module, look, check name, frames, ms, model_at(phase), gait text, planted feet per frame) ----------
def guard(kind):
    import guard_types_render as G
    F = G.CONFIG['MOVE_FRAMES']
    per = G.CONFIG['LINK_GAP'] / G.CONFIG['LINK_STEP']
    txt = (f"links travel {G.CONFIG['LINK_STEP'] * G.CONFIG['SCALE']:.2f} px per frame, link spacing {G.CONFIG['LINK_GAP'] * G.CONFIG['SCALE']:.2f} px, "
           f"{F} frames = {F / per:.0f} whole link periods (loops cleanly; step under half the spacing, so it reads forward)")
    ok = (F / per) == int(F / per) and G.CONFIG['LINK_STEP'] < G.CONFIG['LINK_GAP'] / 2
    def check(k, g, M, r): return G.sheet_checks(kind, k, g, M, r)
    base = ('tread', 'wheel', 'axle', 'scythe', 'chassis', 'carbox', 'rail', 'dash', 'ram', 'lance', 'tall', 'apron')
    def model_at(ph):
        M = G.model(kind, phase=ph)
        # the chariot's driver stands at the top of the height limit: his rumble goes down from the standing height, never above it
        if kind == 'che': M['parts'] = [p if p[0].startswith(base) else shifted(p, (0, -G.CONFIG['RUMBLE'], 0)) for p in M['parts']]
        return M
    return G, 'zu', F, CONFIG['GUARD_MS'], model_at, check, txt, ok

def deer():
    import wanderer_render as W
    F, D, S = CONFIG['DEER_FRAMES'], CONFIG['DEER_DUTY'], CONFIG['DEER_STRIDE']; T = S * D
    offs = {('L', 'h'): 0.0, ('L', 'f'): 0.25, ('R', 'h'): 0.5, ('R', 'f'): 0.75}
    legs = ('fup', 'fknee', 'flow', 'fhoof', 'hup', 'hhock', 'hlow', 'hhoof')
    def model_at(ph):
        M = W.model(); bob = -CONFIG['DEER_DROP'] + CONFIG['DEER_BOB'] * math.cos(4 * math.pi * ph); new = {}
        for s, tag in ((1, 'L'), (-1, 'R')):
            dz, lf = foot(ph + offs[(tag, 'f')], D, T); lf *= CONFIG['DEER_LIFT']
            ft = (s * 4.0, 27.0 + bob, 8.5); fh = (s * 4.0, 2.6 + lf, 8.6 + dz); fk = tuple(ik(ft, fh, 12.52, 11.92, (0, 0, 1)))
            new['fup' + tag] = (cap(ft, fk, 2.6, 1.6), 'plate', None); new['fknee' + tag] = (sph(fk, 1.8), 'hub', None)
            new['flow' + tag] = (cap(fk, fh, 1.65, 1.45), 'plate', None)
            new['fhoof' + tag] = (cap(fh, (fh[0], fh[1] - 1.2, fh[2] + 1.4), 1.6, 1.4), 'core', None)
            dz, lh = foot(ph + offs[(tag, 'h')], D, T); lh *= CONFIG['DEER_LIFT']
            ht = (s * 4.6, 28.0 + bob, -11.5); hh = (s * 4.6, 2.6 + lh, -13.0 + dz); hk = tuple(ik(ht, hh, 13.6, 12.65, (0, 0, -1)))
            new['hup' + tag] = (cap(ht, hk, 3.4, 1.7), 'plate', None); new['hhock' + tag] = (sph(hk, 1.8), 'hub', None)
            new['hlow' + tag] = (cap(hk, hh, 1.65, 1.45), 'plate', None)
            new['hhoof' + tag] = (cap(hh, (hh[0], hh[1] - 1.2, hh[2] + 1.4), 1.6, 1.4), 'core', None)
        parts = [p if p[0][:-1] in legs else shifted(p, (0, bob, 0)) for p in M['parts']]
        return dict(parts=swap(parts, new), eyes=[])
    least = min(sum(1 for o in offs.values() if ((f / F + o) % 1.0) < D) for f in range(F))
    txt = (f"lateral-sequence walk, at least {least} hooves down in every frame; a planted hoof slides {S / F * W.CONFIG['SCALE']:.2f} px per frame = the body's advance "
           f"(stride {S * W.CONFIG['SCALE']:.1f} px per cycle); cycle {CONFIG['DEER_CYCLE_S']} s, duty {D} scaled from the measured tiger walk by dynamic similarity")
    def check(k, g, M, r): return W.sheet_checks('deer', k, g)
    return W, 'awake', F, int(round(1000 * CONFIG['DEER_CYCLE_S'] / F)), model_at, check, txt, least >= 2

def crab():
    import crab_render as C
    F, D, S = CONFIG['CRAB_FRAMES'], CONFIG['CRAB_DUTY'], CONFIG['CRAB_STRIDE']; T = S * D
    # two sets of three: left front, right middle, left back against right front, left middle, right back
    off = lambda tag, i: 0.0 if (tag == 'L') == (i != 1) else 0.5
    def model_at(ph):
        M = C.model(); bob = CONFIG['CRAB_BOB'] * math.cos(4 * math.pi * ph); new = {}
        for s, tag in ((1, 'L'), (-1, 'R')):
            for i, zz in enumerate((-9.0, 0.0, 9.0)):
                dx, lf = foot(ph + off(tag, i), D, T); lf *= CONFIG['CRAB_LIFT']
                hip = (s * 16.5, 13.0 + bob, zz * 0.9); ft = (s * 33.0 + dx, 1.6 + lf, zz * 1.75); an = (ft[0], 7.0 + lf, ft[2])
                l1 = math.dist((s * 16.5, 13.0, zz * 0.9), (s * 27.0, 20.5, zz * 1.45)); l2 = math.dist((s * 27.0, 20.5, zz * 1.45), (s * 33.0, 7.0, zz * 1.75))
                kn = tuple(ik(hip, an, l1, l2, (0, 1, 0))); n = '%s%d' % (tag, i)
                new['legup' + n] = (cap(hip, kn, 3.0, 2.5), 'plate', C.rings(hip, kn, 4.0, 1.0, 'inlay')); new['legknee' + n] = (sph(kn, 2.9), 'hub', None)
                new['leglow' + n] = (cap(kn, an, 2.4, 1.7), 'plate', None); new['legtip' + n] = (cap(an, ft, 1.7, 0.6), 'edge', None)
        parts = [p if p[0].startswith('leg') else shifted(p, (0, bob, 0)) for p in M['parts']]
        return dict(parts=swap(parts, new), eyes=[])
    least = min(sum(1 for tag in 'LR' for i in range(3) if ((f / F + off(tag, i)) % 1.0) < D) for f in range(F))
    txt = (f"sideways walk toward its own left, two sets of three legs in turn, at least {least} of 6 points down in every frame; a planted point slides "
           f"{S / F * C.CONFIG['SCALE']:.2f} px per frame = the body's advance (stride {S * C.CONFIG['SCALE']:.1f} px per cycle); pattern after the fiddler crab (Barnes 1975); "
           f"cycle {CONFIG['CRAB_CYCLE_S']} s, duty {D} and stride are GUESSES")
    def check(k, g, M, r): return C.sheet_checks('crab', k, g)
    return C, 'awake', F, int(round(1000 * CONFIG['CRAB_CYCLE_S'] / F)), model_at, check, txt, least >= 3

def gold(man=None):
    import gold_render as G
    if man: import gold_men_render as GM
    F, D, S = CONFIG['GOLD_FRAMES'], CONFIG['GOLD_DUTY'], CONFIG['GOLD_STRIDE']; T = S * D
    legs = ('boot', 'toecap', 'heel', 'ankle', 'shin', 'greave', 'greaveridge', 'knee', 'kneeboss', 'kneepin', 'thigh')
    offs = {'L': 0.0, 'R': 0.5}
    def model_at(ph):
        M = GM.model(man) if man else G.model(); parts = []
        # the body dips at each footfall and leans over the leg that carries it
        bob = -CONFIG['GOLD_BOB'] * abs(math.cos(2 * math.pi * ph)); sway = CONFIG['GOLD_SWAY'] * math.sin(2 * math.pi * (ph + D / 2))
        for p in M['parts']:
            if p[0][:-1] in legs and p[0][-1] in 'LR':
                dz, lf = foot(ph + offs[p[0][-1]], D, T); parts.append(shifted(p, (0, lf * CONFIG['GOLD_LIFT'], dz)))
            else: parts.append(shifted(p, (sway, bob, 0)))
        return dict(parts=parts, eyes=[])
    least = min(sum(1 for o in offs.values() if ((f / F + o) % 1.0) < D) for f in range(F))
    txt = (f"stiff-legged stomp, each leg one block, at least {least} foot down in every frame; a planted foot slides {S / F * G.CONFIG['SCALE']:.2f} px per frame = the body's advance "
           f"(stride {S * G.CONFIG['SCALE']:.1f} px per cycle); cycle {CONFIG['GOLD_CYCLE_S']} s scaled from a human walk by dynamic similarity (human figures not from a measured plate); the stride is a GUESS")
    def check(k, g, M, r): return G.sheet_checks(man or 'awake', k, g)
    return G, 'awake', F, int(round(1000 * CONFIG['GOLD_CYCLE_S'] / F)), model_at, check, txt, least >= 1

SUBJECTS = {'nu': lambda: guard('nu'), 'dun': lambda: guard('dun'), 'wu': lambda: guard('wu'), 'che': lambda: guard('che'), 'deer': deer, 'crab': crab, 'gold': gold}
# the other eleven gold men, by their MEN names in gold_men_render.py
GOLD_MEN = ('drum', 'chime', 'axe', 'ding', 'lamp', 'sword', 'jie', 'mirror', 'ji', 'sheng', 'chain')
SUBJECTS.update({'gold_' + n: (lambda n=n: gold(n)) for n in GOLD_MEN})

def gif(frames, path, ms, scale, bg=(150, 84, 72, 255)):
    out = []
    for fr in frames:
        im = Image.new('RGBA', (fr.shape[1], fr.shape[0]), bg); im.alpha_composite(Image.fromarray(fr))
        out.append(im.resize((im.width * scale, im.height * scale), Image.NEAREST).convert('P', palette=Image.ADAPTIVE, colors=128))
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0)

def main(out, subject, views=None):
    mod, look, F, ms, model_at, check, txt, gait_ok = SUBJECTS[subject]()
    out = os.path.join(out, subject); os.makedirs(out, exist_ok=True); N = mod.CONFIG['FRAME']
    views = views or list(range(8)); sheet = np.full((N * len(views), N * F), -1, int); bad = 0; names = None
    for f in range(F):
        M = model_at(f / F)
        for i, k in enumerate(views):
            r = mod.render(M, 45 * k); g, names = mod.compose(M, r, look); sheet[i * N:(i + 1) * N, f * N:(f + 1) * N] = g
            line, nb = check(k, g, M, r)
            if nb: bad += 1; print(f'frame {f}: ' + line, flush=True)
    total = F * len(views)
    print(('PASS ' if not bad else 'FAIL ') + f"{subject} move frames: {total - bad} of {total} pass the approved sheet's checks ({F} frames x {len(views)} directions)")
    print(('PASS ' if gait_ok else 'FAIL ') + f"{subject} gait: {txt}; {ms} ms per frame in the preview")
    np.save(os.path.join(out, f'{subject}_move_grid.npy'), sheet); open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(names))
    png = mod.to_png(sheet, names); Image.fromarray(png).save(os.path.join(out, f'{subject}_move_{len(views)}dir_1x.png'))
    cell = lambda i, f: png[i * N:(i + 1) * N, f * N:(f + 1) * N]
    if len(views) == 8:
        sc = 2 if N > 128 else 4
        gif([cell(2, f) for f in range(F)], os.path.join(out, f'{subject}-move-east-{sc}x.gif'), ms, sc)
        # all 8 directions in two rows of four, in the display order south, south-east, ... south-west
        sc2 = 1 if N > 128 else 2
        gif([np.vstack([np.hstack([cell(i, f) for i in row]) for row in ((0, 1, 2, 3), (4, 5, 6, 7))]) for f in range(F)], os.path.join(out, f'{subject}-move-8dir-{sc2}x.gif'), ms, sc2)
    ok = (bad == 0) and gait_ok
    print(f"MOVE CHECKS {int(bad == 0) + int(gait_ok)} of 2 PASS")
    return ok

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    sys.exit(0 if main(sys.argv[1], sys.argv[2], v) else 1)
