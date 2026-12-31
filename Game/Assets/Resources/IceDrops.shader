Shader "Nanhui/IceDrops"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" "RenderType"="Transparent" }
        Pass
        {
            Cull Off
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float _Seconds, _Rain, _Runoff;
            struct View { float4 position:SV_POSITION; float2 uv:TEXCOORD0; half4 tint:COLOR; };
            View vert(float4 anchor:POSITION, float2 uv:TEXCOORD0, float2 seed:TEXCOORD1){
                bool edge=anchor.y<5;
                float phase=frac(seed.x+_Seconds*(edge?.58+seed.y*.45:.91+seed.y*.38));
                float descent=edge?min(1,phase*1.54):phase;
                float y=anchor.y*(1-(edge?descent*descent:descent));
                float3 p=float3(anchor.x,y,anchor.z);
                float speed=edge?descent:1;
                float length=(edge?.108:.16)*speed*(.52+seed.y);
                p.y+=uv.y*length;
                p.x-=p.y*(edge?.009:.095);
                float distanceToEye=distance(p,_WorldSpaceCameraPos);
                p+=UNITY_MATRIX_I_V._m00_m10_m20*uv.x*max(edge?.005:.003,distanceToEye*.001);
                float strength=edge?_Runoff:_Rain;
                float visible=smoothstep(.35,1.35,distanceToEye)*(1-smoothstep(9,18,distanceToEye));
                float light=1-smoothstep(2.4,5,-p.z);
                float opacity=visible*strength*(edge?.68:.32)*(.45+.55*seed.y);
                if(descent>=1 || p.y>anchor.y)opacity=0;
                View o;
                o.uv=uv;
                o.position=TransformWorldToHClip(p);
                o.tint=half4(lerp(half3(.48,.62,.75),half3(.96,.87,.66),light),opacity);
                return o;
            }
            half4 frag(View i):SV_Target{
                return half4(i.tint.rgb,i.tint.a*(1-abs(i.uv.x))*(1-i.uv.y));
            }
            ENDHLSL
        }
    }
}
