import bpy, numpy as np, sys, hashlib, json, math, base64
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
w=next(a for a in root.parents if (a/'_internal/skills.json').is_file())
q=w/'_internal/接触复排/读回/k029.js'
data=json.loads(q.read_text('utf8')[9:-1])
clip=next(w.glob('characters/c37_*/skills/k029_*/*.blend'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(clip)==data['hash']
scene_path=root/'新稿/bg89.blend'
bpy.ops.wm.open_mainfile(filepath=str(scene_path),load_ui=False)
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
cams={o.name[0]:o for o in s.objects if o.type=='CAMERA'}
land=next(o for o in s.objects if o.name.startswith('岩坪与东侧'))
floor=BVHTree.FromObject(land,dg)
def height(x,y):return floor.ray_cast((x,y,3),(0,0,-1),10)[0].z
m=np.frombuffer(base64.b64decode(data['poses']),dtype='<f4').reshape(data['frames'],-1,3,4)
X,Y=-1.58,.43;lift=height(X,Y)
def arr(i):
 p=data['bank'][data['parts'][i][1]][0]
 return m[:,i,:,:3]@np.array(p).T+m[:,i,:,3:4]
left=next(i for i,r in enumerate(data['parts']) if r[0]=='foot.L')
right=next(i for i,r in enumerate(data['parts']) if r[0]=='foot.R')
base_left=arr(left)[0].T;base_right=arr(right)[0].T
def solve(x0,y0):
 def touch(foot):return min(c-height(x0-b,y0+a)for a,b,c in foot)
 v=touch(base_left);u=touch(base_right)
 return abs(v-u)+.0009*math.hypot(x0-X,y0-Y),x0,y0,abs(v-u)
original=solve(X,Y)
candidates=[solve(X+i*.012,Y+j*.012)for i in range(-25,26)for j in range(-25,26)]
best=min(candidates)
best=min(solve(best[1]+i*.0005,best[2]+j*.0005)for i in range(-12,13)for j in range(-12,13))
X,Y=best[1:3];lift=height(X,Y)
print('placement',original,best,flush=True)
def place(v):
 x,y,z=v.transpose(1,0,2);return np.stack((X-y,Y+x,lift+z),1)
cloud=[place(arr(i))for i in range(len(data['parts']))]
pts=np.concatenate(cloud,axis=2)
soles=[]
for i in [left,right]:
 foot=[]
 for a in cloud[i]:
  foot.append(min(z-height(x,y)for x,y,z in a.T))
 soles.append(foot)
shift=-np.minimum(*soles)
pts[:,2,:]+=shift[:,None]
report=dict(original=original,refined=best,source=sha(scene_path),action=sha(clip),frames=data['frames'],base=[X,Y,lift],foot_before=soles,shift=shift.tolist(),foot_after=(np.array(soles)+shift).tolist(),framing={},wall_test={})
for k in 'ABC':
 c=cams[k];M=c.calc_matrix_camera(dg,x=3200,y=1800)@c.matrix_world.inverted()
 xy=np.array(M)[:,:3]@pts+np.array(M)[:,3:4]
 uv=.5*(1+xy[:,:2,:]/xy[:,3:4,:])
 stats=[]
 for f in range(len(uv)):
  a,b=uv[f].min(axis=1);u,v=uv[f].max(axis=1)
  stats.append([round(float(t),5)for t in [a,b,u,v,(v-b)*1800]])
 hidden=[]
 for f in range(len(pts)):
  for i,(name,_,_)in enumerate(data['parts']):
   if name not in ('head','掌面.L','掌面.R','foot.L','foot.R','chest'):continue
   target=Vector(cloud[i][f].mean(axis=1));target.z+=shift[f]
   ray=target-c.location
   hit=s.ray_cast(dg,c.location,ray.normalized(),distance=ray.length-.008)
   if hit[0]:hidden.append([f+1,name,hit[4].name])
 report['framing'][k]=dict(bbox=stats,hidden=hidden)
 print(k,'hidden',len(hidden),'height',min(r[-1]for r in stats),max(r[-1]for r in stats))
# Casting to the west wall. How far must one reach from the originally proposed mark?
for label,z in [('掌',1.31),('脚',.78)]:
 start=Vector((-5.95,1.54,z))
 hit=s.ray_cast(dg,start,(-1,0,0),distance=3)
 if hit[0]:report['wall_test'][label]=[hit[4].name,list(hit[1]),(hit[1]-start).length]
(root/'迎掌定位.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
f=24
for i,(n,t,c) in enumerate(data['parts']):
 coords=cloud[i][f].copy();coords[2]+=shift[f]
 me=bpy.data.meshes.new(n);me.from_pydata(coords.T.tolist(),[],data['bank'][t][1]);me.update()
 ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob)
 mat=bpy.data.materials.new(n);mat.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(*c,1)
 me.materials.append(mat)
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
s.cycles.samples=12;s.render.resolution_percentage=50
for k in 'ABC':
 s.camera=cams[k];s.render.filepath=str(root/(k+'迎掌定位.jpg'));bpy.ops.render.render(write_still=True)
