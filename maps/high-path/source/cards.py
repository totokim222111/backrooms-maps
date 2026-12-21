"""cards.py: the painted stone figures -> web/tex/c0..c6.png (1024, colour bled past the edge) and web/pack/cards.json (width/height)."""
import json,numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, binary_opening, label
N=['official','general','horse','sheep','tiger','official_f','general_f']; hgt=dict(official=2.25,general=2.45,horse=1.25,sheep=.95,tiger=1.05,official_f=2.25,general_f=2.45); out={}
for i,n in enumerate(N):
    a=np.asarray(Image.open(f'art/statue/{n}.png').convert('RGBA')).astype(np.float32); m=a[...,3]>110; m=binary_opening(m,iterations=2); L,k=label(m); big=np.argmax(np.bincount(L.ravel())[1:])+1; m=L==big; ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; pad=6; h=y1-y0; w=x1-x0
    al=np.where(m,a[...,3],0); idx=edt(a[...,3]<200,return_distances=False,return_indices=True); rgb=a[...,:3][idx[0],idx[1]]; im=np.dstack([rgb,al]).clip(0,255).astype('u1')
    c=Image.fromarray(im).crop((x0-pad,y0-pad,x1+pad,y1+pad)).resize((1024,1024),Image.LANCZOS); c.save(f'web/tex/c{i}.png'); mean=(rgb[m].mean(0)/255).round(3).tolist(); out[n]=dict(i=i,w=round((w+2*pad)/(h+2*pad)*hgt[n],3),h=hgt[n]); print(n,out[n],mean)
json.dump(out,open('web/pack/cards.json','w'))
