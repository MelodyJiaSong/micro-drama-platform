"""余杭客栈的院落清点。图上数字是临时勘测标识。只读母工程。"""
import bpy,math,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base))
from setup_room import render
def sha(path):
 with path.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def model(version,key,mode):
 assert key in ('yuhang','yuhang_after')and mode in ('render','test')
 d=base/version;file=d/(key+'_689.blend');sig=sha(file)
 target=d/'inspection'/('court_'+key);target.mkdir(exist_ok=True,parents=True)
 layout=d/(key+'_layout.json')
 anchors=json.loads((d/'yuhang_layout.json').read_bytes())['inn']['anchors']
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
 scene=bpy.context.scene;bpy.context.view_layer.update();ctx=bpy.context.evaluated_depsgraph_get()
 doc=dict(project=sig,site=key,layout=sha(layout),anchorLayout=sha(d/'yuhang_layout.json'),program=sha(Path(__file__)),markers=[],images={})
 def tag(alias,desc,base_name,xy,offset):
  pts=list(xy)
  candidates=[o for o in scene.objects if o.name.split('.')[0]==base_name and math.dist(o.matrix_world.translation.xy,pts)<.012 and not o.hide_render and not o.hide_viewport]
  assert len(candidates)==1,(alias,desc,[(o.name,tuple(o.matrix_world.translation))for o in candidates])
  obj=candidates[0];loc=obj.matrix_world.translation
  if alias:
   record=anchors[alias]
   assert obj.name==record[0] and math.dist(record[1:],loc)<.003,(alias,obj.name,record,loc)
  actual=obj.evaluated_get(ctx)
  vs=[actual.matrix_world@V(v) for v in actual.bound_box]
  span=[[fun(v[k]for v in vs)for k in range(3)]for fun in (min,max)]
  point=loc.xy+V(offset)
  doc['markers'].append(dict(index=len(doc['markers'])+1,item=desc,object=obj.name,origin=list(loc),extent=span,mark=list(point)))
 tag('门石','主楼门石','门石',(3.4,-12.879),(-1.15,-.69))
 tag('井心','井心','水面',(-.72,-20.731),(-.19,-1.68))
 tag('井沿提桶','汲水桶','汲水桶',(-.436,-20.041),(.893,1.17))
 tag('洗衣桶','井后木桶','洗衣桶',(-1.242,-19.504),(-.34,1.31))
 tag(None,'西侧褐布盆','洗衣盆',(-2.187,-20.047),(-1.34,.80))
 tag('蓝布洗衣盆','东侧蓝布盆','洗衣盆',(.715,-20.953),(1.27,-.10))
 tag(None,'院东浅盆','洗衣盆',(11.227,-17.426),(-1.36,.37))
 tag('东门水桶','院东木桶','院东木桶',(12.688,-18.611),(1.08,.88))
 tag('对门正中','对街院门','对门深影',(3.458,-26.728),(1.43,.92))
 for row in doc['markers']:print(row['index'],row['object'],[round(x,3)for x in row['origin']],flush=True)
 objects=[o for o in scene.objects if not o.hide_render and not o.hide_viewport and o.name.split('.')[0]in ('洗衣盆','洗衣桶','汲水桶','院东木桶')and -26.5<o.matrix_world.translation.y<-12.5]
 assert sorted(o.name for o in objects)==sorted(r['object']for r in doc['markers'][2:8]),[o.name for o in objects]
 doc['tubs']=sorted(o.name for o in objects)
 survey=d/(key+'_court_counts.json')
 if survey.exists():assert json.loads(survey.read_bytes())==doc
 else:survey.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n','utf8')
 if mode=='test':return
 assert key=='yuhang'
 cameras={}
 def view(label,eye,aim,f):
  c=bpy.data.cameras.new('验收'+label);c.clip_start=.025
  o=bpy.data.objects.new('验收 · '+label,c);scene.collection.objects.link(o)
  o.location=eye;o.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
  c.lens=f;cameras[label]={'camera':o.name};return o
 def record(label,title,cam):
  path=target/(label+'.jpg');meta=path.with_suffix('.json');assert not path.exists()and not meta.exists()
  width=1920 if label=='yard' else 1440
  render(scene,cameras,target,[label],width,22)
  image=dict(name=label,title=title,source=sha(survey),program=sha(Path(__file__)),image=sha(path),project=sig,lens=cam.data.lens,eye=list(cam.location),axis=list(cam.matrix_world.to_quaternion()@V((0,0,-1))),projection=cam.data.type,clip=cam.data.clip_start,span=cam.data.ortho_scale)
  meta.write_text(json.dumps(image,ensure_ascii=False,indent=2)+'\n','utf8')
 # Two unobstructed views, then a plan cut below the eaves with a non-shadowing index.
 w=view('well',(-.16,-16.488,3.445),(-.69,-20.304,.46),32.)
 e=view('apron',(8.541,-16.694,1.694),(11.841,-18.035,.288),33.)
 record('well','井边两桶两盆',w);record('apron','院东浅盆与木桶',e)
 cam=view('yard',(3.4,-19.91,25.9),(3.4,-19.91,0),40.)
 cam.rotation_euler=(0.,0.,0.);cam.data.type='ORTHO';cam.data.ortho_scale=29.3;cam.data.clip_start=23.02
 def paint(n,c,power):
  mat=bpy.data.materials.new(n);mat.use_nodes=True
  tree=mat.node_tree;tree.nodes.clear();node=tree.nodes.new('ShaderNodeEmission')
  node.inputs[0].default_value=(*c,1);node.inputs[1].default_value=power
  tree.links.new(node.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
  return mat
 ink=paint('勘测号 · 墨青',(.008,.062,.076),.82)
 line=paint('勘测号 · 米白',(1.,.937,.811),3.7)
 def annotation(g,material):
  ob=bpy.data.objects.new('院落勘测临时图签',g)
  scene.collection.objects.link(ob);g.materials.append(material)
  ob.visible_diffuse=ob.visible_glossy=ob.visible_shadow=ob.visible_transmission=ob.visible_volume_scatter=False
  return ob
 def poly(points,material):
  g=bpy.data.meshes.new('temporary survey')
  g.from_pydata(points,[],[list(range(len(points)))]);g.update()
  return annotation(g,material)
 def circle(q,z,r,mat):
  poly([(q.x+r*math.cos(i*math.tau/64),q.y+r*math.sin(i*math.tau/64),z)for i in range(64)],mat)
 for row in doc['markers']:
  x=V(row['mark']);aim=V(row['origin'][:2]);v=aim-x
  v.normalize();point=aim-v*.105;normal=V((-v.y,v.x))
  for mat,width,z,r in [(ink,.032,2.73,.072),(line,.012,2.742,.049)]:
   poly([(*pos,z)for pos in [x+width*normal,x-width*normal,point-width*normal,point+width*normal]],mat)
   circle(point,z+.003,r,mat)
  circle(x,2.761,.304,line);circle(x,2.768,.277,ink)
  tt=bpy.data.curves.new('索引','FONT');tt.body=str(row['index']);tt.size=.455;tt.align_x='CENTER';tt.align_y='CENTER'
  obj=annotation(tt,line);obj.location=(*x,2.779)
 record('yard','院地剖视 · 上北下南',cam)
 assert sha(file)==sig
if __name__=='__main__':model(*sys.argv[sys.argv.index('--')+1:])

