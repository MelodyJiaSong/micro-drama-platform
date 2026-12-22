in vec2 uv;
uniform sampler2D raw;
out vec4 color;
vec3 tap(vec2 p,float l){return textureLod(raw,p,l).rgb;}
vec3 grade(vec3 x){return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){
 vec2 p=uv-.5;
 vec2 d=p*dot(p,p)*.0033;
 vec3 c=vec3(tap(uv+d,0.).x,tap(uv,0.).y,tap(uv-d,0.).z);
 vec3 glow=vec3(0.);
 for(float j=2.;j<=7.;j++){
   vec2 s=exp2(j)*.49/res;
   glow+=(tap(uv+s,j)+tap(uv-s,j)+tap(uv+vec2(-s.x,s.y),j)+tap(uv+vec2(s.x,-s.y),j))*.010;
 }
 c+=glow*vec3(1.1,.91,.89);
 c*=.91-.97*dot(p,p);
 c+=pulse()*vec3(4.,2.6,1.4)*exp(-dot(p,p)*6.);
 c=pow(grade(c),vec3(.495));
 c+=(h(gl_FragCoord.xy+fract(T)*321.)-.5)*.017;
 c*=S(22.,21.2,T);
 color=vec4(c,1.);
}
