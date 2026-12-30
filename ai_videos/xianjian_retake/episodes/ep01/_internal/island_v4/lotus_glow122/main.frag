#version 430
in vec3 p;in vec3 n;flat in vec4 a;flat in vec4 b;
uniform int mode;uniform sampler2D lake;uniform sampler2DShadow light;uniform sampler2D grain;
uniform mat4 sun;uniform vec3 eye;uniform float tm;
out vec4 frag;
const vec3 L=vec3(-.493,.471,.731);
vec3 srgb(vec3 col){return max(vec3(.0),1.055*pow(max(col,vec3(.0001)),vec3(1./2.4))-.055);}
float texn(vec2 u){return texture(grain,u/256.).x;}
uniform float beat;
void main(){
 if(mode==2){frag=vec4(srgb(a.xyz),1);return;}
 if(mode==1 && p.z<-.209)discard;
 vec3 ray=eye-p;float d=length(ray);vec3 v=ray/d;
 vec3 face=normalize(cross(dFdx(p),dFdy(p)));
 vec3 N=normalize(mix(face,normalize(n),b.w));
 if(dot(v,N)<0.) N=-N;
 float nl=max(dot(N,L),0.);
 vec3 lp=(sun*vec4(p+N*.012,1)).xyz*.5+.5;lp.z-=.00033;
 float shadow=1.;
 if(all(lessThan(abs(lp-.5),vec3(.498)))){
 shadow=.25*(textureOffset(light,lp,ivec2(0,0))+textureOffset(light,lp,ivec2(1,0))+textureOffset(light,lp,ivec2(0,1))+textureOffset(light,lp,ivec2(1,1)));
 }
 vec2 uv=p.xy+vec2(.48,-.88)*p.z;
 int k=int(a.w+.5);
 float tx=texn(uv*4.3)*.41+texn(uv*24.)*.32+texn(uv*68.)*.18+texn(uv*140.)*.09;
 float f=smoothstep(.14,.86,tx);
 if(k==10||k==6||k==8)f=.65+(tx-.5)*.31;
 if(k==5)f=clamp(.56+.36*(tx-.5)+.22*N.z,0.,1.);
 if(k==0)f=.42+.65*(tx-.5);
 vec3 col=mix(a.rgb,b.rgb,f);
 float rim=pow(1.-abs(dot(N,v)),3.);
 float spec=max(dot(reflect(-L,N),v),.0);
 vec3 ambience=vec3(.29,.409,.493)*(.728+.54*N.z)+vec3(.119,.068,.028);
 vec3 gold=vec3(1.65,1.349,.905);
 float clouds=.791+.39*texn(p.xy*.41);
 vec3 lit=col*(ambience+gold*(.033+nl*shadow*clouds))+
 (.009+col*.41)*rim*(.2+nl)*vec3(.93,1.18,1.27)+
 gold*shadow*pow(spec,42.)*(k==7?.48:k==5?.11:.035);
 if(k==1){
   float wave=texn(uv*vec2(2.4,13.)+tm*vec2(.842,1.88))-.5;
   float wv=texn(uv*vec2(5.,32.)-tm*vec2(.469,2.05))-.5;
   vec2 delta=vec2(.008*wave+.004*wv,.016*wv+.013*wave)*min(1.,9./d);
   vec3 reflectCol=texture(lake,gl_FragCoord.xy/vec2(960,540)+delta).xyz;
   float glint=pow(max(0.,dot(normalize(v+L),normalize(vec3(wave*.27,wv*.29,1.)))),221.);
   lit=mix(vec3(.016,.152,.158)*(.63+.6*shadow+.3*wave+.174*wv),pow(reflectCol,vec3(2.24)),.245+.61*rim)+glint*gold*1.37*shadow;
 }
 if(k==2)lit=vec3(2.22,1.161,.167);
 if(k==3 ||k==9)lit+=.23*col;
 if(k==6)lit+=vec3(.15,.101,.09)*col;
 if(eye.x>150.)lit*=vec3(1.24,.876,.727);
 float fog=1.-exp(-max(d-4.,0.)*(k==4?.014:.011)-.000084*max(0.,d-13.)*max(0.,d-13.));
 vec3 haze=mix(vec3(.253,.492,.551),vec3(.95,.912,.72),smoothstep(0.,1.,dot(-v,L))*.61);
 lit=mix(lit,haze,fog*.96);
 lit=lit*(1.+lit*.19)/(lit+.786);
 if(beat>0. && mode==0){
   float r=length(p.xy);
   vec3 aqua=vec3(.13,.94,.82);
   if(p.z<.08 && p.z>-.04 && r<3.4)lit+=aqua*.41*beat*exp(-max(0.,r-1.15)*2.2);
   if(p.z<1.48 && p.z>.035 && r<2.5)lit+=aqua*beat*.22*exp(-p.z*2.);
   if(k==13 || k==14)lit=mix(col*.5, k==13?vec3(.18,.88,.61)*(.33+.67*exp(-abs(length(abs(p.xy)-vec2(.7))-.39)*12.)+.49*tx):vec3(1.82,1.42,.65),beat);
   if(k==1 && r<10.)lit+=aqua*.25*beat*exp(-max(0.,r-3.3)*.65)*(.65+.35*sin(tm*3.+uv.x*9.));
   vec3 c=eye+ray*clamp(dot(-eye,ray),0.,d);
   c.z*=1.4;
   lit+=aqua*beat*(.42*exp(-dot(c,c)*.59)+.085*exp(-dot(c,c)*.092));
 }
 vec3 outc=srgb(lit);
 if(mode==0){
 vec2 st=gl_FragCoord.xy/vec2(960,540)-.5;
 outc*=1.04-.286*dot(st,st);outc+=(texn(gl_FragCoord.xy)-.5)*.013;
 }
 frag=vec4(outc,1.);
}
