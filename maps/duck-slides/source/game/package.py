"""python game/package.py <folder>    copies what the export has written, the previews and these scripts into a map folder"""
import json, pathlib, re, shutil, sys
RT = pathlib.Path(__file__).resolve().parent.parent; to = pathlib.Path(sys.argv[1]).resolve(); KEEP = ['kit.py', 'tex.py', 'things.py', 'scene.py', 'h01.py', 'h2.py', 'h34.py', 'h567.py', 'bake.py', 'pack.py', 'story.py', 'short.py', 'sound.py', 'web/film.js', 'web/shaders.js', 'tools/shoot.mjs'] + ['game/' + n for n in ('export.py', 'scene.py', 'reduce.mjs', 'plain.mjs', 'validate.mjs', 'ridetest.mjs', 'viewer.py', 'package.py', 'load.js', 'main.js')]
shutil.copytree(RT / 'game/out', to, dirs_exist_ok=True); (to / 'preview').mkdir(exist_ok=True)
for n in ('small_pool', 'same_pool', 'knot', 'pillars', 'six_pools', 'mist', 'sea', 'yellow_rooms'): shutil.copyfile(RT / f'shots/view/{n}.jpg', to / f'preview/{n}.jpg')
LOCAL = [(r"""['"][A-Z]:/(?!Windows)[^'"]*/meshoptimizer['"]""", "'meshoptimizer'"), (r"""['"][A-Z]:/(?!Windows)[^'"]*x\.js['"]""", "import.meta.url"), (r"""['"][A-Z]:/(?!Windows)[^'"]*['"]""", "'set-this-path'")]
for f in KEEP:
    s = (RT / f).read_text(encoding='utf8')
    for a, b in LOCAL: s = re.sub(a, b, s)
    p = to / 'source' / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s, encoding='utf8', newline='\n')
for n in ('README', 'CREDITS'): shutil.copyfile(RT / f'game/doc/{n}.md', to / f'{n}.md')
print('files', sum(1 for p in to.rglob('*') if p.is_file()), 'MB', round(sum(p.stat().st_size for p in to.rglob('*') if p.is_file()) / 1e6, 1), 'largest', max((p.stat().st_size, p.name) for p in to.rglob('*') if p.is_file()))
