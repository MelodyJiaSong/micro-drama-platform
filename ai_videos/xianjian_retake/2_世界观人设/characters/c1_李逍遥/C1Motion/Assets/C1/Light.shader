Shader "C1/Light" {
 Properties {_Pigment("Colour + intensity",Vector)=(1,1,1,1) _Matte("Rehearsal",Float)=0 _Form("0 continuous,1 flare,2 taper,3 ripple,4 shadow,5 fleck",Float)=0}
 SubShader{
  Tags {"Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" "DisableBatching"="True"}
  Blend One OneMinusSrcAlpha
  Cull Off ZWrite Off
  Pass{
   CGPROGRAM
   #include "UnityCG.cginc"
   #pragma vertex vert
   #pragma fragment frag
   float4 _Pigment; float _Form,_Matte;
   struct app {float4 vertex:POSITION; float2 uv:TEXCOORD0;};
   struct data {float4 pos:SV_POSITION; float2 uv:TEXCOORD0;};
   data vert(app v){data o;o.pos=UnityObjectToClipPos(v.vertex);o.uv=v.uv;return o;}
   float4 frag(data i):SV_Target{
    if(_Matte>.5 && abs(_Form-4.)>.45)discard;
    float2 p=i.uv*2.-1.;float r=length(p);float a=1.;
    if (_Form>.5&&_Form<1.5) a=pow(saturate(1.-r),3.5);
    else if (_Form>1.5&&_Form<2.5) a=pow(saturate(1.-abs(p.x)/(1.01-smoothstep(.76,1.02,i.uv.y))),2.1)*pow(saturate(i.uv.y),1.26)*(1.-smoothstep(.97,1.,i.uv.y));
    else if (_Form>2.5&&_Form<3.5) a=pow(saturate(1.-abs(r-.84)*6.),2.)*.69+pow(saturate(1.-abs(r-.87)*45.),3.);
    else if (_Form>3.5&&_Form<4.5) return float4(0,0,0,saturate(pow(saturate(1.-r*r),2.8)*_Pigment.a));
    else if (_Form>4.5&&_Form<5.5) a=pow(saturate(1.-r),.6);
    else if (_Form>5.5&&_Form<6.5) return float4(_Pigment.rgb*saturate(_Pigment.a),saturate(_Pigment.a));
    else if(_Form>6.5){
        float blades=exp(-25.*min(abs(p.x),abs(p.y)))*pow(saturate(1.-r),1.75);
        a=blades*.82 + .73*exp(-9.5*r);
    }
    return float4(_Pigment.rgb*a*_Pigment.a,0);
   }
   ENDCG
  }
 }
}