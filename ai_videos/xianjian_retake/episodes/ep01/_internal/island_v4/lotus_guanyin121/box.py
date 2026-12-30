from pathlib import Path
import bpy,math,json,hashlib,bmesh
from mathutils import Vector as V
H=Path(__file__).resolve().parent
s=bpy.context.scene
control,cine,geo=[next(c for c in s.collection.children if c.name.startswith(f'0{i} •'))for i in range(3)]
obs=bpy.data.objects
hd=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=json.loads((H/'prebox.json').read_bytes())
assert hd(Path(bpy.data.filepath))==meta['layout']
def new(n,data,group,parent,p):
 o=obs.new(n,data);group.objects.link(o);o.parent=parent;o.location=p
 return o
base=new('符箱石柱',None,control,None,(18.242,48.17,.134))
lid=new('符箱翻盖',None,control,base,(0,.169,.295))
def shape(n,par,p,d,mat,sz=0,block=False):
 m=bpy.data.meshes.new(n)
 bm=bmesh.new()
 if sz:bmesh.ops.create_cone(bm,cap_ends=True,segments=sz,radius1=.5,radius2=.5,depth=1)
 else:bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:
  for i in range(3):v.co[i]*=d[i]
 bm.to_mesh(m);bm.free()
 group=geo if block else cine
 o=new(n,m,group,par,p)
 col=tuple((k/255.)**2.2 for k in bytes.fromhex(mat))+(1,)
 o.color=col
 name='莲阵.'+mat
 mm=bpy.data.materials.get(name)
 if not mm:
  mm=bpy.data.materials.new(name);mm.use_nodes=True;mm.diffuse_color=col
  pr=mm.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=col
  pr.inputs['Roughness'].default_value=.49
 m.materials.append(mm)
 return o
pillar=shape('石柱·藏符',base,(0,0,-.44),(.55,.55,1.088),'889993',8)
shape('压顶',base,(0,0,.092),(.678,.678,.078),'C1C8C5',8)
shape('柱箍',base,(0,0,.027),(.59,.59,.04),'758781',8)
p=shape('B.藏符柱',base,(0,0,-.438),(.647,.647,1.138),'BDC3C9',8,True)
wood='713C24';dark='432516';brass='D3A45C'
case=shape('符匣·底',base,(0,0,.151),(.497,.348,.04),dark)
for sign in (-1,1):
 shape('榫板',base,(sign*.236,0,.229),(.025,.346,.132),wood)
 shape('匣板',base,(0,sign*.161,.229),(.47,.023,.132),wood)
 for z in (.164,.283):shape('铜条',base,(0,sign*.175,z),(.5,.008,.015),brass)
 for y in (-.176,.176):shape('铜角',base,(sign*.195,y,.23),(.023,.012,.13),brass)
shape('锁牌',base,(0,-.18,.249),(.075,.018,.075),brass)
shape('钥孔',base,(0,-.191,.249),(.018,.006,.032),dark)
cover=shape('木匣盖',lid,(0,-.17,.042),(.505,.35,.084),'8D4A2A')
for sign in (-1,1):
 shape('铜箍',lid,(sign*.195,-.17,.045),(.023,.354,.096),brass)
 shape('盖边',lid,(0,-.17+sign*.17,.016),(.51,.017,.023),brass)
shape('揭扣',lid,(0,-.357,.017),(.079,.025,.044),brass)
c=shape('B.木匣',base,(0,0,.153),(.497,.348,.044),'865028',0,True)
for sign in (-1,1):
 shape('B.匣板',base,(sign*.235,0,.229),(.028,.346,.132),'865028',0,True)
 shape('B.匣面',base,(0,sign*.162,.229),(.47,.024,.132),'865028',0,True)
l=shape('B.盖',lid,(0,-.17,.042),(.505,.35,.084),'BD7944',0,True)
for a,b,cg in [(base,pillar,p),(base,case,c),(lid,cover,l)]:meta['duals'].append([a.name,b.name,cg.name])
obs['藏符叶.001'].location.y+=1.15
def ease(start,stop,x):
 t=max(0,min(1,(x-start)/(stop-start)))
 return t*t*(3-2*t)
def key(o,f,loc,rot=None,scale=None):
 for k,v in [('location',loc),('rotation_euler',rot),('scale',scale)]:
  if v is not None:
   setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def link(o,f,a,b):
 key(o,f,a,(b-a).normalized().to_track_quat('Z','Y').to_euler(),(1.,1.,(b-a).length))
hero=obs['少年 · 落点'];palm=obs['Fist-1'];upper=obs['Sleeve-1'];lower=obs['Wrist-1'];paper=obs['五符主控']
# Store original shoulder and wrist before re-keying any channels.
frames={}
for f in range(2894,2960):
 s.frame_set(f);frames[f]=(upper.location.copy(),palm.location.copy(),hero.location.copy(),paper.location.copy(),paper.rotation_euler.copy())
maxReach=0
for f,(sh,h,pos,notes,rotation)in frames.items():
 t=ease(2910,2919,f)
 angle=-1.86*t
 key(lid,f,None,(angle,0.,0.))
 touch=V((18.242,48.339-.372*math.cos(angle)-.02*math.sin(angle),.447-.372*math.sin(angle)+.02*math.cos(angle)))
 hand=h.lerp(touch-pos,ease(2894,2910,f))
 grasp=V((18.242,48.095,.374))
 if f>2915:
  release=V((18.242,48.17,.763))
  hand=hand.lerp(release-pos,ease(2915,2919,f))
  hand=hand.lerp(grasp-pos,ease(2918,2926,f))
 if f>2926:
  high=V((18.241,48.093,.565))
  hand=(grasp-pos).lerp(high-pos,ease(2926,2932,f)).lerp(h,ease(2930,2939,f))
 if f>=2940:hand=h
 v=hand-sh
 if v.length>.697:hand=sh+v.normalized()*.697
 if f in range(2907,2936,2):print('arc',f,round(v.length,3),[round(x,3) for x in pos+hand],flush=True)
 maxReach=max(maxReach,v.length)
 pole=V((-.75,-.63,-.72));v=hand-sh;u=v.normalized()
 elbow=(hand+sh)*.5+math.sqrt(max(.00018,.33*.33-.25*v.length**2))*(pole-u*pole.dot(u)).normalized()
 link(upper,f,sh,elbow);link(lower,f,elbow,hand);key(palm,f,hand)
 resting=V((18.264,48.114,.310))
 lift=ease(2925,2929,f)
 point=resting.lerp(pos+hand+V((.012,.023,-.064)),lift)
 point=point.lerp(pos+hand+V((.018,.026,.047)),ease(2932,2939,f))
 if f in (2925,2926,2927):print('grasp',f,'wrist to paper',(point-(pos+hand)).length)
 key(paper,f,point,(rotation.x*lift,rotation.y*lift,.14+(rotation.z-.14)*lift))
print('REACH',maxReach)
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
path=H/'full.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
meta['layout']=hd(path)
(H/'track.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')

