in vec4 seed;
out vec4 tint;
void main(){
 float a=seed.x*6.283;
 float z=seed.w;
 vec2 p=vec2(fract(seed.x+.018*T+.017*cos(T*.62+seed.y*30.))-.5,fract(seed.y+T*.019*(.2+z)+.021*sin(T*.83+a*7.))-.5)*vec2(aspect+.2,1.2);
 float power=pow(seed.z,4.)*(.3+.74*pow(.5+.5*sin(T*2.5+seed.w*150.),4.));
 float sz=1.+4.*pow(z,6.);
 if(gl_VertexID%3==0){
    float t=max(.0,T-10.);
    float r=(1.-exp(-t*1.8))*seed.y*1.7+.01;
    power*=lit()*exp(-.83*t)*11.;
    p=vec2(cos(a+t*.13),sin(a+t*.13))*r+sun.xy;
    sz*=1.55;
 }
 tint=vec4(mix(amber,ice,step(.71,seed.z+seed.y*.36))*power,0.);
 if(z>.965){sz*=4.;tint*=.25;}
 if(gl_VertexID<3700 && gl_VertexID%3!=0 && z>.915){
   tint.rgb=mix(amber,ice,step(.8,seed.y))*(.26+1.*power);
   sz=4.+28.*pow((z-.915)/.085,3.);
   tint.rgb*=5./sz;
 }
 if(gl_VertexID>=3700){
    float j=float(gl_VertexID%3);
    float f=seed.x;
    float age=max(0.,T-10.04-.19*j-1.28*f);
    float q=1.-exp(-.72*age);
    float phase=2.*pi*j/3.+f*4.38+age*(.41+.16*seed.y);
    float a=phase+(.5-z)*.29;
    float r=q*(.215+f*.77+.086*sin(seed.y*17.+T)*.49);
    vec2 bend=vec2(cos(a),sin(a)*(.337+.054*sin(6.28*z)));
    float lean=.19*cos(T*.32+j*.35);
    vec2 arc=rot(lean)*(r*bend);
    float depth=.68*sin(a)*q-.52+.37*sin(13.*z);
    p=(sun.xy+arc)/(1.-.28*depth);
    z=.25+.31*depth;
    float b=pow(seed.z,5.);
    float power=q*q*(.34+b*3.2)*(.52+.48*sin(phase*10.+T+seed.z*161.));
    sz=1.5+1.5*b;
    tint=vec4(mix(amber,ice,step(.69,seed.y))*power,0.);
    if(age<=0.)p=vec2(5.);
 }
 gl_Position=vec4(p*2./vec2(aspect,1.),.84-1.77*z,1.);
 gl_PointSize=sz*(res.y/640.);
}
