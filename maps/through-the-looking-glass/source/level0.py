"""level0.py: a stretch of Level 0: yellow paper, brown carpet, office ceiling. plan: walls as boxes"""
from make import *
from bays import FLU
def hall(R, x0, x1, y0, y1, walls, open_=(), lights=(), dead=(), power=4.2, floor='carpet', skirt=True):
    """floor y0..y1, walls [(x0, y0, x1, y1)]; open_: outside edges left out ('y+', x0, x1)"""
    m = Mesh(); m.panel((x0, y0, 0), (x1 - x0, 0, 0), (0, y1 - y0, 0), floor, step=.6); m.panel((x0, y1, H), (x1 - x0, 0, 0), (0, y0 - y1, 0), 'ceil', step=.6, uv=(0, 0, x1 - x0, y1 - y0))
    for x in np.arange(x0, x1 + .01, .6): m.box((x - .012, y0, H - .006), (x + .012, y1, H), 'grid', drop='z+')
    for y in np.arange(y1, y0 - .01, -.6): m.box((x0, y - .012, H - .0061), (x1, y + .012, H), 'grid', drop='z+')
    ho = [h[1:] for h in open_ if h[0] == 'y+']; hb = [h[1:] for h in open_ if h[0] == 'y-']
    wallh(m, (x0, y1, 0), (x1 - x0, 0, 0), (0, 0, H), [(a - x0, -1, b - x0, H + 1) for a, b in ho], 'damask', .6); wallh(m, (x1, y0, 0), (x0 - x1, 0, 0), (0, 0, H), [(x1 - b, -1, x1 - a, H + 1) for a, b in hb], 'damask', .6); m.panel((x0, y0, 0), (0, y1 - y0, 0), (0, 0, H), 'damask', step=.6); m.panel((x1, y1, 0), (0, y0 - y1, 0), (0, 0, H), 'damask', step=.6)
    for a, b, c, d_ in walls: m.box((a, b, 0), (c, d_, H), 'damask', step=.6, drop='z-z+'); mould(m, 'skirt', [(a, b, 0), (a, d_, 0), (c, d_, 0), (c, b, 0)], 'paint', (.75, .7, .5), closed=True, k=.7, flip=True) if skirt else None
    R.add(m)
    for x, y in lights: R.put('panel', T(x, y, H)); R.rect((x, y, H - .008), (.57, 0, 0), (0, -.27, 0), FLU, power)
    for x, y in dead: R.put('panel', T(x, y, H), em=.02)
    return R
