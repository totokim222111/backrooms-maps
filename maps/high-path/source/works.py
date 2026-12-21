"""Everything that was built in the valley. Groups of geometry can be switched on and off."""
import numpy as np
from kit import *
from plan import *
import hanok as hk
from hanok import ST
S3 = lambda g, a=.84, b=1.08: tuple(np.array(ST) * g.uniform(a, b))
def flags(m, P, z, seed, cell=.55, gap=.028, th=.2, wob=.012):
    """rough flat stones filling a strip in local metres: P=(x0,x1,y0,y1)"""
    x0, x1, y0, y1 = P; g = np.random.default_rng(seed)
    for poly in voronoi(x1 - x0, y1 - y0, cell, seed):
        q = inset(poly, gap * g.uniform(.6, 1.5))
        if q is None: continue
        t = np.array(ST) * g.uniform(.80, 1.12) * (1 + np.array([.03, 0, -.04]) * g.uniform(-1, 1.6)); m.stone(q + [x0, y0], z - th, z + g.uniform(-wob, wob) + (q @ g.uniform(-.012, .012, 2)), 'granite', c=tuple(t), bev=.022)
def longstones(m, a, b, across, z0, z1, g, ax='x', lo=.8, hi=1.7, jit=.012):
    """a row of long stones from a to b; across = (from, to) in the other direction"""
    t = a
    while t < b - .01:
        l = min(b - t, g.uniform(lo, hi)); l = b - t if b - t - l < .4 else l; j = g.uniform(-jit, jit); p, q = across
        P = [[t + .007, p + j], [t + l - .007, p + j], [t + l - .007, q], [t + .007, q]] if ax == 'x' else [[p, t + .007], [q, t + .007], [q, t + l - .007], [p, t + l - .007]]; m.stone(P, z0, z1 + g.uniform(-.008, .012), 'granite', c=S3(g), bev=.021); t += l
STEP = 5.2; Y0 = -78.
def terrace(k): return 4.02 + .236 * k
def path(hi, lo, lofar):
    """the stepped double path: hi = raised spirit path (left, west), lo = the lower king's path (right, east), lofar = its later part"""
    for k in range(13):
        y0 = Y0 + k * STEP; y1 = y0 + STEP if k < 12 else -10.6; z = terrace(k); g = np.random.default_rng(100 + k); low = lo if k < 4 else lofar
        flags(hi, (-1.55, .42, y0 + .30, y1), z + .30, 200 + k, cell=.62); flags(low, (.78, 2.02, y0 + .30, y1), z + .14, 300 + k, cell=.5)
        longstones(hi, -1.75, .5, (y0 - .02, y0 + .3), z - .35, z + .31, g, lo=.7, hi=1.2); longstones(low, .6, 2.12, (y0 - .02, y0 + .3), z - .35, z + .15, g, lo=.6, hi=1.0)
        for x, h, M in ((-1.68, .33, hi), (.50, .33, hi), (2.12, .17, low)): longstones(M, y0 + .3, y1, (x - .09, x + .09), z - .25, z + h, g, ax='y')
def gate(m):
    """hongsalmun: the red gate of spikes"""
    W, H = 2.35, 7.3; c = (1.05, 1., 1.)
    for s in (-1, 1):
        m.stone([[s*W-.42,-.42],[s*W+.42,-.42],[s*W+.42,.42],[s*W-.42,.42]], -.3, .32, 'granite', c=ST, bev=.05); m.tube([[s*W,0,.3],[s*W,0,H]], [.2,.165], 'redwood', 16, c=c); m.tube([[s*W,0,.3],[s*W,0,.62]], [.206,.206], 'iron', 16, c=(.12,.12,.13), caps=False); m.lathe([(.18,H-.02),(.12,H+.08),(0,H+.13)], 'redwood', 14, o=(s*W,0,0), c=c)
    for z in (5.55, 6.35): m.box((-W-.55,-.075,z), (W+.55,.075,z+.15), 'redwood', c=c)
    for i in range(13):
        x = -W + .36 + i * (2 * W - .72) / 12
        if abs(x) < .05: continue
        t = 7.5 + .28 * np.cos(x / W * 1.2); m.tube([[x,0,5.3],[x,0,t]], .027, 'redwood', 7, c=c); m.lathe([(.028,t),(.045,t+.05),(0,t+.24)], 'redwood', 7, o=(x,0,0), c=c)
    for y, sg in ((-.10,-1), (.10,1)):                                                            # the two-colour roundel
        for col, ph in (((.72,.09,.07), 0.), ((.06,.12,.36), np.pi)):
            t = np.linspace(ph, ph + np.pi, 14); u = np.linspace(ph + np.pi, ph, 15); R = .27; arc = np.c_[R*np.cos(t), R*np.sin(t)]; w = np.where(np.arange(15) < 7.5, 1, -1); e = np.linspace(-R, R, 15) * (1 if ph == 0 else -1); mid = np.c_[e, np.sin(e / R * np.pi) * R * .42]; P = np.r_[arc, mid[1:-1]]; ce = np.array([0, R * .5 * (1 if ph == 0 else -1)]); k = len(P); o = np.arange(k)
            i = np.stack([np.full(k, k), o, (o + 1) % k], -1); q = np.r_[np.c_[P[:,0], np.full(k,y), P[:,1]+6.02], [[ce[0],y,ce[1]+6.02]]]; m.put(q, [0,sg,0], q[:,[0,2]], col, 'plain', i if sg < 0 else i[:,::-1])
    m.tube([[0,-.095,6.02],[0,.095,6.02]], [.275,.275], 'redwood', 24, c=c, caps=False)
    for x, k in ((-.17,.8), (0,1.), (.17,.8)): m.tube([[x*.4,0,6.5],[x,0,6.75],[x*1.5,0,7.0],[x*1.15,0,7.0+.55*k]], [.05,.055,.05,.006], 'plain', 8, c=(.72,.10,.07))   # the three-pronged flame
def pavilion(D):
    """jeongjagak, the T-shaped shrine. local frame at the middle of the main hall, platform foot at z=0"""
    m = D['base']; z0 = 1.05; zt = z0 + 3.25; GW = ('greenwood', (1,1,1)); RD = ('redwood', (1,1,1)); GR = (.30,.48,.36)
    hk.ashlar(m, -6.4, 6.4, -4.5, 4.4, -.2, z0, 3, seed=1); hk.ashlar(m, -4.1, 4.1, -10.6, -4.5, -.2, z0, 3, seed=2, sides='x-x+y-')
    hk.stairs(m, 4.1, 5.95, -7.3, -5.5, -.05, z0, 'x+', 5, drum=True); hk.stairs(m, 4.1, 5.95, -10.0, -8.7, -.05, z0, 'x+', 5); hk.stairs(m, -5.95, -4.1, -7.2, -5.9, -.05, z0, 'x-', 5)
    for k in range(4): m.stone([[-1.1,4.4],[1.1,4.4],[1.1,4.4+.34*(4-k)],[-1.1,4.4+.34*(4-k)]], -.1, z0*(k+1)/4, 'granite', c=ST, bev=.016)
    xs = [-4.5,-1.5,1.5,4.5]
    for x in xs:
        for y in (-2.7, 2.7): hk.column(m, x, y, z0, zt, .19)
    for x in (-2.45, 2.45):
        for y in (-5.6, -8.7): hk.column(m, x, y, z0, zt, .18)
    for i in (0, 2): hk.bay(m, (xs[i]+.17,-2.7), (xs[i+1]-.17,-2.7), z0, zt, 'green', (0,-1), GW, inner='redwood'); hk.bay(m, (xs[i]+.17,2.7), (xs[i+1]-.17,2.7), z0, zt, 'block', (0,1), RD)
    for n, o in (('shut',0.), ('open',86.)): hk.bay(D['shrine_'+n], (-1.33,-2.7), (1.33,-2.7), z0, zt, 'green', (0,-1), GW, opn=o, inner='redwood'); hk.bay(D['spirit_'+n], (-1.33,2.7), (1.33,2.7), z0, zt, 'plank', (0,1), RD, opn=o)
    for x, o in ((-4.5,-1), (4.5,1)): hk.bay(m, (x,-2.53), (x,2.53), z0, zt, 'block', (o,0), RD)
    def beam(a, b, z, h=.34, w=.2):
        a, b = np.asarray(a,float), np.asarray(b,float); L = np.linalg.norm(b-a); d = (b-a)/L; n = np.array([d[1],-d[0]]); q = lambda t,s,zz: [*(a+d*t+n*s), zz]
        for s, e in ((w/2,1), (-w/2,-1)): P = [q(0,s,z),q(L,s,z),q(L,s,z+h),q(0,s,z+h)]; u = [(0,1),(1,1),(1,0),(0,0)]; m.put(P if e > 0 else P[::-1], [*(n*e),0], u if e > 0 else u[::-1], (1,1,1), 'dancheong', [[0,1,2],[0,2,3]])
        m.quad([q(0,-w/2,z),q(0,w/2,z),q(L,w/2,z),q(L,-w/2,z)][::1], 'greenwood')
    for y in (-2.7, 2.7): [beam((xs[i],y), (xs[i+1],y), zt-.30) for i in range(3)]; m.box((-5.6,y-.13,zt+.05), (5.6,y+.13,zt+.33), 'greenwood')
    for x in (-4.5, 4.5): beam((x,-2.7), (x,2.7), zt-.3)
    for x in (-2.45, 2.45): beam((x,-8.7), (x,-5.6), zt-.3); beam((x,-5.6), (x,-2.7), zt-.3); m.box((x-.13,-9.9,zt+.05), (x+.13,-2.2,zt+.33), 'greenwood')
    beam((-2.45,-8.7), (2.45,-8.7), zt-.3); beam((-2.45,-5.6), (2.45,-5.6), zt+.1)
    for x, y, dx, dy in [(x,-2.7,0,-1) for x in xs] + [(x,2.7,0,1) for x in xs] + [(s*2.45,y,s,0) for s in (-1,1) for y in (-5.6,-8.7)]:                      # carved arms under the eaves
        d = np.array([dx,dy]); s = np.array([-dy,dx])*.055
        for k, (l, z, h) in enumerate(((.62,zt-.06,.13), (.48,zt-.22,.15), (.32,zt-.40,.17))):
            a = np.array([x,y])+d*.12; b = a+d*l; P = np.array([a-s,b-s*.6,b+s*.6,a+s]); ar = (P[1,0]-P[0,0])*(P[2,1]-P[0,1])-(P[1,1]-P[0,1])*(P[2,0]-P[0,0]); m.stone(P if ar > 0 else P[::-1], z, z+h, 'greenwood' if k%2 == 0 else 'plain', c=(1,1,1) if k%2 == 0 else (.72,.22,.1), bev=.012)
    r = Mesh(); hk.gable(r, 12.9, 4.5, 2.55, zt-.36, 2.7, lift=.36, lime=True, timber=GW, plank=GR, two=True, beasts=4); m.add(r)
    r = Mesh(); hk.gable(r, 8.6, 4.05, 2.35, zt-.36, 2.45, lift=.34, lime=True, timber=GW, plank=GR, two=True, ends=(1,0), pung=(1,0), beasts=4); m.add(r, rot(90, (0,-5.6,0)))
    m.quad([[-4.5,2.7,zt+.05],[4.5,2.7,zt+.05],[4.5,-2.7,zt+.05],[-4.5,-2.7,zt+.05]], 'greenwood', c=(.8,.8,.8)); m.quad([[-2.45,-2.7,zt+.36],[2.45,-2.7,zt+.36],[2.45,-8.7,zt+.36],[-2.45,-8.7,zt+.36]], 'greenwood', c=(.8,.8,.8))
    def table(x, y, w, d, h):
        a, b = (.7,.62,.6), (.62,.55,.52); m.box((x-w/2,y-d/2,z0+h-.05), (x+w/2,y+d/2,z0+h), 'redwood', c=a); m.box((x-w/2+.03,y-d/2+.03,z0+h-.16), (x+w/2-.03,y+d/2-.03,z0+h-.05), 'redwood', c=b)
        for sx in (-1,1):
            for sy in (-1,1): u, v = x+sx*(w/2-.05), y+sy*(d/2-.05); m.box((u-.03,v-.03,z0), (u+.03,v+.03,z0+h-.05), 'redwood', c=b, along='z')
    table(-2.9,.9,1.9,1.1,.95); table(2.9,.9,1.9,1.1,.95); table(-2.9,-.6,1.1,.55,.6); table(2.9,-.6,1.1,.55,.6)
def stele(m):
    """bigak: the little house over the inscribed stone (left blank)"""
    z0 = .62; zt = z0+2.6; GW = ('greenwood', (1,1,1)); hk.ashlar(m, -2.7, 2.7, -2.7, 2.7, -.2, z0, 2, seed=8); hk.stairs(m, -3.7, -2.7, -.7, .7, -.05, z0, 'x-', 3)
    for x in (-1.6,1.6):
        for y in (-1.6,1.6): hk.column(m, x, y, z0, zt, .16)
    for a, b in (((-1.6,-1.6),(1.6,-1.6)), ((1.6,-1.6),(1.6,1.6)), ((1.6,1.6),(-1.6,1.6)), ((-1.6,1.6),(-1.6,-1.6))):
        a, b = np.array(a), np.array(b); front = a[0] < 0 and b[0] < 0
        for zz in (z0+.12, z0+.75, z0+2.05):
            if front and zz < z0+2: continue
            m.tube([[*a,zz],[*b,zz]], .05, 'redwood', 6)
        for i in range(1, 26):
            p = a+(b-a)*i/26
            if front and .3 < i/26 < .7: continue
            m.box((p[0]-.022,p[1]-.022,z0+.12), (p[0]+.022,p[1]+.022,z0+2.1), 'redwood', along='z')
        m.box(tuple(np.r_[np.minimum(a,b)-.1,zt-.05]), tuple(np.r_[np.maximum(a,b)+.1,zt+.25]), 'greenwood')
    hk.palzak(m, 6.9, 3.3, 1.85, zt-.28, 1.6, tg=.5, lift=.34, lime=True, timber=GW, plank=(.30,.48,.36), limetip=False)
    m.stone([[-.75,-1.],[.75,-1.],[.75,1.],[-.75,1.]], z0, z0+.42, 'granite', c=ST, bev=.05); m.box((-.17,-.42,z0+.42), (.17,.42,z0+2.02), 'granite', c=(.42,.44,.47), along='z'); m.stone([[-.42,-.66],[.42,-.66],[.42,.66],[-.42,.66]], z0+2.0, z0+2.18, 'granite', c=ST, bev=.05); m.stone([[-.26,-.5],[.26,-.5],[.26,.5],[-.26,.5]], z0+2.18, z0+2.42, 'granite', c=ST, bev=.10)
BR = ('wood', (.5,.33,.26))
def keeper(m):
    """subokbang: the guard's small house beside the path"""
    hk.ashlar(m, -3., 3., -1.9, 1.9, -.2, .35, 1, seed=12); hk.body(m, [-2.4,-.8,.8,2.4], [-1.3,1.3], .35, 2.75, ['door','door','block'], ['block']*3, ['block'], ['block']); hk.gable(m, 6.8, 2.7, 1.45, 2.62, 1.3, lift=.22, sag=.2, lime=False, rh=.34, limetip=True, board=BR)
def wallrun(m, P, h=1.9, th=.26, tex='blockwall', zf=None, c=(1,1,1)):
    """a wall along a polyline with a tiled top; zf: ground height under a point"""
    P = np.asarray(P, float); zf = zf or (lambda x, y: 0.); run = 0.
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b-a); k = max(1, int(round(L/6))); l = L/k; an = np.degrees(np.arctan2(*(b-a)[::-1]))
        for j in range(k):
            p, q = a+(b-a)*j/k, a+(b-a)*(j+1)/k; z = min(float(zf(*p)), float(zf(*q)), float(zf(*((p+q)/2)))); w = Mesh(); u = [[run,0.],[run+l,0.],[run+l,-h-.25],[run,-h-.25]]; v = [[run+l,0.],[run,0.],[run,-h-.25],[run+l,-h-.25]]
            w.quad([[0,-th,-.25],[l,-th,-.25],[l,-th,h],[0,-th,h]], tex, u=u, c=c); w.quad([[l,th,-.25],[0,th,-.25],[0,th,h],[l,th,h]], tex, u=v, c=c); w.quad([[0,th,-.25],[0,-th,-.25],[0,-th,h],[0,th,h]], tex, c=c); w.quad([[l,-th,-.25],[l,th,-.25],[l,th,h],[l,-th,h]], tex, c=c)
            r = Mesh(); [hk.slope(r, l+.02, th+.24, .24, h+.02, s, .04, 0., tile=.225) for s in (1,-1)]; r.quad([[-l/2,-th-.2,h],[l/2,-th-.2,h],[l/2,-th-.2,h+.03],[-l/2,-th-.2,h+.03]], 'granite', c=(.8,.8,.8)); r.quad([[-l/2,th+.2,h],[l/2,th+.2,h],[l/2,-th-.2,h],[-l/2,-th-.2,h]], 'granite', c=(.8,.8,.8)); hk.ridge(r, [[-l/2-.02,0,h+.2],[0,0,h+.2],[l/2+.02,0,h+.2]], w=.2, h=.13, lime=False, cap=.075); w.add(r, move(l/2,0,0)); m.add(w, rot(an, (p[0],p[1],z))); run += l
def ring(m, x, y, z, gap=()):
    g = np.random.default_rng(int(x*7+99)); n = 26
    for i in range(n):
        if i in gap: continue
        q0, q1 = 2*np.pi*(i+.02)/n, 2*np.pi*(i+.98)/n; R = MR+.13; e = lambda r, q: [x+r*np.cos(q), y+r*np.sin(q)]; m.stone([e(R,q0),e(R,q1),e(R-.35,q1),e(R-.35,q0)], z-.4, z+.42+g.uniform(-.02,.02), 'granite', c=S3(g), bev=.03)
def third(m):
    """the mound that should not be there: a grey steel flat door set into the grass"""
    x, y = MOUND3; z = float(height(x, y)); ring(m, x, y, z, gap=(13,14,15)); q = Mesh(); d = -4.55; c = (.42,.43,.42)
    q.box((-.72,d,-.3), (-.50,d+1.9,2.42), 'plaster', c=(.7,.69,.66), along='z'); q.box((.50,d,-.3), (.72,d+1.9,2.42), 'plaster', c=(.7,.69,.66), along='z'); q.box((-.72,d,2.12), (.72,d+1.9,2.42), 'plaster', c=(.7,.69,.66)); q.box((-.50,d-.25,-.3), (.50,d+1.6,.03), 'granite', c=(.8,.8,.8))
    for a, b in (((-.50,d+.10,.03),(-.44,d+.34,2.12)), ((.44,d+.10,.03),(.50,d+.34,2.12)), ((-.44,d+.10,2.05),(.44,d+.34,2.12))): q.box(a, b, 'iron', c=(.20,.21,.21), along='z')
    q.quad([[-.44,d+.20,.03],[.44,d+.20,.03],[.44,d+.20,2.05],[-.44,d+.20,2.05]], 'steeldoor', u=[[0,1],[1,1],[1,0],[0,0]]); m.add(q, rot(-67, (x,y,z)))
def tomb(m):
    for x, y in MOUND:
        z = 19.45; ring(m, x, y, z)
        m.stone(np.array([[-1.55,-.9],[1.55,-.9],[1.55,.9],[-1.55,.9]])+[x,y-MR-1.9], z+.52, z+.96, 'granite', c=ST, bev=.03)                                          # the table where the soul comes out to play
        for sx in (-1.1,1.1):
            for sy in (-.55,.55): m.lathe([(.2,z-.05),(.31,z+.14),(.34,z+.27),(.31,z+.4),(.2,z+.54)], 'granite', 14, o=(x+sx,y-MR-1.9+sy,0), c=tuple(np.array(ST)*.93))
    wallrun(m, GOK, h=1.75, th=.27, zf=lambda x, y: 19.4); g = np.random.default_rng(4)
    for y, z in ((-53.5,19.45), (-60.5,19.2)): longstones(m, -14., 18.5, (y-.2,y+.2), z-.45, z+.05, g, lo=1.6, hi=2.6)
    for x in (-9.2,13.6): m.octa([(.55,0),(.55,.35),(.42,.42),(.42,.62),(.5,.66),(.5,.8),(.26,.86),(.24,2.15),(.34,2.22),(.34,2.34),(.2,2.4),(.27,2.62),(.2,2.86),(0,3.)], 'granite', 8, o=(x,-51.6,19.4), c=ST)     # pillars that show the soul its way home
    o = (2.2,-56.2,19.15); m.octa([(.72,0),(.72,.3),(.52,.42),(.36,.52),(.40,.95),(.36,1.02),(.62,1.2),(.66,1.32),(0,1.36)], 'granite', 8, o=o, c=ST)
    for a in np.linspace(0,2*np.pi,9)[:-1]+np.pi/8: u, v = o[0]+.42*np.cos(a), o[1]+.42*np.sin(a); m.box((u-.07,v-.07,o[2]+1.34), (u+.07,v+.07,o[2]+1.95), 'granite', c=ST, along='z')
    m.octa([(0,1.93),(.8,2.0),(.82,2.12),(.42,2.42),(.2,2.5),(.24,2.6),(.16,2.78),(0,2.92)], 'granite', 8, o=o, c=ST)
def lodge(D):
    """jaesil, the lodge where the rites were prepared: main house, gate row, long south row, walls, chimney, jars"""
    m = D['base']; BN = hk.BROWN; A = Mesh(); xs = [-6,-3.6,-1.2,1.2,3.6,6]; z0 = .62; hk.ashlar(A, -6.9, 6.9, -3.4, 2.9, -.2, z0-.05, 2, seed=21, cap=False); hk.pave(A, -6.6, 6.6, -3.15, 2.65, z0-.06, 33, size=.5, mat='granite'); hk.stairs(A, -.9, .9, -4.1, -3.4, -.05, .57, 'y-', 3); hk.stairs(A, 3.9, 5.1, -4., -3.4, -.05, .57, 'y-', 3)
    hk.body(A, xs, [-1.75,2.05], z0, 3.15, [None,'door','door',None,'door'], ['wall','win','wall','win','block'], ['block'], ['block'], lit=(('F',1),('F',2),('F',4)))
    for n, o in (('kitchen_shut',0.), ('kitchen_open',100.)): q = Mesh(); hk.bay(q, (-5.87,-1.75), (-3.73,-1.75), z0+.05, 3.15, 'plank', (0,-1), ('wood',BN), opn=o); D[n].add(q)
    for x in (-3.6,-1.2,1.2,3.6): A.box((x-.12,-2.97,z0+.08), (x+.12,-2.73,3.1), 'wood', c=BN, along='z'); A.lathe([(.25,z0-.02),(.25,z0+.06),(.19,z0+.1)], 'granite', 4, o=(x,-2.85,0), c=ST)
    A.box((-6.1,-2.95,3.1), (6.1,-2.75,3.34), 'wood', c=BN); A.box((-3.6,-2.9,z0+.22), (3.6,-2.76,z0+.42), 'wood', c=(.55,.42,.32))
    for i in range(12): A.box((-3.55+i*.6,-2.85,z0+.36), (-3.55+i*.6+.585,-1.78,z0+.42), 'wood', c=tuple(np.array((.80,.62,.46))*(.88+.2*h1(i)[0])), along='y')                      # the narrow wooden porch
    for i in range(4): A.box((1.25,-1.7+i*.94,z0+.36), (3.55,-1.7+i*.94+.92,z0+.42), 'wood', c=(.75,.58,.43), along='x')                                                                # the open wooden hall
    for q in ([[1.2,-1.7,z0],[1.2,2.,z0],[1.2,2.,3.1],[1.2,-1.7,3.1]], [[3.6,2.,z0],[3.6,-1.7,z0],[3.6,-1.7,3.1],[3.6,2.,3.1]], [[-6,-2.9,3.32],[-6,2.,3.32],[6,2.,3.32],[6,-2.9,3.32]]): A.quad(q, 'plaster', c=(.9,.87,.8))
    for x in (-2.4,0.): A.stone([[x-.62,-3.28],[x+.62,-3.28],[x+.62,-2.93],[x-.62,-2.93]], z0-.05, z0+.17, 'granite', c=ST, bev=.03)                                                   # stepping stones for shoes
    hk.palzak(A, 15.6, 4.65, 2.35, 2.95, 1.75, tg=.42, lift=.44, lime=False, rh=.42); K = [-5.95,-3.65,-1.7,2.,z0-.05,3.3]; ce = np.array([-4.8,.15,1.8])
    for q in ([[K[0],K[2],K[4]],[K[0],K[3],K[4]],[K[0],K[3],K[5]],[K[0],K[2],K[5]]], [[K[1],K[3],K[4]],[K[1],K[2],K[4]],[K[1],K[2],K[5]],[K[1],K[3],K[5]]], [[K[0],K[3],K[4]],[K[1],K[3],K[4]],[K[1],K[3],K[5]],[K[0],K[3],K[5]]]): q = np.array(q); n = np.cross(q[1]-q[0], q[2]-q[0]); A.quad(q if n@(ce-q[0]) > 0 else q[::-1], 'soot', c=(1.3,1.2,1.1))
    A.box((-4.5,-1.6,z0-.05), (-3.68,1.6,z0+.62), 'soot', c=(1.8,1.6,1.4)); F = D['fire']
    for y in (-.8,.6): A.lathe([(.40,z0+.60),(.42,z0+.64),(.36,z0+.72),(.2,z0+.79),(.05,z0+.81),(.05,z0+.86),(0,z0+.87)], 'iron', 22, o=(-4.08,y,0), c=(.05,.05,.055)); A.box((-4.53,y-.2,z0), (-4.49,y+.2,z0+.36), 'plain', c=(.01,.01,.01)); F.box((-4.545,y-.17,z0+.01), (-4.53,y+.17,z0+.26), 'glow', c=(1.,.33,.06))
    m.add(A); B = Mesh(); hk.ashlar(B, -6.6, 6.6, -1.9, 1.9, -.2, .32, 1, seed=22, cap=False); hk.pave(B, -6.3, 6.3, -1.6, 1.6, .3, 34, size=.5, mat='granite'); hk.body(B, [-6.,-3.6,-1.2,1.2,3.6,6.], [-1.45,1.45], .32, 2.9, ['block','block',None,'block','block'], ['door','door',None,'door','plank'], ['block'], ['block'], lit=(('B',1),))
    B.quad([[-1.2,-1.4,.33],[-1.2,1.4,.33],[-1.2,1.4,2.9],[-1.2,-1.4,2.9]], 'plaster'); B.quad([[1.2,1.4,.33],[1.2,-1.4,.33],[1.2,-1.4,2.9],[1.2,1.4,2.9]], 'plaster'); hk.gable(B, 13.8, 2.95, 1.6, 2.78, 1.45, lift=.26, sag=.2, lime=False, rh=.36, limetip=True, board=BR); G = Mesh(); hk.gable(G, 3.6, 3., 1.55, 3.45, 1.45, lift=.2, sag=.2, lime=False, rh=.36, limetip=True, board=BR); B.add(G)
    for y0, y1 in ((-1.56,-1.4),(1.4,1.56)): B.box((-1.3,y0,2.9), (1.3,y1,3.62), 'wood', c=BN)
    M = rot(-90, (-17.6,-7.6,0)); m.add(B, M)
    for n, o in (('lodge_gate_shut',0.), ('lodge_gate_open',-96.)): q = Mesh(); hk.bay(q, (-1.09,-1.3), (1.09,-1.3), .36, 2.9, 'plank', (0,-1), ('wood',(.46,.33,.25)), opn=o); D[n].add(q, M)
    C = Mesh(); xs = [-12.6+i*2.52 for i in range(11)]; hk.ashlar(C, -13.2, 13.2, -2., 2.3, -.2, .42, 1, seed=23, cap=False); hk.pave(C, -12.9, 12.9, -1.7, 2., .40, 35, size=.5, mat='granite'); hk.body(C, xs, [-1.5,1.5], .42, 2.95, ['block']*10, ['door','door','win','door','plank','plank','door','win','door','door'], ['block'], ['block'], lit=(('B',1),('B',6),('B',8))); hk.gable(C, 27., 3.05, 1.65, 2.82, 1.5, lift=.3, sag=.2, lime=False, rh=.36, limetip=True, board=BR); m.add(C, move(2.6,-15.4,0))
    wallrun(m, [(-17.6,-.9),(-17.6,15.2),(20.2,15.2),(20.2,-13.2)], h=1.75, th=.24, tex='rubble'); wallrun(m, [(-17.6,-14.4),(-17.6,-15.4),(-10.8,-15.4)], h=1.75, th=.24, tex='rubble')
    x, y = -8.6, 2.6; m.stone([[x-.5,y-.5],[x+.5,y-.5],[x+.5,y+.5],[x-.5,y+.5]], -.1, .35, 'granite', c=ST, bev=.04); Q = [(x-.4,y-.4),(x+.4,y-.4),(x+.4,y+.4),(x-.4,y+.4)]
    for i in range(4): a, b = Q[i], Q[(i+1)%4]; m.quad([[*a,.3],[*b,.3],[*b,3.3],[*a,3.3]], 'blockwall')
    cap = Mesh(); [hk.slope(cap, 1.3, .62, .3, 3.35, s, .04, 0., tile=.22) for s in (1,-1)]; hk.ridge(cap, [[-.65,0,3.6],[0,0,3.6],[.65,0,3.6]], w=.2, h=.14, lime=False); m.add(cap, move(x,y,0)); m.lathe([(.13,3.6),(.15,3.9),(.11,4.)], 'onggi', 10, o=(x,y,0), c=(.25,.2,.17))
    g = np.random.default_rng(9); hk.ashlar(m, 13.6, 18.4, -2.2, 2.6, -.1, .32, 1, seed=24, cap=False); hk.pave(m, 13.9, 18.1, -1.9, 2.3, .3, 36, size=.55, mat='granite')                                                # jars on a low stone terrace
    for i in range(15): k = g.uniform(.5,1.15); jx, jy = 14.3+(i%4)*1.12+g.uniform(-.1,.1), -1.4+(i//4)*1.05+g.uniform(-.1,.1); m.lathe([(r*k,.30+z*k) for r, z in ((.22,0),(.33,.14),(.42,.44),(.40,.64),(.29,.84),(.27,.88),(.31,.90),(.31,.95),(.18,1.02),(.05,1.05),(.05,1.10),(0,1.11))], 'onggi', 22, o=(jx,jy,0), c=tuple(np.array((.17,.095,.06))*g.uniform(.8,1.35)))
def pond_edge(m):
    g = np.random.default_rng(6); P = soften(np.r_[POND,POND[:1]], 2); run = np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; at = lambda t: np.array([np.interp(t,run,P[:,k]) for k in (0,1)]); t = 0.
    while t < run[-1]-.4:
        l = g.uniform(.5,1.15); a, b = at(t+.02), at(min(t+l-.02,run[-1])); d = unit(b-a); n = np.array([d[1],-d[0]]); w = g.uniform(.3,.5); q = np.array([a,b,b+n*w,a+n*w]); u, v = q[1]-q[0], q[2]-q[0]; q = q if u[0]*v[1]-u[1]*v[0] > 0 else q[::-1]; m.stone(q, -.7, .86+g.uniform(-.10,.08), 'granite', c=S3(g,.55,.85), bev=.06); t += l
def bench(m, x, y, deg):
    q = Mesh(); [q.box((-.8,-.2+k*.14,.42), (.8,-.09+k*.14,.46), 'wood', c=(.55,.42,.32)) for k in range(3)]; [q.box((s*.6-.05,-.18,0), (s*.6+.05,.18,.42), 'granite', c=(.8,.8,.8), along='z') for s in (-1,1)]; m.add(q, rot(deg, (x,y,float(height(x,y)))))
def board(m, x, y, deg):
    """an information board with nothing on it"""
    q = Mesh(); w = (.45,.33,.25); [q.box((s*.62-.04,-.04,0), (s*.62+.04,.04,1.05), 'wood', c=w, along='z') for s in (-1,1)]; T = np.eye(4); c, s = np.cos(.75), np.sin(.75); T[1:3,1:3] = [[c,-s],[s,c]]; T[2,3] = 1.08; p = Mesh(); p.box((-.75,-.45,-.03), (.75,.45,.03), 'wood', c=w); p.quad([[-.69,-.39,.034],[.69,-.39,.034],[.69,.39,.034],[-.69,.39,.034]], 'plaster', c=(.95,.95,.93)); q.add(p, T); m.add(q, rot(deg, (x,y,float(height(x,y)))))
def fence(m, P, h=.85):
    P = soften(P, 2); run = np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n = int(run[-1]/1.9); q = [np.array([np.interp(run[-1]*i/n,run,P[:,k]) for k in (0,1)]) for i in range(n+1)]; z = [float(height(*a)) for a in q]
    for a, za in zip(q, z): m.tube([[*a,za-.2],[*a,za+h]], .055, 'wood', 7, c=(.5,.4,.3))
    for i in range(n):
        for hh in (.38,.74): m.tube([[*q[i],z[i]+hh],[*q[i+1],z[i+1]+hh]], .038, 'wood', 6, c=(.55,.44,.34))
def towers():
    """empty apartment blocks: x, y, base z, half length, half depth, height, turn. far = the real skyline to the south, near = the ones that come closer"""
    g = np.random.default_rng(77); far, near = [], []
    for i in range(34): a = np.radians(-158+i*4.35+g.uniform(-1.2,1.2)); r = g.uniform(470,690); far.append([15+r*np.cos(a),-150+r*np.sin(a),2,g.choice([15.,22.,29.]),6.2,2.9*g.integers(22,29),float(g.choice([-14,8,30,52]))])
    for a, r in ((-172,205),(-157,190),(-141,215),(-124,200),(-108,222),(-92,205),(-75,226),(-58,208),(-41,232),(-24,215),(-7,240),(12,232),(168,226),(150,238)): t = np.radians(a); near.append([45+r*np.cos(t),-225+r*np.sin(t),3,g.choice([15.,22.]),6.2,2.9*g.integers(27,34),a+90.])
    north = [[x, y, 22., hl, 6.2, 2.9*n, d] for x, y, hl, n, d in ((-118,64,22.,31,14),(-66,92,22.,34,6),(-12,76,15.,30,-4),(34,98,22.,35,2),(86,80,22.,32,-8),(140,96,15.,34,-14),(186,60,22.,30,-22))]
    return np.array(far), np.array(near), np.array(north)
# x, y, heading (0 looks to -y, 90 to +x)
STONES = dict(official=[(-7.6,-57.2,90),(12.2,-57.2,-90)], general=[(-7.6,-63.4,90),(12.2,-63.4,-90)], horse=[(-9.9,-57.4,90),(14.5,-57.4,-90),(-9.9,-63.6,90),(14.5,-63.6,-90)], sheep=[(-10.9,-46.5,-90),(14.9,-46.,90),(-8.2,-34.6,-150),(12.2,-33.6,150)], tiger=[(-11.2,-41.4,-90),(15.,-40.8,90),(-3.,-33.4,180),(7.,-32.8,180)])
GROUPS = ['base','path_hi','path_lo','path_lo_far','shrine_shut','shrine_open','spirit_shut','spirit_open','lodge_gate_shut','lodge_gate_open','kitchen_shut','kitchen_open','fire','third','bulb']
def build():
    D = {k: Mesh() for k in GROUPS}; B = D['base']; F = fr(TC, A0); a, b, c = Mesh(), Mesh(), Mesh(); path(a, b, c); D['path_hi'].add(a, F); D['path_lo'].add(b, F); D['path_lo_far'].add(c, F)
    q = Mesh(); gate(q); B.add(q, fr(l2w(TC, A0, (.25,-79.6)), A0, 4.)); q = Mesh(); flags(q, (3.6,5.5,-77.6,-75.7), 4.24, 77, cell=.62); B.add(q, F)                                 # the square of stones where the king bowed
    P = {k: Mesh() for k in GROUPS}; pavilion(P); M = fr(TC, A0, 7.2); [D[k].add(P[k], M) for k in GROUPS if P[k].n]
    q = Mesh(); stele(q); B.add(q, rot(A0, (30.,-129.2,float(height(30.,-129.2))+.05))); q = Mesh(); keeper(q); B.add(q, rot(A0-90, (22.2,-153.4,float(height(22.2,-153.4))+.05)))
    q = Mesh(); flags(q, (-1.55,7.4,-12.6,-10.75), 7.38, 401, cell=.62); flags(q, (5.95,7.9,-10.75,-5.2), 7.34, 402, cell=.62); D['path_hi'].add(q, F)                               # the raised path turns to the east stairs
    tomb(B); L = {k: Mesh() for k in GROUPS}; lodge(L); [D[k].add(L[k], fr(JC, JA, 1.75)) for k in GROUPS if L[k].n]
    third(D['third']); D['bulb'].lathe([(0,-.09),(.07,-.05),(.09,0),(.07,.05),(0,.09)], 'glow', 10, c=(1.,.95,.85)); pond_edge(B); [bench(B, *b) for b in ((101.8,-238,90),(110.2,-214,-90),(29.5,-268,0),(84,-267.6,180))]; board(B, 21.5, -219.5, 20); board(B, 100.6, -271, 120); fence(B, [(34,-267.0),(44,-267.2),(52,-267.5)]); fence(B, [(62.5,-268.3),(70,-269),(80,-271)]); return D
if __name__ == '__main__':
    import time; t = time.time(); D = build()
    for k, v in D.items(): print(k, v.n, v.tris)
    print(round(time.time()-t, 1), 's')
