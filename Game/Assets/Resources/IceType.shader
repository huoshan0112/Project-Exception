Shader "Nanhui/IceType" {
 Properties { _MainTex("Font",2D)="white"{} }
 SubShader {
 Tags { "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
 Pass {
 Blend SrcAlpha OneMinusSrcAlpha
 ZWrite Off
 ZTest LEqual
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 struct V{float4 pos:SV_POSITION;float2 uv:TEXCOORD0;float4 c:COLOR;};
 sampler2D _MainTex;
 V vert(float4 p:POSITION,float2 uv:TEXCOORD0,float4 c:COLOR){V o;o.pos=TransformObjectToHClip(p.xyz);o.uv=uv;o.c=c;return o;}
 // The dynamic OS glyph atlas has no mip chain. Integrate a pixel footprint
 // before blending so thin strokes survive the walk from the entrance.
 half4 frag(V i):SV_Target{
     float2 x=ddx(i.uv)/3, y=ddy(i.uv)/3;
     half coverage=0;
     [unroll] for(int j=-1;j<=1;j++)
         [unroll] for(int k=-1;k<=1;k++)
             coverage+=tex2D(_MainTex,i.uv+x*j+y*k).a;
     return half4(i.c.rgb*i.c.rgb,i.c.a*saturate(coverage*(1.12h/9)));
 }
 ENDHLSL
 }
 }
}
