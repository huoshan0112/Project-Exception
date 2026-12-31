Shader "Nanhui/IceRain"
{
    Properties { _Wet ("Water", Range(0,1)) = 0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-20" "RenderType"="Transparent" }
        Pass
        {
            ZWrite Off
            Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_ReflectedShop);
            SAMPLER(sampler_ReflectedShop);
            float4x4 _ReflectionVP;
            float _Wet, _Rain, _Seconds;
            struct Varyings { float4 clip:SV_POSITION; float3 world:TEXCOORD0; };
            Varyings vert(float4 vertex:POSITION){
                Varyings v;
                v.world=TransformObjectToWorld(vertex.xyz);
                v.clip=TransformWorldToHClip(v.world);
                return v;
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
                float2 p=i.world.xz;
                float rough=noise(p*17);
                float patches=noise(p*float2(1.27,1.9))*.68+noise(p*5)*.26+rough*.06;
                // Roof ends at z=-2.1. Wind carries a little moisture under the lip.
                float exposed=smoothstep(1.77,2.47,-p.y+.42*(patches-.5));
                float film=exposed*_Wet;
                float puddle=smoothstep(.36,.64,patches+.6*(film-1));
                float4 reflected=mul(_ReflectionVP,float4(i.world,1));
                float2 uv=reflected.xy/max(.001,reflected.w)*.5+.5;
                float ripple=0;
                if(_Rain>0){
                    float2 tile=mul(float2x2(.8,-.6,.6,.8),p)*3.1;
                    float2 cell=floor(tile);
                    float seed=hash(cell);
                    float phase=_Seconds*(.76+seed*.58)+seed*13;
                    float2 cycle=cell+floor(phase)*3.17;
                    float2 jitter=float2(hash(cycle),hash(cycle+18.1))-.5;
                    float2 offset=frac(tile)-.5+jitter*.48;
                    float age=saturate(frac(phase)*1.76);
                    float wave=length(offset)-age*.24;
                    ripple=_Rain*(1-age)*smoothstep(.04,.18,age)
                        *(1-smoothstep(.004,.034,abs(wave)))*(.22+.78*puddle);
                    uv+=offset*ripple*.083;
                }
                uv+=(float2(noise(p*8),rough)-.5)*float2(.009,.021);
                half3 light=SAMPLE_TEXTURE2D_LOD(_ReflectedShop,sampler_ReflectedShop,saturate(uv),lerp(3.6,1.25,puddle)).rgb;
                float grazing=1-saturate(GetWorldSpaceNormalizeViewDir(i.world).y);
                float weight=lerp(.09,.57,puddle)*(.5+grazing*grazing);
                return half4(light*weight+.052*ripple, film*lerp(.39,.82,puddle));
            }
            ENDHLSL
        }
    }
}
