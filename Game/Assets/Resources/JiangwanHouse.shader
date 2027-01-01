Shader "Nanhui/JiangwanHouse" {
    Properties {
        _Grain("House plaster",2D)="gray"{}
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
                half grade:TEXCOORD2;
            };
            Varyings vert(float4 p:POSITION,float3 n:NORMAL,half4 paint:COLOR){
                Varyings o;
                o.ws=TransformObjectToWorld(p.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                o.n=TransformObjectToWorldNormal(n);
                o.paint=paint;
                // The receiving shed follows the 8.4% cart incline. The
                // lower quay has its own level. Both are planar per face.
                float3 w=o.ws;
                o.grade=w.x>34 && w.z>33?-3.36:step(10.4,w.z)*.39;
                if(w.x>28.5 && w.z>11.84 && w.z<14.6)o.grade=(18.6-w.x)*.084;
                return o;
            }
            half4 frag(Varyings i):SV_Target{
                float3 p=i.ws;
                half3 n=normalize(i.n);
                half3 view=normalize(_WorldSpaceCameraPos-p);
                float2 uv=abs(n.y)>.72?p.xz:float2(abs(n.x)>.72?p.z:p.x,p.y);
                half3 grain=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*.574).rgb-.5;
                half3 stain=SAMPLE_TEXTURE2D(_Grain,sampler_Grain,uv*float2(.236,.033)).rgb-.5;
                half rough=i.paint.a;
                half plaster=smoothstep(.69,.77,rough);
                half pane=1-smoothstep(.235,.31,rough);
                half3 base=i.paint.rgb*(1+grain.r*.09+grain.g*.16+stain.b*.12);
                // Repaired red-brick return wall. Keep the bond in world metres.
                if(rough>.856){
                    float2 cell=uv/float2(.262,.092);
                    float2 width=max(fwidth(cell),.0005);
                    cell.x+=frac(floor(cell.y)*.5);
                    float2 id=frac(floor(cell)*float2(.1483,.2719));
                    half fire=frac(45.32*id.x*id.y+id.x+id.y)-.5;
                    base*=1+fire*half3(.36,.245,.22)*(1-smoothstep(.29,.8,width.y));
                    float2 d=.5-abs(frac(cell)-.5);
                    half2 seam=1-smoothstep(float2(.006,.023),float2(.023,.069)+width,d);
                    half mortar=max(seam.x,seam.y)*(1-smoothstep(.19,.63,width.y));
                    base=lerp(base,half3(.244,.22,.181),mortar*.49);
                }else if(abs(rough-.641)<.005){
                    // Rolled steel shutters at the closed ends of the
                    // street. Fade the grooves before they become subpixel.
                    float stripe=uv.y/.118;
                    float fw=max(.001,fwidth(stripe));
                    half fade=1-smoothstep(.22,.68,fw);
                    half band=cos(stripe*6.2831853);
                    base*=1+fade*(.139*band-.21*smoothstep(.56,.94,band));
                }else if(abs(rough-.655)<.005){
                    // The post-war service wing has 75 mm glazed squares.
                    float2 cell=uv/.075;
                    float2 width=max(fwidth(cell),.0005);
                    float2 d=.5-abs(frac(cell)-.5);
                    half2 grout=1-smoothstep(.012,.032+width,d);
                    half fade=1-smoothstep(.21,.65,max(width.x,width.y));
                    base*=1-.29*max(grout.x,grout.y)*fade;
                }
                // Lime salts and splashback follow each local pavement.
                // The east quay stands 3.36 m below the main street.
                if(p.z>2.45 && p.y<1.32){
                    half above=p.y-i.grade;
                    half tide=1-smoothstep(.036,.362,above+grain.g*.15+stain.g*.37);
                    half salt=1-smoothstep(.02,.14,abs(above-.255+stain.g*.218));
                    base*=1-tide*half3(.38,.295,.322);
                    base+=half3(.029,.022,.013)*salt*saturate(rough-.32);
                }
                half runoff=1-smoothstep(-.257,-.064,stain.g);
                half sill=1-smoothstep(.036,.417,abs(p.y-6.89));
                base*=1-plaster*runoff*(.121+sill*.212);
                n=normalize(n+grain*(.025+plaster*.123));
                Light sun=GetMainLight(TransformWorldToShadowCoord(p));
                half3 sky=max(SampleSH(n),half3(.027,.03,.034));
                half3 direct=sun.color*sun.shadowAttenuation;
                half3 h=SafeNormalize(view+sun.direction);
                half glint=pow(saturate(dot(n,h)),lerp(94,12,rough));
                half3 bounce=sun.color*half3(.066,.039,.018)*saturate(-n.z);
                // The narrow lane picks up warm diffuse light from the
                // plaster wall opposite, without a new per-pixel point light.
                half lane=smoothstep(2.28,2.86,p.z)*(1-smoothstep(4.16,7.19,p.y));
                bounce+=sun.color*half3(.031,.022,.013)*lane*(.32+.68*abs(n.z));
                half3 color=base*(sky*.96+bounce+direct*saturate(dot(n,sun.direction))*.68);
                color+=direct*glint*(1-rough)*.073;
                // Imitation panes only on the sealed upper and flanking rooms.
                // The three windows into the tea room remain separate, real apertures.
                half3 r=reflect(-view,n);
                half horizon=smoothstep(.13,.43,r.y+.054*stain.g);
                color+=pane*lerp(half3(.017,.026,.018),half3(.077,.123,.163),horizon)
                       *saturate(.1+sun.color.g)*(.58+.31*stain.b);
                return half4(color,1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
