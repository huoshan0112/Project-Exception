using System.Collections;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;

public sealed partial class IceRoomWalk : MonoBehaviour
{
    CharacterController body;
    Font font;
    Material lettering;
    IceEnamel enamel;
    IceDistrict district;
    float yaw,pitch=-9;
    bool review;
    Transform rotor;
    IcePavement pavement;
    bool night;
    Light[] pendants;
    GameObject afterDark;
    Light streetBounce,windowSpill,wallReturn,serviceSpill,arcadeSpill;
    IceOptics optics;
    IceGlass glass;
    Light NightLight(Vector3 position,Color color,float power,float range){
        var lamp=new GameObject("Evening").AddComponent<Light>();
        lamp.transform.SetParent(afterDark.transform,false);
        lamp.transform.position=position;
        lamp.color=color;
        lamp.intensity=power;
        lamp.range=range;
        return lamp;
    }
    // Broad spill from the opening and working lights. Keep the counter readable
    // from outside and leave a darker band below the projecting canopy.
    Light Spill(Transform shop,string title,Vector3 from,Vector3 to,float range,float cone){
        var lamp=new GameObject(title).AddComponent<Light>();
        lamp.transform.SetParent(shop,false);
        lamp.transform.position=from;
        lamp.transform.LookAt(to);
        lamp.range=range;
        lamp.type=LightType.Spot;
        lamp.spotAngle=cone;
        lamp.innerSpotAngle=cone*.57f;
        return lamp;
    }
    void PrepareShop(){
        var shop=GameObject.Find("Lingnan");
        rotor=shop.GetComponentsInChildren<Transform>().Single(t=>t.name=="Fan_Wood");
        pendants=shop.GetComponentsInChildren<Light>().Where(l=>l.name=="Pendant").ToArray();
        optics=new IceOptics(shop.transform,GetComponent<Camera>());
        glass=new IceGlass(shop.transform,GetComponent<Camera>());
        // Diffuse daylight returned by the paving under the arcade.
        streetBounce=new GameObject("Street bounce").AddComponent<Light>();
        streetBounce.transform.SetParent(shop.transform,false);
        streetBounce.transform.position=new Vector3(0,1.55f,-4.32f);
        streetBounce.color=new Color(.944f,.953f,1);
        streetBounce.range=8.7f;
        streetBounce.type=LightType.Spot;
        streetBounce.transform.rotation=Quaternion.Euler(-9,0,0);
        streetBounce.spotAngle=144;
        streetBounce.innerSpotAngle=93;
        windowSpill=Spill(shop.transform,"Open shopfront",new Vector3(1.55f,2.92f,.31f),
            new Vector3(-.95f,.87f,3.115f),7.55f,116);
        wallReturn=Spill(shop.transform,"Dining wall return",new Vector3(.48f,2.67f,3.81f),
            new Vector3(3.786f,2.31f,3.12f),5.88f,106);
        serviceSpill=Spill(shop.transform,"Counter wash",new Vector3(-.21f,3.34f,4.86f),
            new Vector3(-.4f,.92f,6.63f),5.45f,125);
        arcadeSpill=Spill(shop.transform,"Shop light onto arcade",new Vector3(-.51f,2.36f,.53f),
            new Vector3(-.5f,.04f,-2.2f),6.56f,128);
        var rack=Spill(shop.transform,"Grocer shelf light",new Vector3(0,2.75f,-16.03f),
            new Vector3(0,1.1f,-17.71f),3.96f,129);
        rack.color=new Color(1,.859f,.678f);
        rack.intensity=4.9f;
        // The case faces the shadow of the banyan even at midday. Wash
        // the three paper prints from the fitting below the awning.
        foreach(float z in new[]{2.265f,4.433f}){
            var print=Spill(shop.transform,"Print case light",new Vector3(11.84f,3.29f,z),
                new Vector3(11.16f,1.984f,z),3.36f,126);
            print.color=new Color(1,.845f,.616f);
            print.intensity=3.69f;
        }
        afterDark=new GameObject("Evening lights");
        afterDark.transform.SetParent(shop.transform,false);
        afterDark.SetActive(false);
        foreach(float x in new[]{-2.63f,2.63f})
            NightLight(new Vector3(x,4.6f,-2.93f),new Color(1,.65f,.32f),1.75f,3.9f);
        foreach(float x in new[]{-1.65f,1.65f}){
            var down=NightLight(new Vector3(x,3.32f,-1.28f),new Color(1,.81f,.57f),6.5f,5.9f);
            down.type=LightType.Spot;
            down.transform.rotation=Quaternion.Euler(98,0,0);
            down.spotAngle=122;
            down.innerSpotAngle=74;
            NightLight(new Vector3(x,2.88f,-1.87f),new Color(1,.742f,.405f),1.15f,4.5f);
        }
        NightLight(new Vector3(-8.56f,2.18f,-3.26f),new Color(1,.64f,.28f),2.94f,4.48f);
        NightLight(new Vector3(8.54f,2.14f,-3.25f),new Color(.49f,.76f,1),2.16f,4.64f);
        NightLight(new Vector3(-2.89f,1.9f,6.1f),new Color(.45f,.85f,1),1.2f,2.6f);
        NightLight(new Vector3(.6f,2.8f,6.3f),new Color(1,.64f,.31f),1.05f,4.2f);
        foreach(float x in new[]{-5.34f,7.12f})
            NightLight(new Vector3(x,4.37f,-8.88f),x<0?new Color(.52f,.76f,1):new Color(1,.68f,.41f),16f,10.8f);
        NightLight(new Vector3(-4.22f,3.96f,-4.12f),new Color(1,.325f,.14f),1.3f,4.4f);
        NightLight(new Vector3(.47f,3.19f,-5.411f),new Color(.33f,.56f,1),4.09f,8.1f);
        foreach(float x in new[]{-8.28f,-4.14f,0,8.28f}){
            var wash=NightLight(new Vector3(x,2.52f,-14.89f),x<0?new Color(.492f,.785f,1):new Color(1,.744f,.396f),2.15f,4.91f);
            wash.type=LightType.Spot;
            wash.transform.rotation=Quaternion.Euler(46,180,0);
            wash.spotAngle=149;
            wash.innerSpotAngle=76;
        }
        foreach(float x in new[]{-14.35f,14.35f,-23.85f,23.85f})
            NightLight(new Vector3(x,4.69f,-12.17f),new Color(.506f,.77f,1),14.31f,10.759f);
        // Local pools under the covered entries. These have short ranges
        // and no shadow atlases or additional reflection cameras.
        void Porch(float x,float y,float z,float reach,float strength,bool warm){
            var light=NightLight(new Vector3(x,y,z),warm?new Color(1,.636f,.32f):new Color(.522f,.824f,1),strength,reach);
            light.type=LightType.Spot;
            light.transform.rotation=Quaternion.Euler(90,0,0);
            light.spotAngle=136;
            light.innerSpotAngle=88;
        }
        foreach(int s in new[]{-1,1}){
            Porch(s*5.14f,3.597f,-.59f,5.25f,7.33f,s<0);
            Porch(s*4.066f,2.819f,15.44f,5.08f,7.81f,true);
        }
        Porch(-.43f,3.203f,11.352f,5.46f,8.42f,false);
        Porch(-.88f,2.811f,15.368f,4.36f,6.16f,true);
        Porch(16.53f,3.569f,2.112f,6.8f,12.11f,true);
        Porch(12.11f,3.257f,3.37f,5.36f,2.291f,true);
        Porch(24.88f,3.489f,16.59f,6.46f,8.89f,true);
        Porch(29.83f,3.624f,14.875f,6.7f,11.41f,true);
        foreach(float x in new[]{25.21f,33.55f})
            NightLight(new Vector3(x,4.21f,20.86f),new Color(.52f,.828f,1),8.19f,6.77f);
        NightLight(new Vector3(-3,3.8f,-12),new Color(.59f,.78f,1),5,9);
    }
    // T toggles the original day/night pair. Y also exposes the two
    // intermediate lighting studies. These presets do not alter world time.
    int look;
    void SetNight(bool value){SetLook(value?1:0);}
    void SetLook(int lighting){
        look=lighting;
        night=lighting==1;
        bool cloudy=lighting==2, dusk=lighting==3;
        afterDark.SetActive(night || dusk);
        streetBounce.intensity=night?.89f:dusk?3.72f:cloudy?3.16f:6.54f;
        streetBounce.color=night?new Color(.18f,.748f,1):dusk?new Color(1,.631f,.33f):new Color(.72f,.907f,1);
        windowSpill.color=night?new Color(.19f,.72f,1):dusk?new Color(1,.713f,.456f):new Color(.615f,.917f,1);
        windowSpill.intensity=night?2.56f:dusk?4.76f:cloudy?3.42f:5.36f;
        wallReturn.intensity=night?4.29f:dusk?4.5f:2.78f;
        wallReturn.color=night||dusk?new Color(1,.581f,.267f):new Color(1,.852f,.633f);
        serviceSpill.intensity=night?2.88f:dusk?2.52f:2.05f;
        serviceSpill.color=new Color(1,.793f,.503f);
        arcadeSpill.intensity=night?3.16f:dusk?2.48f:.69f;
        arcadeSpill.color=new Color(1,.616f,.255f);
        foreach(var light in pendants){
            light.intensity=night?3.77f:dusk?3.35f:2.35f;
            light.color=night||dusk?new Color(1,.688f,.345f):new Color(1,.843f,.618f);
        }
        var cam=GetComponent<Camera>();
        cam.clearFlags=CameraClearFlags.Skybox;
        cam.backgroundColor=night?new Color(.044f,.133f,.273f):
            cloudy?new Color(.656f,.796f,.849f):dusk?new Color(1,.593f,.39f):new Color(.374f,.791f,.947f);
        RenderSettings.sun.color=night?new Color(.251f,.552f,1):
            cloudy?new Color(.885f,.957f,1):dusk?new Color(1,.531f,.198f):new Color(1,.842f,.596f);
        RenderSettings.sun.intensity=night?.243f:cloudy?.57f:dusk?2.34f:1.92f;
        RenderSettings.sun.transform.rotation=dusk?Quaternion.Euler(17,33,0):
            lighting==0?HarbourLight.Afternoon:Quaternion.Euler(33,-29,0);
        RenderSettings.sun.shadowStrength=cloudy?.19f:1;
        glass.SetRooms(null,null);
        // The probe cameras are inside even when the player is in the yard.
        district?.DiningVisible(true);
        optics.Apply(lighting,cam.backgroundColor);
        glass.SetRooms(optics.Dining,optics.Service);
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
        pavement.glass=glass;
        font=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei","SimHei","Arial"},96);
        lettering=new Material(Resources.Load<Shader>("IceType"));
        lettering.mainTexture=font.material.mainTexture;
        Sign("冰\n室",-4.214f,4.212f,-3.685f,.466f);
        Sign("外 带",-2.54f,1.77f,-.23f,.181f);
        Sign("营业中",1.265f,1.73f,-.075f,.129f);
        Sign("制 冷 设 备",-2.25f,1.646f,7.228f,.036f).transform.rotation=Quaternion.Euler(0,-90,0);
        Sign("南 洄",2.899f,3.476f,-.581f,.044f);
        Sign("早餐供应",1.265f,1.45f,-.044f,.075f);
        Sign("06:30 － 11:00",1.265f,1.334f,-.04f,.059f).color=new Color(.18f,.27f,.214f);
        Sign("江 湾 路\n 128",-3.6f,2.4f,-2.189f,.081f);
        Sign("今 日 推 介",-1.56f,.978f,-1.535f,.082f);
        Sign("菠 萝 油\n＋\n冻 奶 茶",-1.56f,.637f,-1.535f,.087f);
        Sign("套 餐  12 元",-1.56f,.335f,-1.535f,.065f);
        Sign("荣 记  五 金",-8.572f,3.466f,-2.51f,.396f);
        Sign("永  兴  药  行",-13.082f,3.466f,-2.51f,.347f);
        Sign("昌  记  布  行",13.082f,3.466f,6.49f,.335f);
        Sign("榕 荫 里   西 巷",-4.97f,3.41f,-2.346f,.131f);
        Sign("榕 荫 里   东 巷",4.97f,3.41f,-2.346f,.131f);
        Sign("江 湾 照 相 馆",8.572f,3.466f,-2.51f,.39f);
        string[] shops={"恒 记 伞 业","南 洄 茶 庄","水  果","江 湾 书 屋","文  具","嘉 和 饼 家","钟 表 维 修",
                        "街 坊 士 多","打 字 复 印","和 记 海 味","锦 华 理 发","粮 油","南 涌 花 店","凉 茶","益 记 家 具"};
        for(int i=0;i<shops.Length;i++)
            Sign(shops[i],(i-7)*4.14f,3.26f,-15.49f,.302f).transform.rotation=Quaternion.Euler(0,180,0);
        enamel=new IceEnamel(GameObject.Find("Lingnan").transform);
        enamel.NorthStop(Sign);
        enamel.GrocerType(Sign);
        enamel.WindowTables(Sign);
        district=new IceDistrict(GameObject.Find("Lingnan").transform,Sign);
        glass.District=district;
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
        Sign("南 洄",1.562f,1.31f,7.86f,.017f).color=new Color(.18f,.103f,.062f);
        var items=new[]{"冻柠茶\n蛋  挞","热奶茶\n奶黄包","红豆冰\n少  冰",
            "鸳  鸯\n云  吞","滑蛋饭\n冻奶茶","杏仁冻\n外  带","菠萝油\n热奶茶"};
        var quantities=new[]{"1\n1","2\n1","1\n·","1\n1","1\n1","2\n·","2\n2"};
        for(int i=0;i<items.Length;i++){
            float x=i<4?-.32f+.14f*i:.83f+.14f*(i-4);
            var ticket=Sign("取餐  "+(13+i).ToString(),x,2.142f,7.599f,.019f);
            ticket.color=new Color(.304f,.125f,.087f);
            var order=Sign(items[i],x-.014f,2.103f,7.604f,.015f);
            order.color=new Color(.125f,.186f,.287f);
            Sign(quantities[i],x+.039f,2.103f,7.604f,.015f).color=order.color;
        }
        Sign("￥  0.00",.276f,1.485f,6.049f,.044f).color=new Color(.486f,1,.878f);
        Sign("南 洄  ·  08",.306f,1.171f,5.992f,.013f).color=new Color(.24f,.12f,.05f);
        Sign("0.00",.449f,1.394f,6.171f,.033f).transform.rotation=Quaternion.Euler(0,180,0);
        Sign("菠 萝 油    6", -1.302f,1.299f,5.992f,.032f);
        Sign("奶 黄 包    5", -1.302f,1.572f,5.992f,.032f);
        var pad=Sign("南洄冰室   点餐单",.926f,1.118f,6.108f,.018f);
        pad.transform.rotation=Quaternion.Euler(90,180,0);
        pad.color=new Color(.215f,.364f,.297f);
        var keys=new[]{"找零退清折锁","计件789单","合单456改","金价123开","收款.付 0"};
        for(int j=0;j<5;j++)for(int i=0;i<6;i++){
            if(j==4 && i==1)continue;
            var letter=Sign(keys[j][5-i].ToString(),.349f+i*.04f+(j==4 && i==0?.02f:0),
                1.35f-.182f*(j*.044f-.086f),6.186f+j*.044f,.017f);
            letter.transform.rotation=Quaternion.Euler(79.7f,180,0);
            if(i<4 && j!=0)letter.color=new Color(.135f,.174f,.155f);
        }
        SetNight(false);
        var args=System.Environment.GetCommandLineArgs();
        review=!Application.isEditor && args.Contains("-iceReview");
        if(JiangwanStudy.Active && !(review && args.Contains("-iceObjectStudy")))
            district.SetFixedMotion(rotor);
        if(JiangwanStudy.Active && !(review && args.Contains("-iceNoRooms")))
            district.InstallRoomScreens(GetComponent<Camera>());
        bool testExit=review && args.Contains("-iceArrival") && !args.Contains("-iceTour");
        if(testExit && !CheckBus()){
            Debug.LogError("Blocked bus envelope");Application.Quit(30);return;
        }
        if(testExit)transform.position=new Vector3(ExitX,DeckY+1.64f,-12.87f);
        else if(review?(args.Contains("-iceArrival") || args.Contains("-iceQuarter") || args.Contains("-iceFerry")):!args.Contains("-iceCafe")){
            yaw=StartYaw;pitch=StartTilt;
            transform.SetPositionAndRotation(new Vector3(ExitX,1.63f,LandingZ),Quaternion.Euler(pitch,yaw,0));
        }
        var rig=new GameObject("Walker");
        rig.transform.position=transform.position;
        transform.SetParent(rig.transform,true);
        body=Rider(rig);
        Application.targetFrameRate=60;
        if(review){
            Application.runInBackground=true;
            if(args.Contains("-iceFerry") && args.Contains("-iceTour") && args.Contains("-iceMotion"))
                StartCoroutine(MotionStudy(args));
            else if(testExit)StartCoroutine(ArrivalReview());
            else if(args.Contains("-iceFerry") && args.Contains("-iceStudio") && !args.Contains("-iceTour"))
                StartCoroutine(StudioReview());
            else if(args.Contains("-iceFerry") && args.Contains("-iceTea") && !args.Contains("-iceTour"))
                StartCoroutine(TeaReview());
            else if(args.Contains("-iceFerry") && !args.Contains("-iceTour"))
                StartCoroutine(FerryReview());
            else if(args.Contains("-iceQuarter") && !args.Contains("-iceTour"))
                StartCoroutine(QuarterReview());
            else if(args.Contains("-iceBench"))
                StartCoroutine(Benchmark());
            else if(System.Environment.GetCommandLineArgs().Contains("-iceEdges"))
                StartCoroutine(Edges());
            else if(System.Environment.GetCommandLineArgs().Contains("-iceTour"))
                StartCoroutine(Tour());
            else StartCoroutine(Review());
        }
    }
    void OnDestroy(){
        district?.Dispose();
        enamel?.Dispose();
        glass?.Dispose();
        optics?.Dispose();
        if(lettering) Destroy(lettering);
        if(font) Destroy(font);
    }
    void LateUpdate(){
        if(!review)glass.Render();
    }
    void Update(){
        if(review)return;
        Spin(Time.deltaTime);
        var k=Keyboard.current;
        var m=Mouse.current;
        if(k==null||m==null)return;
        if(k.tKey.wasPressedThisFrame)SetNight(!night);
        if(k.yKey.wasPressedThisFrame)SetLook((look+1)%4);
        if(k.fKey.wasPressedThisFrame){
            optics.Palette.Show(!optics.Palette.Enabled);
            optics.ResetEye();
        }
        if(k.vKey.wasPressedThisFrame && optics.Samples==1)
            optics.SetTemporal(!optics.Temporal);
        if(k.pKey.wasPressedThisFrame){
            var data=GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
            data.renderPostProcessing=!data.renderPostProcessing;
            optics.ResetEye();
        }
        if(k.eKey.wasPressedThisFrame)district?.UseDoor(transform.position);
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
        Walk(Quaternion.Euler(0,yaw,0)*dir.normalized,Time.deltaTime);
    }
    // Preserve elapsed walking time through ordinary stalls. Never teleport
    // through a doorway after a debugger break or a suspended window.
    void Walk(Vector3 dir,float dt){
        dt=Mathf.Min(dt,.15f);
        int steps=Mathf.Clamp(Mathf.CeilToInt(dt*60),1,9);
        for(int i=0;i<steps;i++){
            district?.SlideDoors(transform.position,dt/steps);
            Move(dir,dt/steps);
        }
    }
    void Move(Vector3 dir,float dt){body.Move((dir*2.4f-Vector3.up*3)*dt);}
    IEnumerator Benchmark(){
        Application.targetFrameRate=-1;
        QualitySettings.vSyncCount=0;
        var cam=GetComponent<Camera>();
        cam.enabled=false;
        var frame=new RenderTexture(1280,720,24,optics.FrameFormat){antiAliasing=optics.Samples};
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
                    Spin(1/60f);
                    pavement.Preview(mode>0,rain,rain,n/60f,mode!=3);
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
    // Traverse with the same controller as play. Elapsed simulation time
    // advances by a fixed 1/24 s per saved frame, independent of JPEG I/O.
    IEnumerator Tour(){
        yield return null;
        var cam=GetComponent<Camera>();
        var args=System.Environment.GetCommandLineArgs();
        bool measure=args.Contains("-icePace");
        bool quarter=args.Contains("-iceQuarter");
        bool ferry=args.Contains("-iceFerry");
        float[] ferryLevels=null;
        bool arrival=ferry || quarter || args.Contains("-iceArrival");
        bool audit=!arrival && args.Contains("-icePlaneAudit") && !measure && args.Contains("-iceDay");
        bool window=measure && args.Contains("-iceWindow");
        bool sixty=(measure || audit) && args.Contains("-ice60");
        bool paced=sixty || window || (measure && (args.Contains("-iceLimit") || args.Contains("-iceLoop")));
        if(sixty && !window && args.Contains("-iceDrain") && args.Contains("-iceFree"))paced=false;
        RenderTexture target=null;
        bool playerLoop=window || (measure && args.Contains("-iceLoop"));
        cam.enabled=playerLoop;
        if(!window){
            target=new RenderTexture(1280,720,24,optics.FrameFormat){antiAliasing=optics.Samples};
            cam.targetTexture=target;
        }
        Texture2D pixels=null;
        if(measure){
            QualitySettings.vSyncCount=0;
            Application.targetFrameRate=paced?60:-1;
            Debug.Log($"ICE_LOOP window={window} automatic={playerLoop} limit={Application.targetFrameRate}");
        }else pixels=new Texture2D(1280,720,TextureFormat.RGB24,false);
        bool daylight=arrival || args.Contains("-iceDay");
        string dir=Path.Combine(Application.dataPath,"..",ferry?"FerryTour":quarter?"QuarterTour":arrival?"NorthTour":audit?
            (args.Contains("-iceStockMirror")?"PlaneStock":"PlaneTest"):daylight?"DayTour":"Tour");
        if(!measure)Directory.CreateDirectory(dir);
        SetNight(!daylight);
        float dt=sixty?1f/60:1f/24;
        // Move into position before the continuous take starts.
        var start=arrival?new Vector2(ExitX,LandingZ):daylight?new Vector2(-3.06f,-5.31f):new Vector2(4.49f,-14.72f);
        for(int i=0;i<160;i++){
            var delta=new Vector3(start.x-transform.position.x,0,start.y-transform.position.z);
            if(delta.magnitude<.055f)break;
            Move(delta.normalized,dt);
            if(i==159){Debug.LogError("Tour approach blocked");Application.Quit(15);yield break;}
        }
        int frame=0;
        float heading=-18,tilt=-9;
        var from=start;
        // x,z,yaw,pitch at the end of each shot segment.
        var path=new[]{
            new Vector4(1.25f,-14.72f,-5,-8),new Vector4(-2.25f,-8.69f,14,-8),
            new Vector4(-2.87f,-5.41f,28,-6),new Vector4(-.17f,-2.96f,14,4),
            new Vector4(0,.54f,0,3),new Vector4(0,2.84f,-32,9),
            new Vector4(0,4.61f,-23,3),new Vector4(0,5.37f,-9,8),
            new Vector4(0,5.37f,91,3),new Vector4(0,5.37f,180,5),
            new Vector4(0,1.02f,185,7),new Vector4(0,-2.34f,206,5)
        };
        int[] frames={52,96,52,56,53,40,40,38,48,48,68,57};
        if(daylight){
            heading=30;tilt=-8;
            path=new[]{
                new Vector4(0,-3,0,1),new Vector4(0,-1.44f,58,1),
                new Vector4(0,.52f,5,2),new Vector4(0,2.17f,-74,22),
                new Vector4(0,3.72f,-24,4),new Vector4(0,5.39f,-54,13),
                new Vector4(0,5.42f,9,13),new Vector4(0,3.21f,52,7),
                new Vector4(3.33f,3.21f,30,-6),new Vector4(3.33f,5.3f,-17,5),
                new Vector4(3.33f,7.16f,-104,14),new Vector4(.4f,7.16f,-180,24),
                new Vector4(.31f,7.16f,-172,3)
            };
            frames=new[]{52,48,37,41,51,54,42,54,49,39,60,68,53};
        }
        if(arrival){
            if(ferry)ferryLevels=FerryTour(out path,out frames,args.Contains("-iceTea"));
            else if(quarter)QuarterWalk(out path,out frames);
            else NorthWalk(out path,out frames);
            heading=StartYaw;tilt=StartTilt;
        }
        // -ice60 samples the same path at a normal play cadence. Round
        // cumulative frame counts so odd segment lengths do not add drift.
        if(sixty){
            int elapsed=0,previous=0;
            for(int i=0;i<frames.Length;i++){
                elapsed+=frames[i];
                int end=(elapsed*5+1)/2;
                frames[i]=end-previous;
                previous=end;
            }
        }
        double[] ms=null;
        IceFrameTrace trace=null;
        int initialGlass=glass.Draws,initialWet=pavement.ReflectionCount;
        if(measure){
            ms=new double[frames.Sum()];
            trace=new IceFrameTrace(cam,ms.Length,args.Contains("-iceTrace"));
            transform.rotation=Quaternion.Euler(tilt,heading,0);
            bool cold=window && args.Contains("-iceCold");
            for(int i=0;i<(cold?0:36);i++){
                pavement.Preview(!daylight,daylight?0:1,daylight?0:1,0,false);
                if(!playerLoop)cam.Render();
                yield return null;
            }
            Debug.Log($"ICE_PACE_DEVICE {SystemInfo.graphicsDeviceName} {Screen.width}x{Screen.height}");
            initialGlass=glass.Draws;
            initialWet=pavement.ReflectionCount;
            trace.Start();
        }
        for(int s=0;s<path.Length;s++){
            var stop=path[s];
            var to=new Vector2(stop.x,stop.y);
            for(int k=1;k<=frames[s];k++){
                float t=(float)k/frames[s];
                Vector2 goal=Vector2.Lerp(from,to,t);
                var pos=transform.position;
                Vector3 offset=new Vector3(goal.x-pos.x,0,goal.y-pos.z);
                Walk(Vector3.ClampMagnitude(offset/(2.4f*dt),1),dt);
                bool outside=ferry?!FerryHeight(ferryLevels,s,t):pos.y<1.42f || pos.y>(quarter?2.13f:1.74f);
                if(offset.magnitude>.19f || outside){
                    trace?.Dispose();
                    Debug.LogError("Tour deviated "+frame+" "+pos);Application.Quit(16);yield break;
                }
                transform.rotation=Quaternion.Euler(Mathf.SmoothStep(tilt,stop.w,t),Mathf.SmoothStep(heading,stop.z,t),0);
                Spin(dt);
                trace?.Moved(frame,s,glass.Draws);
                pavement.Preview(!daylight,daylight?0:1,daylight?0:1,frame*dt,false);
                trace?.Reflected(frame,glass);
                if(!playerLoop)cam.Render();
                if(audit){
                    // Hold the same simulation rate and Halton sequence for both passes.
                    if((frame<390 || (frame>=440 && frame<610) || (frame>=1200 && frame<1520)) && frame%10==0){
                        ReadDisplay(target,pixels);
                        File.WriteAllBytes(Path.Combine(dir,frame.ToString("D4")+".png"),pixels.EncodeToPNG());
                        Debug.Log($"ICE_AUDIT {frame} {Time.frameCount} {transform.position} {glass.PassMask}");
                    }
                    frame++;
                    yield return null;
                    continue;
                }
                if(measure){
                    trace.Submitted(frame);
                    yield return null;
                    ms[frame]=trace.Finish(frame);
                    frame++;
                    continue;
                }
                ReadDisplay(target,pixels);
                File.WriteAllBytes(Path.Combine(dir,frame.ToString("D4")+".jpg"),pixels.EncodeToJPG(96));
                frame++;
                yield return null;
            }
            from=to;
            heading=stop.z;
            tilt=stop.w;
        }
        Debug.Log($"ICE_DRAWS {frame} {glass.Draws-initialGlass} {pavement.ReflectionCount-initialWet}");
        if(measure){
            bool rendered=trace.Report(frame);
            trace.Dispose();
            if(!rendered){
                Debug.LogError("Incomplete main camera draws");
                Application.Quit(22);yield break;
            }
            System.Array.Sort(ms);
            double Percentile(float fraction){return ms[Mathf.CeilToInt(fraction*frame)-1];}
            Debug.Log(System.FormattableString.Invariant($"ICE_PACE_OK {frame} {Percentile(.5f):F2} {Percentile(.95f):F2} {Percentile(.99f):F2} {ms[frame-1]:F2}"));
        }else Debug.Log("ICE_TOUR_OK "+frame);
        Application.Quit();
    }
    // A pure yaw sweep with the same eye point, light and stationary fan.
    // Compare with spatial AA and the previous temporal settings. Render the
    // central view at twice the linear resolution as a separate detail check.
    IEnumerator Edges(){
        yield return null;
        if(optics.Samples!=1){Debug.LogError("Edges requires single sample");Application.Quit(23);yield break;}
        var cam=GetComponent<Camera>();
        cam.enabled=false;
        var main=new RenderTexture(1280,720,24,optics.FrameFormat);
        var large=new RenderTexture(2560,1440,24,optics.FrameFormat);
        var stops=new[]{new Vector3(-3.06f,30,-5.31f),new Vector3(0,0,3.12f)};
        // The extra sweep is opt-in. Keep the existing comparison and its
        // Halton phase intact. Walk to the same spot for both mirror builds.
        bool mirrorOnly=System.Environment.GetCommandLineArgs().Contains("-iceMirror");
        if(mirrorOnly)stops=new[]{new Vector3(0,-90,3.02f),new Vector3(0,-127,4.91f)};
        // Two launches start the temporal sweeps on the same Halton sample.
        bool baseline=System.Environment.GetCommandLineArgs().Contains("-icePrevious");
        int count=0;
        for(int i=0;i<stops.Length;i++){
            var stop=stops[i];
            // Same collision walk as the tour. Return to the centreline under
            // the arcade before going indoors.
            foreach(var goal in (i==0 || mirrorOnly)?new[]{stop}:new[]{new Vector3(0,0,-3),stop}){
                int n=0;
                while(true){
                    var delta=new Vector3(goal.x-transform.position.x,0,goal.z-transform.position.z);
                    if(delta.magnitude<.045f)break;
                    if(++n>300){Debug.LogError("Edge approach blocked");Application.Quit(23);yield break;}
                    Walk(delta.normalized,1f/60);
                }
            }
            string[] labels=mirrorOnly?new[]{"sweep","travel"}:
                new[]{baseline?"previous":"current",baseline?"spatial":"reference"};
            foreach(string label in labels){
                if(mirrorOnly)Debug.Log($"ICE_MIRROR_PHASE {i} {label} {Time.frameCount} {transform.position}");
                if(label=="current" || label=="previous")
                    Debug.Log($"ICE_PHASE {i} {Time.frameCount} {label}");
                bool reference=label=="reference";
                cam.targetTexture=reference?large:main;
                optics.SetTemporal(mirrorOnly || label=="previous" || label=="current",label=="previous");
                for(int step=-20;step<=7;step++){
                    if(reference && step!=0){yield return null;continue;}
                    bool travel=label=="travel";
                    if(travel)Walk(Vector3.forward*.5f,1f/60);
                    transform.rotation=Quaternion.Euler(mirrorOnly?-13:0,stop.y+(travel?0:step*.06f),0);
                    pavement.Preview(false);
                    if(step< -7)cam.Render();
                    else{
                        if(!Capture(cam,cam.targetTexture,$"edge-{i}-{label}-{step+7:D2}")){
                            Application.Quit(23);yield break;
                        }
                        count++;
                    }
                    yield return null;
                }
            }
        }
        cam.targetTexture=null;
        Destroy(main);Destroy(large);
        Debug.Log($"ICE_EDGES_OK {count}");
        Application.Quit();
    }
    // URP inherits the off-screen target's format before bloom and tonemapping.
    // Preserve lamp intensities until after the camera has processed the image.
    static void ReadDisplay(RenderTexture target,Texture2D pixels){
        var previous=RenderTexture.active;
        var display=RenderTexture.GetTemporary(target.width,target.height,0,
            RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        try{
            Graphics.Blit(target,display);
            RenderTexture.active=display;
            pixels.ReadPixels(new Rect(0,0,target.width,target.height),0,0,false);
            pixels.Apply(false);
        }finally{
            RenderTexture.active=previous;
            RenderTexture.ReleaseTemporary(display);
        }
    }
    // Each still is taken from a position reached with the controller.
    bool Capture(Camera cam,RenderTexture target,string name){
        var previous=RenderTexture.active;
        var image=new Texture2D(target.width,target.height,TextureFormat.RGB24,false);
        try{
            cam.Render();
            ReadDisplay(target,image);
            if(!image.GetPixels32().Where((c,i)=>i%127==0).Any(c=>c.g>45)){
                Debug.LogError("Blank capture "+name);
                return false;
            }
            File.WriteAllBytes(Path.Combine(Application.dataPath,"..",name+".png"),image.EncodeToPNG());
            return true;
        }finally{
            RenderTexture.active=previous;
            Destroy(image);
        }
    }
    IEnumerator Review(){
        yield return null;
        if(!pavement.CheckCycle()){
            Debug.LogError("Rain and drying sequence failed");Application.Quit(6);yield break;
        }
        var targetFrame=new RenderTexture(Screen.width,Screen.height,24,optics.FrameFormat){antiAliasing=optics.Samples};
        var cam=GetComponent<Camera>();
        cam.targetTexture=targetFrame;
        int index=0;
        var blades=rotor.GetComponent<Renderer>();
        var initial=rotor.rotation;
        var direction=transform.rotation;
        glass.Render();
        int first=glass.Draws;
        glass.Render();
        if(first==0 || first!=glass.Draws){
            Debug.LogError("Static glazing cache failed");Application.Quit(18);yield break;
        }
        transform.Rotate(0,3,0);
        glass.Render();
        int turned=glass.Draws;
        SetNight(true);
        glass.Render();
        if(turned<=first || glass.Draws<=turned){
            Debug.LogError("Stale glazing on turn or lighting change");Application.Quit(18);yield break;
        }
        Debug.Log($"ICE_GLASS_OK {first} {turned} {glass.Draws}");
        SetNight(false);
        transform.rotation=direction;
        Spin(.25f);
        if(blades.isPartOfStaticBatch || Quaternion.Angle(initial,rotor.rotation)<30){
            Debug.LogError("Fan is static"); Application.Quit(5);yield break;
        }
        foreach(var stop in new[]{
            new Vector4(0,-6.94f,0,-9),new Vector4(0,-1.44f,0,2),
            new Vector4(0,1.75f,30,9),new Vector4(0,3.18f,-57,22),
            new Vector4(-3.34f,3.18f,134,14),new Vector4(-3.34f,.57f,56,8),
            new Vector4(0,.57f,0,0),new Vector4(0,5.42f,180,6),new Vector4(0,-3,0,0),
            new Vector4(-3.06f,-5.31f,30,-8),new Vector4(4.49f,-14.72f,-18,-9)}){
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
            if(index==10 && (transform.position.z> -14.64f || Mathf.Abs(transform.position.y-1.62f)>.06f)){
                Debug.LogError("Kerb crossing failed "+transform.position);Application.Quit(12);yield break;
            }
            for(int mode=0;mode<(index==0?10:index==7 || index==10?4:2);mode++){
                SetNight(mode%2==1);
                if(mode==2 && index!=10)transform.rotation=Quaternion.Euler(index==7?2:17,0,0);
                if(mode==8)SetNight(true);
                if(!optics.Ready() || (index==0 && mode<2 && !optics.CheckCapture())){
                    Debug.LogError("Missing shop reflections");Application.Quit(11);yield break;
                }
                if(index==10 && mode>=2)pavement.Preview(true,1,1,1.37f);
                else pavement.Preview(mode>=4,mode>=6 && mode<=8?1:0,mode>=6?1:0,mode==8?1.63f:1.37f);
                yield return null;
                string prefix=mode<2?"":index==10?"storm-":index==7?"bar-":mode<4?"dry-":mode<6?"wet-":mode<8?"rain-":mode==8?"later-":"drips-";
                if(!Capture(cam,targetFrame,prefix+(night?"night":"ice")+index)){
                    Application.Quit(4);yield break;
                }
                if(index==5 && mode<2){
                    // Compare with the player camera before its final display blit.
                    // A hidden Windows build may have no readable swap chain.
                    var surface=RenderTexture.GetTemporary(Screen.width,Screen.height,0,RenderTextureFormat.DefaultHDR);
                    bool received=false;
                    void CopyFrame(RenderTargetIdentifier src,CommandBuffer cmd){
                        cmd.Blit(src,surface);
                        received=true;
                    }
                    cam.targetTexture=null;
                    CameraCaptureBridge.AddCaptureAction(cam,CopyFrame);
                    try{
                        cam.Render();
                        if(!received){
                            Debug.LogError("Missing player colour buffer");Application.Quit(21);yield break;
                        }
                        var screen=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
                        ReadDisplay(surface,screen);
                        string file=night?"screen-night5.png":"screen-day5.png";
                        File.WriteAllBytes(Path.Combine(Application.dataPath,"..",file),screen.EncodeToPNG());
                        Destroy(screen);
                    }finally{
                        CameraCaptureBridge.RemoveCaptureAction(cam,CopyFrame);
                        cam.targetTexture=targetFrame;
                        RenderTexture.ReleaseTemporary(surface);
                    }
                }
                if((index==5 || index==9 || index==7) && mode<2){
                    optics.Palette.Show(false);
                    if(!Capture(cam,targetFrame,(night?"plain-night":"plain-day")+index)){Application.Quit(20);yield break;}
                    optics.Palette.Show(true);
                }
                if((index==5 && mode==0) || (index==7 && mode==2)){
                    var shadow=GameObject.Find("Floor_Contact").GetComponent<Renderer>();
                    if(!shadow.sharedMaterial.GetTexture("_Occlusion")){
                        Debug.LogError("Missing contact map");Application.Quit(19);yield break;
                    }
                    var block=new MaterialPropertyBlock();
                    block.SetFloat("_BakedStrength",0);
                    shadow.SetPropertyBlock(block);
                    if(!Capture(cam,targetFrame,"unbaked"+index)){Application.Quit(19);yield break;}
                    shadow.SetPropertyBlock(null);
                }
            }
            if(index==2){
                SetNight(false);
                transform.rotation=Quaternion.Euler(-7,-71,0);
                pavement.Preview(false);
                if(!Capture(cam,targetFrame,"silver2")){Application.Quit(17);yield break;}
                var pose=rotor.rotation;
                int before=glass.Draws;
                Spin(.1f);
                glass.Render();
                if(glass.Draws==before){
                    Debug.LogError("Stale mirror fan");Application.Quit(18);yield break;
                }
                Spin(-.1f);
                if(Quaternion.Angle(pose,rotor.rotation)>.1f){
                    Debug.LogError("Mirror test changed fan pose");Application.Quit(18);yield break;
                }
                transform.rotation=Quaternion.Euler(24,-83,0);
                pavement.Preview(false);
                if(!Capture(cam,targetFrame,"tea2")){Application.Quit(17);yield break;}
            }
            if(index==1){
                SetNight(false);
                pavement.Preview(false);
                transform.rotation=Quaternion.Euler(1,58,0);
                glass.Render();
                if(!glass.CheckFrontage(Path.Combine(Application.dataPath,"..","mirror1.png")) ||
                   !Capture(cam,targetFrame,"grazing")){Application.Quit(17);yield break;}
                glass.Render(false);
                if(!Capture(cam,targetFrame,"transmit1")){Application.Quit(17);yield break;}
                glass.Render();
            }
            if(index==8 || index==9){
                SetNight(false);
                pavement.Preview(false);
                if(!glass.CheckFrontage(Path.Combine(Application.dataPath,"..","mirror"+index+".png"))){
                    Application.Quit(17);yield break;
                }
                glass.Render(false);
                if(!Capture(cam,targetFrame,"transmit"+index)){
                    Application.Quit(17);yield break;
                }
                glass.Render();
            }
            // Compare dry daylight without post, overcast, and late sun.
            if(index==5 || index==9 || index==10){
                var data=GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
                pavement.Preview(false);
                foreach(int light in new[]{0,2,3}){
                    SetLook(light);
                    glass.Render();
                    data.renderPostProcessing=light!=0;
                    yield return null;
                    string name=light==0?"raw":light==2?"cloud":"dusk";
                    if(!optics.Ready() || (index==5 && light!=0 && !optics.CheckCapture()) ||
                       !Capture(cam,targetFrame,name+index)){
                        Debug.LogError("Light study failed "+name+index);Application.Quit(14);yield break;
                    }
                }
                data.renderPostProcessing=true;
            }
            if(index==7){
                SetNight(false);
                pavement.Preview(false);
                transform.rotation=Quaternion.Euler(19,-54,0);
                glass.Render();
                if(!Capture(cam,targetFrame,"pastry7")){Application.Quit(17);yield break;}
                SetNight(true);
                glass.Render();
                if(!Capture(cam,targetFrame,"pastry-night7")){Application.Quit(17);yield break;}
            }
            SetNight(false);
            pavement.Preview(false);
            index++;
        }
        // Return to the exact approach for the original collision tests.
        for(int step=0;;step++){
            var offset=new Vector3(-transform.position.x,0,-3-transform.position.z);
            if(offset.magnitude<.05f)break;
            if(step>300){Debug.LogError("Street return blocked");Application.Quit(13);yield break;}
            Move(offset.normalized,.02f);
            if(step%24==0)yield return null;
        }
        for(int i=0;i<100;i++)Move(Vector3.forward,.02f);
        for(int i=0;i<50;i++)Move(Vector3.left,.02f);
        if(Mathf.Abs(transform.position.y-1.62f)>.05f || transform.position.x < -1.2f || transform.position.x>-.15f){
            Debug.LogError("Table collision failed "+transform.position);Application.Quit(3);yield break;
        }
        // Inspect the glass from the nearest walkable approach with a tighter lens.
        float originalFov=cam.fieldOfView;
        cam.fieldOfView=19;
        transform.LookAt(new Vector3(-1.656f,.929f,1.996f));
        foreach(bool evening in new[]{false,true}){
            SetNight(evening);
            glass.Render();
            if(!Capture(cam,targetFrame,evening?"drink-night":"drink-day")){Application.Quit(17);yield break;}
        }
        foreach(bool timetable in new[]{false,true}){
            if(timetable)for(int i=0;i<22;i++)Move(Vector3.right,.02f);
            var focus=timetable?new Vector3(1.71f,.797f,1.96f):new Vector3(-1.57f,.797f,1.91f);
            cam.fieldOfView=23;
            transform.LookAt(focus);
            foreach(bool evening in new[]{false,true}){
                SetNight(evening);
                glass.Render();
                string seat=timetable?"leaflet":"receipt";
                if(!Capture(cam,targetFrame,seat+(evening?"-night":"-day"))){
                    Application.Quit(17);yield break;
                }
            }
        }
        cam.fieldOfView=originalFov;
        SetNight(false);
        // Follow the cross aisle, serve tea, return through the kitchen entrance.
        foreach(var point in new[]{
            new Vector2(0,1.8f),new Vector2(0,3.21f),new Vector2(3.33f,3.21f),
            new Vector2(3.33f,7.16f),new Vector2(.4f,7.16f),new Vector2(-1.32f,7.16f),
            new Vector2(3.26f,7.16f),new Vector2(3.26f,8.77f),new Vector2(1.94f,8.77f),new Vector2(.2f,8.77f)}){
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
            if(point.x==3.33f && point.y>7){
                transform.LookAt(new Vector3(1.56f,1.35f,7.78f));
                cam.fieldOfView=28;
                glass.Render();
                if(!Capture(cam,targetFrame,"mixer")){Application.Quit(17);yield break;}
                cam.fieldOfView=originalFov;
            }
            if(point.x==.4f || point.x==1.94f){
                bool sink=point.y>8;
                Vector3 focus=sink?new Vector3(1.93f,.83f,9.81f):new Vector3(.38f,1.32f,6.24f);
                transform.LookAt(focus);
                glass.Render();
                if(!Capture(cam,targetFrame,sink?"wash":"till")){Application.Quit(17);yield break;}
                if(!sink){
                    transform.LookAt(new Vector3(.04f,1.34f,7.81f));
                    glass.Render();
                    if(!Capture(cam,targetFrame,"strain")){Application.Quit(17);yield break;}
                    cam.fieldOfView=36;
                    transform.LookAt(new Vector3(-.1f,2.115f,7.6f));
                    glass.Render();
                    if(!Capture(cam,targetFrame,"rail")){Application.Quit(17);yield break;}
                    cam.fieldOfView=originalFov;
                    transform.rotation=Quaternion.Euler(3,180,0);
                    foreach(bool evening in new[]{false,true}){
                        SetNight(evening);
                        string suffix=evening?"-night":"-day";
                        glass.Render();
                        if(!glass.CheckFrontage(Path.Combine(Application.dataPath,"..","strip"+suffix+".png"),true) ||
                           !Capture(cam,targetFrame,"counter"+suffix)){Application.Quit(17);yield break;}
                        glass.Render(fullWindow:true);
                        if(!Capture(cam,targetFrame,"wide"+suffix)){Application.Quit(17);yield break;}
                        glass.Render(false);
                        if(!Capture(cam,targetFrame,"clear"+suffix)){Application.Quit(17);yield break;}
                    }
                    SetNight(false);
                }
            }
        }
        transform.LookAt(new Vector3(1.51f,1.334f,7.867f));
        glass.Render();
        if(!Capture(cam,targetFrame,"mixer-back")){Application.Quit(17);yield break;}
        Debug.Log("ICE_KITCHEN_OK");
        Debug.Log("ICE_OK "+index+" "+transform.position);
        Application.Quit();
    }
}
