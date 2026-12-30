Shader "C1/Studio" {
 Properties {
  _Matte("Rehearsal",Float)=0
  _Pigment("Linear reflectance", Vector)=(0.8,0.65,0.42,1)
  _Finish("0 skin,1 linen,2 metal,3 hair,4 stone,5 silk,6 floor",Float)=0
  _Pale("Apparition transparency",Float)=0
  _Answer("Single impact value",Float)=0
  _Leaving("Departure coverage",Float)=0
  _InvertScreen("Use other half of crossfade mask",Float)=0
  _Radiance("Emission",Float)=0
 }
 SubShader {
  Tags { "RenderType"="Opaque" "Queue"="Geometry" }
  Cull Off
  Pass {
   Tags {"LightMode"="ForwardBase"}
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fwdbase
   #include "UnityCG.cginc"
   #include "AutoLight.cginc"
   float4 _Pigment, _C1Glow, _C1Glint, _C1Tint;
   float _Matte,_Finish,_Radiance,_Pale,_InvertScreen,_Answer,_Leaving;
   struct app {float4 vertex:POSITION; float3 normal:NORMAL; float2 uv:TEXCOORD0; float2 uv1:TEXCOORD1;};
   struct vary {float4 pos:SV_POSITION;float3 n:TEXCOORD0;float3 w:TEXCOORD1;float3 l:TEXCOORD2;float2 uv:TEXCOORD3;SHADOW_COORDS(4)};
   vary vert(app v){
    vary o; o.pos=UnityObjectToClipPos(v.vertex);o.n=UnityObjectToWorldNormal(v.normal);
    o.w=mul(unity_ObjectToWorld,v.vertex).xyz; o.l=v.vertex.xyz;o.uv=v.uv;
    TRANSFER_SHADOW(o)
    return o;
   }
   float hash(float2 p){float3 p3=frac(p.xyx*.1031);p3+=dot(p3,p3.yzx+33.33);return frac((p3.x+p3.y)*p3.z);}
   float noise(float2 p){
    float2 i=floor(p),f=frac(p); f=f*f*(3.-2.*f);
    return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1),f.x),f.y);
   }
   float3 nearLight(float3 w,float3 N,float3 pos, float power){
    float3 d=pos-w;return _C1Tint.xyz*power*(.22+.78*saturate(dot(N,normalize(d+float3(.001,0,.001)))))/(.12+dot(d,d));
   }
   float4 frag(vary i):SV_Target{
    if(_Leaving>.0001)clip(hash(floor(i.pos.xy))-_Leaving);
    if(_Pale>.0001 && _Matte<.5){
      float noiseScreen=hash(floor(i.pos.xy));
      clip(lerp(noiseScreen,1.-noiseScreen,_InvertScreen)-_Pale);
    }
    float3 V=normalize(_WorldSpaceCameraPos-i.w),N=normalize(i.n);
    N*=dot(V,N)<0?-1:1;
    float3 L=normalize(_WorldSpaceLightPos0.xyz);
    float3 H=normalize(L+V);
    float nv=saturate(dot(N,V)); float nl=dot(N,L);
    float sh=SHADOW_ATTENUATION(i);
    float rim=pow(1.-nv,3.1);
    // Neutral rehearsal light: broad diffuse panels and contact shadows only.
    // Albedo is selected by material role; the colour target is never sampled.
    if (_Matte>.5){
       if(_Finish>5.5){
          float t=smoothstep(0,15,length(i.w.xz));
          float ground=lerp(.119,.202,t)*(.72+.28*sh);
          return float4(ground.xxx,1.);
       }
       float lightness=dot(_Pigment.rgb,float3(.23,.65,.12));
       float cloth=lerp(.375,.738,smoothstep(.015,.58,lightness));
       float clay=(_Finish<.5)?.745:(_Finish<1.5)?cloth:(_Finish<2.5)?
                (lightness>.18?.87:.322):(_Finish<3.5)?.268:(_Finish<4.5)?.458:.607;
       float sideKey=saturate((dot(N,normalize(float3(-.53,.73,-.53)))+.24)/1.24);
       float overhead=saturate(.5+.5*N.y);
       float contour=saturate(dot(N,normalize(float3(.46,.48,.85))));
       float a=.187+.19*overhead+(.52*sideKey+.17*saturate(nl))*(.49+.51*sh)+.15*contour;
       float y=clay*a+.021*rim;
       if(_Finish>1.5 && _Finish<2.5)y=.37*clay+.63*y;
       y=lerp(y,.89,.17*saturate(_Answer));
       y=lerp(.245+.046*sideKey,y,smoothstep(.0,.54,1-_Pale));
       return float4(y.xxx,1.);
    }
    float3 albedo=_Pigment.rgb;
    float3 key=float3(1.0,.805,.632), sky=float3(.327,.426,.578);
    float shininess=26, spec=.032,wrap=.12,edge=.085;
    float2 uv=float2(i.l.x+.4*i.l.z,i.l.y+i.l.z*.2);
    float3 bounced=nearLight(i.w,N,_C1Glow.xyz,_C1Glow.w)+nearLight(i.w,N,_C1Glint.xyz,_C1Glint.w);
    if (_Finish<.5){wrap=.32; spec=.035; edge=.08;albedo*=lerp(float3(1,.72,.64),float3(1,1,1),saturate(.6+nl*.7));}
    else if(_Finish<1.5){
      float density=1-saturate(length(fwidth(uv))*90);
      float weave=(noise(uv*float2(310.,18.))-.5)+.7*(noise(uv.yx*float2(510.,14.))-.5);
      albedo*=.91+.145*noise(uv*30)+.19*weave*density;
      edge=.105;spec=.013;
    }else if(_Finish<2.5){
      spec=1.32;shininess=150; edge=.38;
      float3 ref=reflect(-V,N);
      albedo*=.57+1.1*smoothstep(-.23,.41,ref.y)+.45*abs(ref.z);
      albedo+=.23*pow(saturate(1-abs(ref.y-.35)),19);
    }else if(_Finish<3.5){
      albedo*=.72+.52*noise(i.uv*float2(78,4));
      spec=.09;edge=.14;shininess=48;
    }else if(_Finish<4.5){
      albedo*=.89+.18*noise(uv*22);spec=.018;edge=.045;
    }else if(_Finish<5.5){spec=.085;shininess=68;edge=.14;}
    else{
      float2 p=i.w.xz;
      float low=noise(p*.51)*.54+noise(p*2.2)*.24+noise(p*9.3)*.15+noise(p*50.)*.07;
      albedo*=.62+.63*low;
      float2 s=p*float2(.5,1)+float2(.23,.16); s.x+=floor(s.y)*.5;
      float2 gap=abs(frac(s)-.5);float joint=smoothstep(.495,.5,max(gap.x,gap.y))*(1-saturate(length(fwidth(s))*39.));
      albedo*=1-.35*joint;
      float pool=pow(saturate(1.-length(p*.11)),2.4);
      float reflected=.024*pow(abs(V.z),7.)*pow(1-nv,1.6);
      float3 surface=albedo*(float3(.16,.255,.39)+key*.72*(.23+.77*sh))*(.19+1.34*pool);
      surface+=reflected*float3(.65,.83,1)*(.19+sh);
      surface+=bounced*.58*(.23+.77*low);
      float mist=1.-exp(-max(length(p)-4.4,0.)*.11);
      surface=lerp(surface,float3(.109,.196,.246),mist);
      return float4(surface,1);
    }
    float diff=saturate((nl+wrap)/(1.+wrap));
    float3 fill=lerp(float3(.19,.17,.158),sky,saturate(N.y*.58+.51));
    float3 light=fill*.61+key*diff*1.093*(.23+.77*sh);
    float3 col=albedo*(light+_Radiance+bounced)+bounced*.055;
    col+=spec*pow(saturate(dot(H,N)),shininess)*key*sh;
    float back=max(0,dot(N,normalize(float3(.32,.55,1.))));
    col+=edge*(.21+rim*2.2)*back*float3(.52,.86,1.24);
    col+=rim*(.014+.22*back)*float3(.44,.69,.95);
    col=col/(1.+.18*col);
    col=lerp(col,float3(.926,.957,.98),saturate(_Pale*.81));
    if (_Answer>.00001) {
       float3 baseGamma=pow(saturate(col),1./2.2);
       col=pow(lerp(baseGamma,float3(.967,.991,1.),saturate(_Answer)),2.2);
    }
    return float4(col,1.);
   }
   ENDCG
  }
  UsePass "Legacy Shaders/VertexLit/SHADOWCASTER"
 }
 Fallback "Diffuse"
}
