Shader "Nanhui/IceRoomContact"
{
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-10" "RenderType"="Transparent" }
        Pass {
            ZWrite Off
            Blend DstColor Zero
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct Interpolators { float4 position:SV_POSITION; float2 uv:TEXCOORD0; };
            Interpolators vert(float4 p:POSITION, float2 uv:TEXCOORD0){
                Interpolators o;
                o.position = TransformObjectToHClip(p.xyz);
                o.uv = uv * 2 - 1;
                return o;
            }
            half4 frag(Interpolators i):SV_Target {
                float fade = saturate(1 - dot(i.uv,i.uv));
                return half4(1 - fade * fade * float3(.53,.56,.57),1);
            }
            ENDHLSL
        }
    }
}
