#version 430
in vec3 p;in vec3 n;in vec3 localpos;flat in vec4 a;flat in vec4 b;flat in int kind;
uniform int mode;uniform sampler2D lake;uniform sampler2DShadow light;uniform sampler2D grain;
uniform sampler2D stones,rock,water,woods,pink,canopy,still;
uniform mat4 sun;uniform vec3 eye;uniform float tm,beat,ash,j;
out vec4 frag;
const vec3 L=vec3(-.493,.471,.731);
float texn(vec2 u){return texture(grain,u/256.).x;}
vec2 bounce(vec2 t){return 2.*abs(fract(t)-.5);}
vec3 wall(vec2 w){
 vec2 uv=vec2(.708,.575)+vec2(.08,.186)*bounce(w*.875);
 return texture(still,uv).rgb;
}
vec3 slate(vec2 w){
 vec2 uv=vec2(.307,.362)+vec2(.183,.204)*bounce(w*.433);
 vec2 q=vec2(.407,.412)+vec2(.18,.094)*bounce(w*.179);
 return mix(vec3(.235,.24,.219),texture(rock,q).rgb,.42)+.79*(texture(stones,uv).rgb-vec3(.326,.30,.274));
}
vec3 distant(vec3 v){
 vec2 u=vec2(.674+.312*sin(atan(v.x,v.y)*2.),(.22+.17*sin((v.z+.075)*7.8)));
 return texture(canopy,u).rgb;
}
void main(){
 if(mode==1&&p.z<-.21)discard;
 vec3 ray=eye-p;float d=length(ray);vec3 v=ray/d;
 vec3 face=normalize(cross(dFdx(p),dFdy(p)));
 vec3 N=normalize(mix(face,normalize(n),b.w));
 if(dot(v,N)<0.)N=-N;
 vec3 lp=(sun*vec4(p+N*.012,1)).xyz*.5+.5;lp.z-=.00033;
 float shade=1.;
 if(all(lessThan(abs(lp-.5),vec3(.49))))shade=texture(light,lp);
 vec2 uv=p.xy+p.z*vec2(.91,.55);
 int k=int(a.w+.5);
 float m=.22*texn(uv*2.)+.15*texn(uv*.7)+.21*texn(uv*15.)+.15*texn(uv*55.)+.27*texn(uv*109.);
 float nl=max(dot(N,L),0.);
 vec3 outc;
 if(k==1){
   vec2 wi=vec2(p.x+p.y*.55,p.y-p.x*.55);
   float wave=texn(wi*vec2(2.5,13.)+tm*vec2(.842,1.88))-.5;
   float wv=texn(wi*vec2(6.,36.)-tm*vec2(.469,2.05))-.5;
   vec2 delta=vec2(.003*wave+.004*wv,.017*wv+.017*wave)*min(1.,10./d);
   vec3 refl=texture(lake,gl_FragCoord.xy/vec2(1920,1080)+delta).rgb;
   vec2 src=vec2(.886,.02)+vec2(.11,.92)*bounce((wi+.08*wv)*vec2(.176,.023));
   vec3 ripples=texture(still,src).rgb;
   vec2 wc=vec2(.308,.197)+vec2(.285,.14)*bounce(wi*vec2(.077,.063)+delta*.45);
   vec3 deep=texture(rock,wc).rgb;
   float caustic=max(0.,ripples.g-.21);
   vec3 base=vec3(.02,.09,.105)+.51*ripples+.17*(deep-.27)+caustic*vec3(.26,.28,.27);
   float fres=pow(max(0.,1.-v.z),2.);
   float glint=pow(max(0.,dot(normalize(v+L),normalize(vec3(wave*.23,wv*.25,1.)))),280.);
   outc=mix(base*(.79+shade*.18),refl,.044+.37*fres)+glint*vec3(.73,.57,.42);
 }else if(kind==2){
   vec2 xy=localpos.xy;
   vec2 t=xy*vec2(.367,.267)+vec2(.52,.542);
   vec3 l=texture(water,t).rgb;
   vec3 leaf=vec3(l.g*.69,l.g*1.06,l.b*.79)+vec3(.018,.059,.039);
   outc=(k==15?l:leaf)*(.63+.33*max(0.,N.z)+.19*nl*shade);
   outc+=pow(max(0.,dot(reflect(-L,N),v)),28.)*.24;
 }else{
   float flatness=abs(N.z);uv+=vec2(texn(uv*.38)*.145,texn(uv*.54)*.16);
   vec3 st=mix(wall(uv),slate(uv),smoothstep(.28,.8,flatness));
   float moss=smoothstep(.55,.74,m+.18*(texn(uv*6.)-.5)-.09*p.z);
   st=mix(st,st*vec3(.58,.81,.35),moss);
   st*=.70+.3*smoothstep(-.22,.3,p.z);
   outc=mix(st,vec3(.36,.365,.36),.22)*(.65+.23*shade+.29*shade*nl+(m-.5)*.62);
   if(abs(p.x)<1.40 && abs(p.y)<1.40 && N.z>.56 && abs(p.z)<.24) {
      float gap=min(abs(p.x),abs(p.y));
      outc=outc*.56+vec3(.02,.034,.048);
      if(k==13 || k==14)outc=mix(outc,vec3(.93,.95,.96),beat);
      outc*=.38+.62*smoothstep(.006,.027,gap);
   }
   if(kind==5)outc*=vec3(.83,.72,.64);
   if(k==9)outc=st*vec3(1.7,1.84,1.9);
 }
 float fog=1.-exp(-.019*max(0.,d-5.)-.000146*max(0.,d-15.)*max(0.,d-15.));
 outc=mix(outc,vec3(.46,.53,.54),fog*.92);
 if(mode==0 && (abs(j-34.)<.25||abs(j-36.)<.25||abs(j-3.)<.25)&&k==0)
   outc=mix(outc,vec3(.59,.52,.426),.53);
 if(k==4) outc=distant(v);
 if(mode==0 && (j<2.5||(j>77.5&&abs(j-79.)>.1))){
   vec2 plane=gl_FragCoord.xy/vec2(1920.,1080.);
   vec2 par=clamp((p.xy-eye.xy)*.002,vec2(-.021),vec2(.021));
   vec2 q=vec2(plane.x,1.-plane.y);
   if(j<2.5){
    vec2 u=(j<1.5?vec2(.058,.29):vec2(.206,.042))+q*(j<1.5?.667:.737)+par;
    outc=texture(woods,u).rgb;
   }else{
    vec2 u=vec2(j<77.5?.37:(j<78.5?.025:(j<79.5?.058:.042)),j<77.5?.19:(j<78.5?.28:(j<79.5?.11:.354)));
    outc=texture(pink,u+q*(j<78.5?.488:(j<79.5?.346:.423))+par).rgb;
   }
 }
 if(j>76.5&&j<77.5&&mode==0&&kind!=5){
 vec2 plane=gl_FragCoord.xy/vec2(1920.,1080.);
 outc=mix(outc,texture(pink,vec2(.033,.106)+.44*vec2(plane.x,1.-plane.y)).rgb,smoothstep(8.,10.,d));
 }
 outc+=(texn(gl_FragCoord.xy)-.5)*.011;
 frag=vec4(outc*vec3(.97,.99,1.)+vec3(.0001*ash),1.);
}

