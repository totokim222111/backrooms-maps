"""python tools/sheet.py out.jpg cols width a.png b.png ...     contact sheet"""
import sys, pathlib, cv2, numpy as np
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = []
for f in sys.argv[4:]: a = cv2.imread(f); a = cv2.resize(a, (w, round(a.shape[0] * w / a.shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(a, pathlib.Path(f).stem, (10, 26), 0, .8, (0, 0, 0), 4); cv2.putText(a, pathlib.Path(f).stem, (10, 26), 0, .8, (255, 255, 255), 1); I.append(a)
while len(I) % c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o, np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)]), [1, 90])
