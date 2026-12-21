"""python figure.py    the two figures in evening dress: the dense model from the picture, cleaned and thinned out, coloured from the picture itself -> data/fig_man.npz, data/fig_lady.npz (x across, front to -y, stands on z = 0)"""
import sys, pathlib, numpy as np, cv2, trimesh, fast_simplification as fs; from scipy import ndimage as nd; from scipy.sparse import coo_matrix; from skimage.measure import marching_cubes; from skimage.morphology import convex_hull_image, disk
FACES = dict(man=150000, lady=96000)
def smooth(V, F, n, a=.5, b=-.52):
    i = np.concatenate([F[:, 0], F[:, 1], F[:, 2], F[:, 1], F[:, 2], F[:, 0]]); j = np.concatenate([F[:, 1], F[:, 2], F[:, 0], F[:, 0], F[:, 1], F[:, 2]]); W = coo_matrix((np.ones(len(i)), (i, j)), (len(V), len(V))).tocsr(); W.data[:] = 1; d = np.maximum(np.asarray(W.sum(1)).ravel(), 1)[:, None]
    for _ in range(n):
        for k in (a, b): V = V + k * (W @ V / d - V)
    return V
def figure(who, tall):
    m = trimesh.load(f'ref/{who}_dense.glb', force='mesh', process=False); V = np.asarray(m.vertices, float); V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); lo, hi = V.min(0), V.max(0); k = tall / (hi[2] - lo[2]); V = (V - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k
    # its points lie 1 mm apart: fill cells of 2.5 mm, close them, fill the inside, and take one closed skin around it
    h = .0025; pad = 8; o = V.min(0) - pad * h; dim = np.ceil((V.max(0) - o) / h).astype(int) + pad; X = np.zeros(dim, bool); T = np.asarray(m.triangles_center, float); T = (np.stack([T[:, 0], -T[:, 2], T[:, 1]], 1) - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k
    A = V[np.asarray(m.faces)]; e = np.maximum(np.maximum(np.linalg.norm(A[:, 0] - A[:, 1], axis=1), np.linalg.norm(A[:, 1] - A[:, 2], axis=1)), np.linalg.norm(A[:, 2] - A[:, 0], axis=1)); A = A[e > h * .7]; e = e[e > h * .7]; B = []                                # where it is smooth its faces are large: fill those with points
    for lv in (2, 4, 8, 16, 32, 64, 128): w = (e / (h * .7) <= lv) & (e / (h * .7) > lv / 2); u, v = np.meshgrid(np.arange(lv * 2 + 1), np.arange(lv * 2 + 1)); g = u + v <= lv * 2; u, v = u[g] / lv / 2, v[g] / lv / 2; B += [(q[:, None, 0] + u[None, :, None] * (q[:, 1] - q[:, 0])[:, None] + v[None, :, None] * (q[:, 2] - q[:, 0])[:, None]).reshape(-1, 3) for q in (np.array_split(A[w], max(1, w.sum() * lv * lv // 4000000)) if w.any() else [])]
    for q in (V, T, *B): X[tuple(((q - o) / h).astype(int).T)] = True
    shell = nd.binary_closing(X, nd.generate_binary_structure(3, 1), 2); X = nd.binary_fill_holes(shell)
    for z in range(dim[2]):
        q = nd.binary_fill_holes(shell[:, :, z]); zz = (z * h + o[2]) / tall
        if .80 < zz < .872 and q.any(): q = nd.binary_fill_holes(nd.binary_closing(np.pad(q, 9), disk(8))[9:-9, 9:-9])                        # seams on the shoulders
        elif zz > .872 and q.any(): c = convex_hull_image(q); q = c if q.sum() < .93 * c.sum() else q                                        # the smooth head has cracks in it
        X[:, :, z] |= q
    X = nd.binary_closing(np.pad(X, 4), nd.generate_binary_structure(3, 1), 3)[4:-4, 4:-4, 4:-4]
    lab, n = nd.label(X); X = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:]); f = nd.gaussian_filter(X.astype(np.float32), 1.0); z0 = int((.878 * tall - o[2]) / h); w = np.clip((np.arange(dim[2]) - z0) / 8, 0, 1); f = f * (1 - w) + nd.gaussian_filter(X.astype(np.float32), 3.5 if who == 'man' else 1.6) * w; V, F, _, _ = marching_cubes(f, .55); V = V * h + o + h / 2; V = smooth(V, F, 6); print(who, 'solid', round(X.sum() * h ** 3, 4), 'm3,', len(F), 'faces')
    V, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_count=FACES[who], agg=5); V = V.astype(float); V[:, 2] -= V[:, 2].min(); V *= tall / V[:, 2].max(); t = trimesh.Trimesh(V, F, process=False); F = F if t.volume > 0 else F[:, ::-1]; t = trimesh.Trimesh(V, F, process=False); e = np.unique(np.sort(t.edges, axis=1), axis=0, return_counts=True)[1]
    print('  ', len(V), len(F), 'open edges', int((e == 1).sum()), 'size', np.ptp(V, axis=0).round(3), 'volume', round(float(t.volume), 4)); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, q], fn) for q in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    a = cv2.imread(f'ref/{who}_cut.png', -1); al = a[..., 3] > 128; lab, k = nd.label(al); al = lab == 1 + np.argmax(nd.sum(al, lab, range(1, k + 1))); y, x = np.where(al); box = x.min(), x.max(), y.min(), y.max(); q = (a[..., 2::-1] / 255.) ** 2.2; ins = nd.binary_erosion(al, iterations=5); at = nd.distance_transform_edt(~ins, return_distances=False, return_indices=True); q = np.stack([nd.median_filter(q[..., c], 5) for c in range(3)], -1)[at[0], at[1]]
    lo, hi = V.min(0), V.max(0); X = box[0] + (V[:, 0] - lo[0]) / (hi[0] - lo[0]) * (box[1] - box[0]); Y = box[3] - (V[:, 2] - lo[2]) / (hi[2] - lo[2]) * (box[3] - box[2]); xi, yi = np.clip(np.round(X).astype(int), 0, a.shape[1] - 1), np.clip(np.round(Y).astype(int), 0, a.shape[0] - 1); c = q[yi, xi]; z = V[:, 2] / tall; ax = abs(V[:, 0]) / tall; front = -N[:, 1]
    base = np.array([.016, .016, .018]) if who == 'man' else np.array([.008, .044, .027]); neck = .868 if who == 'man' else .845; pale = c.min(1) > .30; head = z > neck; hand = pale & (z < .56) & (z > .36) & (ax > .085); skin = head & (pale | (front < .1)) | hand; side = ~head & ~hand & (front < .12); c = np.where(side[:, None], base, c); c = np.where(((z < neck) & ~hand & (front >= .12) & (z < .60) & pale)[:, None], base, c)
    if who == 'man': shirt = pale & (ax < .062) & (z > .60) & (front >= .12); c = np.where((~skin & ~shirt & ~head)[:, None], np.minimum(c, .026), c)                       # black is black, also where the picture bled
    if who == 'lady': skin |= head; c = np.where((~skin & (c.min(1) > .16))[:, None], base, c)
    c = np.where((head & skin)[:, None], np.clip(c, .42, .72) if True else c, c); np.savez(f'data/fig_{who}.npz', P=V.astype(np.float32), N=N.astype(np.float32), F=F.astype(np.int32), c=c.astype(np.float32), skin=skin); return V, N, F, c, skin
if __name__ == '__main__':
    o = []
    for who, tall in (('man', 1.84), ('lady', 1.76)):
        if not pathlib.Path(f'ref/{who}_dense.glb').exists(): print(who, 'is not here yet'); continue
        V, N, F, c, skin = figure(who, tall)
        for yaw in (0, 40, 90, 180):                                                                       # a quick look: painted back to front
            r = np.radians(yaw); R = np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]]); p = V @ R.T; n = N @ R.T; im = np.full((960, 420, 3), 90, np.uint8); s = 500; fc = p[F].mean(1); od = np.argsort(-fc[:, 1]); L = np.array([-.4, -.8, .45]); L = L / np.linalg.norm(L); sh = (.35 + .75 * np.clip(n @ L, 0, 1))[:, None]; col = (np.clip(c * sh, 0, 1) ** (1 / 2.2) * 255); uv = np.stack([210 + p[:, 0] * s, 940 - p[:, 2] * s], 1); fnn = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]])[:, 1] < 0
            for i in od:
                if fnn[i]: cv2.fillConvexPoly(im, np.round(uv[F[i]] * 16).astype(np.int32), tuple(col[F[i]].mean(0)[::-1].tolist()), 8, 4)
            o.append(im)
    if o: cv2.imwrite('shots/q/fig.jpg', np.hstack(o), [1, 92])
