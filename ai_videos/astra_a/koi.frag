in vec3 P,local;
in vec2 F;
flat in float part,id;
out vec4 color;
void main(){
 vec3 normal=normalize(cross(dFdx(P),dFdy(P)));
 vec3 view=normalize(vec3(-P.xy,3.57-P.z));
 if(dot(normal,view)<0.)normal=-normal;
 vec3 l=normalize(vec3(.45,.88,.09));
 float a=1.-sat(dot(normal,view));
 float rim=pow(a,2.);
 float u=F.x,v=F.y;
 float x=local.x,y=local.y;
 float L=lit();
 float lead=1.-step(.5,id);
 vec3 gold=vec3(1.,.48,.102);
 vec3 ink=vec3(.084,.18,.25);
 vec3 red=vec3(.96,.018,.003);
 vec3 silver=vec3(.96,.90,.72);
 float alpha=1.;
 vec3 c;
 float diffuse=max(.0,dot(normal,l));
 vec3 light=vec3(.032,.052,.09)+diffuse*vec3(.83,.68,.47)+vec3(.033,.16,.24)*(1.-diffuse);
 float shine=pow(sat(dot(normal,normalize(l+view))),29.);
 if(part==0.){
   vec2 p=vec2(x,atan(local.z,y)*.305);
   float pattern=fb(p*3.3+.46*n(p*8.2)+vec2(4.1,3.2));
   float scar=S(.424,.462,pattern+.32*exp(-30.*(x-.36)*(x-.36))*S(-.09,.14,y)-.026);
   float k=sat(1.-abs(x-.94)*.36);
   vec2 sc=vec2(x*12.,p.y*13.);
   sc.x+=.5*mod(floor(sc.y),2.);
   vec2 f=fract(sc)-.5;
   float curve=f.x-.35+1.54*f.y*f.y;
   float line=min(abs(curve),min(abs(curve-1.),abs(curve+1.)));
   float scales=S(.4,.59,x)*S(2.37,2.,x);
   float g=exp(-line*21.)*scales;
   float flake=h(floor(sc));
   float spec=exp(-dot(f,f)*29.)*pow(sat(.5+.5*cos(2.2*x+6.*y+flake*7.+T*2.)),14.)*scales;
   vec3 pigment=mix(silver,red,scar);
   pigment=mix(pigment,vec3(.005,.015,.034),S(.245,.2,pattern)*.88);
   c=pigment*light*(.84+.042*flake*scales-.36*g);
   c+=g*(.084+diffuse*.28+spec)*gold+c*.11*spec;
   c+=shine*pearl*.89+spec*pearl*.43*diffuse;
   float gill=abs(x-.465+.97*y*y-.17*y);
   c*=1.-.72*exp(-gill*115.);
   c+=.26*gold*exp(-abs(gill-.018)*130.);
   float mouth=abs(y+.062+.041*sin(x*25.));
   c*=1.-S(.156,.034,x)*exp(-mouth*95.);
   c+=rim*(.22*ice+gold*(.43+L*.55));
   float spot=pow(sat(sin(19.*x+37.*y+21.*local.z+T*2.)),22.);
   c+=scales*spec*spot*pearl*3.2;
   c+=S(10.+x*.34,10.19+x*.34,T)*((g+spec)*.45*gold+.31*red*scar);
 }else if(part<=2.){
   vec2 e=(local.xy-vec2(.277,.046))/.079;
   float r=length(e);
   c=mix(vec3(.001,.002,.01),gold*(.37+.88*S(.88,.46,r)),S(.568,.615,r));
   c*=1.-.91*S(.79,.92,r);
   c+=1.45*pearl*S(.19,.064,length(e-vec2(.21,.21)))+ice*.18*S(.36,.18,length(e+vec2(.23,.23)));
   c+=rim*.25*gold;
 }else if(part<=8.){
   float q=part==3.?48.:23.;
   float vein=v*q+.18*sin(7.*u+21.*v);
   float rib=pow(.5+.5*cos(6.283*vein),6.);
   float hair=pow(.5+.5*cos(18.85*vein+.22*sin(u*15.)),5.);
   float edge=S(.928,1.,u)+S(.03,0.,min(v,1.-v));
   float ka=.5+.5*sin(v*11.+u*3.5+part);
   c=mix(red*.98,vec3(1.,.51,.18),ka)*(.32+.58*diffuse+.25*sin(vein*3.+u*4.));
   c=mix(c,vec3(.1,.58,.82),u*u*ka);
   c+=gold*(.29+L*.39)*(rib+.32*hair+edge*1.65);
   c+=rim*vec3(.4,.51,.55)+shine*.72*pearl;
   alpha=sat(.76-.5*u+rib*.47+edge*.4+.15*hair);
 }else{c=gold*1.26;}
 if(lead<.5){
    float f=h(vec2(id,45.));
    vec3 tint=mix(amber,vec3(.08,.65,.94),S(.60,.67,f));
    c=(.135+.55*c+.43*rim+.31*diffuse)*tint*(.64+1.4*f);
 }
 color=vec4(c,alpha);
}
