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
  ry=.132+.045*down(clip(d/.212))+.023*x+wide*.026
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

def surface(o,m):
 o.data.materials.clear();o.data.materials.append(m)
def mot(f,o,k,value):
 setattr(o,k,value);o.keyframe_insert(k,frame=f,group='场内表演')
def gate(o,a,b):
 v=tuple(o.delta_scale)
 assert o.animation_data is None or all(abs(x-1)<1e-6 for x in v)
 for f,q in ((a-1,1e-5),(a,1),(b,1),(b+1,1e-5)):mot(f,o,'delta_scale',(q,)*3)
def removeview(o,a,b):
 v=tuple(o.delta_scale);assert min(v)>.1
 for f,q in ((a-1,1),(a,1e-5),(b,1e-5),(b+1,1)):mot(f,o,'delta_scale',tuple(q*x for x in v))
def wire(n,host,pts,material,d,weights=None,res=4):
 cv=bpy.data.curves.new(n,'CURVE')
 cv.dimensions='3D';cv.resolution_u=res;cv.bevel_depth=d;cv.bevel_resolution=2;cv.use_fill_caps=True
 c=cv.splines.new('BEZIER');c.bezier_points.add(len(pts)-1)
 for i,(q,p)in enumerate(zip(c.bezier_points,pts)):
  q.co=p;q.radius=weights[i]if weights else 1.;q.handle_right_type='AUTO';q.handle_left_type='AUTO'
 cv.materials.append(material)
 return add(n,cv,host)
def shellmesh(n,sections,tailored,mats,seg=32,both=True):
 pts=[];faces=[];idx=[];sharp=[]
 for i,row in enumerate(sections):
  for j in range(seg):
   p=tailored(i,math.tau*j/seg,*row[1:]);pts.append(p)
   if i:
    a=i*seg+j;b=i*seg+(j+1)%seg
    faces.append((a-seg,b-seg,b,a));idx.append(row[0])
 if both:
  sharp=[len(faces),len(faces)+1];faces.extend((tuple(reversed(range(seg))),tuple(range(len(pts)-seg,len(pts)))))
  idx.extend([sections[0][0],sections[-1][0]])
 return geometry(n,pts,faces,idx,mats,sharp)
def bulb(n,parent,mat,pos,r,seg=14):
 def shape(i,a,h,k):return (r[0]*k*cos(a),r[1]*k*sin(a),r[2]*h)
 sections=[(0,sin(a*pi/12),max(.0003,cos(a*pi/12)))for a in range(-6,7)]
 return add(n,shellmesh(n,sections,shape,[mat],seg),parent,pos)
def fingers():
 # Seal open-ended splines in the older grasp rig, including thumb pads shown in macro.
 for o in list(s.objects):
  if o.type!='CURVE' or not o.data.bevel_depth:continue
  n=o.name.split('.')[0]
  if n not in ('拇指','屈指','指','手指','腕','指腹','关节','指节','甲片指','细指','布巾','肘','鬓边','髻纹'):continue
  cu=o.data
  if cu.use_fill_caps:continue
  cu.use_fill_caps=True
  if n in ('拇指','屈指','指','手指','细指'):
   for spline in cu.splines:
    for pt in [spline.bezier_points[0],spline.bezier_points[-1]]:
     r=pt.radius*cu.bevel_depth
     bulb('指端肉垫',o,cu.materials[0],tuple(pt.co),(.99*r,)*3)
def flipbook(s,objs):
 for o in objs:
  if not o.animation_data or not o.animation_data.action:continue
  ad=o.animation_data;cb=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
  for fc in cb.fcurves:
   for q in fc.keyframe_points:
    if 419<=q.co.x<=497:q.interpolation='LINEAR'
def limb(k,j):
 root=s.objects['演员%02d'%k]
 body=sub(root,'躯干');shoulder=sorted([o for o in body.children if o.type=='EMPTY'and o.name.startswith('肩')],key=lambda o:-o.location.x)[j]
 elbow=sub(shoulder,'肘');hand=sub(elbow,'掌根')
 return body,shoulder,elbow,hand
def motionarm(p,j,wrist,fr):
 b,a,e,w=p
 d=b.matrix_world.inverted_safe()@wrist-a.location
 ls=min(.6047,max(.06,d.length));z=Vector((0,0,-1))
 axis=d.normalized();h=Vector(((1-2*j)*.69,.297,-1))
 side=(h-axis*h.dot(axis)).normalized()
 x=(.305**2-.30**2+ls*ls)/(2*ls)
 r=axis*x+side*sqrt(max(0,.305**2-x*x))
 rot=z.rotation_difference(r)
 end=z.rotation_difference(axis*ls-r)
 for o,q in [(a,rot),(e,rot.inverted()@end)]:
  assert o.rotation_mode=='XYZ'
  mot(fr,o,'rotation_euler',q.to_euler('XYZ',o.rotation_euler))
 return max(0.,d.length-ls)
def coinmesh(n,mat1,mat2,seg=48):
 # Square aperture, relief around both rims and separate edge faces.
 vs=[];fs=[];cc=[];sharp=[]
 profile=[('sq',.0033,-.00167),('sq',.00413,-.00167),('sq',.00426,-.00131),('o',.01227,-.00131),('o',.01251,-.0017),('o',.01375,-.0017),('o',.01412,-.00142),('o',.01412,.00142),('o',.01375,.0017),('o',.01251,.0017),('o',.01227,.00131),('sq',.00426,.00131),('sq',.00413,.00167),('sq',.0033,.00167)]
 for i,(kind,r,z) in enumerate(profile):
  for j in range(seg):
   x=math.cos(j*math.tau/seg);y=math.sin(j*math.tau/seg)
   s=r if kind=='o'else r/max(abs(x),abs(y))
   vs.append((s*x,s*y,z))
   a=i*seg+j;b=((i+1)%len(profile))*seg+j;c=(i*seg+(j+1)%seg);d=((i+1)%len(profile))*seg+(j+1)%seg
   fs.append((a,c,d,b));cc.append(1 if i in (0,4,5,7,8,12)else 0)
   if i not in (5,6,7):sharp.append(len(fs)-1)
 return geometry(n,vs,fs,cc,[mat1,mat2],sharp)

def alms():
 # L29–31. A tray of loose coins, then the invitation. One falling coin and a metal tick as the coins settle.
 import random
 rng=random.Random(131)
 a=420;b=496
 s.frame_set(a)
 r=limb(1,0);l=limb(2,0)
 # Keep the hands coming from the correct sleeves. The other two hands rest out of the close-up.
 for p in (r,l):
  for o in list(p[-1].children):
   if o.name.startswith(('指掌','握持位','鼓槌','掌腕')):removeview(o,a,b)
 for n in ['赏钱','钱袋']:removeview(s.objects[n],a,b)
 for q in limb(1,1)[-1].children:
  if q.name.startswith('梨花板'):removeview(q,a,b)
 carrier=add('张十五 · 木盘与手');gate(carrier,a,b)
 cash=add('郭啸天 · 手与钱');gate(cash,a,b)
 cup=fabric('6C452A','leather');rim=fabric('9B6A39','leather')
 def plane(i,a,z,r):return r*cos(a),r*sin(a),z
 disk=add('木盘 · 乌木镶口',shellmesh('木盘',[(0,-.016,.082),(0,-.013,.094),(0,-.009,.095),(0,-.007,.118),(0,.001,.149),(0,.006,.156),(1,.02,.169),(0,.03,.174),(1,.032,.175),(1,.035,.175),(0,.036,.171),(0,.033,.168),(0,.021,.159),(1,.014,.151),(0,.009,.142),(0,.006,.124),(0,.004,.106)],plane,[cup,rim],80),carrier)
 br=fabric('996839','gold');hi=fabric('CE9554','gold');gr=fabric('796044','gold')
 coins=[coinmesh('薄钱',br,hi),coinmesh('旧钱',gr,br)]
 occupied=[(.079,.013),(.029,.062),(-.033,-.048),(-.017,-.036),(-.002,-.024)]
 for i in range(29):
  for _ in range(1600):
   ring=rng.uniform(-pi,pi);d=sqrt(rng.random())*.117
   x=d*cos(ring);y=d*sin(ring)
   if all((x-X)**2+(y-Y)**2>.0291**2 for X,Y in occupied):break
  else:raise ValueError(i)
  occupied.append((x,y));h=max(0.,d-.097)
  v=add('盘中散钱',coins[(i//2)%2],carrier,(x,y,.00575+h*.169))
  v.rotation_euler=(sin(ring)*h*9,-cos(ring)*h*9,rng.random()*6.)
 for j in (0,1):
  for i in range(16+j*2):
   v=add('摞钱',coins[(i+j)%2],carrier,(.079-.05*j+.001*cos(i),.013+j*.049+.002*sin(i),.00577+.0034*i))
   v.rotation_euler.z=rng.uniform(-.41,.695)
 gold=add('赏钱 · 落',coins[0],carrier)
 # From the sleeve to the thumb, all coordinates refer to the moving hand.
 palm=fabric('A36649','leather');skin=fabric('BC8060','leather')
 nail=fabric('D49A7B','thread')
 for m in (palm,skin,nail):
  q=m.node_tree.nodes.get('Principled BSDF')
  q.inputs['Subsurface Weight'].default_value=.086;q.inputs['Subsurface Scale'].default_value=.0041
 def finger(n,host,points,r,ws,mat):
  e=wire(n,host,points,mat,r,ws,5)
  bulb(n+'·指腹',host,mat,points[-1],(r*ws[-1],)*3,16)
  return e
 bulb('张 · 托盘掌',carrier,palm,(.153,-.0045,-.021),(.062,.043,.022),22)
 finger('张 · 右腕',carrier,[(.252,.03,-.035),(.207,.012,-.024),(.168,.001,-.021)],.03,[1.11,1.21,1],palm)
 finger('张 · 拇指',carrier,[(.199,-.019,-.015),(.179,-.041,.012),(.169,-.054,.038),(.146,-.076,.045)],.0135,[1.61,1.31,1.1,.89],palm)
 bulb('张 · 拇甲',carrier,nail,(.148,-.074,.0558),(.009,.0066,.0014),16).rotation_euler.z=.646
 for j in range(4):
  y=(j-1.5)*.019;l0=(.073,.086,.081,.066)[j]
  finger('张 · 托盘手指',carrier,[(.132,y,-.019),(.122-.341*l0,y*1.02,-.024),(.109-.719*l0,y*1.16,-.029),(.104-l0,y*1.24,-.025)],.0104,[1.19,1.05,.931,.816],palm)
 # Two contact pads have their own opening keys as the coin leaves the fingers.
 bulb('郭 · 手背',cash,skin,(-.105,-.012,.054),(.059,.038,.028),24).rotation_euler.y=.31
 finger('郭 · 腕',cash,[(-.189,-.038,.081),(-.142,-.022,.062),(-.091,-.019,.051)],.03,[1.12,1.19,1.05],skin)
 cuff=fabric('493B2B','leather');trim=fabric('856A45','thread')
 band=shellmesh('郭 · 腕带',[(0,-.034,.036),(0,-.03,.038),(1,-.026,.039),(0,-.023,.039),(0,-.002,.037),(1,.001,.0375),(0,.005,.0375),(0,.015,.036),(1,.017,.036),(0,.021,.035)],plane,[cuff,trim])
 band=add('旧皮护腕',band,cash,(-.164,-.029,.072));band.rotation_euler=Vector((.047,.016,-.017)).to_track_quat('Z','Y').to_euler()
 thumb=add('郭 · 拇指关节',None,cash,(-.105,-.03,.043))
 claw=add('郭 · 末指关节',None,cash,(-.066,.014,.034))
 finger('郭 · 拇指',thumb,[(.002,0,0),(.033,-.009,-.014),(.066,-.001,-.027),(.086,.018,-.036),(.1,.018,-.037)],.012,[1.61,1.44,1.174,.991,.88],skin)
 nail1=bulb('郭 · 拇甲',thumb,nail,(.093,.007,-.035),(.009,.0017,.0066),18);nail1.rotation_euler.y=.08
 finger('郭 · 捏钱',claw,[(0,0,0),(.021,.008,-.002),(.048,.009,-.009),(.069,.002,-.018),(.071,-.003,-.032)],.0113,[1.17,1.11,.979,.89,.843],skin)
 bulb('郭 · 食指甲',claw,nail,(.0796,-.002,-.028),(.0018,.0058,.0073),16).rotation_euler.y=-.16
 for j in range(3):
  y=.009+.013*j;basep=-.061-.0061*j
  finger('郭 · 扣指',cash,[(-.086,y-.012,.05), (basep,y,.044), (basep+.023,y+.004,.02),(basep+.012,y-.002,-.004),(basep-.012,y-.007,.003)],.01038-.00061*j,[1.32,1.02,1.098,.94,.81],skin)
 c=s.camera;assert c.rotation_mode=='XYZ'
 others=[limb(1,1),limb(2,1)]
 old=[c,c.data]+[q for rig in [r,l]+others for q in rig[1:3]]
 # Both cut boundaries carry actual keys, including the independent optical focus.
 for f in [a-1,b+1]:
  s.frame_set(f)
  for ob in old:
   if ob==c.data:
    ob.keyframe_insert('lens',frame=f);ob.dof.keyframe_insert('focus_distance',frame=f)
   else:
    ob.keyframe_insert('rotation_euler',frame=f)
    if ob==c:ob.keyframe_insert('location',frame=f)
 maxgap=0.;visible=[]
 def blend(t,t0,t1):return down(clip((t-t0)/(t1-t0)))
 for f in range(a,b+1):
  s.frame_set(f)
  approach=blend(f,421,446);leave=blend(f,452,476);draw=blend(f,463,496)
  # Plate is supported through the release. The travelling coin rolls and settles on the second tick.
  cx=-.091-.048*blend(f,420,442)+.098*draw
  v=Vector((cx,-.182-.019*approach+.044*draw+.003*sin(.261*f),1.081-.028*approach+.0026*cos(f*.22)-.021*draw))
  mot(f,carrier,'location',v)
  pin=Vector((-.033-.117*(1-approach)-.182*leave,-.024-.031*(1-approach)-.031*leave,.072+.091*(1-approach)+.079*leave))
  mot(f,cash,'location',pin+v)
  opening=blend(f,446,449)*(1-.5*blend(f,461,475))
  mot(f,thumb,'rotation_euler',(0,.18*opening,-.21*opening));mot(f,claw,'rotation_euler',(0,-.184*opening,.28*opening))
  t=float(f-447);settle=blend(t,3,18)
  if t<=0:loc=pin;angle=pi*.5
  else:
   z=.072-4.905*(min(t,3)/24)**2 if t<3 else .0058+.011*max(0,sin((t-3)*.981))*math.exp(-.22*(t-3))+.004*(1.-settle)
   loc=Vector((-.033+.032*(min(3,t)/3)-.032*settle,-.024-.024*settle,z))
   angle=1.57-.392*min(3,t)
   if t>=3:angle=.49*cos((t-3)*1.72)*(1.-settle)
  mot(f,gold,'location',loc);mot(f,gold,'rotation_euler',(angle,.04*settle,-.33*settle))
  # Upper arms solve towards the hand. Neither the plate nor the coin floats on a camera layer.
  maxgap=max(maxgap,motionarm(r,0,v+Vector((.245,.023,-.034)),f),motionarm(l,0,v+pin+Vector((-.179,-.03,.076)),f))
  for ar,el,pitch in [(others[0][1],others[0][2],-.283),(others[1][1],others[1][2],-.44)]:
   mot(f,ar,'rotation_euler',(pitch,.187,.03));mot(f,el,'rotation_euler',(-.611,0.,0.))
  target=v+Vector((-.021-.045*(1-approach),-.021,.063+.024*(1-approach)))
  loc=Vector((-.265+.121*approach,-.903-.068*draw,1.589+.098*approach))
  mot(f,c,'location',loc);mot(f,c,'rotation_euler',(target-loc).to_track_quat('-Z','Y').to_euler('XYZ'))
  mot(f,c.data,'lens',53.+7.5*approach-5.8*draw)
  mot(f,c.data.dof,'focus_distance',(target-loc).length-.003)
  visible.append(min((pin-loc+v).length,(v-loc).length))
 flipbook(s,old+[carrier,cash,claw,thumb,gold])
 s.frame_set(1)
 carrier['章回']='第一回 第29、31行 村民散场，赏钱入木盘'
 carrier['contactSoundFrames']='450,465'
 carrier['armOverreach']=maxgap
 print('铜钱与木盘',maxgap,flush=True)

from mathutils import Quaternion,Euler
def sc(t,a=0.,b=1.):
 return down(clip((t-a)/(b-a)))
def anim(q):
 if not q.animation_data or not q.animation_data.action:return []
 d=q.animation_data
 return d.action.layers[0].strips[0].channelbag(d.action_slot).fcurves
def outtake(o,*names):
 # Only used on geometry that has been replaced. Remove from every material pass, including printable meshes.
 for x in list(o.children):
  if x.name.split('.')[0] in names:
   assert not x.children
   bpy.data.objects.remove(x,do_unlink=True)
def human(k):return s.objects['演员%02d'%k]
def prop(n,i):return s.objects[n+('.%03d'%i if i else '')]
def shoechain(k,j):
 thigh=sorted([o for o in human(k).children if o.name.startswith('膝上')],key=lambda o:-o.location.x)[j]
 calf=sub(thigh,'胫')
 return thigh,calf,sub(calf,'鞋')
def turn(f,q,attr,new,w=1.):
 if w<.000001:return
 old=getattr(q,attr);new=Vector(new)
 mot(f,q,attr,new if w>.999999 else Vector(old).lerp(new,w))
def yaw(q):return Quaternion((0.,0.,1.),q)
def rotate(f,o,target,w=1.):
 if w<.000001:return
 prev=o.rotation_euler.copy()
 if w<.99999:target=prev.to_quaternion().slerp(target,w)
 assert o.rotation_mode=='XYZ'
 mot(f,o,'rotation_euler',target.to_euler('XYZ',prev))
def cubic(o,j,center,angle,sizes,material):
 t=np.array([(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)],float)
 faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(3,7,6,2),(0,2,6,4),(1,5,7,3)]
 m=geometry(o,t*(np.asarray(sizes)*.5),faces,[0]*6,[material],list(range(6)))
 ob=add(o,m,j,center);ob.rotation_euler=angle
 return ob
def brace(k,j,fr,heel,hint,turnangle,w=1.,bend=0.):
 if w<.00001:return
 th,sh,shoe=shoechain(k,j)
 v=Vector(heel)-th.location;d=min(max(.045,v.length),.81496)
 a=v.normalized();u=(d*d+.43**2-.385**2)/(2*d)
 h=Vector(hint);z=Vector((0,0,-1))
 mid=a*u+(h-a*h.dot(a)).normalized()*sqrt(max(0.,.43**2-u*u))
 hip=z.rotation_difference(mid)
 shin=z.rotation_difference(d*a-mid)
 ankle=shin.inverted()@yaw(turnangle)@Quaternion((1,0,0),bend)
 for o,q in ((th,hip),(sh,hip.inverted()@shin),(shoe,ankle)):rotate(fr,o,q,w)
 turn(fr,shoe,'location',Vector((0,0,-.385))+ankle@Vector((0.,-.059,0)),w)
def holdends(O,a,b):
 # Capture shoulders on either side of a cut, including channels which were constant on the source.
 records=[]
 for f in [a-1,b+1]:
  if f<1 or f>s.frame_end:continue
  s.frame_set(f)
  for o,attr in O:
   v=getattr(o,attr)
   records.append((f,o,attr,v.copy() if hasattr(v,'copy') else v))
 for values in records:mot(*values)
def cc(sid):
 a=next(c for c in read(base/'sets'/pl/'scene.json')['cuts'] if c['sid']==sid)
 return a['start'],a['end']
def grip(fr,k,j,wrist,along,normal=None):
 b,arm,e,h=limb(k,j)
 d=b.matrix_world.inverted_safe()@Vector(wrist)-arm.location
 ls=max(.06,min(.6049,d.length))
 axis=d.normalized();down=Vector((0,0,-1))
 h0=Vector(((1-2*j)*.66,.5,-.89))
 side=(h0-axis*h0.dot(axis)).normalized()
 x=(ls**2+.305**2-.30**2)/(2*ls)
 mid=axis*x+side*sqrt(max(0,.305**2-x*x))
 Q=down.rotation_difference(mid);U=down.rotation_difference(axis*ls-mid)
 rotate(fr,arm,Q);rotate(fr,e,Q.inverted()@U)
 palm=down.rotation_difference(Vector(along))
 if normal is not None:palm=palm@yaw(normal)
 rotate(fr,h,U.inverted()@b.matrix_world.to_quaternion().inverted()@palm)
 return max(0.,d.length-ls)
def limbsOf(k,legs=True,torso=True,arms=True):
 r=human(k);o=[(r,'location'),(r,'rotation_euler')]
 if torso:o.append((sub(r,'躯干'),'rotation_euler'))
 for j in (0,1):
  if arms:o.extend((q,'rotation_euler')for q in limb(k,j)[1:])
  if legs:
   L=shoechain(k,j);o.extend((q,'rotation_euler')for q in L);o.append((L[2],'location'))
 return o
def lenscut(f,eye,at,mm):
 cam=s.camera
 turn(f,cam,'location',eye)
 rot=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y')
 rotate(f,cam,rot)
 mot(f,cam.data,'lens',mm)
 if cam.data.dof.use_dof:
  cam.data.dof.focus_distance=(Vector(at)-Vector(eye)).length
  cam.data.dof.keyframe_insert('focus_distance',frame=f)
def footing(plants):
 # A low bend with both shoes planted; hips, knee and shin are solved from reach.
 for k,f,left,right in plants:
  r=human(k)
  for j,heel in enumerate([left,right]):
   side=1-2*j
   brace(k,j,f,(heel[0],heel[1],-.81-r.location.z/r.scale.x),(.36*side,-1.,-.14),.174*side)
def saddle(k,h,f,w,pillion=False):
 if w<.00001:return
 r=human(k)
 for j in (0,1):
  p=1-2*j
  z=.897 if not pillion else .894
  ax=Vector((.437*p,.412 if pillion else -.196,z))
  # Align with saddle axes, including the very first frame of a fall.
  goal=r.rotation_euler.to_quaternion().inverted()@(h.location-r.location+h.rotation_euler.to_quaternion()@ax)/r.scale.x
  brace(k,j,f,goal,(.711*p,-1,.19),.116*p,w)
def horsegear(h):
 iron=fabric('896547','gold')
 hide=fabric('5f3d28','leather')
 for p in [-1,1]:
  wire('马镫',h,[(p*.419,-.292,1.016),(p*.511,-.292,.951),(p*.531,-.292,.844),(p*.432,-.292,.809),(p*.326,-.292,.837),(p*.327,-.292,.936),(p*.419,-.292,1.016)],iron,.012)
  wire('鞍下吊带',h,[(p*.312,-.201,1.402),(p*.387,-.241,1.294),(p*.419,-.292,1.016)],hide,.016)
  wire('脚踏',h,[(p*.331,-.29,.811),(p*.422,-.288,.806),(p*.521,-.293,.823)],iron,.013)
  for point in [.956,.988]:bulb('铜镫钉',h,iron,(p*.419,-.292,point),(.021,.017,.013))
 legs=[]
 for a in h.children:
  if not a.name.startswith('马肩'):continue
  b=sub(a,'马膝');toe=sub(b,'马蹄')
  mark=Vector((0.,-.094,-.567))
  assert toe.type=='MESH'and toe.location.length<.0001
  toe.data=toe.data.copy()
  for v in toe.data.vertices:v.co-=mark
  toe.location=mark
  legs.append((a.location.x>0,a.location.y>0,a,b,toe))
 assert len(legs)==4
 return legs
def hoofstep(f,legs,d,z,weight,phase=0,run=False):
 stride=2.386 if run else 1.046
 cycle=d/stride+phase
 stance=.287 if run else .571
 lift=.243 if run else .112
 for right,back,a,b,toe in legs:
  shift=(.49 if back else 0.)+(.113 if right else 0.)
  if not run:shift=(.268 if back else 0.)+(.5 if right else 0.)
  u=(cycle+shift)%1.;r=clip((u-stance)/(1.-stance))
  dy=weight*stride*(u-.5*stance-sc(r))
  y=(-.025 if back else -.067)+dy
  up=weight*lift*(sin(pi*r)**2)
  d1=1.125+z-up-.001
  m1=math.hypot(b.location.y,.548);m2=math.hypot(.094,.567)
  length=min(math.hypot(y,d1),m1+m2-.0005)
  alpha=(length*length+m1*m1-m2*m2)/(2*m1*length)
  phi=atan2(y,d1)+(1 if back else -1)*math.acos(max(-1.,min(1.,alpha)))
  b1=phi-atan2(b.location.y,.548)
  b2=atan2(y-sin(phi)*m1,d1-cos(phi)*m1)+atan2(.094,.567)
  mot(f,a,'rotation_euler',(b1,0.,0.))
  mot(f,b,'rotation_euler',(b2-b1,0.,0.))
  mot(f,toe,'rotation_euler',(-b2+up*.94*cos(r*pi),0.,0.))

def gloss(o,k):
 col={2:'bb8366',3:'ce9272',5:'d7a187',6:'e6b492',7:'b47658',8:'dba07d',9:'bd846a'}.get(k,'bd846a')
 skin=fabric(col,'leather');nail=fabric('e2b198','thread')
 def ell(n,c,r,rotation=(0,0,0),isNail=False):
  ob=bulb(n+str(k),o,nail if isNail else skin,c,r,12);ob.rotation_euler=rotation
  return ob
 def draw(n,pts,d,wr):
  ob=wire(n,o,pts,skin,d,wr)
  ell(n+'掌指',pts[0],(d*wr[0],)*3);ell(n+'末端',pts[-1],(d*wr[-1],)*3)
  return ob
 return ell,draw
def wrap(o,k,j,r,spare=False):
 ell,draw=gloss(o,k);a=1-2*j
 # Local +Y faces the wrist and forearm. The four pads lie on the opposite side of the shaft.
 ell('手背',(a*.018,r+.023,.001),(.030,.035,.047),(0,.026,-a*.41))
 draw('腕侧',[(a*.002,r+.065,.008),(a*.012,r+.047,.005),(a*.027,r+.023,.0)],.024,[1.23,1.38,1.08])
 for i in range(4):
  radius=.0108-.00054*i;z=.029-i*.0192;x=r+.009
  p=[(a*(x-.002),r+.032,z),(a*(x+.004),r*.68,z-.001),(a*x,-r*.54,z-.0025),(a*r*.21,-r-.009,z-.0038),(-a*min(.020,r*.8),-r-.003,z-.0044),(-a*(r+.004),-r*.56,z-.0032)]
  draw('环握',p,radius,[1.23,1.15,.98,1,.92,.797]);ell('弯指甲',(-a*(r+.008),-.684*r,z-.0025),(.0026,.006,.0058),(0,0,-a*.39),True)
 draw('扣指',[(-a*.006,r+.038,.015),(-a*(r+.003),r+.012,.037),(-a*(r+.011),.004,.041),(-a*r*.84,-r*.98,.032),(-a*.006,-r-.021,.012)],.012,[1.52,1.29,1.16,.939,.849])
 ell('拇甲',(-a*.009,-r-.031,.017),(.0077,.0017,.0075),(0,.14,0),True)
def reach_hand(o,k,pose):
 # +X is the direction of fingers. Both points of the forearm join at x=0.
 ell,draw=gloss(o,k);is_woman=(k==6)
 if pose=='pulse':
  # index and middle finger pads touch the inner side of the wrist at the radial artery
  ell('把脉掌',( .052,.002,.018),(.060,.049,.024),(0,-.078,.062))
  draw('手腕',[(-.034,.009,-.012),(-.002,0,0),(.043,.003,.016)],.029,[1.12,1.21,1.14])
  for i in range(4):
   y=(i-1.5)*.021
   if i<2:
    p=[(.074,y,.023),(.109,y,.021),(.142,y,.014),(.16-.003*i,y,-.007),(.163-.005*i,y,-.035)]
   else:
    p=[(.071,y,.015),(.101,y,.016),(.116,y,-.003),(.103,y,-.017),(.087,y,-.024)]
   d=.0104-.00051*i;draw('搭脉',p,d,[1.16,1.116,1,.89,.89])
   if i<2:ell('甲',(.172-.005*i,y,-.028),(.00148,.0064,.0071),(0,.04,0),True)
  draw('拇指',[(.012,-.027,-.002),(.052,-.052,-.004),(.082,-.068,.002),(.106,-.074,-.015)],.012,[1.51,1.29,1.07,.884])
 elif pose=='take':
  ell('手掌',(.054,0,-.007),(.06,.048,.023),(0,-.04,0))
  draw('伸臂',[(-.022,.004,.014),(.014,.001,-.001),(.048,0,-.008)],.027,[1.26,1.29,1.13])
  for i in range(4):
   y=(i-1.5)*.0196
   x=[.163,.17,.16,.146][i]
   p=[(.073,y,-.009),(.113,y,-.008),(x-.006,y,.011),(x,y,.044),(x-.014,y,.063),(x-.03,y,.069)]
   d=.0097-.00046*i;draw('合手',p,d,[1.29,1.065,1,1,.948,.91]);ell('甲',(x-.023,y,.077),(.007,.005,.0014),(0,.29,0),True)
  draw('拇指',[(.022,.032,.002),(.041,.048,.024),(.074,.045,.057),(.106,.023,.063)],.014,[1.65,1.22,.951,.846])
 else:
  ell('掌内',(.052,0,.0),(.055,.039,.019),(0,-.016,0))
  draw('细腕',[(-.041,.002,-.001),(-.019,0,.0),(.006,.0,.0),(.036,.002,0)],.0237,[1.16,1.20,1.155,1.14])
  for i in range(4):
   y=(i-1.5)*.0177;x=[.157,.17,.159,.141][i]
   p=[(.071,y,-.001),(.101,y,.0),(x-.025,y*1.08,.007),(x-.011,y*1.106,.016),(x,y*1.102,.025)]
   d=.0091-.00057*i;draw('伸指',p,d,[1.25,1.16,.96,.899,.833]);ell('甲',(x-.002,y*1.102,.016),(.0066,.005,.00141),(0,-.57,0),True)
  draw('纤拇',[(.017,.017,.0),(.038,.036,.005),(.072,.054,.022),(.096,.048,.042)],.0116,[1.62,1.36,1.005,.872])
def palmcase(k,j,kind,a,b,r=.014):
 h=limb(k,j)[3]
 for name in ('握持位','指掌'):
  ob=next((o for o in h.children if o.name.startswith(name)),None)
  if ob is not None:
   kkey='_swap_days'
   spans=list(ob.get(kkey,[]));spans.extend([a,b]);ob[kkey]=spans
   occupied=set(t for m,n in zip(spans[::2],spans[1::2]) for t in range(m,n+1))
   for f in sorted(set(z for m,n in zip(spans[::2],spans[1::2])for z in [m-1,m,n,n+1])):
    mot(f,ob,'delta_scale',(.00001,)*3 if f in occupied else (1.,)*3)
 shell=add('掌法_%s_%02d_%d'%(kind,k,j),None,h)
 if kind=='环握':
  wrap(shell,k,j,r);shell.location=(0,-r-.065,-.008)
 elif kind=='拈纸':
  ell,draw=gloss(shell,k)
  ell('虎口',(.041,.005,.007),(.055,.039,.023),(0,.051,-.06))
  draw('腕口',[(-.022,-.004,.016),(.01,.001,.003),(.066,.0,.003)],.024,[1.37,1.31,1.22])
  for i in range(4):
   y=(i-1.5)*.019;x=[.156,.165,.156,.131][i]
   p=[(.069,y,.001),(.087,y,-.002),(.111,y*.934,-.015),(x-.006,y,-.017),(x,y,-.016)]
   draw('托住折纸',p,.0098-.00036*i,[1.14,1.066,1.,.942,.827])
   ell('短甲',(x-.001,y,-.024),(.0077,.0058,.0013),isNail=True)
  draw('捏住折纸',[(.018,.028,.0),(.053,.041,.04),(.08,.031,.031),(.111,.013,.021),(.128,.006,.014)],.013,[1.57,1.17,.96,.931,.84])
  ell('拇指甲',(.122,.007,.027),(.0089,.0068,.0013),(0,.271,-.223),True)
 else:reach_hand(shell,k,kind)
 gate(shell,a,b)
 return shell
def qarm(k,j,f,wrist,palmRotation,sgn=.79):
 # Solve the arm in the parent space; writing a turn of the provided palm preserves the grip.
 body,arm,el,h=limb(k,j)
 vec=body.matrix_world.inverted_safe()@Vector(wrist)-arm.location
 r=max(.061,min(.60497,vec.length));axis=vec.normalized()
 n=Vector((sgn*(1-2*j),.323,-.897)) if pl!='yard' else Vector(((1-2*j)*.641,-.091,-.846))
 y=(n-axis*n.dot(axis)).normalized()
 x=(r*r+.305**2-.300**2)/(2*r)
 mid=x*axis+sqrt(max(0.,.305**2-x*x))*y
 z=Vector((0,0,-1))
 q=z.rotation_difference(mid);v=z.rotation_difference(r*axis-mid)
 rotate(f,arm,q);rotate(f,el,q.inverted()@v);rotate(f,h,v.inverted()@body.matrix_world.to_quaternion().inverted()@palmRotation)
 # Reconstruct the same endpoint as the keyed bones, respecting the reach limit.
 ctr=body.matrix_world@(arm.location+r*axis)
 return ctr,max(0.,vec.length-r)
def holdpole(k,j,f,at,d,r,away=(0,1,.309),spin=0.):
 z=Vector(d).normalized();hand=limb(k,j)
 v=Vector(away)
 y=(v-z*v.dot(z)).normalized();x=y.cross(z).normalized()
 q=Matrix((x,y,z)).transposed().to_quaternion()@yaw(spin)
 shift=q@Vector((0.,r+.065,.008))*body_scale(k)
 wrist,err=qarm(k,j,f,Vector(at)+shift,q)
 return wrist-shift,err
def body_scale(k):return human(k).scale.x
def palmopen(k,j,f,aim,d,roll,offset=.112):
 x=Vector(d).normalized()
 v=Vector((0,0,1)) if abs(x.z)<.951 else Vector((0.,-1.,0))
 y=v.cross(x).normalized()
 q=Matrix((x,y,x.cross(y))).transposed().to_quaternion()@Quaternion((1,0,0),roll)
 c=Vector(aim)-body_scale(k)*offset*x
 return qarm(k,j,f,c,q)

def armour():
 # The caught pursuers and the later arrest detail answer to different people. Edge tone, cuirass and tassels must read differently.
 if pl!='grove':return
 official=pl=='raid'
 hats={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','')}
 gold=fabric('ae8148','gold');ink=fabric('252730','gold')
 soot=fabric('343946','gold')
 skin=fabric('603b2a','leather');silver=fabric('858381','gold')
 seal=fabric('70614f','gold')
 def dmat(n,color,stuff):
  m=fabric(color,stuff)
  return m
 soldier=('4d4847','5a5448','62574a')if official else ('282a33','30323c','3d414a')
 panels=[fabric(t,'gold')for t in soldier]
 border=gold if official else seal
 steel=[*panels,border,skin if official else ink,soot]
 shared=[]
 for k,head in hats.items():
  if k<9 or k>13:continue
  body=head.parent
  if not any(o.name.startswith('护心镜')for o in body.children):continue
  officer=k==9
  ring=gold if officer else border
  for o in head.children:
   n=o.name.split('.')[0]
   if o.type not in ('MESH','CURVE'):continue
   if n=='盔':surface(o,ink if not official else soot)
   if n in ('盔顶','铜钉'):surface(o,ring)
   if not official and n in ('红缨','盔缨','冠缨','顶缨','飘带','缨毛'):surface(o,fabric('271d20','thread'))
  for o in body.children:
   if o.type not in ('MESH','CURVE'):continue
   n=o.name.split('.')[0]
   if n.startswith('甲片'):surface(o,ink)
   if n=='护心镜':surface(o,soot if not official else seal if not officer else gold)
  if not shared:
   # Riveted iron strips laced in courses. Every edge follows the curved outer shell of the cuirass.
   verts=[];faces=[];ix=[];flat=[]
   def plate(row,slot,mat):
    arc=math.tau/29.;start=arc*(slot-.47+.132*(row%2));bottom=.143+row*.051
    def pos(p,z,t):
     a=start+p*arc
     r=1.027-.062*(row<1)+row*.0078+t
     return .218*r*sin(a),-.165*r*cos(a),bottom+.055*z
    hole=.073
    path=[(.103,0.),(.881,0.),(.964,.13),(.965,.719),(.911,.89),(.765,1.02),(.188,1.02),(.039,.915),(.017,.726),(.017,.127)]
    cap=len(path);prior=0
    for scale,hi,depth,tag in [(1.,0.,-.01,4),(1.,0.,.013,0),(.934,.042,.035,mat)]:
     n=len(verts);verts.extend(pos(.485+(x-.485)*scale,.52+(z-.52)*scale+hi,depth+.026*(1-z))for x,z in path)
     if prior:
      for i in range(cap):
       a=n+i;b=n+(i+1)%cap
       faces.append((a-cap,b-cap,b,a));ix.append(tag)
     prior+=1
    center=len(verts);verts.append(pos(.471,.581,.074))
    for i in range(cap):
     faces.append((n+i,n+(i+1)%cap,center));ix.append(mat)
    # Two lacing holes and a separate rivet. Shared mesh, never loose tracking dots.
    for j in (-1,1):
     a=len(verts)
     px=.47+.227*j
     for h,r in ((.064,.089),(.089,.061)):
      verts.extend(pos(px+r*sin(u*pi/3),.305+r*cos(u*pi/3)*.779,h)for u in range(6))
     for u in range(6):
      l=a+u;r=a+(u+1)%6;faces.append((l,r,r+6,l+6));ix.append(3 if j>0 else 4)
     faces.append(tuple(range(a+6,a+12)));ix.append(3 if j>0 else 4)
   for row in range(5):
    for num in range(29):
     if row>=3 and num in (0,1,28):continue
     plate(row,num,(row*17+num*7+num//3)%3)
   shared.append(geometry('编联铁札',verts,faces,ix,steel,flat))
  add('排札甲',shared[0],body)
  # Each riveted breastplate is centred on the circular mirror carried in the base costume.
  for r,z,q in ((.073,-.181,.0043),(.062,-.185,.0021),(.017,-.191,.0042)):
   wire('镜缘',body,[(r*cos(i*pi/18),z,.353+r*sin(i*pi/18))for i in range(37)],ring if q>.004 else ink,q,None,2)
  for i in range(10):
   a=i*math.tau/10
   bulb('钉',body,ring,(.054*cos(a),-.185,.353+.054*sin(a)),(.0046,.0043,.0046),8)
  bulb('镜心',body,silver if not officer else ring,(0.,-.174,.353),(.0615,.013,.0615),21)
  for i in [0.,.5]:
   wire('盔沿',head,[(.15*cos(u*pi/22),.161*sin(u*pi/22),.125+.018*i+.004*sin(u*pi/22))for u in range(45)],ink if i==0 else ring,.0068 if i==0 else .0029)
  for j in range(8):
   a=j*pi/4
   wire('盔脊',head,[(r*cos(a),r*1.06*sin(a)+dy,z)for r,z,dy in ((.149,.134,0),(.123,.191,.001),(.083,.234,.011),(.038,.268,.018),(.016,.277,.018))],seal if not officer else ring,.00377,[1.,.8,.773,.48,.29])
  for sign in (-1,1):
   wire('胄颊边沿',head,[(.129*sign,-.089,.129),(.136*sign,-.089,.077),(.134*sign,-.085,.005),(.13*sign,-.075,-.041)],ring,.0043)
   wire('胸前护带',body,[(.125*sign,-.043,.497),(.143*sign,-.104,.432),(.142*sign,-.137,.372),(.151*sign,-.136,.342)],skin if official else soot,.0152)
   wire('扣带',body,[(.119*sign,-.047,.496),(.142*sign,-.112,.429),(.142*sign,-.145,.365)],ring,.00313)
   if officer:
    for j in range(4):
     wire('长官胄缨',head,[(sign*.009,.008,.31),(sign*.02,.139,.273),(sign*.046,.212,.154),(sign*.028,.217,.031-.024*j)],fabric(['6d2423','ad472a'][j%2],'thread'),.013,[1.,1.66,1.,.06])
 print('铠带铁札',pl,len(shared),flush=True)

def cameraRig():
 cam=s.camera
 return [(cam,'location'),(cam,'rotation_euler'),(cam.data,'lens')]
def getbroom(a,b):
 from random import Random
 rng=Random(836)
 for o in list(s.objects):
  if o.name.split('.')[0]=='扫帚':
   removeview(o,a,b)
 root=add('雪地苕帚')
 gate(root,a,b)
 wood=fabric('77512e','leather');rush=[fabric(h,'thread')for h in ('b9976c','aa8357','94683b','7b6340','cea86e')]
 wire('木把',root,[(.0,0,.157),(.0,0,.951),(.0,.0,1.302)],wood,.0157)
 bulb('圆头',root,wood,(0,0,1.302),(.0159,.0158,.0158),12)
 for j in range(106):
  u=rng.uniform(-.17,.17);v=rng.uniform(-.041,.041)
  path=[(u,v,rng.uniform(.002,.032)),(u*.814,v*.886,.085),(u*.332,v*.711,.251),(u*.21,v*.767,.302)]
  wire('苕帚穗',root,path,rush[j%5],.00461,[.61,.86,1.26,1.],res=2)
 for j in range(5):
  z=.21+j*.014
  wire('绑线',root,[( (.069-.005*j)*cos(i*pi/12),.038*sin(i*pi/12),z) for i in range(25)],wood,.0068)
 return root
def helpwife():
 lo,h=cc('c11a');a,b=cc('c12');actor=human(6);body=sub(actor,'躯干');yang=human(3)
 broom=getbroom(lo,b);holdends(limbsOf(6)+cameraRig(),lo,b);holdends(limbsOf(3),a,b)
 palmcase(6,1,'环握',lo,a+10,.016);palmcase(6,1,'rest',a+11,b)
 palmcase(6,0,'rest',lo,b)
 for j in (0,1):palmcase(3,j,'rest',a,b)
 heads={int(o['portrait']):o.parent for o in list(s.objects)if o.get('portrait','')}
 holdends([(heads[3],'rotation_euler')],a,b)
 lamp=bpy.data.lights.new('门口 · 风雪反光','AREA');lamp.shape='DISK';lamp.size=2.371;lamp.color=(1.,.757,.539)
 o=add('门口 · 暖光返照',lamp,None,(-4.854,-4.165,2.413))
 o.rotation_euler=Vector((1.811,2.12,-1.2)).to_track_quat('-Z','Y').to_euler()
 for n,z in [(lo-1,0),(lo,31.),(h,31.),(a,86.),(b,86.),(b+1,0)]:
  mot(n,lamp,'energy',z)
 marks=[]
 for f in range(lo,b+1):
  s.frame_set(f)
  t=clip((f-lo)/(h-lo));u=clip((f-a)/(b-a));beat=f-a
  stop=sc(t,.363,.773);lift=sc(u,.029,.57);hook=sc(u,.049,.548)
  land=sc(u,.118,.622);settle=sc(u,.578,.947)
  # A shallow sweep and a stopped hand under the nose. No scale tricks on the falling figure.
  drag=.226*sin(t*pi*2.176)*(1.-stop)
  limp=.081*sin(2*pi*clip((u-.532)/.442))*(1.-settle)
  turn(f,actor,'location',(-3.331+.09*lift,-1.968-.361*t-.116*lift,-.007-.569*land-.081*settle-.035*stop-.344*limp))
  turn(f,actor,'rotation_euler',(0.,0.,.229+.333*stop+.098*land))
  turn(f,body,'rotation_euler',(.201+.271*stop+.181*lift-.417*settle,.06*stop+.089*lift+.117*settle,.124*stop))
  if f>=a:
   for j in range(2):
    side=1-2*j
    goal=(.174*side,-.421-.166*j,-.083-actor.location.z/body_scale(6)-.747)
    brace(6,j,f,goal,(.719*side,-.123,1.),.271*side,sc(u,.11,.469),.204*j)
   turn(f,yang,'location',(-2.391-.405*hook,-1.978-.329*hook,-.007-.438*land+.048*settle))
   turn(f,yang,'rotation_euler',(0,0,-.751+.039*hook))
   turn(f,heads[3],'rotation_euler',(.193+.157*hook,.102*hook,-.104-.163*hook))
   turn(f,sub(yang,'躯干'),'rotation_euler',(.186+.36*hook+.073*settle,.132,-.056*hook))
   for j in (0,1):
    side=1-2*j
    brace(3,j,f,(.201*side,.245*side-.074,-.821-yang.location.z),(.21*side,-1.,0.),side*.168)
  bpy.context.view_layer.update()
  # The straw end remains on the ground. The released upper end arcs about it, bounces and lies still.
  drop=clip((beat-10.)/22.)
  hit=clip((beat-32)/11.)
  spin=1.-(1.-drop**1.73)
  tip=Vector((-3.739+drag-.073*drop,-2.803-.125*t-.083*drop,.002+.028*drop))
  tilt=(.072+.071*stop)*(1.-spin)+1.563*spin-.119*sin(pi*hit)
  axis=Vector((-.554,-.832,0.)).normalized()
  v=Vector((sin(tilt)*axis.x,sin(tilt)*axis.y,cos(tilt)))
  v=(v+Vector((.139-.197*drag,.397-.14*t,0.))*(1.-spin)).normalized()
  if beat<=10:
   angle=1.059-.092*stop-.093*sc(beat,.0,10.)
   center=tip+v*angle
   pt,er=holdpole(6,1,f,center,v,.016,(.651,.743,-.06))
   anchor=pt-v*angle
   if abs(anchor.z-tip.z)>.02:
    length=(pt-tip).length;v=(pt-tip).normalized()
    anchor=pt-v*length
   tip=anchor
  else:
   hand=body.matrix_world@Vector((-.193,-.411,-.039))
   palmopen(6,1,f,hand,(-.136,-.811,-.819),pi,offset=.107)
  turn(f,broom,'location',tip);rotate(f,broom,Vector((0,0,1)).rotation_difference(v))
  chest=body.matrix_world@Vector((.032,-.222,.528))
  reach=body.matrix_world@Vector((.171,-.278,.195))
  palmopen(6,0,f,reach.lerp(chest,stop*(1.-lift)),(-.641,-.479,.683*stop-1.09*lift),.97)
  if f>=a:
   # His right arm braces her shoulder blades, his left catches the outside of the near arm.
   for j in (0,1):
    original=limb(3,j)[1].matrix_world.translation+Vector((-.216,.037,-.416))
    point=body.matrix_world@Vector((-.089,.131,.342)if j==0 else (.274,-.088,.346))
    pos=original.lerp(point,sc(u,.014+.026*j,.34+.072*j))
    wrist,err=palmopen(3,j,f,pos,(-.606,-.647,.164-.404*settle),2.173 if not j else -.387)
    if .425<u<.82:marks.append(err)
  if f<a:
   lenscut(f,(-2.662-.174*t,-4.42-.141*t,1.417+.073*stop),(-3.357,-2.271,1.173+.089*stop),38.+6.5*stop)
  else:
   lenscut(f,(-3.612+.626*u,-5.123+.19*u,1.258+.19*land),(-3.052,-2.304,1.214-.619*land+.046*settle),40.+3.*settle)
 print('扶接手腕余量',max(marks+[0.]),flush=True)
 s.frame_set(1)

def opticslight(label,loc,vec,temp,size,times):
 lamp=bpy.data.lights.new(label,'AREA');lamp.shape='DISK';lamp.size=size;lamp.color=temp
 o=add(label,lamp,None,loc);o.rotation_euler=(Vector(vec)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 for f,v in times:mot(f,lamp,'energy',v)
 return o
def latch():
 # A rubbed line in the dust on the bronze, tarnished fastenings and a colder edge on the flake shadow.
 rear=[]
 def fixed(ob):rear.append(ob.name);return ob
 lock=s.objects['铜锁'];bronze=fabric('815132','gold')
 tarnish=fabric('41645b','gold');penny=fabric('be8853','gold');leather=fabric('5a3523','leather')
 grey=fabric('a29477');peat=fabric('615543')
 for j in range(2):
  block=prop('门插',j);surface(block,leather)
  bevel=block.modifiers.new('磨边','BEVEL');bevel.width=.005;bevel.segments=3
  eye=prop('锁环',j);surface(eye,bronze)
  for side in (-1,1):
   for level in (-1,1):
    fixed(bulb('闩扣',block,bronze,(side*.103,-.0215,.026*level),(.008,.005,.008),9))
  for side in (-1,1):
   fixed(wire('锈边',block,[(-.128,-.022,.034*side),(0.,-.022,.039*side),(.128,-.022,.036*side)],tarnish,.0019))
  fixed(wire('闩环',block,[(.027*cos(a*pi/12),-.023,.027*sin(a*pi/12))for a in range(25)],penny,.0027))
 for side in (-1,1):
  for j in range(2):
   fixed(wire('双勾云端',lock,[(x*side,-.03361,z*(1-2*j))for x,z in [(.014,.021),(.049,.023),(.059,.016),(.055,.004),(.041,.006),(.043,.014),(.048,.009)]],penny,.00147,[.59,1.,1.,1.,1.,.85,.45]))
 for r in (.019,.022):
  fixed(wire('锁眼金丝',lock,[(r*.766*cos(i*pi/18),-.034,r*sin(i*pi/18))for i in range(37)],bronze if r<.021 else penny,.00106))
 # The dust stroke follows the tip on the right to left sweep at the second knock.
 from random import Random
 rng=Random(162)
 a,b=cc('b02')
 for j in range(174):
  x=rng.uniform(-.088,.088);y=rng.uniform(-.031,.031)
  if j<112:
   y=rng.uniform(-.031,.019);x=rng.uniform(-.043,.088)
  smudge=bulb('锁灰',lock,rng.choice([grey,peat,grey,peat,tarnish]),(x,y,.0401),(.0006+rng.random()*.00341,.0009+rng.random()*.0028,.00044+rng.random()*.00092),6)
  fixed(smudge)
  if x>-.039 and y<.019:
   fr=a+round(15+28*((.088-x)/.127)+rng.random()*4)
   for f,d in [(1,1),(fr-1,1),(fr+3,.00001),(b,.00001)]:turn(f,smudge,'scale',(d,)*3)
 for i in range(5):
  x=.064-.032*i
  strip=fixed(wire('积尘',lock,[(x+rng.uniform(-.012,.012),-.03,.0408),(x+.004,.003,.0413),(x-.007,.021,.0411)],grey,.0018,[.252,.584,.086]))
  if i<4:
   f=a+22+i*7
   for fr,d in ((1,1),(f-1,1),(f+4,.00001),(b,.00001)):turn(fr,strip,'scale',(d,)*3)
 opticslight('雪影返照',(-4.138,-2.344,1.892),(-3.587,-1.45,1.115),(.81,.904,1.),.812,[(1,6.),(a-1,6.),(a,12.),(b,10.)])
 return rear
def chick():
 # The huddled bird is visible through the lower ribs of the basket.
 brood=add('回窝母鸡',None,None,(2.115,.689,.016));gate(brood,1,cc('c32')[1])
 brood.rotation_euler.z=-.221
 chest=fabric('926a4c','linen');bright=fabric('c9a86b');eye=fabric('241d16','gold')
 feather=[fabric(t)for t in ['b88258','734f39','68452e','deb481','977053','614032']]
 bulb('鸡身',brood,chest,(0,0,.119),(.163,.106,.131),23)
 bulb('颈羽',brood,bright,(-.108,0,.205),(.073,.074,.103),19)
 hd=add('母鸡抬头',None,brood,(-.129,0,.262))
 comb=fabric('a53d28','leather')
 bulb('母鸡',hd,bright,(-.019,0,.015),(.062,.052,.061),19)
 wire('喙',hd,[(-.056,.0,.011),(-.093,.0,.005),(-.131,.0,-.002)],fabric('b88a43','leather'),.021,[1.,.67,.017])
 for j in range(4):bulb('冠',hd,comb,(-.06+.024*j,0,.067+.009*sin(j)),(.022,.009,.027),10)
 for side in (-1,1):
  bulb('黑眼',hd,eye,(-.042,.045*side,.029),(.0091,.009,.0093),10)
  bulb('肉垂',hd,comb,(-.061,side*.012,-.023),(.014,.009,.03),11)
  for j in range(18):
   t=j/17.
   a=bulb('羽衣',brood,feather[(j+1)%5],(-.047+.169*t,(.08+.017*sin(pi*t))*side,.157-.056*t),(.017,.012,.067-.011*t),9)
   a.rotation_euler.y=-.58-.42*t
  for j in range(6):
   a=bulb('长尾翎',brood,feather[1+(j%5)],(.128+.018*j,side*(.027+.016*sin(j)),.166+.0076*j),(.019,.023,.091),9);a.rotation_euler.y=.44+j*.08
 for f,v in ((1,-.184),(29,-.24),(37,.425),(51,.539),(71,.164),(87,.0)):
  turn(f,hd,'rotation_euler',(.1*sin(v),-.114,v))
 # Binding threads belong to the set.
 keep=[];rattan=fabric('896140','leather')
 for z in [.058,.306,.647,.67]:
  ro=.333*(1-(z/.732)**1.7)**.45
  # Estimate the actual ring by reading the cage's rib vertices instead of building a new cage to one side.
  ribs=[o for o in s.objects if o.name.startswith('鸡笼竹篾')]
  pts=[]
  for o in ribs:
   for sp in o.data.splines:
    pts.extend(o.matrix_world@pt.co for pt in sp.bezier_points)
  if not pts:continue
  x0=(max(v.x for v in pts)+min(v.x for v in pts))*.5
  y0=(max(v.y for v in pts)+min(v.y for v in pts))*.5
  if z==.058:brood.location.x=x0;brood.location.y=y0
  heights=sorted(set(round(d.z,4)for d in pts))
  Z=min(heights,key=lambda h:abs(h-z))
  ring=np.median([math.hypot(v.x-x0,v.y-y0)for v in pts if abs(v.z-Z)<.001])
  if ring<.07:continue
  if z!=.67:z=Z
  keep.append(wire('竹箍',None,[(x0+ring*cos(i*pi/24),y0+ring*sin(i*pi/24),z)for i in range(49)],rattan,.0129,res=1).name)
 return keep
def brushwake():
 # Slightly rounded edges to the waterproof door; rime and packed snow on each side of the sled tracks.
 door=s.objects['门板'];bevel=door.modifiers.new('磨圆门板','BEVEL');bevel.width=.012;bevel.segments=3
 r=fabric('554534','leather')
 for side in (-1,1):
  for x in (-.866,-.802,.802,.866):
   bulb('旧钉',door,fabric('625745','gold'),(x,.266*side,.043),(.012,.012,.0076),9)
 # Establish a broken pattern of grains caught by the blood spots; keep the snow surface on the ground.
 from random import Random
 dust=Random(2838)
 for o in list(s.objects):
  if o.name.startswith('粘雪'):
   o.location.z=-.024;o.scale.x*=.73;o.scale.y*=.41
  if o.name.startswith('地表细部'):
   o.location.z-=.0071
  if o.name.startswith('痕迹'):
   for ix in range(4):
    x=o.location.x+dust.uniform(-.087,.087);y=o.location.y+dust.uniform(-.059,.059)
    bulb('飞溅',None,fabric('8c3f36','leather'),(x,y,-.0093),(.0021+dust.random()*.006,.0049,.0016),6)
 # Show a little packed slush at the point of arrival.
 for o in list(s.objects):
  if o.name.startswith('痕迹') and o.type=='MESH':
   o.location.z=-.0088;o.scale.y*=.642
   o.scale.z*=.606
   surface(o,fabric('79322b','leather'))
  if o.name.startswith('拖痕'):
   o.data.bevel_depth=.009
 # The existing board is already on the hand-solved tow line.
 marks=add('门板擦出的雪槽')
 a,b=cc('c33');gate(marks,a,s.frame_end)
 for side in (-1,1):
  for j in range(3):
   pts=[(.566-i*.142,-.335+.318*side+j*.022*side+.004*cos(21*i+.03*j),.0031+.0016*sin(i*.86+j))for i in range(24)]
   wire('紧实雪面',marks,pts,fabric(('9ba6b4','bac3d0','e1e6ed')[j]),.0132,[.179]+[.66+.28*sin(k*.519+j)**2 for k in range(22)]+[.19],2)
 for o in list(s.objects):
  if o.name.startswith('雪印')and o.type=='MESH':o.location.z-=.0125
  if o.name.startswith('前后掌')and o.type=='MESH':o.location.z-=.0091
  if o.name.startswith('踏痕')and o.type=='CURVE':o.data.bevel_depth*=.443;o.location.z-=.007
 s.frame_set(1)

def scatter():
 # The white cloth, wood weight and individual metalwork are kept distinct at impact.
 a,b=cc('a31');_,last=cc('a35')
 bag=s.objects['行囊'];pa=bag.parent
 bNode=add('破口',None,bag,(.092,.155,.033));gate(bNode,254,cc('a40')[1])
 # Ruggedly split seam edged in flax.
 cloth=fabric('655447','linen');hemp=fabric('997446','linen')
 wire('破口一线',bNode,[(-.092,-.006,.089),(-.05,.005,.033),(.004,.004,.021),(.011,.008,-.025),(.047,-.009,-.132)],fabric('18171a'),.011,[.046,1.,1.27,1.,.02])
 for j in range(10):
  u=j/9.;x=-.078+.112*u;z=.072-.184*u
  ang=(-1)**j
  wire('撕开的经纬',bNode,[(x,0,z),(x+.018*ang,.004,z-.003),(x+.021*ang,.009,z-.019)],hemp,.00114,[1.,.62,.01])
 # The hand and blade follow a single transform, the slash curves down into the exposed seam.
 k=11;j=1
 h=limb(k,j)[3]
 for o in h.children:
  if o.name.split('.')[0] in ('刀','矛'):removeview(o,a,b)
 palmcase(k,j,'环握',a,b,.018)
 w=add('夜林 · 直背单刀');gate(w,a,b)
 steel=fabric('bfcad1','gold');brass=fabric('9f724c','gold')
 wire('缠丝长柄',w,[(0,0,-.173),(0,0,-.071),(0,0,.091)],fabric('452e23','leather'),.019)
 wire('刃镡',w,[(0,-.053,.091),(0,0,.091),(0,.053,.091)],brass,.013)
 bulb('刀首',w,brass,(0.,0.,-.18),(.018,.024,.022))
 def edge(i,a,z,r,dy):
  return (.0071*cos(a),r*sin(a)+dy,z)
 add('直背单刀',shellmesh('刀锋',[(0,.081,.031,0),(0,.137,.033,0),(0,.636,.035,0),(0,.678,.031,.005),(0,.712,.021,.015),(0,.739,.0003,.037)],edge,[steel],8),w)
 holdends(cameraRig()+limbsOf(k),a,b)
 misses=[]
 pose=human(k)
 for f in range(a,b+1):
  s.frame_set(f);u=f-a
  reach=sc(u,.1,6.1)-sc(u,8.,17.)
  swing=sc(u,.4,14.9)
  # Keep the guard's left hip out of the crutch line as he steps into the swing.
  lateral=sc(u,-14,5.5)-sc(u,9.,22.)
  at=pose.location.copy();at.y-=.363*lateral;at.x-=1.086*lateral
  turn(f,pose,'rotation_euler',(pose.rotation_euler.x,pose.rotation_euler.y,pose.rotation_euler.z+.50*lateral))
  turn(f,pose,'location',at);bpy.context.view_layer.update()
  body,el,mid,hand=limb(k,j);top=el.matrix_world.translation
  cut=bag.matrix_world@Vector((.189-.173*swing,.131,.271-.406*swing))
  aim=Vector((-.986,.48,2.32)).lerp(cut,sc(u,.0,6.)-sc(u,8.,14.2))
  if u>=8:aim=cut.lerp(Vector((-.812,.216,.321)),sc(u,8.,14.2)).lerp(Vector((1.065,1.262,.056)),sc(u,14.,31.))
  axis=(aim-top).normalized()
  axis=(axis+Vector((.027*(1-reach),.019*(1-reach),.053*(1-reach)))).normalized()
  xlen=max(.164,min(.571,(aim-top).length-.672))
  to=top+axis*xlen
  v,over=holdpole(k,j,f,to,axis,.018,(.84,.132,.38),-.263)
  turn(f,w,'location',v);z=axis
  y=Vector((.05,-.362,1.));y=(y-y.dot(z)*z).normalized()
  x=y.cross(z).normalized();rotate(f,w,Matrix((x,y,z)).transposed().to_quaternion())
  if u in (6,7,8):
   d=(cut-v).dot(axis);length=(cut-(v+axis*max(.101,min(.725,d)))).length
   misses.append((u,round(d,4),round(length,4),round(over,4)))
  if u==7:
   start=cut.copy()
  # Track down when the sack tears, hold on the glints just before the iron disc flies.
  land=sc(u,8.1,20.7);arc=sc(u,1.,35.)
  eye=Vector((-.899,-1.137,1.529)).lerp(Vector((-.999,-.826,.684)),land)+Vector((.168*(arc-.5),.0,.0))
  point=Vector((-.055,.504,1.281)).lerp(Vector((-.145,.012,.106)),land)
  lenscut(f,eye,point,39.2-1.1*arc)
 print('钢刀·包口 触及',misses,tuple(start),flush=True)
 def copygift(name):
  old=s.objects[name];ob=add('飞落 · '+name)
  for obj in old.children:
   item=add('宝物 · '+obj.name,obj.data,ob,tuple(obj.location));item.rotation_euler=obj.rotation_euler;item.scale=obj.scale
  return ob
 pot=copygift('盗来的金壶');cup=copygift('盗来的金杯')
 # Each weapon remains driven by the fighting arm which is already animated on the source.
 changed=[]
 for key in (10,11,12):
  for handle in list(human(key).children_recursive):
   if handle.type!='EMPTY' or handle.name.split('.')[0]not in ('刀','矛'):continue
   if not handle.parent.name.startswith('掌根'):continue
   changed.append((key,handle.name))
   for part in list(handle.children):
    if part.type in ('MESH','CURVE'):
     part.hide_render=True;part.hide_viewport=True;part.delta_scale=(.00001,)*3
   for part in list(w.children):
    ob=add('制式单刀 · '+part.name,part.data,handle,part.location);ob.scale=part.scale
   # Retain the shaft roll for this hand. Keep the blade in the local +Z axis.
 print('刀随掌走',changed,flush=True)
 # Open the tear across the blue canvas. It stays partly folded after the vessels fall.
 split=add('裂口附缝',None,bag,(.061,.179,.014))
 suture=fabric('a19a81')
 canvas=fabric('454e5c')
 gap=fabric('161b24')
 for t in range(13):
  y=.191-.000164*(t-6)**2
  wire('包袱经线',bag,[(-.103+.0163*t,.131,-.133),(-.132+.0217*t,y,.0),(-.085+.014*t,.126,.201)],canvas,.0021,[.16,.572,.053])
 for j in (-1,1):
  p=add('裂布',None,split)
  for i in range(7):
   amp=.0122*i
   wire('布口起毛',p,[(-.032,.0,.113),(-.026+j*.61*amp,.014+.044*amp,.048),(.026+amp*j,-.004,-.039),(.039+j*.36*amp,-.037,-.105)],canvas if i==6 else gap,.01,[.03,1.21,.942,.018])
  for i in range(9):
   t=i/8;h=.087-.17*t
   x=.065*j*sin(pi*t)+.032*(2*t-1)
   wire('垂线',p,[(x,.01,h),(x+.018*j,.019,h-.006),(x+.027*j,.015,h-.018)],suture,.0013,[.94,.669,.02])
 for f in range(a,b+1):
  t=f-a;eject=sc(t,6.,11.);empty=sc(t,9.,24.);end=sc(t,19.,36.)
  old=clip(eject-.572*end)
  turn(f,split,'scale',(.0001+.998*old,.0001+.998*old,.0001+.998*eject))
  turn(f,bag,'scale',(1.+.155*(eject-empty)-.095*empty,1.-.369*empty,1.-.154*empty))
  turn(f,bag,'rotation_euler',(-.071*(eject-empty),-.316-.161*(eject-empty)+.087*end,.125*(eject-end)))
 # The later cut shows Qu's rewrapped bag.
 turn(cc('a36')[0],bag,'scale',(.958,.83,.932));turn(cc('a36')[0],split,'scale',(.00001,)*3)
 # Three silk-wrapped scrolls of different lengths and colour, with matching bone finials.
 scrolls=[]
 for j,clr in enumerate(('764634','454f44','786245')):
  root=add('画轴%d'%(j+1));scrolls.append(root)
  r=.026+.001*j;L=.159+.018*j
  mats=[fabric(clr),fabric('f5e1b9'),brass,fabric('544133','leather')]
  def wscroll(i,a,z,R):return(R*cos(a),R*sin(a),z)
  layers=[(1,-L-.032,.014),(1,-L-.014,.014),(2,-L-.007,.016),(1,-L,.016),(1,-L,r),(0,-L+.005,r),(0,-L+.008,r),(2,-L+.009,r*1.02),(0,-L+.015,r),(0,-.019,r),(3,-.018,.028),(3,.018,.028),(0,.019,r),(0,L-.015,r),(2,L-.009,1.02*r),(0,L-.008,r),(0,L-.005,r),(1,L,r),(1,L,.016),(2,L+.007,.016),(1,L+.009,.016),(1,L+.031,.014)]
  add('画心与轴头',shellmesh('卷轴',layers,wscroll,mats,18),root)
  for side in (-1,1):wire('绦结',root,[(0,r,0),(.02*side,r+.008,.015),(.026*side,r+.005,.022),(.003*side,r,-.006)],hemp,.0033)
 for j,ob in enumerate((cup,pot,*scrolls)):
  drop=256+[0,1,1,3,4][j];duration=[9,10,11,10,11][j]
  x,y,z,sign=((-.376,.197,.0499,-1),(-.144,.078,-.008,1),(.344,-.051,.019,1),(.187,-.296,.019,-1),(.087,-.582,.019,1))[j]
  offset=Vector((-.069+.053*j,.068-.016*j,.039*j-.214));origin=start+offset
  # The vessel assets used in the trade have their local origin under the feet.
  gate(ob,drop,last)
  for f in range(drop,b+1):
   t=clip((f-drop)/duration);u=max(f-drop-duration,0)
   sink=(t*.093+t*t*.907)
   p=origin.lerp(Vector((x,y,z)),t);p.z=origin.z*(1-sink)+z*sink
   p+=Vector((-.076-.022*j,.042*sign,0))*sc(u,0,8)
   p.y-=.103*sin(math.pi*sc(t,0.,.68))
   p.z+=.071*abs(sin(pi*u/7.))*math.exp(-u*.187)
   turn(f,ob,'location',p)
   if j>=2:rot=yaw(.354+.033*j+1.15*t+(.342,.319,.726,.218,-.144)[j]*sc(u,0,12))@Quaternion((0,1,0),pi*.5*t+.098*sin(.69*u)*math.exp(-u*.15))
   elif j==0:rot=yaw(-.411*t)@Quaternion((0,1,0),-1.637*t+.53*cos(1.13*u)*sc(u,.0,2)*math.exp(-u*.14))
   else:rot=yaw(5.112*t-.462*sc(u,0,7.))@Quaternion((0,1,0),.522*sin(2*pi*t)+.142*sin(u*1.324)*math.exp(-u*.138))
   rotate(f,ob,rot)
  for attr in ['location','rotation_euler']:ob.keyframe_insert(attr,frame=last)
 # Slight bruise of green on the bronze catches the key only in this insert.
 opticslight('月隙 · 金器',(-.727,-.568,1.969),(-.074,.083,.83),(.744,.855,1.),.893,[(1,0),(a-1,0.),(a,14.),(258,15.),(271,11.),(b,10.),(b+1,0.)])
 s.frame_set(1)

def featherbaby():
 from random import Random
 rng=Random(244)
 fr,to=cc('a24');end=cc('a25')[1]
 white=fabric('eee5c9');eyes=fabric('211e13','gold');red=fabric('a33a27','leather')
 plume=[fabric(c)for c in ['876854','78624e','b69b7e','d1ae78','947251','765238']]
 dark=[fabric(c)for c in ['4e3c2c','49352e','5c4937','62544b','42352b','533f36']]
 for j in range(2):
  p=prop('受伤的小鸡',j);head=sub(p,'小鸡 · 仰头')
  for o in list(p.children):
   if o.name.startswith('尾羽'):o.scale.x*=.77;o.scale.y*=.716
   if o.name.startswith('翅羽'):
    o.scale.x*=.83;o.scale.y*=.786
    o.location.z=max(-.065,o.location.z)
  for side in (-1,1):
   for i in range(23):
    t=i/22.
    x=-.078+.15*t;h=.023+.006*cos(i*.731)-.049*t
    y=.0728*sqrt(clip(1-(x/.115)**2-(h/.093)**2))
    q=bulb('翼的覆羽',p,plume[i%6],(x,y*side,h),(.0096,.0134,.041-.012*t),7);q.rotation_euler.y=-.186-.496*t
   for i in range(10):
    angle=i/9
    q=bulb('尾羽斑点',p,dark[i%6],(.098+.014*sin(i*3),side*(.012+.027*angle),.039+.009*cos(i)),(.014,.009,.097-.028*angle),9)
    q.rotation_euler=(side*(-.185-.231*angle),.664+.294*angle,side*.171*angle)
   bulb('瞳孔',head,eyes,(-.028,side*.04,.027),(.0069,.0068,.0069),11)
   bulb('反光',head,white,(-.0318,side*.045,.0297),(.0015,.00142,.0015),7)
   bulb('腮',head,red,(-.046,side*.006,-.007),(.0098,.007,.015),9)
   for i in range(17):
    a=i/11*pi*.88
    x=.034*cos(a)-.008;y=.038*sin(a)*side
    q=bulb('肩颈细羽',head,plume[i%6],(x,y,-.004+.011*sin(1.97*i)),(.006,.005,.027),7)
    q.rotation_euler=(.14*side,-.094+.17*cos(i*.3),0)
  for i in range(12):
   a=i/12*math.tau
   wire('捆住的纱线',p,[(.027*cos(a),-.072,.047+.025*sin(a)),(.022*cos(a),-.088,.043+.022*sin(a)),(.011*cos(a),-.089,.003+.024*sin(a))],white,.0016,[.123,.65,.07])
 # Show the face from the start, then let the bandaged wing come into focus without another cut.
 holdends(cameraRig(),fr,end)
 for f in range(fr,end+1):
  s.frame_set(f)
  if f<=to:
   t=(f-fr)/(to-fr);q=sc(t,.257,.803)
   lenscut(f,(-.638+.221*t,-3.693+.191*t,1.452-.136*t),(.267-.05*q,-2.005,1.38-.166*q),45+10.5*q)
  else:
   t=(f-to)/(end-to)
   lenscut(f,(-.086+.17*t,-4.47+.266*t,1.409+.066*t),(.418+.061*t,-1.972,1.382+.042*t),50.9+1.63*t)
def gatherbirds(i):
 # Chickens establish the everyday life of both houses.
 brood=add('回窝母鸡',None,None,(2.115,.689,.016));gate(brood,1,cc('a26')[1])
 brood.rotation_euler.z=.258
 chest=fabric('a77c52','linen');bright=fabric('dcc399');eye=fabric('241d16','gold')
 feather=[fabric(t)for t in ['b88258','734f39','68452e','deb481','977053','614032']]
 bulb('鸡身',brood,chest,(0,0,.119),(.163,.106,.131),23)
 bulb('颈羽',brood,bright,(-.108,0,.205),(.073,.074,.103),19)
 hd=add('母鸡抬头',None,brood,(-.129,0,.262))
 comb=fabric('a53d28','leather')
 bulb('母鸡',hd,bright,(-.019,0,.015),(.062,.052,.061),19)
 wire('喙',hd,[(-.056,.0,.011),(-.093,.0,.005),(-.131,.0,-.002)],fabric('b88a43','leather'),.021,[1.,.67,.017])
 for j in range(4):bulb('冠',hd,comb,(-.06+.024*j,0,.067+.009*sin(j)),(.022,.009,.027),10)
 for side in (-1,1):
  bulb('黑眼',hd,eye,(-.042,.045*side,.029),(.0091,.009,.0093),10)
  bulb('肉垂',hd,comb,(-.061,side*.012,-.023),(.014,.009,.03),11)
  for j in range(18):
   t=j/17.
   a=bulb('羽衣',brood,feather[(j+1)%5],(-.047+.169*t,(.08+.017*sin(pi*t))*side,.157-.056*t),(.017,.012,.067-.011*t),9)
   a.rotation_euler.y=-.58-.42*t
  for j in range(6):
   a=bulb('长尾翎',brood,feather[1+(j%5)],(.128+.018*j,side*(.027+.016*sin(j)),.166+.0076*j),(.019,.023,.091),9);a.rotation_euler.y=.44+j*.08

 scale=(.92,1.053,.82)[i];brood.scale=(scale,)*3
 for side in (-1,1):
  c=fabric('906139','leather')
  wire('爪',brood,[(.014,.039*side,.084),(.019,.03*side,-.006),(-.014,.029*side,-.039)],c,.008)
  for k in (-1.,0.,1.):wire('抓地',brood,[(-.014,.029*side,-.039),(-.034,.034*side+.009*k,-.051),(-.063,.029*side+.022*k,-.052)],c,.0047,[1.,.91,.083])
 for f in range(1,cc('a26')[1]+1,4):
  arrive=sc(f,1+i*11,83+i*9);turnaround=sc(f,96+i*18,182+i*25)
  sx,sy,travel,walk,ang=[(-1.92,-2.32,-.44,.47,-.635),(1.81,-2.14,.42,.19,3.284),(-2.158,-2.979,-.49,.645,-.786)][i]
  amp=.27*sin(f*.051+i)+.178*cos(f*.033+i)
  turn(f,brood,'location',(sx+travel*arrive,sy+walk*arrive,.051*scale-.006+.014*(1-arrive)*abs(sin(.361*f+.21*i))))
  turn(f,brood,'rotation_euler',(0,.06*sin(f*.231+i),ang+amp+.258*turnaround))
  turn(f,hd,'rotation_euler',(.151*sin(.071*f),-.124-(.886*max(0,sin(.133*f+.351*i))**4),amp))
 return brood
def beckon():
 # The second wife cannot be the first person in the shot that calls her name.
 # Put Li Ping in the near left, bringing the two listeners into view as she turns.
 a,b=cc('a23');c,d=cc('a24');e,g=cc('a25');l,h=cc('a26')
 k=5;actor=human(k);chest=sub(actor,'躯干')
 nd={i:sub(sub(human(i),'躯干'),'头颈')for i in [2,3,5,6]}
 holdends(limbsOf(5)+[(x,'rotation_euler')for x in nd.values()]+cameraRig(),a,b)
 holdends(limbsOf(5)+[(x,'rotation_euler')for x in nd.values()],a,h)
 for j in (0,1):palmcase(k,j,'rest',a,h)
 holdends(limbsOf(3,False,False),e,g);palmcase(3,0,'rest',e,g)
 holdends(cameraRig(),l,h)
 es=[]
 for f in range(a,h+1):
  s.frame_set(f);t=(f-a)/(b-a);sec=(f-a)/24.
  pivot=sc(t,-.092,.238);look=sc(t,-.267,.222);last=sc(f,l-1,l);shake=sc(f,l+38,l+61)
  angle=-.809+2.183*pivot-2.48*last
  px=-.68-.24*pivot+.225*last;py=-2.29-.202*pivot+.194*last
  shoulder=.102*sin(3.344*sec)
  turn(f,actor,'location',(px,py,.018*sin(pi*pivot)))
  turn(f,actor,'rotation_euler',(.0,.0,angle));turn(f,chest,'rotation_euler',(.062+.076*sin(pi*pivot)+.035*sin(3.101*sec),.024*cos(4.237*sec),.157*pivot-.292*last+shoulder*.22))
  turn(f,nd[k],'rotation_euler',(.03+.041*sin(sec*6.122)+.166*(sc(f,284,351)-sc(f,438,457)),.059*sin(sec*2.794),.055+.378*look-.258*last-shake*.194+.042*sin(sec*3.91)))
  # Yang first finds the speaker, then follows her line of sight to his wife's injured bird.
  if f<=d:
   nod=sc(f,a+14,a+39)-sc(f,c+6,c+44)
   turn(f,nd[3],'rotation_euler',(.055+.254*sc(f,c+3,c+54)+.046*sin(5.61*sec),.091*sin(3.719*sec),-.342-.511*nod))
  if f<=b:
   turn(f,nd[6],'rotation_euler',(.257-.167*sc(t,.147,.582),.045*sin(4.5*t),-.084-.621*sc(t,.38,.795)))
   u=sc(t,.065,.734)
   lenscut(f,(-.371+.526*u,-4.955-.223*u,1.495-.032*u),(-.711+1.10*u,-2.174,1.384-.015*t),46.5-8.5*u)
  if f>=l:
   t2=(f-l)/(h-l);pan=sc(t2,.34,.745)
   lenscut(f,(.255-.311*pan,-5.993+.493*pan,1.359),(-.144-.361*pan,-2.02,1.269+.012*pan),35.4+5.42*pan)
  bpy.context.view_layer.update()
  left=Vector((-.289,-.223,-.464))
  for j in (0,1):
   wave=0.;q=1 if j==0 else -1
   if j==0:wave=(sc(f,a+18,a+33)-sc(f,b-19,b+8))
   else:wave=(sc(f,l+34,l+55)-sc(f,h-22,h+1))
   wrist=Vector((q*.12,-.248+.032*sin(2.313*sec),-.547+.012*cos(3.1*sec)))
   aim=Vector((.099-.109*j,-.405,-.936))
   lift=Vector((.209*q,-.402,.173+.069*sin(2*math.pi*1.721*sec)))
   wrist=wrist.lerp(lift,wave)
   aim=aim.lerp(Vector((.096*q,-.091+.377*sin(10.9*sec),1.01)),wave)
   v=limb(5,j)[1].matrix_world.translation+chest.matrix_world.to_quaternion()@wrist
   dr=chest.matrix_world.to_quaternion()@aim
   edge,over=palmopen(5,j,f,v,dr,.249*q+.82*wave,.105);es.append(over)
  if e<=f<=g:
   # The free elbow settles at the sash instead of jutting out behind his wife.
   sh=limb(3,0)[1].matrix_world.translation
   v=sh+Vector((.033,-.186,-.626+.024*sin(sec*6.25)))
   palmopen(3,0,f,v,(-.226,-.267,-.915),.058)
 print('邀饭·手腕超距',round(max(es),5),flush=True)
 s.frame_set(1)

def farms():
 featherbaby()
 # Keep the fruit inside the sides; weave a round rim and reed strips with alternating over-under.
 from random import Random
 rng=Random(580)
 backs=[]
 def rear(o):backs.append(o.name)
 for j in (0,1):
  bask=prop('竹篮',j);surface(bask,fabric('976344','leather'))
  for o in list(bask.children):
   if o.name.startswith('菜叶'):
    o.location.x*=.712;o.location.y*=.686;o.location.z*=.96;o.scale*=.832
  reeds=[fabric(c,'leather')for c in ('7b4d2e','a17546','cda168','96653a')]
  for z in range(14):
   h=z*.023;r=.21+h*.37
   t=wire('经纬',bask,[(cos(v*pi/23)*(r+.0052*cos(pi*(v+z))),sin(v*pi/23)*(r+.0054*cos(pi*(v+z))),h)for v in range(47)],reeds[(z+j)%3],.0119,res=2);rear(t)
  for m in range(46):
   a=m*pi/23
   rear(wire('篾条',bask,[(.21*cos(a),.21*sin(a),0),(.276*cos(a),.276*sin(a),.161),(.326*cos(a),.326*sin(a),.295)],reeds[m%4],.009,res=2))
  rear(wire('竹篮口',bask,[(.327*cos(v*pi/24),.327*sin(v*pi/24),.303)for v in range(49)],reeds[1],.0163,res=2))
 # Lantern ribs and a restrained cloth fringe.
 for j in (0,1):
  lamp=prop('灯笼',j)
  dx,dy,dz=lamp.dimensions
  single=add('覆灯油纸',None,None,lamp.matrix_world.translation)
  for a in [m*pi/6 for m in range(12)]:
   rear(wire('灯笼骨',single,[(h*dx*cos(a),h*dy*sin(a),z*dz)for h,z in ((.272,-.462),(.462,-.278),(.495,.0),(.462,.278),(.274,.462))],fabric('945732','leather'),.0045,res=2))
  for side in (-1,1):
   edge=bulb('灯沿',single,fabric('855737','leather'),(0,0,.462*side*dz),(.306*dx,.304*dy,.023),16)
   rear(edge)
 for i in range(3):gatherbirds(i)
 # The same family reappears at the wintry hen basket.
 return backs

def grovehood():
 # A layer of actual small leaves and twigs, so the moon silhouettes thin sprays rather than the big crown meshes.
 from random import Random
 rng=Random(28411);arms=[]
 for o in list(s.objects):
  if o.name.startswith('小枝') and o.type=='CURVE':
   sp=o.data.splines[0]
   nodes=[q.co for q in sp.bezier_points]
   if len(nodes)<2:continue
   tip=o.matrix_world@Vector(nodes[-1]);mid=o.matrix_world@Vector(nodes[-2])
   if max(abs(tip.x),abs(tip.y))<11. and tip.z>.97:arms.append((mid,tip))
  if o.name.startswith('草叶') and o.type=='CURVE':
   # Restore the viewing slot between the sedges.
   p=o.parent
   v=p.location+o.data.splines[0].bezier_points[-1].co
   if -.975<v.x<-.454 and -.886<v.y<-.33:
    o.scale.z=.356
  if o.name.startswith('近林') and o.type=='MESH':surface(o,fabric('433a32','leather'))
  if o.name.startswith('近景 · 林木'):
   # darken the overlarge low crown, move its first branches above the eye line
   for m in range(1,len(o.data.materials)):
    o.data.materials[m]=fabric(('243127','2a392d','1f2e24','2c3b2c')[m%4],'linen')
   low=set(v for p in o.data.polygons if p.material_index>0 for v in p.vertices)
   for v in low:
    pt=o.data.vertices[v].co
    pt.z+=max(0.,2.694-pt.z)*.873
   o.data.update()
 leaves=[fabric(t)for t in ('365333','2e4c3b','3c4c2c','3b482e','4c5830','56663d','6b5d36')]
 vertices=[];faces=[];which=[]
 def leaf(origin,ang,slope,length,mat,dy=.0):
  front=Vector((cos(ang)*cos(slope),sin(ang)*cos(slope),sin(slope)))*length
  side=Vector((-sin(ang),cos(ang),rng.uniform(-.7,.7)))*(.25*length)
  err=Vector((0,0,dy*length))
  pts=[origin,origin+front*.426+side,origin+front*.73+.713*side,origin+front+err,origin+front*.748-.61*side,origin+front*.435-side,origin+front*.565+Vector((0,0,.078*length))]
  for i in range(6):
   n=len(vertices);faces.append((n+i,n+(i+1)%6,n+6));which.append(mat)
  vertices.extend(pts)
 for mid,tip in arms:
  ang=math.atan2(tip.y-mid.y,tip.x-mid.x)
  for j in range(9):
   center=mid.lerp(tip,.2+j*.093)
   for m in range(2):
    a=ang+(1-2*m)*rng.uniform(.601,1.32)
    leaf(center,a,rng.uniform(-.31,.39),rng.uniform(.088,.231),rng.randrange(6),rng.uniform(-.368,.105))
 # Partly decomposed leaves at the men's feet.
 for j in range(600):
  x,y=rng.uniform(-4.5,4.3),rng.uniform(-3.4,3.9)
  leaf(Vector((x,y,-.003)),rng.random()*math.tau,0.,rng.uniform(.034,.133),rng.choice((2,4,6)),rng.uniform(-.015,.045))
 canopy=add('枝梢·月下小叶',geometry('叶脉',vertices,faces,which,leaves))
 print('叶脉',len(arms),len(faces),flush=True)
 return [canopy.name]

def fittings():
 people={}
 def child(m):return [j for j in m.children if j.name.startswith('膝上')]
 for o in s.objects:
  if not o.name.startswith('演员') or not child(o):continue
  who=int(o.name[2:4])
  legs=sorted(child(o),key=lambda j:-j.location.x)
  body=sub(o,'躯干')
  for top in body.children:
   if top.type=='MESH' and top.name.startswith(('交领袍','合襟')):
    top.data=top.data.copy()
    for v in top.data.vertices:
     pct=down(clip((.085-v.co.z)/.157));v.co.x*=1.-.196*pct;v.co.y*=1.-.296*pct
    top.data.update()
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
 fingers()
 if pl=='grove':armour();return grovehood()
 if pl=='yard':return farms()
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
 if pl=='grove':scatter()
 if pl=='yard':beckon()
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
