from geo import *
import moderngl as gl
import time as clock, sys
import cv2
from PIL import Image

QUAD="""#version 430
out vec2 u;
void main(){
 u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(u*2.-1.,0.,1.);
}
"""
SHADOW="""#version 430 core
layout(location=0) in vec3 pos;
layout(location=4) in vec4 props;
layout(std430,binding=0) readonly buffer Pose { mat4 obj[]; };
uniform mat4 lv;
void main(){gl_Position=lv*obj[int(props.y+.5)]*vec4(pos,1.);}
"""
BLUR="""#version 430
in vec2 u;
uniform sampler2D src;
out vec4 color;
uniform vec2 dir;
uniform int passN;
void main(){
 vec3 o=vec3(0.);
 for(int i=-5;i<=5;++i){
    float s=float(i);
    vec3 p=texture(src,u+dir*s).rgb;
    if(passN==0)p=max(p-vec3(.76,.735,.695),vec3(0.));
    o+=p*exp(-s*s*.085)*.168;
 }
 color=vec4(o,1.);
}
"""
FINISH="""#version 430
in vec2 u;
uniform sampler2D scene,depth,normal,bloom,rng;
uniform mat4 inverseVP,lv;
uniform sampler2DShadow depthSun;
uniform vec3 eye,sun;
uniform float focus,aperture,time,burst;
uniform vec2 rad;
uniform int demo;
out vec4 result;
float sat(float v){return clamp(v,0.,1.);}
float noise(vec2 p){return texture(rng,p*(1./256.)).r;}
float zeye(float z){return .08*110./(110.-z*(110.-.08));}
float lin(vec2 p){return zeye(texture(depth,p).r);}
vec3 shaft(vec3 p,vec3 dir,float d){
   float ds=min(24.,d)/22.;
   vec3 wp=eye+dir*ds*(.5+.93*(noise(gl_FragCoord.xy)-.5));
   vec3 stepW=dir*ds;
   float glow=0.;
   for(int k=0;k<22;k++){
     vec3 pos=(lv*vec4(wp,1.)).xyz*.5+.5;
     float light=texture(depthSun,pos);
     vec2 g=wp.xz-sun.xz*wp.y/sun.y;
     float x=noise(.64*g+1.);
     float r=pow(smoothstep(.49,.82,x),2.);
     float sp=smoothstep(.0,1.35,wp.y)*(.35+.65*smoothstep(-2.,2.,-wp.z));
     glow+=ds*sp*max(light,.46)*(.004+.067*r+.041*smoothstep(.53,.92,noise(g*2.62))*(r+.18));
     wp+=stepW;
   }
   float hot=pow(sat(dot(dir,sun)),2.);
   return glow*vec3(1.,.862,.506)*(.67+hot*2.1);
}
void main(){
 float dep=texture(depth,u).r;
 float d=zeye(dep);
 vec4 attr=texture(normal,u);
 float mask=attr.a;
 vec3 nor=attr.xyz*2.-1.;
 vec3 rgb=texture(scene,u).rgb;
 float range=min(1.,max(0.,abs(d-focus)-.634)*aperture/d*(mask>.4?.91:1.51));
 float edge=0.,ao=0.;
 vec2 off=vec2(1.,0.);
 for(int k=0;k<8;k++){
    vec2 coord=u+off*rad*(1.18+mask*.34);
    float z=lin(coord);
    vec4 other=texture(normal,coord);
    float ink=smoothstep(.005,.031,(z-d)/d);
    edge+=ink*(.72+.28*mask)+smoothstep(.66,1.24,length((attr.xyz-other.xyz)*2.))*.24;
    float z2=lin(u+off*rad*(8.+.5*k));
    float diff=d-z2;
    ao+=smoothstep(.02,.12,diff)*(1.-smoothstep(.12,.53,diff));
    off=mat2(.7071068,.7071068,-.7071068,.7071068)*off;
 }
 vec3 ink=mask>.4?vec3(.064,.046,.074):vec3(.018,.047,.048);
 float q=(mask>.4?.65:.27)*sat(edge*.33)*(1.-range);
 rgb=mix(rgb,ink,q);
 rgb*=1.-(mask>.4?.034:.029)*ao;
 if(range>.036){
    vec2 v=vec2(.5,0.);
    float tot=1.;
    for(int k=0;k<16;k++){
       vec2 p=u+rad*v*sqrt(k+1.)*range*min(8.,.0037/rad.x+1.8);
       float z=lin(p);
       float s=smoothstep(d-.88,d-.06,z);
       rgb+=texture(scene,p).rgb*s;
       tot+=s;
       v=mat2(-.73737,.67549,-.67549,-.73737)*v;
    }
    rgb/=tot;
 }
 vec4 w=inverseVP*vec4(u*2.-1.,dep*2.-1.,1.);
 vec3 p=w.xyz/w.w;
 vec3 dir=normalize(p-eye);
 rgb+=shaft(p,dir,length(p-eye))*(1.-mask*.8);
 rgb+=texture(bloom,u).rgb*.69;
 rgb+=vec3(.174,.113,.056)*smoothstep(.26,.96,u.y)*(.9-.67*u.x)*(.86-.57*mask);
 float speed=smoothstep(12.36,12.903,time)*(1.-smoothstep(13.756,14.12,time));
 float cool=smoothstep(9.681,11.327,time)*(1.-smoothstep(12.03,12.75,time));
 rgb*=mix(vec3(1.),vec3(.76,.9,1.06),cool*(1.-.74*mask));
 rgb*=mix(vec3(1.),vec3(.664,.771,.913),speed*(1.-.927*mask));
 rgb+=speed*vec3(.14,.271,.365)*smoothstep(.15,1.,u.y)*(.08+max(.0,dot(dir,sun)))*(1.-mask);
 vec2 t=(u-.5)*vec2(1.11,.99);
 rgb*=1.-(.404+.334*speed)*dot(t,t);
 rgb*=1.037;
 rgb=(rgb-.34)*1.066+.34;
 float grey=dot(rgb,vec3(.224,.682,.094));
 rgb=mix(vec3(grey),rgb,1.012+.081*mask);
 rgb=mix(rgb,vec3(.04,.068,.085),.082*(1.-sat(grey*2.)));
 rgb+=burst*vec3(.433,.45,.39);
 rgb=min(rgb,.835)+.17*(1.-exp(-max(vec3(0.),rgb-.835)/.182));
 rgb+=.015*(noise(gl_FragCoord.xy+floor(time*18.)*vec2(92.3,17.2))-.5);
 if(demo==1) rgb=vec3(d*.08);
 if(demo==2) rgb=attr.rgb;
 result=vec4(rgb,1.);
}
"""
ACC="""#version 430
in vec2 u;
uniform sampler2D src;
uniform float wgt;
out vec4 color;
void main(){color=texture(src,u)*wgt;}
"""
def perspective(fov,aspect,n=.08,f=110.):
    s=1/np.tan(rad(fov)/2)
    return np.array([[s/aspect,0,0,0],[0,s,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0.]])
def look(eye,target,up=Y,roll=0.):
    z=unit(eye-target);x=unit(cross(up,z));y=cross(z,x)
    m=I.copy();m[:3]=np.column_stack([np.array((x,y,z)),np.zeros(3)])
    return Rz(roll)@m@T(-eye)
def setu(prog,**kw):
    for name,v in kw.items():
        if name in prog:
            if isinstance(v,np.ndarray) and v.ndim==2:prog[name].write(np.ascontiguousarray(v.T,'f4').tobytes())
            elif isinstance(v,(np.ndarray,list)):prog[name].value=tuple(v)
            else:prog[name].value=v
def tex2(ctx,w,h,fmt='f2',n=4,lin=True):
    t=ctx.texture((w,h),n,dtype=fmt)
    t.filter=(gl.LINEAR,gl.LINEAR) if lin else (gl.NEAREST,gl.NEAREST)
    t.repeat_x=False;t.repeat_y=False
    return t
class GPU:
    def __init__(self,rd,batch=None):
        self.rd=rd;self.count=0
        if batch is None:
            self.v=rd.ctx.buffer(reserve=4*1024*1024,dynamic=True);self.i=rd.ctx.buffer(reserve=2048*1024,dynamic=True)
        else:
            v,i=batch.export();self.count=len(i)
            self.v=rd.ctx.buffer(v);self.i=rd.ctx.buffer(i)
        self.scene=rd.ctx.vertex_array(rd.scene,[(self.v,'3f 3f 2f 3f 4f','pos','normal','uv','col','props')],self.i)
        self.shad=rd.ctx.vertex_array(rd.shad,[(self.v,'3f 32x 4f','pos','props')],self.i)
    def load(self,batch):
        if not batch or not batch.v:self.count=0;return
        v,i=batch.export()
        if v.nbytes>self.v.size:self.v.orphan(v.nbytes*2)
        if i.nbytes>self.i.size:self.i.orphan(i.nbytes*2)
        self.v.write(v);self.i.write(i);self.count=len(i)
    def draw(self,shadow=False):
        if self.count:(self.shad if shadow else self.scene).render(vertices=self.count)

class Render:
    def __init__(self,w,h,bones,env,cast,ss=1.,shadow=3072):
        ctx=self.ctx=gl.create_standalone_context(require=430)
        print(ctx.info['GL_RENDERER'],w,h,ss,flush=True)
        self.w=w;self.h=h;self.bones=bones
        self.bbuf=ctx.buffer(bones.bytes());self.bbuf.bind_to_storage_buffer(binding=0)
        self.scene=ctx.program(vertex_shader=(HERE/'scene.vert').read_text(),fragment_shader=(HERE/'scene.frag').read_text())
        self.shad=ctx.program(vertex_shader=SHADOW,fragment_shader='#version 430\nvoid main(){}')
        self.env=GPU(self,env);self.cast=GPU(self,cast)
        self.dynamic=GPU(self);self.fx=GPU(self);self.glints=GPU(self)
        self.sun=unit(V(-.63,.98,-.59))
        self.lv=np.diag([1/15,1/15,-1/42,1.])@look(self.sun*23+V(0,1,-2),V(0,1,-2))
        self.lv[2,3]-=23/42
        self.sh=ctx.depth_texture((shadow,shadow));self.sh.compare_func='<=';self.sh.repeat_x=self.sh.repeat_y=False
        self.shf=ctx.framebuffer(depth_attachment=self.sh)
        self.rng=ctx.texture((256,256),1,data=np.random.default_rng(77).integers(0,256,(256,256),dtype=np.uint8))
        self.rng.filter=(gl.LINEAR,gl.LINEAR)
        W,H=round(w*ss),round(h*ss)
        self.c=tex2(ctx,W,H);self.n=tex2(ctx,W,H,'f1',4,False)
        self.z=ctx.depth_texture((W,H));self.z.compare_func='';self.z.repeat_x=self.z.repeat_y=False
        self.f=ctx.framebuffer([self.c,self.n],self.z)
        self.fxbuf=ctx.framebuffer([self.c],self.z)
        self.bl1=tex2(ctx,W//4,H//4);self.bl2=tex2(ctx,W//4,H//4)
        self.b1=ctx.framebuffer([self.bl1]);self.b2=ctx.framebuffer([self.bl2])
        self.pp=tex2(ctx,W,H);self.pf=ctx.framebuffer([self.pp])
        self.fnt=tex2(ctx,w,h);self.fin=ctx.framebuffer([self.fnt])
        self.outBuf=ctx.framebuffer([tex2(ctx,w,h,'f1')])
        self.quads={}
        for name,frag in [('blur',BLUR),('paint',FINISH),('acc',ACC)]:
            prog=ctx.program(vertex_shader=QUAD,fragment_shader=frag)
            self.quads[name]=prog,ctx.vertex_array(prog,[])
        setu(self.shad,lv=self.lv)
        setu(self.scene,lv=self.lv,sun=self.sun,depthSun=5,rng=4)
        setu(self.quads['paint'][0],lv=self.lv,sun=self.sun,depthSun=5,rng=4,scene=0,normal=1,depth=2,bloom=3,rad=(1./w,1./h))
        self.rng.use(4)
    def quad(self,name,fb,**kw):
        fb.use();prog,vao=self.quads[name];setu(prog,**kw);vao.render(vertices=3)
    def draw(self,view,solid,alpha,add,t,weight=1.,demo=0):
        c=self.ctx
        eye,target,fov,roll,focus,aperture=view['cam']
        v=look(eye,target,Y,roll);vp=perspective(fov,self.w/self.h)@v
        self.vp=vp
        self.bbuf.write(self.bones.bytes())
        self.dynamic.load(solid);self.fx.load(alpha);self.glints.load(add)
        c.enable_only(gl.DEPTH_TEST)
        self.shf.use();self.shf.clear()
        for b in [self.env,self.cast,self.dynamic]:b.draw(True)
        self.f.use();self.f.clear(.34,.63,.73,1.)
        self.sh.use(5)
        setu(self.scene,vp=vp,time=t,eye=eye,cr=v[0,:3],cu=v[1,:3],hero=view['feet'],bootA=view.get('bootA',Y*10),bootB=view.get('bootB',Y*10),impA=view['a'],impB=view['b'],impC=view['glow'],fx=view['light'])
        for b in [self.env,self.cast,self.dynamic]:b.draw()
        self.fxbuf.use();self.fxbuf.depth_mask=False
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.fx.draw()
        c.blend_func=gl.SRC_ALPHA,gl.ONE
        self.glints.draw()
        self.fxbuf.depth_mask=True
        c.enable_only(0)
        self.c.use(0)
        self.quad('blur',self.b1,dir=(2.7/self.w,0.),passN=0)
        self.bl1.use(0)
        self.quad('blur',self.b2,dir=(0.,2.7/self.h),passN=1)
        self.c.use(0);self.n.use(1);self.z.use(2);self.bl2.use(3)
        self.quad('paint',self.pf,inverseVP=np.linalg.inv(vp),eye=eye,focus=focus,aperture=aperture,burst=view['burst'],time=t,demo=demo)
        self.pp.use(0);c.enable(gl.BLEND);c.blend_func=gl.ONE,gl.ONE
        self.quad('acc',self.fin,wgt=weight)
        c.disable(gl.BLEND)
    def start(self):
        self.fin.use();self.fin.clear()
    def pixels(self):
        self.fnt.use(0);self.quad('acc',self.outBuf,wgt=1.)
        pix=self.outBuf.read(components=3,alignment=1)
        return np.frombuffer(pix,dtype='u1').reshape(self.h,self.w,3)[::-1].copy()

