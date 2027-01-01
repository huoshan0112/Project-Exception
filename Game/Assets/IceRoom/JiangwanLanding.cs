using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Globalization;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// The walk, the guided checks and the measured turns share the same controller and meshes.
public sealed class JiangwanLanding : MonoBehaviour
{
    Camera eye;
    CharacterController body;
    float yaw, pitch, vy;
    Vector2 velocity;
    bool testing, locked;
    string dir;
    static readonly CultureInfo CI=CultureInfo.InvariantCulture;
    static readonly string[] Args=Environment.GetCommandLineArgs();
    static bool Flag(string key){return Array.IndexOf(Args,key)>=0;}
    static string Option(string key,string fallback){
        int i=Array.IndexOf(Args,key);
        return i<0 || i+1>=Args.Length?fallback:Args[i+1];
    }
    static float Num(string s){return float.Parse(s,CI);}
    static Vector3 Point(string[] s,int i){return new Vector3(Num(s[i]),Num(s[i+2]),Num(s[i+1]));}
    Material[] surfaces=new Material[3];
    int triangles, batches;
    void LoadSurface(){
        var shader=Resources.Load<Shader>("Landing");
        using(var stream=File.OpenRead(Path.Combine(dir,"coatings.bin")))
        using(var r=new BinaryReader(stream)){
            int n=r.ReadInt32(),size=r.ReadInt32();
            if(size!=1024 || n<1 || n>20)throw new InvalidDataException();
            var rgb=new Texture2DArray(size,size,n,TextureFormat.RGBA32,true,false);
            var norm=new Texture2DArray(size,size,n,TextureFormat.RGBA32,true,true);
            foreach(var set in new[]{rgb,norm}){
                byte[] slice=new byte[size*size*4];
                for(int i=0;i<n;i++){
                    if(r.Read(slice,0,slice.Length)!=slice.Length)throw new EndOfStreamException();
                    set.SetPixelData(slice,0,i);
                }
                set.Apply(true,true);
                set.anisoLevel=4;set.filterMode=FilterMode.Trilinear;
            }
            for(int i=0;i<3;i++){
                var mat=surfaces[i]=new Material(shader);
                mat.SetTexture("_Coat",rgb);mat.SetTexture("_Relief",norm);
                mat.SetFloat("_Class",i);
                if(i==1){
                    mat.SetInt("_Src",5);mat.SetInt("_Dst",10);mat.SetInt("_Write",0);
                    mat.renderQueue=3000;
                }
            }
        }
    }
    void LoadDistrict(){
        using(var r=new BinaryReader(File.OpenRead(Path.Combine(dir,"landing.bin")))){
            if(r.ReadInt32()!=1804)throw new InvalidDataException("Landing mesh revision");
            int total=r.ReadInt32();
            for(int k=0;k<total;k++){
                var title=new string(r.ReadChars(r.ReadInt32()));
                int kind=r.ReadInt32(),n=r.ReadInt32(),ni=r.ReadInt32();
                if(n<3 || n>3000000 || ni>9000000 || ni%3!=0)throw new InvalidDataException(title);
                var p=new Vector3[n];var normal=new Vector3[n];var uv=new Vector4[n];var tint=new Color32[n];
                for(int i=0;i<n;i++){
                    float x=r.ReadSingle(),z=r.ReadSingle(),y=r.ReadSingle();
                    p[i]=new Vector3(x,y,z);
                    if(kind==3)continue;
                    x=r.ReadSingle();z=r.ReadSingle();y=r.ReadSingle();
                    normal[i]=new Vector3(x,y,z);
                    uv[i]=new Vector4(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                    tint[i]=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
                }
                var indices=new int[ni];
                Buffer.BlockCopy(r.ReadBytes(ni*4),0,indices,0,ni*4);
                var mesh=new Mesh{name=title,indexFormat=n>65534?IndexFormat.UInt32:IndexFormat.UInt16};
                mesh.vertices=p;mesh.triangles=indices;
                var obj=new GameObject(title);
                if(kind==3){obj.AddComponent<MeshCollider>().sharedMesh=mesh;continue;}
                mesh.normals=normal;mesh.SetUVs(0,uv);mesh.colors32=tint;
                mesh.UploadMeshData(true);
                obj.AddComponent<MeshFilter>().sharedMesh=mesh;
                var mr=obj.AddComponent<MeshRenderer>();
                mr.sharedMaterial=surfaces[kind];
                mr.motionVectorGenerationMode=MotionVectorGenerationMode.Camera;
                mr.shadowCastingMode=kind==0 && !title.StartsWith("Far")?ShadowCastingMode.On:ShadowCastingMode.Off;
                mr.lightProbeUsage=LightProbeUsage.Off;
                mr.reflectionProbeUsage=ReflectionProbeUsage.Off;
                triangles+=ni/3;batches++;
            }
            if(r.BaseStream.Position!=r.BaseStream.Length)throw new InvalidDataException("Extra geometry");
        }
        Physics.SyncTransforms();
    }
    void Awake(){
        dir=Option("-landingData",Path.Combine(Application.dataPath,"..","Landing"));
        eye=GetComponent<Camera>();
        testing=Flag("-routes") || Flag("-frames") || Flag("-measure");
        Application.runInBackground=true;
        QualitySettings.vSyncCount=0;
        Application.targetFrameRate=Flag("-uncapped")?-1:60;
        var pipeline=Instantiate(Resources.Load<UniversalRenderPipelineAsset>("IceShopPipeline"));
        pipeline.supportsCameraOpaqueTexture=false;
        pipeline.shadowDistance=39;
        pipeline.msaaSampleCount=1;
        QualitySettings.renderPipeline=pipeline;
        eye.nearClipPlane=.045f;eye.farClipPlane=600;eye.fieldOfView=68;
        eye.allowMSAA=false;eye.allowHDR=true;
        var extra=eye.GetUniversalAdditionalCameraData();
        extra.renderPostProcessing=true;
        extra.antialiasing=AntialiasingMode.TemporalAntiAliasing;
        extra.taaSettings.quality=TemporalAAQuality.High;
        extra.taaSettings.baseBlendFactor=.92f;
        extra.taaSettings.jitterScale=.66f;
        extra.taaSettings.varianceClampScale=1.14f;
        extra.taaSettings.mipBias=0;
        extra.taaSettings.contrastAdaptiveSharpening=.13f;
        var sun=new GameObject("July morning").AddComponent<Light>();
        sun.type=LightType.Directional;
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(-.213f,-.957f,.764f));
        sun.intensity=2.35f;sun.color=new Color(1,.928f,.82f);
        sun.shadows=LightShadows.Soft;sun.shadowBias=.14f;sun.shadowNormalBias=.38f;
        RenderSettings.sun=sun;
        var sky=new Material(Resources.Load<Shader>("LandingSky"));
        var atlas=new Texture2D(1024,1024,TextureFormat.RGBAHalf,true,true);
        var bytes=File.ReadAllBytes(Path.Combine(dir,"ambient.bin"));
        atlas.SetPixelData(bytes,0);
        atlas.Apply(true,true);
        atlas.filterMode=FilterMode.Trilinear;
        sky.SetTexture("_Sky",atlas);
        RenderSettings.skybox=sky;eye.clearFlags=CameraClearFlags.Skybox;
        var volume=new GameObject("Morning").AddComponent<Volume>();
        volume.isGlobal=true;
        var fx=volume.profile;
        fx.Add<Tonemapping>().mode.Override(TonemappingMode.ACES);
        var grade=fx.Add<ColorAdjustments>();
        grade.postExposure.Override(.39f);grade.saturation.Override(3);
        var glow=fx.Add<Bloom>();
        glow.intensity.Override(.09f);glow.threshold.Override(1.23f);
        LoadSurface();LoadDistrict();
        foreach(var mat in surfaces)mat.SetTexture("_Sky",atlas);
        Debug.Log("LANDING_LOADED "+SystemInfo.graphicsDeviceName+" "+Screen.width+"x"+Screen.height+" tris="+triangles+" batches="+batches);
        body=new GameObject("Explorer").AddComponent<CharacterController>();
        body.height=1.75f;body.radius=.26f;body.center=Vector3.up*.875f;
        body.skinWidth=.023f;body.minMoveDistance=0;body.stepOffset=.22f;body.slopeLimit=42;
        Spawn(new Vector3(-2.05f,3.36f,-3.56f),-7,6);
        if(testing)StartCoroutine(Review());else Lock(true);
    }
    void Lock(bool value){
        locked=value;Cursor.visible=!value;
        Cursor.lockState=value?CursorLockMode.Locked:CursorLockMode.None;
    }
    void Spawn(Vector3 pos,float a,float b){
        body.enabled=false;body.transform.position=pos+Vector3.up*.04f;body.enabled=true;
        vy=0;velocity=Vector2.zero;
        body.Move(Vector3.down*.09f);yaw=a;pitch=b;
        Look(true);
    }
    void Look(bool reset=false){
        Vector3 v=body.transform.position+Vector3.up*1.6f;
        if(!reset)v.y=Mathf.Lerp(transform.position.y,v.y,1-Mathf.Exp(-26*Time.unscaledDeltaTime));
        transform.SetPositionAndRotation(v,Quaternion.Euler(pitch,yaw,0));
        if(reset)eye.GetUniversalAdditionalCameraData().resetHistory=true;
    }
    void Step(Vector2 input,float dt){
        vy=body.isGrounded?-3:Mathf.Max(-14,vy-dt*23);
        body.Move(new Vector3(input.x,vy,input.y)*dt);
        if(body.transform.position.y< -3)Spawn(new Vector3(-2.05f,3.36f,-3.56f),-7,6);
    }
    void Update(){
        if(testing)return;
        var k=Keyboard.current;var m=Mouse.current;
        if(k==null || m==null)return;
        if(k.escapeKey.wasPressedThisFrame){if(!locked)Application.Quit();else Lock(false);return;}
        if(!locked){if(m.leftButton.wasPressedThisFrame)Lock(true);return;}
        float dt=Mathf.Min(.05f,Time.unscaledDeltaTime);
        Vector2 delta=m.delta.ReadValue()*.096f;
        yaw+=delta.x;pitch=Mathf.Clamp(pitch-delta.y,-78,80);
        if(k.rKey.wasPressedThisFrame)Spawn(new Vector3(-2.05f,3.36f,-3.56f),-7,6);
        Vector2 axes=new Vector2((k.dKey.isPressed?1:0)-(k.aKey.isPressed?1:0),(k.wKey.isPressed?1:0)-(k.sKey.isPressed?1:0));
        Vector3 f=Quaternion.Euler(0,yaw,0)*new Vector3(axes.x,0,axes.y).normalized;
        velocity=Vector2.MoveTowards(velocity,new Vector2(f.x,f.z)*(k.leftShiftKey.isPressed?4.45f:2.6f),dt*24);
        Step(velocity,dt);Look();
    }
    int rendered;
    void CountCamera(ScriptableRenderContext context,Camera camera){
        if(camera==eye)rendered++;
    }
    struct Sample {
        public string section;
        public int index,draws,gc;
        public bool valid;
        public double ms,cpu,gpu,present;
        public Vector3 point;
        public override string ToString(){
            return string.Format(CI,"{0},{1},{2:F3},{3},{4:F2},{5:F2},{6:F2},{7},{8},{9:F3},{10:F3},{11:F3}",
                section,index,ms,valid?1:0,point.x,point.z,point.y,draws,gc,cpu,gpu,present);
        }
    }
    IEnumerator Review(){
        string result=Option("-out",dir);
        Directory.CreateDirectory(result);
        string mode=Flag("-routes")?"routes":Flag("-frames")?"frames":"measure";
        var lines=File.ReadAllLines(Path.Combine(dir,mode+".txt"));
        var log=new List<string>();
        var samples=new List<Sample>(4096);
        var timing=new FrameTiming[1];
        var timer=System.Diagnostics.Stopwatch.StartNew();
        if(mode=="measure")RenderPipelineManager.endCameraRendering+=CountCamera;
        var end=new WaitForEndOfFrame();
        RenderTexture frame=null;
        if(mode=="frames"){
            frame=new RenderTexture(Screen.width,Screen.height,24,RenderTextureFormat.ARGB32);
            eye.enabled=false;eye.targetTexture=frame;
        }
        int errors=0,steps=0;
        for(int i=0;i<16;i++)yield return end;
        foreach(string raw in lines){
            if(raw.StartsWith("#") || raw.Trim()=="")continue;
            var s=raw.Split(new[]{' '},StringSplitOptions.RemoveEmptyEntries);
            Vector3 origin=Point(s,1);
            Spawn(origin,Num(s[4]),Num(s[5]));
            if(mode=="frames"){
                for(int i=0;i<16;i++){eye.Render();yield return end;}
                var picture=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
                RenderTexture.active=frame;
                picture.ReadPixels(new Rect(0,0,Screen.width,Screen.height),0,0);
                picture.Apply();
                var pixels=picture.GetRawTextureData<byte>();
                bool nonzero=false;
                for(int j=0;j<pixels.Length;j+=239)if(pixels[j]>20){nonzero=true;break;}
                if(!nonzero){errors++;Debug.LogError("Black image "+s[0]);}
                RenderTexture.active=null;
                File.WriteAllBytes(Path.Combine(result,s[0]+".png"),picture.EncodeToPNG());
                Destroy(picture);
                log.Add(s[0]+" "+transform.position.ToString("F2"));
            }else if(mode=="routes"){
                int misses=0;
                for(int j=6;j<s.Length;j+=3){
                    Vector3 goal=Point(s,j),here=body.transform.position;
                    int ticks=(int)(Vector3.Distance(here,goal)*45)+80;
                    while(ticks-->0){
                        Vector3 v=goal-body.transform.position;v.y=0;
                        if(v.sqrMagnitude<.0016f)break;
                        Step(new Vector2(v.x,v.z).normalized*2.4f,1f/60);
                        steps++;
                    }
                    for(int z=0;z<8;z++)Step(Vector2.zero,1f/60);
                    here=body.transform.position;
                    if(Vector3.Distance(here,goal)>.135f){
                        log.Add("FAIL "+s[0]+" want "+goal+" at "+here);errors++;misses++;break;
                    }
                }
                if(misses==0)log.Add("PASS "+s[0]);
                yield return end;
            }else{
                int frames=int.Parse(s[6]);
                Vector3 dest=Point(s,7);
                float start=Num(s[4]),range=Num(s[10]),cycles=Num(s[11]);
                var d=dest-origin;
                int collected=GC.CollectionCount(0);
                double previous=timer.Elapsed.TotalMilliseconds;
                for(int i=0;i<frames;i++){
                    float t=(float)(i+1)/frames;
                    float swing=cycles<0 ? Mathf.Clamp01(2.5f*t)*range : range*Mathf.Sin(2*Mathf.PI*t*cycles);
                    yaw=start+swing;
                    Step(new Vector2(d.x,d.z)*(60f/frames),1f/60);
                    Look();
                    int before=rendered;
                    FrameTimingManager.CaptureFrameTimings();
                    yield return end;
                    double ms=timer.Elapsed.TotalMilliseconds;
                    int gc=GC.CollectionCount(0);
                    var sample=new Sample{section=s[0],index=i,point=body.transform.position,ms=ms-previous,
                        valid=Application.isFocused && Screen.width==1280 && Screen.height==720,
                        draws=rendered-before,gc=gc-collected};
                    if(FrameTimingManager.GetLatestTimings(1,timing)>0){
                        sample.cpu=timing[0].cpuFrameTime;
                        sample.gpu=timing[0].gpuFrameTime;
                        sample.present=timing[0].cpuMainThreadPresentWaitTime;
                    }
                    samples.Add(sample);
                    collected=gc;previous=ms;
                }
            }
        }
        if(mode=="measure"){
            RenderPipelineManager.endCameraRendering-=CountCamera;
            foreach(var sample in samples)log.Add(sample.ToString());
            Debug.Log("LANDING_PEAK_WORKING_SET "+System.Diagnostics.Process.GetCurrentProcess().PeakWorkingSet64);
        }
        File.WriteAllLines(Path.Combine(result,mode+".csv"),log.ToArray());
        Debug.Log("LANDING_DONE "+mode+" steps="+steps+" errors="+errors+" memory="+UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong());
        Application.Quit(errors==0?0:2);
    }
}
