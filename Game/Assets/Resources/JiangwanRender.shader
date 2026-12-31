Shader "Nanhui/JiangwanRender" {
    Properties {
        _Grain("Exposed aggregate",2D)="gray"{}
        _BaseMap("Base texture",2D)="white"{}
        _BaseColor("Mineral",Color)=(.82,.774,.698,1)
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
            TEXTURE2D(_Grain);
            SAMPLER(sampler_Grain);
            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
            CBUFFER_END
            struct Varyings{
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
            half4 frag(Varyings i):SV_Target{
                float3 p=i.ws;
                half3 N=normalize(i.n);
                float2 d=p.xz-float2(24.6,34);
                float u=p.z<34?5*atan2(d.x,-d.y):p.z*sign(d.x);
                // A radial wall has constant polar angle. Use the radius for
                // its local coordinate to avoid stripes across the end cap.
                if(p.z<34 && abs(dot(d,N.xz))<.48*length(d))u=length(d);
                if(p.z>=34 && abs(N.z)>.62)u=p.x;
                float2 uv=abs(N.y)>.78?p.xz:float2(u,p.y);
                // The three projections retain mip filtering through corners.
                half3 chip=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*.417).rgb;
                half3 wash=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(.104,.047)).rgb;
                half3 drain=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(.234,.007)).rgb;
                half underside=saturate(-N.y);
                half drip=1-smoothstep(.29,.595,drain.g*.73+wash.b*.27);
                half close=min(abs(p.y-.83),min(abs(p.y-3.69),abs(p.y-5.16)));
                half seam=1-smoothstep(.043,.365,close);
                half foot=1-smoothstep(-3.27,-2.52,p.y);
                half shade=saturate(.095+wash.b*.16+underside*.32+foot*.28+
                                  seam*.128+drip*(.144+seam*.219));
                half fleck=smoothstep(.778,.936,chip.r);
                half3 pigment=_BaseColor.rgb*(.99+.207*(chip.r-.5)+.14*(chip.g-.5)+.12*(wash.g-.5));
                pigment=lerp(pigment,half3(.139,.113,.092),saturate(fleck*.354+shade*.72));
                half3 normal=normalize(N+.113*(chip-.5));
                Light sun=GetMainLight(TransformWorldToShadowCoord(p));
                half3 ambient=max(SampleSH(normal)*.93,half3(.022,.027,.034))*(1-.37*shade);
                half3 light=sun.color*(sun.shadowAttenuation*saturate(dot(normal,sun.direction))*.7);
                return half4(pigment*(ambient+light),1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
