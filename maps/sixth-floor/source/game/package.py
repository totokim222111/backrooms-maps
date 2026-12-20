"""python game/package.py <folder>    copies what export.py, collision.py and scene.py have written, and these scripts, into a map folder"""
import pathlib, shutil, sys
RT = pathlib.Path(__file__).resolve().parent.parent; to = pathlib.Path(sys.argv[1]).resolve(); KEEP = ['dim.py', 'kitn.py', 'tex.py', 'town.py', 'street.py', 'hall.py', 'works.py', 'ground.py', 'layout.py', 'pack.py', 'bake.py', 'light.py', 'web/shaders.js'] + ['game/' + n + '.py' for n in ('export', 'collision', 'check_collision', 'check_planes', 'scene', 'viewer_shaders', 'package')]
shutil.copytree(RT / 'game/out', to, dirs_exist_ok=True)
if to / 'source' != RT:
    for f in KEEP + [f'texsrc/{p.name}' for p in sorted((RT / 'texsrc').glob('*')) if p.suffix in ('.png', '.json')]: (to / 'source' / f).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(RT / f, to / 'source' / f)
print('files', sum(1 for p in to.rglob('*') if p.is_file()), 'MB', round(sum(p.stat().st_size for p in to.rglob('*') if p.is_file()) / 1e6, 1))
