"""GLB 勘景用静态遮蔽。保持相机、顶点坐标、三角面和可拆集合不变。

在 Windows 上使用制作机已安装的 Blender 5.1 附带的 Embree 4。
颜色和法线共享原先每顶点 12 字节。只改网页勘景用 GLB，不改变 .blend 的光照。
参考 https://github.com/RenderKit/embree/tree/v4.4.0/include/embree4
及 https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0/Khronos/KHR_mesh_quantization
"""
from __future__ import annotations

import argparse
import ctypes as ct
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import struct
import time

import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent.parent
CACHE=BASE.parent/'.cache'/'public_assets'/'shelter'
EXT='KHR_mesh_quantization'
COUNT=4
STRIDE=12*COUNT*4
ALGORITHM='hemi-01'
DLL=Path(os.environ.get('ProgramFiles','C:/Program Files'))/'Blender Foundation/Blender 5.1/blender.shared/embree4.dll'


def aligned(n):
    storage=np.empty(n*4+63,dtype=np.uint8)
    offset=(-storage.ctypes.data)%64
    return storage[offset:offset+n*4].view('<f4')


class Sky:
    """Occlusion queries for validated, identity-transformed triangle primitives only."""
    def __init__(self):
        if not DLL.is_file():raise FileNotFoundError(DLL)
        with os.add_dll_directory(str(DLL.parent)):
            self.lib=ct.CDLL(str(DLL))
        def bind(name,r,*args):
            fn=getattr(self.lib,'rtc'+name)
            fn.argtypes=list(args)
            fn.restype=r
            return fn
        p=ct.c_void_p
        u=ct.c_uint
        sz=ct.c_size_t
        make=bind('NewDevice',p,ct.c_char_p)
        self.dispose=bind('ReleaseDevice',None,p)
        self.error=bind('GetDeviceError',u,p)
        self.device=make(b'threads=2')
        if not self.device:raise RuntimeError('Embree device unavailable')
        self.sc=bind('NewScene',p,p)(self.device)
        self.close_scene=bind('ReleaseScene',None,p)
        self.geometry=bind('NewGeometry',p,p,u)
        self.buffer=bind('SetNewGeometryBuffer',p,p,u,u,u,sz,sz)
        self.commit_geometry=bind('CommitGeometry',None,p)
        self.attach=bind('AttachGeometry',u,p,p)
        self.release=bind('ReleaseGeometry',None,p)
        self.commit_scene=bind('CommitScene',None,p)
        self.occluded=bind('Occluded4',None,p,p,p,p)
        self.mask=aligned(COUNT).view('<i4')
        self.mask[:]=-1
        self.check()

    def __enter__(self):return self

    def __exit__(self,*args):
        self.close_scene(self.sc)
        self.dispose(self.device)

    def check(self):
        status=self.error(self.device)
        if status:raise RuntimeError(f'Embree status {status}')

    def add(self,vertices,triangles):
        xyz=np.ascontiguousarray(vertices,dtype='<f4').reshape((-1,3))
        indices=np.ascontiguousarray(triangles,dtype='<u4').reshape((-1,3))
        if not len(indices) or not np.isfinite(xyz).all() or indices.max()>=len(xyz):
            raise ValueError('Invalid geometry')
        geom=self.geometry(self.device,0)
        if not geom:raise MemoryError('Geometry')
        try:
            # Embree format FLOAT3 positions and UINT3 triangle indices.
            for what,fmt,src in ((1,0x9003,xyz),(0,0x5003,indices)):
                ptr=self.buffer(geom,what,0,fmt,12,len(src))
                if not ptr:raise MemoryError('Ray query buffers')
                ct.memmove(ptr,src.ctypes.data,src.nbytes)
            self.commit_geometry(geom)
            self.attach(self.sc,geom)
            self.check()
        finally:
            self.release(geom)

    def commit(self):
        self.commit_scene(self.sc)
        self.check()

    def probes(self,positions):
        n=len(positions)
        rows=(n+COUNT-1)//COUNT
        rays=aligned(rows*12*COUNT).reshape(rows,12,COUNT)
        rays.fill(0)
        rays[:,:3,:]=np.pad(positions,((0,rows*COUNT-n),(0,0)),mode='edge').reshape(rows,COUNT,3).transpose(0,2,1)
        rays[:,3]=.002
        rays[:,9].view('<u4').fill(0xffffffff)
        mask=self.mask.ctypes.data
        start=rays.ctypes.data
        end=start+rows*STRIDE
        fire,scene=self.occluded,self.sc
        def visible(direction,reach):
            if direction.ndim==1:
                rays[:,4:7,:]=direction[None,:,None]
            else:
                dirs=np.pad(direction,((0,rows*COUNT-n),(0,0)),mode='edge')
                rays[:,4:7,:]=dirs.reshape(rows,COUNT,3).transpose(0,2,1)
            rays[:,8,:]=reach
            for ptr in range(start,end,STRIDE):
                fire(mask,scene,ptr,None)
            self.check()
            return (rays[:,8,:].reshape(-1)[:n]>0).astype('f4')
        return visible


def smoke():
    with Sky() as s:
        s.add([[0,0,0],[0,0,2],[2,0,0]],[[0,1,2]])
        s.commit()
        a=np.asarray([[.2,1,.2],[0,1,3],[.3,-1,.3],[.1,4,.1],[1.7,1,1]]*23,dtype='f4')
        sample=s.probes(a)
        v=np.array([0,-1.,0],dtype='f4')
        for actual,ok in [(sample(v,2.5),[0,1,1,1,1]),(sample(-v,2.5),[1,1,0,1,1]),
                          (sample(np.tile(v,(len(a),1)),6.25),[0,1,1,0,1])]:
            if list(actual)!=ok*23:raise ValueError(('Ray validation',actual[:10]))
    print('checked 345 rays')


class Model:
    """Preserve original buffer ranges. Only the existing packed normal stream is repurposed."""
    def __init__(self,src):
        with src.open('rb') as f:
            magic,version,size,count,kind=struct.unpack('<4sIII4s',f.read(20))
            if (magic,version,size,kind)!=(b'glTF',2,src.stat().st_size,b'JSON'):
                raise ValueError(src)
            self.meta=g=json.loads(f.read(count))
            n,typ=struct.unpack('<I4s',f.read(8))
            if typ!=b'BIN\0' or n!=size-count-28 or len(g['buffers'])!=1 or g.get('images'):
                raise ValueError('Only single-buffer GLB authored by scout/build.py is supported')
            if any(set(o)-{'name','mesh'} for o in g['nodes']) or len(g['nodes'])!=len(g['meshes']):
                raise ValueError('Expected plain, identity-transformed mesh nodes')
            self.binary=bytearray(n)
            if f.readinto(self.binary)!=n:raise EOFError(src)
        self.parts=[v for mesh in g['meshes'] for v in mesh['primitives']]
        if any(v.get('mode',4)!=4 for v in self.parts):raise ValueError('Expected triangle meshes')

    def view(self,index):
        acc=self.meta['accessors'][index]
        buf=self.meta['bufferViews'][acc['bufferView']]
        width={'SCALAR':1,'VEC3':3,'VEC4':4}[acc['type']]
        dtype=np.dtype({5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']])
        stride=buf.get('byteStride',width*dtype.itemsize)
        off=acc.get('byteOffset',0)
        if stride*(acc['count']-1)+width*dtype.itemsize+off>buf['byteLength']:
            raise ValueError('Invalid accessor length')
        return np.ndarray((acc['count'],width),dtype,buffer=self.binary,
                          offset=buf.get('byteOffset',0)+off,strides=(stride,dtype.itemsize))

    def shading(self,part,colors):
        attr=part['attributes']
        normal=attr['NORMAL']
        acc=self.meta['accessors'][normal]
        buf=self.meta['bufferViews'][acc['bufferView']]
        if (set(attr)!={'NORMAL','POSITION'} or acc.get('byteOffset') or
                acc['componentType']!=5126 or buf.get('byteStride',12)!=12 or
                buf['byteLength']!=acc['count']*12):
            raise ValueError('Unexpected vertex layout')
        n=self.view(normal)
        short=np.rint(np.clip(n,-1,1)*32767).astype('<i2')
        err=np.abs(n-short.astype('f4')/32767).max()
        if not np.isfinite(err) or err>.000021:raise ValueError('Invalid normals')
        for tag in ('min','max'):acc.pop(tag,None)
        acc.update(componentType=5122,normalized=True)
        buf['byteStride']=12
        self.view(normal)[:]=short
        raw=np.ndarray((acc['count'],12),'u1',buffer=self.binary,offset=buf.get('byteOffset',0))
        raw[:,6:8]=0
        attr['COLOR_0']=len(self.meta['accessors'])
        self.meta['accessors'].append(dict(bufferView=acc['bufferView'],byteOffset=8,count=acc['count'],
                                           componentType=5121,normalized=True,type='VEC4'))
        stream=self.view(attr['COLOR_0'])
        stream[:,:3]=colors
        stream[:,3]=255
        return float(err)

    def save(self,dest,proof):
        meta=self.meta
        for key in ('extensionsRequired','extensionsUsed'):
            if EXT not in meta.get(key,[]):meta.setdefault(key,[]).append(EXT)
        meta['asset'].setdefault('extras',{})['shelter']=proof
        body=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode('utf-8')
        body+=b' '*(-len(body)%4)
        with dest.open('wb') as out:
            out.write(struct.pack('<4sIII4s',b'glTF',2,len(body)+len(self.binary)+28,len(body),b'JSON'))
            out.write(body)
            out.write(struct.pack('<I4s',len(self.binary),b'BIN\0'))
            out.write(self.binary)


def lighting(s,xyz,n,key,sky):
    """Oblique cosine-weighted probes, two distances and a soft key. glTF Y is up."""
    origin=xyz+n*.009
    f=s.probes(origin)
    # Householder frame about the true face normal.
    sign=np.where(n[:,2:3]>=0,1.,-1.).astype('f4')
    a=-1/(sign+n[:,2:3])
    u,v=n[:,0:1],n[:,1:2]
    b=a*u*v
    dx=np.hstack((1+sign*a*u*u,sign*b,-sign*u))
    dy=np.hstack((b,sign+a*v*v,-v))
    near=np.zeros((len(n),),dtype='f4')
    far=np.zeros_like(near)
    for i in range(10):
        phi=i*2.39996323
        z=math.sqrt((i+.5)/10)
        r=math.sqrt(1.-z*z)
        vec=n*z+dx*(r*math.cos(phi))+dy*(r*math.sin(phi))
        if i%2:near+=f(vec,.623)
        else:far+=f(vec,3.779)
    near*=.2
    far*=.2
    sun=f(sky,35.81)
    flat=np.clip(n[:,0]*sky[0]+n[:,1]*sky[1]+n[:,2]*sky[2],0,1)
    ambient=.272+.288*near+.249*far+.05*n[:,1]
    ambient+=.139*sun*(.56+.44*flat)
    if key:
        # Direct lighting must not extinguish the cutaway view of a cavern or a deep interior.
        ambient=.213+.812*ambient
    x,y,z=xyz.T
    grain=.033*np.sin(x*1.914+z*.91+y*.74)+.024*np.cos(x*5.613-z*.113+y*4.191)
    value=(ambient+grain).clip(.255,.995)
    tint=(sun*.55+.45*far-.46)*.105
    rgb=np.stack([value*(1+tint),value*(1+tint*.35),value*(1-tint)],axis=1)
    return np.rint(255*rgb.clip(.198,1)).astype('u1')


def geom(model):
    # Immutable content hash. Geometry and material indexing must survive byte for byte.
    result=sha256()
    for p in model.parts:
        result.update(model.view(p['attributes']['POSITION']).data)
        result.update(model.view(p['indices']).data)
        result.update(struct.pack('<I',p['material']))
    return result.hexdigest()


def shade(src,dest,scene):
    begin=time.monotonic()
    model=Model(src)
    g=model.meta
    if EXT in g.get('extensionsUsed',[]):raise ValueError('Already treated')
    source=geom(model)
    n=triangles=0
    maxerr=0.
    sky=np.asarray([-.49,.747,.6] if scene!='ENV026' else [.7,.5,.42],'f4')
    sky/=np.linalg.norm(sky)
    with Sky() as bvh:
        for p in model.parts:
            positions=model.view(p['attributes']['POSITION'])
            idx=model.view(p['indices'])
            triangles+=len(idx)//3
            mat=g['materials'][p['material']]
            if mat.get('alphaMode','OPAQUE')=='OPAQUE':
                bvh.add(positions,idx)
        bvh.commit()
        print(scene,'BVH',triangles,'triangles',round(time.monotonic()-begin,1),flush=True)
        for p in model.parts:
            pos=model.view(p['attributes']['POSITION'])
            normals=model.view(p['attributes']['NORMAL'])
            if len(pos)!=len(normals):raise ValueError('Invalid normals')
            mat=g['materials'][p['material']]
            colors=np.full((len(pos),3),255,dtype='u1')
            if not mat.get('emissiveFactor') and mat.get('alphaMode','OPAQUE')=='OPAQUE':
                for k in range(0,len(pos),65536):
                    r=slice(k,k+65536)
                    colors[r]=lighting(bvh,pos[r],normals[r],scene in ('ENV005','ENV023'),sky)
            maxerr=max(maxerr,model.shading(p,colors))
            if (n+len(pos))//1000000>n//1000000:
                print(scene,'shaded',n+len(pos),round(time.monotonic()-begin,1),flush=True)
            n+=len(pos)
    if source!=geom(model):raise ValueError('Geometry changed')
    proof={'version':ALGORITHM,'source':fingerprint(src),'geometry':source,'vertices':n,'triangles':triangles,
           'direction':sky.tolist(),'max_normal_error':maxerr}
    model.save(dest,proof)
    del model
    check=Model(dest)
    if geom(check)!=source:raise ValueError('Serialized geometry changed')
    for p in check.parts:
        t=check.view(p['attributes']['COLOR_0'])
        if not (t[:,3]==255).all():raise ValueError('Transparency changed')
    print(scene,'validated',n,'vertices',triangles,'triangles',maxerr,'normal error',
          round(time.monotonic()-begin,1),'seconds',flush=True)


def trial(scene):
    if not re.fullmatch(r'ENV\d{3}',scene):raise ValueError(scene)
    CACHE.mkdir(exist_ok=True,parents=True)
    src=BASE/'background'/scene/(scene+'.glb')
    dest=CACHE/src.name
    tmp=dest.with_suffix('.partial')
    shade(src,tmp,scene)
    tmp.replace(dest)



def fingerprint(path):
    from hashlib import file_digest
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def read_proof(path):
    with path.open('rb') as f:
        magic,version,size,n,kind=struct.unpack('<4sIII4s',f.read(20))
        if (magic,version,size,kind)!=(b'glTF',2,path.stat().st_size,b'JSON'):raise ValueError(path)
        return json.loads(f.read(n))['asset'].get('extras',{}).get('shelter')


def proof_check(source,result):
    # Independent read-back of both previews, including transforms, connectivity, layer names and normals.
    a=Model(source)
    b=Model(result)
    proof=read_proof(result)
    if not proof or proof.get('version')!=ALGORITHM or proof.get('source')!=fingerprint(source):
        raise ValueError('Missing or stale lighting evidence')
    if geom(a)!=geom(b) or geom(a)!=proof['geometry']:raise ValueError('Geometry mismatch')
    for k in ('nodes','materials','scenes','scene','buffers'):
        if a.meta.get(k)!=b.meta.get(k):raise ValueError('Changed '+k)
    if len(a.parts)!=len(b.parts) or sum(len(a.view(v['indices']))//3 for v in a.parts)!=proof['triangles']:
        raise ValueError('Primitives do not match')
    count=0
    for p,q in zip(a.parts,b.parts):
        n0=a.view(p['attributes']['NORMAL'])
        n1=b.view(q['attributes']['NORMAL'])
        if n1.dtype!=np.dtype('<i2') or n0.shape!=n1.shape or not np.array_equal(np.rint(n0*32767).astype('<i2'),n1):
            raise ValueError('Normal conversion')
        stream=b.view(q['attributes']['COLOR_0'])
        if len(stream)!=len(n1) or np.min(stream[:,3])!=255:raise ValueError('Opacity')
        count+=len(n1)
    if count!=proof['vertices']:raise ValueError('Vertex count')
    return proof


def install(scene):
    """Install the GLB only. Existing manual edits have priority. Safe on resumption."""
    import shutil
    if not re.fullmatch(r'ENV\d{3}',scene):raise ValueError(scene)
    root=BASE/'background'/scene
    report=root/'_internal'/'geometry_check.json'
    audit=json.loads(report.read_bytes())
    target=root/(scene+'.glb')
    current=fingerprint(target)
    baseline=audit['preview']['sha256']
    saved=read_proof(target)
    original=CACHE/'original'
    original.mkdir(parents=True,exist_ok=True)
    if saved and current==baseline:
        if saved.get('version')!=ALGORITHM or saved!=audit['preview'].get('shelter'):
            raise ValueError('Build a fresh raw GLB before updating its vertex lighting')
        if geom(Model(target))!=saved['geometry']:raise ValueError('Bad geometry record')
        print(scene,'current',saved['vertices'],'vertices',flush=True)
        return
    previous=original/(baseline+'.glb')
    if current!=baseline:
        if not saved or saved.get('source')!=baseline or not previous.exists() or fingerprint(previous)!=baseline:
            raise ValueError('Preserve edits '+str(target))
        proof=proof_check(previous,target)
    else:
        if not previous.exists() or fingerprint(previous)!=baseline:
            tmp=previous.with_suffix('.new')
            shutil.copyfile(target,tmp)
            if fingerprint(tmp)!=baseline:raise ValueError('Backup mismatch')
            tmp.replace(previous)
        candidate=CACHE/target.name
        if not candidate.exists() or (read_proof(candidate) or {}).get('source')!=baseline:
            trial(scene)
        proof=proof_check(previous,candidate)
        if fingerprint(target)!=baseline or json.loads(report.read_bytes())!=audit:
            raise ValueError('Source changed since inspection')
        if proof['triangles']!=audit['preview']['triangles']:raise ValueError('Stale preview check')
        candidate.replace(target)
    audit['preview'].update(sha256=fingerprint(target),size_bytes=target.stat().st_size,shelter=proof)
    pending=report.with_suffix('.shelter.tmp')
    pending.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    pending.replace(report)
    print(scene,'lighting installed',proof['vertices'],proof['triangles'],flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('sites',nargs='*')
    ap.add_argument('--apply',action='store_true',help='Preserve original geometry, update the approved local GLB and its check record')
    args=ap.parse_args()
    smoke()
    for scene in args.sites:
        install(scene) if args.apply else trial(scene)
