# Qin Chibi Court: the other eleven gold men (十二金人), built from the approved bell bearer (gold_render.py, approved 30 Nov 17:07; not edited).
# Owner 30 Nov 21:13: "accept the shared body with a new head, chest motif and load per man". So each man keeps the approved body, armour,
# tones and renderer and gets his own HEAD, chest MOTIF and LOAD (what the two fists carry). A man is DATA: one head, one motif, one load.
# Run: python3 -I gold_men_render.py OUTDIR [views|all] [name,name|all] [awake|asleep]     (needs numpy, Pillow, gold_render.py and champ_render.py beside it)
# asleep (PX35) = the same men through the approved statue's patina ramps (gold_render LOOKS 'asleep'); files gold_<name>_asleep_*; the awake files keep their names.
# Line-up of the twelve from the saved grids: python3 -I gold_men_render.py OUTDIR lineup [awake|asleep] [round tag]
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gold_render as G
from champ_render import sph, ell, cap, box

# ===== CONFIG =====
CONFIG = {
    # Owner decision 30 Nov 21:13 (shared body accepted): the guard types' rule "15 % of the outline differs" does not apply to the gold men.
    # Their rule: no two men share a head, a motif or a load (checked on the data), and in the south and east views at least this share
    # of the pixels of two men differs (colour or coverage, over the joined area), percent
    'PIXEL_DIFF_MIN': 12,
}
HEAD_C = np.array([0.0, 160.0, 2.0])
def hd(f):
    # head parts are enlarged about the neck exactly like the approved head (gold_render CONFIG HEAD_K)
    k = G.CONFIG['HEAD_K']
    return lambda Q: f((Q - HEAD_C) / k + HEAD_C) * k
def P(name, f, mat, pat=None): return (name, f, mat, pat)
def LR(name, mk, mat):
    return [P(name + t, mk(s), mat) for s, t in ((1, 'L'), (-1, 'R'))]
FL = (58, 76, 15); FR = (-58, 76, 15)
# the approved parts each slot replaces
SLOT = {'head': ('beard', 'moustache', 'cap', 'capline', 'crown', 'hairpin'), 'motif': ('mirror',), 'left': ('bell',), 'right': ('beam',)}
LOOP = ('bellloop', 'bellcrown')

# ---------- heads: (approved head parts to drop, approved parts to keep, new parts) ----------
def h_spike():
    # clean-shaven, round lacquer helmet, gold brow band, cheek flaps, a spike
    return SLOT['head'], (), [P('helm', hd(ell((0, 181.5, 1), (16.2, 10.5, 15.6))), 'core'), P('helmband', hd(G.disc((0, 184, 2), 16.4, 1.5)), 'hub'),
        *LR('helmflap', lambda s: hd(ell((s * 14.8, 168.5, 3.5), (3.0, 9.0, 7.0))), 'core'),
        P('helmspike', hd(cap((0, 191, 1), (0, 202, 1), 3.2, 1.2)), 'hub'), P('chinstrap', hd(cap((-11.5, 160.5, 11), (11.5, 160.5, 11), 1.5)), 'hub')]
def h_topknot():
    # bare head, a high hair knot with a silver pin, a long drooping moustache
    return SLOT['head'], (), [P('hair', hd(ell((0, 183, -2), (15.0, 8.0, 14.0))), 'core'), P('knot', hd(sph((0, 194, -3), 6.5)), 'core'),
        P('knotpin', hd(cap((-9.5, 194, -3), (9.5, 194, -3), 1.1)), 'edge'), P('knotband', hd(G.disc((0, 189.5, -3), 5.0, 1.0)), 'hub'),
        *LR('droop', lambda s: hd(cap((s * 1.2, 167, 18.2), (s * 11.0, 157.5, 14.5), 1.7, 0.9)), 'core')]
def h_horned():
    # bronze helmet with two gold horns, a nasal bar and a ringed jaw guard (a beast mask)
    return SLOT['head'], (), [P('helm', hd(ell((0, 182, 1), (16.4, 10.8, 15.8))), 'plate'), P('helmband', hd(G.disc((0, 183.5, 2), 16.6, 1.4)), 'inlay'),
        *LR('horn', lambda s: hd(cap((s * 10.0, 188, 2), (s * 18.0, 198.5, 5), 3.6, 1.0)), 'hub'),
        P('nasal', hd(cap((0, 186, 16.2), (0, 173, 19.6), 1.7)), 'hub'),
        P('jawguard', hd(box((0, 162.5, 15.5), (9.5, 4.6, 3.0), 1.6)), 'core', lambda Q: np.where(np.mod(Q[:, 0], 4.0) < 1.2, 'plate', '').astype(object))]
def h_bald():
    # shaved head with a small back bun, a fire-red brow band and a round beard
    return SLOT['head'], (), [P('bun', hd(sph((0, 194.5, -3), 5.8)), 'core'), P('headband', hd(G.disc((0, 182.5, 2.5), 15.6, 1.6)), 'eye'), P('bandknot', hd(sph((0, 182.5, -13.5), 3.0)), 'eye'),
        P('roundbeard', hd(ell((0, 158.5, 13.5), (10.0, 7.5, 6.0))), 'core'), *LR('droop', lambda s: hd(cap((s * 1.2, 167, 18.2), (s * 8.0, 163.5, 15.5), 1.7, 1.1)), 'core')]
def h_tallhat():
    # a tall lacquer hat with a gold band and a gold top
    return SLOT['head'], (), [P('hat', hd(cap((0, 186, 1), (0, 198, 1), 10.5, 8.5)), 'core'), P('hatband', hd(G.disc((0, 187, 1), 11.0, 1.3)), 'hub'),
        P('hattop', hd(G.disc((0, 199, 1), 8.8, 0.9)), 'hub'), *LR('droop', lambda s: hd(cap((s * 1.2, 167, 18.2), (s * 9.5, 164.2, 14.8), 1.8, 1.0)), 'core')]
def h_comb():
    # bronze helmet with a tall gold comb running front to back
    return SLOT['head'], (), [P('helm', hd(ell((0, 182, 1), (16.2, 10.6, 15.6))), 'plate'), P('helmband', hd(G.disc((0, 183.5, 2), 16.5, 1.4)), 'hub'),
        P('comb', hd(box((0, 194.0, 0), (1.8, 4.6, 13.5), 1.3)), 'hub'), *LR('helmflap', lambda s: hd(ell((s * 14.8, 169, 3), (2.8, 8.0, 6.5))), 'plate')]
def h_winged():
    # an official's lacquer cap with two flat wings and a gold knob; keeps the approved moustache
    return ('beard', 'cap', 'capline', 'crown', 'hairpin'), (), [P('offcap', hd(cap((0, 187, 1), (0, 191.5, 1), 10.5, 9.5)), 'core'),
        P('offband', hd(G.disc((0, 187.6, 1), 11.0, 1.0)), 'hub'), *LR('wing', lambda s: hd(box((s * 18.0, 190.5, 0), (7.5, 1.2, 3.6), 0.8)), 'core'),
        P('offknob', hd(sph((0, 194.5, 1), 2.8)), 'hub')]
def h_hood():
    # a lacquer hood over the head and neck with a coal jewel on the brow, no beard
    return SLOT['head'], (), [P('hood', hd(ell((0, 181.5, -2.5), (17.6, 18.0, 16.5))), 'wood'), P('hoodrim', hd(G.disc((0, 186.5, 6), 13.0, 1.2)), 'hub'),
        P('jewel', hd(sph((0, 186.5, 17.6), 2.4)), 'eye')]
def h_plume():
    # bronze helmet with a fire-red horsehair plume swept back
    return SLOT['head'], (), [P('helm', hd(ell((0, 182, 1), (16.2, 10.6, 15.6))), 'plate'), P('helmband', hd(G.disc((0, 183.5, 2), 16.5, 1.4)), 'hub'),
        P('plumebase', hd(cap((0, 190.5, 0), (0, 194.5, -1), 3.2)), 'hub'), P('plume', hd(cap((0, 196, -2), (0, 190, -18), 4.6, 2.2)), 'eye'),
        *LR('droop', lambda s: hd(cap((s * 1.2, 167, 18.2), (s * 9.5, 164.2, 14.8), 1.8, 1.0)), 'core')]
def h_knobcap():
    # the approved square beard and moustache under a small round cap with a big gold knob
    return ('cap', 'capline', 'crown', 'hairpin'), (), [P('roundcap', hd(cap((0, 186.5, 1), (0, 190.5, 1), 11.5, 10.0)), 'core'),
        P('roundband', hd(G.disc((0, 187.2, 1), 12.0, 1.0)), 'hub'), P('capknob', hd(sph((0, 195.0, 1), 4.2)), 'hub')]
def h_mask():
    # a lacquer helmet with a bronze knob and a ringed lower-face mask: only the eyes show
    return SLOT['head'], (), [P('helm', hd(ell((0, 182, 1), (16.4, 10.8, 15.8))), 'core'), P('helmband', hd(G.disc((0, 183.5, 2), 16.6, 1.4)), 'plate'),
        P('mask', hd(box((0, 165.5, 16.0), (10.8, 6.2, 3.0), 2.0)), 'core', lambda Q: np.where(np.mod(Q[:, 1], 3.2) < 1.1, 'plate', '').astype(object)),
        P('maskpin', hd(sph((0, 166, 20.0), 1.8)), 'hub'), P('helmknob', hd(sph((0, 195.0, 1), 3.4)), 'plate')]

# ---------- chest motifs (in place of the approved round mirror) ----------
C0 = (0, 134, 24.5)
def m_square(): return [P('motif', box(C0, (9.5, 9.5, 2.5), 1.5), 'hub'), P('motifin', box((0, 134, 26), (6, 6, 2), 1.0), 'core'), P('motifpin', sph((0, 134, 28.6), 2.6), 'eye')]
def m_crescent(): return [P('motif', ell((0, 134, 24.5), (11.5, 11.5, 3.2)), 'hub'), P('motifin', ell((0, 138.5, 25.6), (9.0, 8.5, 3.0)), 'core')]
def m_beast(): return [P('motif', box((0, 134, 24.2), (11, 8.5, 2.6), 2.5), 'hub'), *LR('motifeye', lambda s: sph((s * 5.0, 136, 27.4), 2.2), 'eye'),
                       P('motifjaw', box((0, 129, 26.6), (7.0, 1.4, 1.4), 0.6), 'core')]
def m_ring(): return [P('motif', ell((0, 134, 24.0), (11.5, 11.5, 3.4)), 'hub'), P('motifin', ell((0, 134, 25.4), (7.0, 7.0, 3.2)), 'core'), P('motifpin', sph((0, 134, 27.6), 3.2), 'hub')]
def m_flame(): return [P('motif', cap((0, 127, 25.0), (0, 142, 25.0), 6.5, 1.5), 'eye'), P('motifbase', box((0, 125.5, 25.0), (8.5, 1.6, 2.4), 0.8), 'hub')]
def m_diamond(): return [P('motif', cap((0, 124, 24.6), (0, 134, 25.2), 0.8, 8.0), 'hub'), P('motif2', cap((0, 134, 25.2), (0, 144, 24.6), 8.0, 0.8), 'hub'), P('motifpin', sph((0, 134, 29.5), 2.6), 'core')]
def m_bars(): return [P('motifbar%d' % i, box((0, yy, 25.2), (10.5, 1.8, 2.2), 0.9), 'hub') for i, yy in enumerate((128.0, 134.0, 140.0))]
def m_sun(): return [P('motif', ell((0, 134, 24.6), (6.5, 6.5, 3.4)), 'edge'), *[P('motifray%d' % i, cap((0, 134, 25.0), (12.5 * np.cos(a), 134 + 12.5 * np.sin(a), 24.2), 1.5, 0.6), 'hub')
                 for i, a in enumerate(np.arange(8) * np.pi / 4)]]
def m_studs(): return [P('motifstud%d' % i, sph((xx, yy, 24.6 if xx else 26.2), 3.4), 'hub') for i, (xx, yy) in enumerate(((0, 140), (-7.5, 130), (7.5, 130)))]
def m_cross(): return [P('motif', box((0, 134, 25.0), (10.5, 2.4, 2.4), 1.0), 'hub'), P('motif2', box((0, 134, 25.0), (2.4, 10.5, 2.4), 1.0), 'hub'), P('motifpin', sph((0, 134, 28.0), 2.8), 'eye')]
def m_links(): return [P('motif', ell((-5.0, 134, 24.8), (7.0, 7.0, 2.6)), 'hub'), P('motifin', ell((-5.0, 134, 26.0), (4.0, 4.0, 2.4)), 'core'),
                       P('motif2', ell((5.0, 134, 25.6), (7.0, 7.0, 2.6)), 'hub'), P('motif2in', ell((5.0, 134, 26.8), (4.0, 4.0, 2.4)), 'core')]

# ---------- loads: (approved load parts to keep, new parts). Left fist FL, right fist FR ----------
HANG = (FL[0] + 2, 40.0, FL[2] + 2)
def staff(top): return ((FR[0] - 1, 5.0, FR[2] + 3), (FR[0] - 1, top, FR[2] + 5))
def l_drum():
    m0 = (FR[0] - 1, 62.0, FR[2] + 6); m1 = (FR[0] - 16, 176.0, FR[2] - 12)
    return LOOP, [P('drum', ell(HANG, (21, 21, 16)), 'wood', G.rings((0, 0, -30), (0, 0, 30), 9.0, 1.8, 'hub')), P('drumhead', ell((HANG[0], 40, HANG[2] + 13.5), (15.5, 15.5, 3.4)), 'plate'),
        P('drumboss', sph((HANG[0], 40, HANG[2] + 17), 3.2), 'hub'), P('mallet', cap(m0, m1, 3.6), 'wood', G.rings(m0, m1, 19.0, 3.0, 'hub')),
        P('mallethead', ell((m1[0], m1[1] + 5, m1[2]), (11, 9, 11)), 'hub')]
def l_chime():
    # a stone chime (磬) on the loop, a short hammer
    a = (HANG[0] - 15, 40, HANG[2]); b = (HANG[0], 53, HANG[2]); c = (HANG[0] + 17, 30, HANG[2])
    h0 = (FR[0] - 1, 64, FR[2] + 5); h1 = (FR[0] - 1, 108, FR[2] + 7)
    return LOOP, [P('chimea', cap(a, b, 5.5), 'edge'), P('chimeb', cap(b, c, 5.5), 'edge'), P('chimehole', sph((b[0], b[1] + 1.5, b[2] + 4.5), 1.8), 'core'),
        P('hammer', cap(h0, h1, 3.0), 'wood', G.rings(h0, h1, 14.0, 2.4, 'hub')), P('hammerhead', box((h1[0], h1[1] + 4, h1[2]), (5.0, 5.0, 9.0), 1.5), 'plate')]
def l_axe():
    # a great axe (钺) upright in the right fist, a shackle ring on the loop
    s0, s1 = staff(152.0)
    return LOOP, [P('haft', cap(s0, s1, 4.2), 'wood', G.rings(s0, s1, 21.0, 3.0, 'hub')), P('axeblade', ell((s1[0] - 15, 138, s1[2]), (14.0, 18.0, 2.8)), 'edge'),
        P('axesocket', ell((s1[0], 138, s1[2]), (6.0, 9.0, 6.0)), 'hub'), P('axecap', sph((s1[0], 156, s1[2]), 5.0), 'hub'),
        P('shackle', ell((HANG[0], 46, HANG[2]), (11.5, 11.5, 3.2)), 'core'), P('shacklein', ell((HANG[0], 46, HANG[2]), (6.5, 6.5, 4.4)), 'hub')]
def l_ding():
    # a tripod cauldron (鼎) with glowing coals on the loop, a long ladle
    s0 = (FR[0] - 1, 60, FR[2] + 5); s1 = (FR[0] - 1, 132, FR[2] + 7)
    legs = [P('dingleg%d' % i, cap((HANG[0] + dx, 30, HANG[2] + dz), (HANG[0] + dx * 1.25, 12, HANG[2] + dz * 1.25), 3.2, 2.2), 'plate') for i, (dx, dz) in enumerate(((-11, 6), (11, 6), (0, -12)))]
    return LOOP, [P('ding', ell((HANG[0], 40, HANG[2]), (18, 14, 18)), 'plate', G.rings((0, 26, 0), (0, 54, 0), 7.0, 1.4, 'inlay')), P('dingrim', G.disc((HANG[0], 51, HANG[2]), 18.6, 1.7), 'hub'),
        P('dingcoal', ell((HANG[0], 53, HANG[2]), (13.5, 2.4, 13.5)), 'eye'), *legs,
        P('ladle', cap(s0, s1, 2.8), 'wood', G.rings(s0, s1, 16.0, 2.4, 'hub')), P('ladlebowl', ell((s1[0], s1[1] + 6, s1[2] + 2), (7.5, 6.0, 7.5)), 'hub')]
def l_lamp():
    # a caged lamp with a fire body on the loop, a hooked lamp staff
    s0, s1 = staff(150.0)
    return LOOP, [P('lamp', cap((HANG[0], 30, HANG[2]), (HANG[0], 50, HANG[2]), 11.0), 'eye', G.rings((0, 18, 0), (0, 62, 0), 7.0, 1.6, 'core')),
        P('lamptop', ell((HANG[0], 58, HANG[2]), (13.0, 3.6, 13.0)), 'hub'), P('lampfoot', ell((HANG[0], 21, HANG[2]), (11.5, 3.2, 11.5)), 'hub'),
        P('lampstaff', cap(s0, s1, 3.2), 'wood', G.rings(s0, s1, 21.0, 3.0, 'hub')), P('lamphook', cap(s1, (s1[0] + 12, s1[1] + 8, s1[2]), 2.6, 1.6), 'hub'),
        P('lamphooktip', cap((s1[0] + 12, s1[1] + 8, s1[2]), (s1[0] + 14, s1[1] - 4, s1[2]), 1.8, 0.8), 'hub')]
def l_sword():
    # a great sword point-down under the right fist, a round shield on the left arm
    g = (FR[0] - 1, 72, FR[2] + 8)
    return (), [P('swordblade', cap((g[0], 66, g[2]), (g[0], 6, g[2] + 2), 6.0, 1.6), 'edge'), P('swordguard', box((g[0], 69, g[2]), (11.0, 2.4, 3.4), 1.2), 'hub'),
        P('swordgrip', cap((g[0], 86, g[2] - 2), (g[0], 104, g[2] - 3), 3.0), 'wood'), P('swordpommel', sph((g[0], 108, g[2] - 3), 4.6), 'hub'),
        P('shield', ell((FL[0] + 4, 78, FL[2] + 13), (22.0, 22.0, 4.2)), 'plate', G.rings((FL[0] + 4, 78, 0), (FL[0] + 40, 78, 0), 7.0, 1.4, 'inlay')),
        P('shieldrim', ell((FL[0] + 4, 78, FL[2] + 12), (23.6, 23.6, 3.0)), 'hub'), P('shieldboss', sph((FL[0] + 4, 78, FL[2] + 17.5), 5.0), 'hub')]
def l_jie():
    # the envoy's staff (节) with three fire-red yak tails, a gold tiger tally in the left fist
    s0, s1 = staff(172.0)
    return (), [P('jie', cap(s0, s1, 3.0), 'wood', G.rings(s0, s1, 23.0, 2.6, 'hub')), *[P('jietail%d' % i, ell((s1[0], yy, s1[2]), (7.5, 6.0, 7.5)), 'eye') for i, yy in enumerate((166.0, 150.0, 134.0))],
        P('jietop', sph((s1[0], 176, s1[2]), 3.6), 'hub'), P('tally', ell((FL[0], 66, FL[2] + 11), (10.0, 5.5, 4.5)), 'hub'), P('tallyhead', sph((FL[0] + 9, 69, FL[2] + 12), 4.0), 'hub')]
def l_mirror():
    # a great silver mirror held up in front on the left fist, the right fist empty
    c = (FL[0] - 2, 100, FL[2] + 15)
    return (), [P('bigmirror', ell(c, (19.0, 19.0, 3.4)), 'edge'), P('bigmirrorrim', ell((c[0], c[1], c[2] - 1.2), (21.0, 21.0, 3.0)), 'hub'),
        P('bigmirrorpin', sph((c[0], c[1], c[2] + 3.4), 3.0), 'hub'), P('mirrorgrip', cap((FL[0], 80, FL[2] + 8), (c[0], 84, c[2] - 2), 3.2), 'wood')]
def l_ji():
    # a halberd (戟): spear point and a side blade, a small buckler on the left arm
    s0, s1 = staff(186.0)
    return (), [P('ji', cap(s0, s1, 3.0), 'wood', G.rings(s0, s1, 23.0, 2.6, 'hub')), P('jitip', cap(s1, (s1[0], 204, s1[2]), 3.4, 0.5), 'edge'),
        P('jiblade', cap((s1[0], 180, s1[2]), (s1[0] - 17, 188, s1[2]), 4.0, 0.9), 'edge'), P('jisocket', ell((s1[0], 182, s1[2]), (4.6, 6.0, 4.6)), 'hub'),
        P('buckler', ell((FL[0] + 6, 84, FL[2] + 8), (13.0, 13.0, 3.6)), 'core'), P('bucklerboss', sph((FL[0] + 6, 84, FL[2] + 12), 4.4), 'hub')]
def l_sheng():
    # the standard measure (方升) on the loop and a bronze weight (权) on a chain: the First Emperor's unified measures
    w0 = (FR[0], 66, FR[2] + 2); w1 = (FR[0], 42, FR[2] + 4)
    return LOOP, [P('sheng', box((HANG[0], 40, HANG[2]), (14.5, 11.0, 14.5), 1.6), 'plate', G.rings((0, 29, 0), (0, 51, 0), 22.0, 2.0, 'hub')),
        P('shengin', box((HANG[0], 50.5, HANG[2]), (11.0, 1.6, 11.0), 0.8), 'core'), P('shenghandle', cap((HANG[0] + 14, 40, HANG[2]), (HANG[0] + 24, 40, HANG[2]), 2.8), 'plate'),
        P('quanchain', cap(w0, w1, 2.0), 'core', G.rings(w0, w1, 5.0, 2.0, 'hub')), P('quan', ell((w1[0], 29, w1[2]), (11.5, 12.5, 11.5)), 'core'),
        P('quanband', G.disc((w1[0], 29, w1[2]), 12.0, 1.6), 'hub'), P('quanknob', sph((w1[0], 42.5, w1[2]), 3.6), 'hub')]
def l_chain():
    # a heavy chain from the right fist over the shoulder and down the back, a great hook on the loop
    a = (FR[0], 80, FR[2] + 8); b = (FR[0] + 8, 172, 6); c = (FR[0] + 16, 118, -30)
    return LOOP, [P('chaina', cap(a, b, 3.6), 'core', G.rings(a, b, 7.0, 3.0, 'hub')), P('chainb', cap(b, c, 3.6), 'core', G.rings(b, c, 7.0, 3.0, 'hub')),
        P('chainend', sph(c, 5.0), 'hub'), P('hook', cap((HANG[0], 56, HANG[2]), (HANG[0], 30, HANG[2]), 3.6), 'edge'),
        P('hookbend', cap((HANG[0], 30, HANG[2]), (HANG[0] - 12, 24, HANG[2]), 3.4, 2.4), 'edge'), P('hooktip', cap((HANG[0] - 12, 24, HANG[2]), (HANG[0] - 15, 40, HANG[2]), 2.4, 0.6), 'edge')]

# name: (what he bears, head, motif, load). The approved bell bearer is the twelfth (crown and beard, round mirror, bell and beam).
MEN = {
    'drum':   ('鼓 drum', h_spike, m_square, l_drum),
    'chime':  ('磬 stone chime', h_topknot, m_crescent, l_chime),
    'axe':    ('钺 great axe', h_horned, m_beast, l_axe),
    'ding':   ('鼎 cauldron', h_bald, m_ring, l_ding),
    'lamp':   ('灯 lamp', h_tallhat, m_flame, l_lamp),
    'sword':  ('剑 sword and shield', h_comb, m_diamond, l_sword),
    'jie':    ('节 envoy staff and tiger tally', h_winged, m_bars, l_jie),
    'mirror': ('镜 great mirror', h_hood, m_sun, l_mirror),
    'ji':     ('戟 halberd', h_plume, m_studs, l_ji),
    'sheng':  ('升 measure and weight', h_knobcap, m_cross, l_sheng),
    'chain':  ('锁 chain and hook', h_mask, m_links, l_chain),
}

def model(name):
    _, hf, mf, lf = MEN[name]
    hdrop, hkeep, hadd = hf(); lkeep, ladd = lf()
    drop = tuple(hdrop) + SLOT['motif'] + SLOT['left'] + SLOT['right']; keep = tuple(hkeep) + tuple(lkeep)
    parts = [p for p in G.model()['parts'] if (keep and p[0].startswith(keep)) or not p[0].startswith(drop)]
    return dict(parts=parts + hadd + mf() + ladd, eyes=[])

def lineup(out, look='awake', rnd='r1'):
    # the approved bell bearer first, then the eleven in MEN order; south, east and north views at 2x on the hall floor tone
    N = G.CONFIG['FRAME']; tag = '' if look == 'awake' else '_' + look; pal = open(os.path.join(out, 'palette.txt')).read().split('\n')
    grids = [np.load(os.path.join(os.path.dirname(os.path.abspath(out)), 'px27', f'goldman_{look}_grid.npy'))] + [np.load(os.path.join(out, f'gold_{n}{tag}_grid.npy')) for n in MEN]
    for v, vn in ((0, 'south'), (2, 'east'), (4, 'north')):
        rows = [np.hstack([g[:, v * N:(v + 1) * N] for g in grids[i:i + 6]]) for i in (0, 6)]
        png = G.to_png(np.vstack(rows), pal); im = Image.new('RGBA', (png.shape[1], png.shape[0]), (150, 84, 72, 255)); im.alpha_composite(Image.fromarray(png))
        im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.path.join(out, f'twelve-gold-men{tag.replace("_", "-")}-{vn}-{rnd}-2x.png'))
    return True

def main(out, views=None, names=None, look='awake'):
    os.makedirs(out, exist_ok=True); N = G.CONFIG['FRAME']; tag = '' if look == 'awake' else '_' + look
    views = views or list(range(8)); names = names or list(MEN); fails = 0; total = 0; pal = None; grids = {}
    for name in names:
        M = model(name); sheet = np.full((N, N * len(views)), -1, int)
        for i, k in enumerate(views):
            g, pal = G.compose(M, G.render(M, 45 * k), look); sheet[:, i * N:(i + 1) * N] = g
            line, nb = G.sheet_checks(name + tag, k, g); print(line, flush=True); fails += 1 if nb else 0; total += 1
        Image.fromarray(G.to_png(sheet, pal)).save(os.path.join(out, f'gold_{name}{tag}_{len(views)}dir_1x.png'))
        np.save(os.path.join(out, f'gold_{name}{tag}_grid.npy'), sheet.astype(np.int16)); grids[name] = sheet
    # no two men share a head, a motif or a load (the approved bell bearer has his own three)
    for slot in (1, 2, 3):
        used = [MEN[n][slot].__name__ for n in MEN]; ok = len(set(used)) == len(used)
        print(('PASS ' if ok else 'FAIL ') + f"{('head', 'motif', 'load')[slot - 1]}: {len(set(used))} different among {len(used)} men"); fails += 0 if ok else 1; total += 1
    ref = os.path.join(os.path.dirname(os.path.abspath(out)), 'px27', f'goldman_{look}_grid.npy')
    if len(views) == 8:
        if os.path.exists(ref): grids = dict(bell=np.load(ref), **grids)
        ks = list(grids); low = (101, ''); bad = []
        for a in range(len(ks)):
            for b in range(a + 1, len(ks)):
                d = []
                for v in (0, 2):
                    ga = grids[ks[a]][:, v * N:(v + 1) * N]; gb = grids[ks[b]][:, v * N:(v + 1) * N]
                    d.append(100 * (ga != gb).sum() / ((ga >= 0) | (gb >= 0)).sum())
                if min(d) < low[0]: low = (min(d), f'{ks[a]} and {ks[b]}')
                if min(d) < CONFIG['PIXEL_DIFF_MIN']: bad.append(f'{ks[a]} vs {ks[b]} {min(d):.0f}%')
        npair = len(ks) * (len(ks) - 1) // 2
        print(('PASS ' if not bad else 'FAIL ') + f"pixels: {npair - len(bad)} of {npair} pairs differ in at least {CONFIG['PIXEL_DIFF_MIN']}% of their pixels in the south and east views; "
              f"closest pair {low[1]} at {low[0]:.0f}%" + ('' if not bad else '  <- ' + ', '.join(bad)))
        fails += 0 if not bad else 1; total += 1
    open(os.path.join(out, 'palette.txt'), 'w').write('\n'.join(pal))
    print(f"CHECKS {total - fails} of {total} PASS")
    return fails == 0

if __name__ == '__main__':
    v = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] not in ('all', 'lineup') else None
    if len(sys.argv) > 2 and sys.argv[2] == 'lineup': sys.exit(0 if lineup(sys.argv[1], *sys.argv[3:5]) else 1)
    nm = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] != 'all' else None
    sys.exit(0 if main(sys.argv[1], v, nm, sys.argv[4] if len(sys.argv) > 4 else 'awake') else 1)
