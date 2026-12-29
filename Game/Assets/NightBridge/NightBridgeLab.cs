using System.Collections.Generic;
using ProjectException;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace NightBridge
{
    // Attach once in an otherwise empty scene with a Main Camera and directional light.
    public sealed partial class NightBridgeLab : MonoBehaviour
    {
#if ENABLE_INPUT_SYSTEM
        static readonly Key[] Digits={Key.Digit1,Key.Digit2,Key.Digit3,Key.Digit4,Key.Digit5,Key.Digit6,Key.Digit7};
#endif
        readonly BridgeView view=new BridgeView();
        readonly Dictionary<string,Material> palette=new Dictionary<string,Material>();
        Transform observer,guard,crate,shield;
        readonly Transform[] balls=new Transform[2];
        Camera eye;
        [SerializeField] Material surface=null;
        Shader shader;
        Collider deck;
        Font font;
        const int IgnoreRaycast=2;

        Transform Shape(string id, PrimitiveType kind, Vector3 at, Vector3 size, string hex,
            bool solid=false, Transform parent=null)
        {
            var go=GameObject.CreatePrimitive(kind);
            go.name=id;
            go.transform.SetParent(parent ? parent : transform,false);
            go.transform.localPosition=at;
            go.transform.localScale=size;
            if(!solid)
            {
                go.layer=IgnoreRaycast;
                go.GetComponent<Collider>().enabled=false;
            }
            Material mat;
            if(!palette.TryGetValue(hex,out mat))
            {
                Color color;
                ColorUtility.TryParseHtmlString("#"+hex,out color);
                mat=surface ? new Material(surface) : new Material(shader);
                mat.color=color;
                if(mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness",.24f);
                if(hex=="91FFF9" || hex=="FFE4A6" || hex=="FF2338" || hex=="008CFF")
                {
                    mat.EnableKeyword("_EMISSION");
                    mat.SetColor("_EmissionColor",color.linear*.85f);
                }
                palette.Add(hex,mat);
            }
            go.GetComponent<Renderer>().sharedMaterial=mat;
            return go.transform;
        }

        Transform Person(string id,string coat)
        {
            var body=new GameObject(id).transform;
            body.SetParent(transform,false);
            foreach(int side in new[]{-1,1})
            {
                Shape("Leg",PrimitiveType.Capsule,new Vector3(.15f*side,.41f,0),new Vector3(.22f,.36f,.24f),"1A2B40",false,body);
                Shape("Boot",PrimitiveType.Cube,new Vector3(.15f*side,.10f,.04f),new Vector3(.23f,.18f,.37f),"142132",false,body);
                Shape("Sleeve",PrimitiveType.Capsule,new Vector3(.34f*side,1.03f,0),new Vector3(.17f,.34f,.2f),coat,false,body);
            }
            Shape("Coat",PrimitiveType.Cube,new Vector3(0,1.05f,0),new Vector3(.56f,.8f,.4f),coat,false,body);
            Shape("Reflector",PrimitiveType.Cube,new Vector3(0,1.22f,0),new Vector3(.58f,.075f,.42f),"FFE4A6",false,body);
            Shape("Head",PrimitiveType.Sphere,new Vector3(0,1.66f,0),Vector3.one*.49f,"EDB68A",false,body);
            Shape("Cap",PrimitiveType.Cube,new Vector3(0,1.85f,.05f),new Vector3(.53f,.12f,.6f),"152636",false,body);
            return body;
        }
        void LightStreet()
        {
            RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight=new Color(.53f,.62f,.76f);
            RenderSettings.fog=true;
            RenderSettings.fogMode=FogMode.Linear;
            RenderSettings.fogColor=eye.backgroundColor;
            RenderSettings.fogStartDistance=14;
            RenderSettings.fogEndDistance=52;
            Shape("River",PrimitiveType.Cube,new Vector3(0,-3,0),new Vector3(100,.12f,100),"182F47");
            for(int i=-7;i<=7;i++)
            {
                Shape("Lane",PrimitiveType.Cube,new Vector3(0,.01f,2*i),new Vector3(.08f,.02f,1),"D7BD7A");
                foreach(int k in new[]{-1,1})
                {
                    if(i%3==0 && i!=0)
                    {
                        float x=k*4.8f;
                        Shape("Lamp",PrimitiveType.Cube,new Vector3(x,2.25f,i*2),new Vector3(.12f,4.5f,.12f),"1B293F");
                        Shape("Lantern",PrimitiveType.Cube,new Vector3(x-k*.4f,4.45f,i*2),new Vector3(.9f,.12f,.22f),"FFE4A6");
                    }
                    int h=5+((i+10)*(i+10)+k*3)%9;
                    Shape("Tower",PrimitiveType.Cube,new Vector3(3*i,h/2f-3,k*26),new Vector3(2.88f,h,5),"273F59");
                    for(int level=0;level<3;level++)
                        Shape("Window row",PrimitiveType.Cube,new Vector3(3*i,h-4-level*1.3f,k*23.45f),
                            new Vector3(2.2f,.17f,.05f),level==1 && i%4==0?"FFE4A6":"59819D");
                }
            }
            foreach(int k in new[]{-1,1})
            {
                Shape("Handrail",PrimitiveType.Cube,new Vector3(k*4.9f,1,0),new Vector3(.13f,.05f,30),"91FFF9");
                Shape("Lane edge",PrimitiveType.Cube,new Vector3(k*3.9f,.01f,0),new Vector3(.1f,.02f,30),"D7BD7A");
            }
        }

        void Start()
        {
            eye=Camera.main;
            shader=surface ? surface.shader : Shader.Find("Universal Render Pipeline/Lit");
            if(!eye || !shader)
            {
                Debug.LogError("NightBridge needs a MainCamera and URP Lit shader.");
                enabled=false;
                return;
            }
            font=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei","SimHei","Arial"},18);
            eye.clearFlags=CameraClearFlags.SolidColor;
            eye.backgroundColor=new Color(.06f,.11f,.2f);
            eye.fieldOfView=46;
            deck=Shape("Deck",PrimitiveType.Cube,new Vector3(0,-.2f,0),new Vector3(10,.4f,30),"384757",true).GetComponent<Collider>();
            Shape("Support",PrimitiveType.Cylinder,new Vector3(0,1.65f,5),new Vector3(1.1f,1.65f,1.1f),"627087",true);
            foreach(int k in new[]{-1,1})
            {
                Shape("Rail",PrimitiveType.Cube,new Vector3(k*4.9f,.5f,0),new Vector3(.12f,1,30),"708CA0",true);
                int post=k<0?3:5;
                Shape("Post "+post,PrimitiveType.Cube,new Vector3(k*2.2f,.012f,0),new Vector3(2,.024f,2),k<0?"4FA997":"C99655");
                for(int i=0;i<post;i++)
                    Shape("Stripe",PrimitiveType.Cube,new Vector3(k*2.2f+.22f*(i-(post-1)*.5f),.02f,-1.3f),
                        new Vector3(.1f,.04f,.3f),"FFF7BE");
                for(int i=-6;i<=6;i++)
                    Shape("Window",PrimitiveType.Cube,new Vector3(k*(14+i%3),0,i*4),
                        new Vector3(5,10+(i*i)%8,3.9f),"223955");
            }
            LightStreet();
            guard=Person("Guard","E57F32");
            guard.localRotation=Quaternion.Euler(0,180,0);
            observer=Person("Observer","129395");
            crate=Shape("Crate",PrimitiveType.Cube,Vector3.zero,Vector3.one,"A37544");
            foreach(int k in new[]{-1,1})
                Shape("Strap",PrimitiveType.Cube,new Vector3(.30f*k,0,0),new Vector3(.11f,1.03f,1.03f),"E9B567",false,crate);
            shield=new GameObject("Reject").transform;
            shield.SetParent(guard,false);
            foreach(int k in new[]{-1,1})
                Shape("Edge",PrimitiveType.Cube,new Vector3(.64f*k,1,0),new Vector3(.06f,2,.06f),"91FFF9",false,shield);
            Shape("Edge",PrimitiveType.Cube,new Vector3(0,2,0),new Vector3(1.34f,.06f,.06f),"91FFF9",false,shield);
            for(int i=0;i<2;i++)
                balls[i]=Shape(i==0?"Red":"Blue",PrimitiveType.Sphere,Vector3.zero,Vector3.one*.36f,i==0?"FF2338":"008CFF");
            Paint();
            if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-nightBridgeCheck")>=0)
            {
                checking=true;
                StartCoroutine(CheckRuntime());
            }
        }

        Clearance Inspect()
        {
            Physics.SyncTransforms();
            foreach(int post in new[]{3,5})
            {
                Vector3 p=Vector3.right*(float)BridgeView.Post(post);
                RaycastHit hit;
                if(!Physics.Raycast(p+Vector3.up*.2f,Vector3.down,out hit,.3f,Physics.DefaultRaycastLayers,
                    QueryTriggerInteraction.Ignore) || hit.collider!=deck) return Clearance.NoFloor;
                if(Physics.Linecast(observer.position+Vector3.up*1.55f,p+Vector3.up,Physics.DefaultRaycastLayers,
                    QueryTriggerInteraction.Ignore)) return Clearance.Hidden;
                if(Physics.CheckBox(p+Vector3.up*1.05f,new Vector3(.55f,1,.55f),Quaternion.identity,
                    Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore)) return Clearance.Occupied;
            }
            return view.Probe();
        }
        string exportStatus="";
        void ExportReplay()
        {
            var name="Bridge-"+System.DateTime.UtcNow.ToString("yyyyMMdd-HHmmss-fff")+".txt";
            var path=System.IO.Path.Combine(Application.persistentDataPath,name);
            try
            {
                System.IO.File.WriteAllLines(path,view.Session.Export());
                exportStatus="已保存 "+name;
                Debug.Log("Replay saved "+path);
            }
            catch(System.IO.IOException) { exportStatus="无法写入回放，请检查空间。"; }
            catch(System.UnauthorizedAccessException) { exportStatus="无法写入回放，请检查权限。"; }
        }
        void Confirm()
        {
            if(view.Index>=0) view.Commit(view.Index==1 ? Inspect() : Clearance.Safe);
        }
        void Update()
        {
            if(checking) return;
#if ENABLE_INPUT_SYSTEM
            var kb=Keyboard.current;
            if(kb!=null)
            {
                view.Move(kb.dKey.ReadValue()-kb.aKey.ReadValue(),kb.wKey.ReadValue()-kb.sKey.ReadValue(),
                    kb.eKey.ReadValue()-kb.qKey.ReadValue(),Time.unscaledDeltaTime);
                if(kb.rKey.wasPressedThisFrame) view.Reset();
                else if(kb.escapeKey.wasPressedThisFrame) view.Cancel();
                else if(kb.enterKey.wasPressedThisFrame) Confirm();
                else if(kb.tabKey.wasPressedThisFrame) view.Debug=!view.Debug;
                else for(int i=0;i<7;i++) if(kb[Digits[i]].wasPressedThisFrame) view.Pick(i);
            }
#elif ENABLE_LEGACY_INPUT_MANAGER
            view.Move(Axis(KeyCode.D,KeyCode.A),Axis(KeyCode.W,KeyCode.S),Axis(KeyCode.E,KeyCode.Q),Time.unscaledDeltaTime);
            if(Input.GetKeyDown(KeyCode.R)) view.Reset();
            else if(Input.GetKeyDown(KeyCode.Escape)) view.Cancel();
            else if(Input.GetKeyDown(KeyCode.Return)) Confirm();
            else if(Input.GetKeyDown(KeyCode.Tab)) view.Debug=!view.Debug;
            else for(int i=0;i<7;i++) if(Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha1+i))) view.Pick(i);
#endif
            Paint();
        }
#if ENABLE_LEGACY_INPUT_MANAGER
        int Axis(KeyCode positive,KeyCode negative)
        {
            return (Input.GetKey(positive)?1:0)-(Input.GetKey(negative)?1:0);
        }
#endif
        void Paint()
        {
            var s=view.Session;
            observer.position=new Vector3((float)view.X,0,(float)view.Z);
            observer.rotation=Quaternion.Euler(0,(float)view.Yaw*Mathf.Rad2Deg,0);
            eye.transform.position=observer.position-observer.forward*4.7f+Vector3.up*3.85f;
            eye.transform.rotation=observer.rotation*Quaternion.Euler(18,0,0);
            guard.position=Vector3.right*(float)BridgeView.Post(s.Guard.Position);
            guard.gameObject.SetActive(s.Guard.Alive);
            shield.gameObject.SetActive(s.Guard.Shielded);
            crate.position=new Vector3((float)BridgeView.Post(s.Box.Position),.53f,0);
            int i=0;
            foreach(var ball in s.Balls)
            {
                balls[i].position=new Vector3(i==0?-2.4f:-1.7f,2.55f,Mathf.Min(0,s.Step-ball.Due)*.6f);
                balls[i++].gameObject.SetActive(ball.State==Phase.Waiting || ball.State==Phase.Locked);
            }
        }
        void OnGUI()
        {
            if(!eye) return;
            var s=view.Session;
            GUI.matrix=Matrix4x4.Scale(new Vector3(Screen.width/1100f,Screen.height/680f,1));
            var style=new GUIStyle(GUI.skin.box){font=font,fontSize=17,alignment=TextAnchor.MiddleLeft};
            GUI.Box(new Rect(14,12,590,68),"  夜桥    "+s.Step+" / 10      "+view.Status+"\n  交班条件    双人生还，守卫回到 3 号岗",style);
            int y=12;
            foreach(var t in s.Balls) { GUI.Box(new Rect(724,y,360,34),"  "+s.Describe(t),style); y+=34; }
            if(view.Debug)
            {
                GUI.Box(new Rect(14,86,900,210),view.Details,style);
                if(GUI.Button(new Rect(16,304,134,35),"保存回放",style)) ExportReplay();
                if(exportStatus.Length!=0) GUI.Box(new Rect(156,304,532,35),exportStatus,style);
            }
            var saved=GUI.color;
            for(int i=0;i<10;i++)
            {
                GUI.color=i<s.Step ? new Color(.42f,.93f,.83f) : new Color(.24f,.32f,.4f);
                GUI.DrawTexture(new Rect(16+107*i,489,103,5),Texture2D.whiteTexture);
            }
            GUI.color=saved;
            GUI.Box(new Rect(14,502,1070,36),"  "+view.Hint,style);
            GUI.Box(new Rect(14,540,1070,40),"  "+view.Prompt,style);
            var button=new GUIStyle(GUI.skin.button){font=font,fontSize=16};
            for(int i=0;i<7;i++)
            {
                GUI.color=view.Index==i ? new Color(1,.76f,.37f) : saved;
                if(GUI.Button(new Rect(14+i*115,585,110,40),(i+1)+" "+BridgeView.Labels[i],button)) view.Pick(i);
            }
            GUI.color=saved;
            if(GUI.Button(new Rect(820,585,80,40),"确认",button)) Confirm();
            if(GUI.Button(new Rect(905,585,80,40),"取消",button)) view.Cancel();
            if(GUI.Button(new Rect(990,585,94,40),"重开",button)) view.Reset();
            GUI.Box(new Rect(14,632,1070,36),"  WASD 移动    Q / E 转向    Enter 确认    Esc 取消    Tab 记录    R 重开",style);
        }
        void OnDestroy()
        {
            foreach(var mat in palette.Values) Destroy(mat);
            if(font) Destroy(font);
        }
    }
}
