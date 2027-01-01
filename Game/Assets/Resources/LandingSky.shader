Shader "Nanhui/LandingSky" {
Properties { _Sky ("July",2D)="gray" {} }
SubShader {
 Tags {"Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox"}
 Cull Off ZWrite Off
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_Sky);SAMPLER(sampler_Sky);
 struct V {float4 position:SV_POSITION; float3 ray:TEXCOORD0;};
 V vert(float3 v:POSITION){V o;o.position=TransformObjectToHClip(v);o.ray=v;return o;}
 half4 frag(V i):SV_Target{
    float3 r=normalize(i.ray);
    float2 p=float2(atan2(r.x,r.z)*.159155,.752+asin(saturate(r.y))*.156);
    float3 c=SAMPLE_TEXTURE2D_LOD(_Sky,sampler_Sky,p,0).rgb;
    return half4(lerp(float3(.885,1.12,1.31),c*float3(.72,.91,1.22),smoothstep(-.012,.18,r.y)),1);
 }
 ENDHLSL
 }
}
}
