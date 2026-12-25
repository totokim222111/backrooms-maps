"""room 8: distance. The first room again with everything turned; what is far is large"""
from make import *
from bays import bay, drawing, GAS
D = 12.0
def build():
    R = Room(8); bay(R, 8, 'B'); m = Mesh(); w = BW / 2; y0, y1 = 4.5, D - 5.4; R.par.update(shadow=(.45, 1.5), amb=(.12, .10, .06), air=.0035, haze=(.050, .042, .024))
    m.panel((-w, y0, 0), (BW, 0, 0), (0, y1 - y0, 0), 'chess', step=.45, uv=(0, .9, BW, .9 + y1 - y0)); m.panel((-w, y1, H), (BW, 0, 0), (0, y0 - y1, 0), 'ceil', step=.6, uv=(.3, 0, BW + .3, y1 - y0))
    for o, a in (((-w, y0, 0), (0, y1 - y0, 0)), ((w, y1, 0), (0, y0 - y1, 0))): m.panel(np.array(o) + Z * .95, a, (0, 0, H - .95), 'damask', step=.5); panelling(m, o, a, .95, .75); mould(m, 'dado', [np.add(o, (0, 0, .94)), np.add(np.add(o, a), (0, 0, .94))], 'mahog'); mould(m, 'skirt', [o, np.add(o, a)], 'mahog')
    R.add(m); R.frame(T(0, D, 0)); drawing(R, 'A'); R.frame(); R.E = T(0, D, 0); return R
