uniform float T,aspect;
uniform vec2 res;
uniform sampler2D tex;
uniform vec3 sun;
uniform vec2 spark;
const float pi=3.14159265;
const vec3 amber=vec3(1.,.42,.092),ice=vec3(.071,.57,1.),pearl=vec3(1.,.84,.58);
float sat(float x){return clamp(x,0.,1.);}
float S(float a,float b,float x){float u=sat((x-a)/(b-a));return u*u*(3.-2.*u);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float h(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n(vec2 p){vec2 u=fract(p);return textureLod(tex,(floor(p)+u*u*(3.-2.*u)+.5)/512.,0.).r;}
float fb(vec2 p){
 float a=.5,v=0.;
 for(int j=0;j<6;j++){v+=a*n(p);p=mat2(1.65,1.21,-1.21,1.65)*p+4.;a*=.51;}
 return v;
}
float lit(){return S(10.07,10.65,T);}
float pulse(){return exp(-pow(abs(T-10.19)*10.6,2.));}
vec3 flare(vec2 d){
 float r=length(d),x=abs(d.x),y=abs(d.y);
 float b=.000056/(r*r+.000009)+.7*exp(-r*20.);
 b+=1.9*exp(-y*750.-x*16.)+exp(-x*950.-y*55.);
 return amber*b+pearl*6.*S(.009,.002,r);
}
