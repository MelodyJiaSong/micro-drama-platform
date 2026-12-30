from pathlib import Path
import sys,os,json,time,math,numpy as np,cv2
H=Path(__file__).parent;sys.path.insert(0,str(H.parent/'lotus_full118'/'.cache') if (H.parent/'lotus_full118'/'.cache').exists() else str(H/'.cache'))
os.environ['OPENBLAS_NUM_THREADS']='1'
import moderngl as gl
from scipy.spatial.transform import Rotation
ctx=gl.create_standalone_context(require=430)
print(ctx.info['GL_RENDERER'],flush=True)
read=lambda p:json.loads(p.read_bytes())
a=np.load(H/'geo.npz');v=a['vertices'];tri=a['triangles'];info=a['info'];mats=a['mats'];parent=a['parent'];rest=a['local']
signal=read(H/'pulse.json')
names,anim=read(H/'anim.json')
for j,n in enumerate(names):
 if n.startswith('引路·玉'):mats[j,3]=13
 if n.startswith('引路·缘'):mats[j,3]=14
shots=read(H/'track.json')['shots'];nf=shots[-1]['b'];frames=np.arange(1,nf+1)
mid={x['mid']:x['n'] for x in shots}
samples={r['fr']:r for row in shots for r in row['samples']}
anims=[];keys=[];kn=[];stdpos=[]
for key,(base,vals) in anim.items():
 anims.append(int(key));stdpos.append(base)
 for channel,keys1 in vals:
  data=np.array(keys1).reshape(-1,2)
  keys.append(np.interp(frames,data[:,0],data[:,1]).astype('f'));kn.append([len(anims)-1,channel])
anims=np.array(anims);stdpos=np.array(stdpos,'f');keys=np.stack(keys,1);ki,kj=np.array(kn).T
dep=np.zeros(len(names),'i')
for _ in range(18):dep=np.where(parent<0,0,dep[parent]+1)
static=np.zeros(len(names),bool);static[anims]=True
for level in range(1,max(dep)+1):
 idx=np.where(dep==level)[0];static[idx]|=static[parent[idx]]
dynamic=np.where(static)[0]
ds=[np.where((dep==i)&static)[0]for i in range(1,max(dep)+1)]
ms=rest.copy()
for level in range(1,max(dep)+1):
 idx=np.where(dep==level)[0];ms[idx]=ms[parent[idx]]@rest[idx]
cur=rest.copy()
def move(f):
 stdpos[ki,kj]=keys[f-1]
 cur[anims,:3,:3]=Rotation.from_euler('xyz',stdpos[:,3:6]).as_matrix()*stdpos[:,None,6:]
 cur[anims,:3,3]=stdpos[:,:3]
 ms[anims]=cur[anims]
 for ix in ds:ms[ix]=ms[parent[ix]]@cur[ix]
centers=np.empty((len(names),4),'f');centers[:,3]=1
rad=np.zeros(len(names),'f')
def volumes(ix):
 centers[ix,:3]=(ms[ix,:3,:3]@info[ix,2:5,None]).squeeze(-1)+ms[ix,:3,3]
 rad[ix]=info[ix,5]*np.sqrt(np.max((ms[ix,:3,:3]**2).sum(1),1))
volumes(slice(None))
V=ctx.buffer(v.tobytes());I=ctx.buffer(tri.tobytes());Z=ctx.buffer(reserve=ms.nbytes);Z.bind_to_storage_buffer(0);M=ctx.buffer(mats.tobytes());M.bind_to_storage_buffer(1)
pr=ctx.program(vertex_shader=(H/'main.vert').read_text(),fragment_shader=(H/'main.frag').read_text())
deppr=ctx.program(vertex_shader=(H/'main.vert').read_text(),fragment_shader='#version 430\nvoid main(){}')
vao=ctx.vertex_array(pr,[(V,'3f 3f 1f','pos','norm','ix')],I)
dv=ctx.vertex_array(deppr,[(V,'3f 12x 1f','pos','ix')],I)
cnt=info[:,0].astype('i');cmds=np.zeros((len(cnt),5),'u4');cmds[:,0]=cnt;cmds[:,1]=1;cmds[:,2]=np.cumsum(cnt)-cnt
buf=ctx.buffer(reserve=cmds.nbytes)
def norm(v):return v/np.linalg.norm(v)
def look(eye,tgt):
 f=norm(tgt-eye);r=norm(np.cross(f,[0,0,1]));u=np.cross(r,f)
 m=np.eye(4);m[:3,:3]=[r,u,-f];m[:3,3]=-m[:3,:3]@eye
 return m
def project(lens):
 k=lens/18;f=280;n=.024
 return np.array([[k,0,0,0],[0,k*16/9,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]])
def array(m):return m.T.astype('f').tobytes()
def pass1(va,prog,mat,which):
 planes=np.concatenate([mat[3]+mat[:3],mat[3]-mat[:3]]).astype('f')
 planes/=np.linalg.norm(planes[:,:3],axis=1)[:,None]
 mask=which&(rad>.00023)&np.all((centers@planes.T)>=-rad[:,None],axis=1)
 batch=cmds[mask]
 if len(batch):
  buf.write(batch.tobytes());prog['vp'].write(array(mat));va.render_indirect(buf,count=len(batch))
w,h=960,540
final=ctx.simple_framebuffer((w*2,h),components=3)
rl=ctx.texture((480,270),3);rl.repeat_x=rl.repeat_y=False
rf=ctx.framebuffer(rl,ctx.depth_renderbuffer(rl.size))
dp=ctx.depth_texture((1536,1536));dp.repeat_x=dp.repeat_y=False
df=ctx.framebuffer(depth_attachment=dp)
noise=ctx.texture((256,256),1,np.random.default_rng(12).integers(0,256,(256,256),dtype='u1').tobytes())
noise.filter=(gl.LINEAR,gl.LINEAR);dp.filter=noise.filter
pr['lake']=0;pr['light']=1;pr['grain']=2
ctx.enable(gl.DEPTH_TEST)
film=info[:,1]==1;geo=info[:,1]==2;dry=film&(info[:,6]==0)
S=np.array([-.493,.471,.731]);mirror=np.diag([1.,1.,-1.,1.]);mirror[2,3]=-.43
def draw(f):
 s=samples[f];eye=np.array(s['eye']);tar=np.array(s['target']);vp=project(s['lens'])@look(eye,tar)
 move(f);volumes(dynamic);Z.write(array4(ms))
 dist=np.linalg.norm(eye-tar)
 width=max(3.,min(36.,dist*1.35));sun=np.diag([1/width,1/width,-1/65,1])@look(tar+32*S,tar)
 df.use();df.clear();pass1(dv,deppr,sun,dry)
 dp.use(1);noise.use(2)
 pr['sun'].write(array(sun));source=f+62*(f>2152)+101*(f>3206)+232*(f>3331)
 pr['tm'].value=(source+173*(source>1579)+184*(source>2289)+44*(source>3654))/24
 pr['beat'].value=float(signal[f-1]);pr['ash'].value=float(np.clip((f-3555)/17,0,1))
 rf.use();rf.clear(.673,.807,.86)
 pr['mode'].value=1;pr['eye'].value=tuple(eye*[1,1,-1]-[0,0,.43])
 pass1(vao,pr,vp@mirror,dry)
 rl.use(0);final.use();final.clear(.724,.833,.862)
 pr['mode'].value=0;pr['eye'].value=tuple(eye);ctx.viewport=(0,0,w,h)
 pass1(vao,pr,vp,film)
 pr['mode'].value=2;ctx.viewport=(w,0,w,h)
 pass1(vao,pr,vp,geo)
 data=np.frombuffer(final.read(components=3),np.uint8).reshape(h,w*2,3)[::-1,:,::-1].copy()
 return data
def array4(x):return x.transpose(0,2,1).copy().tobytes()
def replace_frame(path,data):
 tmp=path.with_suffix('.box.png')
 assert cv2.imwrite(str(tmp),data,[cv2.IMWRITE_PNG_COMPRESSION,1])
 tmp.replace(path)
 return True
if __name__=='__main__':
 args=sys.argv[1:];start=time.time();(H/'both').mkdir(exist_ok=True)
 todo=list(mid)if not args else [r['mid']for r in shots if str(r['n'])in args]if args[0]=='test'else range(int(args[0]),int(args[1])+1)
 import concurrent.futures
 pool=concurrent.futures.ThreadPoolExecutor(max_workers=3);pending=[]
 for i,f in enumerate(todo):
  path=H/'both'/f'f{f:04}.png'
  if args and args[0]!='test' and path.exists()and 'redo' not in args:continue
  data=draw(f)
  pending.append(pool.submit(replace_frame,path,data))
  if len(pending)>9:assert pending.pop(0).result()
  if i%100==0 or i==len(todo)-1:print(i,f,round(time.time()-start,2),ctx.error,flush=True)

 for job in pending:assert job.result()
 pool.shutdown()
