Shader "Nanhui/IceRoomContact"
{
    Properties {
        _Occlusion("Stationary visibility loss",2D)="black"{}
        _BakedStrength("Contact bake",Range(0,1))=1
    }
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-10" "RenderType"="Transparent" }
        Pass {
            ZWrite Off
            Blend DstColor Zero
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Occlusion);
            SAMPLER(sampler_Occlusion);
            float _BakedStrength;
            struct Interpolators { float4 position:SV_POSITION; float2 uv:TEXCOORD0; };
            Interpolators vert(float4 p:POSITION, float2 uv:TEXCOORD0){
                Interpolators o;
                o.position = TransformObjectToHClip(p.xyz);
                o.uv = uv;
                return o;
            }
            half4 frag(Interpolators i):SV_Target {
                if(i.uv.x>1.5){
                    float2 uv=i.uv-float2(2,0);
                    half2 loss=SAMPLE_TEXTURE2D(_Occlusion,sampler_Occlusion,uv).rg*_BakedStrength;
                    half3 ambient=1-loss.r*half3(.83,.88,.92);
                    // Occlusion of warm fixtures leaves the cooler sky fill.
                    half3 lamps=1-loss.g*half3(1,.94,.82);
                    return half4(ambient*lamps,1);
                }
                float2 pos=i.uv*2-1;
                float fade = saturate(1 - dot(pos,pos));
                return half4(1 - fade * fade * float3(.53,.56,.57),1);
            }
            ENDHLSL
        }
    }
}
