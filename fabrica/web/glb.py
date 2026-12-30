import json, struct, numpy as np
T={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def lee(f):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); b=d[28+n:]
    def a(i):
        A=j['accessors'][i]; V=j['bufferViews'][A['bufferView']]; t=T[A['componentType']]; c=C[A['type']]; o=V.get('byteOffset',0)+A.get('byteOffset',0); s=V.get('byteStride') or c*np.dtype(t).itemsize; w=s//np.dtype(t).itemsize
        x=np.frombuffer(b,t,(A['count']-1)*w+c,o)
        x=np.lib.stride_tricks.as_strided(x,(A['count'],c),(s,np.dtype(t).itemsize)).copy(); return x
    P=[{**{k:a(v) for k,v in p['attributes'].items()},'I':a(p['indices']).ravel().astype(np.int64)} for m in j['meshes'] for p in m['primitives']]
    return j,P,a
