Shader "Nanhui/IceGlass" {
    Properties {
        _PaneReflection("Reflected room", 2D)="black"{}
        _PlanarWeight("Local projection", Float)=0
        _Reflectivity("Reflection gain", Float)=1
        _Cooler("Condensation", Float)=0
        _Silvered("Silver backing", Float)=0
        _Laminated("Double glazing", Float)=0
    }
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+3" "RenderType"="Transparent" }
        Pass {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/EntityLighting.hlsl"
            TEXTURE2D(_PaneReflection);
            SAMPLER(sampler_PaneReflection);
            float4x4 _PaneVP;
            float _PlanarWeight, _Reflectivity, _Cooler, _Laminated, _Silvered;
            struct Varyings {
                float4 pos:SV_POSITION;
                float3 worldPos:TEXCOORD0;
                float3 normal:TEXCOORD1;
            };
            Varyings vert(float4 p:POSITION,float3 n:NORMAL){
                Varyings o;
                o.worldPos=TransformObjectToWorld(p.xyz);
                o.pos=TransformWorldToHClip(o.worldPos);
                o.normal=TransformObjectToWorldNormal(n);
                return o;
            }
            float hash(float2 p){
                float3 q=frac(p.xyx*float3(.1031,.103,.0973));
                q+=dot(q,q.yzx+33.33);
                return frac((q.x+q.y)*q.z);
            }
            float noise(float2 p){
                float2 a=floor(p), b=frac(p);
                b=b*b*(3-2*b);
                return lerp(lerp(hash(a),hash(a+float2(1,0)),b.x),
                            lerp(hash(a+float2(0,1)),hash(a+1),b.x),b.y);
            }
            half4 frag(Varyings i):SV_Target{
                float3 v=GetWorldSpaceNormalizeViewDir(i.worldPos);
                float3 n=normalize(i.normal);
                float cosine=saturate(dot(n,v));
                float2 p=lerp(i.worldPos.xy,i.worldPos.zy,_Silvered);
                // A pair of interfaces. No punctual-light lobe from the invisible fill lamps.
                float fresnel=.042+.958*pow(1-cosine,5);
                float sheet=2*fresnel/(1+fresnel);
                float glazing=2*sheet/(1+sheet);
                float reflectance=lerp(sheet,glazing,_Laminated)*_Reflectivity;
                float haze=noise(p*float2(5.5,4.5));
                float streak=noise(p*float2(99,3.9));
                float condensation=_Cooler*smoothstep(.45,.94,haze+.12*streak);
                float dirt=.012+.022*haze+.011*streak+.059*condensation;
                float3 r=reflect(-v,n);
                half4 env=SAMPLE_TEXTURECUBE_LOD(unity_SpecCube0,samplerunity_SpecCube0,r,1.55);
                half3 light=DecodeHDREnvironment(env,unity_SpecCube0_HDR);
                if(_PlanarWeight>0){
                    float4 q=mul(_PaneVP,float4(i.worldPos,1));
                    float2 uv=q.xy/max(.001,q.w)*.5+.5;
                    uv+=(float2(haze,noise(p*10))-.5)*lerp(.0019,.00051,_Silvered);
                    half3 planar=SAMPLE_TEXTURE2D_LOD(_PaneReflection,sampler_PaneReflection,
                        saturate(uv),lerp(.15+.41*streak+1.7*condensation,.07,_Silvered)).rgb;
                    light=lerp(light,planar,_PlanarWeight);
                }
                if(_Silvered>.5){
                    float age=noise(p*24)*.038+.029*streak;
                    return half4(light*half3(.696,.736,.708)*(1-age)+.011*haze,1);
                }
                half alpha=lerp(dirt,1,reflectance);
                half3 tint=half3(.066,.146,.151);
                return half4(light*reflectance+tint*dirt*(1-reflectance),alpha);
            }
            ENDHLSL
        }
    }
}
