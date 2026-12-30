Shader "Jiangwan/Rainlight" {
Properties { _Tint("Tint",Color)=(1,1,1,1) }
SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 struct Input {float4 pos:POSITION; float3 normal:NORMAL; float4 color:COLOR;};
 struct Output {float4 pos:SV_POSITION; float3 w:TEXCOORD0; float3 n:TEXCOORD1; float4 col:COLOR;};
 float4 _Tint;
 Output vert(Input i){
   Output o;
   o.w=TransformObjectToWorld(i.pos.xyz);
   o.pos=TransformWorldToHClip(o.w);
   o.n=TransformObjectToWorldNormal(i.normal);
   o.col=i.color*_Tint;
   return o;
 }
 float hash(float2 p){ return frac(52.982*frac(dot(p,float2(.06711,.005837)))); }
 float4 frag(Output i):SV_Target{
   float3 n=normalize(i.n), p=i.w;
   float3 c=i.col.rgb;
   float lamp=step(.95,c.r)+step(.96,c.g);
   float2 d=float2(abs(p.x)-7.85,p.z-1);
   float2 b=float2(p.x,p.z+2.7);
   float hot=exp(-.15*dot(d,d))+.86*exp(-.11*dot(b,b));
   float3 shade=float3(.61,.72,.82)+.27*n.y+.21*max(0,dot(n,float3(-.65,.15,-.7)));
   shade+=float3(.54,.31,.13)*hot;
   c=lerp(c*shade,c*1.21,saturate(lamp));
   if(abs(p.y)<.005 && n.y>.9){
     float2 tile=abs(frac(p.xz*float2(.88,1.35))-.5);
     float jitter=hash(floor(p.xz*float2(22,70)));
     float rip=sin(49*p.z+sin(p.x*7+_Time.y)+jitter*4);
     float x=p.x+.041*rip+.06*jitter;
     float reflection=exp(-abs(abs(x)-7.85)*1.7)+.65*exp(-abs(x)*.9);
     float cyan=exp(-abs(abs(x)-4.9)*2.4);
     c+=float3(.39,.215,.085)*(hot+reflection*(.28+jitter)*(.9+.3*rip));
     c+=float3(.05,.25,.26)*cyan*(.4+jitter);
     c+=.035*hash(floor(p.xz*float2(.88,1.35)));
     c*=1-.32*smoothstep(.47,.5,max(tile.x,tile.y));
     float2 cell=p.xz*2.4;
     float t=frac(_Time.y*1.7+hash(floor(cell))*23);
     c+=.09*(1-t)*(1-smoothstep(.01,.06,abs(length(frac(cell)-.5)-t*.38)));
   }
   if(p.y<.1 && p.z<4.5){
     float shine=exp(-1.62*abs(abs(p.x)-3.2))+.48*exp(-1.6*abs(p.x));
     float noise=hash(floor(p.xz*float2(48,135)));
     c+=float3(.12,.24,.2)*shine*(.1+noise)*saturate(.7-.11*p.z);
   }
   c=lerp(c,float3(.175,.32,.40),saturate((p.z-8)*.055));
   float2 uv=i.pos.xy/_ScreenParams.xy-.5;
   c*=1-.53*dot(uv,uv);
   c+=(hash(i.pos.xy)-.5)*.023;
   return float4(pow(max(0,c),2.2),1);
 }
 ENDHLSL
 }
}
}
