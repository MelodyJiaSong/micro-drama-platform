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
 n=Vector((-1.224,-.67,-.089)) if k==6 and j==1 and 148<f<300 else Vector((sgn*(1-2*j),.215,-.574))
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

def rebate(a,b):
 h=add('回箭·白翎木杆');gate(h,a,b)
 silver=fabric('908674','gold');ash=fabric('ac8157','leather')
 wire('箭杆',h,[(0,0,-.376),(0,0,0),(0,0,.421)],ash,.00755)
 for z in [-.366,-.239,.352]:
  wire('缠丝',h,[(0,0,z),(0,0,z+.022)],fabric('62362b','thread'),.00872)
 def bod(i,t,z,u):return (u*cos(t),.481*u*sin(t),z)
 add('箭镞',shellmesh('柳叶镞',[(0,.368,.008),(0,.397,.019),(0,.417,.016),(0,.449,.0002)],bod,[silver],8),h)
 for i in range(3):
  q=bulb('白翎',h,fabric('e4dfcf','thread'),(.0093*cos(i*math.tau/3),.0093*sin(i*math.tau/3),-.299),(.0128,.0027,.063),12)
  q.rotation_euler.z=i*math.tau/3
 return h
def coldsteel(name,a,b):
 q=add(name);gate(q,a,b);silver=fabric('aba698','gold');brass=fabric('816744','gold')
 wire('缠丝柄',q,[(0,0,-.134),(0,0,.131)],fabric('453830','leather'),.016)
 wire('剑格',q,[(-.093,.0,.123),(.0,.0,.116),(.093,.0,.123)],brass,.019,[.7,1.,.7])
 bulb('剑首',q,brass,(0.,0.,-.133),(.028,.026,.026))
 def blade(i,t,z,x):return (x*cos(t),.008*sin(t),z)
 add('霜刃',shellmesh('双脊亮钢',[(0,.102,.034),(0,.171,.033),(0,.691,.024),(0,.817,.018),(0,.886,.0009)],blade,[silver],4),q)
 return q
def volley():
 st,mid=cc('c03');fr,en=cc('c04');start,end=cc('c02')
 # Identify the two old moving props from the actual keyed frames, not similar named arrows.
 for f in [st+18,fr+17]:
  s.frame_set(f)
  for o in list(s.objects):
   if o.name.split('.')[0]=='羽箭'and abs(o.matrix_world.translation.z)<6 and o.matrix_world.to_scale().length>.19:
    print('回箭更替',o.name,f,flush=True)
    removeview(o,st if f<=mid else fr,mid if f<=mid else en)
 arrow=rebate(st+8,en)
 holdends(limbsOf(7,False)+cameraRig(),st,en)
 palmcase(7,1,'环握',st+14,fr+11,.0079)
 palmcase(7,1,'rest',st,st+13)
 palmcase(7,1,'rest',fr+12,en)
 holdends(cameraRig(),start,end)
 for f in range(start,end+1):
  s.frame_set(f);u=(f-start)/(end-start)
  head=human(8).matrix_world@Vector((.0,-.017,1.548))
  lenscut(f,(.506-.626*u,-4.724+.288*u,2.176+.066*u),head+Vector((-.191-.144*u,-.081-.085*u,.011)),44.+6.76*sin(u*pi*.84))
 palmcase(7,0,'rest',st,en)
 held=None
 for f in range(st,en+1):
  s.frame_set(f);grab=sc(f,st+6,st+16);wind=sc(f,st+15,mid)
  release=sc(f,fr+2,fr+12);swing=sc(f,fr+11,fr+22)
  travel=clip((f-(fr+11))/10.)
  point=Vector((-1.136,-2.092,1.831)).lerp(Vector((-.968,-2.071,2.062)),grab)
  point+=Vector((-.217*wind+.351*release-.183*swing,.061*wind-.074*release,-.035*wind+.113*release-.296*swing))
  # The free arm checks the turn and stays under the shoulder.
  outer=limb(7,0)[1].matrix_world.translation+Vector((.153-.27*swing,.304-.193*swing,-.263-.196*swing))
  palmopen(7,0,f,outer,(.376,.442,-.793),1.657)
  alpha=sc(f,st+12,fr+8)
  direction=Vector((-1.,.246,.097)).lerp(Vector((1.,-.207,-.19)),alpha)
  direction.y+=sin(pi*alpha)*1.304;direction.z+=.477*sin(pi*alpha)
  direction.normalize()
  if f<st+14 or f>fr+11:
   wrist,err=palmopen(7,1,f,point,(.644,-.735,.163-swing),.153+.73*swing)
  else:
   held,err=holdpole(7,1,f,point,direction,.0079,(-.867,.471,.413),.28)
   point=held
  if f<=fr+11:
   center=point+(1.-clip((f-(st+8))/8.))*Vector((1.031,-.246,-.101))
   if f==fr+11:origin=point.copy()
  else:
   impact=Vector((.814,-2.536,1.973))
   flight=impact-origin
   direction=flight.normalized()
   center=origin+travel*(flight-direction*.398)
   center.z+=.046*sin(pi*travel)
  turn(f,arrow,'location',center)
  rotate(f,arrow,Vector((0,0,1)).rotation_difference(direction))
  if f<=mid:
   lenscut(f,(-.759+.06*wind,-3.293+.039*wind,1.904+.156*grab),(-1.141,-1.918,2.104),43.+.81*grab)
  else:
   follow=sc(f,fr+9,fr+24)
   lenscut(f,(.235+.246*follow,-5.387+.186*follow,1.857-.051*follow),(-.596+.785*follow,-2.027,1.921),39.6+4.2*follow)
 s.frame_set(1)
def rescueblade():
 a,b=cc('c08')
 # Keep the horse behind the action line so that the head does not go through the swordsman.
 h=prop('坐骑',1)
 holdends(limbsOf(7)+limbsOf(10,False)+cameraRig()+[(h,'location')],a,b)
 s.frame_set(a)
 blade=sub(limb(7,1)[3],'刀')
 removeview(blade,a,b);real=coldsteel('丘处机背剑出鞘',a,b)
 shield=coldsteel('马背客刀',a,b)
 palmcase(7,1,'环握',a,b,.016);palmcase(10,1,'环握',a,b,.016)
 gap=[]
 for f in range(a,b+1):
  s.frame_set(f);t=(f-a)/(b-a)
  land=sc(f,a-3,a+12);parry=sc(f,a+2,a+12);leave=sc(f,a+13,a+26);dive=sc(f,a+1,a+19)
  slide=.671*land+.077*sc(t,.5,.93)
  turn(f,human(7),'location',(-1.28+.437*land,-1.744-slide,.722*(1.-land)+.244*sin(pi*land)-.16*land*(1.-leave)))
  turn(f,human(7),'rotation_euler',(0.,0.,1.387+.429*parry-.183*leave))
  turn(f,sub(human(7),'躯干'),'rotation_euler',(.028+.261*parry-.228*leave,.08*sin(t*2*pi),-.115-.097*parry))
  for j in [0,1]:
   sign=1-2*j
   brace(7,j,f,(.222*sign,.171*sign,-.817+.179*land*(1.-leave)+.176*sin(land*pi)*j),(.233*sign,-1.,0.),.123*sign)
  delta=Vector((.053,.463+.839*sc(t,.185,.882),0.))
  turn(f,h,'location',h.location+delta)
  turn(f,human(10),'location',human(10).location+delta*(1.-dive)+Vector((.384*dive,.031,.0)))
  bpy.context.view_layer.update()
  Q=limb(7,1)[1].matrix_world.translation;B=limb(10,1)[1].matrix_world.translation
  reach=Vector((.237,-.216,.474)).lerp(Vector((.461,.109,.096)),parry)+Vector((-.177,-.057,-.325))*leave
  p=Q+reach
  hand=B+Vector((-.292,-.274,.211-.332*parry))
  anchor=p.lerp(hand,.544)+Vector((.0,-.087,.069+.286*leave))
  dr=Vector((.313,-.211,1.)).lerp((anchor-p).normalized(),parry*(1.-leave))
  pk,err=holdpole(7,1,f,p,dr,.016,(-.544,.221,-.811))
  d=Vector((-.59,-.054,.526)).lerp((anchor-hand).normalized(),parry*(1.-leave))
  tk,err2=holdpole(10,1,f,hand,d,.016,(.171,.428,-.667))
  for o,c,v in [(real,pk,dr),(shield,tk,d)]:
   turn(f,o,'location',c)
   rotate(f,o,Vector((0,0,1)).rotation_difference(v))
  if 10<=f-a<=14:gap.append((round(err,4),round(err2,4)))
  lenscut(f,(.638-.454*t,-6.702+.248*t,1.149+.58*land),(.233-.137*t,-2.268,1.468+.613*(1.-land)-.321*leave),34.+3.82*land)
 print('刃交时手臂余量',gap,flush=True)
 s.frame_set(1)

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

def pine_action():
 a,b=cc('c27')
 # Pull back to include the topknot in the turn and the ribs of the cage.
 holdends(cameraRig(),a,b)
 for f in range(a,b+1):
  t=(f-a)/(b-a);s.frame_set(f)
  lenscut(f,(3.431-.393*sc(t),-2.939+.098*t,1.418+.094*t),(1.944-.093*t,.381,.863+.142*sc(t,.32,.87)),37.3+1.36*t)
 a=cc('c29')[0];b=cc('c31')[1]
 T=human(8);trunk=sub(T,'躯干');neck=sub(trunk,'头颈')
 holdends(limbsOf(8)+[(neck,'rotation_euler')],a,b)
 for j in range(3):
  o=prop('羽箭',j)
  removeview(o,a,b)
  for mesh in list(o.children):mesh.hide_render=True;mesh.hide_viewport=True
  m=prop('衣痕',j);removeview(m,a,b)
 h=rebate(a,b)
 h.name='雪地 · 后肩白羽'
 h.parent=trunk;h.location=(-.246,.465,.351)
 h.rotation_euler=Vector((0,0,1)).rotation_difference(Vector((.263,-.974,.10))).to_euler()
 # Leave just a dried stain on the outer cloth next to the broken shaft.
 spot=bulb('肩头暗迹',h,fabric('56212a','linen'),(0,0,.372),(.037,.047,.009),20)
 spot.rotation_euler.x=.083
 for k in range(3):
  wire('箭身染痕',h,[(.0079*cos(j*2.094),.0079*sin(j*2.094),u)for j,u in [(k,.326+.013*k),(k+.1,.357),(k-.1,.384)]],fabric('6b3030'),.003)
 # Blanket of snow packed just under shoulder and head; keep the head off empty space.
 from random import Random
 rng=Random(260)
 mound=add('积雪枕');gate(mound,a,cc('c32')[1]);icy=fabric('ccd9e4')
 for i in range(19):
  x,y=(rng.uniform(-.505,-.269),rng.uniform(-.35,-.257))
  bulb('蓬雪',mound,icy,(x,y,-.088),(.161,.157,.135+.012*rng.random()),16)
 # Small islands of snow on the exposed shoulder and sleeve.
 frost=add('薄雪',None,trunk);gate(frost,a,b)
 for k in range(37):
  x=rng.uniform(-.182,-.069);y=.139*sqrt(1-(x/.21)**2)
  m=bulb('残雪',frost,icy,(x,y+.001,rng.uniform(.161,.429)),(rng.uniform(.002,.013),.003,rng.uniform(.004,.013)),7)
  m.rotation_euler.z=atan2(-x,y*1.82)
 c=cc('c30')[1]
 holdends(limbsOf(6,False,False)+cameraRig(),a,c)
 for j in range(2):
  for sid in ('c29','c30'):
   removeview(s.objects['接触掌_06_'+sid+'_'+str(j)],a,c)
  palmcase(6,j,'rest',a,c)
 errs=[]
 for f in range(a,b+1):
  s.frame_set(f);t=(f-a)/(c-a)
  g=sc(t,.252,.413)-sc(t,.837,.952);reach=sc(t,.392,.669)-sc(t,.739,.944);breath=sin((f-a)*.154)*.0035
  rotate(f,T,yaw(pi/2)@Quaternion((1,0,0),-1.558)@yaw(2.124+breath))
  turn(f,neck,'rotation_euler',(-.009+.018*g,-.148-.077*g,-1.176-.027*reach))
  turn(f,T,'location',(1.238,-.29,.199+breath))
  if f>c:continue
  bpy.context.view_layer.update()
  nose=neck.matrix_world@Vector((0,-.132,.051))
  # She recoils with the indication of breath, fingers just below his nostrils.
  q=nose+Vector((.008,.061,.036))*(1-reach)+Vector((.055,.064,.277))*(1-g)+Vector((.021,.022,.008))
  approach=1-sc(t,.417,.634)
  q+=Vector((-.192,-.159,-.019))*approach
  d=Vector((-.43,-.788,-.361+.17*reach)).lerp(Vector((.421,-.446,-.477)),approach)
  ctr,err=palmopen(6,1,f,q,d,-.417,.138);errs.append(err)
  ctr,err=palmopen(6,0,f,(.155-.021*reach,-.153,.444-.056*g),(-.038,-.983,-.461),.275,.129);errs.append(err)
  if f==a or f==262:print('探息',f,'鼻',tuple(nose),'指',tuple(q),'箭头',tuple(h.matrix_world@Vector((0,0,.424))),'颈',tuple(neck.matrix_world.translation),flush=True)
  if f<=cc('c29')[1]:
   lenscut(f,(-1.205+.325*t,-2.078+.434*t,1.293+.125*t),(-.056,-.315,.572-.081*t),40.1+5.7*t)
  else:
   lenscut(f,(-1.533+.161*t,.127-.122*t,.974-.077*t),(-.296,-.217,.302+.062*(1-reach)),67.4)
 print('探息腕端超距',max(errs),flush=True)
 a,b=cc('c32')
 holdends(cameraRig(),a,b)
 l=prop('羽箭',3);removeview(l,a,b)
 dropped=rebate(a,b);dropped.location=(-.184,-.648,.011)
 dropped.rotation_euler=Vector((0,0,1)).rotation_difference(Vector((.987,-.241,-.010))).to_euler()
 for f in range(a,b+1):
  t=(f-a)/(b-a);s.frame_set(f)
  lenscut(f,(-.487+.163*t,-1.741+.085*t,1.449+.088*t),(-.155+.036*t,-.498,.207+.061*t),44.2+1.48*t)
 s.frame_set(1)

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
 fingers()
 if pl=='shut':return latch()
 if pl=='pine':brushwake();return chick()
 if pl=='grove':armour()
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
 if pl=='pine':pine_action()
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
