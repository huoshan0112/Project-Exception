Shader "Nanhui/HarbourSky"
{
    Properties {
        _Horizon ("Horizon", Color)=(1,1,1,1)
        _High ("Upper sky", Color)=(.2,.43,.8,1)
        _Cloud ("Cloud rim", Color)=(1,1,1,1)
        _SunDir ("Light direction", Vector)=(0,1,0,0)
        _Density ("Humidity", Float)=0
        _SunGain ("Sun scatter", Float)=0
    }
    SubShader {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass {
            HLSLPROGRAM
            #pragma vertex skyVert
            #pragma fragment skyFrag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct Sky { float4 pos:SV_POSITION; float3 dir:TEXCOORD0; };
            float4 _Horizon,_High,_Cloud,_SunDir;
            float _Density,_SunGain;
            Sky skyVert(float3 p:POSITION){
                Sky o;
                o.pos=TransformObjectToHClip(p);
                o.dir=p;
                return o;
            }
            float hash(float2 pos){
                float3 p=frac(pos.xyx*float3(.1187,.1037,.0919));
                p+=dot(p,p.yzx+17.23);
                return frac((p.x+p.z)*p.y);
            }
            float cloud(float2 pos){
                float2 p=floor(pos),f=frac(pos);
                f=f*f*(3-2*f);
                return lerp(lerp(hash(p),hash(p+float2(1,0)),f.x),
                    lerp(hash(p+float2(0,1)),hash(p+1),f.x),f.y);
            }
            half4 skyFrag(Sky i):SV_Target{
                float3 ray=normalize(i.dir);
                float h=max(0,ray.y);
                float3 sky=lerp(_Horizon.rgb,_High.rgb,1-exp(-h*3.7));
                float2 q=ray.xz*2.65/(h+.097);
                float density=0,amp=.542;
                [unroll] for(int j=0;j<5;j++){
                    density+=amp*cloud(q);
                    amp*=.482;
                    q=mul(float2x2(1.71,1.17,-1.17,1.71),q)+5.47;
                }
                float towards=saturate(dot(ray,_SunDir.xyz));
                float mask=smoothstep(.5,.68,density+_Density)*smoothstep(.01,.23,h);
                float3 layer=_Cloud.rgb*(1.25-.63*density+.58*pow(towards,10));
                sky=lerp(sky,layer,mask);
                sky+=_SunGain*float3(1,.724,.416)*(pow(towards,13)*.38+pow(towards,185)*.96);
                return half4(sky,1);
            }
            ENDHLSL
        }
    }
}
