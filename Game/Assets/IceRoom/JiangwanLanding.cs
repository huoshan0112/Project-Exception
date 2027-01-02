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
    Material[] surfaces=new Material[5];
    int triangles, batches;
    void LoadSurface(){
        var shader=Resources.Load<Shader>("Landing");
        using(var stream=File.OpenRead(Path.Combine(dir,"coatings.bin")))
        using(var r=new BinaryReader(stream)){
            int n=r.ReadInt32(),size=r.ReadInt32();
            if(size!=1024)throw new InvalidDataException();
            if(n!=22)throw new InvalidDataException("Landing scan set revision");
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
    void LoadLeaves(){
        surfaces[3]=new Material(surfaces[0]);
        surfaces[3].SetInt("_Cull",(int)CullMode.Off);
        surfaces[4]=new Material(surfaces[3]);
        surfaces[4].EnableKeyword("FERN_CUT");
        surfaces[4].renderQueue=2450;
    }
    void LoadRiver(){
        // The reflection field and two wave bands are data, not colour textures.
        string path=Path.Combine(dir,"river.bin");
        const int rows=2048*512*4, waves=256*256*4;
        if(new FileInfo(path).Length!=rows+waves)throw new InvalidDataException("River atlas length");
        byte[] src=File.ReadAllBytes(path);
        var bank=new Texture2D(2048,512,TextureFormat.RGBA32,true,true);
        bank.SetPixelData(src,0);
        bank.wrapModeU=TextureWrapMode.Repeat;
        bank.wrapModeV=TextureWrapMode.Clamp;
        bank.filterMode=FilterMode.Trilinear;
        bank.Apply(true,true);
        var wave=new Texture2D(256,256,TextureFormat.RGBA32,true,true);
        wave.SetPixelData(src,0,rows);
        wave.wrapMode=TextureWrapMode.Repeat;
        wave.filterMode=FilterMode.Trilinear;
        wave.anisoLevel=2;
        wave.Apply(true,true);
        surfaces[2].SetTexture("_River",bank);
        surfaces[2].SetTexture("_Swell",wave);
    }
    void LoadDistrict(){
        using(var r=new BinaryReader(File.OpenRead(Path.Combine(dir,"landing.bin")))){
            if(r.ReadInt32()!=1805)throw new InvalidDataException("Landing mesh revision");
            int total=r.ReadInt32();
            for(int k=0;k<total;k++){
                var title=new string(r.ReadChars(r.ReadInt32()));
                int kind=r.ReadInt32(),n=r.ReadInt32(),ni=r.ReadInt32();
                if(n<3 || n>3000000 || ni>9000000 || ni%3!=0)throw new InvalidDataException(title);
                var p=new Vector3[n];var normal=new Vector3[n];var uv=new Vector4[n];var lightUV=new Vector2[n];var tint=new Color32[n];
                for(int i=0;i<n;i++){
                    float x=r.ReadSingle(),z=r.ReadSingle(),y=r.ReadSingle();
                    p[i]=new Vector3(x,y,z);
                    if(kind==3)continue;
                    x=r.ReadSingle();z=r.ReadSingle();y=r.ReadSingle();
                    normal[i]=new Vector3(x,y,z);
                    uv[i]=new Vector4(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                    tint[i]=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
                }
                if(kind!=3)for(int i=0;i<n;i++)
                    lightUV[i]=new Vector2(r.ReadUInt16()/65535f,r.ReadUInt16()/65535f);
                var indices=new int[ni];
                Buffer.BlockCopy(r.ReadBytes(ni*4),0,indices,0,ni*4);
                var mesh=new Mesh{name=title,indexFormat=n>65534?IndexFormat.UInt32:IndexFormat.UInt16};
                mesh.vertices=p;mesh.triangles=indices;
                var obj=new GameObject(title);
                if(kind==3){obj.AddComponent<MeshCollider>().sharedMesh=mesh;continue;}
                mesh.normals=normal;mesh.SetUVs(0,uv);mesh.uv2=lightUV;mesh.colors32=tint;
                mesh.UploadMeshData(true);
                obj.AddComponent<MeshFilter>().sharedMesh=mesh;
                var mr=obj.AddComponent<MeshRenderer>();
                bool leaf=kind==0 && (title.StartsWith("Leaves-",StringComparison.Ordinal) || title.StartsWith("Botanic-",StringComparison.Ordinal));
                bool fern=kind==0 && title.StartsWith("Fern-",StringComparison.Ordinal);
                mr.sharedMaterial=surfaces[fern?4:(leaf?3:kind)];
                mr.motionVectorGenerationMode=MotionVectorGenerationMode.Camera;
                mr.shadowCastingMode=ShadowCastingMode.Off;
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
        testing=Flag("-glint") || Flag("-routes") || Flag("-frames") || Flag("-measure");
        Application.runInBackground=true;
        QualitySettings.vSyncCount=0;
        Application.targetFrameRate=Flag("-uncapped")?-1:60;
        var pipeline=Instantiate(Resources.Load<UniversalRenderPipelineAsset>("IceShopPipeline"));
        pipeline.supportsCameraOpaqueTexture=false;
        // All geometry in this slice is fixed. Visibility was cast against the
        // actual opaque mesh at export. No cascades are rebuilt on each turn.
        pipeline.shadowDistance=0;
        pipeline.msaaSampleCount=1;
        // Keep the same pixel budget on larger displays. The 720p preset resolves at 900p.
        pipeline.renderScale=Flag("-native")?1f:Mathf.Clamp(900f/Screen.height,.67f,1.25f);
        QualitySettings.renderPipeline=pipeline;
        eye.nearClipPlane=.095f;eye.farClipPlane=600;eye.fieldOfView=68;
        eye.allowMSAA=false;eye.allowHDR=true;
        var extra=eye.GetUniversalAdditionalCameraData();
        extra.renderPostProcessing=true;
        extra.antialiasing=AntialiasingMode.TemporalAntiAliasing;
        extra.taaSettings.quality=TemporalAAQuality.VeryHigh;
        extra.taaSettings.baseBlendFactor=.946f;
        extra.taaSettings.jitterScale=.48f;
        extra.taaSettings.varianceClampScale=1.45f;
        extra.taaSettings.mipBias=0;
        extra.taaSettings.contrastAdaptiveSharpening=.15f;
        var sun=new GameObject("July morning").AddComponent<Light>();
        sun.type=LightType.Directional;
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(-.673f,-1f,.382f));
        sun.intensity=3.84f;sun.color=new Color(1,.886f,.704f);
        sun.shadows=LightShadows.None;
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
        grade.postExposure.Override(.637f);grade.saturation.Override(-11);grade.contrast.Override(2);
        var lens=fx.Add<Vignette>();
        lens.intensity.Override(.16f);lens.smoothness.Override(.56f);
        var glow=fx.Add<Bloom>();
        glow.intensity.Override(.282f);glow.threshold.Override(1.12f);
        LoadSurface();LoadLeaves();LoadRiver();LoadDistrict();
        var day=new Texture2D(3072,3072,TextureFormat.RGBA32,false,true);
        day.LoadRawTextureData(File.ReadAllBytes(Path.Combine(dir,"daylight.bin")));
        day.Apply(false,true);
        day.wrapMode=TextureWrapMode.Clamp;
        day.filterMode=FilterMode.Bilinear;
        foreach(var mat in surfaces){
            mat.SetTexture("_Sky",atlas);
            mat.SetTexture("_Daylight",day);
        }
        Debug.Log("LANDING_LOADED "+SystemInfo.graphicsDeviceName+" "+Screen.width+"x"+Screen.height+" tris="+triangles+" batches="+batches);
        body=new GameObject("Explorer").AddComponent<CharacterController>();
        body.height=1.75f;body.radius=.26f;body.center=Vector3.up*.875f;
        body.skinWidth=.023f;body.minMoveDistance=0;body.stepOffset=.22f;body.slopeLimit=42;
        ReturnToLanding();
        if(Flag("-glint"))StartCoroutine(InspectEdges());
        else if(testing)StartCoroutine(Review());else Lock(true);
    }
    void Lock(bool value){
        locked=value;Cursor.visible=!value;
        Cursor.lockState=value?CursorLockMode.Locked:CursorLockMode.None;
    }
    // Keep the manual reset, recovery and route previews at the same walking position.
    static readonly Vector3 Arrival=new Vector3(-1.08f,3.36f,-4.4f);
    const float ArrivalYaw=-7.5f, ArrivalPitch=3.6f;
    void ReturnToLanding(){
        Spawn(Arrival,ArrivalYaw,ArrivalPitch);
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
        if(body.transform.position.y< -3)ReturnToLanding();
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
        if(k.rKey.wasPressedThisFrame)ReturnToLanding();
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
    // Luma changes on the real player camera. No screen reads in normal play or frame timing.
    IEnumerator InspectEdges(){
        var result=Option("-out",dir);
        Directory.CreateDirectory(result);
        int w=Screen.width,h=Screen.height;
        var frame=new Texture2D(w,h,TextureFormat.RGB24,false,true);
        var end=new WaitForEndOfFrame();
        var report=new List<string>{"view,motion,pairs,samples,mean_delta,delta_gt12_pct,delta_gt32_pct"};
        var names=new HashSet<string>{"fork","bridge","counter","shore","arcade"};
        var last=new byte[w*h];
        // Optional offline comparison of the same surface through the pan. The
        // luma buffer is bottom-up, one byte per pixel, without presentation UI.
        bool track=Flag("-track");
        var poses=new List<string>{"view,index,x,y,z,rightX,rightY,rightZ,upX,upY,upZ,forwardX,forwardY,forwardZ,fov"};
        var cells=new List<string>{"view,x,y,changes_gt32"};
        int completed=0;
        foreach(string line in File.ReadAllLines(Path.Combine(dir,"frames.txt"))){
            string[] s=line.Split(new[]{' '},StringSplitOptions.RemoveEmptyEntries);
            if(s.Length<6 || !names.Contains(s[0]))continue;
            Spawn(Point(s,1),Num(s[4]),Num(s[5]));
            for(int i=0;i<32;i++)yield return end;
            for(int test=0;test<2;test++){
                long total=0,sum=0,over=0,large=0;
                var points=new Dictionary<int,int>();
                int columns=(w+31)/32;
                var bins=new int[columns*((h+31)/32)];
                for(int i=0;i<=20;i++){
                    if(test==1){yaw+=.025f;Look();}
                    yield return end;
                    if(!Application.isFocused || Screen.width!=w || Screen.height!=h){
                        Debug.LogError("Edge capture lost player focus or changed size");
                        Application.Quit(2);
                        yield break;
                    }
                    frame.ReadPixels(new Rect(0,0,w,h),0,0,false);
                    var data=frame.GetRawTextureData<byte>();
                    long lit=0;
                    for(int j=0;j<w*h;j++){
                        int a=(54*data[3*j]+183*data[3*j+1]+19*data[3*j+2])>>8;
                        lit+=a;
                        if(i>0){
                            int d=Math.Abs(a-last[j]);
                            sum+=d;total++;
                            if(d>12)over++;
                            if(d>32){
                                large++;
                                if(test==0){
                                    bins[(h-1-j/w)/32*columns+(j%w)/32]++;
                                    points.TryGetValue(j,out int n);
                                    points[j]=n+1;
                                }
                            }
                        }
                        last[j]=(byte)a;
                    }
                    if(lit<w*h)throw new InvalidDataException("Dark readback");
                    if(track && test==1){
                        var pose=eye.transform;
                        string row=s[0]+","+i.ToString(CI);
                        foreach(var v in new[]{pose.position,pose.right,pose.up,pose.forward})
                            row+=string.Format(CI,",{0:R},{1:R},{2:R}",v.x,v.y,v.z);
                        poses.Add(row+","+eye.fieldOfView.ToString("R",CI));
                        File.WriteAllBytes(Path.Combine(result,s[0]+"-"+i.ToString("D2",CI)+".luma"),last);
                    }
                }
                if(test==0 && Flag("-trace")){
                    var peaks=new List<KeyValuePair<int,int>>(points);
                    peaks.Sort((x,y)=>y.Value.CompareTo(x.Value));
                    var trace=new List<string>();
                    foreach(var kv in peaks){
                        var ray=eye.ScreenPointToRay(new Vector3(kv.Key%w+.5f,kv.Key/w+.5f,0));
                        trace.Add(string.Format(CI,"{0},{1},{2},{3:F6},{4:F6},{5:F6},{6:F7},{7:F7},{8:F7}",
                            kv.Key%w,h-1-kv.Key/w,kv.Value,ray.origin.x,ray.origin.z,ray.origin.y,
                            ray.direction.x,ray.direction.z,ray.direction.y));
                        if(trace.Count>=1024)break;
                    }
                    File.WriteAllLines(Path.Combine(result,s[0]+"-rays.csv"),trace);
                }
                if(test==0)for(int j=0;j<bins.Length;j++){
                    if(bins[j]>0)cells.Add(string.Format(CI,"{0},{1},{2},{3}",s[0],32*(j%columns),32*(j/columns),bins[j]));
                }
                report.Add(string.Format(CI,"{0},{1},20,{2},{3:F5},{4:F5},{5:F5}",s[0],
                    test==0?"still":"pan",total,(double)sum/total,100.0*over/total,100.0*large/total));
            }
            completed++;
        }
        if(track)File.WriteAllLines(Path.Combine(result,"poses.csv"),poses.ToArray());
        File.WriteAllLines(Path.Combine(result,"cells.csv"),cells.ToArray());
        File.WriteAllLines(Path.Combine(result,"glint.csv"),report.ToArray());
        Debug.Log("LANDING_DONE glint sites="+completed);
        Application.Quit(completed==names.Count?0:2);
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
            if(s[0].StartsWith("arrival",StringComparison.Ordinal)){
                if(origin!=Arrival || Num(s[4])!=ArrivalYaw || Num(s[5])!=ArrivalPitch)
                    throw new InvalidDataException("Arrival differs from manual reset");
                ReturnToLanding();
            }else Spawn(origin,Num(s[4]),Num(s[5]));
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
