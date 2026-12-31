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
    readonly ColorAdjustments grade;
    readonly UniversalRenderPipelineAsset shopPipeline;
    readonly RenderPipelineAsset previousPipeline;
    public readonly int Samples;
    int lastPeriod=-1;
    public Texture Dining => probes[0].texture;
    public Texture Service => probes[1].texture;

    public IceOptics(Transform root){
        // Leave the shared renderer asset untouched. Secondary cameras render to
        // single-sample textures. Only the main view pays for edge coverage.
        previousPipeline=QualitySettings.renderPipeline;
        var source=GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
        Samples=1;
        if(source && !System.Array.Exists(System.Environment.GetCommandLineArgs(),a=>a=="-iceSingleSample")){
            var descriptor=new RenderTextureDescriptor(1280,720,RenderTextureFormat.DefaultHDR,24){msaaSamples=4};
            Samples=Mathf.Max(1,SystemInfo.GetRenderTextureSupportedMSAASampleCount(descriptor));
            if(Samples>1){
                shopPipeline=Object.Instantiate(source);
                shopPipeline.msaaSampleCount=Samples;
                QualitySettings.renderPipeline=shopPipeline;
            }
        }
        Debug.Log("ICE_COVERAGE "+Samples);
        captureCamera=new GameObject("Interior capture").AddComponent<Camera>();
        captureCamera.enabled=false;
        captureCamera.clearFlags=CameraClearFlags.SolidColor;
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
        var bloom=profile.Add<Bloom>();
        bloom.threshold.Override(1.04f);
        bloom.intensity.Override(.38f);
        bloom.scatter.Override(.72f);
        grade=profile.Add<ColorAdjustments>();
        grade.saturation.Override(-9);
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
        if(lastPeriod==period)return;
        lastPeriod=period;
        bool night=period==1;
        grade.postExposure.Override(night?.52f:.42f);
        RenderSettings.fog=true;
        RenderSettings.fogMode=FogMode.Linear;
        RenderSettings.fogColor=night?new Color(.192f,.275f,.43f):sky;
        RenderSettings.fogStartDistance=7;
        RenderSettings.fogEndDistance=night?68:126;
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=night?new Color(.284f,.319f,.433f):new Color(.61f,.71f,.795f);
        RenderSettings.ambientEquatorColor=night?new Color(.211f,.235f,.293f):new Color(.482f,.51f,.54f);
        RenderSettings.ambientGroundColor=night?new Color(.281f,.217f,.194f):new Color(.34f,.292f,.245f);
        if(period==2){
            RenderSettings.ambientSkyColor=new Color(.645f,.721f,.756f);
            RenderSettings.ambientEquatorColor=new Color(.51f,.564f,.593f);
            RenderSettings.ambientGroundColor=new Color(.31f,.314f,.302f);
            RenderSettings.fogEndDistance=66;
        }else if(period==3){
            RenderSettings.ambientSkyColor=new Color(.673f,.533f,.488f);
            RenderSettings.ambientEquatorColor=new Color(.456f,.381f,.411f);
            RenderSettings.ambientGroundColor=new Color(.362f,.24f,.161f);
            RenderSettings.fogEndDistance=79;
        }
        captureCamera.backgroundColor=sky;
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
        if(shopPipeline){
            if(QualitySettings.renderPipeline==shopPipeline)QualitySettings.renderPipeline=previousPipeline;
            Object.Destroy(shopPipeline);
        }
        if(captureCamera)Object.Destroy(captureCamera.gameObject);
        foreach(var cube in captures)if(cube)Object.Destroy(cube);
        if(volume)Object.Destroy(volume);
        foreach(var component in profile.components) Object.Destroy(component);
        Object.Destroy(profile);
    }
}
