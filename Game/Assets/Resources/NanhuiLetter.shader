Shader "Nanhui/Letter" {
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
 half4 frag(V i):SV_Target{return half4(i.c.rgb*i.c.rgb,i.c.a*tex2D(_MainTex,i.uv).a);}
 ENDHLSL
 }
 }
}
