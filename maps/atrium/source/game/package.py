"""python game/package.py MAP_FOLDER      writes scene.json and collects everything that ships"""
import sys, json, math, shutil, pathlib, numpy as np
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); import dim; from dim import *
O, T, D = R / 'game/out', R / 'game/tmp', pathlib.Path(sys.argv[1]); rep = json.load(open(T / 'export.json')); col = json.load(open(R / 'data/collision.json')); scale = json.load(open(T / 'lightmap.json'))['scale']
g = lambda p: [round(float(v), 4) + 0. for v in (p[0], p[2], -p[1])]                                  # Blender x, y, z -> glTF x, z, -y
def view(p, t, fov): d = np.subtract(t, p); d = d / np.linalg.norm(d); return dict(pos=g(p), yaw=round(math.atan2(-d[0], d[1]), 5), pitch=round(math.asin(d[2]), 5), fov=fov)
KIND = dict(can='downlight', cor='panel', globe='pendant'); GROUP = ['sky', 'galleries', 'lobby', 'globes']
s = dict(title='The Grand Atrium', files=dict(map='atrium.glb', collision='atrium_collision.glb', lightmap='lightmap.png', lightmap_groups={n: f'lightmaps/{n}.exr' for n in GROUP}), units='metres', up='Y (glTF)', note='Blender x, y, z -> glTF x, z, -y. Origin: middle of the lobby floor, where the model stands.',
    size=dict(void=[2 * VX, 2 * VY], outer=[2 * WX, 2 * WY], gallery_depth=GD, gallery_floors=[Z1, Z2], ceiling=ZC, skylight=ZL, corner_radius=VR, parapet=PTOP), corridor=dict(x=[COR['x0'], -WX], z=-COR['y'], width=COR['w'], height=COR['h'], floor=Z1),
    stair=dict(top=g((SX, sum(SY) / 2, Z1)), bottom=g((STAIR_END, sum(SY) / 2, 0)), width=round(SY[1] - SY[0], 3), steps=23), lounge=dict(centre=g((PIT['cx'], PIT['cy'], PIT['z'])), half_size=[PIT['hx'], PIT['hy']], entrance_width=2 * PIT['gap']),
    model=dict(scale=round(K, 8), origin=g(MZ), node='model_interior', plinth_top=PL['z']), nested=dict(scale=round(1 / K, 4), fixed_point=g(MZ / (1 - K))), lid=dict(nodes=['lid', 'interior_lid'], hinge=g((0, OY + .34, ZL)), axis='-X', max=round(math.radians(26), 4), speed=.09),
    lamps=[dict(kind=KIND[k], pos=g((x, y, z)), group=GROUP[i], level=lv) for k, x, y, z, i, lv in dim.lamps()] + [dict(kind='wall lamp', pos=g(q[:3]), group='galleries', level=float(q[5])) for q in col['sconces']],
    lamp_materials=dict(galleries=['lamp_galleries', 'lamp_corridor', 'exitsign'], lobby=['lamp_lobby', 'indicator'], globes=['lamp_globes']), spawn=g((-18.6, -4.5, Z1)), look=round(-math.pi / 2, 4), lightmap_scale=round(scale, 5), exposure=2.1, reference_light=.16, far=900, mirror_objects=['lobby_floor'],
    probe=g((0, -5.2, 1.7)), probe_box=dict(min=[-WX, 0, -WY], max=[WX, ZC, WY]), fog=dict(color=[.011, .0078, .005], density=.0032), triangles=rep['triangles'],
    views=dict(corridor=view((-17.2, -4.5, Z1 + 1.6), (-9, -4.5, Z1 + 1.45), 62), overlook=view((-9.5, -4.6, Z1 + 1.62), (2, 3.5, .6), 70), gallery=view((-10.8, -3., Z1 + 1.6), (-10.6, -12, Z1 + 1.2), 62), stair=view((-9.3, -11.1, Z1 + 1.62), (-1, -10.6, 1.1), 68), lobby=view((-.6, -10.4, 1.6), (.2, 0, 2.2), 66), model=view((.35, -1.45, 1.62), (0, -.05, .86), 52), lounge=view((-2.8, 3.2, 1.6), (.6, 9, .3), 66), desk=view((3.5, -5.5, 1.6), (11, -1.6, 1.5), 58), skylight=view((0, 12.4, 1.6), (0, -9.5, 11.7), 70)))
[(D / p).mkdir(parents=True, exist_ok=True) for p in ('props', 'textures', 'lightmaps', 'source/game', 'preview')]; json.dump(s, open(D / 'scene.json', 'w', newline='\n'), indent=1)
for f in ('atrium.glb', 'atrium_collision.glb', 'lightmap.png', 'lightmap.exr'): shutil.copyfile(O / f, D / f)
for p in ('props', 'textures', 'lightmaps'): [shutil.copyfile(f, D / p / f.name) for f in (O / p).iterdir()]
for f in ('art.py', 'tex.py', 'dim.py', 'kit.py', 'build.py', 'light.py', 'bake.py', 'look.py', 'game/assets.py', 'game/export.py', 'game/package.py'): (D / 'source' / f).write_text((R / f).read_text(encoding='utf8'), encoding='utf8', newline='\n')
shutil.copytree(R / 'scans', D / 'source/scans', dirs_exist_ok=True)
F = [f for f in D.rglob('*') if f.is_file()]; print(len(F), 'files', round(sum(f.stat().st_size for f in F) / 1e6, 1), 'MB, largest', max((round(f.stat().st_size / 1e6, 1), f.name) for f in F))
