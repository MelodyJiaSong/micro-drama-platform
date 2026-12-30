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


# Monochrome. Passes have only one color channel.
VIRTUAL="""#version 430
layout(location=0) in vec3 pos;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 uv;
layout(location=3) in vec3 col;
layout(location=4) in vec4 props;
layout(std430,binding=0) readonly buffer Pose{mat4 obj[];};
uniform mat4 vp,lv;
out vec3 n,p;out vec2 st;out vec4 coord;
out float albedo, fade;
flat out int category;
void main(){
 mat4 model=obj[int(props.y+.5)];
 p=(model*vec4(pos,1.)).xyz;
 n=mat3(model)*normal;
 st=uv;albedo=col.x;fade=props.z;
 category=int(props.x+.5);
 coord=lv*vec4(p,1.);
 gl_Position=vp*vec4(p,1.);
}
"""
CLAY="""#version 430
in vec3 n,p;in vec2 st;in vec4 coord;
in float albedo,fade;
flat in int category;
uniform vec3 eye,sun,big;
uniform mat4 marks;
uniform sampler2DShadow depthSun;
layout(location=0) out vec4 outc;
float sat(float x){return clamp(x,0.,1.);}
float vis(float nd){
 vec3 q=coord.xyz*.5+.5;
 if(max(abs(q.x-.5),abs(q.y-.5))>.497)return .63;
 q.z-=.00016+.00049*(1.-abs(nd));
 vec2 s=vec2(1.47)/textureSize(depthSun,0);
 return .25*(texture(depthSun,q+vec3(-s.x,s.y,0))+texture(depthSun,q+vec3(s.x,s.y,0))+texture(depthSun,q+vec3(s.x,-s.y,0))+texture(depthSun,q+vec3(-s.x,-s.y,0)));
}
void main(){
 vec3 normal=normalize(n+1e-9),v=normalize(eye-p);
 if(dot(normal,v)<0.)normal=-normal;
 float d=length(p-eye);
 float nl=dot(normal,sun);
 float b=albedo;
 float shade=vis(nl);
 float rim=pow(1.-sat(dot(normal,v)),3.);
 float key=max(0.,dot(normal,normalize(vec3(-.32,.68,.6))));
 float sky=.5+.5*normal.y;
 float t=albedo*(.54+.265*sky+.17*key+.226*max(.0,nl)*shade);
 t+=pow(sat(dot(normal,normalize(v+sun))),34.)*.096*shade+.079*rim;
 t+=.026*pow(max(0.,dot(normal,normalize(v+vec3(0.,.9,.35)))),24.);
 int kind=category;
 if(kind==1){ // ground
   t=b*(.85+.166*shade);
   t+=.027*cos(p.z*2.47);
   t-=.057*smoothstep(1.1,2.3,abs(p.z));
   float ao=1.;
   for(int i=0;i<5;++i){
      vec3 h=i<4?marks[i].xyz:big;
      vec2 q=p.xz-h.xz;
      float dd=dot(q,q);
      float k= i<2?.034:(i==4?.49:.159);
      ao*=1.-(.46*exp(-dd/k)+.175*exp(-dd/(k*3.4)))*exp(-max(0.,h.y)*3.1);
   }
   t*=ao;
   t=mix(t,.806,smoothstep(2.4,16.,-p.z));
 }
 if(kind==2){ // environment
   t=albedo*(.704+.21*sky+.14*nl*shade+.053*key)+.027*rim;
   float fog=.13+.847*(1.-exp(-max(0.,-p.z-1.1)*.176));
   fog=max(fog,.30*smoothstep(-.2,4.,p.y));
   t=mix(t,.849,fog);
   t*=.91+.09*smoothstep(0.,.62,p.y);
 }
 if(kind==3){ // matte joint
   t=albedo*(.75+.34*key)+.046*rim;
 }
 if(kind==4){ // blade center, edge
   t=b*(.88+.25*key)+pow(sat(dot(normal,normalize(v+vec3(-.43,.75,.2)))),12.)*.22;
   t+=.024*st.x;
 }
 if(kind==5)t=b;
 if(kind==6)t=b*(.43+.44*sky+.24*key+.295*max(0.,nl)*shade)+.058*rim;
 if(kind==7){outc=vec4(vec3(albedo),fade);return;}
 if(kind==8){outc=vec4(vec3(albedo),fade*(1.-st.y)*(.36+.64*st.x));return;}
 outc=vec4(vec3(clamp(t,0.,1.)),1.);
}
"""
FINISH="""#version 430
in vec2 u;
uniform sampler2D rgb,dep;
uniform vec2 stepUV;
uniform float weight;
out vec4 color;
float z(vec2 p){return 8.8/(110.-texture(dep,p).r*109.92);}
void main(){
 float d=z(u),ink=0.,ao=0.;
 vec2 v=vec2(.866,.5);
 for(int k=0;k<8;k++){
    float nz=z(u+v*stepUV*1.06);
    float far=z(u+v*stepUV*(6.+k*.55));
    ink+=smoothstep(.007,.047,(nz-d)/max(d,.2));
    ao+=smoothstep(.003,.081,d-far)*(1.-smoothstep(.09,.318,d-far));
    v=mat2(.707106,-.707106,.707106,.707106)*v;
 }
 float t=texture(rgb,u).r;
 t=(t-.473)*1.056+.473;
 t=mix(t,.088,clamp(ink*.279,0.,1.)*(.39-.199*smoothstep(8.,15.,d)));
 t*=1.-ao*.0278;
 t*=1.-.19*dot(u-.5,u-.5);
 color=vec4(vec3(weight*clamp(t,.013,.994)),1.);
}
"""
class Render:
    def __init__(self,env,actors,w=1280,h=640,ss=1.58,shadow=3072):
        c=self.ctx=gl.create_standalone_context(require=430)
        self.w=w;self.h=h
        self.bones=actors.bones
        self.storage=c.buffer(self.bones.bytes());self.storage.bind_to_storage_buffer(binding=0)
        self.scene=c.program(vertex_shader=VIRTUAL,fragment_shader=CLAY)
        self.shad=c.program(vertex_shader=SHADOW,fragment_shader='#version 430\nvoid main(){}')
        self.board=GPU(self,env);self.unit=GPU(self,actors)
        self.solid=GPU(self);self.trans=GPU(self)
        self.sun=unit(V(-.73,1.15,.25))
        self.lv=np.diag([1/14.,1/14.,-1/34.,1.])@look(self.sun*19+V(0,1,-2),V(0,1,-2))
        self.lv[2,3]-=19/34.
        self.light=c.depth_texture((shadow,shadow));self.light.compare_func='<='
        self.light.repeat_x=False;self.light.repeat_y=False
        self.shadow=c.framebuffer(depth_attachment=self.light)
        W,H=round(w*ss),round(h*ss)
        self.rgb=tex2(c,W,H,'f2',1);self.z=c.depth_texture((W,H));self.z.compare_func=''
        self.z.repeat_x=False;self.z.repeat_y=False
        self.sceneFb=c.framebuffer([self.rgb],self.z)
        self.luminance=tex2(c,w,h,'f2',1)
        self.sum=c.framebuffer([self.luminance])
        self.out=c.framebuffer([tex2(c,w,h,'f1',1)])
        self.pp=c.program(vertex_shader=QUAD,fragment_shader=FINISH)
        self.box=c.vertex_array(self.pp,[])
        self.end=c.program(vertex_shader=QUAD,fragment_shader=ACC)
        self.quad=c.vertex_array(self.end,[])
        setu(self.shad,lv=self.lv)
        setu(self.scene,lv=self.lv,sun=self.sun,depthSun=4)
        setu(self.pp,rgb=0,dep=1,stepUV=(1./w,1./h))
        setu(self.end,src=0,wgt=1.)
        print('3D',c.info['GL_RENDERER'],w,h,flush=True)
    def start(self):
        self.sum.use();self.sum.clear()
    def draw(self,solid,trans,cam,marks,big,wgt):
        c=self.ctx
        self.solid.load(solid);self.trans.load(trans)
        self.storage.write(self.bones.bytes())
        eye,target,fov=cam
        self.vp=perspective(fov,self.w/self.h)@look(eye,target)
        c.enable_only(gl.DEPTH_TEST)
        self.shadow.use();self.shadow.clear()
        for obj in (self.board,self.unit,self.solid):obj.draw(True)
        self.sceneFb.use();self.sceneFb.clear(.874,.874,.874,1.)
        self.light.use(4)
        setu(self.scene,vp=self.vp,eye=eye,marks=marks,big=big)
        for obj in (self.board,self.unit,self.solid):obj.draw()
        c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.sceneFb.depth_mask=False
        self.trans.draw()
        self.sceneFb.depth_mask=True
        c.enable_only(gl.BLEND);c.blend_func=gl.ONE,gl.ONE
        self.rgb.use(0);self.z.use(1)
        self.sum.use()
        setu(self.pp,weight=wgt);self.box.render(vertices=3)
        c.disable(gl.BLEND)
    def pixels(self):
        self.out.use();self.luminance.use(0);self.quad.render(vertices=3)
        return np.frombuffer(self.out.read(components=1,alignment=1),'u1').reshape(self.h,self.w)[::-1].copy()

