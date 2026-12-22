in vec3 param;
in vec4 center,axis,up;
out vec3 P;
out vec3 local;
out vec2 F;
flat out float part;
flat out float id;
float radius(float x){
 return sqrt(max(0.,1.-pow(1.-min(x/.72,1.),2.)))*(.379-.30*S(.68,2.31,x)+-.064*S(2.22,2.4,x));
}
void main(){
 float u=param.x,v=param.y,i=param.z;
 part=i;id=up.w;F=param.xy;
 float t=T*(3.25+min(1.,id)*1.6)+id*1.34+S(5.,10.,T)*4.;
 float x=u*2.39;
 float y=0.,z=0.;
 float s=mod(i,2.)==0.?-1.:1.;
 float a=2.*pi*v;
 if(i==0.){
    float r=radius(x);
    y=r*cos(a)-.043*exp(-x*2.);
    z=.78*r*sin(a);
    y+=.024*sin(3.5*x);
 }else if(i<=2.){
    float lon=(u-.5)*pi;
    x=.277+.081*cos(a)*cos(lon);
    y=.046+.08*sin(lon);
    z=s*(.197+.058*sin(a)*cos(lon));
 }else if(i==3.){
    float k=2.*v-1.;
    float l=1.16+.77*pow(abs(k),1.2)+.13*sin(5.*k+t*.63);
    x=2.24+u*l;
    y=k*(.086+u*.96)*(.92+.12*sin(t-x*2.2))+.23*u*u*sin(6.*v-t*.67)+.032*u*sin(60.*v);
    z=.19*u*sin(10.*v+2.6*x-t)+.066*u*sin(33.*v+t);
 }else if(i==4.){
    x=.61+v*1.5+u*(.31+.39*v);
    y=radius(x)*.78+(.46-.15*v+.08*sin(v*12.+t))*u*pow(max(0.,sin(pi*v)),.59);
    z=.065*u*sin(t+v*14.);
 }else if(i<=8.){
    float back=step(6.5,i);
    float b=1.-.38*back;
    x=.535+.79*back+v*.32+b*u*(.83+.27*v+.24*sin(3.14*v)+.08*sin(7.*v-t));
    y=-.058-.12*v-b*u*(.14+.44*sin(v*2.35)+.19*sin(t-v*3.+u*4.));
    z=s*(.171-.08*back+b*u*(.48+.29*cos(4.*v)+.155*cos(5.*u-t)+.052*sin(v*18.+t)));
 }else{
    x=.066+.43*u;
    y=-.103-.11*sin(2.5*u)-.092*u+.014*cos(a)*(1.-.88*u);
    z=s*(.05+.30*u+.045*sin(t+5.*u)*u+.013*sin(a)*(1.-u*.88));
 }
 local=vec3(x,y,z);
 float amp=.041+.027*x*x;
 float phase=t-2.37*x;
 float wave=amp*sin(phase);
 float slope=.088*x*sin(phase)-2.37*amp*cos(phase);
 float yaw=atan(slope)*.83;
 vec2 body=rot(-yaw)*vec2(0.,z);
 vec3 pos=vec3(-x-body.x,y+.036*x*sin(t*.6-1.5*x),wave+body.y);
 P=center.xyz+center.w*mat3(axis.xyz,up.xyz,cross(axis.xyz,up.xyz))*pos;
 gl_Position=vec4(P.x/aspect*2.,P.y*2.,-P.z*.54,1.-.28*P.z);
}
