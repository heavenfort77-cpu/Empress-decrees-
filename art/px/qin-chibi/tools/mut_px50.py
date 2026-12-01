import sys, os, shutil, subprocess, re
Q = sys.argv[1]; T = '/tmp/mut50'
M = [('effects', "a[y, x] = (*spark_col, 255)", "a[y, x] = (*spark_col, 200)"),
     ('timing', "'WHITE_MS': 17,", "'WHITE_MS': 40,"),
     ('contact', "'GUARD_REACH': 4,", "'GUARD_REACH': -12,"),
     ('spark', "'SPARK_TONE': 6,", "'SPARK_TONE': 0,"),
     ('tint', "'TINT': '#f6cb6e',", "'TINT': '#8a3020',"),
     ('glyph over flash', "    fa_cells = [fa[", "    gcells = [np.where((c[..., :3] == np.array(G.INK)).all(-1)[..., None], np.array([255, 255, 254, 255], np.uint8), c) for c in gcells]\n    fa_cells = [fa["),
     ('glyph', "ox += gl['impact_side']", "ox = -40"),
     ('gif', "flat = cols.reshape(-1).tolist()", "flat = cols[::-1].reshape(-1).tolist()", 'move_loops.py')]
caught = 0
for name, a, b, *f in M:
    shutil.rmtree(T, ignore_errors=True); shutil.copytree(os.path.join(Q, 'tools'), T + '/tools')
    p = T + '/tools/hit_fx_sample.py'; pm = T + '/tools/' + (f[0] if f else 'hit_fx_sample.py'); s = open(pm).read(); assert s.count(a) == 1, name; open(pm, 'w').write(s.replace(a, b))
    r = subprocess.run([sys.executable, '-I', p, Q + '/out/px43', Q + '/out/px26', Q + '/out/px49', Q + '/out/env_1x.png', T + '/o'], capture_output=True, text=True)
    fail = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
    ok = any(l.startswith(f'FAIL {name}:') for l in fail) and r.returncode != 0; caught += ok
    print(('CAUGHT' if ok else 'MISSED'), name, '| exit', r.returncode, '| FAIL lines:', '; '.join(l.split(':')[0] for l in fail) or (r.stderr.strip().splitlines() or ['-'])[-1])
print(f'PX50 MUTATIONS {caught} of {len(M)} caught by the named check')
sys.exit(0 if caught == len(M) else 1)
