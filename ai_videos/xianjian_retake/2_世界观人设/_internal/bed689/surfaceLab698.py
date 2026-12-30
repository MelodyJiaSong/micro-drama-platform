"""原生节点、阳光与材质连接检查。只读整楼工程，保留材质变体和未连接数量。"""
from pathlib import Path
import sys,bpy,hashlib,json,collections,math
from mathutils import Vector
r=Path(__file__).resolve().parent
v,site=sys.argv[sys.argv.index('--')+1:]
d=r/v;src=d/(site+'_689.blend')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=sha(src)
bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
s=bpy.context.scene;assert s.name==site
assert s.render.engine=='CYCLES' and s.unit_settings.scale_length==1.
used=collections.Counter();users={};empty=[];lights=[];suns=[]
def q(value):
 if isinstance(value,(int,str,bool)):return value
 if isinstance(value,float):return round(value,6)
 try:return [round(x,6)for x in value]
 except Exception:return None
def graph(mat):
 nt=mat.node_tree
 if not nt:return {'type':'no tree','color':q(mat.diffuse_color)}
 outputs=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
 if not outputs:return {'type':'no output'}
 stack=[(outputs[0],0)];checked=set();types=collections.Counter();principled=[];signatures=[]
 while stack:
  node,depth=stack.pop()
  if node in checked:continue
  checked.add(node);types[node.type]+=1
  attributes=dict(kind=node.type)
  for field in ('operation','blend_type','noise_dimensions','wave_type','wave_profile','space','gradient_type','vector_type','distribution','interpolation','extension','attribute_name'):
   if hasattr(node,field):attributes[field]=str(getattr(node,field))
  if node.type=='TEX_IMAGE':attributes['image']=node.image.name if node.image else 'EMPTY'
  if node.type=='VALTORGB':attributes['ramp']=[[q(a.position),q(a.color)]for a in node.color_ramp.elements]
  attrs=[]
  for inp in node.inputs:
   if inp.is_linked:
    for link in inp.links:
     stack.append((link.from_node,depth+1));attrs.append([inp.identifier,link.from_node.type,link.from_socket.identifier])
   elif hasattr(inp,'default_value'):attrs.append([inp.identifier,q(inp.default_value)])
  attributes['inputs']=attrs
  signatures.append(attributes)
  if node.type=='BSDF_PRINCIPLED':
   p={}
   for key in ('Base Color','Roughness','Normal','Metallic','Specular IOR Level','Alpha','Emission Strength','Transmission Weight'):
    if key in node.inputs:
     k=node.inputs[key];p[key]=k.links[0].from_node.type if k.is_linked else q(k.default_value)
   principled.append(p)
 return dict(type='nodes',connected=dict(types),surfaces=principled,signature=hashlib.sha256(json.dumps(signatures,sort_keys=True).encode()).hexdigest())
for o in s.objects:
 if o.hide_render:continue
 if o.type=='LIGHT':
  l=o.data;direction=o.matrix_world.to_quaternion() @ Vector((0,0,-1))
  item=dict(name=o.name,type=l.type,power=q(l.energy),tint=q(l.color),direction=q(direction),location=q(o.matrix_world.translation))
  lights.append(item)
  if l.type=='SUN' and l.energy>0:suns.append(dict(item,altitude=round(math.degrees(math.asin(-direction.z)),3),angle=round(math.degrees(l.angle),3)))
 if o.type not in ('MESH','CURVE','SURFACE','FONT'):continue
 if not o.material_slots:empty.append(o.name)
 for slot in o.material_slots:
  mat=slot.material
  if mat:
   ident=(Path(mat.library.filepath).name+'/' if mat.library else '')+mat.name
   used[ident]+=1;users.setdefault(ident,mat)
materials={k:dict(count=used[k],**graph(users[k])) for k in sorted(used)}
summary=collections.Counter()
for k,row in materials.items():
 summary['materials']+=1
 if row['type']!='nodes': summary[row['type']]+=1;continue
 assert row['connected']['OUTPUT_MATERIAL']==1
 for field,values in [('grain',['TEX_NOISE','TEX_WAVE','TEX_IMAGE','TEX_VORONOI','TEX_BRICK']),('normal',['BUMP','NORMAL_MAP']),('light',['EMISSION']),('pbr',['BSDF_PRINCIPLED'])]:
  if any(node in row['connected']for node in values):summary[field]+=1
 for pbr in row['surfaces']:
  for key in ('Base Color','Normal','Roughness'):
   if isinstance(pbr.get(key),str):summary['linked '+key]+=1
  rough=pbr['Roughness']
  assert isinstance(rough,str) or 0<=rough<=1
sig=sha(src);assert before==sig
report=dict(instance=site,project=sig,script=sha(Path(__file__)),engine=s.render.engine,units=s.unit_settings.system,unitScale=s.unit_settings.scale_length,
 transform=s.view_settings.view_transform,look=s.view_settings.look,exposure=s.view_settings.exposure,gamma=s.view_settings.gamma,materials=materials,empty=empty,lights=lights,suns=suns,summary=dict(summary))
dest=d/(site+'_materials.json')
if dest.exists():assert report==json.loads(dest.read_bytes())
else:dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
print('MATERIALS',site,summary,'no slots',len(empty),empty[:3],flush=True)
print('COLOR',report['transform'],report['look'],report['exposure'],len(lights),suns,flush=True)

