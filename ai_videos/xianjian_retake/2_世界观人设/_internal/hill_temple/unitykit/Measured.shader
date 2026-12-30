Shader "Survey/PhysicalBlocks" {
    Properties {
        _Tint ("Color",Color) = (1,1,1,1)
        _Dynamic("Action",Float) = 0
        _Night("Night",Float) = 0
    }
    SubShader {
        Tags {"RenderType"="Opaque"}
        Cull Off
        Pass {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            struct v2f {float4 clip : SV_POSITION; float3 world : TEXCOORD0; float3 normal : TEXCOORD1;};
            float4 _Tint;
            half _Dynamic, _Night;
            v2f vert(appdata_base i){
                v2f f;
                f.clip = UnityObjectToClipPos(i.vertex);
                f.world = mul(unity_ObjectToWorld,i.vertex).xyz;
                f.normal = UnityObjectToWorldNormal(i.normal);
                return f;
            }
            float4 frag(v2f i) : SV_Target{
                float3 eye = _WorldSpaceCameraPos - i.world;
                float d = length(eye);
                float3 n = normalize(i.normal);
                n *= dot(n,eye)<0?-1:1;
                float3 light=normalize(lerp(float3(.64,.48,-.79),float3(-.74,.55,-.26),_Night));
                float lit = saturate(dot(n,light));
                float rim = pow(1-saturate(dot(n,normalize(eye))),3);
                float3 col=_Tint.rgb*(.58+.43*lit+.093*n.y);
                col=lerp(col,col*float3(.68,.81,1.01),_Night*(1-_Dynamic));
                col+=rim*lerp(.029,.173,_Dynamic);
                float3 haze=lerp(float3(.62,.68,.704),float3(.227,.32,.434),_Night);
                col=lerp(col,haze,(1-exp(-max(d-7.,0)*.018))*(1.-_Dynamic));
                return float4(col,1);
            }
            ENDCG
        }
    }
}

