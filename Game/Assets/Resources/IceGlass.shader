Shader "Nanhui/IceGlass" {
    Properties {
        _PaneReflection("Reflected room", 2D)="black"{}
        _PlanarWeight("Local projection", Float)=0
        _Reflectivity("Reflection gain", Float)=1
        _Cooler("Condensation", Float)=0
        _Silvered("Silver backing", Float)=0
        _MirrorRaw("Legacy mirror test", Float)=0
        _Laminated("Double glazing", Float)=0
        _Room("Local HDR capture", Cube)="black"{}
        _Drink("Drink layer", Float)=0
        _Center("Glass axis", Vector)=(0,0,0,0)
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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            TEXTURECUBE(_Room);
            SAMPLER(sampler_Room);
            float _Drink;
            float4 _Center;
            TEXTURE2D(_PaneReflection);
            SAMPLER(sampler_PaneReflection);
            float4x4 _PaneVP;
            float4 _PaneReflection_TexelSize;
            float _MirrorRaw;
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
            half4 beverage(Varyings i,float3 v,float3 n,float cosine,half3 room){
                // Metres from the tumbler axis. The section approximates a taper by
                // a cylinder clipped by the base and meniscus for optical depth.
                float2 radial=i.worldPos.xz-_Center.xz;
                float h=i.worldPos.y-.826;
                float f=.021+.979*pow(1-cosine,5);
                half4 result=half4(0,0,0,0);
                if(_Drink<1.5){
                    float r=.043+.052*clamp(h,0,.14);
                    float a=max(.0001,dot(v.xz,v.xz));
                    float b=dot(radial,v.xz);
                    float c=dot(radial,radial)-r*r;
                    float side=(b+sqrt(max(0,b*b-a*c)))/a;
                    float lid=(v.y>=0?h:.142-h)/max(.0001,abs(v.y));
                    // Refraction towards a near-vertical wall normal lengthens a path
                    // which would otherwise leave through the bottom almost instantly.
                    lid+=.022*(1-abs(n.y));
                    float lengthInTea=clamp(min(side,lid),.002,.17);
                    half3 passThrough=exp(-float3(10.5,34,67)*lengthInTea);
                    float2 uv=GetNormalizedScreenSpaceUV(i.pos);
                    float2 bend=TransformWorldToViewDir(n).xy*float2(.016,.021);
                    half3 scene=SampleSceneColor(saturate(uv-bend*saturate(lengthInTea*11)));
                    half3 scattered=half3(.28,.054,.002)*(.19+.81*saturate(h*7));
                    half3 liquor=lerp(scattered,scene,passThrough);
                    liquor*=.66+.34*smoothstep(0,.034,h);
                    result=half4(lerp(liquor,room,f),1);
                }
                else if(_Drink<2.5){
                    float cloud=noise((i.worldPos.xz+i.worldPos.y*.7)*188);
                    float ice=.092+.126*cloud+.26*(1-cosine);
                    f=saturate(f+.14*pow(saturate(1-max(abs(n.x),max(abs(n.y),abs(n.z)))),.54));
                    half3 milk=lerp(half3(.37,.193,.074),half3(.74,.79,.76),smoothstep(.131,.145,h));
                    result=half4(lerp(milk*ice,room,f),lerp(ice,1,f));
                }
                else{
                    float2 mm=float2(atan2(radial.y,radial.x)*52,h*1000);
                    float2 seed=floor(mm/5);
                    float2 offset=frac(mm/5)-.5;
                    offset+=.47*(float2(hash(seed),hash(seed+3))-.5);
                    float radius=length(offset*float2(1,.83));
                    float fade=1-smoothstep(.27,.65,length(fwidth(mm/5)));
                    float dew=(1-smoothstep(.11,.23,radius))*step(.59,hash(seed+7))*fade
                              *smoothstep(.02,.04,h)*(1-smoothstep(.128,.148,h));
                    float rim=smoothstep(.168,.173,h)+(1-smoothstep(0,.012,h));
                    float frost=.015+.038*noise(mm*.055)+.13*dew+.1*rim;
                    float glint=.052+.948*pow(1-cosine,4)+.13*rim;
                    glint=saturate(glint+.47*dew*saturate(offset.y*9));
                    result=half4(lerp(half3(.24,.29,.3)*frost,room,glint),lerp(frost,1,glint));
                }
                return result;
            }
            half4 frag(Varyings i):SV_Target{
                float3 v=GetWorldSpaceNormalizeViewDir(i.worldPos);
                float3 n=normalize(i.normal);
                float cosine=saturate(dot(n,v));
                float3 r=reflect(-v,n);
                half3 light=SAMPLE_TEXTURECUBE_LOD(_Room,sampler_Room,r,_Drink>0?.65:1.55).rgb;
                if(_Drink>0)return beverage(i,v,n,cosine,light);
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
                if(_PlanarWeight>0){
                    float4 q=mul(_PaneVP,float4(i.worldPos,1));
                    float2 uv=q.xy/max(.001,q.w)*.5+.5;
                    uv+=(float2(haze,noise(p*10))-.5)*lerp(.0019,.00051,_Silvered);
                    float lod=lerp(.15+.41*streak+1.7*condensation,.07,_Silvered);
                    // A screen pixel can cover several reflection texels,
                    // particularly at an oblique angle. Measure before clamping.
                    if(_Silvered>.5 && _MirrorRaw<.5){
                        float2 texel=uv*_PaneReflection_TexelSize.zw;
                        float2 dx=ddx(texel),dy=ddy(texel);
                        float footprint=max(dot(dx,dx),dot(dy,dy));
                        lod=max(.1,.5*log2(max(1,footprint))-.29);
                    }
                    half3 planar=SAMPLE_TEXTURE2D_LOD(_PaneReflection,sampler_PaneReflection,
                        saturate(uv),lod).rgb;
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
