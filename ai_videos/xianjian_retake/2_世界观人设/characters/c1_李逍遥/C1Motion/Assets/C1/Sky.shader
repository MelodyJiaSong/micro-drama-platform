Shader "C1/Sky" {
 SubShader { Tags {"Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox"} Cull Off ZWrite Off
 Pass {
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "UnityCG.cginc"
 struct vary {float4 pos:SV_POSITION;float3 d:TEXCOORD0;};
 vary vert(float4 v:POSITION){vary o;o.pos=UnityObjectToClipPos(v);o.d=v.xyz;return o;}
 float hash(float p){return frac(sin(p)*157.337);}
 float noise(float x){float s=floor(x);return lerp(hash(s),hash(s+1),smoothstep(0,1,frac(x)));}
 float f(float x){return .64*noise(x)+.22*noise(3*x)+.09*noise(11*x)+.05*noise(37*x);}
 float4 frag(vary i):SV_Target{
    float3 d=normalize(i.d);float x=atan2(d.x,d.z);
    float3 sky=lerp(float3(.109,.196,.246),float3(.005,.016,.036),smoothstep(.0,.30,d.y));
    [unroll]for (int j=0;j<4;j++){
     float ridge=f(x*(4+j)+43.71*j)*(.30-.041*j)-.014*j;
     float opacity=(1-smoothstep(ridge-.024,ridge+.005,d.y))*smoothstep(-.023,.10,d.y);
     sky=lerp(sky,float3(.012,.041,.072),opacity*(.37+.016*j));
    }
    float3 sunDirection=normalize(float3(-.45,.23,.89));
    float r=max(0.,1.-dot(d,sunDirection));
    float haze=smoothstep(-.015,.19,d.y);
    sky+=float3(.113,.092,.065)*exp(-r*11.)*haze;
    sky+=float3(.30,.25,.17)*exp(-r*125.)*haze;
    sky+=float3(.42,.39,.29)*(1-smoothstep(.00056,.00064,r))*haze;
    float margin=(f(x*31+d.y*8)*.48+f(x*115+d.y*38)*.21);
    sky+=float3(.033,.037,.045)*haze*margin;
    sky+=float3(.036,.052,.079)*exp(-pow(abs(22*(d.y-.052-.022*margin)),2))*haze;
    return float4(sky,1);
 }
 ENDCG
 }
 }
}