"""从落盘 Blender 提取的米制表面生成有独立几何的二进制 glTF。连续地表先焊接再减面。"""
from spatial import *
sys.path.insert(0,str(WORK/'libs'))
import fast_simplification as fs
import struct,hashlib,time
from scipy.spatial import cKDTree
from collections import Counter
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
class GLB:
    def __init__(self,k,lod):
        self.buf=bytearray()
        self.meta=dict(asset=dict(version="2.0",generator="Blender / 遮挡与距离分级"),scene=0,scenes=[dict(name=k+'_LOD'+str(lod),nodes=[])],buffers=[],bufferViews=[],accessors=[],materials=[],meshes=[],nodes=[])
        self.roles=[];self.count=0
    def put(self,x,index=False):
        b=x.astype('<u4' if index else '<f4').tobytes()
        y=self.meta
        offset=len(self.buf);self.buf.extend(b)
        i=len(y['bufferViews'])
        y['bufferViews'].append(dict(buffer=0,byteOffset=offset,byteLength=len(b),target=(34963 if index else 34962)))
        ac=dict(bufferView=i,byteOffset=0,componentType=5125 if index else 5126,count=int(x.size if index else len(x)),type='SCALAR' if index else'VEC3')
        if not index:ac.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        else:ac.update(min=[int(x.min())],max=[int(x.max())])
        idx=len(y['accessors']);y['accessors'].append(ac);return idx
    def add(self,name,role,mat,rgb,v,q):
        v,q=compact(v,q)
        if len(q)<1:return
        _,keep=np.unique(np.sort(q,axis=1),axis=0,return_index=True)
        if len(keep)<len(q):q=q[np.sort(keep)]
        y=self.meta;i=len(y['nodes'])
        # Blender Z 上转为 glTF Y 上，保持右手系。
        v=v[:,(0,2,1)].astype('f');v[:,2]*=-1
        assert np.isfinite(v).all()and np.max(q)<len(v)
        rgb=[float(clip(float(x),.015,.961))for x in rgb]
        y['materials'].append(dict(name=f'{role} · {mat}',doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[*rgb,1.],metallicFactor=.54 if mat in ('铁','青铜','铜锈','尘金')else 0.,roughnessFactor=.849)))
        y['scenes'][0]['nodes'].append(i)
        y['nodes'].append(dict(name=name,mesh=i,extras=dict(role=role)))
        y['meshes'].append(dict(name=name,primitives=[dict(attributes=dict(POSITION=self.put(v)),indices=self.put(q,True),material=i)]))
        self.roles.append(dict(name=name,role=role,points=len(v),triangles=len(q)))
        self.count+=len(q)
    def save(self,path):
        y=self.meta;y['buffers'].append(dict(byteLength=len(self.buf)))
        head=json.dumps(y,ensure_ascii=False,separators=(',',':')).encode('utf8')
        head+=b' '*((-len(head))%4)
        assert len(self.buf)%4==0
        with path.open('wb')as out:
            out.write(struct.pack('<4sIIII',b'glTF',2,28+len(head)+len(self.buf),len(head),0x4E4F534A))
            out.write(head);out.write(struct.pack('<II',len(self.buf),0x004E4942));out.write(self.buf)
def compact(v,q):
    if len(q)==0:return np.empty((0,3),'f'),np.empty((0,3),'i')
    jj=np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]])
    q=q[np.sum(jj*jj,axis=1)>1e-19]
    keys,inv=np.unique(q,return_inverse=True)
    return v[keys],inv.reshape(-1,3).astype('i')
def compress(v,q,target,edge=False):
    if len(q)<target*1.03:return v,q
    a,b=fs.simplify(np.ascontiguousarray(v,np.float64),np.ascontiguousarray(q,np.int32),
                    target_count=max(10,int(target)),agg=7.35,preserve_border=edge)
    return compact(a.astype(np.float32),b.astype(np.int32))
def crowns(records,lod):
    vs=[];tris=[];rng=np.random.default_rng(3976)
    count=(0,11,8,6)[lod]
    for lo,hi,title in records:
        a,b=np.array(lo),np.array(hi)
        scale=.5*(b-a)
        if min(scale)<.01:continue
        c=(a+b)*.5;is_pine='松' in title
        first=len(vs)
        levels=([(.282,-.67),(1,-.31),(.873,.32),(.453,.725)]if lod==1 else [(.571,-.57),(1,.0),(.46,.71)] if lod==2 else[(.963,-.35),(.476,.61)])
        for j,(r,z)in enumerate(levels):
            for m in range(count):
                angle=m*math.tau/count+.473*j
                pt=np.array((math.cos(angle)*r,math.sin(angle)*r,z))+rng.uniform(-.144,.144,3)
                if is_pine:pt[:2]*=.96-.35*z
                vs.append(c+pt*scale)
        low=len(vs)
        vs.append(c-scale*np.array([0,0,.86]));vs.append(c+scale*np.array([.091,.041,.994]))
        for m in range(count):
            first2=first+(len(levels)-1)*count
            right=(m+1)%count
            tris.append([first+right,first+m,low])
            tris.append([first2+m,first2+right,low+1])
            for n in range(len(levels)-1):
                f=first+n*count
                tris.extend([[f+m,f+right,f+count+m],[f+right,f+count+right,f+count+m]])
    return np.asarray(vs,'f'),np.asarray(tris,'i')
def stage(k,edition):
    where=WORK/edition;out=HERE/edition/'levels'/k;out.mkdir(exist_ok=True,parents=True)
    parts=load(where/(k+'_parts.json'));bundle=np.load(where/(k+'_raw.npz'))
    data={}
    for i,role,mat,color,v,n in parts:data[i]=(bundle['v%d'%i],bundle['t%d'%i])
    desc=load(HERE/edition/(k+'_verified.json'))
    hash0=sha(HERE/edition/(k+'.blend'))
    assert desc['project']==hash0 and not desc['problems']
    terrain={};report={'instance':k,'project':hash0,'steps':{'LOD0':dict(sha256=hash0,triangles=desc['total'],kind='Blender 打包工程，网格的原始三角形，含实例和接景，不计人台')}}
    for group in ('ground','border','town_distant'):
        vv=[];tt=[];labels=[];names=[];cnt=0
        for i,h,mat,color,n,f in parts:
            if group!=h:continue
            v,q=data[i];vv.append(v);tt.append(q+cnt);cnt+=len(v)
            labels.extend([len(names)]*len(q));names.append((mat,color))
        if not vv:continue
        v,q=np.concatenate(vv),np.concatenate(tt)
        points,inv=np.unique(v,axis=0,return_inverse=True)
        faces=inv.ravel()[q]
        tree=cKDTree(points[faces].mean(axis=1))
        terrain[group]=points,faces,tree,np.array(labels),names
    for lod in (1,2,3):
        start=time.time()
        model=GLB(k,lod)
        level='LOD'+str(lod)
        for group,(v,q,tree,tags,names) in terrain.items():
            a,b=compress(v,q,len(q)*(0,.374,.156,.062)[lod],True)
            picked=tags[tree.query(a[b].mean(1))[1]]
            for n,(mat,rgb) in enumerate(names):
                model.add(group+'.'+mat,group,mat,rgb,a,b[picked==n])
        for i,h,mat,color,n,f in parts:
            if h in terrain:continue
            v,q=data[i]
            if h=='tile'and lod>1:continue
            if h=='soft'and (mat in ['露水','叶脉'] or lod>1 and mat not in ['垫绒','碎布','朱叶','药紫','新枝','黄绿叶']):continue
            if h=='rootstone'and lod>2:continue
            if h=='ridge':
                target=min(f,(0,30700,9642,3268)[lod])
            elif h in ['wall','floor']:
                target=f*([0,1.,.775,.582]if lod<3 or mat not in ['砖一','砖二','砖三']else[0,1.,.782,0])[lod]
                if h=='wall'and mat in ('原木','深木'):target=f
                if target<1:continue
            elif h=='overhead':target=f*([0,.851,.585,.363] if mat!='檐椽'else[0,.992,.599,.46])[lod]
            else:
                rate={'soft':(0,.143,.09,.045),'rootstone':(0,.291,.146,.055),'tile':(0,.223,.11,.02),'prop':(0,.71,.384,.212),'trunk':(0,.583,.249,.136)}
                target=f*rate.get(h,(0,.68,.294,.159))[lod]
            a,b=compress(v,q,max(55,target))
            model.add(h+'.'+mat,h,mat,color,a,b)
        v,q=crowns(load(where/(k+'_crowns.json')),lod)
        model.add('canopy.枝冠','canopy','群树',[.062,.124,.046],v,q)
        file=out/(level+'.glb')
        model.save(file)
        tag=report['steps'][level]=dict(file=file.relative_to(REPO).as_posix(),sha256=sha(file),size=file.stat().st_size,triangles=model.count,parts=model.roles)
        print(k,level,round(time.time()-start,1),model.count,file.stat().st_size,flush=True)
    vals=[x['triangles']for x in report['steps'].values()]
    assert all(x>y for x,y in zip(vals,vals[1:]))
    dump(out/'extraction.json',report)
if __name__=='__main__':
    for k in sys.argv[2:]:stage(k,sys.argv[1])

