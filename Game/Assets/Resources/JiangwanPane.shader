Shader "Nanhui/JiangwanPane" {
    Properties { _Grain("Surface detail",2D)="gray"{} }
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass {
            Tags { "LightMode"="UniversalForwardOnly" }
            Blend SrcAlpha OneMinusSrcAlpha
            Cull Off
            ZWrite Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_Grain);
            SAMPLER(sampler_Grain);
            struct Varyings {
                float4 pos:SV_POSITION;
                float3 ws:TEXCOORD0;
                half3 n:TEXCOORD1;
            };
            Varyings vert(float4 p:POSITION,float3 n:NORMAL){
                Varyings o;
                o.ws=TransformObjectToWorld(p.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                o.n=TransformObjectToWorldNormal(n);
                return o;
            }
            // Each physical pane has its own normal. Sky luminance, a soft
            // reflected horizon and old glass ripple cost no secondary views.
            half4 frag(Varyings i):SV_Target{
                float3 v=normalize(_WorldSpaceCameraPos-i.ws);
                float2 uv=float2(i.ws.x+i.ws.z*.817,i.ws.y);
                half3 marks=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(.069,.037)).rgb-.5;
                half3 n=normalize(i.n+marks*half3(.037,.021,.037));
                half3 r=reflect(-v,n);
                half a=1-abs(dot(v,n));
                half edge=a*a*a;
                Light sun=GetMainLight();
                half day=saturate(dot(sun.color,half3(.24,.48,.28)));
                half light=saturate(r.y*1.8+.3);
                half3 bright=lerp(half3(.43,.61,.73),half3(.104,.38,.52),light);
                half3 sky=bright*(.085+day*.525)+.096*sun.color;
                half3 street=half3(.036,.092,.087)*(.16+day*.82);
                half shine=smoothstep(.03,.31,r.y+marks.r*.037);
                half3 reflected=lerp(street,sky,shine);
                half facing=saturate(dot(r,sun.direction));
                reflected+=sun.color*.58*pow(facing,194);
                // Avoid a screen-wide tint when looking out from the hall.
                half weight=lerp(.108,.485,smoothstep(-.07,.08,dot(v,i.n)));
                return half4(reflected,saturate(weight+.367*edge+marks.g*.069));
            }
            ENDHLSL
        }
    }
}
