using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// The two probe volumes are local to the study. The shared PC quality preset
// does not have to render probes in other scenes.
sealed class IceOptics
{
    readonly ReflectionProbe[] probes;
    readonly RenderTexture[,] captures = new RenderTexture[4,2];
    readonly Camera captureCamera;
    readonly Volume volume;
    readonly VolumeProfile profile;
    public readonly NanhuiPalette Palette;
    readonly HarbourLight daylight;
    readonly Transform street;
    JiangwanStudy study;
    readonly UniversalRenderPipelineAsset shopPipeline;
    readonly RenderPipelineAsset previousPipeline;
    public readonly int Samples;
    readonly UniversalAdditionalCameraData eye;
    readonly bool legacyFilter;
    public bool Temporal {get; private set;}
    // Only the main eye needs screen-space occlusion, camera depth and opaque
    // colour. Keep full resolution, forward+ lighting and the same sky in mirrors.
    public static UniversalAdditionalCameraData Secondary(Camera camera){
        var data=camera.GetUniversalAdditionalCameraData();
        data.SetRenderer(1);
        data.requiresColorOption=CameraOverrideOption.Off;
        data.requiresDepthOption=CameraOverrideOption.Off;
        data.renderPostProcessing=false;
        data.renderShadows=false;
        camera.allowMSAA=false;
        return data;
    }
    public void ResetEye(){
        if(Temporal)eye.resetHistory=true;
    }
    public void SetTemporal(bool enable,bool previous=false){
        Temporal=enable && Samples==1;
        eye.antialiasing=Temporal?AntialiasingMode.TemporalAntiAliasing:
            AntialiasingMode.SubpixelMorphologicalAntiAliasing;
        if(Temporal){
            eye.taaSettings.quality=TemporalAAQuality.High;
            bool district=JiangwanStudy.Active && !previous && !legacyFilter;
            eye.taaSettings.baseBlendFactor=district?.92f:previous?.84f:.88f;
            eye.taaSettings.jitterScale=district?.68f:previous?1:.88f;
            eye.taaSettings.varianceClampScale=district?1.18f:previous?.83f:.90f;
            eye.taaSettings.mipBias=district || previous?0:-.08f;
            eye.taaSettings.contrastAdaptiveSharpening=district?.12f:previous?0:.265f;
            ResetEye();
        }
    }
    // Match this project's 32-bit PC HDR setting also during manual draws.
    public readonly RenderTextureFormat FrameFormat=SystemInfo.SupportsRenderTextureFormat(
        RenderTextureFormat.RGB111110Float)?RenderTextureFormat.RGB111110Float:RenderTextureFormat.DefaultHDR;
    // Only the IceRoom prefab has these always-solid walls and soffit.
    // Sun rays reaching the roof or a side wall cannot make an additional
    // shadow from the objects behind it. Keep receivers and local AO intact.
    readonly System.Collections.Generic.List<MeshRenderer> sheltered=
        new System.Collections.Generic.List<MeshRenderer>();
    void FindSheltered(Transform shop){
        if(shop.position.sqrMagnitude>.0001f || shop.rotation!=Quaternion.identity ||
           shop.lossyScale!=Vector3.one)return;
        foreach(var r in shop.GetComponentsInChildren<MeshRenderer>()){
            if(r.shadowCastingMode!=ShadowCastingMode.On || r.name.StartsWith("Fan_"))continue;
            var b=r.bounds;
            if(b.min.x< -3.78f || b.max.x>3.78f || b.min.y< -.02f || b.max.y>3.86f ||
               b.min.z<.12f || b.max.z>10.2f)continue;
            // Underside at 3.88 m, projecting to z=-2.10. For all but
            // dusk, dz/dy <= cos(29)/tan(33) < 1.36. Leave a 20 cm inset.
            if(b.min.z-1.36f*(3.89f-b.min.y)>-1.9f)sheltered.Add(r);
        }
    }
    void RestoreCasters(bool restore){
        foreach(var r in sheltered)if(r)
            r.shadowCastingMode=restore?ShadowCastingMode.On:ShadowCastingMode.Off;
    }
    int lastPeriod=-1;
    public Texture Dining => probes[0].texture;
    public Texture Service => probes[1].texture;

    public IceOptics(Transform root,Camera view){
        // The single-storey study uses an isolated pipeline. Neither cameras
        // elsewhere nor the shared PC resource are modified in the editor.
        street=root;
        FindSheltered(root);
        previousPipeline=QualitySettings.renderPipeline;
        shopPipeline=Object.Instantiate(Resources.Load<UniversalRenderPipelineAsset>("IceShopPipeline"));
        var args=System.Environment.GetCommandLineArgs();
        bool Flag(string name){return System.Array.IndexOf(args,name)>=0;}
        // One-shot diagnostic images change view or exposure several times per
        // frame. Their history must not be mixed. Tours use the play settings.
        bool spatial=Flag("-iceMSAA") || (Flag("-iceReview") && !Flag("-iceTour") && !Flag("-iceEdges"));
        legacyFilter=Flag("-iceReview") && Flag("-iceOldFilter");
        Samples=1;
        if(spatial && !Flag("-iceSingleSample")){
            var descriptor=new RenderTextureDescriptor(1280,720,FrameFormat,24){msaaSamples=4};
            Samples=Mathf.Max(1,SystemInfo.GetRenderTextureSupportedMSAASampleCount(descriptor));
        }
        shopPipeline.msaaSampleCount=Samples;
        QualitySettings.renderPipeline=shopPipeline;
        eye=view.GetUniversalAdditionalCameraData();
        view.allowMSAA=Samples>1;
        SetTemporal(!spatial && !Flag("-iceSingleSample"));
        Debug.Log("ICE_COVERAGE "+Samples+" "+eye.antialiasing);
        captureCamera=new GameObject("Interior capture").AddComponent<Camera>();
        captureCamera.enabled=false;
        Secondary(captureCamera);
        captureCamera.clearFlags=CameraClearFlags.Skybox;
        captureCamera.nearClipPlane=.07f;
        captureCamera.farClipPlane=35;
        captureCamera.cullingMask=~(1<<4);
        probes=new[]{
            Probe(root,"Dining",new Vector3(0,1.7f,2.98f),new Vector3(8,4,7.4f)),
            Probe(root,"Service",new Vector3(-.36f,1.61f,6.97f),new Vector3(8.8f,4,6.5f))
        };
        volume=root.gameObject.AddComponent<Volume>();
        volume.isGlobal=true;
        profile=ScriptableObject.CreateInstance<VolumeProfile>();
        volume.sharedProfile=profile;
        profile.Add<Tonemapping>().mode.Override(TonemappingMode.ACES);
        Palette=new NanhuiPalette(profile);
        daylight=new HarbourLight();
    }
    static ReflectionProbe Probe(Transform parent,string name,Vector3 position,Vector3 size){
        var go=new GameObject(name+" reflection");
        go.SetActive(false);
        var p=go.AddComponent<ReflectionProbe>();
        p.transform.SetParent(parent,false);
        p.transform.position=position;
        p.mode=ReflectionProbeMode.Custom;
        p.resolution=128;
        p.boxProjection=true;
        p.size=size;
        p.center=Vector3.up*(2-position.y);
        p.blendDistance=.65f;
        p.hdr=true;
        p.intensity=.82f;
        p.cullingMask=~(1<<4);
        p.farClipPlane=35;
        go.SetActive(true);
        return p;
    }
    public void Apply(int period,Color sky){
        // SetLook writes the legacy sunlight even on repeated calls.
        // Apply the test direction before the probe cache early-out.
        bool morning=period==0 && JiangwanStudy.Morning;
        if(morning)daylight.FirstLight();
        if(lastPeriod==period)return;
        if(JiangwanStudy.Active){
            if(study==null)study=new JiangwanStudy(street);
            study.Apply(period);
        }
        lastPeriod=period;
        RestoreCasters(period==3);
        ResetEye();
        bool night=period==1;
        Palette.Apply(period);
        daylight.Apply(period);
        RenderSettings.fog=true;
        RenderSettings.fogMode=FogMode.Linear;
        RenderSettings.fogColor=night?new Color(.087f,.266f,.432f):sky;
        RenderSettings.fogStartDistance=12;
        RenderSettings.fogEndDistance=night?74:154;
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=night?new Color(.293f,.432f,.624f):new Color(.627f,.843f,.997f);
        RenderSettings.ambientEquatorColor=night?new Color(.189f,.331f,.386f):new Color(.474f,.58f,.618f);
        RenderSettings.ambientGroundColor=night?new Color(.372f,.256f,.219f):new Color(.482f,.364f,.265f);
        if(period==2){
            RenderSettings.ambientSkyColor=new Color(.632f,.785f,.877f);
            RenderSettings.ambientEquatorColor=new Color(.495f,.628f,.682f);
            RenderSettings.ambientGroundColor=new Color(.31f,.314f,.302f);
            RenderSettings.fogEndDistance=66;
        }else if(period==3){
            RenderSettings.ambientSkyColor=new Color(.589f,.674f,.821f);
            RenderSettings.ambientEquatorColor=new Color(.393f,.482f,.586f);
            RenderSettings.ambientGroundColor=new Color(.362f,.24f,.161f);
            RenderSettings.fogEndDistance=79;
        }
        if(morning){
            RenderSettings.ambientSkyColor=new Color(.686f,.819f,.928f);
            RenderSettings.ambientEquatorColor=new Color(.527f,.606f,.642f);
            RenderSettings.ambientGroundColor=new Color(.484f,.403f,.337f);
            RenderSettings.fogColor=new Color(.806f,.855f,.867f);
            RenderSettings.fogStartDistance=22;
            RenderSettings.fogEndDistance=163;
        }
        captureCamera.backgroundColor=morning?RenderSettings.fogColor:sky;
        // Do not capture yesterday's reflection into today's probe.
        foreach(var p in probes)p.enabled=false;
        for(int i=0;i<probes.Length;i++){
            if(captures[period,i])continue;
            var cube=new RenderTexture(128,128,24,RenderTextureFormat.ARGBHalf){
                dimension=TextureDimension.Cube, useMipMap=true,autoGenerateMips=false,
                filterMode=FilterMode.Trilinear, name=probes[i].name+period
            };
            cube.Create();
            captureCamera.transform.position=probes[i].transform.position;
            if(!captureCamera.RenderToCubemap(cube)){
                Object.Destroy(cube);
                Debug.LogError("Interior capture failed");
                continue;
            }
            cube.GenerateMips();
            captures[period,i]=cube;
        }
        for(int i=0;i<probes.Length;i++){
            probes[i].customBakedTexture=captures[period,i];
            probes[i].enabled=true;
        }
    }
    public bool Ready(){
        foreach(var p in probes){
            var cube=p.texture as RenderTexture;
            if(!cube || !cube.IsCreated() || cube.mipmapCount<7)return false;
        }
        return true;
    }
    public bool CheckCapture(){
        var previous=RenderTexture.active;
        var pixel=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);
        try{
            foreach(var p in probes){
                float low=float.MaxValue,high=0;
                for(int face=0;face<6;face++){
                    Graphics.SetRenderTarget((RenderTexture)p.texture,7,(CubemapFace)face);
                    pixel.ReadPixels(new Rect(0,0,1,1),0,0);
                    float mean=pixel.GetPixel(0,0).grayscale;
                    low=Mathf.Min(low,mean);
                    high=Mathf.Max(high,mean);
                }
                Debug.Log($"ICE_CUBE {p.texture.name} {low} {high}");
                if(!(high-low>.003f))return false;
            }
            return true;
        }finally{
            RenderTexture.active=previous;
            Object.Destroy(pixel);
        }
    }
    public void Dispose(){
        RestoreCasters(true);
        if(shopPipeline){
            if(QualitySettings.renderPipeline==shopPipeline)QualitySettings.renderPipeline=previousPipeline;
            Object.Destroy(shopPipeline);
        }
        if(captureCamera)Object.Destroy(captureCamera.gameObject);
        foreach(var cube in captures)if(cube)Object.Destroy(cube);
        study?.Dispose();
        daylight.Dispose();
        Palette.Dispose();
        if(volume)Object.Destroy(volume);
        foreach(var component in profile.components) Object.Destroy(component);
        Object.Destroy(profile);
    }
}

// Shared screen response for Nanhui. URP's user LUT is laid out in sRGB
// coordinates even though the strip itself must be stored as a linear texture.
sealed class NanhuiPalette
{
    readonly Texture2D[] strips=new Texture2D[4];
    readonly ColorLookup lookup;
    readonly Bloom bloom;
    readonly ColorAdjustments grade;
    readonly Vignette lens;
    readonly int size;
    int current;
    public bool Enabled { get; private set; }=true;

    public NanhuiPalette(VolumeProfile profile){
        size=UniversalRenderPipeline.asset.colorGradingLutSize;
        lookup=profile.Add<ColorLookup>();
        bloom=profile.Add<Bloom>();
        grade=profile.Add<ColorAdjustments>();
        lens=profile.Add<Vignette>();
        lens.color.Override(new Color(.035f,.087f,.119f));
        lens.smoothness.Override(.52f);
        bloom.scatter.Override(.76f);
        // Avoid a wash of colour from a bare street lamp or a metal glint.
        bloom.clamp.Override(7.35f);
        for(int i=0;i<strips.Length;i++)strips[i]=Bake(i);
    }
    static float Ramp(float lo,float hi,float value){
        return Mathf.SmoothStep(0,1,Mathf.InverseLerp(lo,hi,value));
    }
    static Color Develop(Vector3 rgb,int period){
        bool night=period==1,dusk=period==3,cloud=period==2;
        float luma=Vector3.Dot(rgb,new Vector3(.2126f,.7152f,.0722f));
        float chroma=Mathf.Max(rgb.x,Mathf.Max(rgb.y,rgb.z))-Mathf.Min(rgb.x,Mathf.Min(rgb.y,rgb.z));
        // Bend the middle of the scale, roll the shoulder back to paper white.
        float body=4*luma*(1-luma);
        float dark=1-Ramp(.12f,.57f,luma);
        float sunny=Ramp(.35f,.81f,luma);
        float y=luma+body*(night?.033f:cloud?.039f:.052f)
                        +.022f*dark*(1-luma);
        float vivid=1+(night?.245f:.215f)*(1-Ramp(.17f,.68f,chroma));
        Vector3 colour=Vector3.one*y+(rgb-Vector3.one*luma)*vivid;
        // Jade in shade, clear blue in deep night. A neutral wall stays
        // distinguishable from a warm lamp at the top end of the curve.
        Vector3 shadow=night?new Vector3(-.013f,.027f,.084f):
                          new Vector3(-.014f,.033f,.045f);
        Vector3 cream=dusk?new Vector3(.061f,.025f,-.042f):
                          new Vector3(.051f,.014f,-.039f);
        colour+=shadow*dark*(.31f+.8f*body);
        colour+=cream*sunny*body*(cloud?.54f:1);
        float jade=Ramp(.01f,.23f,rgb.y-rgb.x)*Ramp(-.095f,.088f,rgb.y-rgb.z);
        float red=Ramp(.027f,.26f,rgb.x-rgb.y)*Ramp(.018f,.14f,rgb.x-rgb.z);
        colour+=new Vector3(-.005f,.044f,.032f)*jade*body;
        colour+=new Vector3(.055f,.002f,-.009f)*red*body;
        if(period==0 && JiangwanStudy.Morning){
            // Fade the afternoon split tone. Keep the sunrise in the
            // direct light, especially on white tile and shop lettering.
            var neutral=Vector3.one*(luma+.03f*body+.017f*dark)+(rgb-Vector3.one*luma)*.934f;
            colour=Vector3.Lerp(colour,neutral,.53f);
        }
        return new Color(Mathf.Clamp01(colour.x),Mathf.Clamp01(colour.y),Mathf.Clamp01(colour.z),1);
    }
    Texture2D Bake(int period){
        var strip=new Texture2D(size*size,size,TextureFormat.RGBA32,false,true){
            name="Nanhui "+period,wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear
        };
        var pixels=new Color32[size*size*size];
        for(int b=0;b<size;b++)for(int g=0;g<size;g++)for(int r=0;r<size;r++)
            pixels[(g*size+b)*size+r]=Develop(new Vector3(r,g,b)/(size-1),period);
        strip.SetPixels32(pixels);
        strip.Apply(false,true);
        return strip;
    }
    public void Show(bool on){
        Enabled=on;
        Apply(current);
    }
    public void Apply(int period){
        current=period;
        bool night=period==1,dusk=period==3;
        lookup.texture.Override(strips[period]);
        lookup.contribution.Override(Enabled?1:0);
        if(Enabled && !lookup.IsActive())Debug.LogError("Inactive Nanhui LUT");
        grade.postExposure.Override(night?.78f:dusk?.61f:period==2?.59f:.565f);
        bool early=period==0 && JiangwanStudy.Morning;
        grade.saturation.Override(Enabled?(early?0:6):0);
        grade.contrast.Override(Enabled?(early?3:4):0);
        lens.intensity.Override(Enabled?(night?.203f:.135f):0);
        bloom.threshold.Override(Enabled?(night?.86f:1.09f):1.04f);
        bloom.intensity.Override(Enabled?(night?.67f:dusk?.58f:early?.234f:.405f):0);
    }
    public void Dispose(){
        foreach(var strip in strips)Object.Destroy(strip);
    }
}

// A shared sky for the eye, street, shop windows and probe captures.
// Cookie coordinates lie on the light's XY plane, measured in metres.
sealed class HarbourLight
{
    readonly Light sun;
    readonly Material savedSky,sky;
    readonly Texture originalCookie;
    readonly Texture2D canopy;
    readonly UniversalAdditionalLightData data;
    readonly Vector2 oldSize;
    const int Side=512;
    const float Width=24;
    public static Quaternion Afternoon => Quaternion.Euler(36,27,0);
    // cos(44) / tan(29) = 1.298, inside the canopy bound in FindSheltered.
    static Quaternion Sunrise=>Quaternion.Euler(29,44,0);
    public void FirstLight(){
        sun.transform.rotation=Sunrise;
        sun.color=new Color(1,.877f,.732f);
        sun.intensity=2.10f;
        sun.shadowStrength=.916f;
    }
    public HarbourLight(){
        savedSky=RenderSettings.skybox;
        sky=new Material(Resources.Load<Shader>("HarbourSky"));
        RenderSettings.skybox=sky;
        sun=RenderSettings.sun;
        originalCookie=sun.cookie;
        data=sun.GetUniversalAdditionalLightData();
        oldSize=data.lightCookieSize;
        data.lightCookieSize=new Vector2(Width,Width);
        var transmission=new float[Side*Side];
        for(int i=0;i<transmission.Length;i++)transmission[i]=1;
        var random=new System.Random(183);
        float Range(float a,float b){return Mathf.Lerp(a,b,(float)random.NextDouble());}
        // Soft penumbra through overlapping leaf clusters. The two existing
        // roadside crowns extend inwards over the covered pavement.
        var projected=Quaternion.Inverse(JiangwanStudy.Morning?Sunrise:Afternoon);
        foreach(float x in new[]{-6.049f,6.386f}){
            Vector3 crown=projected*(new Vector3(x,5.48f,-5.82f)-sun.transform.position);
            for(int branch=0;branch<54;branch++){
                float a=Range(-Mathf.PI,Mathf.PI);
                float radius=Mathf.Sqrt(Range(0,1));
                float cx=crown.x+Mathf.Cos(a)*radius*3.89f;
                float cy=crown.y+Mathf.Sin(a)*radius*2.39f;
                for(int leaf=0;leaf<70;leaf++){
                    float t=Range(0,Mathf.PI*2);
                    float dx=Range(0,.78f)*Mathf.Cos(t);
                    float dy=Range(0,.55f)*Mathf.Sin(t);
                    float u=(.5f+(cx+dx)/Width)*Side,v=(.5f+(cy+dy)/Width)*Side;
                    float r=Range(.092f,.229f)*Side/Width;
                    float ca=Mathf.Cos(t),sa=Mathf.Sin(t);
                    for(int j=(int)(v-r);j<=v+r;j++)for(int i=(int)(u-r);i<=u+r;i++){
                        if(i<0 || i>=Side || j<0 || j>=Side)continue;
                        float b=(i-u)*ca+(j-v)*sa,c=(j-v)*ca-(i-u)*sa;
                        float q=Mathf.Clamp01(1-(b*b+2.5f*c*c)/(r*r));
                        transmission[j*Side+i]*=1-.74f*q*q;
                    }
                }
            }
        }
        canopy=new Texture2D(Side,Side,TextureFormat.RGBA32,true,true){
            name="Banyan penumbra",filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp
        };
        var pixels=new Color32[Side*Side];
        for(int i=0;i<pixels.Length;i++){
            float k=.115f+.885f*transmission[i];
            pixels[i]=new Color(k,k,k,1);
        }
        canopy.SetPixels32(pixels);
        canopy.Apply(true,true);
    }
    public void Apply(int period){
        bool night=period==1,wet=period==2,late=period==3;
        sun.cookie=period==0?canopy:null;
        sky.SetColor("_Horizon",night?new Color(.16f,.29f,.429f):
            late?new Color(1,.59f,.316f):new Color(.924f,.908f,.835f));
        sky.SetColor("_High",night?new Color(.021f,.069f,.214f):
            late?new Color(.29f,.383f,.683f):wet?new Color(.44f,.584f,.692f):new Color(.155f,.512f,.818f));
        sky.SetColor("_Cloud",night?new Color(.125f,.219f,.326f):
            late?new Color(1,.671f,.497f):new Color(.97f,.976f,1));
        sky.SetFloat("_Density",wet?.2f:late?.055f:-.012f);
        sky.SetFloat("_SunGain",night?0:late?1.47f:wet?.13f:1.12f);
        if(period==0 && JiangwanStudy.Morning){
            sky.SetColor("_Horizon",new Color(1,.892f,.749f));
            sky.SetColor("_High",new Color(.271f,.595f,.846f));
            sky.SetColor("_Cloud",new Color(1,.952f,.882f));
            sky.SetFloat("_Density",-.052f);
            sky.SetFloat("_SunGain",.97f);
        }
        sky.SetVector("_SunDir",-sun.transform.forward);
    }
    public void Dispose(){
        if(sun)sun.cookie=originalCookie;
        if(data)data.lightCookieSize=oldSize;
        if(RenderSettings.skybox==sky)RenderSettings.skybox=savedSky;
        Object.Destroy(sky);
        Object.Destroy(canopy);
    }
}
