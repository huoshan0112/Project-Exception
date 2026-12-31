Shader "Nanhui/JiangwanBank" {
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass {
            Tags { "LightMode"="UniversalForwardOnly" }
            Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct Varyings {
                float4 pos:SV_POSITION;
                float3 ws:TEXCOORD0;
                half3 n:TEXCOORD1;
                float2 uv:TEXCOORD2;
                half4 tint:COLOR;
            };
            Varyings vert(float4 p:POSITION,float3 n:NORMAL,float2 uv:TEXCOORD0,half4 tint:COLOR){
                Varyings o;
                o.ws=TransformObjectToWorld(p.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                o.n=TransformObjectToWorldNormal(n);
                o.uv=uv;
                o.tint=tint;
                return o;
            }
            float hash(float2 p){
                float3 v=frac(p.xyx*float3(.1031,.11369,.13787));
                v+=dot(v,v.yzx+19.19);
                return frac((v.x+v.y)*v.z);
            }
            half4 frag(Varyings i):SV_Target{
                Light sun=GetMainLight();
                half day=saturate(dot(sun.color,half3(.23,.52,.25)));
                half3 sky=half3(.42,.642,.84)*(.044+day*.78)+.083*sun.color;
                half3 wall=i.tint.rgb*i.tint.rgb;
                half facing=saturate(dot(i.n,sun.direction));
                half3 base=wall*(half3(.19,.221,.277)*(.228+day)+sun.color*(.093+.483*facing));
                half mode=round(i.tint.a*255);
                float2 width=max(fwidth(i.uv)*.58,.012);
                float2 d=abs(frac(i.uv)-.5);
                float2 frame=mode>1.5?float2(.402,.374):float2(.304,.264);
                float2 window=1-smoothstep(frame-width,frame+width,d);
                float fade=1-smoothstep(.42,1.1,max(width.x,width.y));
                if(mode>.5 && mode<2.5){
                    half light=hash(floor(i.uv));
                    half3 glass=mode>1.5?lerp(sky*.22,sky*.78,saturate(i.ws.y*.021)):sky*.101;
                    glass*=.673+light*.526;
                    glass+=step(.788,light)*(1-day)*half3(.886,.504,.191);
                    base=lerp(base,glass,lerp(.33,window.x*window.y,fade));
                }
                if(mode>2.5 && mode<3.5)base+=half3(2.89,1.372,.478);
                if(mode>3.5 && mode<4.5){
                    float fleck=hash(floor(i.ws.xy*3.9));
                    base*=lerp(.46,1.39,saturate(.5+.33*i.n.y+.28*(fleck-.5)+.084*i.ws.y));
                }
                if(mode>4.5){
                    half mortar=1-smoothstep(.423-width.y,.51+width.y,d.y);
                    base*=(.49+.46*mortar)*(.52+.48*smoothstep(-4.86,-2.05,i.ws.y));
                }
                if(i.ws.z>113)base*=lerp(.58,.91,smoothstep(-1,6,i.ws.y));
                half haze=smoothstep(104,153,i.ws.z);
                half3 mist=lerp(sky,half3(.66,.746,.82)*day+sun.color*.033,.52);
                return half4(lerp(base,mist,.061+.676*haze),1);
            }
            ENDHLSL
        }
    }
}
