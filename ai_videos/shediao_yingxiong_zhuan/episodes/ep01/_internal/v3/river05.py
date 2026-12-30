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

def leaves():
 import random
 rng=random.Random(902801)
 if pl=='bank':
  palette=[fabric(c)for c in ('80321E','943A15','71251C','B45324','8A461A','AC652C','762C1E','D7872F','736130','624333')]
  for ob in list(s.objects):
   if ob.type!='MESH'or not ob.name.startswith('乌柏红叶'):continue
   v=[];f=[];idx=[]
   for face in ob.data.polygons:
    if len(face.vertices)<3:continue
    center=face.center.copy();a=rng.uniform(-pi,pi);b=rng.uniform(-1.3,1.11)
    forward=Vector((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
    sideways=Vector((sin(a),-cos(a),rng.uniform(-1.01,1.01))).normalized()
    normal=forward.cross(sideways)
    pivot=center-forward*.05
    for i in range(4):
     theta=(i-1.5)*.59+.18*rng.random()
     u=forward*cos(theta)+sideways*sin(theta);w=sideways*cos(theta)-forward*sin(theta)
     length=rng.uniform(.068,.188);r=rng.uniform(.16,.346)*length
     ct=len(v);k=rng.randrange(len(palette))
     vx=pivot+u*length*.37+normal*.009
     v.extend([pivot,vx-w*r-normal*.011,pivot+u*length*.724-w*r*.651,pivot+u*length-normal*.012,pivot+u*.72*length+w*r*.655,vx+w*r-normal*.007,vx])
     f.extend([tuple(ct+j for j in t) for t in ((0,1,6),(1,2,3,6),(3,4,5,6),(5,0,6))])
     idx.extend([k]*4)
   ob.data=geometry('乌桕·尖叶与主脉',v,f,idx,palette)
   # Subtle wind at three different frequencies. Rotate about the lower branches.
   e=1+len(ob.name);t0=(e*.986)%math.tau
   keyseed=rng.uniform(.881,1.346)
   for fr in range(1,s.frame_end+8,7):
    x=.006*sin(keyseed*fr/21+t0)+.003*sin(fr/6+t0)
    mot(fr,ob,'delta_rotation_euler',(x*.63,x,.004*cos(keyseed*fr/24)))
 if pl in ('bank','journey'):
  foliage=s.objects['隔岸丛林']
  vs=[];fs=[];ids=[]
  mats=[fabric(c)for c in (['3A483D','394438','5D633F','4C5945','273731','413D29','645736','3E482F']if pl=='bank'else['364F45','284337','5E774C','364F41','345445','515E43','596930','425637'])]
  # Real crowns with uneven edges and cut-through shapes, never camera-facing blocks.
  for n in range(187):
   x=-31+n*.34+rng.uniform(-.204,.16);y=21.986+1.799*sin(x*.19)+rng.uniform(-1,1.418)
   h=max(.73,rng.uniform(1.14,2.13)+.422*sin(x*.913)+.32*cos(.494*x))
   for j in range(9):
    a=j*2.39945;d=.59*sqrt(j/8)
    v=Vector((x+d*cos(a),y+d*sin(a),h*(1.04-.11*j)-.154))
    w=rng.uniform(.24,.681);b1=w*rng.uniform(.817,1.171);e=rng.uniform(.334,.69)
    ct=len(vs)
    col=rng.choice([0,0,2,1,3,4,4,7,7,6])
    for l in range(6):
     phi=pi*((l+.01)/5-.5)
     for i in range(9):
      b=i*math.tau/9+.31*l
      rad=(.862+rng.uniform(-.288,.201))*cos(phi)
      vs.append(v+Vector((w*cos(b)*rad,b1*sin(b)*rad,e*sin(phi)*rng.uniform(.868,1.176))))
      if l:
       j0=ct+l*9+i;k=ct+l*9+(i+1)%9
       fs.extend([(j0-9,k-9,k),(j0-9,k,j0)]);ids.extend([col,col if rng.random()<.83 else rng.randrange(8)])
    if not (-21<x<20 and j in (0,1,2,4,6)):continue
    for part in range(27):
     t=rng.uniform(-pi,pi);ph=rng.uniform(-.28,1.45)
     p=v+Vector((w*cos(t)*cos(ph),b1*sin(t)*cos(ph),e*sin(ph)))*rng.uniform(.78,1.21)
     a1=Vector((rng.uniform(.046,.164),.038,.048*cos(t)));b3=Vector((-.051,.04,rng.uniform(.044,.179)))
     q=len(vs)
     vs.extend([p-a1,p-a1*.416-b3*.853,p+a1,p+a1*.485+b3,p+Vector((-.041,-.096,.034))])
     fs.extend([(q,q+1,q+4),(q+1,q+2,q+4),(q+2,q+3,q+4),(q+3,q,q+4)])
     c1=col if part%2 else rng.choice([1,2,6,7])
     ids.extend([c1,c1,col,col])
  foliage.data=geometry('隔岸乌桕和丘林',vs,fs,ids,mats)
def cap():
 import random
 rng=random.Random(95)
 # Hand-wrapped head cloth and a few silver strays follow the animated head.
 ob=next(x for x in s.objects if x.name.startswith('布巾')and x.type=='MESH')
 neutral=fabric('302B2B');hem=fabric('584F47');wrap=fabric('3B3432')
 sections=[(0,.139,.087,.101),(0,.146,.098,.119),(1,.148,.1,.121),(2,.15,.101,.12),(0,.158,.107,.124),(0,.161,.106,.122),(2,.163,.108,.122),(2,.171,.11,.123),(0,.181,.107,.122),(2,.184,.111,.126),(2,.193,.114,.127),(0,.195,.11,.124),(0,.198,.112,.125),(0,.224,.091,.108),(0,.241,.055,.079),(0,.243,.028,.049),(0,.247,.001,.001)]
 def scarf(i,a,z,x,y):
  x=x*(1.-.06*min(i/10,1));y=y*(1.-.071*min(i/10,1))
  factor=1+.018*sin(12*a+i*.051)+.011*cos(a*7-i*.139)
  return x*sin(a)*factor+.0011*i,-y*cos(a)*factor+.011,z+.013*sin(a+.242*i)+.003*sin(2*a-.56*i)+.003*cos(a*5+.6)+.006*(i/17)**2*sin(13*a)
 ob.data=shellmesh('张十五 · 软巾',sections,scarf,[neutral,hem,wrap],72)
 silver=[fabric(t)for t in ('3A3331','464043','80756C','7E736A','5F5449','9B8779')]
 for j in range(73):
  x=rng.uniform(-.048,.048);f=abs(x)/.052
  wire('下巴青白须',ob,[(x,-.103+.03*f,-.009+.011*f),(x*.961,-.122+.024*f,-.042+.012*f),(x*.811,-.134+.025*f,-.083+.013*f),(x*.83+rng.uniform(-.007,.007),-.131+.014*f,-rng.uniform(.113,.166)+.029*f)],rng.choice(silver),rng.uniform(.00043,.00106),[.149,1.021,.682,.057])
 for side in (-1,1):
  for j in range(19):
   t=j/19
   wire('鬓边零发',ob,[(side*.080,-.05+t*.037,.174),(side*(.079+.017*t),-.049+t*.036,.117),(side*(.081+.014*t),-.048+t*.031,.065),(side*rng.uniform(.076,.091),-.052+t*.04,rng.uniform(-.004,.039))],silver[j%4],rng.uniform(.00041,.00088),[.47,1.,.73,.11])
 # Keep the hollow ends of the original clappers from catching black light.
 import bmesh
 for stick in s.objects:
  if stick.type!='MESH' or not stick.name.startswith('梨木板'):continue
  g=bmesh.new();g.from_mesh(stick.data);bmesh.ops.holes_fill(g,edges=[e for e in g.edges if e.is_boundary],sides=0)
  g.to_mesh(stick.data);g.free()

def river_sail():
 # Worn wooden vessel, kept on its existing course. All dimensions in scene metres.
 import random
 rng=random.Random(82)
 vessel=s.objects['水上 · 船舷桅帆']
 vs=[];fs=[];ids=[];sharp=[]
 mats=[fabric(c,'leather')for c in ['41291F','513729','6E4732','926745','28201A','926443','765339','6F4432','291D17','BD9365','8C785C']]
 for c in ('BCA076','D0B086','AE936C','AA8D65','E6CBA1','A88250','ECC38A'):mats.append(fabric(c))
 def plank(section,material,soft=False):
  q=len(vs);vs.extend(section);fs.append(tuple(range(q,len(vs))));ids.append(material)
  if not soft:sharp.append(len(fs)-1)
 def tube(a,b,r,mat,end=None,seg=7):
  p=Vector(a);v=Vector(b)-p
  if v.length<1e-7:return
  h=v.normalized().orthogonal().normalized();k=v.normalized().cross(h);idx=len(vs)
  for j in range(seg):
   d=h*cos(j*math.tau/seg)+k*sin(j*math.tau/seg)
   vs.extend((p+d*r,p+v+d*(end if end is not None else r)))
   n=idx+2*j;m=idx+2*((j+1)%seg)
   fs.append((n,m,m+1,n+1));ids.append(mat)
  fs.append(tuple(range(idx,len(vs),2)));fs.append(tuple(reversed(range(idx+1,len(vs),2))));ids.extend([mat,mat])
 def line(a,b,r,mat,d=.04):
  pt=Vector(a);z=Vector(b);u=pt
  for i in range(1,8):
   v=pt.lerp(z,i/7)+Vector((0,0,-d*sin(i*pi/7)))
   tube(u,v,r,mat);u=v
 def hull(x,b,h=1.):
  xx=x*(3.323+.837*h);a=abs(x)
  w=(.947-.866*a*a-.041*x)*(.676+.391*h)
  return (xx,b*w,-.533+h*1.077+(.257+.358*h)*x*x-.128*x+.287*max(0,x-.7))
 for side in (-1,1):
  for j in range(9):
   m=[0,1,2,5,1,2,0,6,1][j]
   for i in range(36):
    a=-1+i/18;b=a+1/18
    plank([hull(a,side,j/9),hull(b,side,j/9),hull(b,side,(j+1)/9),hull(a,side,(j+1)/9)],m,True)
  for i in range(36):
   a=-1+i/18;b=a+1/18
   for h,r,c in ((1,.047,4),(.762,.026,1),(.956,.024,3)):
    tube(hull(a,side*1.012,h),hull(b,side*1.012,h),r,c)
   if side==1:plank([hull(a,-1),hull(a,1),hull(b,1),hull(b,-1)],6)
  for i in range(17):
   a=-.95+i*1.885/16
   tube(hull(a,side*1.017,.774),hull(a,side*1.026,1.),.023,4)
   shaft=Vector(hull(a,side))
   if i%2==0:tube(shaft,shaft+Vector((0,0,.203)),.026,6)
   if i<16:tube(shaft+Vector((0,0,.19)),Vector(hull(a+1.885/16,side))+Vector((0,0,.19)),.016,3)
  line((-3.38,side*.39,.956),(.797,0.,5.923),.014,8,.08)
  line((3.571,side*.41,1.027),(.782,0.,5.816),.012,8,.19)
 for x in (-1,1):
  plank([hull(x,-1,0),hull(x,1,0),hull(x,1),hull(x,-1)],4)
 # Stern scull, landing pole and small mat-covered cabin.
 tube((-2.864,-.28,1.28),(-4.861,-.908,-.297),.046,4)
 tube((-4.25,-.743,.17),(-5.04,-.966,-.507),.067,0,.091)
 tube((2.474,.25,.758),(4.844,.22,1.373),.032,3)
 for i in range(11):
  x=-2.69+.226*i
  for b in (-1,1):
   tube((x,b*.621,.602),(x,b*.625,1.039),.026,5)
  for j in range(12):
   def bend(m,rx):return (rx,.644*cos(pi*m/12),1.005+.649*sin(pi*m/12)**.783+.028*(rx+1.56)**2)
   tube(bend(j,x),bend(j+1,x),.03,1 if i%3 else 5)
   if i<10:plank([bend(j,x),bend(j,x+.226),bend(j+1,x+.226),bend(j+1,x)],10 if j%3 else 9,True)
 for b in (-1,1):
  tube((-2.714,b*.62,1.02),(-.36,b*.62,1.02),.038,4)
  tube((-1.186,b*.669,.916),(-.491,b*.669,.914),.11,3)
 tube((.541,0,.246),(.803,0,6.321),.097,1,.055,12)
 # Canvas has seams and deflects to leeward between each bamboo batten.
 def sail(u,h):
  return (-.991+.45*h+u*(3.756-.982*h)+.081*sin(pi*u*1.2),.185*(u-.296)+.379*sin(u*pi)*(.763+.237*sin(pi*h))+.087*sin(pi*((h*7)%1)),1.611+4.239*h+(.211*h-.196)*u+.081*sin(u*pi))
 for j in range(7):
  for i in range(19):
   u=i/19;e=u+1/19
   for v in range(5):
    a=(j+v/5)/7;b=(j+(v+1)/5)/7
    plank([sail(u,a),sail(e,a),sail(e,b),sail(u,b)],[12,11,12,14,11,12,11][j] if i not in (2,7,12,17) else 13,True)
 for j in range(8):
  for i in range(13):tube(sail((i-.295)/13,j/7),sail((i+.705)/13,j/7),.027 if j not in (0,7)else .04,6)
  if j%2==0:line((-1.3,-.644,.81),sail(.01,j/7),.0081,5,.117)
 for side in [0,1]:
  for j in range(7):tube(sail(side,j/7),sail(side,(j+1)/7),.021,6)
 line((.803,0.,6.29),sail(1,1),.012,8)
 line((.803,0.,6.29),sail(0,1),.012,8)
 # Preserve the surveyed hull envelope and original rig at both river locations.
 offset=(1.,9.,0.) if pl=='bank'else(-1.,1.,0.)
 scale=.893 if pl=='bank'else .739
 final=[(x*scale+offset[0],y*scale+offset[1],z*scale)for x,y,z in vs]
 vessel.data=geometry('江面过帆·船帮桅顶',final,fs,ids,mats,sharp)
 vessel['船型']='江船，篷、竹绷、舷板、橹和风帆同桅随动'

def bricklane():
 # Folded village roofs behind the speakers, outside the river-side line of action.
 import random
 rng=random.Random(40101)
 mats=[fabric(c)for c in ['AD9678','493224','453728','53463E','39322F','83705C','4B3A29','35251B','8B6D4A','755436','504F37','646441','4C4A38','5F5539']]
 v=[];f=[];idx=[];sharp=[]
 def face(pts,m,soft=False):
  k=len(v);v.extend(pts);f.append(tuple(range(k,len(v))));idx.append(m)
  if not soft:sharp.append(len(f)-1)
 def line(A,B,r,m,t=None):
  a=Vector(A);b=Vector(B)
  d=(b-a).normalized()
  if (b-a).length<.0001:return
  x=d.orthogonal().normalized();y=d.cross(x);l=r if t is None else t
  k=len(v)
  for i in range(7):
   h=x*cos(i*math.tau/7)+y*sin(i*math.tau/7)
   v.extend((a+h*r,b+h*l));j=k+i*2;q=k+(i+1)%7*2
   f.append((q,q+1,j+1,j));idx.append(m)
  f.append(tuple(range(k,len(v),2)));f.append(tuple(range(k+1,len(v),2)));idx.extend([m,m])
 def home(x,y,w,h):
  b=w*.69
  for j in (-1,1):
   xx=x+w*j;Y=y+b*j
   face([(x-w,Y,-.5),(x+w,Y,-.5),(x+w,Y,h),(x-w,Y,h)],0)
   face([(xx,y-b,-.5),(xx,y+b,-.5),(xx,y+b,h),(xx,y,h+1.48),(xx,y-b,h)],0)
  for i in range(5):
   X=x+w*(i*.5-1)
   line((X,y+b+.027,-.1),(X,y+b+.027,h+.073),.095,1)
  for ratio in [-.511,.421]:
   x1=x+w*ratio;Y=y+b+.022
   face([(x1-.78,Y,.77),(x1+.78,Y,.77),(x1+.78,Y,h-.297),(x1-.78,Y,h-.297)],7)
   for j in range(11):line((x1+.15*(j-5),Y+.067,.742),(x1+.15*(j-5),Y+.067,h-.28),.024,5)
   for j in [.767,1.313,h-.292]:line((x1-.821,Y+.054,j),(x1+.821,Y+.054,j),.047,2)
  count=42
  def roof(i,j):
   u=i/count-1;z=abs(j)
   return x+(w+.253+.151*z)*u,y+j*(b+.71),h+1.47*(1-z)**1.546+.363*abs(u)**6*z
  for i in range(count*2):
   for j in (-1,1):
    for l in range(7):
     a=j*l/7;d=a+j/7
     p=roof(i,a);q=roof(i,d)
     face([p,q,roof(i+1,d),roof(i+1,a)],4)
     line(p,q,.043,3 if i%4 else 4)
   line(roof(i,0),roof(i+1,0),.092,4)
  line((x-w-.283,y+b+.42,h-.113),(x+w+.283,y+b+.42,h-.113),.151,2)
 for p in [(-10,-13,3.68,2.827),(-1.72,-14.527,3.137,2.68),(6.1,-12.05,3.087,2.711),(12,-16,3.12,2.85)]:home(*p)
 for start,end in [(-13,-2.1),(-.38,12)]:
  for i in range(int((end-start)/.161)):
   X=start+i*.161;Y=-8.761+.059*sin(X*2.7)
   line((X,Y,-.12),(X+rng.uniform(-.041,.049),Y,.85+rng.uniform(-.06,.119)),.037,8 if i%3 else 9)
  for h in [.243,.629]:line((start,-8.67,h),(end,-8.67,h),.05,1)
 for x0 in (-9,-4.02,.561,6.2,10.31):
  z=rng.uniform(3.18,6.2);d=rng.uniform(-.7,.7)
  origin=Vector((x0,-9.825,-.4));tip=origin+Vector((d,0,z))
  line(origin,tip,.196,2,.106)
  for j in range(11):
   a=j*2.4
   p=tip+Vector((1.681*cos(a),1.412*sin(a),rng.uniform(-.297,1.214)))
   line(tip-Vector((d*.32,0,.78)),p,.065,1,.011)
   for i in range(46):
    a=i*2.366;h=rng.uniform(.147,.881)
    u=p+Vector((h*sin(a),h*cos(a),rng.uniform(-.411,.679)-h*.269))
    q=Vector((.107*cos(a),.113*sin(a),.137));w=Vector((.144,-.147,.039))
    face([u-q,u-w,u+q,u+w],10+i%4,True)
 item=add('背江巷陌 · 瓦房和竹篱',geometry('背江巷陌',v,f,idx,mats,sharp))
 return item.name
def tie():
 # One ribbon connects the stationary board to the changing end of the hinged one.
 from mathutils import Quaternion
 for i,root in enumerate([o for o in s.objects if o.name.startswith('梨花板 · 说书')]):
  cords=[o for o in root.children if o.name.startswith('系绳')]
  for o in cords:o.hide_render=True;o.hide_viewport=True
  panels=sorted([o for o in root.children if o.name.startswith('两片')],key=lambda j:-j.location.x)
  top=next(w for w in panels if w.animation_data);bottom=next(w for w in panels if not w.animation_data)
  ad=top.animation_data
  curve=next(c for c in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves if c.data_path=='rotation_euler'and c.array_index==1)
  angles=np.array([curve.evaluate(i)for i in range(1,s.frame_end+1)])
  def pts(theta):
   a=bottom.location+Vector((0,.014,-.094));b=top.location+Quaternion((0,1,0),theta)@Vector((0.,-.017,-.094))
   points=[]
   for n in range(17):
    x=n/16;p=a.lerp(b,x)+Vector((.012*sin(pi*x),.035*sin(2*pi*x),-.064*sin(pi*x)))
    for j in range(6):
     ang=math.tau*j/6
     points.append(tuple(p+.00241*Vector((cos(ang),-cos(2*pi*x)*sin(ang),-sin(ang)*sin(2*pi*x)))))
   return np.asarray(points,'f')
  faces=[]
  for n in range(16):
   for j in range(6):
    u=n*6+j;l=n*6+(j+1)%6;faces.append((u,l,l+6,u+6))
  p=pts(0)
  o=add('系绳 · 随板张合',geometry('穿珠绳',p,faces,[],[fabric('A03828')]),root)
  o['fitted_cloth']=1;o.shape_key_add(name='平垂',from_mix=False)
  for j,(delta,coef) in enumerate([((pts(pi/2)-pts(-pi/2))*.5,np.sin(angles)),((pts(pi)-p)*.5,1-np.cos(angles))]):
   key=o.shape_key_add(name='合拍'+str(j),from_mix=False)
   key.slider_min=-1.;key.data.foreach_set('co',np.array(p+delta,'f').ravel())
   writechannel(key,'value',coef)
def sundown():
 # Tilt from the horizon down to the audience. Keep the rightward boat movement and the same edit points.
 cam=s.camera
 for f in range(1,95):
  s.frame_set(f);t=(f-1)/93
  r=down(clip((t-.028)/.766));q=1-r
  offset=Vector((-.163*q,-.311*q,1.725*q))
  eye=cam.location.copy()+offset
  target=Vector((.127-.106*t,.522,1.223-.14*down(t)))
  target.z+=3.817*q;target.x-=.519*q;target.y+=.923*q
  mot(f,cam,'location',eye);mot(f,cam,'rotation_euler',(target-eye).to_track_quat('-Z','Y').to_euler())
  mot(f,cam.data.dof,'focus_distance',(target-eye).length+3.857*q)
 # Bright solar disk, thin clouds and scattered reflections share the same world direction.
 w=s.world;nt=w.node_tree;N=nt.nodes.new;L=nt.links.new
 bg=nt.nodes.get('Background')
 old=bg.inputs[0].links[0].from_socket
 tc=N('ShaderNodeTexCoord');vec=tc.outputs['Normal']
 def val(x,k,n):
  if isinstance(x,(int,float)):k.inputs[n].default_value=x
  elif isinstance(x,tuple):k.inputs[n].default_value=x
  else:L(x,k.inputs[n])
 def rule(cmd,x,y=0.):
  k=N('ShaderNodeMath');k.operation=cmd;val(x,k,0);val(y,k,1)
  return k.outputs[0]
 def combine(x,y,strength,kind='MIX'):
  q=N('ShaderNodeMixRGB');q.blend_type=kind;val(x,q,1);val(y,q,2);val(strength,q,0);return q.outputs[0]
 def grades(x,cols):
  r=N('ShaderNodeValToRGB');L(x,r.inputs[0]);el=r.color_ramp.elements
  for i,(at,c) in enumerate(cols):
   e=el[i]if i<2 else el.new(at);e.position=at;e.color=(*c,1.)
  return r.outputs[0]
 dot=N('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
 L(vec,dot.inputs[0]);dot.inputs[1].default_value=Vector((-.19,1.,.201)).normalized()
 sep=N('ShaderNodeSeparateXYZ');L(vec,sep.inputs[0]);a=rule('ABSOLUTE',sep.outputs[2])
 b=rule('ABSOLUTE',dot.outputs[1])
 sun=rule('MAXIMUM',rule('SUBTRACT',1.,b),0.)
 scale=N('ShaderNodeVectorMath');scale.operation='MULTIPLY';L(vec,scale.inputs[0]);scale.inputs[1].default_value=(1.,1.,4.035)
 noise=N('ShaderNodeTexNoise');L(scale.outputs[0],noise.inputs[0]);noise.inputs['Scale'].default_value=4.487
 noise.inputs['Detail'].default_value=7.41;noise.inputs['Roughness'].default_value=.591
 cloud=grades(noise.outputs[0],[(.345,(.3,.243,.267)),(.709,(1.41,1.006,.811)),(.48,(.691,.571,.523)),(.572,(1.155,.914,.683))])
 color=grades(a,[(0,(1.219,.586,.231)),(.581,(.136,.171,.255)),(.169,(1.764,.76,.372)),(.268,(.941,.553,.411)),(.427,(.264,.249,.308))])
 scatter=combine(color,cloud,.773,'MULTIPLY')
 glow=rule('DIVIDE',.00743,rule('ADD',sun,.00161))
 glow=rule('ADD',glow,rule('MULTIPLY',rule('LESS_THAN',sun,.000122),64.))
 warm=combine((.0,.0,.0,1),glow,1.)
 value=combine(scatter,combine(warm,(1.,.608,.278,1.),1.,'MULTIPLY'),1.,'ADD')
 what=N('ShaderNodeLightPath')
 weight=rule('MAXIMUM',what.outputs['Is Camera Ray'],rule('MULTIPLY',what.outputs['Is Glossy Ray'],.678))
 L(combine(old,value,weight),bg.inputs[0])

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
 if pl=='bank':
  alms()
  cap()
  tie();sundown()
 if pl in ('bank','journey'):
  river_sail()
  leaves()
 return [bricklane()]if pl=='bank'else[]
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
