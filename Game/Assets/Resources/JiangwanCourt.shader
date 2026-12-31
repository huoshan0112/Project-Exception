Shader "Nanhui/JiangwanCourt" {
    Properties {
        _Grain("Surface variation",2D)="gray"{}
        _Kind("Trim, slab, plaster or timber",Float)=0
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
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_Grain);
            SAMPLER(sampler_Grain);
            CBUFFER_START(UnityPerMaterial)
                half _Kind;
            CBUFFER_END
            struct Varyings {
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
            // Pale cement tiles. A single indigo-and-ochre course traces
            // the edge of the well, with the pattern fading into the grout.
            half3 tiles(float2 at,float2 field,half3 grain){
                float2 cell=at/.236;
                float2 width=max(fwidth(cell),.0001);
                float aa=max(width.x,width.y);
                float2 d=abs(frac(cell)-.5);
                half2 edge=smoothstep(.482-width,.497,d);
                half close=1-smoothstep(.11,.51,aa);
                float2 index=floor(cell);
                float2 match=abs(index+.5)*.236-field;
                float border=max(match.x,match.y);
                half course=step(-.021,border)*(1-step(.215,border));
                half3 plain=half3(.42,.353,.262)*(1+.095*grain.b);
                half3 ink=half3(.042,.116,.108);
                half3 rust=half3(.286,.106,.061);
                float diagonal=d.x+d.y;
                half large=1-smoothstep(.376-aa,.386+aa,diagonal);
                half small=1-smoothstep(.154-aa,.165+aa,max(d.x,d.y));
                half3 mark=lerp(ink,plain,large);
                mark=lerp(mark,rust,small);
                half3 body=lerp(plain,mark,course*close);
                return lerp(body,half3(.122,.113,.087),max(edge.x,edge.y)*close*.484);
            }
            half4 frag(Varyings i, FRONT_FACE_TYPE face:FRONT_FACE_SEMANTIC):SV_Target{
                float3 p=i.ws;
                half3 n=normalize(i.n)*IS_FRONT_VFACE(face,1,-1);
                half3 view=normalize(_WorldSpaceCameraPos-p);
                float2 toWell=p.xz-float2(-8.995,8.575);
                float2 field=float2(1.655,1.555);
                float2 ext=abs(toWell)-field;
                half skylight=1-smoothstep(-.42,3.75,max(ext.x,ext.y));
                float2 uv=abs(n.y)>.75?p.xz:float2(abs(n.x)>.7?p.z:p.x,p.y);
                half3 grain=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*.682).rgb-.5;
                half3 age=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(.295,.049)).rgb-.5;
                half3 base=i.paint.rgb;
                half rough=i.paint.a;
                float h=p.y-(p.y>4.045?4.06:0);
                if(_Kind>.5 && _Kind<1.5){
                    bool floorFace=n.y>.75 && p.y<4.35;
                    base=floorFace?tiles(toWell,field,grain):half3(.538,.459,.344);
                    if(floorFace){
                        half perimeter=saturate(min(abs(p.z-4.79),abs(p.z-11.96))*2.1);
                        base*=.64+.36*perimeter;
                        float2 d=abs(abs(toWell)-field);
                        base*=.58+.42*smoothstep(.021,.26,length(d));
                        float2 table=float2(p.x< -9?-11.927:-5.677,p.x< -9?8.67:8.471);
                        if(p.y<1){
                            float2 local=abs(p.xz-table);
                            base*=.395+.605*smoothstep(.21,1.11,length(local));
                            local.y=abs(local.y-(p.x< -9?1.029:.917));
                            base*=.67+.33*smoothstep(.027,.401,length(local));
                            base*=.46+.54*smoothstep(.018,.115,length(abs(local-.158)));
                            float2 planter=(p.xz-float2(-9.798,9.169))*float2(.936,1.1);
                            base*=.455+.545*smoothstep(.266,.982,length(planter));
                        }
                    }
                    rough=floorFace?.544:.89;
                }else if(_Kind>1.5 && _Kind<2.5){
                    half wear=1-smoothstep(.064,.685,h+age.g*.246);
                    half splash=1-smoothstep(.04,.49,abs(h-1.15)+age.b*.24);
                    base=lerp(half3(.626,.524,.383),half3(.239,.204,.155),
                              saturate(.53*wear+.39*splash+.29*age.b+.155*age.g));
                    rough=.83;
                }else if(_Kind>2.5){
                    half wood=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(1.48,.078)).g;
                    float2 panel=abs(frac(uv/float2(.381,.786))-.5);
                    half relief=smoothstep(.383,.438,max(panel.x,panel.y));
                    base=lerp(half3(.12,.048,.019),half3(.247,.099,.037),wood)*(1-relief*.159);
                    rough=.493;
                }
                base*=1+grain.r*.087+grain.g*.136+age.b*.134;
                n=normalize(n+grain*(.031+.052*rough));
                Light sun=GetMainLight(TransformWorldToShadowCoord(p));
                half3 sky=max(SampleSH(n),half3(.022,.032,.041));
                half3 direct=sun.color*sun.shadowAttenuation;
                half3 reflectDir=SafeNormalize(view+sun.direction);
                half gloss=pow(saturate(dot(n,reflectDir)),lerp(75,13,rough));
                // Warm spill from the two existing dining pendants. The
                // opening is daylit. Neither adds a shadow map or camera.
                half lamp=(1-smoothstep(2.55,4.35,p.y))*(1-.72*skylight);
                half3 returnLight=half3(.258,.161,.082)*(.46+.85*lamp);
                half behind=1-smoothstep(10.48,12.07,p.z);
                half ceilingShadow=1-smoothstep(2.824,3.913,h);
                half3 fill=sky*(.511+.674*skylight+.151*behind)+returnLight;
                if(_Kind>1.5)fill*=.768+.232*ceilingShadow;
                half3 light=direct*saturate(dot(n,sun.direction))*.73+fill;
                return half4(base*light+direct*gloss*(1-rough)*.071,1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
