Shader "Nanhui/JiangwanFlags" {
    Properties {
        _BaseMap("Ferry stonework",2D)="white"{}
        _Grain("Granite",2D)="gray"{}
        _BaseColor("Base",Color)=(1,1,1,1)
        _Cull("Cull",Float)=2
        _Cutoff("Alpha",Range(0,1))=.5
    }
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass {
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);
            TEXTURE2D(_Grain);
            SAMPLER(sampler_Grain);
            struct Varyings{
                float4 pos:SV_POSITION;
                float3 ws:TEXCOORD0;
                half3 n:TEXCOORD1;
                float2 uv:TEXCOORD2;
                half3 sky:TEXCOORD3;
            };
            Varyings vert(float4 p:POSITION,float3 n:NORMAL,float2 uv:TEXCOORD0){
                Varyings o;
                o.ws=TransformObjectToWorld(p.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                o.n=TransformObjectToWorldNormal(n);
                o.uv=uv;
                o.sky=max(SampleSH(o.n),half3(.021,.026,.033));
                return o;
            }
            half4 frag(Varyings i):SV_Target{
                half3 stone=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb;
                half3 grit=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,i.uv*31.67).rgb-.5;
                Light sun=GetMainLight(TransformWorldToShadowCoord(i.ws));
                half3 n=normalize(i.n+.14*grit);
                half3 lit=sun.color*(sun.shadowAttenuation*saturate(dot(n,sun.direction))*.73);
                return half4(stone*(1+grit.r*.26+grit.g*.15)*(i.sky*.96+lit),1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
