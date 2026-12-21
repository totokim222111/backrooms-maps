"""python check.py <file.glb>...   file against the rules of the format that matter here: ranges, sizes, indices, pictures"""
import sys, json, struct, numpy as np; from pathlib import Path
CT={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
def read(f):
    b=Path(f).read_bytes(); n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(B,CT[a['componentType']],a['count']*NC[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
    return j,acc
if __name__=='__main__':
    for f in sys.argv[1:]:
        j,acc=read(f); bad=0; deg=0; T=0
        for m in j['meshes']:
            for p in m['primitives']:
                P=acc(p['attributes']['POSITION']); I=acc(p['indices']).ravel(); T+=len(I)//3; bad+=int(I.max()>=len(P))+int(not np.isfinite(P).all()); 
                for k,i in p['attributes'].items(): a=acc(i); bad+=int(len(a)!=len(P)); bad+=int(a.dtype.kind=='f' and not np.isfinite(a).all())
                N=acc(p['attributes']['NORMAL']) if 'NORMAL' in p['attributes'] else np.array([[0,0,1.]]); bad+=int(abs(np.linalg.norm(N,axis=1)-1).max()>.01); t=P[I].reshape(-1,3,3); deg+=int((np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)<1e-12).sum())
        miss=[i['uri'] for i in j.get('images',[]) if not (Path(f).parent/i['uri']).exists()]; print(Path(f).name,'triangles',T,'faults',bad,'empty triangles',deg,'missing pictures',miss,'ext',j.get('extensionsUsed'))
