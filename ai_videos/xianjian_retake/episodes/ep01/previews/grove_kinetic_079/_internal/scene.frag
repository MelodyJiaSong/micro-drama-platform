#version 430 core
in vec3 world,N,C;
in vec4 light;
in vec2 Tex;
in float opacity,j;
flat in int kind;
flat in int actor;
uniform vec3 eye,sun;
uniform float time;
uniform sampler2DShadow depthSun;
uniform sampler2D rng;
uniform vec3 hero,impA,impB,impC,bootA,bootB;
uniform vec4 fx;
layout(location=0) out vec4 result;
layout(location=1) out vec4 aux;
float sat(float a){return clamp(a,0.,1.);}
float nn(vec2 p){return texture(rng,p/256.).r;}
float noise(vec2 p){return nn(p)*.57+nn(p*2.318+4.)*.277+nn(p*5.371)*.153;}
float visibility(vec3 n){
 vec3 sc=light.xyz/light.w*.5+.5;
 float gap=.00018+.00053*(1.-abs(dot(n,sun)));
 if(max(abs(sc.x-.5),abs(sc.y-.5))>.497||sc.z>1.)return .7;
 vec2 d=1.18/vec2(textureSize(depthSun,0));
 return .25*(texture(depthSun,sc+vec3(-d.x,-d.y,-gap))+texture(depthSun,sc+vec3(d.x,-d.y,-gap))+texture(depthSun,sc+vec3(-d.x,d.y,-gap))+texture(depthSun,sc+vec3(d.x,d.y,-gap)));
}
float lightfall(vec3 p,vec3 c,float r){vec3 d=p-c;return r/(r+dot(d,d));}
vec3 atmos(vec3 p,vec3 view,vec3 rgb,float th){
 float d=length(p-eye);
 float mist=1.-exp(-th*max(0.,d-2.9)*(.071+.046*exp(-abs(p.y-.2)*1.55)));
 float g=max(dot(-view,sun),0.);
 float height=smoothstep(-.1,8.,p.y);
 vec3 fog=mix(vec3(.156,.396,.491),vec3(.494,.738,.723),height);
 fog+=vec3(.48,.32,.13)*pow(g,4.);
 return mix(rgb,fog,sat(mist));
}
void main(){
 vec3 p=world,V=normalize(eye-p),n=normalize(N);
 if(dot(n,V)<0.) n=-n;
 if(actor==0&&p.z>2.15&&p.z<12.&&abs(p.x)<5.9&&p.y<3.0&&kind!=8&&kind!=12&&kind!=19&&kind!=20&&kind!=21)discard;
 vec3 a=C;float al=opacity;
 vec3 o;
 float d=length(p-eye);
 float mark=actor>0?1.:0.;
 int k=kind;
 if(k==19){
    float r=length(Tex*2.-1.);
    if(r>1.)discard;
    al*=pow(max(0.,1.-r*r),2.)*(.22+.78*exp(-r*r*12.));
    result=vec4(a,al);aux=vec4(0.);return;
 }
 if(k==12){
    float r=length(Tex*2.-1.);
    if(r>1.)discard;
    float b=noise(p.xy*3.+p.zz*4.+vec2(0.,time*.9));
    al*=pow(sat(1.-r*r),1.7)*(.4+b);
    result=vec4(a,al);aux=vec4(0.);return;
 }
 if(k==20||k==21){
    if(k==20){
       float edge=smoothstep(.18,1.,Tex.x);
       float tip=smoothstep(.73,.99,Tex.x);
       al*=pow(1.-Tex.y,.62)*(.12+edge*.75+tip*.55);
       a=mix(a,vec3(1.42,1.5,1.42),tip*.88);
    }
    result=vec4(a,al);aux=vec4(0.);return;
 }
 if(k==22){
    vec3 v=-V;
    float s=pow(sat(dot(v,sun)),4.);
    o=mix(vec3(.79,.90,.804),vec3(.25,.65,.696),smoothstep(.04,.92,v.y))+s*vec3(.68,.47,.24);
    result=vec4(o,1.);aux=vec4(.5,.5,1.,0.);return;
 }
 float env=actor==0?1.:0.;
 vec2 st=p.xz-sun.xz*p.y/sun.y;
 float dapple=noise(st*1.52+vec2(2.+time*.056,.1));
 float scatter=0.27+.73*smoothstep(.405,.605,dapple);
 float shadow=visibility(n);
 float clearing=1.-smoothstep(1.65,5.62,abs(p.z)+.12*abs(p.x));
 float direct=mix(shadow,max(shadow,.55*clearing),.96)*mix(.81,scatter,env);
 vec3 L=sun;
 float l=dot(n,L);
 float sky=sat(n.y*.5+.5);
 float rim=pow(1.-sat(dot(n,V)),3.);
 float key=dot(n,normalize(vec3(-.43,.76,.56)));
 float hue=0.;
 float tr=1.;
 if(k==6){
   float g=atan(n.z,n.x);
   float b=noise(vec2(g*18.+sin(p.y*.6+g)*1.7+p.x*3.,p.y*1.04+p.z));
   float b2=nn(vec2(g*46.+p.y*.92,p.y*2.));
   a*=.72+.43*b+.12*smoothstep(.5,.55,b2);
   float moss=smoothstep(.57,.65,noise(p.xy*1.8+p.z*.8)+n.y*.19-.068*p.y);
   a=mix(a,vec3(.21,.365,.178),moss*.84);
 }
 if(k==7||k==10){
   float vein=1.-smoothstep(.0,.036,abs(Tex.x-.5));
   a*=mix(.74,1.1,Tex.y)+vein*.13;
   l=max(.1,.24+.7*abs(l));
   sky=.58+.38*Tex.y;
   if(k==10) a*=.5+.5*smoothstep(-.1,.28,p.y);
   if(k==7&&actor==0)tr=.89;
 }
 if(k==8||k==9){
   vec2 u=p.xz+.47*p.yy;
   float gra=noise(u*4.);
   float f=nn(u*43.+nn(u*4.));
   float grit=nn(u*104.);
   float fleck=step(.78,f)*step(.57,grit);
   a*=.78+.32*gra+.115*f+.06*grit+.16*fleck;
   if(k==8){
     a=mix(a,vec3(.19,.256,.183),smoothstep(.53,.64,noise(u*.83))*.64);
     a+=.029*smoothstep(.79,.83,nn(u*21.));
   }
   if(k==9){
     a*=.77+.24*smoothstep(.22,.47,n.y);
     a=mix(a,vec3(.25,.394,.22),smoothstep(.59,.685,noise(u*2.5)+n.y*.067)*.73);
   }
 }
 if(actor==0){
   vec3 ambient=mix(vec3(.303,.410,.53),vec3(.602,.732,.855),sky);
   vec3 gold=vec3(1.21,1.,.641);
   float diff=smoothstep(-.24,.53,l)*(.46+.55*max(l,0.));
   o=a*(ambient+gold*diff*direct);
   o+=vec3(.115,.20,.16)*rim*sky*.52;
   if(k==8||k==9){
      vec3 h=normalize(L+V);
      float spec=pow(sat(dot(n,h)),22.);
      o+=spec*direct*vec3(.245,.192,.121);
      float sha=1.;
      for(int i=0;i<3;i++){
        vec3 f=i==0?hero:(i==1?impA:impB);
        vec2 q=p.xz-f.xz;
        sha*=1.-exp(-max(0.,f.y)*2.5)*(.468*exp(-dot(q,q)*4.1)+.247*exp(-dot(q,q)*.89));
      }
      for(int b=0;b<2;b++){
        vec3 f=b==0?bootA:bootB;
        vec2 q=p.xz-f.xz;
        sha*=1.-exp(-max(0.,f.y)*10.)*(.48*exp(-dot(q,q)*62.)+.18*exp(-dot(q,q)*17.));
      }
      o*=sha;
   }
   if(k==10||k==7) o+=a*(.12+direct*.36)*vec3(1.3,1.,.46)*(1.-abs(dot(V,n)));
   if(k==6)o*=.50+.50*smoothstep(-.1,1.6,p.y);
   if(k!=8 && k!=9){
     float cool=(1.-smoothstep(.19,3.758,p.y));
     o*=mix(vec3(1.),vec3(.814,.865,.959),cool*.884);
   }
 }else{
    float tone=.74*smoothstep(-.105,.05,key)+.26*smoothstep(.4,.55,key);
    vec3 da=mix(vec3(.535,.586,.73),vec3(1.045,1.028,.979),tone);
    vec3 highlight=vec3(1.08,.80,.434)*smoothstep(.08,.45,l)*(.22+.78*shadow);
    o=a*da;
    float satin=pow(sat(dot(n,normalize(V+vec3(-.32,.5,.8)))),20.);
    if(k==2){
      float art=.5+.5*sin(57.*Tex.y+cos(24.*Tex.x)*3.);
      o*=.954+.035*art+.03*nn(Tex*313.);
      o+=satin*.057;
    }
    if(k==1||k==14){
      vec3 r=reflect(-V,n);
      float m=.15+.79*smoothstep(-.45,.4,r.y)+.40*smoothstep(.54,.59,r.x);
      float line=pow(max(0.,1.-abs(r.y-.29)),9.);
      o=a*(.45+.65*m)+(.57*line+.9*pow(sat(dot(r,sun)),41.))*mix(a,vec3(1.),.55);
      if(k==14)o+=a*.4;
    }
    if(k==3){
       o=a*mix(vec3(.885,.752,.735),vec3(1.02,1.015,1.0),smoothstep(-.55,-.025,key));
       o+=vec3(.075,.021,.011)*rim;
       highlight*=.42;
    }
    if(k==4){
       float strand=nn(vec2(Tex.x*98.,Tex.y*2.));
       o=a*(.75+.41*strand)*(.76+tone*.65);
       float band=smoothstep(.65,.72,dot(n,normalize(vec3(-.15,.87,.45))))*(1.-smoothstep(.77,.83,dot(n,normalize(vec3(-.15,.87,.45)))));
       o+=vec3(.18,.17,.178)*band*(.54+.46*strand)+vec3(.053,.066,.105)*satin;
    }
    if(k==13||k==17){o=a;highlight*=0.;}
    if(k==16)o=a*(.61+.54*tone);
    if(k==15){
       o=mix(a*vec3(.52,.74,.89),vec3(.905,1.,1.),sat(.26+key*.48+l*.33));
       o+=vec3(.36,.46,.52)*sat(sin(p.y*4.+p.x*3.-time*5.))*satin;
    }
    if(k!=13&&k!=17){
      o+=highlight*(.155*a+.128*rim+.12*smoothstep(.58,.82,l));
      o+=vec3(.32,.54,.595)*rim*(.35+.65*sky)*(.45+.55*sat(-n.x));
      o+=vec3(.955,.62,.216)*smoothstep(.52,.77,rim)*(.15+.85*sat(l*3.));
    }
    if(k==18)o=a;
    tr=.35;
 }
 if(k==11||k==5) o=a*(1.42+j);
 if(k!=13){
  o+=vec3(.36,.82,1.)*fx.w*lightfall(p,impC,.145)*(.25+.75*max(0.,dot(n,normalize(impC-p+1e-5))));
  o+=vec3(1.,.485,.14)*fx.x*lightfall(p,fx.y>0.?impA:impB,.26);
 }
 o=atmos(p,V,o,tr);
 result=vec4(o,1.);
 aux=vec4(n*.5+.5,mark);
}
