# PX36 follow-up (1 Dec): the axe man's shackle swings 1.9 px in his walk (min 2.0). COPY route: move_loops.py and gold_men_render.py are not edited.
# The shackle ring is drawn taller (an oval link) so its centre hangs lower on the same loop: longer pendulum, closer to the 1.6 s stride.
# Usage: python3 -I move_loops_axe.py   (load checks only: they are measured on the posed parts, no render needed). Exit 1 on any FAIL.
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gold_men_render as GM
import move_loops as M
# ===== CONFIG =====
CONFIG = {
    # how much taller the shackle ring is drawn, model units (0.84 px per unit); its top stays on the loop, its centre drops by half this
    'SHACKLE_STRETCH': 2.0,
}
_model = GM.model
def model(name):
    m = _model(name)
    if name != 'axe': return m
    d = CONFIG['SHACKLE_STRETCH']; parts = []
    for p in m['parts']:
        if p[0] in ('shackle', 'shacklein'):
            n, f, mat, pat = p
            # stretch about the ring's top (y = 46 + radius) so it still hangs from the loop
            ry = 11.5 if n == 'shackle' else 6.5; top = 46.0 + ry; k = (ry + d / 2) / ry
            g = lambda Q, f=f, top=top, k=k: f(np.column_stack([Q[:, 0], top + (Q[:, 1] - top) / k, Q[:, 2]])) * min(1.0, k)
            parts.append((n, g, mat, pat))
        else: parts.append(p)
    m = dict(m); m['parts'] = parts; return m
GM.model = model
if __name__ == '__main__':
    res = M.gold('axe')[-1]()
    for ok, t in res: print(('PASS ' if ok else 'FAIL ') + t)
    n = sum(ok for ok, _ in res); print(f'AXE LOAD CHECKS {n} of {len(res)} PASS (shackle stretch {CONFIG["SHACKLE_STRETCH"]} units)')
    sys.exit(0 if n == len(res) else 1)
