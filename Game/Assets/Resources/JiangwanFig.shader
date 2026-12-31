Shader "Nanhui/JiangwanFig" {
    Properties {
        _Grain("Bark",2D)="gray"{}
        _Foliage("Foliage",Float)=0
        _BaseMap("Base texture",2D)="white"{}
        _BaseColor("Tint",Color)=(1,1,1,1)
        _Cull("Cull",Float)=2
        _Cutoff("Alpha",Range(0,1))=.5
    }
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass {
            Tags { "LightMode"="UniversalForwardOnly" }
            Cull [_Cull]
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
                half _Foliage;
            CBUFFER_END
            struct Varyings{
                float4 pos:SV_POSITION;
                float3 ws:TEXCOORD0;
                half3 n:TEXCOORD1;
                float2 uv:TEXCOORD2;
                half3 tint:TEXCOORD3;
            };
            Varyings vert(float4 p:POSITION,float3 n:NORMAL,float2 uv:TEXCOORD0,half4 tint:COLOR){
                Varyings o;
                o.ws=TransformObjectToWorld(p.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                o.n=TransformObjectToWorldNormal(n);
                o.uv=uv;
                o.tint=tint.rgb;
                return o;
            }
            half4 frag(Varyings i, FRONT_FACE_TYPE face:FRONT_FACE_SEMANTIC):SV_Target{
                half3 n=normalize(i.n);
                Light sun=GetMainLight(TransformWorldToShadowCoord(i.ws));
                half3 direct=sun.color*sun.shadowAttenuation;
                half3 sky=max(SampleSH(n),half3(.021,.026,.032));
                if(_Foliage>.5){
                    // Light through a thin blade warms its underside. Use
                    // real folded geometry for the outline and cast shadow.
                    n*=IS_FRONT_VFACE(face,1,-1);
                    half incidence=dot(n,sun.direction);
                    half3 through=half3(1.21,.91,.41)*saturate(-incidence);
                    float width=max(.009,fwidth(i.uv.x));
                    half rib=(1-smoothstep(.0,width+.014,abs(i.uv.x-.5)))*saturate(.028/width);
                    half3 base=i.tint*(1+rib*.48);
                    half3 glow=sky*half3(1.12,.95,.76)+sun.color*half3(.071,.047,.022)
                              +direct*(saturate(incidence)+through)*.74;
                    half3 h=SafeNormalize(sun.direction+GetWorldSpaceNormalizeViewDir(i.ws));
                    half sheen=pow(saturate(dot(n,h)),14)*.054*saturate(incidence*3);
                    return half4(base*glow+direct*sheen,1);
                }
                // Longitudinal UVs follow each bough into the fork.
                float2 uv=i.uv*float2(1,.238);
                half3 broad=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv).rgb;
                half3 grain=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(3.0,3.9)).rgb;
                half groove=smoothstep(.49,.79,broad.g*.75+grain.g*.25);
                half3 bark=lerp(half3(.064,.038,.021),half3(.229,.159,.101),broad.b);
                bark*=.74+.37*grain.r+.22*broad.g-.43*groove;
                half moss=(1-smoothstep(-3.36,-2.14,i.ws.y))*smoothstep(.28,.69,grain.b);
                bark=lerp(bark,half3(.058,.082,.029),moss*.78);
                n=normalize(n+.207*(grain-.5));
                half bounce=.86+.24*saturate(n.y+.47);
                return half4(bark*((sky*1.12+sun.color*.061)*i.tint*bounce
                             +direct*saturate(dot(n,sun.direction))*.8),1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
