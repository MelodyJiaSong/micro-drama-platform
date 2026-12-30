uniform sampler2D rock,water,woods,pink,canopy;
float lightness(vec3 c){return dot(c,vec3(.28,.59,.13));}
vec3 sampleStone(vec2 uv){
  vec2 z=abs(2.*fract(uv)-1.);
  return texture(rock,vec2(.49,.285)+vec2(.122,.109)*z).rgb;
}
vec3 grainStone(vec3 p,vec3 N){
  vec3 q=pow(abs(N),vec3(4.));q/=dot(q,vec3(1.));
  vec3 st=(p+vec3(.15,-.08,.15)*texn(p.xy*1.6+p.zz))/2.5;
  return q.x*sampleStone(st.yz)+q.y*sampleStone(st.xz)+q.z*sampleStone(st.xy);
}
vec3 finish(vec3 p,vec3 v,vec3 N,vec3 lit,int k,float shadow,float spec,float rim,float nl,float d,float f,float waveTime) {
  vec2 u=p.xy+p.z*vec2(.788,-1.14);
  float m=texn(u*1.6)*.22+texn(u*6.)*.14+texn(u*.61)*.25+texn(u*21.9)*.15+texn(u*81.)*.13+texn(u*176.3)*.11;
  float t=texn(112.*u)*.53+texn(290.*u)*.47;
  vec3 b=vec3(.91,.96,1.04);
  vec2 wt=abs(fract(u*vec2(.043,.087)+waveTime*.001)*2.-1.);
  float fine=(texn(u*33.)+texn(vec2(7.,120.)*u)+texn(u*4.1))*.333-.50;
  float glitter=pow(max(0.,dot(reflect(-L,normalize(N+vec3(fine*.53,(t-.5)*.33,0.))),v)),105.);
  if(k==1){
    float dw=texture(water,vec2(.531,.315)+wt*vec2(.182,.084)).g;
    float w=dw+fine*.12;
    lit=lit*vec3(.74,.53,.61)*(.82+1.4*(w-.18))+vec3(.01,.034,.034)*w;
    lit+=glitter*shadow*vec3(.66,.73,.74);
  }
  if(k==0||k==7||k==9||k==11||k==14||k==13||k==2){
    vec3 g=grainStone(p,N);
    float w=clamp(.99+3.4*(lightness(g)-.39)+1.28*(m-.5)+.49*(t-.5),.21,1.72);
    float moss=smoothstep(.54,.76,m+.24*(t-.5)+.035*N.z-.05*p.z);
    float tc=lightness(lit);
    vec3 ink=vec3(.52,.62,.60);
    if(k==9||k==13||k==14)ink=vec3(.84,.86,.85);
    if(k==11)ink=vec3(.62,.44,.29);
    lit=mix(tc*ink,lit,.25)*mix(1.,w,k==9?.34:.83);
    if(k==0||k==7)lit=mix(lit,lit*vec3(.52,.81,.27),moss*.83)*(.66+.34*smoothstep(-.22,.20,p.z));
    if(k==2)lit=vec3(.22,.18,.08)*w;
    lit+=shadow*(glitter*.127+pow(spec,34.)*.064)*vec3(1.,.79,.60);
  }
  if(k==5||k==8||k==15||k==3){
    float blotch=texn(u*27.)*.31+.23*texn(u*60.)+.31*m+.15*texn(u*2.);
    lit*=clamp(.86+1.8*(blotch-.48)+.66*(t-.51),.18,1.42);
    if(k==5)lit=mix(lit,vec3(.15,.32,.11)*lightness(lit),.38)*vec3(.87,.82,.66);
    if(k==8)lit=mix(lit,vec3(1.,.45,.34)*lightness(lit),.44);
    if(k==15)lit*=vec3(.85,.71,.57);
    lit+=vec3(.17,.18,.15)*glitter*shadow;
  }
  return lit;
}
