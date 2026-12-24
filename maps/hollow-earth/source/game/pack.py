"""pack.py: where everything stands, how the shells turn, the materials -> out/scene.json"""
from base import *; from dim import *; import json; from scipy.spatial.transform import Rotation as Ro
import story as St; from pool import WIN, TW; gain('x')
r3 = lambda v, k=4: [round(float(x), k) for x in np.ravel(v)]; quat = lambda R: r3(Ro.from_matrix(C3 @ R @ C3.T).as_quat(), 6)
def at(M): G = C4 @ M @ C4.T; return dict(position=r3(G[:3, 3]), quaternion=r3(Ro.from_matrix(G[:3, :3] / np.linalg.norm(G[:3, 0])).as_quat(), 6))
def near_light(p, n, want):
    d = part(n); a, b = groups(n); k = np.argsort(np.linalg.norm(d['v'] - p, axis=1) + 4 * (d['n'] @ want < .8))[:24]; return r3(a[k].mean(0), 3), r3(b[k].mean(0), 3)
ring = lambda n, f: [dict(mesh=f(i), turn=round(360 * i / n, 3)) for i in range(n)]; spot = lambda sh, phi, z, r, yaw, pitch: dict(shell=sh, angle=round(float(np.degrees(phi)), 3), along=z, radius=round(float(r), 3), yaw=yaw, pitch=pitch)
stuff = []
for x, z, a in St.DESKS:
    M = stand(x / RC, z, RC, np.radians(a)); L, _ = near_light(M[:3, 3] + M[:3, 2] * .02, 'drum', M[:3, 2]); stuff.append(dict(mesh='desk', shell='level0', **at(M), light=L))
for n, x, z, h, a, *_ in St.FLO:
    M = stand(x / RC, z, RC, np.radians(a)); L, _ = near_light(M[:3, 3] + M[:3, 2] * .02, 'drum', M[:3, 2]); M[:3, 3] += M[:3, 2] * h; stuff.append(dict(mesh=n, shell='level0', **at(M), light=[round(v * 1.05, 3) for v in L], loose=True))
for x, z, yw in ((51.92, -.6, -np.pi / 2), (61. - .08, -7.6, -np.pi / 2)):
    for n, M, _ in St.clockset(stand(x / RC, z, RC - 2.12, yw), St.T_STOP - 60.): stuff.append(dict(mesh=n, shell='level0', **at(M), light=near_light(M[:3, 3], 'drum', M[:3, 2])[0]))
for sx, sz, d in St.SPR: stuff.append(dict(mesh='sprinkler', shell='town', **at(stand(sx / RA, sz, RA - .15, 0.)), light=[.3, .29, .26]))
B0 = BASE_B; cable = [[59.35, 9.5 * np.cos(np.radians(an)), 9.5 * np.sin(np.radians(an))] for an in (-150, 150, -35, 35)]
T = {**json.load(open(HERE / 'tris.json')), 'collision': sum(json.load(open(HERE / 'tris_collision.json')).values())}
mats = {}
use = used()[0]
for n in sorted(use):
    q = MT[n]; mats[n] = dict(texture=ASSET[q['asset']] if q['asset'] >= 0 else TEX[q['tex']] if q['tex'] >= 0 and TEX[q['tex']] != 'plain' else None, normal=TEX[q['nrm']] + '_normal' if q['nrm'] >= 0 else None, tint=r3(np.array(q['c'], float) * gain(n)), rough=q['rough'], f0=q['f0'], mirror=int(q['refl'] > .5), metal=int(q['metal']), emission=r3(np.array(q['emis'], float) * EMK.get(n, 1.)), lamp_group=q['g'], kind=q['kind'])
cfg = dict(title='The Hollow Earth', walker='hollow-earth', units='metres', up='Y (glTF). Every shell turns about its own Y axis and the ground is the inside of a drum round that axis', files=dict(collision='hollow_earth_collision.glb', plants='plants.glb', plant_places='plants.json', props='props.glb', far='town_far.glb', textures='textures/'),
    place='A place in a shell is an angle, a height above the middle (along) and a distance from the axis (radius): x = radius cos(angle), y = along, z = -radius sin(angle). Up points to the axis.',
    shells=dict(
        town=dict(ground=RA, outside=RA_OUT, inside_of=None, quaternion=[0, 0, 0, 1], speed=0., gravity='9.8 * r / 200, away from the Y axis', ground_steps=[[a, b] for a, b in TA], opening=dict(radius=HA, sphere=RA_OUT, note='north and south, on the Y axis'), cells=[dict(file=f"{c['mesh']}.glb", **c) for c in ring(NA, lambda i: 'town_cell_0' if i == 0 else f'town_cell_{1 + i % 2}') + ring(NA, lambda i: f'terraces_{i % 2}')]),
        pool=dict(ground=RB, water=RW, deck=RD, water_half_width=16.5, outside=RB_OUT, inside_of='town', quaternion=quat(BASE_B), speed=round(float(WB), 6), gravity='9.8 * r / 55', ground_steps=[[a, b] for a, b in TB], opening=dict(radius=1.6, note='north and south'), cells=[dict(file=f"{c['mesh']}.glb", **c) for c in ring(NB, lambda i: 'pool_cell_0' if i == 0 else f'pool_cell_{1 + i % 2}')] + [dict(file='ball_ceiling.glb', mesh='ball_of_ceiling_tiles', turn=0.)], glass_floor=dict(**{k: v for k, v in spot('pool', WIN['x'] / RB, WIN['y'], RD, 0, 0).items() if k in ('angle', 'along', 'radius')}, half=WIN['a'], half_below=WIN['b'])),
        level0=dict(ground=RC, half_length=ZC, outside=RC_OUT, inside_of='pool', quaternion=quat(BASE_C), speed=round(float(WC), 6), gravity='9.8 * r / 14.2', opening=dict(radius=1.3, note='north and south'), cells=[dict(file='level0_drum.glb', mesh='drum', turn=0.), dict(file='ball_glass_bricks.glb', mesh='ball_of_glass_bricks', turn=0.)])),
    globe=dict(radius=RG, inside_of='level0', quaternion=quat(BASE_G), speed=round(float(WG), 6), scale=K, opening=round(HA / K, 5), mesh='globe', how='The globe is the town seen from the outside, 900 times smaller. A point p in the frame of the globe is the point p * 900 in the frame of the town.'),
    motion='quaternion of a shell at time t in the frame of the shell round it = quaternion * turn about Y by speed * t', stop=dict(seconds=9., speed='1 - 3 u^2 + 2 u^3 with u = seconds since the stop / 9'),
    room=dict(file='yellow_room.glb', mesh='yellow_room', angle=round(float(np.degrees(St.XR / RA)), 4), along=0., radius=RA - .03, rises=St.HR0, seconds=28., size=[6., 2.75, 4.8], quaternion=at(stand(St.XR / RA, 0., RA, 0.))['quaternion'], cables=dict(mesh='cable', room=[r3(C3 @ np.array(v)) for v in ((-3., 2.4, 3.3), (-3., -2.4, 3.3), (3., 2.4, 3.3), (3., -2.4, 3.3))], ball=[r3(C3 @ np.array(c)) for c in cable])),
    car=dict(mesh='redcar', along=2.05, radius=RA - .005, seconds_round=St.CAR_T, colour=[1.15, .035, .03]), visitor=dict(mesh='visitor', steps=[f'visitor_step_{k}' for k in range(8)], where='always on the other side: angle + 180 degrees, along * -1'), props=stuff,
    light=dict(_LIGHT='value * value * scale[0]: light of the ball in the middle, in Level 0 of the ceiling lamps', _GLOW='value * value * scale[1]: street lamps, porches, windows, pool lamps', scale=dict(town=LMAX['town'], pool=LMAX['pool'], level0=LMAX['level0'], yellow_room=[1., 4.]), exposure=dict(town=1.6, pool=1.85, level0=1.4)),
    starts=dict(town=spot('town', -46. / RA, .4, RA, 0, 9), pool=spot('pool', St.PHB, 21.3, RD, -90, 22), level0=spot('level0', 2.2 / RC, 2.0, RC, 12, 4), glass_floor=spot('pool', -12.6 / RB, 20.2, RD, 2, -46), tower=spot('pool', TW['x'] / RB, TW['y'] - 1.2, RD - TW['h'], -92, 4), globe=dict(shell='level0', point=[2.1, .5, .6], look=[0, 0, 0], fly=True), opening=dict(shell='town', point=[3., 214., 2.], look=[-60., 60., 10.]), room=dict(shell='town', angle=round(float(np.degrees(St.XR / RA)), 3), along=0., radius=RA - .13, yaw=180, pitch=6)),
    triangles={k: v for k, v in T.items()}, materials=mats)
json.dump(cfg, open(OUT / 'scene.json', 'w', encoding='utf-8'), indent=1); print('scene.json', (OUT / 'scene.json').stat().st_size >> 10, 'KB', len(stuff), 'props', len(mats), 'materials', {k: v['speed'] for k, v in cfg['shells'].items()})
