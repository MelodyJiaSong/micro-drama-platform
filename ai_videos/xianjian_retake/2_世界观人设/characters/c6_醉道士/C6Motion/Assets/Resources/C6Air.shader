Shader "C6/Air" {
 SubShader {
  Tags { "Queue"="Transparent" "RenderType"="Transparent" }
  ZWrite Off Cull Off
  Blend SrcAlpha OneMinusSrcAlpha
  Pass {
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   struct In { float4 vertex:POSITION; float4 color:COLOR; };
   struct Out { float4 pos:SV_POSITION; float4 color:COLOR; };
   Out vert(In i){Out o;o.pos=UnityObjectToClipPos(i.vertex);o.color=i.color;return o;}
   half4 frag(Out i):SV_Target{return i.color;}
   ENDCG
  }
 }
}
