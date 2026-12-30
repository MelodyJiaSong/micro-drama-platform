#version 430
in vec3 pos;in vec3 norm;in float ix;
layout(std430,binding=0)readonly buffer matrixBuffer{mat4 ws[];};
layout(std430,binding=1)readonly buffer matBuffer{vec4 ms[];};
uniform mat4 vp;
out vec3 p;out vec3 n;flat out vec4 a;flat out vec4 b;
void main(){
 int i=int(ix+0.5);
 mat4 m=ws[i];p=(m*vec4(pos,1)).xyz;gl_Position=vp*vec4(p,1);
 mat3 r=mat3(m);n=normalize(r*(norm/max(vec3(dot(r[0],r[0]),dot(r[1],r[1]),dot(r[2],r[2])),vec3(1e-12))));
 a=ms[i*2];b=ms[i*2+1];
}
