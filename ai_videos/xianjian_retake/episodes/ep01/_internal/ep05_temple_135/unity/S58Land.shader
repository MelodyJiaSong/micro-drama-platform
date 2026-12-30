Shader "Temple/Set" {
 Properties { _Clay ("Matte",Float)=0 _Pigment("Pigment",Vector)=(.1,.1,.1,0)
 _Dye0 ("Grass",2D)="white"{} _Dye1 ("Trail",2D)="white"{}
 _Dye2 ("Wood",2D)="white"{} _Dye3 ("Bark",2D)="white"{}
 _Dye4 ("Rock",2D)="white"{} _Dye5 ("Moss",2D)="white"{} }
 SubShader {
  Tags { "RenderType"="Opaque" }
  Cull Off
  Pass {
   Tags { "LightMode"="ForwardBase" }
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fwdbase
   #include "UnityCG.cginc"
   #include "AutoLight.cginc"
   float4 _Pigment;
   float _Clay;
   float _LessonSec, _FirstLight;
   float4 _SteelSource;
   sampler2D _Dye0,_Dye1,_Dye2,_Dye3,_Dye4,_Dye5;
   struct vf { float4 pos:SV_POSITION;float3 wp:TEXCOORD0;float3 nor:TEXCOORD1;SHADOW_COORDS(2) };
   vf vert(appdata_base v) {
      vf o;
      o.wp=mul(unity_ObjectToWorld,v.vertex).xyz;
      o.nor=UnityObjectToWorldNormal(v.normal);
      o.pos=UnityObjectToClipPos(v.vertex);TRANSFER_SHADOW(o);return o;
   }
   float hash(float2 p){float3 p3=frac(p.xyx*.1031);p3+=dot(p3,p3.yzx+33.33);return frac((p3.x+p3.y)*p3.z);}
   float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1),f.x),f.y);}
   float4 frag(vf i):SV_Target {
      float3 N=normalize(i.nor),V=normalize(_WorldSpaceCameraPos-i.wp);
      N*=dot(N,V)<0?-1:1;
      float sh=SHADOW_ATTENUATION(i),sun=saturate(dot(N,normalize(_WorldSpaceLightPos0.xyz)));
      float d=length(i.wp-_WorldSpaceCameraPos);
      float3 far=float3(.101,.212,.292);
      float haze=1.-exp(-.035*max(0.,d-7.));
      float3 clay=(.202+.17*sun*sh+.043*N.y)*lerp(.77,1.1,_Pigment.r)*float3(.925,.967,1.);
      if(_Clay>.5)return float4(lerp(clay,float3(.67,.69,.71),haze),1);
      float2 uv=i.wp.xz+i.wp.yy*float2(.28,.94);
      float micro=n(uv*78.)*.57+n(uv*161.)*.32+n(uv*19.)*.42;
      float rough=n(uv*1.69)+.45*n(uv*13.)+.31*micro;
      float3 color=sqrt(max(.005,_Pigment.xyz));
      color=lerp(color,color.ggg,.437);
      float3 ambient=float3(.151,.238,.345);
      float3 key=float3(.23,.268,.292);
      float rim=saturate(dot(N,normalize(float3(-.44,.52,.74))));
      float3 c=color*(ambient+key*sun*(.4+.6*sh)+rim*float3(.013,.028,.052));
      c*=.73+.39*rough;
      float flat=saturate(N.y*1.3-.29);
      if(_Pigment.w==1.){
         float3 grass=lerp(float3(.053,.114,.099),float3(.096,.147,.136),n(uv*.58));
         float spec=pow(saturate(dot(N,normalize(V+float3(-.44,.52,.74)))),25.);
         float pool=1.-smoothstep(1.83,5.9,length(i.wp.xz));
         c=lerp(c,grass,.37);
         c*=1.+.52*(micro-.6)+.24*(rough-.7);
         c+=(.041*pool+.066*spec)*flat*float3(.52,.835,1.);
         c*=.45+.55*sh;
      }
      float2 grain=float2(i.wp.z*N.x+i.wp.x*N.z, i.wp.y+N.y*uv.x);
      if(_Pigment.w==1.){
         float3 rock=tex2D(_Dye1,uv*.68).rgb;
         float3 turf=tex2D(_Dye0,uv*.82).rgb;
         float trail=saturate(1.-abs(i.wp.x+.68+sin(i.wp.z*.6)*.33)*.56+.41*(rough-1.));
         float3 albedo=lerp(turf,rock,trail);
         c=lerp(c,albedo*float3(.39,.54,.64)*(.48+.52*sh)+float3(.008,.024,.051),.77);
      }else if(_Pigment.w==2.) {
         c*=.79+.47*n(uv*float2(21.,1.1));
         float3 board=tex2D(_Dye2,grain*float2(.78,.48)).rgb;
         float3 moss=tex2D(_Dye5,grain*.51).rgb;
         float age=saturate(1.-i.wp.y*2.4+(rough-1.)*.79);
         c*=.46+1.51*lerp(board,moss,age);
         c+=float3(.054,.037,.016)*sun;
      }else if(_Pigment.w==3.) c*=.46+1.41*tex2D(_Dye3,grain).rgb;
      else if(_Pigment.w==4.) c*=.58+1.42*tex2D(_Dye4,(uv+grain*.3)*.73).rgb;
      else if(_Pigment.w==5.) c*=.53+.38*micro;
      else if(_Pigment.w==6.) c*=.57+.85*micro;
      float light=length(i.wp-_SteelSource.xyz);
      c+=float3(.056,.14,.247)*_SteelSource.w/(.47+light*light);
      c=lerp(c,far,haze);
      float mist=.5+.5*sin(uv.x*.91+_LessonSec*.24+n(uv*.21)*4.);
      c+=float3(.036,.06,.081)*mist*exp(-abs(i.wp.y+.03)*.9)*smoothstep(3.8,17.,d);
      float3 day=pow(max(c,.0001),float3(.63,.74,.91))*float3(1.14,1.02,.834);
      day+=float3(.17,.103,.043)*rim*sh+.07;
      day=lerp(day,float3(.826,.825,.781),smoothstep(3.7,26.,d)*.68);
      return float4(lerp(c,day,_FirstLight),1);
   }
   ENDCG
  }
  Pass {
   Tags { "LightMode"="ShadowCaster" }
   ZWrite On
   CGPROGRAM
   #pragma vertex vcast
   #pragma fragment fcast
   #pragma multi_compile_shadowcaster
   #include "UnityCG.cginc"
   struct vf {V2F_SHADOW_CASTER;};
   vf vcast(appdata_base v){vf o;TRANSFER_SHADOW_CASTER_NORMALOFFSET(o) return o;}
   float4 fcast(vf i):SV_Target { SHADOW_CASTER_FRAGMENT(i) }
   ENDCG
  }
 }
}
