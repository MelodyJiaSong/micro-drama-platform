"""《风雪惊变》外景服设动作层。仅重开已核对的副本，不改原件及相机。"""
import sys,os,time,hashlib,math,json
os.environ['OPENBLAS_NUM_THREADS']='1'
from math import pi,cos,sin,atan2,sqrt
from pathlib import Path
from mathutils import Vector,Matrix
import bpy,numpy as np
base=Path(__file__).resolve().parent
exec(compile((base/'mergeH.py').read_text('utf8'),'mergeH.py','exec'))
def read(f):return json.loads(f.read_text('utf8'))
def write(f,x):f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sub(o,x):return next(j for j in o.children if j.name.startswith(x))
def clip(v):return max(0.,min(1.,v))
def down(x):return x*x*(3.-2.*x)
def add(n,obj=None,P=None,xyz=(0,0,0)):
 o=bpy.data.objects.new(n,obj);s.collection.objects.link(o);o.parent=P;o.location=xyz
 return o
def rgba(h):return tuple((int(h[q:q+2],16)/255.)**2.2 for q in (0,2,4))+(1.,)
def fabric(col,stuff='linen'):
 name='风雪·'+col+stuff
 if name in bpy.data.materials:return bpy.data.materials[name]
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgba(col)
 nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
 bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value={'gold':.46,'leather':.621,'thread':.59}.get(stuff,.836)
 if stuff=='gold':bs.inputs['Metallic'].default_value=.71
 if stuff in ('thread','linen'):bs.inputs['Sheen Weight'].default_value=.086
 tex=N('ShaderNodeTexCoord');coord=tex.outputs['Object']
 def detail(src,scale,pattern=None):
  noise=N('ShaderNodeTexNoise')
  if pattern:
   v=N('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=pattern;L(src,v.inputs[0]);src=v.outputs[0]
  noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=3.6
  noise.inputs['Roughness'].default_value=.62
  L(src,noise.inputs[0]);return noise.outputs[0]
 coarse=detail(coord,19,(1.2,1.3,.79));small=detail(coord,252.,(1.2,1.2,2.73))
 shade=N('ShaderNodeMixRGB');shade.inputs[0].default_value=.446
 L(coarse,shade.inputs[1]);L(small,shade.inputs[2])
 ramp=N('ShaderNodeValToRGB');L(shade.outputs[0],ramp.inputs[0])
 c=rgba(col)[:3]
 for j,amp in enumerate((.36,1.64)):
  stop=ramp.color_ramp.elements[j];stop.position=.29+.42*j;stop.color=tuple(min(1.,x*amp)for x in c)+(1.,)
 L(ramp.outputs[0],bs.inputs['Base Color'])
 bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=.421;bp.inputs['Distance'].default_value=.00132
 L(small,bp.inputs['Height']);L(bp.outputs['Normal'],bs.inputs['Normal'])
 return m
def geometry(n,v,f,idx,mats,sharp=()):
 m=bpy.data.meshes.new(n);m.from_pydata(v,[],f)
 for mat in mats:m.materials.append(mat)
 if len(mats)>1:m.polygons.foreach_set('material_index',np.array(idx,'i'))
 smooth=np.full(len(f),True,dtype='?')
 if len(sharp):smooth[list(sharp)]=False
 m.polygons.foreach_set('use_smooth',smooth);m.update()
 return m
def writechannel(o,prop,data):
 a=np.asarray(data,'f');n=len(a)
 if n<=1:return
 key=o.path_from_id(prop)if o.id_data!=o else prop
 for j,values in enumerate(a.T if a.ndim>1 else [a]):
  v=values[0];ix=j if a.ndim>1 else -1
  if ix==-1:setattr(o,prop,float(v))
  else:getattr(o,prop)[j]=float(v)
  if values.max()-values.min()<1e-6:continue
  o.keyframe_insert(prop,index=ix,frame=1,group='风雪行装')
  ad=o.id_data.animation_data
  st=ad.action.layers[0].strips[0];cb=st.channelbag(ad.action_slot)
  fc=next(x for x in cb.fcurves if x.data_path==key and x.array_index==j)
  assert len(fc.keyframe_points)==1,(o.name,prop,j,len(fc.keyframe_points))
  pts=fc.keyframe_points;pts.add(n-1)
  pts.foreach_set('co',np.column_stack((np.arange(1,n+1,dtype='f'),values)).ravel())
  tag=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
  pts.foreach_set('interpolation',np.full(n,tag,'i'))
  fc.update()
def boots(k,j,leg):
 # Narrow cloth toes, a flat stitched sole, a leather welt and a separate ankle.
 tibia=sub(leg,'胫');shoe=sub(tibia,'鞋')
 basecloth=sub(tibia,'靴筒')
 mats=[fabric('302723','leather'),fabric('211F1B','leather'),fabric('584537','leather'),fabric('8C7960','thread'),fabric('473A32','leather')]
 if k==6:mats[0]=fabric('554539','linen')
 if k in (9,10,11,12):mats[0]=fabric('221E1C','leather')
 pts=[];faces=[];ids=[];sharp=[];seg=32
 def loft(profile,step,around):
  lo=len(pts)
  for u,a in enumerate(profile):
   for i in range(seg):
    pt=step(i*2*pi/seg,u,*a[1:]);pts.append(pt)
    if u:
     n=lo+u*seg+i;l=lo+u*seg+(i+1)%seg
     faces.append((n-seg,l-seg,l,n));ids.append(a[0])
  sharp.extend((len(faces),len(faces)+1))
  faces.extend((tuple(reversed(range(lo,lo+seg))),tuple(range(len(pts)-seg,len(pts)))))
  ids.extend((around,around))
 def path(theta,u,z,X,Y,y0,lift):
  x=sin(theta);y=-cos(theta)
  r=(abs(x)**2.74+abs(y)**2.74)**(-1/2.74)
  return (X*x*r*(1-.127*y)+.006*(1-2*j)*y,Y*y*r+y0,z+lift*max(0,-y)**4)
 rings=[
  (1,-.084,.066,.139,-.006,.009),(1,-.081,.07,.146,-.006,.012),
  (2,-.069,.072,.148,-.006,.013),(3,-.066,.072,.148,-.006,.013),
  (1,-.063,.071,.148,-.006,.013),(0,-.061,.067,.143,-.005,.012),
  (0,-.035,.067,.142,-.005,.014),(0,-.021,.065,.135,-.001,.012),
  (0,-.011,.063,.11,.016,.004),(0,.003,.062,.094,.029,0),
  (0,.017,.061,.077,.044,0),(0,.057,.063,.069,.052,0),
  (0,.064,.065,.069,.052,0),(4,.071,.066,.069,.052,0),
  (0,.099,.063,.066,.054,0),(0,.105,.06,.064,.054,0)]
 loft(rings,path,1)
 shoe.data=geometry('麻底鞋',pts,faces,ids,mats,sharp)
 shoe['last']='布鞋楦／缝沿与底面分开'
 sole=np.asarray(pts[:seg],dtype=float)
 pts=[];faces=[];ids=[];sharp=[]
 def calf(th,u,z,x,y):
  r=1+.018*sin(th*6+1.73*u)+.011*cos(th*3+1.14*u)
  return x*r*sin(th),-y*r*cos(th),z+.0016*sin(4*th+u*.34)
 loft([(0,.007,.057,.055),(0,.052,.059,.058),(0,.069,.061,.059),(1,.073,.067,.063),(2,.081,.066,.062),(1,.085,.063,.062),(0,.096,.062,.062),(0,.12,.056,.061),(4,.128,.06,.063),(0,.142,.059,.061),(0,.205,.063,.076),(0,.249,.069,.079),(4,.308,.075,.081),(0,.328,.077,.082),(0,.341,.085,.085),(1,.361,.086,.086),(2,.365,.087,.088),(1,.369,.085,.086),(0,.389,.081,.084),(0,.426,.079,.079)],calf,0)
 if k in (2,3,5,7,8,10,11,12,13,14):
  for sign in (-1,1):
   lo=len(pts)
   for i in range(113):
    a=i/112.;b=(1-2*j)*.811+a*sign*6.55*pi
    t=.102+a*.225
    X=.065+.013*a**2+.002*sign;Y=.064+.022*min(1,a*1.6)+.001*sign
    for l in (-1,1):
     pts.append((X*sin(b),-Y*cos(b),t+.0056*l))
    if i:
     n=len(pts)-2;ids.append(3 if k in (2,3,5,7) else 2)
     faces.append((n-2,n,n+1,n-1))
 basecloth.data=geometry('靴帮及绑腿',pts,faces,ids,mats,sharp)
 return shoe,sole
def undersuit(o,k):
 # The under-trousers are visible only through the side opening and as the robe lifts.
 z=o.data.copy();o.data=z
 for p in z.vertices:
  a=clip(-p.co.z/.423);phi=atan2(p.co.y,p.co.x)
  dr=(.72-.097*a+.071*sin(a*23-.5*phi)+.034*cos(phi*11+.25*sin(4*a)))
  p.co.x*=dr*.935;p.co.y*=dr
  if a>.56:p.co.z+=.005*sin(phi*9+a*4)
 z.update()
 if not o.name.startswith('黑衣'):z.materials[0]=fabric('3B3835'if k!=6 else'70675D')
def paint(k,who,thin=False):
 foot={1:'555557',2:'233247',3:'26314A',4:'493720',5:'4F443F',6:'CCC1A9',7:'3F4147',8:'292732',9:'48241C',10:'333744',11:'343741',12:'323644',13:'302F3A',14:'705034',15:'4B6145',16:'886F64'}
 border={1:'8B7F68',2:'3C3630',3:'6B563F',4:'3F382F',5:'62564C',6:'948573',7:'796D61',8:'8A6B3E',9:'846847',14:'795432',15:'534A38',16:'AF9883'}
 wave={1:'343331',2:'181F28',3:'151D2C',4:'332F24',5:'322C2D',6:'98836C',7:'282C30',8:'191925',9:'302327'}
 if thin:return [fabric('22222A'),fabric('131519'),fabric('353037'),fabric('342D2B'),fabric('2C2D31')]
 return [fabric(foot[k]),fabric(wave.get(k,'282731')),fabric(border.get(k,'706449'),'thread'),fabric('735A45'if k not in (6,8)else'BAA284','thread'),fabric('857867'if k==5 else 'B0A696'if k==6 else '282323')]
def drape(k,root,poses,thin=None):
 # Parametric robe wraps continuously around both hips; a narrow overlap crosses in front.
 # Skinning is evaluated in actor space including both knees. Reproject onto an orthogonal
 # basis for efficient shape keys, and save explicit linear channels in the Blender project.
 seg=88
 L={1:.835,2:.43,3:.644,4:.562,5:.772,6:.818,7:.723,8:.692,9:.49,10:.489,11:.499,12:.482,13:.595,14:.634,15:.519,16:.695}[k]
 # On horseback the front of a full-length coat folds above the knee.
 if pl=='journey' or (pl=='turn'and k in (6,8,10,11)):L=min(.612,L)
 if k in (14,15,16)and pl=='bank':L=min(.532,L)
 mats=paint(k,root,thin is not None)
 pleat={1:14,2:9,3:12,5:17,6:23,7:13,8:15}.get(k,12)
 long=clip((L-.42)/.31)
 lower=.972-L
 pts=[];faces=[];idx=[];bias=[]
 steps=sorted(set([.0,.02,.038,.057,.08,.112,.146,.18,.24,.33,.425,.53,.62,.74,.865,.931,.941,.962,.976,.983,.996,1.]))
 for i,x in enumerate(steps):
  d=x*L;z=.972-d
  basew=down(clip((d-.012)/.19));wide=long*x
  rx=.172+.054*down(clip(d/.22))+.047*x+wide*.025
  ry=.132+.019*down(clip(d/.238))+.025*x+wide*.023
  for j in range(seg+1):
   u=2*pi*j/seg
   a=u-.545-.133*x-.038*sin(3.8*x)+(.145+.056*x)*j/seg
   crease=.061*sin(pleat*a+x*.561)+.026*cos((pleat-3)*a+1.72*x)+.015*sin(2*pleat*a-.982*x+1.25)+.009*sin(25*a+.391*x)
   h=1+(crease+(.018*cos(a*5.2+x*3.102)+.016*sin(a*6.23)))*(.149+.885*basew)
   h+=.052*max(0,j/seg-.943)*17-.041*max(0,.059-j/seg)*17
   if x>.98:h+=.009
   pt=(sin(a)*rx*h,-cos(a)*ry*h+.013*x,z+.007*sin(a*3+x*1.44)*x+.012*sin(5*a-.533)*x*x)
   pts.append(pt)
   bias.append((a,d,0.))
   if i and j:
    n=len(pts)-1;faces.append((n-seg-2,n-1,n,n-seg-1))
    # inward wrap ends are covered; the fill, hem binding and overlaid cuff have separate thread.
    shade=0
    if k in (5,6)and x<.59 and cos(a)>.48:shade=4
    if j in (1,seg)or x>.969:shade=1
    if j==seg-1 or .932<x<.95 or x in (.983,):shade=2
    if j==seg and x>.983:shade=3
    idx.append(shade)
 # Unknotted ends of a long waist sash or the corner of a woven belt hang over the lap.
 for side in [-1,1]:
  if k in (10,11,12,13,15) and side==1:continue
  a0=.491 if k in (1,5,6)else -.631 if k in (3,7,8)else .788
  l=L*(.644 if side==1 else .436)
  lo=len(pts)
  for r in range(17):
   x=r/16;d=l*x
   for j in range(7):
    a=a0+side*(.086+.142*x)+(j-3)*.047+.061*sin(x*6+side)
    h=1.07+.023*cos(3.664*x+side)+.019*sin(j*1.344+x)
    rx=.183+.063*down(clip(d/.196))+.043*d/L+long*d/L*.029
    ry=.138+.024*down(clip(d/.192))+.025*d/L+long*d/L*.036
    pts.append((sin(a)*rx*h,-cos(a)*ry*h,1.003-d+.006*sin(j+side*.77+x)))
    bias.append((a,max(0,d-.029),side*.83))
    if r and j:
     n=len(pts)-1;faces.append((n-8,n-1,n,n-7));idx.append(2 if j in (1,6)or r==15 else(3 if k in (1,6)else 1))
 cloth=geometry(('暗衣'if thin is not None else'束衣')+'·袍褶',pts,faces,idx,mats)
 ob=add(('易服'if thin is not None else'行装')+'·开衩长衫%02d'%k,cloth,root)
 ob['fitted_cloth']=k;ob['hem_height']=lower
 # All basis vectors are local displacements; use the actual joints, not the shot label.
 p=np.asarray(pts,'f');a,d,strap=np.array(bias,'f').T
 wa=np.clip((.167-d)/.155,0.,1.)
 wa=wa*wa*(3-2*wa)
 right=.5+.5*np.tanh(2.5*np.sin(a))
 wind=np.clip(d/L,0.,1.)**2*(1.1+.8*np.abs(strap))
 first=1-wa;below=first*np.clip((d-.412)/.236,0,1)*.77
 leg=np.array([0,0,-.43],dtype='f')
 h=p-np.array([0,0,.89],dtype='f')
 basis=np.zeros((49,len(pts),3),dtype='f')
 def aff(start,weighted):
  for row in range(3):basis[start+row*3:start+row*3+3,:,row]=weighted.T
 aff(0,h*wa[:,None])
 for j in (0,1):
  q=h-np.array([(1-2*j)*.099,0,0],dtype='f')
  tw=right if not j else 1-right
  aff(9+18*j,tw[:,None]*(first[:,None]*q-below[:,None]*(q-leg)))
  aff(18+18*j,(tw*below)[:,None]*(q-leg))
 basis[45,:,0]=wind*.028;basis[45,:,1]=wind*(.011+.006*strap)
 basis[46,:,1]=wind*(.022+.013*strap)
 basis[46,:,2]=wind*(-.009*np.cos(a))
 basis[47,:,0]=wind*(.007*np.sin(6*a)+.024*strap)
 basis[47,:,1]=wind*(.014*np.cos(5*a)+.013*strap)
 basis[48,:,2]=wind*(.026+.028*strap)
 poses=np.array(poses,dtype=np.float64)
 val,U=np.linalg.eigh(poses.T@poses)
 chosen=val>max(2.1e-6,val.max()*1.5e-7)
 co=poses@U[:,chosen];mul=np.maximum(np.abs(co).max(0)/.958,.00001)
 co/=mul;full=(U[:,chosen].T*mul[:,None])@basis.reshape(49,-1)
 delta=full.reshape(len(mul),len(pts),3)
 rest=ob.shape_key_add(name='平裁',from_mix=False);ob.data.shape_keys.use_relative=True
 for j,b in enumerate(delta):
  key=ob.shape_key_add(name='衣褶·%02d'%(j+1),from_mix=False)
  key.slider_min=-1.;key.slider_max=1.
  key.data.foreach_set('co',np.asarray(p+b,dtype='f').ravel())
  writechannel(key,'value',co[:,j])
 nrm=np.linalg.norm((poses-(co*mul)@U[:,chosen].T),axis=1)
 ob['basis_count']=len(mul)
 ob['residual']=round(float(np.max(nrm)),6)
 if thin is not None:writechannel(ob,'scale',np.repeat(np.maximum(.00001,thin[:,None]),3,axis=1))
 return ob
def fittings():
 people={}
 def child(m):return [j for j in m.children if j.name.startswith('膝上')]
 for o in s.objects:
  if not o.name.startswith('演员') or not child(o):continue
  who=int(o.name[2:4])
  legs=sorted(child(o),key=lambda j:-j.location.x)
  body=sub(o,'躯干')
  mt=[q for q in legs[0].children if q.name.startswith('黑衣')and '下摆'in q.name]
  people[who]=dict(root=o,body=body,legs=legs,shins=[sub(q,"胫")for q in legs],suits=mt,shoe=[],pose=[],black=[],wear=[[],[]],log=[[],[]])
 for k,r in people.items():
  for j,leg in enumerate(r['legs']):
   r['shoe'].append(boots(k,j,leg))
   for ob in leg.children:
    if '下摆'in ob.name and ob.type=='MESH':undersuit(ob,k)
 # Sample joints before installing any of the new animation channels.
 horizon=-.0099
 sz=np.eye(3)
 def matrix(o):return np.asarray(o.rotation_euler.to_matrix(),dtype=np.float64)
 for f in range(1,s.frame_end+1):
  s.frame_set(f)
  for k,p in people.items():
   root=p['root'];mask=root.matrix_world.to_scale().length>.049 and abs(root.matrix_world.translation.z)<6.
   thin=bool(p['suits']and p['suits'][0].scale.x>.2)
   p['black'].append(1. if thin else .00001)
   rows=[matrix(p['body'])]
   for j,leg in enumerate(p['legs']):
    a=matrix(leg);b=matrix(p['shins'][j]);rows.extend([a,a@b])
    shoe,sole=p['shoe'][j]
    delta=np.zeros(3,dtype='f')
    if mask:
     m=np.asarray(shoe.matrix_world,dtype=float);A=shoe.parent.matrix_world
     normal=m[2,2]/max(.01,float(np.linalg.norm(m[:3,2])))
     gap=np.min(sole@m[2,:3])+m[2,3]-horizon
     # Retain lifted toes on the swing phase. Only seat the foot when it can reach the ground.
     gain=down(clip((normal-.67)/.231))*down(clip((.118-abs(gap))/.057))
     if gain>.0001:
      dz=(-.0017-gap)*gain
      delta=np.asarray(A.inverted_safe().to_3x3()@Vector((0.,0.,dz)))
      p['log'][j].append((f,round(gap,5),round(gap+dz,5),round(gain,3)))
    p['wear'][j].append(delta)
   t=f/24;freq=1.4+.16*sin(k)
   ang=math.atan2(rows[1][1,2],rows[1][2,2]);v=abs(ang)
   baseair=.62 if pl in ('snow','road','turn','journey','raid','shut','pine')else .31
   vec=np.concatenate([(q-sz).ravel() for q in rows]+[np.array([baseair*(sin(t*freq+.91*k)+.26*sin(t*3.25+k)),baseair*(.58*sin(t*2.4+k*.36)+.37*cos(1.58*t+k)),baseair*sin(2.611*t+1.81*k),min(1.,v)*.428])])
   p['pose'].append(vec)
  if f%400==0:print('剪裁',pl,f,flush=True)
 report={}
 s.frame_set(1)
 for k,p in people.items():
  for j,(shoe,sole)in enumerate(p['shoe']):
   assert np.linalg.norm(np.array(shoe.delta_location))<.0001
   writechannel(shoe,'delta_location',p['wear'][j])
  o=drape(k,p['root'],p['pose'])
  if p['suits']:
   toggle=np.array(p['black'])
   writechannel(o,'scale',np.repeat(np.maximum(.00001,(1.-toggle)[:,None]),3,axis=1))
   drape(k,p['root'],p['pose'],toggle)
  report[k]={'basis':o['basis_count'],'fit':o['residual'],'Soles':p['log']}
  print('衣褶',pl,k,o['basis_count'],o['residual'],*[len(a)for a in p['log']],flush=True)
 s.frame_set(1);bpy.context.view_layer.update()
 return report
def exterior():
 return []
def make(p,mode):
 global s,pl
 pl=p
 root=base/'sets'/pl
 a=root/'cinema'
 m=read(a/'scene_binding.json');sig=read(a/'batch.json')
 source=a/m['file']
 assert m['digest']==sha(source)and all(sha(base/k)==v for k,v in sig['hashes'].items())
 meta=read(root/'scene.json')
 assert m['binding']['model']==meta['model']==sig['model']
 assert sig['sequence']==m['binding']['sequence']==meta['sequence']
 dest=root/'tailor';save=dest/'cinema';save.mkdir(exist_ok=True,parents=True)
 target=save/(pl+'_风雪行装.blend')
 if mode=='master' and target.exists():raise FileExistsError(target)
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
 s=bpy.context.scene;s.frame_set(1)
 dress=fittings()
 extras=exterior()
 script=sha(Path(__file__));meshcount=sum(o.type=='MESH'for o in s.objects)
 s['wardrobe']='外景行装 | 左右腿、膝、腰分驱的袍摆与绑带靴。形态键可编辑。'
 s['wardrobe_original']=m['digest'];s['wardrobe_resolver']=script
 s.frame_set(1)
 if mode=='master':
  bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
  note=meta|dict(base_look=m['digest'],anchors=meta['anchors']+extras)
  write(dest/'scene.json',note)
  write(dest/'assembly.json',dict(input=m['digest'],actors=dress,add=extras,code=script))
  binding=m['binding']|dict(source_script=script,look=m['digest'],assembly=sha(dest/'assembly.json'))
  signal=sig|dict(hashes=sig['hashes']|{Path(__file__).name:script})
  write(save/'batch.json',signal)
  write(save/'scene_binding.json',dict(file=target.name,digest=sha(target),binding=binding,meshes=meshcount))
  print('裁制',pl,meshcount,sha(target),flush=True);return
 dev=bpy.context.preferences.addons['cycles'].preferences
 dev.compute_device_type='OPTIX';dev.get_devices()
 for d in dev.devices:d.use=d.type=='OPTIX'
 r=s.render
 r.resolution_x=int(os.environ.get('PX','1248'));r.resolution_y=r.resolution_x*9//16;r.resolution_percentage=100
 s.cycles.samples=int(os.environ.get('SPP','6'))
 assert r.engine=='CYCLES'and s.cycles.device=='GPU'
 r.use_persistent_data=True
 r.use_overwrite=True
 trial=dest/mode;trial.mkdir(exist_ok=True)
 write(trial/'assembly.json',dict(input=m['digest'],actors=dress,add=extras,code=script))
 batch_mesh(s)
 wanted=os.environ.get('FRAMES','1').split()
 for word in wanted:
  if word[0].isdigit():f=int(word)
  else:
   cp=next((q for q in meta['cuts']if q['sid']==word),None)
   if cp is None:continue
   f=(cp['start']+cp['end'])//2
  s.frame_set(f);r.filepath=str(trial/('%04d.jpg'%f))
  bpy.ops.render.render(write_still=True)
  print('台口',pl,word,f,flush=True)
task,*places=sys.argv[sys.argv.index('--')+1:]
for place in places:make(place,task)
