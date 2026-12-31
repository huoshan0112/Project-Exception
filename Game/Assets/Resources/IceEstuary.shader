Shader "Nanhui/IceEstuary" {
    Properties { _Jiangwan("Extended bank",Float)=0 }
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass {
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            float _Jiangwan;
            struct Varyings {
                float4 pos:SV_POSITION;
                float3 ws:TEXCOORD0;
            };
            Varyings vert(float4 p:POSITION){
                Varyings o;
                o.ws=TransformObjectToWorld(p.xyz);
                o.pos=TransformWorldToHClip(o.ws);
                return o;
            }
            // Suppress fine bands as their projected wavelength approaches
            // a pixel. The reach needs no planar camera or depth copy.
            float wave(float phase){
                return sin(phase)*(1-smoothstep(.8,3.0,fwidth(phase)));
            }
            float2 hash22(float2 p){
                float3 v=frac(p.xyx*float3(.1031,.11369,.13787));
                v+=dot(v,v.yzx+19.19);
                return frac((v.xx+v.yz)*v.zy);
            }
            float2 ripple(float2 p){
                float2 k=floor(p),f=frac(p);
                f=f*f*(3-2*f);
                return lerp(lerp(hash22(k),hash22(k+float2(1,0)),f.x),
                            lerp(hash22(k+float2(0,1)),hash22(k+1),f.x),f.y)-.5;
            }
            half4 frag(Varyings i):SV_Target{
                float2 p=i.ws.xz;
                float t=_Time.y;
                float2 swell=ripple(p*float2(.83,2.51)+t*float2(.14,-.41));
                float2 chop=ripple(p*float2(2.17,8.17)+t*float2(-.29,.525)+swell*.63);
                float a=wave(.78*p.x+3.21*p.y+1.019*t+3.79*swell.x);
                float b=wave(2.77*p.x-8.78*p.y+.81*t+1.252*a+3.32*chop.y);
                float c=wave(.19*p.x+18.44*p.y-2.02*t+1.26*b+3.45*chop.x);
                float3 v=normalize(_WorldSpaceCameraPos-i.ws);
                float3 n=normalize(float3(.023*a+.039*chop.x+.033*swell.x,1,.031*b+.023*c+.113*swell.y+.102*chop.y));
                float3 r=reflect(-v,n);
                Light sun=GetMainLight();
                half3 light=sun.color;
                half3 sky=SampleSH(float3(0,1,0))*.39+.22*light;
                float f=.09+.82*pow(1-saturate(dot(n,v)),4);
                // Intersect a reflected ray with the simplified far-bank
                // elevation. Match the navigation light to the actual lantern.
                float2 bank=i.ws.xy+r.xy*(lerp(63,106.13,_Jiangwan)-i.ws.z)/max(.1,r.z);
                float dist=abs(bank.x-34.13);
                float tower=1-smoothstep(1.48,2.31,dist);
                float farHeight=5.1+2.7*hash22(floor(bank.x/7)).x;
                float horizon=lerp(farHeight,lerp(20.1,4.41,_Jiangwan),tower);
                float skyline=smoothstep(horizon-1,horizon+1,bank.y);
                half3 reflection=lerp(sky*half3(.285,.344,.416),sky,skyline);
                reflection+=half3(1,.538,.139)*tower*(1-smoothstep(.68,1.44,abs(bank.y-lerp(19.26,3.844,_Jiangwan))));
                half3 water=lerp(half3(.022,.074,.091)*(.29+light*.52)*(.89+.089*b),reflection,f);
                float glint=smoothstep(.59,.94,.22*a+.34*b+.38*c+.37*chop.x);
                water+=light*(glint*.267+.817*pow(saturate(dot(sun.direction,r)),62));
                return half4(water,1);
            }
            ENDHLSL
        }
    }
}
