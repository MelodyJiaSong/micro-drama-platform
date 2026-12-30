"""Assemble a reproducible, isolated Unity project from the two character sources and current stage.
The game time index is authoritative. No changes to the working rigs, library or game recordings.
"""
from common import *
import csv,struct,numpy as np,shutil
from scipy.interpolate import PchipInterpolator
C6ROOT=W/'characters/c6_醉道士'
T=C6ROOT/'_internal/motion/replay/baseline/teach'
C6P=C6ROOT/'C6Motion'
C1P=W/'characters/c1_李逍遥/C1Motion'
U=Path('.audit/xj135/Temple')
WORK=Path('.audit/xj135/frames')
# Source time 11.190 -> 41.190, inclusive / exclusive. U is the continuous time of the supplied rehearsal in 30 fps units.
MATCH=[
 (475,0,'旋降'),(495,68,'双脚承重'),(510,104,'提壶'),(524,143,'壶仍在左手'),(527,149,'壶已离手'),(537,166,'酒壶停住'),
 (549,187,'发髻上方出剑'),(569,226,'左侧倒悬'),(577,235,'近侧入轨'),(612,307,'第二次横过'),
 (619,317,'右手接剑'),(627,335,'第一斩向左前'),(630,338,'翻腕再举'),(640,356,'第二斩向右前'),
 (648,374,'剑尖向天'),(654,387,'十六剑展开'),(677,428,'阵形留读'),(686,445,'上聚'),(698,477,'右上第一剑'),
 (703,483,'落剑推进'),(724,531,'二十处落点'),(738,560,'转身腾空'),(744,571,'剑群内聚'),(752,586,'身下一剑'),
 (770,609,'悬于剑上'),(792,664,'翻身剑走左侧'),(793,665,'冲天'),(799,676,'人剑分离'),(800,677,'空天'),
 (806,688,'无剑'),(807,689,'末剑下返'),(813,709,'剑止髻上'),(814,710,'空手'),(832,743,'吐气收势')]
START=11190
def times():
 rows=list(csv.DictReader(open(T/'scan.csv',encoding='utf-8-sig')))
 knots=[(int(rows[f]['ms'])-START,u) for f,u,_ in MATCH]
 records=[dict(capture=f,ms=x+START,localMs=x,**{'frame':round(x*.024)+1,'rig':u,'cue':cue}) for (f,u,cue),(x,_) in zip(MATCH,knots)]
 # Extra time is new physical motion before liftoff and after return. No copying, crossfading or holding frames.
 keys=[(0,-140),(2720,-59),(3660,-27),*knots,(30000,784)]
 f=PchipInterpolator(*zip(*keys))
 samples=f(np.arange(720)*1000/24)
 assert np.all(np.diff(samples)>0)
 put(Z/'timing.json',dict(startMs=START,fps=24,frames=720,source=(T/'play.mp4').as_posix(),sourceSha256=sha(T/'play.mp4'),matches=records))
 return samples
def geometry(site):
 doc=get(Z/f'survey/m08/{site}/measured.json')
 version="m11"
 path=H/version/'levels'/site/'LOD1.glb'
 if not path.exists() and site=='hill':path=H/'m07/levels/hill/LOD1.glb'
 if not path.exists() and site=='hill':path=H/'m08/levels/hill/LOD1.glb'
 print('mesh',path)
 with path.open('rb') as f:
  l=struct.unpack('<5I',f.read(20));data=json.loads(f.read(l[3]));f.read(8);buf=f.read()
 def read(i):
  a=data['accessors'][i];v=data['bufferViews'][a['bufferView']]
  m=3 if a['type']=='VEC3' else 1
  return np.frombuffer(buf,dtype={5126:'f',5123:'H',5125:'I'}[a['componentType']],count=a['count']*m,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
 parts=[]
 for node in data['nodes']:
  assert not {'matrix','translation','rotation','scale'}.intersection(node)
  for p in data['meshes'][node['mesh']]['primitives']:
   mat=data['materials'][p['material']]['pbrMetallicRoughness']['baseColorFactor'][:3]
   verts=read(p['attributes']['POSITION']).copy()
   verts[:,2]*=-1  # GLB +Y up, -Z north -> Unity +Z north, +X east.
   tris=read(p['indices'])[:,::-1].copy().astype('i')
   parts.append((node['name'],mat,verts,tris))
 return parts,dict(instance=site,blender=dict(path=(H/version/(site+'.blend')).as_posix(),version=version,sha256=sha(H/version/(site+'.blend'))),layout=dict(path=(H/version/(site+'_layout.json')).as_posix(),version=version,sha256=sha(H/version/(site+'_layout.json'))),mesh=path.as_posix(),sha=sha(path))
def height(parts):
 # Intersection with the walkable surface of the referenced mesh, not nearest vertex.
 tris=np.concatenate([p[f] for n,_,p,f in parts if (n.startswith('ground.') and '岩壁' not in n) or n.startswith('floor.')])
 a,b,c=tris[:,0],tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]
 det=b[:,0]*c[:,2]-b[:,2]*c[:,0]; keep=abs(det)>1.e-8;det[~keep]=1
 def z(x,y):
  X=x-a[:,0];Y=y-a[:,2];u=(X*c[:,2]-Y*c[:,0])/det;v=(Y*b[:,0]-X*b[:,2])/det
  hits=keep&(u>=-1e-5)&(v>=-1.e-5)&(u+v<=1.00001)
  if not hits.any():return -100.
  return float(np.max((a[:,1]+u*b[:,1]+v*c[:,1])[hits]))
 return z
def binary(site):
 parts,doc=geometry(site)
 h=height(parts)
 if site=='temple':
  for t in [0,-1,-1.8,-2.9,-3.8,-4.8,-5.6,-6.5,-7.2,-7.8,-8.3]:
   print(t,[round(h(x,t),3) for x in (-2,0,.127,1,2)])
 resource=U/'Assets/Resources'/f'{site}.bytes'
 with resource.open('wb') as f:
  f.write(struct.pack('<i',len(parts)))
  for n,col,v,t in parts:
   n=n.encode('utf8')
   f.write(struct.pack('<i',len(n))+n+struct.pack('<3fii',*col,len(v),len(t)))
   f.write(v.tobytes());f.write(t.tobytes())
 doc.update(asset=resource.name,bytesSha=sha(resource))
 return doc
def write(p,x):
 p.parent.mkdir(exist_ok=True,parents=True)
 if not p.exists() or x!=p.read_text(encoding='utf-8-sig'):p.write_text(x,encoding='utf8')
def assemble():
 sources={}
 def clone(p,q,rep=()):
  x=p.read_text(encoding='utf-8-sig')
  sources[p.as_posix()]=sha(p)
  for a,b in rep:
   assert a in x,a
   x=x.replace(a,b)
  write(q,x)
 A=U/'Assets'
 for q in ['Resources','Editor','C6','C1']: (A/q).mkdir(exist_ok=True,parents=True)
 WORK.mkdir(parents=True,exist_ok=True)
 for q in ['ProjectSettings/ProjectVersion.txt','ProjectSettings/ProjectSettings.asset','ProjectSettings/QualitySettings.asset','Packages/manifest.json']:
  if (C6P/q).exists():clone(C6P/q,U/q)
 for p in (C6P/'Assets/C6').glob('*.cs'):
  rep=[]
  if p.name=='Stage.cs':
   rep=[('void SetPose(ActionId action,int frame,','void SetPose(ActionId action,float frame,'),('Mathf.Clamp(frame,0,cue.frames-1)/(float)Score.FPS','(action==ActionId.Lesson?frame:Mathf.Clamp(frame,0,cue.frames-1))/(float)Score.FPS'),('shadow.Draw(opt.stage&&opt.body)','shadow.Draw(opt.body)'),('cam.WorldToViewportPoint(p)','cam.WorldToViewportPoint(container.transform.TransformPoint(p))')]
  if p.name=='Performance.cs':
   rep=[('Lesson(ref a,t);break;', 'Lesson(ref a,t);Anteroom.Shape(ref a,t);break;')]
  if p.name=='Lesson.cs':
   rep=[('hot*.97f','hot*.235f'),('hot*.88f','hot*.147f'),('(.009f+.084f*hot)','(.009f+.036f*hot)'),('tint.a*=(1-u*u)*opt.airStrength','tint.a*=(1-u*u)*opt.airStrength*.68f')]
  if p.name=='Tailor.cs':
   rep=[('m.Rod(end,p,.033f,.039f,Palm,10);', 'm.Rod(end,p,.033f,.039f,Palm,10);if(plain){m.Ball(p,.068f,Bone,0,1,14);return;}')]
  clone(p,A/'C6'/p.name,rep)
 for p in (C6P/'Assets/Resources').glob('*.shader'):
  rep=[] if p.name!='C6Studio.shader' else [('float _White;','float _White, _FirstLight;'),('return half4(c,1);','float3 dawn=c*float3(1.28,1.09,.968)+float3(.228,.16,.082)*(rim+back)+.037; c=lerp(lerp(c*float3(.88,.96,1.13)+float3(.022,.044,.071)*(rim+back),dawn,_FirstLight),c,_White);return half4(c,1);')]
  clone(p,A/'Resources'/p.name,rep)
 for name in ['Performer.cs','Drape.cs','Workshop.cs','Model.cs','Limbs.cs','Light.shader','Studio.shader']:
  rep=[]
  if name=='Workshop.cs':rep=[('surface.Add(key,mat);return mat;','if(mode==1)mat.SetFloat("_Matte",1);surface.Add(key,mat);return mat;')]
  if name=='Studio.shader':rep=[('float _Matte,_Finish','float _FirstLight, _Matte,_Finish'),('return float4(col,1.);','return float4(pow(saturate(col),.48)*lerp(float3(.80,.87,1.),float3(1.17,1.04,.912),_FirstLight)+.06*_FirstLight,1.);'),('return float4(y.xxx,1.);','return float4(pow(saturate(y.xxx),.62)*.992+.074,1.);')]
  clone(C1P/'Assets/C1'/name,A/'C1'/name,rep)
 for p in (Z/'unity').glob('*.*'):
  if p.suffix not in ['.cs','.shader']:continue
  target='Resources' if p.suffix=='.shader' else ('Editor' if p.name in ('Capture.cs','LessonReview.cs') else 'Production')
  clone(p,A/target/p.name)
 timing=times().astype('<f4').tobytes()
 tim=A/'Resources/lesson.bytes'
 if not tim.exists() or tim.read_bytes()!=timing:tim.write_bytes(timing)
 if '--reuse' in sys.argv:
  prior=get(Z/'sources.json')
  for g in prior['stage']:
   assert sha(A/'Resources'/g['asset'])==g['bytesSha']
  put(Z/'sources.json',dict(inputs=sources,stage=prior['stage']))
  print('Using pinned geometry',U)
  return
 geo=[binary('temple')]
 if '--both' in sys.argv:geo+=[binary('hill')]
 put(Z/'sources.json',dict(inputs=sources,stage=geo))
 print('Built',U)
if __name__=='__main__':assemble()
