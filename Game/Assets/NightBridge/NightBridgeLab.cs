using System.Collections.Generic;
using ProjectException;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace NightBridge
{
    // Attach once in an otherwise empty scene with a Main Camera and directional light.
    public sealed class NightBridgeLab : MonoBehaviour
    {
#if ENABLE_INPUT_SYSTEM
        static readonly Key[] Digits={Key.Digit1,Key.Digit2,Key.Digit3,Key.Digit4,Key.Digit5,Key.Digit6,Key.Digit7};
#endif
        readonly BridgeView view=new BridgeView();
        readonly Dictionary<string,Material> palette=new Dictionary<string,Material>();
        Transform observer,guard,crate,shield;
        readonly Transform[] balls=new Transform[2];
        Camera eye;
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
                mat=new Material(shader);
                mat.color=color;
                palette.Add(hex,mat);
            }
            go.GetComponent<Renderer>().sharedMaterial=mat;
            return go.transform;
        }

        Transform Person(string id,string coat)
        {
            var body=new GameObject(id).transform;
            body.SetParent(transform,false);
            Shape("Coat",PrimitiveType.Capsule,new Vector3(0,.83f,0),new Vector3(.65f,.7f,.6f),coat,false,body);
            Shape("Head",PrimitiveType.Sphere,new Vector3(0,1.66f,0),Vector3.one*.49f,"EDB68A",false,body);
            Shape("Cap",PrimitiveType.Cube,new Vector3(0,1.85f,.05f),new Vector3(.53f,.12f,.6f),"152636",false,body);
            return body;
        }
        void Start()
        {
            eye=Camera.main;
            shader=Shader.Find("Universal Render Pipeline/Lit");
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
            guard=Person("Guard","E57F32");
            observer=Person("Observer","129395");
            crate=Shape("Crate",PrimitiveType.Cube,Vector3.zero,Vector3.one,"A37544");
            shield=new GameObject("Reject").transform;
            shield.SetParent(guard,false);
            foreach(int k in new[]{-1,1})
                Shape("Edge",PrimitiveType.Cube,new Vector3(.64f*k,1,0),new Vector3(.06f,2,.06f),"91FFF9",false,shield);
            Shape("Edge",PrimitiveType.Cube,new Vector3(0,2,0),new Vector3(1.34f,.06f,.06f),"91FFF9",false,shield);
            for(int i=0;i<2;i++)
                balls[i]=Shape(i==0?"Red":"Blue",PrimitiveType.Sphere,Vector3.zero,Vector3.one*.36f,i==0?"FF2338":"008CFF");
            Paint();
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
        void Confirm()
        {
            if(view.Index>=0) view.Commit(view.Index==1 ? Inspect() : Clearance.Safe);
        }
        void Update()
        {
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
            if(view.Debug) GUI.Box(new Rect(14,86,900,210),view.Details,style);
            GUI.Box(new Rect(14,540,1070,40),"  "+view.Prompt,style);
            var button=new GUIStyle(GUI.skin.button){font=font,fontSize=16};
            for(int i=0;i<7;i++)
                if(GUI.Button(new Rect(14+i*115,585,110,40),(i+1)+" "+BridgeView.Labels[i],button)) view.Pick(i);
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
