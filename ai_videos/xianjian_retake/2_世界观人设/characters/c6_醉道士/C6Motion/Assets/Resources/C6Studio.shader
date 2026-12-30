Shader "C6/Studio" {
 Properties { _White ("Plaster", Float)=0 _Ground ("Stage", Color)=(.16,.23,.27,1) }
 SubShader {
  Tags { "RenderType"="Opaque" "Queue"="Geometry" }
  Cull Off
  Pass {
   Tags { "LightMode"="ForwardBase" }
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
   #pragma target 3.0
   #include "UnityCG.cginc"
   #include "Lighting.cginc"
   #include "AutoLight.cginc"
   float _White;
   float4 _Ground;
   struct appdata { float4 vertex:POSITION; float3 normal:NORMAL; float4 color:COLOR; float2 uv:TEXCOORD0; };
   struct v2f { float4 pos:SV_POSITION; float3 normal:TEXCOORD0; float4 color:COLOR; float3 wp:TEXCOORD1; float2 uv:TEXCOORD2; SHADOW_COORDS(3) };
   v2f vert(appdata v) {
    v2f o;
    o.pos=UnityObjectToClipPos(v.vertex);
    o.normal=UnityObjectToWorldNormal(v.normal);
    o.wp=mul(unity_ObjectToWorld,v.vertex).xyz;
    o.color=v.color;
    o.uv=v.uv;
    TRANSFER_SHADOW(o);
    return o;
   }
   float hash31(float3 p) { p=frac(p*.1031);p+=dot(p,p.yzx+33.33);return frac((p.x+p.y)*p.z); }
   half4 frag(v2f i, fixed facing:VFACE):SV_Target {
    float3 V=normalize(_WorldSpaceCameraPos-i.wp);
    float3 N=normalize(i.normal);
    if(dot(N,V)<0)N=-N;
    float3 L=normalize(_WorldSpaceLightPos0.xyz);
    float shadow=SHADOW_ATTENUATION(i);
    float diff=saturate((dot(N,L)+.16)*.86);
    float back=pow(saturate(dot(N,normalize(float3(1,.55,.85)))),1.8);
    float rim=pow(1-saturate(dot(N,V)),3);
    float3 col=i.color.rgb;
    float bright=i.uv.y;
    float surfaceKey=i.uv.x;
    float speck=hash31(floor(i.wp*200))-.5;
    float fine=sin(i.wp.y*872.)*sin((i.wp.x+i.wp.z)*918.)*.02;
    float metal=step(1.5,surfaceKey);
    float3 light=float3(.56,.61,.72) + diff*(.13+.71*shadow)*float3(1,.915,.793);
    light+=back*float3(.22,.24,.28);
    light*=.92+.08*saturate(N.y);
    float spec=pow(saturate(dot(N,normalize(V+L))),lerp(17.,64.,metal));
    float3 c=col*light + (spec*shadow*(.025+metal*.54)+rim*(.04+metal*.3)*back);
    if (surfaceKey>.5 && surfaceKey<1.5) c+=col*(speck*.08+fine);
    if (surfaceKey>2.5) c=col*(.75+max(.2,diff)*.40)+rim*float3(.2,.3,.38);
    if (surfaceKey<-.5) {
       float r=length(i.wp.xz)*.068;
       float g=saturate(1.-r);
       float3 base=lerp(_Ground.rgb*.48,_Ground.rgb, g) + (.07*g*g + speck*.010);
       float rings=saturate(1-abs(frac(length(i.wp.xz)/2+.5)-.5)*240);
       c=base*(.54+.46*shadow)+rings*.018;
       float b=lerp(.56,.71,g);
       c=lerp(c,b.xxx*(.64+.36*shadow),_White);
    }else{
       float plaster=(.593+.405*diff*(.28+.72*shadow)+.082*back+.055*rim)*bright;
       c=lerp(c,float3(.975,.985,1)*plaster,_White);
    }
    return half4(c,1);
   }
   ENDCG
  }
  Pass {
   Tags { "LightMode"="ShadowCaster" }
   ZWrite On
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_shadowcaster
   #include "UnityCG.cginc"
   struct v2f { V2F_SHADOW_CASTER; };
   v2f vert(appdata_base v) { v2f o; TRANSFER_SHADOW_CASTER_NORMALOFFSET(o) return o; }
   float4 frag(v2f i):SV_Target { SHADOW_CASTER_FRAGMENT(i) }
   ENDCG
  }
 }
}
