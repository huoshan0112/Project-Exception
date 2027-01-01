Shader "Nanhui/Landing" {
Properties {
    _Sky ("Environment",2D)="gray" {}
    _Coat ("Colour",2DArray)="" {}
    _Relief ("Normal and roughness",2DArray)="" {}
    _Class ("Surface",Float)=0
    _Write ("Z",Float)=1
    _Src ("Source",Float)=1
    _Dst ("Dest",Float)=0
    _BaseMap ("Base",2D)="white" {}
    _BaseColor ("Main",Color)=(1,1,1,1)
    _Cull ("Cull",Float)=2
}
SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque"}
 Pass {
    Tags { "LightMode"="UniversalForwardOnly" }
    Blend [_Src] [_Dst]
    ZWrite [_Write]
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex vert
    #pragma fragment frag
    #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
    #pragma multi_compile_fragment _ _SHADOWS_SOFT
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
    TEXTURE2D(_Sky); SAMPLER(sampler_Sky);
    TEXTURE2D_ARRAY(_Coat); SAMPLER(sampler_Coat);
    TEXTURE2D_ARRAY(_Relief); SAMPLER(sampler_Relief);
    CBUFFER_START(UnityPerMaterial)
    float _Class;
    CBUFFER_END
    struct In {float4 p:POSITION;float3 n:NORMAL;float4 tex:TEXCOORD0;half4 paint:COLOR;};
    struct V {float4 pos:SV_POSITION;float3 world:TEXCOORD0;half3 n:TEXCOORD1;float4 uv:TEXCOORD2;half4 paint:COLOR;};
    V vert(In i){
        V o;
        o.world=TransformObjectToWorld(i.p.xyz);
        o.n=TransformObjectToWorldNormal(i.n);
        o.uv=i.tex;o.paint=i.paint;o.pos=TransformWorldToHClip(o.world);
        return o;
    }
    float hash(float2 p){
        float3 v=frac(p.xyx*float3(.1031,.103,.0973));
        v+=dot(v,v.yzx+33.33);
        return frac((v.x+v.y)*v.z);
    }
    float3 sky(float3 r){
        float h=smoothstep(-.12,.36,r.y);
        float3 urban=lerp(float3(.07,.096,.082),float3(.39,.49,.54),smoothstep(-.45,.11,r.y));
        return lerp(urban,float3(.38,.665,1.1),h);
    }
    float3 probe(float3 r,float3 p){
        float2 polar=float2(atan2(r.x,r.z)*.159155,asin(clamp(r.y,-1.,1.))*.31831+.5);
        float band=(p.z< -2?1:p.z>12?2:0);
        float2 st=float2(polar.x*.5+.5,(band+clamp(polar.y,.024,.976))*.25);
        return SAMPLE_TEXTURE2D_LOD(_Sky,sampler_Sky,st,1.1).rgb;
    }
    // Four walkable heights share the unused alpha of the reflection atlas.
    float groundAO(float3 p){
        float2 tile=float2((p.y>1 && p.y<2.6) || p.y>5?1:0,p.y>2.6?1:0);
        return SAMPLE_TEXTURE2D_LOD(_Sky,sampler_Sky,.5*(tile+saturate((p.xz+float2(22,26))/float2(48,54))),.38).a;
    }
    half4 frag(V i):SV_Target{
        float3 p=i.world;
        float3 N=normalize(i.n);
        float3 Vdir=normalize(_WorldSpaceCameraPos-p);
        float dist=length(_WorldSpaceCameraPos-p);
        float2 uv=i.uv.xy;
        int id=round(i.uv.z);
        bool pavement=id==12;
        if(pavement)id=2;
        float3 albedo=SRGBToLinear(i.paint.rgb);
        float ao=i.paint.a;
        float rough=.62;
        float strength=i.uv.w;
        float3 dp1=ddx(p),dp2=ddy(p);
        float2 du=ddx(uv),dv=ddy(uv);
        if(id>=0){
            float3 col=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Coat,sampler_Coat,uv,id,du,dv).rgb;
            half4 tex=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Relief,sampler_Relief,uv,id,du,dv);
            float3 u=cross(dp2,N),v=cross(N,dp1);
            float3 t=u*du.x+v*dv.x;
            float3 b=u*du.y+v*dv.y;
            float s=rsqrt(max(max(dot(t,t),dot(b,b)),1.e-14));
            float2 slope=(tex.xy*2-1);
            N=normalize(N+(.56*strength*s)*(slope.x*t+slope.y*b));
            albedo*=lerp(1,col*(id>=9?1:2.35),strength);
            rough=lerp(.54,tex.a,.8);
        }
        if(pavement){
            float2 coord=p.xz*float2(1.24,2.1);
            float2 width=max(fwidth(coord),.001);
            coord.x+=floor(coord.y)*.5;
            float2 seam=abs(frac(coord+.5)-.5);
            float2 joint=1-smoothstep(.001,.009+width*.45,seam);
            float gap=max(joint.x,joint.y)*saturate(1.12-max(width.x,width.y)*3);
            albedo*=(.9+.17*hash(floor(coord)))*(1-gap*.48);
            ao=groundAO(p);
        }
        if(id==6)albedo=max(albedo,float3(.071,.076,.078)*.65+albedo*.625);
        if(id==8)albedo*=1.75;
        if(id==-2)rough=.26;
        if(id==-3)rough=.34;
        Light sun=GetMainLight(TransformWorldToShadowCoord(p));
        float3 L=sun.direction;
        float3 H=normalize(Vdir+L);
        float ndl=dot(N,L);
        float3 R=reflect(-Vdir,N);
        float fresnel=pow(1-saturate(dot(N,Vdir)),4);
        float3 indirect=lerp(float3(.48,.393,.298),float3(.61,.73,.89),saturate(.58+.58*N.y))*ao;
        float attenuation=sun.shadowAttenuation;
        float3 irradiance=indirect+sun.color*(attenuation*saturate(ndl)*.84);
        float3 c=albedo*irradiance;
        if(pavement)c*=.65+.38*ao;
        // Shop spill is bounded to the service alcoves. No per-object lights.
        if(p.x< -6.74 && p.x> -11.52 && p.z< -2.11 && p.z> -20 && p.y<6.92){
            float3 d=p-float3(-7.8,5.89,clamp(p.z,-14.25,-3.1));
            c+=albedo*float3(1.28,.8,.38)*(.12+.86*saturate(dot(-normalize(d),N)))/(1+.58*dot(d,d));
        }
        if(id==-4)c=albedo*(irradiance+float3(.31,.36,.17)+.59*sun.color*attenuation*saturate(-ndl));
        if(id==-5)c=albedo*strength;
        float spec=pow(saturate(dot(N,H)),lerp(124,7,rough));
        if(id!=-4 && id!=-5)c+=sun.color*attenuation*spec*(1-rough)*(.06+.31*fresnel)*saturate(ndl*5);
        if(id==-2)c=lerp(c,albedo*(.18+.76*probe(R,p))*ao,.29+fresnel*.43)+spec*attenuation*.46;
        if(id==-3)c+=probe(R,p)*(.075+.24*fresnel)*ao;
        float alpha=1;
        if(_Class==1){
            c=probe(R,p)*(.43+.39*ao)+sun.color*.29*spec*attenuation;
            alpha=.30+.37*fresnel;
        }
        if(_Class==2){
            float2 a=p.xz*.085;
            float2 wave=SAMPLE_TEXTURE2D_ARRAY(_Relief,sampler_Relief,a+float2(_Time.y*.014,0),2).xy-.5;
            wave+=SAMPLE_TEXTURE2D_ARRAY(_Relief,sampler_Relief,a.yx*float2(1.9,.54)+_Time.y*.021,2).yx-.5;
            float ripple=sin(p.z*8+p.x*.8+_Time.y*1.42+sin(p.x*2+p.z*2));
            float3 n=normalize(float3(wave.x*.46,1,wave.y*.53+ripple*.045));
            float3 r=reflect(-Vdir,n);
            c=lerp(float3(.024,.193,.193),sky(r)*float3(.57,.84,.95),saturate(.13+.66*fresnel+wave.x*.22));
            c+=pow(saturate(dot(r,L)),130)*sun.color*1.6;
        }
        float haze=1-exp(-max(dist-8,0)*.0035);
        return half4(lerp(c,float3(.88,1,1.17),haze),alpha);
    }
    ENDHLSL
 }
 UsePass "Universal Render Pipeline/Lit/ShadowCaster"
 UsePass "Universal Render Pipeline/Lit/DepthOnly"
 UsePass "Universal Render Pipeline/Lit/DepthNormals"
}
}
