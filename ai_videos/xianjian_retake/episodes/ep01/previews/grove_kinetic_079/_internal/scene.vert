#version 430 core
layout (location=0) in vec3 pos;
layout (location=1) in vec3 normal;
layout (location=2) in vec2 uv;
layout (location=3) in vec3 col;
layout (location=4) in vec4 props;
layout(std430,binding=0) readonly buffer Pose { mat4 obj[]; };
uniform mat4 vp,lv;
uniform float time;
uniform vec3 eye,cr,cu;
out vec3 world,N,C;
out vec4 light;
out vec2 Tex;
out float opacity,j;
flat out int kind;
flat out int actor;
void main(){
 int b=int(props.y+.5);
 actor=b;
 kind=int(props.x+.5);
 opacity=props.z;
 j=props.w;
 Tex=uv;C=col;
 mat4 m=obj[b];
 vec3 p=(m*vec4(pos,1)).xyz;
 vec3 n=mat3(m)*normal;
 if(kind==10 || (kind==7&&b==0)){
   float r=0.03+0.045*props.w;
   float s=sin(time*1.6+p.x*.62+p.z*.55)+.35*sin(p.x*3.2+p.z*1.35+time*2.7);
   p+=vec3(1.,.22,.3)*s*r*uv.y*uv.y;
 }
 if(kind==19){
   p+=cr*normal.x+cu*normal.y;
   n=eye-p;
 }
 if(kind==12&&props.w>0.){
   p+=cr*normal.x+cu*normal.y;
   n=eye-p;
 }
 N=normalize(n+1e-11);
 world=p;
 light=lv*vec4(p,1);
 gl_Position=vp*vec4(p,1);
}
