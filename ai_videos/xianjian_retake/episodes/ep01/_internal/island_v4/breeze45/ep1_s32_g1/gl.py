# Offline viewport pass of the keyed Blender scene. Shared matrices, shadows, horizon mist and AA.
from pathlib import Path
import os,sys,time,math,json,subprocess,math
base=Path(__file__).resolve().parent;os.chdir(base)
sys.path.insert(0,str(base.parents[2]/'motion_abyss/_internal/runtime'))
import moderngl as gl, numpy as np,cv2
cv2.setNumThreads(2)
data=np.load('geometry.npz');vs=data['vert'];ind=data['ind'];cam=data['cam'];tr=np.load('mats.npy',mmap_mode='r')
ctx=gl.create_standalone_context(require=430)
print(ctx.info['GL_RENDERER'],len(vs),len(ind)//3,flush=True)
vertex='''#version 430
layout(std430,binding=2) readonly buffer World{ vec4 rows[]; };
in vec3 position;
in vec3 normal;
in vec4 mat;
in float oid;
uniform mat4 viewproj;
out vec3 wp;
out vec3 wn;
out vec4 cd;
void main(){
 int i=int(oid)*3;
 vec4 a=rows[i], b=rows[i+1],c=rows[i+2];
 vec4 p=vec4(position,1);
 wp=vec3(dot(a,p),dot(b,p),dot(c,p));
 mat3 m=mat3(a.xyz,b.xyz,c.xyz);
 wn=normalize(inverse(m)*normal);
 cd=mat;
 gl_Position=viewproj*vec4(wp,1);
}'''
frag='''#version 430
in vec3 wp;in vec3 wn;in vec4 cd;
uniform vec3 eye,sun;
uniform float tm;
uniform mat4 lightM;
uniform sampler2DShadow shadowmap;
layout(location=0) out vec4 colour;
float sat(float a){return clamp(a,0.,1.);}
float sunlit(vec3 n){
 vec4 xx=lightM*vec4(wp+n*.028,1.);
 vec3 c=xx.xyz*.5+.5;
 float bound=smoothstep(.43,.49,max(abs(c.x-.5),abs(c.y-.5)));
 if(bound>.99 || c.z>.999 || c.z<.0001)return .78;
 float a=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
  a+=texture(shadowmap,vec3(c.xy+vec2(i,j)*.00053,c.z-.00068));}
 return mix(a*.11111,.78,bound);
}
float strata(vec3 q){
 float p=sin(q.x+.32*cos(q.z))*cos(q.y+sin(q.z*.7));
 return .51*p+.25*sin(2.2*q.x+q.y*.82+q.z*2.)+.15*cos(q.y*3.24+3.84*q.z+p)+.09*sin(6.07*q.x+8.8*q.z);
}
void main(){
 vec3 ray=wp-eye;float d=length(ray);vec3 v=normalize(-ray);
 vec3 n=normalize(wn);if(dot(v,n)<0.)n=-n;
 float dusk=0.0;
 float sh=sunlit(n);
 float k=max(0.,dot(sun,n));
 float rim=pow(1.-max(0.,dot(n,v)),3.3);
 float up=n.z*.5+.5;
 vec3 env=mix(vec3(.285,.351,.405),vec3(.66,.754,.844),up);
 float facet=.81+.22*dot(n,normalize(vec3(-.32,-.64,.25)));
 vec3 albedo=cd.rgb;
 float rock=(1.-smoothstep(.454,.60,cd.x))*smoothstep(1.68,4.6,d);
 float large=strata(wp*vec3(.31,.37,.456));
 float grain=strata(wp*vec3(1.4,1.1,4.5)+vec3(large));
 float daylight=.76+.24*sin(wp.x*.119+wp.z*.08+wp.y*.053+.46*large);
 albedo*=1.+rock*(.157*large+.082*grain);
 vec3 diffuse=albedo*(env*facet*(.93-dusk*.14)+vec3(1.0,.919,.763)*k*(.08+sh*.79)*daylight);
 diffuse+=albedo*rim*.22+vec3(.91,.94,.96)*.055*pow(max(dot(normalize(sun+v),n),0.),32.);
 diffuse+=.065*max(0.,n.z)*sh;
 diffuse+=vec3(.69,.9,1.)*pow(rim,1.4)*.13;
 vec3 cloud=mix(vec3(.721,.84,.934),vec3(.425,.634,.725),dusk);
 float haze=1.-exp(-max(d-3.,0.)*mix(.0132,.016,dusk));
 float wisps=strata(wp*vec3(.073,.099,.17)+vec3(.11*tm,0.,0.));
 float deep=(1.-smoothstep(-34.,3.,wp.z+wisps*6.5))*.89;
 haze=clamp(haze*(.91+.13*wisps)+.15*smoothstep(3.,30.,d)*(1.-smoothstep(3.,13.,wp.z+wisps*7.5)),0.,1.);
 cloud=mix(cloud,vec3(.91,.862,.746),.26*(1.-dusk)*daylight);
 diffuse*=mix(1.,.84+.21*daylight,rock);
 
 float mist=1.-(1.-haze)*(1.-deep);
 vec3 rgb=mix(diffuse,cloud,mist);
 if(cd.w>.0)rgb=cd.rgb*(.83+cd.w*.47);
 float s=pow(sat(dot(normalize(ray),vec3(.737,.57,.3))),8.);
 rgb+=vec3(.184,.124,.074)*s*haze;
 float blast=sin(3.14159*clamp((tm-16.04)*3.5,0.,1.));
 rgb+=vec3(.17,.11,.21)*blast*exp(-length(wp-vec3(174,1,12))*.19);
 colour=vec4(rgb,cd.w);
}'''
fsvert='''#version 430
out vec2 uv;
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,0,1);}'''
fsfrag='''#version 430
in vec2 uv;out vec4 outputColour;
uniform sampler2D albedo,depth;
uniform vec2 pixel;
uniform vec3 rightv,upv,fw,camera;uniform float cycle;
uniform float lens,tm;
float metres(vec2 p){float d=texture(depth,p).x;return .06 / (1.-d*(1.-.06/380.));}
void main(){
 vec3 v=normalize(fw+rightv*(uv.x-.5)*36./lens+upv*(uv.y-.5)*20.25/lens);
 vec3 c=texture(albedo,uv).rgb;
 float d=metres(uv);
 if(d>364.){
  c=mix(vec3(.924,.948,.954),vec3(.35,.559,.716),smoothstep(-.14,.56,v.z));
  c+=vec3(.33,.26,.19)*pow(max(dot(v,normalize(vec3(.68,.71,.22))),0.),45.);
 }else{
  float occ=0.,line=0.;vec3 glow=vec3(0.);
  float radius=clamp(145./d,4.,43.);
  for(int i=0;i<14;i++){
   float a=float(i)*2.39996;
   vec2 ds=vec2(cos(a),sin(a))*pixel;
   float r=1.+radius*(float(i)/14.);
   float diff=d-metres(uv+ds*r);
   float z=diff/max(.001,d*r*pixel.x);
   occ+=smoothstep(.54,2.,z)*(1.-smoothstep(3.,13.,z));
   if(i<5){float dd=d-metres(uv+ds*1.5);line+=smoothstep(.009,.031,dd/d);}
   vec4 l=texture(albedo,uv+ds*(1.+float(i)*.99));glow+=l.rgb*l.a;
  }
  c*=1.-.38*(occ/14.)-.042*clamp(line*.44,0.,1.);
  c+=.025*glow;
 }

 if(cycle>0. && cycle<7.3){
  float amt=smoothstep(0.,2.94,cycle)*(1.-smoothstep(5.31,7.29,cycle));
  vec3 centre=vec3(3.60-2.83*smoothstep(3.02,5.64,cycle),.08-.19*amt,0.);
  float along=dot(centre-camera,v);
  float energy=0.;
  for(int j=0;j<34;j++){
   float t0=along-1.22+float(j)*.075;
   if(t0*dot(v,fw)>=d) break;
   vec3 p=camera+v*t0-centre;
   float h=p.z/(.12+2.2*amt);
   if(h>1.0||h<0.)continue;
   float radius=length(p.xy);
   float phi=atan(p.y,p.x)+7.*h-5.67*cycle;
   float band=pow(.5+.5*cos(4.*phi),5.);
   float r=(.16+.42*h+.075*sin(phi+2.*cycle)+.52*exp(-20.*h))*amt;
   float edge=exp(-abs(radius-r)*13.);
   energy+=amt*(.02+.11*band)*edge*(1.-smoothstep(.68,1.,h));
  }
  c+=vec3(.24,.8,.92)*energy;
  float push=smoothstep(3.3,4.85,cycle)*(1.-smoothstep(4.85,5.67,cycle));
  c+=push*vec3(.075,.129,.138)*exp(-5.*length(uv-vec2(.39,.48)));
 }
 float a=length(uv*2.-1.); c*=1.-.122*smoothstep(.57,1.46,a);
 c=mix(c,vec3(.687,.836,.907),0.0);
 c=pow(clamp(c,vec3(.001),vec3(1.)),vec3(.792));
 outputColour=vec4(c,1.);
}'''
prog=ctx.program(vertex_shader=vertex,fragment_shader=frag)
sha=ctx.program(vertex_shader=vertex,fragment_shader='#version 430\nvoid main(){}')
post=ctx.program(vertex_shader=fsvert,fragment_shader=fsfrag)
vb=ctx.buffer(vs.tobytes());ib=ctx.buffer(ind.tobytes());mats=ctx.buffer(reserve=tr[0].nbytes,dynamic=True);mats.bind_to_storage_buffer(2)
main=ctx.vertex_array(prog,[(vb,'3f 3f 4f 1f','position','normal','mat','oid')],ib)
shadow=ctx.vertex_array(sha,[(vb,'3f 28x 1f','position','oid')],ib)
screen=ctx.vertex_array(post,[])
def uni(m):
 return m/max(.00001,np.linalg.norm(m))
def view(p,f,r,u):
 v=np.eye(4);v[:3,:3]=np.array([r,u,-f]);v[:3,3]=-v[:3,:3]@p;return v
def setmat(p,name,m):p[name].write(np.asarray(m.T,'f4').tobytes())
sun=uni(np.array([-.43,-.51,.756]));prog['sun'].value=tuple(sun)
prog['shadowmap']=0;post['depth']=1;post['albedo']=2
def init(W,H):
 global dst,col,dep,fbo,out,sz
 sz=(W,H)
 col=ctx.texture(sz,4,dtype='f2');dep=ctx.depth_texture(sz)
 dep.compare_func='';dep.filter=(gl.NEAREST,gl.NEAREST)
 for tx in [dep,col]:tx.repeat_x=False;tx.repeat_y=False
 fbo=ctx.framebuffer([col],dep)
 out=ctx.texture(sz,3);dst=ctx.framebuffer([out])
 post['pixel'].value=(1/W,1/H)
shad=ctx.depth_texture((2048,2048));shad.compare_func='<=';shad.repeat_x=shad.repeat_y=False
lamp=ctx.framebuffer([],shad)
def render(idx,delta=0):
 idx=int(idx);row=cam[idx];t=(idx+delta)/24
 poses=tr[idx]
 if delta and 0<idx<len(tr)-1:
  j=idx+1 if delta>0 else idx-1
  u=abs(delta)
  row=row*(1-u)+cam[j]*u
  diff=tr[j]-poses
  valid=(np.abs(diff[:,:,3]).max(axis=1)<3.) & (np.any(tr[j],axis=(1,2))) & np.any(poses,axis=(1,2))
  poses=poses+u*diff*valid[:,None,None]

 p=row[:3];a=row[3:6];f=uni(a-p);r=uni(np.cross(f,[0,0,1]));u=np.cross(r,f);l=row[6];rot=row[7];rr=r*math.cos(rot)+u*math.sin(rot);uu=u*math.cos(rot)-r*math.sin(rot)
 n=.06;far=380.;c=l/18
 persp=np.array([[c,0,0,0],[0,c*16/9,0,0],[0,0,-(far+n)/(far-n),-2*n*far/(far-n)],[0,0,-1,0]])
 proj=persp@view(p,f,rr,uu)
 rr0=uni(np.cross(-sun,[0,0,1]));u0=np.cross(rr0,-sun)
 center=row[8:11]if not 8.16<t<10.57 else a
 scale=16 if 3.<t<29.64 else 6.3
 light=np.diag([1/scale,1/scale,1/77.,1])@view(center,-sun,rr0,u0)
 mats.write(poses.tobytes())
 ctx.enable(gl.DEPTH_TEST)
 lamp.use();lamp.clear(depth=1.0);setmat(sha,'viewproj',light);shadow.render()
 fbo.use();fbo.clear(.39,.63,.73,0,depth=1.0)
 setmat(prog,'viewproj',proj);setmat(prog,'lightM',light)
 prog['eye'].value=tuple(p);prog['tm'].value=t;shad.use(0)
 main.render()
 ctx.disable(gl.DEPTH_TEST)
 dst.use();col.use(2);dep.use(1)
 post['camera'].value=tuple(p);post['cycle'].value=t-60.0;post['lens'].value=l;post['rightv'].value=tuple(rr);post['upv'].value=tuple(uu);post['fw'].value=tuple(f)
 screen.render(mode=gl.TRIANGLES,vertices=3)
 return np.frombuffer(dst.read(components=3,alignment=1),np.uint8).reshape(sz[1],sz[0],3)[::-1]
def test(name,ts,cols=4,width=296):
 init(704,396)
 alist=[];h=round(width*9/16)
 for t in ts:
  a=cv2.resize(render(round(t*24)),(width,h),interpolation=cv2.INTER_AREA)
  cv2.putText(a,str(t),(6,h-7),cv2.FONT_HERSHEY_SIMPLEX,.5,(251,230,84),1,cv2.LINE_AA)
  alist.append(a)
 while len(alist)%cols:alist.append(alist[-1]*0)
 out0=np.concatenate([np.concatenate(alist[k:k+cols],axis=1) for k in range(0,len(alist),cols)],axis=0)
 cv2.imwrite(name+'.jpg',out0[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':
 st=time.time()
 if sys.argv[1]=='test':test(sys.argv[2],list(map(float,sys.argv[3:])))
 elif sys.argv[1]=='frames':
  init(1280,720)
  (base/'frames').mkdir(exist_ok=True)
  for idx in range(int(sys.argv[2]),int(sys.argv[3])):
   im=render(idx)
   cv2.imwrite('frames/s%04d.jpg'%idx,cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,97])
   if idx%60==0:print(idx,round(time.time()-st,1),flush=True)
 elif sys.argv[1]=='one':
  init(1280,720);im=render(round(float(sys.argv[2])*24));cv2.imwrite('one.jpg',im[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,97])
 print(round(time.time()-st,2),'secs',flush=True)

