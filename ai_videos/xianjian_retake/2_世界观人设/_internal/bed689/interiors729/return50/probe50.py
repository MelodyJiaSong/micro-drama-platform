from pathlib import Path
import bpy,json,mathutils as mu,hashlib,re,collections
R=Path(__file__).resolve().parent
B=R.parents[1]
f=Path(bpy.data.filepath);key=f.stem[:-4]
layout=f.with_name(key+'_layout.json')
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
j=json.loads(layout.read_text('utf8'))
scene=bpy.context.scene
ob=bpy.data.objects
def vec(v):return [round(x,5) for x in v]
def box(o):
 w=[o.matrix_world@mu.Vector(p) for p in o.bound_box]
 return [vec(map(min,zip(*w))),vec(map(max,zip(*w)))]
def mat(m):
 if not m:return None
 g=m.node_tree
 if not g:return {'diffuse':vec(m.diffuse_color)}
 res={'users':m.users,'nodes':dict(collections.Counter(n.type for n in g.nodes)),'parameters':[],'links':[[x.from_node.name,x.from_socket.name,x.to_node.name,x.to_socket.name]for x in g.links]}
 for n in g.nodes:
  d={'name':n.name}
  if n.type=='TEX_IMAGE' and n.image:d.update(name=n.image.name,size=list(n.image.size),pack=bool(n.image.packed_file))
  if n.type=='VALTORGB':d['stops']=[(round(s.position,4),vec(s.color))for s in n.color_ramp.elements]
  for a in n.inputs:
   if a.is_linked or not hasattr(a,'default_value'):continue
   v=a.default_value
   if isinstance(v,(int,float)):d[a.name]=round(v,6)
   elif hasattr(v,'__len__') and not isinstance(v,str):
    try:d[a.name]=vec(v)
    except:pass
  res['parameters'].append(d)
 return res
def descr(o):
 return {'id':o.name,'pos':vec(o.matrix_world.translation),'dims':vec(o.dimensions),'xyz':vec(o.matrix_world.to_euler()),'bbox':box(o),'material':[x.name for x in o.material_slots],'hide_render':o.hide_render,'library':o.library.name if o.library else None,'type':o.type}
res={'project':sha(f),'layout':sha(layout),'version':bpy.app.version_string,'units':[scene.unit_settings.system,scene.unit_settings.scale_length],'color':[scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma],'libraries':[(x.name,bool(x.packed_file))for x in bpy.data.libraries],'materials':{},'cameras':{},'anchors':{},'props':[],'lights':[],'collections':{},'counts':dict(collections.Counter(o.type for o in ob))}
for c in bpy.data.collections:res['collections'][c.name]=len(c.objects)
for m in bpy.data.materials:res['materials'][(m.library.name+'/' if m.library else '')+m.name]=mat(m)
for o in ob:
 if o.type=='LIGHT':res['lights'].append([o.name,vec(o.matrix_world.translation),o.data.type,o.data.energy,vec(o.data.color),o.hide_render])
 if o.type in ['MESH','CURVE','SURFACE'] and re.search('桌面|净瓶|陶提壶|中席|泼茶|翻茶|椅座|座面|凳面|陶盆|花盆|壶|茶杯|茶盏|帐榻|架顶|屉柜|柜顶|立柜|立轴|画幅|帐幔|纱幔额边|巾架|巾帕|面盆|竹笠|画轴|木剑|陶酒坛|酒坛|桶箍|木桶|老缸|炉灶|菜案|覆碗竹罩|书案面|巾杆|角柜|地格盘|床榻|枕芯|灰褐矮方物|独杆|柜身|木算盘|暗板|柜上蓝巾|棕竹盆|坛盖|梯下|挂灯|茶碗|白瓷瓶|地槛|柜台',o.name):
  res['props'].append(descr(o))
for room,rec in j.items():
 if room=='inn':continue
 res['anchors'][room]={};res['cameras'][room]={}
 for name,v in rec['anchors'].items():
  o=ob.get(v[0]);res['anchors'][room][name]=dict(layout=v,actual=descr(o) if o else None)
 for name,v in rec['views'].items():
  c=ob.get(v['camera'])
  if not c:res['cameras'][room][name]=None;continue
  a=c.matrix_world.translation;t=mu.Vector(v['target'])-a
  res['cameras'][room][name]=dict(id=c.name,eye=vec(a),lens=c.data.lens,clip=c.data.clip_start,sensor=c.data.sensor_width,ortho=c.data.ortho_scale,type=c.data.type,errorXYZ=round((a-mu.Vector(v['eye'])).length,6),cosTarget=round((c.matrix_world.to_quaternion()@mu.Vector((0,0,-1))).dot(t.normalized()),6))
(R/(key+'_actual.json')).write_text(json.dumps(res,ensure_ascii=False,indent=1),'utf8')
print(key, len(res['props']),len(res['materials']),len(res['lights']),res['counts'],flush=True)
