# lighter copy of the mall for games: same plan, fewer sides on round things, fewer leaflets -> game/work/data
cd "$(dirname "$0")" && mkdir -p work && cd work && cp ../../{kit,parts,city,prep,bake,rt,bvh,mats,tex}.py . && rm -rf gl && cp -r ../../gl gl && mkdir -p data
[ -e tex ] || cmd //c "mklink /J tex ..\\..\\tex" > /dev/null
python - <<'PY'
import re
def E(f, *r):
    s = open(f, encoding='utf-8').read()
    for a, b in r: assert s.count(a) == 1, (f, s.count(a), a); s = s.replace(a, b)
    open(f, 'w', encoding='utf-8').write(s)
E('kit.py', ("caps=True, closed=False, vs=1.):\n", "caps=True, closed=False, vs=1.):\n        n = n if r_big(r) else 6 if np.max(r) > .04 else 4; caps = caps and np.max(r) > .03; P = thin(P, r) if not closed and np.ndim(r) == 0 else P\n"),
  ("us=None):\n", "us=None):\n        q_ = float(np.max(np.asarray(prof)[:, 0])); n = 48 if n >= 90 else max(5 if q_ < .08 else 8, int(round(n * .5))) if q_ < .4 else max(12, int(round(n * .55)))\n"), ("c=(1, 1, 1), seg=2):\n", "c=(1, 1, 1), seg=2):\n        seg = 1\n        if (np.asarray(hi, float) - lo).max() < .3: return s.box(lo, hi, m, c)\n"),
  ("class Mesh:", '''def r_big(r): return np.max(r) > .2
def thin(P, r):
    """leaves out the points of a line that lie on it"""
    P = np.asarray(P, float)
    if len(P) < 3: return P
    keep = [0]
    for i in range(1, len(P) - 1):
        a, b, c = P[keep[-1]], P[i], P[i + 1]; d = c - a; l = np.linalg.norm(d); e = np.linalg.norm(np.cross(d, b - a)) / max(l, 1e-9)
        if e > .12 * float(np.max(r)) or np.linalg.norm(b - a) > 3.: keep.append(i)
    return P[keep + [len(P) - 1]]
class Mesh:'''))
s = open('parts.py', encoding='utf-8').read(); s = s.replace("for e in (0., .5):", "for e in (.25,):").replace("w = s * .50 * np.sin", "w = s * .52 * np.sin").replace("wd = T[j] * .021 * s", "wd = T[j] * .040 * s"); s = s.replace("k = 13; q = np.linspace(0, 1, k)", "k = 9; q = np.linspace(0, 1, k)").replace("T[j] * .040 * s", "T[j] * .056 * s").replace("for i in range(16): a = g.uniform(0, 6.28); q = r", "for i in range(9): a = g.uniform(0, 6.28); q = r"); s = s.replace("t = np.linspace(-np.pi / 2, np.pi / 2, 9); m.lathe([(r * np.cos(q) + 1e-5", "t = np.linspace(-np.pi / 2, np.pi / 2, 6 if r > .08 else 4); m.lathe([(r * np.cos(q) + 1e-5"); s = s.replace("for i in range(12): q, r = g.uniform(0, 6.28), g.uniform(0, .034); o.lathe", "for i in range(12):\n        q, r = g.uniform(0, 6.28), g.uniform(0, .034); 0 and o.lathe"); open('parts.py', 'w', encoding='utf-8').write(s)
PY
python -u city.py | tail -9 && python -u prep.py
