"""python game/package.py <folder>    copies what export.py, collision.py and scene.py have written, and these scripts, into a map folder"""
import json, pathlib, re, shutil, sys
RT = pathlib.Path(__file__).resolve().parent.parent; to = pathlib.Path(sys.argv[1]).resolve(); KEEP = ['dim.py', 'mats.py', 'kit.py', 'tex.py', 'skin.py', 'cold.py', 'town.py', 'kitchen.py', 'assemble.py', 'bake.py', 'pack.py', 'extras.py', 'story.py', 'web/film.js', 'web/beyond.js', 'web/hole.js', 'web/shaders.js'] + ['game/' + n for n in ('reduce.py', 'reduce.mjs', 'less.mjs', 'export.py', 'collision.py', 'scene.py', 'viewer.py', 'validate.mjs', 'package.py', 'scale.js', 'black_hole.py')]
if to != RT / 'game/out': shutil.copytree(RT / 'game/out', to, dirs_exist_ok=True)
LOCAL = [(r"""['"][A-Z]:/(?!Windows)[^'"]*/meshoptimizer['"]""", "'meshoptimizer'"), (r"""['"][A-Z]:/(?!Windows)[^'"]*x\.js['"]""", "import.meta.url"), (r"""['"][A-Z]:/(?!Windows)[^'"]*['"]""", "'set-this-path'")]
for f in KEEP:
    s = (RT / f).read_text(encoding='utf8')
    for a, b in LOCAL: s = re.sub(a, b, s)
    p = to / 'source' / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s, encoding='utf8', newline='\n')
P = {p.stem.split('_', 1)[1]: json.load(open(p, encoding='utf8'))['prompt'] for p in sorted((RT / 'log').glob('*.json')) if p.stem.startswith(('pic_', 'art_'))}; json.dump(P, open(to / 'source/pictures.json', 'w', encoding='utf8', newline='\n'), indent=1, ensure_ascii=False)
for n in ('README', 'CREDITS'): shutil.copyfile(RT / f'game/{n}.map.md', to / f'{n}.md')
print('files', sum(1 for p in to.rglob('*') if p.is_file()), 'MB', round(sum(p.stat().st_size for p in to.rglob('*') if p.is_file()) / 1e6, 1), 'largest', max((p.stat().st_size, p.name) for p in to.rglob('*') if p.is_file()))
