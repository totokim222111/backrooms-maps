"""a small writer for binary glTF"""
import json, struct, numpy as np
class Glb:
    def __init__(s, who): s.b, s.n = [], 0; s.ext = set(); s.J = dict(asset=dict(version='2.0', generator=who, copyright='CC BY 4.0 totokim222111'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
    def view(s, raw, target=None):
        raw += b'\0' * (-len(raw) % 4); v = dict(buffer=0, byteOffset=s.n, byteLength=len(raw)); s.b.append(raw); s.n += len(raw); s.J['bufferViews'].append(v)
        if target: v['target'] = target
        return len(s.J['bufferViews']) - 1
    def acc(s, a, kind, target=34962, mm=False, norm=False):
        a = np.ascontiguousarray(a); d = dict(bufferView=s.view(a.tobytes(), target), componentType={'f4': 5126, 'u4': 5125, 'u2': 5123, 'u1': 5121}[a.dtype.str[1:]], count=len(a), type=kind)
        if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
        if norm: d['normalized'] = True
        s.J['accessors'].append(d); return len(s.J['accessors']) - 1
    def normals(s, n):
        """unit vectors in four bytes (KHR_mesh_quantization)"""
        q = np.zeros((len(n), 4), 'i1'); q[:, :3] = np.round(np.clip(n, -1, 1) * 127); v = s.view(q.tobytes(), 34962); s.J['bufferViews'][v]['byteStride'] = 4; s.ext.add('KHR_mesh_quantization'); s.J['extensionsRequired'] = ['KHR_mesh_quantization']; s.J['accessors'].append(dict(bufferView=v, componentType=5120, count=len(q), type='VEC3', normalized=True)); return len(s.J['accessors']) - 1
    def picture(s, f): s.J['images'].append(dict(bufferView=s.view(f.read_bytes()), mimeType='image/jpeg', name=f.stem)); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0)); return len(s.J['textures']) - 1
    def mat(s, **k): s.J['materials'].append(k); return len(s.J['materials']) - 1
    def mesh(s, name, prims): s.J['meshes'].append(dict(name=name, primitives=prims)); return len(s.J['meshes']) - 1
    def node(s, root=False, **k): s.J['nodes'].append(k); i = len(s.J['nodes']) - 1; (s.J['scenes'][0]['nodes'].append(i) if root else None); return i
    def index(s, t, n): return s.acc(np.asarray(t).ravel().astype('<u2' if n < 65535 else '<u4'), 'SCALAR', 34963)
    def save(s, f):
        if s.ext: s.J['extensionsUsed'] = sorted(s.ext)
        J = {k: v for k, v in s.J.items() if v != []}; J['buffers'] = [dict(byteLength=s.n)]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + s.n) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', s.n, 0x004E4942) + b''.join(s.b)); print(f.name, round(f.stat().st_size / 1e6, 1), 'MB', len(J['nodes']), 'nodes', flush=True)
