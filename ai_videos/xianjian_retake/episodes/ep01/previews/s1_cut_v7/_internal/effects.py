import sys,math,os,subprocess,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'gl'))
import moderngl as gl
import numpy as np
from PIL import Image
from math import sin,cos,pi
from fxplate5 import plate,work,teach,dream
from editor5 import runff
dst=work/'renderfx';dst.mkdir(exist_ok=True)
W,H=1280,720
c=gl.create_standalone_context(require=330)
quad="""#version 330
out vec2 uv;
void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,0.,1.);}
"""
lib="""
float sat(float a){return clamp(a,0.,1.);}
float h(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0)),f.x),mix(h(i+vec2(0,1.)),h(i+1.),f.x),f.y);}
float fb(vec2 p){float a=.5,v=0.;for(int i=0;i<5;i++){v+=a*n(p);a*=.51;p=mat2(1.62,1.21,-1.21,1.62)*p+12.1;}return v;}
float ga(float a,float w){return exp(-a*a/(w*w));}
"""
def flat(s):
 prog=c.program(vertex_shader=quad,fragment_shader='#version 330\nin vec2 uv;out vec4 frag;\n'+lib+s)
 return prog,c.vertex_array(prog,[])
bg,plane=flat("""
uniform sampler2D photo;uniform float t;uniform int kind;
void main(){
 vec2 p=(uv-.5)*vec2(3.55555,2.);
 vec3 base=texture(photo,uv).rgb;
 float fog=fb(p*vec2(1.9,3.7)+vec2(.36*t,.03*t));
 vec3 l=base;
 if(kind==0){
 float cloud=fb(p*vec2(1.88,7.)-vec2(t*.138,.0));
 l+=vec3(.13,.31,.36)*ga(p.y+.38,.28)*smoothstep(.26,.95,fog);
 l+=vec3(.16,.33,.52)*cloud*ga(p.y-.44,.27)*.19;
 float explode=ga(t-14.05,.16)+ga(t-21.32,.26);
 l+=vec3(.23,.64,1.)*explode*ga(p.y+.42,.5);
 float q=smoothstep(9.9,11.8,t)*(1.-smoothstep(24.9,25.75,t));
 float flick=sin(p.y*130.+cloud*45.)*.5+.5;
 l+=vec3(.12,.5,.92)*q*ga(p.x+(.5-cloud)*.69,.32)*ga(p.y+.69,.24)*(.18+.28*flick);
 }else if(kind<=2){
 vec2 a=p-vec2(0.,.25);float d=length(a);
 float f=fb(a*(3.1+d)-vec2(0.,.49*t));
 vec3 hue=kind==1?vec3(.28,.83,.94):vec3(1.,.075,.02);
 float pulse=ga(t-.52,.06)+ga(t-.67,.055)+ga(t-2.77,.13)+ga(t-6.68,.09)+ga(t-7.61,.08);
 l*=.81+fog*.38+pulse*.83;l+=hue*ga(f-.86,.21)*(.19+float(kind==2)*.09)*d;
 for(int i=0;i<3;i++){float k=float(i);float v=1.-uv.y;
 float path=.23+.45*k+.23*(v-.4)+.18*(fb(vec2(v*6.,k+floor(t*12.)))-.5)+.03*n(vec2(v*115.,t*20.));
 l+=hue*pulse*ga(v-.32,.31)*(.65*ga(uv.x-path,.005)+1.8*ga(uv.x-path,.0011));
 }
 }else{
 l+=vec3(.14,.41,.40)*ga(p.y+.62,.33)*smoothstep(.48,.95,fog);
 }
 frag=vec4(l,1);
}""")
# Steel, fire-gilded bronze and twisted grip
metal=c.program(vertex_shader="""#version 330
in vec3 pos;in vec3 norm;in float mat;uniform mat4 model;
out vec3 N;out vec3 P;out vec3 L;flat out int M;
void main(){P=(model*vec4(pos,1.)).xyz;N=normalize(mat3(model)*norm);L=pos;M=int(mat);
gl_Position=vec4(P.x*.5625,P.y,-P.z*.17,1.-P.z/3.9);}""",fragment_shader="""#version 330
in vec3 N;in vec3 P;in vec3 L;flat in int M;out vec4 color;uniform float energy;uniform float time;
void main(){
vec3 V=normalize(vec3(0,0,3.9)-P),R=reflect(-V,normalize(N));
float spec=pow(abs(dot(R,normalize(vec3(-.6,.9,1)))),9.);
float streak=pow(abs(cos(R.y*7.+R.x*2.3+L.y*1.3+time*1.1)),17.);
float rim=pow(1.-abs(dot(V,N)),3.);
vec3 shade=vec3(.11,.18,.24)+vec3(.6,.73,.79)*(.19+spec+streak*.68+.27*R.y)+rim*.33;
vec3 cyan=vec3(.19,1.03,1.8);
if(M==0){
 shade+=energy*cyan*(.32+.74*smoothstep(.014,.024,abs(L.x))+.33*exp(-abs(L.x)*820.));
 shade+=vec3(1.9)*exp(-pow((L.y-.41*sin(time*3.7))*16.,2.));
}else if(M==1)shade=shade*vec3(1.32,.81,.30)+vec3(.17,.067,.01);
else if(M==2)shade=shade*vec3(.24,.08,.054)*(.72+.5*sin(L.y*365.));
else if(M==3)shade=vec3(.04,.56,.56)+cyan*energy;
else if(M==4)shade=vec3(.63,.075,.021)+.15*shade;
else shade=vec3(.45,1.4,2.)*energy;
color=vec4(shade,1.);
}""")
def sword():
 verts=[]
 def tri(a,b,d,m):
  v=np.cross(np.subtract(b,a),np.subtract(d,a));v/=max(1e-12,np.linalg.norm(v))
  for x in (a,b,d):verts.append([*x,*v,m])
 def stack(rings,m,N=14):
  for (x,y,w,d),(X,Y,W,D) in zip(rings,rings[1:]):
   for j in range(N):
    v=2*pi*j/N;u=2*pi*(j+1)/N
    A=[x+w*cos(v),y,d*sin(v)];B=[x+w*cos(u),y,d*sin(u)];C=[X+W*cos(v),Y,D*sin(v)];E=[X+W*cos(u),Y,D*sin(u)]
    tri(A,B,C,m);tri(B,E,C,m)
 def band(y,radii,m=1):
  stack([(0.,float(y+j),float(w),float(d))for j,w,d in radii],m)
 stack([(0.,-.24,.037,.011),(0.,.06,.0315,.009),(0.,.395,.024,.007),(0.,.47,.014,.005),(0.,.522,.0005,.0003)],0,4)
 band(-.36,[(-.107,.015,.015),(.1,.015,.015)],2)
 for y in [-.448,-.432,-.286,-.273,-.31,-.41]:
  band(y,[(-.004,.015,.015),(0,.019,.019),(.004,.015,.015)])
 band(-.48,[(-.024,.002,.002),(-.021,.031,.02),(-.013,.037,.024),(.006,.033,.021),(.017,.018,.014),(.022,.016,.016)])
 band(-.243,[(-.028,.02,.017),(-.011,.048,.021),(.005,.057,.024),(.029,.036,.013),(.053,.014,.011),(.062,0,0)])
 for sign in (-1,1):
  stack([(sign*x,y,w,d)for x,y,w,d in [(0.,-.266,.02,.016),(.052,-.25,.044,.018),(.064,-.24,.044,.017),(.083,-.232,.022,.016),(.092,-.208,.01,.007),(.099,-.197,0,0)]],1)
 band(-.237,[(-.014,.001,.022),(-.006,.012,.027),(0,.016,.028),(.011,.012,.027),(.026,.001,.014)],3)
 band(-.515,[(-.025,.003,.003),(-.012,.008,.009),(0,.006,.006),(.016,.004,.004)],4)
 return np.array(verts,'f4')
vb=c.buffer(sword().tobytes());mesh=c.vertex_array(metal,[(vb,'3f 3f 1f','pos','norm','mat')])
points=c.program(vertex_shader="""#version 330
in vec3 xyz;in vec3 rgb;in float radius;out vec3 col;
void main(){float d=max(.15,1.-xyz.z/3.9);gl_Position=vec4(.5625*xyz.x,xyz.y,-.17*xyz.z,d);gl_PointSize=radius/d;col=rgb;}""",
fragment_shader="""#version 330
in vec3 col;out vec4 pixel;void main(){vec2 u=gl_PointCoord*2.-1.;float s=dot(u,u);pixel=vec4(col*exp(-5.*s),1);}""")
dust=c.buffer(reserve=7*4*130000,dynamic=True)
sprites=c.vertex_array(points,[(dust,'3f 3f 1f','xyz','rgb','radius')])
blur,blit=flat("""
uniform sampler2D frame;uniform vec2 dir;uniform int highpass;
void main(){vec3 v=vec3(0);float w=0;for(int i=-6;i<=6;i++){
float x=float(i);float a=exp(-x*x*.075);vec3 tex=texture(frame,uv+x*dir).rgb;
if(highpass==1)tex=max(tex-vec3(.53),vec3(0));
v+=tex*a;w+=a;}frag=vec4(v/w,1.);}""")
fin,final=flat("""
uniform sampler2D frame,bloom,haze;uniform float t,flash;
void main(){vec3 x=texture(frame,uv).rgb;
x+=texture(bloom,uv).rgb*.65+texture(haze,uv).rgb*.74;
x+=vec3(.63,.91,1.)*flash;x*=1.03-.525*dot(uv-.5,uv-.5);
x=min(vec3(.77),x)+.23*(1.-exp(-max(x-.77,vec3(0))*3.7));
x+=(h(uv*vec2(1280.,720.)+t)-.5)*.019;
frag=vec4(x,1.);}""")
def buf(w,h,depth=False,typ='f2'):
 tx=c.texture((w,h),4,dtype=typ);tx.repeat_x=False;tx.repeat_y=False
 return c.framebuffer([tx],c.depth_renderbuffer((w,h))if depth else None),tx
fb,col=buf(W,H,True);br1,tx1=buf(W//3,H//3);br2,tx2=buf(W//3,H//3);br3,tx3=buf(W//6,H//6);br4,tx4=buf(W//6,H//6)
out,txend=buf(W,H,typ='f1')
for i,k in enumerate(['frame','bloom','haze']):fin[k]=i
def screen(obj):obj.render(mode=gl.TRIANGLES,vertices=3)
def finish(t,flash):
 c.disable(gl.DEPTH_TEST|gl.BLEND)
 for i,(target,tex,vec)in enumerate([(br1,col,(2/W,0)),(br2,tx1,(0,2/H)),(br3,tx2,(9/W,0)),(br4,tx3,(0,9/H))]):
  target.use();tex.use(0);blur['dir']=vec;blur['highpass']=int(i==0);screen(blit)
 out.use();col.use(0);tx2.use(1);tx4.use(2);fin['t']=t;fin['flash']=flash;screen(final)
 return np.frombuffer(out.read(components=3,alignment=1),np.uint8).reshape(H,W,3)[::-1].tobytes()
def rz(a):return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def ry(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def rx(a):return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def bell(x,w):return np.exp(-(x/w)**2)
def smooth(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def mix(a,b,u):return a+(b-a)*smooth(u)
rng=np.random.default_rng(878)
r=rng.random((38000,6));s=r[:1850];layers=[]
ice=np.array([.11,.65,1.55]);aqua=np.array([.23,1.,1.12]);gold=np.array([1.12,.56,.15]);red=np.array([1.5,.087,.008])
def cloud(x,y,z,color,force,size):
 x,y,z,force,size=np.broadcast_arrays(x,y,z,force,size)
 layers.append(np.column_stack((x,y,z,force.reshape(-1,1)*color,size)))
def blade(pos,rot,scale,energy,t,halo=True):
 transform=np.eye(4);transform[:3,:3]=rot*scale;transform[:3,3]=pos
 metal['model'].write(transform.T.astype('f4').tobytes());metal['time']=t;metal['energy']=energy
 mesh.render()
 if halo:
  axis=rot[:,1];q=np.linspace(-.215,.52,109)
  v=pos+q[:,None]*axis*scale
  cloud(*v.T,ice,energy*.039*scale,16+16*scale)
  cloud(*v[-1:],ice,energy*1.6,18) if False else None
  cloud(*v[-1],ice,energy*.74,42*scale)
  cloud(*(pos-.24*axis*scale),aqua,.7*energy,23*scale)
def sweep(t,y,rad,k,inten,clr=ice,center=0,ell=.23,arc=6.2):
 if inten<.001:return
 q=np.linspace(0,1,1270);u=t*k-q*arc
 for j in range(3):
  a=u+.042*j;r0=rad*(1+.016*j+.036*np.sin(u*3+t+j*.4)*q)
  cloud(center+np.cos(a)*r0,y+ell*np.sin(a)*r0+.072*np.sin(u*2+t+j*.4)*q,np.sin(a)*r0+.07,clr,inten*(1-q)**1.4*(.225 if j==1 else .08),([13,4,7][j]))
 u=t*k-s[:,0]*arc;w=rad*(1+.14*s[:,2]*s[:,0])
 cloud(center+w*np.cos(u),y+w*ell*np.sin(u)+(s[:,3]-.5)*.31*s[:,0],w*np.sin(u),clr,(1-s[:,0])**2*s[:,4]*inten*.88,1+s[:,1]*5)
def burst(t,n,x,y,z,sign,power):
 if not 0<=t<1.2:return
 f=r[2000+n*110:2110+n*110];a=f[:,0]*2*pi;d=t*(f[:,1]+.18)*power
 cloud(x+d*np.cos(a),y+sign*(d*(f[:,2]+.24)*1.8-t*t*1.6),z+d*np.sin(a),aqua if n%3 else gold,1.65*(1-t/1.2)**2*f[:,3],1+f[:,4]*6)
def fall(t):
 u=t-10
 if t<17.5:
  size=mix(.12,1.41,u/1.65)-.65*smooth((u-2.18)/1.4)
  if u>4.38:size=.76+.41*smooth((u-4.38)/1.35)
  offset=0 if u<2.45 else sin((u-2.45)*3.24)*.69*bell(u-3.4,.88)
  y=mix(1.4,.16,(u-.1)/1.21)+.086*sin(u*3)-.27*bell(u-3.6,.33)
  pos=np.array([offset,y,.12+sin(u*1.36)*.44])
  rot=rz(3.14+.12*sin(3*u)+2*pi*smooth((u-2.1)/1.96))*rx(.18*sin(u*2.4))*ry(2.01*u)
  e=.19+.6*bell(u-3.8,.44)+.3*bell(u-1.4,.52)
  blade(pos,rot,size,e,t)
  sweep(t,-.505,.14+.93*smooth(u/2),-4.6,1.23*bell(u-2.85,1.32))
  sweep(t,-.32,1.26,5.9,.77*bell(u-3.44,.64),aqua,ell=.33)
  for m in range(7):
   up=np.linspace(0,1,270);bend=(m-3)*.106
   cloud(bend+up**2*.12*np.sin(3*up+t+m),-.51+up*1.69,0*up,ice,bell(u-4.02-.025*m,.19)*(.82-up*.76),14)
  for m in range(12):burst(u-3.76-.033*m,m,(m-5.5)*.05,-.49,0,1,1.2)
  if u>5.28:
   for n in range(12):
    d=(n+1)*.094;v=smooth((u-5.23-d)/.9)
    if v<.025:continue
    a=2*pi*n/12+t*.69;blade(np.array([cos(a)*.98*v,.14+.2*v+sin(a)*.16,sin(a)*.84*v]),rz(pi)*ry(a),.48*v,1.2,t)
 elif t>=18.65:
  for i in range(16):
   a=2*pi*i/16+.73*(t-18.65)-.71*smooth((t-20.2)/1.6)
   delay=((i*7)%16)*.068
   rel=t-20.35-delay;impact=rel-.5
   z=.92*sin(a);x=1.02*cos(a)
   y=mix(.43+z*.18,-.424-z*.088,rel/.5)
   scale=.48*(1.-smooth((t-22.53-delay)/.65))
   if scale>.002:
    blade(np.array([x,y,z]),rz(pi)*ry(.9*t+a),scale,1.08,t)
    q=np.linspace(0,1,61)
    cloud(x+q*.016,y+q*.96,z+q*.01,ice,bell(impact+.085,.15)*(1.-q)*.68,16)
   burst(impact,i,x,-.59-z*.094,z,1,.68)
  sweep(t,.405,1.08,3.2,1.18*bell(t-19.66,1.03),aqua,ell=.18)
  sweep(t,-.54,1.086,-5.2,1.16*bell(t-21.88,1.05),ice,ell=-.09)
  if t>=22.6:
   b=smooth((t-22.6)/.66);pos=np.array([-.025,-.15+.47*b+.05*sin(t*5),.8*cos(t*1.39)])
   rot=rz(pi+pi*smooth((t-23.6)/1.23))*ry(t*2.3)
   blade(pos,rot,b*(1.12+.14*sin(4*t)),.32+.71*bell(t-23.42,.5),t)
   sweep(t,.05,.82,4.3,bell(t-23.64,.63),gold,ell=.47)
def chase(t):
 if t<3.35:
  size=.62+.72*smooth(t/2.25)
  pos=np.array([mix(-1.72,.43,t/2.4),.33*sin(2.43*t)-.09,1.35*sin((t-1.4)*1.93)])
  if t>2.48:pos[1]-=smooth((t-2.48)/.86)*1.47
  rot=rz(-1.32-.55*t+1.17*sin(t*2.41))*rx(.42+.71*sin(t*2.4))*ry(t*3)
  blade(pos,rot,size,.31,t)
  for j in range(2):
   q=np.linspace(0,1,620);a=t-q*.66
   cloud(pos[0]-q*1.52,pos[1]+q*.26*np.sin(a*5+j*.78),pos[2]-q*.7,ice,.11*(1-q)**2,5+j*14)
 elif t>=5:
  v=t-5;drop=smooth((v-2.52)/.66)
  pos=np.array([.035*sin(v*8),.12-.21*sin(v*1.92)-drop*1.77,.21*sin(3*v)])
  rot=rz(2.47+.43*sin(3.46*v)+drop*2.48)*ry(v*2.7)
  blade(pos,rot,1.25,.19+.65*bell(v-1.88,.2),t)
  for j in range(4):
   sweep(t,pos[1]+(j-1.5)*.14,mix(1.48,.17,(v-.16*j)/1.56),(-1 if j%2 else 1)*(3.7+j*.3),smooth((v-.12*j)/.38)*(1.-drop),red,center=pos[0],ell=.31*(-1)**j)
  for j in range(7):burst(v-1.67-.049*j,j,0,.05,0,1 if j%2 else -1,1.05)
def loadtx(k):
 f=dst/(k+'.rgb')
 if not f.exists():runff('-i',plate(k),'-vf',f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},vflip,format=rgb24','-frames:v',1,'-f','rawvideo',f)
 tx=c.texture((W,H),3,f.read_bytes());tx.repeat_x=tx.repeat_y=False;return tx
textures={}
def render(k,t,kind):
 layers.clear();fb.use();fb.clear(depth=1.);c.disable(gl.DEPTH_TEST|gl.BLEND)
 if k not in textures:textures[k]=loadtx(k)
 textures[k].use(0);bg['t']=t;bg['kind']=kind;screen(plane)
 c.enable(gl.DEPTH_TEST)
 if kind in [1,2]:chase(t)
 if kind==0 and t>=10:fall(t)
 flash=0.
 if kind==0:
  flash=.56*bell(t-14.11,.09)+.23*bell(t-21.46,.16)+.27*bell(t-23.42,.084)
 if kind in [1,2]:flash=.44*bell(t-3.24,.058)+.37*bell(t-6.92,.09)
 f=r[18000:19700];q=(f[:,1]+t*(.025 if kind==0 else .21)*(f[:,2]+.3))%1.
 cloud(4*(f[:,0]-.5)+.06*np.cos(f[:,2]*48.+t),q*2.3-1.15,3*f[:,4]-1.5,gold if kind==2 else ice,.41*f[:,3]**3*(1.-(q*2-1)**4),1.1+3.7*f[:,5]**3)
 c.enable(gl.BLEND|gl.PROGRAM_POINT_SIZE);c.disable(gl.DEPTH_TEST);c.blend_func=gl.ONE,gl.ONE
 values=np.concatenate(layers).astype('f4');dust.write(values.tobytes());sprites.render(mode=gl.POINTS,vertices=len(values))
 return finish(t,flash)
spans=[('rising','night',4.625,6.75,0),('duel','night',10,17.5,0),('formation','night',18.75,25.75,0),('deep','abyss',0,3.25,1),('bind','dusk',5,8.25,2)]
def go(k,plate0,t0,t1,kind):
 filename=dst/(k+'.mp4')
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','13','-threads','5','-g','24',str(filename)]
 pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for frame in range(round(t0*24),round(t1*24)):
  pr.stdin.write(render(plate0,frame/24,kind))
 pr.stdin.close();assert pr.wait()==0
 print(k,filename.stat().st_size,flush=True)
if __name__=='__main__':
 print(c.info['GL_RENDERER'],flush=True)
 if 'test'in sys.argv:
  for n,t in enumerate([10.76,12.2,13.3,14.08,17.2,19.45,21.24,22.24,24.23,.8,1.9,6.86]):
   tp=0 if n<9 else 1 if t<4 else 2
   pix=render(['night','abyss','dusk'][tp],t,tp)
   (dst/f's{n}.rgb').write_bytes(pix)
   runff('-f','rawvideo','-pixel_format','rgb24','-video_size','1280x720','-i',dst/f's{n}.rgb','-frames:v','1',dst/f's{n}.png')
 else:
  for span in spans:go(*span)

