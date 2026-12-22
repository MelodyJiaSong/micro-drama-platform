in vec2 uv;
out vec4 color;
float stars(vec2 p,float z){
 p*=z;
 vec2 g=floor(p),a=fract(p)-.5;
 float k=h(g);
 a+=(vec2(h(g+41.),h(g-22.))-.5)*.75;
 float size=(.00048+.0005*k)*z;
 return S(size,0.,length(a))*S(.77,1.,k)*(.65+.35*sin(280.*k+T*2.));
}
vec3 sky(vec2 p){
 vec2 u=p-sun.xy;
 float r=length(u),d=r/sun.z,ang=atan(u.y,u.x);
 float L=lit();
 vec2 f=rot(-.34)*p*2.5+vec2(.04*T,7.);
 float q=fb(f+fb(f*1.4-.05*T)*1.6);
 float w=fb(f*2.7+q*3.2);
 float band=exp(-pow(abs(p.y-.28*sin(p.x*3.+.16*T)-.21)*3.8,2.));
 vec3 c=vec3(.001,.004,.016)+vec3(.005,.048,.10)*q*q;
 c+=mix(vec3(.005,.04,.16),vec3(.025,.31,.41),w)*band*pow(q*1.46,4.)*(.52+L);
 c+=vec3(.3,.123,.042)*pow(sat(1.9*w-.62),4.)*band*(.28+L);
 c+=vec3(.32,.66,.9)*(stars(f*.48,100.)+stars(f*.41,51.)*2.);
 float edge=d-1.;
 vec2 v=u/r;
 float a=fb(v*5.+vec2(T*.067,edge*2.));
 float b=fb(v*23.+vec2(-T*.14,edge*5.+a));
 float rad=abs(edge-.011*(a+b-1.));
 float rays=pow(a*1.1+b*.52,4.);
 float fire=(.022+L*.85);
 c+=fire*amber*(.07+1.6*rays)*exp(-abs(edge)*(6.-2.*a));
 c+=fire*vec3(.28,.075,.02)*exp(-abs(edge)*1.38);
 c*=mix(.017+.017*L,1.,S(-.006,.002,edge));
 c+=fire*amber*(1.+b*3.)*exp(-rad*56.);
 c+=pearl*(.25+L*3.)*exp(-rad*350.);
 c+=ice*(.003+.023*L)*pow(d,2.)*S(1.,.93,d)*w;
 float t=max(T-10.,0.);
 c+=amber*(1.+L)*exp(-abs(r-1.1*t)*62.-t*1.55)*L;
 for(int j=0;j<3;j++){
    float J=float(j);
    vec2 z=rot(.32-.41*J+.08*sin(T*.45+J))*u;
    z.y*=2.4+J*.65;
    float ds=abs(length(z)/sun.z-1.78-.21*J);
    float k=atan(z.y,z.x)+.16*T*(1.5-J);
    c+=mix(amber,ice,J*.34)*S(10.3+J*.4,12.+J*.4,T)*S(.93,1.04,d)*(.11+.51*pow(.5+.5*cos(6.*k),4.))*exp(-ds*300.);
 }
 for(int j=0;j<4;j++){
    float i=float(j);
    float k=fract((T*.29+i*.713));
    vec2 d=rot(.38)*(p-vec2(.61*sin(i*2.4+floor(T*.29+i*.713)*19.),.47));
    d.x+=k*1.14-.66;
    float b=exp(-abs(d.y)*1140.-abs(d.x)*12.)*S(-.01,.0,d.x)*sin(pi*k);
    c+=mix(ice,pearl,.53)*b*S(1.,1.1,abs(u.x)/sun.z);
 }
 return c;
}
void main(){
 vec2 p=(uv-.5)*vec2(aspect,1.);
 float horizon=-.275+.03*sin(T*.63);
 float water=horizon-p.y;
 vec2 sp=p;
 if(water>0.){
    vec2 s=vec2(p.x,1.)/(water+.054);
    float f=n(s*vec2(3.,15.)+vec2(.37*T,.94*T))-.5;
    float b=n(s*vec2(10.,32.)-vec2(.25*T,T))-.5;
    sp=vec2(p.x+.062*(b+f),horizon+water*1.44+(f*.47+b*.22)*S(.0,.04,water));
 }
 vec3 c=sky(sp);
 if(water>0.)c=c*vec3(.41,.53,.64)*(.91+.055*sin(uv.y*3000.))+.007*ice;
 float fog=exp(-abs(water)*15.);
 float m=fb(p*vec2(3.,23.)+vec2(T*.09,.4));
 c=mix(c,vec3(.048,.15,.21)*(.32+m)+lit()*.25*amber*exp(-abs(p.x-sun.x)*2.),fog*m*.9);
 c+=.74*flare(p-spark)*S(2.,4.,T)*S(10.,9.89,T);
 color=vec4(c,1.);
}
