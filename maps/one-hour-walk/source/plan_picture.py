"""python plan_picture.py    the place from above, by the light on its floors -> out/preview/plan.jpg"""
from common import *; import cv2
from light import AL
p = Plan(); s = np.zeros((p.h, p.w, 3), np.float32); GAIN = {1: .9, 2: 1.2, 3: .75, 4: 3., 5: 1.1, 6: 1.1, 7: 4., 8: 1.3, 9: 1.5, 10: 2.6, 11: 1.1, 12: 1.}
for n in range(1, 13):
    d = np.load(WORK / f'light_{n:02d}.npz'); ch = np.load(WORK / f'charts_{n:02d}.npz')['charts']; ox, oy = origin(n); O = d['O'].astype(np.float32) + d['Q'].astype(np.float32).sum(-1, keepdims=True) * np.array([1.16, .99, .60], np.float32)
    for q in ch[ch[:, 0] == 0]: u, v, w, h, b0, b1 = [int(x) for x in q[1:7]]; a = cv2.resize(O[v * 2:(v + h) * 2, u * 2:(u + w) * 2], (w // 2, h // 2), interpolation=cv2.INTER_AREA); k = np.s_[oy + b1:oy + b1 + h // 2, ox + b0:ox + b0 + w // 2]; m = p.zf[k] < p.zc[k]; s[k][m] = a[m] * GAIN[n]
c = AL[(p.mat >> 5) & 31]; c = c / c.max(-1, keepdims=True); a = s * (.35 + .65 * c) * 1.5; a = a / (1 + a * .6); im = (np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1, :, ::-1]; im = cv2.resize(im, (1760, 1320), interpolation=cv2.INTER_AREA)
for n, (i, j) in enumerate(RING, 1): x, y = i * 440 + 34, (2 - j) * 440 + 62; cv2.putText(im, str(n), (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (20, 20, 20), 10, cv2.LINE_AA); cv2.putText(im, str(n), (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 2, cv2.LINE_AA)
(OUT / 'preview').mkdir(exist_ok=True); cv2.imwrite(str(OUT / 'preview/plan.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
