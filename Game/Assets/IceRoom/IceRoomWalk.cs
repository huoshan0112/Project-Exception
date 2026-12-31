using System.Collections;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;

public sealed class IceRoomWalk : MonoBehaviour
{
    CharacterController body;
    Font font;
    Material lettering;
    float yaw,pitch=-9;
    bool review;
    Transform rotor;
    IcePavement pavement;
    bool night;
    Light[] pendants;
    GameObject afterDark;
    Color sky,sunlight;
    IceOptics optics;
    float sunPower;
    void NightLight(Vector3 position,Color color,float power,float range){
        var lamp=new GameObject("Evening").AddComponent<Light>();
        lamp.transform.SetParent(afterDark.transform,false);
        lamp.transform.position=position;
        lamp.color=color;
        lamp.intensity=power;
        lamp.range=range;
    }
    void PrepareShop(){
        var shop=GameObject.Find("Lingnan");
        rotor=shop.GetComponentsInChildren<Transform>().Single(t=>t.name=="Fan_Wood");
        pendants=shop.GetComponentsInChildren<Light>().Where(l=>l.name=="Pendant").ToArray();
        sky=GetComponent<Camera>().backgroundColor;
        optics=new IceOptics(shop.transform);
        sunlight=RenderSettings.sun.color;
        sunPower=RenderSettings.sun.intensity;
        afterDark=new GameObject("Evening lights");
        afterDark.transform.SetParent(shop.transform,false);
        afterDark.SetActive(false);
        foreach(float x in new[]{-2.63f,2.63f})
            NightLight(new Vector3(x,4.6f,-2.93f),new Color(1,.65f,.32f),1.75f,3.9f);
        NightLight(new Vector3(0,2.6f,-1),new Color(1,.76f,.5f),2.8f,4);
        NightLight(new Vector3(-2.89f,1.9f,6.1f),new Color(.45f,.85f,1),1.2f,2.6f);
        NightLight(new Vector3(.6f,2.8f,6.3f),new Color(1,.64f,.31f),1.05f,4.2f);
        NightLight(new Vector3(-3,3.8f,-12),new Color(.59f,.78f,1),5,9);
    }
    void SetNight(bool value){
        night=value;
        afterDark.SetActive(value);
        foreach(var light in pendants)light.intensity=value?2.55f:1.72f;
        GetComponent<Camera>().backgroundColor=value?new Color(.045f,.083f,.16f):sky;

        RenderSettings.sun.color=value?new Color(.42f,.57f,.9f):sunlight;
        RenderSettings.sun.intensity=value?.18f:sunPower;
        optics.Apply(value,GetComponent<Camera>().backgroundColor);
    }
    void Spin(float dt){
        rotor.RotateAround(new Vector3(0,3.135f,3.25f),Vector3.up,138*dt);
    }
    TextMesh Sign(string title,float x,float y,float z,float h){
        var label=new GameObject(title).AddComponent<TextMesh>();
        label.transform.position=new Vector3(x,y,z);
        label.anchor=TextAnchor.MiddleCenter;
        label.alignment=TextAlignment.Center;
        label.font=font;
        label.fontSize=96;
        label.characterSize=h/9.6f;
        label.text=title;
        label.color=new Color(1,.91f,.68f);
        label.GetComponent<MeshRenderer>().sharedMaterial=lettering;
        return label;
    }
    void Start(){
        PrepareShop();
        pavement=gameObject.AddComponent<IcePavement>();
        font=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei","SimHei","Arial"},96);
        lettering=new Material(Resources.Load<Shader>("IceType"));
        lettering.mainTexture=font.material.mainTexture;
        Sign("岭 南 冰 室",0,4.2f,-2.29f,.54f);
        Sign("手 冲 奶 茶",-2.84f,4.2f,-2.29f,.172f);
        Sign("每日鲜制",2.84f,4.2f,-2.29f,.194f);
        Sign("南  洄    ·    江  湾",0,3.36f,-.16f,.23f);
        var headings=new[]{"手 冲 茶 饮","今 日 供 应","冰 室 甜 品"};
        var lists=new[]{"丝袜奶茶     8\n咖啡鸳鸯     9\n冻柠檬茶     8",
                        "菠 萝 油     6\n滑蛋牛饭    18\n鲜虾云吞    16",
                        "红 豆 冰     9\n杏仁豆腐     8\n杨枝甘露    12"};
        for(int i=0;i<3;i++){
            float x=-1.4f+1.48f*i;
            Sign(headings[i],x,3.30f,7.61f,.159f);
            Sign(lists[i],x,2.84f,7.61f,.121f);
        }
        Sign("后  厨",3.21f,2.56f,7.71f,.168f);
        Sign("南 洄  ·  冷 饮",-2.90f,2.11f,6.442f,.112f);
        Sign("每日鲜焗",-1.29f,1.174f,5.965f,.088f);
        Sign("西 点",-1.37f,.74f,5.886f,.15f);
        Sign("收 银",.43f,.74f,5.886f,.15f);
        Sign("回 收",2.24f,.74f,5.886f,.15f);
        Sign("南  洄  老  字  号",3.707f,2.991f,3.31f,.088f).transform.rotation=Quaternion.Euler(0,90,0);
        Sign("鲜  奶  红  茶",3.707f,2.784f,3.31f,.182f).transform.rotation=Quaternion.Euler(0,90,0);
        Sign("江 湾  ·  每 日 鲜 煮",3.707f,2.206f,3.31f,.072f).transform.rotation=Quaternion.Euler(0,90,0);
        Sign("￥  0.00",.276f,1.44f,6.065f,.048f);
        SetNight(false);
        var rig=new GameObject("Walker");
        rig.transform.position=transform.position;
        transform.SetParent(rig.transform,true);
        body=rig.AddComponent<CharacterController>();
        body.height=1.8f; body.radius=.29f; body.skinWidth=.022f;
        body.center=new Vector3(0,-.72f,0); body.stepOffset=.08f;
        review=!Application.isEditor && System.Environment.GetCommandLineArgs().Contains("-iceReview");
        Application.targetFrameRate=60;
        if(review){
            Application.runInBackground=true;
            if(System.Environment.GetCommandLineArgs().Contains("-iceBench"))
                StartCoroutine(Benchmark());
            else StartCoroutine(Review());
        }
    }
    void OnDestroy(){
        optics?.Dispose();
        if(lettering) Destroy(lettering);
        if(font) Destroy(font);
    }
    void Update(){
        if(review)return;
        Spin(Time.deltaTime);
        var k=Keyboard.current;
        var m=Mouse.current;
        if(k==null||m==null)return;
        if(k.tKey.wasPressedThisFrame)SetNight(!night);
        if(k.rKey.wasPressedThisFrame)pavement.Toggle();
        if(k.gKey.wasPressedThisFrame)pavement.ToggleShower();
        if(m.leftButton.wasPressedThisFrame) Cursor.lockState=CursorLockMode.Locked;
        if(k.escapeKey.wasPressedThisFrame) Cursor.lockState=CursorLockMode.None;
        if(Cursor.lockState==CursorLockMode.Locked){
            Vector2 d=m.delta.ReadValue();
            yaw+=d.x*.11f; pitch=Mathf.Clamp(pitch-d.y*.11f,-80,80);
        }
        transform.rotation=Quaternion.Euler(pitch,yaw,0);
        Vector3 dir=new Vector3(k.dKey.ReadValue()-k.aKey.ReadValue(),0,k.wKey.ReadValue()-k.sKey.ReadValue());
        Move(Quaternion.Euler(0,yaw,0)*dir.normalized,Mathf.Min(Time.deltaTime,.05f));
    }
    void Move(Vector3 dir,float dt){body.Move((dir*2.4f-Vector3.up*3)*dt);}
    IEnumerator Benchmark(){
        Application.targetFrameRate=-1;
        QualitySettings.vSyncCount=0;
        var cam=GetComponent<Camera>();
        cam.enabled=false;
        var frame=new RenderTexture(1280,720,24);
        cam.targetTexture=frame;
        var pixel=new Texture2D(1,1,TextureFormat.RGB24,false);
        transform.rotation=Quaternion.Euler(17,0,0);
        SetNight(true);
        yield return null;
        // Force completion at batch boundaries, not on every frame.
        void Drain(){
            var old=RenderTexture.active;
            RenderTexture.active=frame;
            pixel.ReadPixels(new Rect(640,360,1,1),0,0,false);
            RenderTexture.active=old;
        }
        Debug.Log($"ICE_DEVICE {SystemInfo.graphicsDeviceName} {SystemInfo.graphicsDeviceType} 1280x720");
        var labels=new[]{"dry","wet","storm","reuse"};
        const int frames=60;
        for(int round=0;round<4;round++){
            for(int slot=0;slot<labels.Length;slot++){
                int mode=(slot+round)%labels.Length;
                float rain=mode>=2?1:0;
                void Draw(int n){
                    pavement.Preview(mode>0,rain,rain,n/60f,mode!=3);
                    Spin(1/60f);
                    cam.Render();
                }
                for(int i=0;i<12;i++)Draw(i);
                Drain();
                int before=pavement.ReflectionCount;
                var timer=System.Diagnostics.Stopwatch.StartNew();
                for(int i=0;i<frames;i++)Draw(i+12);
                Drain();
                timer.Stop();
                int draws=pavement.ReflectionCount-before;
                if(mode==0?draws!=0:mode==3?draws<10||draws>16:draws!=frames){
                    Debug.LogError($"Reflection count failed {labels[mode]} {draws}");
                    Application.Quit(7);yield break;
                }
                Debug.Log(System.FormattableString.Invariant($"ICE_TIMING {round} {labels[mode]} {draws} {timer.Elapsed.TotalMilliseconds/frames:F3}"));
                yield return null;
            }
        }
        // Movement and lighting changes must bypass the cache even at the same time.
        int count=pavement.ReflectionCount;
        transform.Rotate(0,2,0);
        pavement.Preview(true,1,1,71/60f,false);
        SetNight(false);
        pavement.Preview(true,1,1,71/60f,false);
        if(pavement.ReflectionCount!=count+2){
            Debug.LogError("Reflection invalidation failed");Application.Quit(8);yield break;
        }
        cam.targetTexture=null;
        frame.Release();
        Destroy(frame);Destroy(pixel);
        Debug.Log("ICE_BENCH_OK");
        Application.Quit();
    }
    IEnumerator Review(){
        yield return null;
        if(!pavement.CheckCycle()){
            Debug.LogError("Rain and drying sequence failed");Application.Quit(6);yield break;
        }
        var targetFrame=new RenderTexture(Screen.width,Screen.height,24);
        var cam=GetComponent<Camera>();
        cam.targetTexture=targetFrame;
        int index=0;
        var blades=rotor.GetComponent<Renderer>();
        var initial=rotor.rotation;
        Spin(.25f);
        if(blades.isPartOfStaticBatch || Quaternion.Angle(initial,rotor.rotation)<30){
            Debug.LogError("Fan is static"); Application.Quit(5);yield break;
        }
        foreach(var stop in new[]{
            new Vector4(0,-6.94f,0,-9),new Vector4(0,-1.44f,0,2),
            new Vector4(0,1.75f,30,9),new Vector4(0,3.18f,-57,22),
            new Vector4(-3.34f,3.18f,134,14),new Vector4(-3.34f,.57f,56,8),
            new Vector4(0,.57f,0,0),new Vector4(0,5.42f,180,6),new Vector4(0,-3,0,0)}){
            transform.rotation=Quaternion.Euler(stop.w,stop.z,0);
            Vector3 target=new Vector3(stop.x,0,stop.y);
            int n=0;
            while(true){
                Vector3 delta=target-Vector3.Scale(transform.position,new Vector3(1,0,1));
                if(delta.magnitude<.05f)break;
                if(++n>300){Debug.LogError("BLOCKED "+index+" "+transform.position);Application.Quit(2);yield break;}
                Move(delta.normalized,.02f);
                if(n%20==0)yield return null;
            }
            yield return null;
            for(int mode=0;mode<(index==0?10:index==7?4:2);mode++){
                SetNight(mode%2==1);
                if(mode==2)transform.rotation=Quaternion.Euler(index==7?2:17,0,0);
                if(mode==8)SetNight(true);
                if(!optics.Ready() || (index==0 && mode<2 && !optics.CheckCapture())){
                    Debug.LogError("Missing shop reflections");Application.Quit(11);yield break;
                }
                pavement.Preview(mode>=4,mode>=6 && mode<=8?1:0,mode>=6?1:0,mode==8?1.63f:1.37f);
                yield return null;
                cam.Render();
                RenderTexture.active=targetFrame;
                var image=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
                image.ReadPixels(new Rect(0,0,Screen.width,Screen.height),0,0);
                image.Apply();
                RenderTexture.active=null;
                if(!image.GetPixels32().Where((c,i)=>i%127==0).Any(c=>c.g>45)){
                    Debug.LogError("Blank capture "+index); Application.Quit(4); yield break;
                }
                string prefix=mode<2?"":index==7?"bar-":mode<4?"dry-":mode<6?"wet-":mode<8?"rain-":mode==8?"later-":"drips-";
                File.WriteAllBytes(Path.Combine(Application.dataPath,"..",prefix+(night?"night":"ice")+index+".png"),image.EncodeToPNG());
                Destroy(image);
            }
            SetNight(false);
            pavement.Preview(false);
            index++;
        }
        for(int i=0;i<100;i++)Move(Vector3.forward,.02f);
        for(int i=0;i<50;i++)Move(Vector3.left,.02f);
        if(Mathf.Abs(transform.position.y-1.62f)>.05f || transform.position.x < -1.2f || transform.position.x>-.15f){
            Debug.LogError("Table collision failed "+transform.position);Application.Quit(3);yield break;
        }
        // Follow the cross aisle, serve tea, return through the kitchen entrance.
        foreach(var point in new[]{
            new Vector2(0,1.8f),new Vector2(0,3.21f),new Vector2(3.33f,3.21f),
            new Vector2(3.33f,7.16f),new Vector2(-1.32f,7.16f),
            new Vector2(3.26f,7.16f),new Vector2(3.26f,8.77f),new Vector2(.2f,8.77f)}){
            for(int step=0;;step++){
                var offset=new Vector3(point.x-transform.position.x,0,point.y-transform.position.z);
                if(offset.magnitude<.05f)break;
                if(step>=150 || Mathf.Abs(transform.position.y-1.62f)>.055f){
                    Debug.LogError("Staff route blocked "+point+" at "+transform.position);
                    Application.Quit(10);yield break;
                }
                Move(offset.normalized,.02f);
                if(step%24==0)yield return null;
            }
        }
        Debug.Log("ICE_KITCHEN_OK");
        Debug.Log("ICE_OK "+index+" "+transform.position);
        Application.Quit();
    }
}
