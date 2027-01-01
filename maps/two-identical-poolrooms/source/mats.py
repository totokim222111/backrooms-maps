"""mats.py: materials. tex layer or None, nrm layer or None, s = metres per repeat (0: uv 0..1), rough, f0, refl (trace a mirror ray), metal, emis, asset = layer of the picture array
kind 0 solid, 1 clear glass, 6 seen but not in the bake, 7 water drop, 8 water surface | g 1: a floor that can be wet with footprints"""
TEX = ['tilew', 'tilea', 'mosaic', 'smallw', 'ceil', 'lens', 'plain', 'concrete', 'cloth', 'slip', 'wood']; ASSET = ['dial', 'signs']; M = {}; NAMES = []
def m(n, tex=None, nrm=None, s=1., rough=.5, f0=.04, refl=0., metal=0, emis=(0, 0, 0), kind=0, c=(1, 1, 1), g=0, asset=None): M[n] = dict(tex=TEX.index(tex) if tex else -1, nrm=TEX.index(nrm) if nrm else -1, s=s, rough=rough, f0=f0, refl=refl, metal=metal, emis=emis, kind=kind, c=c, g=g, asset=ASSET.index(asset) if asset else -1); NAMES.append(n)
def mid(n): return NAMES.index(n)
m('tw', 'tilew', 'tilew', s=1.2, rough=.09, refl=1.); m('floor', 'slip', 'slip', s=1.2, rough=.16, refl=1., g=1); m('ta', 'tilea', 'tilea', s=1.2, rough=.09, refl=1.); m('mo', 'mosaic', 'mosaic', s=.8, rough=.12, refl=1.); m('sm', 'smallw', 'smallw', s=.8, rough=.12, refl=1.); m('frame', 'mosaic', 'mosaic', s=.8, rough=.10, refl=1., c=(.10, .26, .50))
m('ceil', 'ceil', 'ceil', s=2.4, rough=.9, c=(1.44, 1.58, 2.10)); m('panel', 'ceil', 'ceil', s=2.4, rough=.9, c=(1.44, 1.58, 2.10)); m('lens', 'lens', s=.6, rough=.3, emis=(1., 1., 1.)); m('sky', rough=.3, emis=(1., 1., 1.)); m('ulamp', rough=.2, emis=(1., 1., 1.), kind=6)
m('white', rough=.28, refl=1., c=(.86, .86, .84)); m('vinyl', 'cloth', 'cloth', s=.12, rough=.45, c=(1.15, 1.15, 1.12)); m('yel', rough=.30, refl=1., c=(.93, .62, .02)); m('gloss', rough=.12, refl=1.); m('plastic', rough=.35); m('rubber', rough=.6, c=(.03, .03, .032))
m('chrome', rough=.07, f0=.6, refl=1., metal=1, c=(.80, .81, .82)); m('steel', rough=.30, f0=.5, metal=1, c=(.48, .49, .50)); m('dial', asset='dial', s=0., rough=.16, refl=1.); m('sign', asset='signs', s=0., rough=.28, refl=1.); m('glass', kind=1, rough=.02, refl=1., c=(.88, .96, .95))
m('drop', kind=7, rough=0., f0=.02, refl=1.); m('water', kind=8, rough=0., f0=.02, refl=1.); m('conc', 'concrete', 'concrete', s=.9, rough=.85, c=(3.1, 3.05, 2.95))
EMK = dict(lens=10., sky=10., ulamp=60.)

m('cloth', 'cloth', 'cloth', s=.10, rough=.85, c=(1.2, 1.2, 1.18)); m('wood', 'wood', 'wood', s=.9, rough=.38, refl=1.); m('iron', rough=.42, f0=.35, refl=1., metal=0, c=(.055, .058, .062)); m('brass', rough=.22, f0=.7, refl=1., metal=1, c=(.72, .53, .22)); m('needle', rough=.35, c=(.80, .03, .02)); m('portal', kind=9); m('dark', rough=.9, c=(.012, .013, .014)); m('steelp', 'concrete', 'concrete', s=1.6, rough=.34, f0=.06, refl=1., c=(1.15, 1.22, 1.24)); m('hot', rough=.3, emis=(1., .62, .30))
import suitcase; suitcase.register(globals())
