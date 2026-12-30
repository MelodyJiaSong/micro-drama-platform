Shader "Temple/Sky" {
 SubShader {
  Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
  Cull Off ZWrite Off
  Pass {
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   struct v2f {float4 pos:SV_POSITION; float3 ray:TEXCOORD0;};
   v2f vert(float4 v:POSITION) { v2f o; o.pos=UnityObjectToClipPos(v);o.ray=v.xyz;return o;}
   float _LessonSec, _FirstLight;
   float hash(float2 p){float3 p3=frac(p.xyx*.1031);p3+=dot(p3,p3.yzx+33.33);return frac((p3.x+p3.y)*p3.z);}
   float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1),f.x),f.y);}
   float fb(float2 q){return .54*n(q)+.274*n(q*2.12+23.)+.13*n(q*4.4)+.056*n(q*8.4);}
   float4 frag(v2f i):SV_Target{
     float3 v=normalize(i.ray);
     float az=atan2(v.x,v.z);
     float h=max(0.,v.y);
     float2 p=float2(az,v.y);
     float3 moon=normalize(float3(-.325,.168,1.0));
     float r=length(v-moon);
     float3 top=float3(.009,.017,.091);
     float3 rim=float3(.222,.372,.615);
     float3 c=lerp(top,rim,exp(-h*7.3));
     c+=float3(.044,.125,.132)*exp(-6.*r)+float3(.17,.213,.18)*exp(-17.*r);
     float2 cell=p*122.;
     float2 f=frac(cell)-.5;
     float a=hash(floor(cell));
     float dotMask=1.-smoothstep(.012,.136,length(f));
     c+=dotMask*smoothstep(.934,1.,a)*smoothstep(.03,.21,h)*.86;
     float disk=1.-smoothstep(.0437,.0451,r);
     float3 pearl=float3(.895,1.,.895)*(.96+.07*fb(p*106.));
     c=lerp(c,pearl,disk);
     float2 cl=p*float2(3.4,25.)+float2(.004,-.00083)*_LessonSec;
     float vapor=fb(cl+float2(0.,fb(cl*.5)*1.3));
     float cover=smoothstep(.49,.76,vapor)*smoothstep(.01,.131,h)*.62;
     c=lerp(c,float3(.068,.14,.24)+float3(.12,.166,.19)*exp(-1.65*r)+float3(.25,.27,.29)*exp(-9*r),cover);
     // The morning falls away as the student enters the demonstration, then returns in the same frame.
     float sun=length(v-normalize(float3(.28,.26,.99)));
     float3 day=lerp(float3(.53,.69,.87),float3(1.,.872,.733),exp(-h*3.5));
     day+=float3(.38,.252,.067)*exp(-sun*4.7)+.111*cover;
     day+=float3(.28,.209,.18)*exp(-sun*22.);
     c=lerp(c,day,_FirstLight);
     for(int j=0;j<4;j++){
       float x=az*(3.2+1.6*j)+12.*j;
       float ht=.106-.025*j+.046*(fb(float2(x,42.))-.43)+.012*(n(float2(x*6.,53.))-.6)+.002*n(p*490.)+.021*sin(az*11.+3.*j);
       ht-=.039*exp(-13.*r);
       float3 ridge=lerp(float3(.15,.32,.462),float3(.049,.148,.227),j/3.)+.036*exp(-abs(v.y-ht+.04)*30.);
       float3 mist=lerp(float3(.824,.821,.776),float3(.328,.405,.449),j/3.)+float3(.197,.124,.067)*exp(-4.1*sun)+.115*exp(-13.*abs(v.y-ht+.068));
       c=lerp(c,lerp(ridge,mist,_FirstLight),1.-smoothstep(ht-.0005,ht+.0008,v.y));
     }
     return float4(c,1);
   }
   ENDCG
  }
 }
}
