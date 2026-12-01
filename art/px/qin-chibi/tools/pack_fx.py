# Copy each attack's approved effect sheets into the game (game batch GB4, docs/GAME-BATCH-PLAN.md): the glyph (out/px49, approved 1 Dec 12:51),
# the hit effect (out/px51 and 法甲's out/px50, approved 12:51), the projectile (out/px48: bolt, arrow, token, orb, wheel) and the overlay drawn
# with the attack cell (out/px48: 墨's muzzle flash, 道's wave). Files go to assets/px/fx/<key>_<part>.png with the art's JSON beside them,
# byte for byte. Checks (exit 1 on any FAIL): every copy equals its source; every attack key has a glyph and a hit effect.
# Run: python3 -I tools/pack_fx.py OUT_ROOT REPO_ROOT
import filecmp, os, shutil, sys

CONFIG = {
    # attack key (the cast atlas's attack order per school) -> projectile and overlay sheet stems (folder under OUT_ROOT/px48, stem) or None
    'KEYS': {
        'ru_cut': (None, None), 'ru_shot': (('ru_shot_attack/arrow', 'ru_shot_arrow'), None), 'dao': (None, ('dao_attack/wave', 'dao_wave_8dir')),
        'fa': (None, None), 'mo': (('mo_attack/bolt', 'mo_bolt'), ('mo_attack/flash', 'mo_flash_8dir')),
        'yy_dark': (('yy_dark_attack/orb', 'yy_dark_orb'), None), 'yy_light': (('yy_light_attack/orb', 'yy_light_orb'), None),
        'za': (('za_attack/orb', 'za_orb'), None), 'ming': (('ming_attack/wheel', 'ming_wheel'), None), 'zh': (('zh_attack/token', 'zh_token'), None),
        'nong': (None, None),
    },
}


def main(out_root, repo):
    dst = os.path.join(repo, 'assets', 'px', 'fx'); os.makedirs(dst, exist_ok=True); res = []
    def cp(src, name):
        ok = os.path.exists(src)
        if ok: shutil.copyfile(src, os.path.join(dst, name)); ok = filecmp.cmp(src, os.path.join(dst, name), shallow=False)
        res.append((ok, f'{name} <- {os.path.relpath(src, out_root)}')); return ok
    for k, (proj, over) in CONFIG['KEYS'].items():
        g = os.path.join(out_root, 'px49', k + '_glyph', k + '_glyph'); cp(g + '_1x.png', k + '_glyph.png'); cp(g + '.json', k + '_glyph.json')
        if k == 'fa': cp(os.path.join(out_root, 'px50', 'hit_spark_fa_1x.png'), 'fa_hit.png'); cp(os.path.join(out_root, 'px50', 'hit_fx_fa.json'), 'fa_hit.json')
        else: h = os.path.join(out_root, 'px51', k + '_hit', k + '_hit'); cp(h + '_1x.png', k + '_hit.png'); cp(h + '.json', k + '_hit.json')
        for part, sp in (('proj', proj), ('over', over)):
            if sp: s = os.path.join(out_root, 'px48', sp[0], sp[1]); cp(s + '_1x.png', k + '_' + part + '.png'); cp(s + '.json', k + '_' + part + '.json')
    for ok, line in res: print(('PASS ' if ok else 'FAIL ') + line)
    n = sum(1 for ok, _ in res if ok); print(f'PACK FX CHECKS {n} of {len(res)}'); sys.exit(0 if n == len(res) else 1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
