Shader "Nanhui/JiangwanCounter" {
    Properties {
        _Grain("Counter wear",2D)="gray"{}
        _BaseMap("Base texture",2D)="white"{}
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
            TEXTURE2D(_Grain);
            SAMPLER(sampler_Grain);
            struct Varyings{
                float4 pos:SV_POSITION;
                float3 ws:TEXCOORD0;
                half3 n:TEXCOORD1;
                half4 paint:COLOR;
            };
            Varyings vert(float4 p:POSITION,float3 n:NORMAL,half4 paint:COLOR){
                Varyings o;
                o.ws=TransformObjectToWorld(p.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                o.n=TransformObjectToWorldNormal(n);
                o.paint=paint;
                return o;
            }
            half4 frag(Varyings i):SV_Target{
                float3 p=i.ws;
                half3 n=normalize(i.n);
                half3 view=normalize(_WorldSpaceCameraPos-p);
                float2 uv=float2(p.z+.37*p.x,p.y+.61*p.x);
                half2 grain=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(.72,4.5)).rg-.5;
                n=normalize(n+half3(grain.x,grain.y,grain.x)*.046);
                Light sun=GetMainLight(TransformWorldToShadowCoord(p));
                half3 sky=SampleSH(n)*.86;
                // Bounce under the existing row of fluorescent boxes.
                // Local falloff per bay keeps the rear wall in shade.
                float dz=p.z-35.95;
                half z=dz-3.876*clamp(round(dz/3.876),0,2);
                half extension=step(1.938,dz);
                half3 toBulb=half3(30.28+extension*1.2-p.x,-.857-p.y,-.42*z);
                half attenuation=1/(.77+dot(toBulb,toBulb));
                half3 L=normalize(toBulb);
                half3 H=normalize(L+view);
                half diffuse=saturate(.254+.746*dot(n,L));
                half rough=i.paint.a;
                half white=pow(saturate(dot(n,H)),lerp(114,17,rough))*(1-rough);
                half3 lamp=half3(1,.709,.451)*attenuation;
                half3 ambient=sky+sun.color*sun.shadowAttenuation*saturate(dot(n,sun.direction))*.69;
                half3 front=half3(.108,.074,.047)*saturate(.5+.5*n.x);
                half3 pigment=i.paint.rgb*(1+.163*grain.x+.216*grain.y);
                half belt=smoothstep(-3.35,-2.47,p.y);
                half grime=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,p.zy*float2(.54,.248)).b;
                half wood=saturate((rough-.49)*7)*saturate((pigment.r-pigment.b)*6);
                half3 fade=lerp(half3(.059,.043,.029),half3(.317,.243,.177),grime);
                pigment=lerp(pigment,fade,.22*wood);
                pigment*=lerp(.44,1,smoothstep(.05,.81,belt+.247*grime));
                return half4(pigment*(ambient+front+lamp*(.237+diffuse*1.19))+lamp*white*.41,1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
