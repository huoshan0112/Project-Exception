Shader "Nanhui/Landing" {
Properties {
    _River ("Static river reflections",2D)="black" {}
    _Swell ("Water slopes",2D)="gray" {}
    _Sky ("Environment",2D)="gray" {}
    _Daylight ("Static indirect and sun",2D)="white" {}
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
    Cull [_Cull]
    Blend [_Src] [_Dst]
    ZWrite [_Write]
    HLSLPROGRAM
    #pragma target 4.5
    #pragma vertex vert
    #pragma fragment frag
    #pragma multi_compile_local _ FERN_CUT
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
    TEXTURE2D(_River); SAMPLER(sampler_River);
    TEXTURE2D(_Swell); SAMPLER(sampler_Swell);
    TEXTURE2D(_Daylight); SAMPLER(sampler_Daylight);
    TEXTURE2D(_Sky); SAMPLER(sampler_Sky);
    TEXTURE2D_ARRAY(_Coat); SAMPLER(sampler_Coat);
    TEXTURE2D_ARRAY(_Relief); SAMPLER(sampler_Relief);
    CBUFFER_START(UnityPerMaterial)
    float _Class;
    CBUFFER_END
    struct In {float4 p:POSITION;float3 n:NORMAL;float4 tex:TEXCOORD0;float2 day:TEXCOORD1;half4 paint:COLOR;};
    struct V {float4 pos:SV_POSITION;float3 world:TEXCOORD0;half3 n:TEXCOORD1;float4 uv:TEXCOORD2;float2 day:TEXCOORD3;half4 paint:COLOR;};
    V vert(In i){
        V o;
        o.world=TransformObjectToWorld(i.p.xyz);
        o.n=TransformObjectToWorldNormal(i.n);
        o.uv=i.tex;o.day=i.day;o.paint=i.paint;o.pos=TransformWorldToHClip(o.world);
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
        float2 st=float2(polar.x*.5+.5,clamp(polar.y,.024,.976)*.25);
        float3 home=SAMPLE_TEXTURE2D_LOD(_Sky,sampler_Sky,st,.62).rgb;
        float3 other=SAMPLE_TEXTURE2D_LOD(_Sky,sampler_Sky,st+float2(0,p.z>6?.5:.25),.62).rgb;
        return lerp(home,other,max(1-smoothstep(-4.,-.5,p.z),smoothstep(10.,14.,p.z)));
    }
    // Keep the reflected sill, arcade roof and branches at finite depth as the eye moves.
    // Intersect a local room around each capture, then look back from its own origin.
    float3 pane(float3 r,float3 p,float3 origin,float3 extent,float row,float level){
        float3 offset=clamp(p-origin,-extent*.92,extent*.92);
        float3 reach=(extent-sign(r)*offset)/max(abs(r),.0001);
        float3 q=normalize(offset+min(reach.x,min(reach.y,reach.z))*r);
        float2 st=float2(.5+.07957747*atan2(q.x,q.z),row+.125+.07957747*asin(clamp(q.y,-.996,.996)));
        return SAMPLE_TEXTURE2D_LOD(_Sky,sampler_Sky,st,level).rgb;
    }
    float3 glassLight(float3 r,float3 p,float distanceToEye){
        float level=clamp(.485+distanceToEye*.061,.63,2.63);
        // Far side of the plot uses a separate wrap-around capture.
        if(p.x< -18.45){
            float3 origin=float3(-30.17,4.14,5.15);
            float3 size=float3(8.2,4.63,6.25);
            float row=.125;
            if(p.z>14.){origin=float3(-32.31,2.93,19.46);size=float3(9.2,5.14,9.7);row=.375;}
            float3 offset=clamp(p-origin,-size*.93,size*.93);
            float3 span=(size-sign(r)*offset)/max(abs(r),.0001);
            float3 q=normalize(offset+min(span.x,min(span.y,span.z))*r);
            float2 st=float2(.07957747*atan2(q.x,q.z),row+.07957747*asin(clamp(q.y,-.996,.996)));
            return SAMPLE_TEXTURE2D_LOD(_Sky,sampler_Sky,st,level).rgb;
        }
        float3 court=pane(r,p,float3(-.3,3.22,3.43),float3(9.65,8.11,9.37),0,level);
        float3 second=p.z>6?
             pane(r,p,float3(13.2,2.52,19.72),float3(13.54,10.07,10.18),.5,level):
             pane(r,p,float3(-5.83,4.82,-9.4),float3(11.63,5.91,10.2),.25,level);
        return lerp(court,second,max(1-smoothstep(-5.,-.5,p.z),smoothstep(10.,15.,p.z)));
    }
    // Four walkable heights share the unused alpha of the reflection atlas.
    float groundAO(float3 p){
        float2 tile=float2((p.y>1 && p.y<2.6) || p.y>5?1:0,p.y>2.6?1:0);
        return SAMPLE_TEXTURE2D_LOD(_Sky,sampler_Sky,.5*(tile+saturate((p.xz+float2(22,26))/float2(48,54))),.38).a;
    }
    // One opaque surface, one offline capture of this particular river bend.
    // RGB holds premultiplied radiance (square root encoding), A is coverage.
    float3 layer(float2 tc, float level, float weight, float3 behind){
        float4 a=SAMPLE_TEXTURE2D_LOD(_River,sampler_River,tc,level);
        return behind*(1-a.a*weight)+a.rgb*a.rgb*(weight*2.5);
    }
    float3 estuary(float3 p,float3 v,float distanceToEye){
        float t=_Time.y;
        float2 a=p.xz*float2(.057,.084);
        float2 b=float2(p.x*.156-p.z*.034,p.z*.249+p.x*.062);
        float2 c=float2(p.z*.399+p.x*.126,p.x*.418-p.z*.12);
        float2 flow=SAMPLE_TEXTURE2D(_Swell,sampler_Swell,a+float2(-.012,.003)*t).xy-.5;
        float2 crossWind=SAMPLE_TEXTURE2D(_Swell,sampler_Swell,b+float2(.018,-.014)*t).zw-.5;
        float2 chop=SAMPLE_TEXTURE2D(_Swell,sampler_Swell,c+float2(-.023,.028)*t).yx-.5;
        float2 slope=flow*float2(.141,.205)+crossWind*float2(.118,.16)+chop*float2(.071,.092);
        float3 n=normalize(float3(slope.x,1,slope.y));
        float3 r=reflect(-v,n);
        float h=max(.003,r.y);
        float3 dome=lerp(float3(.66,.81,.94),float3(.235,.468,.815),smoothstep(0,.72,h));
        float m=clamp(.67+distanceToEye*.024,.78,2.91);
        // Project onto the curved distant shore, then the finite ferry and quay planes.
        float2 d=normalize(r.xz+float2(.00001,0));
        float2 offset=p.xz-float2(5,33);
        float along=dot(d,offset);
        float reach=max(0,sqrt(max(0,along*along-dot(offset,offset)+123*123))-along);
        float2 hit=offset+d*reach;
        float2 farUV=float2(.5+atan2(hit.x,hit.y)*.15915494,clamp(h*reach/max(.08,length(r.xz)) / 123.,.011,.588)*.8333333);
        float3 reflected=layer(farUV,m,1-smoothstep(.46,.61,h),dome);
        float stepBoat=(56.21-p.z)/max(.02,r.z);
        float2 ferryUV=float2((p.x+r.x*stepBoat+13.)/34.,h*stepBoat/9.);
        float boatMask=smoothstep(.001,.06,r.z)*saturate(stepBoat*4)*saturate(20*(.499-abs(ferryUV.x-.5)))*(1-smoothstep(.85,.99,ferryUV.y));
        reflected=layer(float2(ferryUV.x,.5+.25*clamp(ferryUV.y,.019,.981)),m,boatMask,reflected);
        float stepWall=(p.z-25.75)/max(.02,-r.z);
        float2 wallUV=float2((p.x+r.x*stepWall+23.)/53.,h*stepWall/17.);
        float wallMask=smoothstep(0.,.05,-r.z)*saturate(20*(.5-abs(wallUV.x-.5)))*(1-smoothstep(.84,.99,wallUV.y));
        reflected=layer(float2(wallUV.x,.75+.25*clamp(wallUV.y,.022,.978)),m,wallMask,reflected);
        float f=.055+.82*pow(1-saturate(dot(n,v)),4.);
        float edge=saturate((p.z-25.67)*.48);
        float2 pierDist=max(abs(p.xz-float2(18.82,32.525))-float2(9.05,2.07),0.);
        float occlusion=(.41+.59*edge)*(.44+.56*smoothstep(0.,1.82,length(pierDist)));
        float3 deep=float3(.025,.091,.084)*(1+.34*flow.y+.21*chop.y);
        float2 hull=max(abs(p.xz-float2(3.55,59.)) - float2(10.38,2.82),0.);
        float contact=smoothstep(0.,.89,length(hull));
        float3 color=lerp(deep,reflected*float3(.75,.89,.97),f)*occlusion;
        color*=.38+.62*contact;
        Light sun=GetMainLight();
        float peak=pow(saturate(dot(r,sun.direction)),224.);
        color+=sun.color*peak*1.36*occlusion*(1-smoothstep(20,70,distanceToEye));
        return lerp(color,float3(.52,.66,.73),smoothstep(16,220,distanceToEye)*.29);
    }
    half4 frag(V i):SV_Target{
        float3 p=i.world;
        float3 N=normalize(i.n);
        float3 Vdir=normalize(_WorldSpaceCameraPos-p);
        float dist=length(_WorldSpaceCameraPos-p);
        if(_Class==2)return half4(estuary(p,Vdir,dist),1);
        float2 uv=i.uv.xy;
        int id=round(i.uv.z);
        bool pavement=id==22;
        if(pavement)id=2;
        float3 albedo=SRGBToLinear(i.paint.rgb);
        float ao=i.paint.a;
        float rough=.62;
        float strength=i.uv.w;
        float3 dp1=ddx(p),dp2=ddy(p);
        float2 du=ddx(uv),dv=ddy(uv);
        if((id==18 || id==19) && dot(N,Vdir)<0)N=-N;
        UNITY_BRANCH if(id>=0){
            half4 baseCoat=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Coat,sampler_Coat,uv,id,du,dv);
            #if defined(FERN_CUT)
                // Keep coverage as the smallest fronds disappear into filtered mips.
                clip(baseCoat.a-.43);
                if(dot(N,Vdir)<0)N=-N;
            #endif
            float3 col=baseCoat.rgb;
            half4 tex=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Relief,sampler_Relief,uv,id,du,dv);
            float3 u=cross(dp2,N),v=cross(N,dp1);
            float3 t=u*du.x+v*dv.x;
            float3 b=u*du.y+v*dv.y;
            float s=rsqrt(max(max(dot(t,t),dot(b,b)),1.e-14));
            float2 slope=(tex.xy*2-1);
            N=normalize(N+(.82*strength*s)*(slope.x*t+slope.y*b));
            // The scans already contain their pigment. Use the tint as a finish, not a
            // second multiplication by dark wood or dark asphalt.
            float3 gain=(id>=9?1:2.35);
            if(id==16)gain=float3(3.78,4.31,5.26);
            if(id==17)gain=float3(7.21,7.96,9.02);
            if(id==18 || id==19)gain=uv.x>.5?float3(1.46,1.48,1.21):float3(.941,.972,1.01);
            if(id==1)gain=float3(3.59,4.77,5.11);
            if(id==2)gain=float3(3.19,3.55,4.14);
            if(id==3)gain=float3(5.8,9.14,14.99);
            if(id==6)gain=float3(9.14,12.32,15.7);
            if(id==8)gain=float3(4.99,6.4,8.32);
            albedo*=lerp(1,min(col*gain,2.21),strength);
            rough=lerp(.54,tex.a,.8);
        }
        if(id==-14){
            // One filtered fetch for a physical repeat of cotton. The material
            // parameter selects a weave in diffuse alpha, never a relief slice.
            float dye=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Coat,sampler_Coat,uv,round(strength),du,dv).a;
            float nap=pow(1-saturate(dot(N,Vdir)),3.);
            albedo=lerp(float3(.88,.782,.62),albedo,dye)*(.91+.15*dye)+nap*.057;
            rough=.928;
        }
        if(id==-13){
            // Twelve original print masks occupy unused alpha of the diffuse
            // array. Use trilinear anisotropic filtering for oblique pages.
            float ink=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Coat,sampler_Coat,uv,0,du,dv).a;
            albedo=lerp(float3(.81,.73,.554),albedo,ink);
            rough=.87;
        }
        if(pavement){
            float2 coord=p.xz*float2(1.24,2.1);
            float2 width=max(fwidth(coord),.001);
            coord.x+=floor(coord.y)*.5;
            float2 seam=abs(frac(coord+.5)-.5);
            float2 joint=1-smoothstep(.001,.009+width*.45,seam);
            float gap=max(joint.x,joint.y)*saturate(1.16-max(width.x,width.y)*2.2);
            float2 bevel=(1-smoothstep(.004,.018+width*.52,seam))*sign(frac(coord+.5)-.5);
            N=normalize(N+float3(-bevel.x,0,-bevel.y)*.33*saturate(1-max(width.x,width.y)*5));
            float3 pores=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Coat,sampler_Coat,uv*3.76,0,du*3.76,dv*3.76).rgb;
            albedo*=(.866+.26*hash(floor(coord)))*(1-gap*.66)*(.788+.89*pores.g);
            ao=groundAO(p);
        }
        if((id==2 || id==5 || id==7) && p.y<.12 && p.z>25.68 && p.z<25.99 && abs(N.y)<.88){
            float2 pos=p.xy*float2(.68,1.45);
            float3 patina=SAMPLE_TEXTURE2D_ARRAY(_Coat,sampler_Coat,pos,4).rgb;
            float pore=SAMPLE_TEXTURE2D_ARRAY(_Relief,sampler_Relief,pos*.33,0).g;
            float wet=1-smoothstep(-.77,-.26,p.y+.54*(pore-.49)+.32*(patina.r-.12));
            albedo=lerp(albedo,albedo*float3(.38,.49,.17)+patina*.052,wet);
            rough=lerp(rough,.38,wet);
        }
        if(id==6)albedo+=float3(.042,.048,.059);
        if(id==8)albedo*=1.45;
        if(id==8){
            float facing=saturate(dot(N,normalize(float3(.46,.2,-.81))));
            albedo*=float3(1.18,1.11,1.038)*(.94+.17*facing);
        }
        if(id==3){
            // Fine variation follows the long edge of each fitted timber piece.
            // Fade before the thin pore lines become smaller than a pixel.
            float2 grain=uv*float2(3.7,29.);
            float2 gx=du*float2(3.7,29.),gy=dv*float2(3.7,29.);
            float fibre=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Coat,sampler_Coat,grain,3,gx,gy).g;
            albedo*=float3(.78,.86,.95)*(.84+saturate(3.4*fibre));
        }
        if(id==-2)rough=.26;
        if(id==-3)rough=.34;
        Light sun=GetMainLight();
        float3 L=sun.direction;
        float3 H=normalize(Vdir+L);
        float ndl=dot(N,L);
        float3 R=reflect(-Vdir,N);
        float fresnel=pow(1-saturate(dot(N,Vdir)),4);
        float3 indirect=lerp(float3(.48,.393,.298),float3(.61,.73,.89),saturate(.58+.58*N.y))*ao;
        float attenuation=i.day.y;
        if(i.day.x>.00001){
            half4 daylight=SAMPLE_TEXTURE2D_LOD(_Daylight,sampler_Daylight,i.day,0);
            indirect=lerp(indirect,daylight.rgb*1.55,.89)*(.61+.48*ao);
            attenuation=daylight.a;
        }
        // Preserve a cool window reveal beside the warm face of a wall.
        indirect*=float3(1.22,1.237,1.285)*(.884+.19*ao);
        float3 irradiance=indirect+sun.color*(attenuation*saturate(ndl)*.91);
        float3 c=albedo*irradiance;
        if(pavement){
            // Honed granite stays grey under direct light. Suppress wide, flat highlights.
            c*=float3(.397,.425,.481)*(.89+.28*ao);
            c+=probe(R,p)*float3(.055,.059,.063)*(.16+.84*fresnel)*ao;
        }
        if(id==16 || id==17){
            float sheen=1-saturate(rough*.784);
            c*=lerp(.842,1.031,ao);
            c+=probe(R,p)*(.041+.236*fresnel)*sheen*ao;
        }
        if((id==18 || id==19) && uv.x>.5)c+=albedo*sun.color*(.052+.82*saturate(-ndl)*attenuation);
        if(id==0 || id==1 || id==5 || id==17 || id==2){
            // Large roughcast repairs and weather near the lower drip edge.
            // Continuous bands across neighbouring bricks and around the
            // corner of a pier. The baked vertical wash follows actual sills.
            float vertical=1-smoothstep(.12,.68,abs(N.y));
            float2 patchUV=lerp(uv*.463,float2(p.x+p.z,p.y*.196)*.846,vertical);
            float3 plaster=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Coat,sampler_Coat,patchUV,0,du*.55,dv*.54).rgb;
            float variation=saturate(plaster.g*2.16);
            float edge=saturate((.57-ao)*2.4);
            c*=float3(.79,.779,.746)+variation*float3(.404,.413,.441);
            c*=1-(.13+.127*vertical)*edge;
        }
        // Shop spill is bounded to the service alcoves. No per-object lights.
        if(p.x< -6.74 && p.x> -11.52 && p.z< -2.11 && p.z> -20 && p.y<6.92){
            float3 d=p-float3(-7.8,5.89,clamp(p.z,-14.25,-3.1));
            c+=albedo*float3(1.28,.8,.38)*(.12+.86*saturate(dot(-normalize(d),N)))/(1+.58*dot(d,d));
        }
        // Constrain tungsten spill to the front desk and the alterations window.
        if(p.y<4.24 && p.x>1.543 && p.x<3.181 && p.z>8.31 && p.z<12.48){
            float3 d=p-float3(2.334,3.64,clamp(p.z,8.96,11.74));
            c+=albedo*float3(1.82,1.17,.59)*(.071+.86*saturate(dot(-normalize(d),N)))*ao/(1.+.91*dot(d,d));
        }
        if(p.y<5.82 && p.y>3.36 && p.x< -8.38 && p.x> -9.605 && p.z>.1 && p.z<3.2){
            float3 d=p-float3(-9.101,5.6,1.082);
            c+=albedo*float3(1.82,1.061,.53)*(.099+.86*saturate(dot(-normalize(d),N)))/(1.+1.14*dot(d,d));
        }
        #if defined(FERN_CUT)
            c=albedo*(indirect*1.15+float3(.233,.253,.126)+sun.color*(.084+.97*attenuation)*(.91*abs(ndl)+.16));
        #endif
        if(id==-4){
            // Leaves are thin and double-sided. Light the visible face and
            // attenuate transmitted sunlight where several leaves overlap.
            N=dot(N,Vdir)<0?-N:N;
            ndl=dot(N,L);
            float edge=saturate(abs(uv.x-.5)*2);
            float rib=1-smoothstep(.01,.045+min(.1,fwidth(uv.x)),edge);
            float veins=.5+.5*sin(59*(uv.y-.24*edge))*saturate(1.-14*fwidth(uv.y));
            float tint=.69+.24*edge+.42*uv.y+.151*veins+.346*rib;
            float glaze=pow(saturate(dot(N,H)),31.);
            float3 through=saturate(-ndl)*float3(1.29,1.06,.34);
            float3 faceLight=saturate(ndl)*float3(.91,.84,.56);
            c=albedo*tint*(indirect*float3(.84,.82,.51)+float3(.189,.201,.057)+
                 sun.color*(.113+.887*attenuation)*(faceLight+through)*(.53+.73*ao));
            c+=float3(.054,.076,.084)*(.14+.86*ao)*(glaze+.47*pow(1-saturate(dot(N,Vdir)),4))*saturate(.5+.5*N.y);
            c+=sun.color*(.122*glaze*attenuation);
        }
        if(id==11 || id==13 || id==14){
            float s=pow(1-saturate(dot(N,Vdir)),3);
            c+=probe(R,p)*(.067+.24*s)*ao*(1-saturate(rough*.778));
        }
        if(id==-5)c=albedo*strength;
        if(id==-15){
            // Cast glass blocks in the original stair tower, filtered at distance.
            float2 cell=uv*4.8;
            float2 w=max(.001,fwidth(cell));
            float2 edge=abs(frac(cell)-.5);
            float2 grout=smoothstep(.452-w*.46,.467+w*.46,edge);
            float seamWeight=saturate(max(grout.x,grout.y));
            float3 skew=float3(sin(cell.x*6.283),cos(cell.y*6.283),0);
            float3 ref=glassLight(normalize(R+skew*.18),p,dist+5);
            float3 ice=float3(.364,.522,.573)*(.58+hash(floor(cell))*.39);
            c=lerp(ice*(.12+.77*irradiance)+ref*.251,.114*irradiance,seamWeight);
        }
        if(id==-8){
            float2 st=uv*1.1;
            float2 v=st*float2(3.94,6.16);
            float2 w=max(fwidth(v),.001);
            float2 joint=1-smoothstep(.002,.015+.54*w,abs(frac(v+.5)-.5));
            float edge=max(joint.x,joint.y)*saturate(1.2-max(w.x,w.y)*2);
            float2 slope=SAMPLE_TEXTURE2D_ARRAY_GRAD(_Relief,sampler_Relief,uv,0,du,dv).xy-.5;
            float3 ref=probe(normalize(R+.095*slope.xyx),p);
            c=lerp((c*(.81+.44*hash(floor(v)))+ref*(.085+.33*fresnel)*ao),.32*irradiance,edge*.6);
        }
        if(id==-12){
            // The far bank uses projected storey bays. Filter both frame axes
            // to their average width when the pier falls below the pixel grid.
            float2 q=uv*float2(.61,.315);
            float2 w=max(fwidth(q),.001);
            float2 joint=abs(frac(q+.5)-.5);
            float2 fraction=float2(.054,.096);
            float2 frame=1-smoothstep(fraction-.46*w,fraction+.46*w,joint);
            frame=lerp(frame,2*fraction,smoothstep(.24,.83,w));
            float grid=max(frame.x,frame.y);
            float transmission=.51+.48*hash(floor(q));
            float3 urbanSky=lerp(float3(.053,.089,.107),float3(.271,.416,.577),saturate(.37+.66*R.y));
            float shadow=.44+.56*smoothstep(2,19,p.y);
            float3 facade=albedo*(.63+1.16*saturate(ndl))+.014;
            float3 glazing=(albedo*.36+urbanSky*.76)*transmission;
            c=lerp(glazing,facade,grid)*shadow;
        }
        if(id==-10 || id==-11){
            float groove=p.z*(id==-10?17.54:18.05);
            float w=max(fwidth(groove),.0001);
            float metal=1.-smoothstep(.238-w*.5,.25+w*.5,abs(frac(groove)-.5));
            metal=lerp(metal,.49,smoothstep(.22,.92,w));
            c*=.121+.98*metal;
            c+=probe(R,p)*ao*.072*metal;
        }
        if(id==-9){
            float2 grain=uv*97.;
            float chips=hash(floor(grain));
            float2 center=frac(grain)-.5;
            float size=.27+.191*hash(floor(grain)+15);
            float w=clamp(max(fwidth(grain.x),fwidth(grain.y)),.01,1.4);
            float flake=1.-smoothstep(size-w*.41,size+w*.46,length(center));
            float speck=flake*smoothstep(.73,.981,chips);
            c+=irradiance*(.009+.19*lerp(speck,.062,smoothstep(.27,1.12,w)));
            c+=probe(R,p)*(.053+.27*fresnel)*ao;
        }
        float spec=pow(saturate(dot(N,H)),lerp(124,7,rough));
        if(id!=-4 && id!=-5)c+=sun.color*attenuation*spec*(1-rough)*(.06+.31*fresnel)*saturate(ndl*5);
        if(id==-2){
            float3 reflected=glassLight(R,p,dist);
            float3 finish=albedo*(.22+1.49*reflected)*ao;
            c=lerp(c,finish,.67+fresnel*.23)+spec*attenuation*.24;
        }
        if(id==-3)c+=probe(R,p)*(.075+.24*fresnel)*ao;
        float alpha=1;
        if(_Class==1){
            float3 reflection=glassLight(R,p,dist);
            c=reflection*float3(.81,.935,1.02)*(.58+.69*ao)+sun.color*.22*spec*attenuation;
            // Clear display glass keeps the object behind the pane legible head-on.
            alpha=.168+.425*fresnel;
        }
        // Keep a dry, warm morning atmosphere without blanking distant silhouettes.
        float haze=1-exp(-max(dist-4,0)*.00163-.00045*max(0.,dist-178));
        return half4(lerp(c,float3(.77,.874,1.055),haze),alpha);
    }
    ENDHLSL
 }
 UsePass "Universal Render Pipeline/Lit/ShadowCaster"
 UsePass "Universal Render Pipeline/Lit/DepthOnly"
 UsePass "Universal Render Pipeline/Lit/DepthNormals"
}
}
