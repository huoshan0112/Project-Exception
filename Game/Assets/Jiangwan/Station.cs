using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using ProjectException;
using static Jiangwan.Traveller;

namespace Jiangwan
{
    public sealed partial class Station : MonoBehaviour
    {
        public Shader rainlight;
        public AudioClip canopy;
        public TextAsset people;
        const float Interval=16;
        readonly List<UnityEngine.Object> assets=new List<UnityEngine.Object>();
        readonly Dictionary<string,Traveller> cast=new Dictionary<string,Traveller>();
        readonly List<Place> sites=new List<Place>();
        GameSession session;
        TrainField field=>session.Train;
        Camera lens;
        Transform train, tape, eastLamp, westLamp;
        readonly List<Transform> gates=new List<Transform>();
        Traveller hero;
        Place pending;
        string chat, toast, arrival, proposal;
        readonly Dictionary<string,string[]> voices=new Dictionary<string,string[]>();
        string Line(string key)
        {
            if(!voices.TryGetValue(key,out var lines)) return field.Answer(key);
            return lines[field.Passengers(session.Minute).Any(v=>v.Key==key && v.Tape)?3:field.LastBroadcast>=0?2:1];
        }
        float clock, toastUntil, elapsed, finishTime, debounce, trainStart;
        bool intro=true, paused, instructions, muted;
        bool finished=>session.Minute>=TrainField.End;
        bool running=>!paused && !intro && !instructions && arrival==null;
        int focus;
        AudioSource ambience,fx;
        Font font;
        sealed class Place
        {
            public string title;
            public Vector2 at;
            public TrainRoom room;
            public TrainMove[] commands;
            public string road;
            public Place(string label,float x,float z,TrainRoom zone,params TrainMove[] actions)
            {title=label;at=new Vector2(x,z);room=zone;commands=actions;}
        }
        void Awake()
        {
            Application.targetFrameRate=60;
            lens=Camera.main;
            lens.orthographic=true; lens.nearClipPlane=.1f; lens.farClipPlane=90;
            lens.backgroundColor=new Color(.064f,.128f,.18f);
            lens.clearFlags=CameraClearFlags.SolidColor;
            lens.transform.rotation=Quaternion.Euler(30,0,0);
            lens.transform.position=Vector3.up*1.23f-lens.transform.forward*34;
            Frame();
            font=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei","SimHei","Noto Sans CJK SC","Arial"},22);
            assets.Add(font);
            ambience=gameObject.AddComponent<AudioSource>();
            ambience.clip=canopy; ambience.loop=true; ambience.volume=.54f; ambience.Play();
            fx=gameObject.AddComponent<AudioSource>();
            PrepareCues();
            var y=new Yard(rainlight,assets);
            y.Town(transform); train=y.Train(transform);
            Layout(y);
            y.Furnish(transform);
            foreach(var line in Resources.Load<TextAsset>("JiangwanLines").text.Split('\n'))
            {
                var cells=line.Trim().Split('|');
                if(cells.Length==4 && !line.StartsWith("#")) voices[cells[0]]=cells;
            }
            session=GameSession.LastTrain(people.text);
            hero=new Traveller(y,transform,"player","你",new Vector2(0,-4.35f),0xe48a2e,0);
            int[] dye={0xbb4643,0x357882,0xa39178,0x5167af,0xc7c6be,0x745778,0x78804d};
            int i=0;
            foreach(var v in field.Passengers(0).OrderBy(p=>p.Key,StringComparer.Ordinal))
            {
                cast[v.Key]=new Traveller(y,transform,v.Key,v.Name,StartPos(i),dye[i%dye.Length],i+1);
                i++;
            }
            StartSession();
            SetupReview();
        }
        void Frame()
        {
            lens.orthographicSize=Mathf.Max(7.15f,12.25f/lens.aspect);
            lens.transform.position=Vector3.up*(intro?-.49f:1.23f)-lens.transform.forward*34;
        }
        static Vector2 StartPos(int i)=>new Vector2((i%2==0?1:-1)*(5+i*.68f),-3.8f+i%3*.58f);
        void StartSession()
        {
            session=GameSession.LastTrain(people.text);
            if(!session.Submit(1,session.Revision,SessionAction.TravelToDistrict)) throw new InvalidOperationException();
            session.Advance(3);
            chat=arrival=toast=null; pending=null; focus=0;
            hero.Warp(new Vector2(0,-4.35f));
            int i=0;
            foreach(var c in cast.Values) c.Warp(StartPos(i++));
            intro=true; paused=instructions=false; elapsed=clock=debounce=0;
            finishTime=-1;
            train.localPosition=new Vector3(-34,0,6.5f);
            foreach(var g in gates) g.gameObject.SetActive(false);
            Refresh();
            Frame();
        }
        void Layout(Yard y)
        {
            sites.Add(new Place("取票机",-3.4f,-3.6f,TrainRoom.Street,TrainMove.Ticket));
            sites.Add(new Place("验票闸",0,-2.66f,TrainRoom.Street,TrainMove.Enter));
            sites.Add(new Place("行车簿",-3.2f,1.36f,TrainRoom.Hall,TrainMove.Read));
            sites.Add(new Place("录音带",0,1.36f,TrainRoom.Hall,TrainMove.Tape));
            sites.Add(new Place("广播台",3.2f,1.36f,TrainRoom.Hall,TrainMove.CallEast,TrainMove.CallWest));
            sites.Add(new Place("出站",0,-1.42f,TrainRoom.Hall,TrainMove.Leave));
            foreach(var s in new[]{-1,1})
            {
                var side=s<0?TrainRoom.West:TrainRoom.East;
                sites.Add(new Place(s<0?"西站台":"东站台",s*4.4f,.54f,TrainRoom.Hall,s<0?TrainMove.West:TrainMove.East));
                sites.Add(new Place("回大厅",s*5.66f,.54f,side,TrainMove.Hall));
                sites.Add(new Place(s<0?"西线登记":"东线登记",s*7.85f,1.36f,side,
                    s<0?TrainMove.SignEvacuation:TrainMove.SignTunnel,TrainMove.SignSeal,TrainMove.ReplayEast,TrainMove.ReplayWest));
                y.Box(s*7.85f,2.91f,3.23f,2.61f,.135f,.13f,Yard.Gold);
                var lamp=y.Finish("指示灯",transform);
                if(s<0) westLamp=lamp;else eastLamp=lamp;
            }
            foreach(var site in sites)
            {
                var m=site.commands[0];
                if(m==TrainMove.Hall||m==TrainMove.East||m==TrainMove.West||m==TrainMove.Leave||m==TrainMove.Enter) continue;
                float x=site.at.x,z=site.at.y+.78f;
                bool machine=m==TrainMove.Ticket;
                int color=machine?Yard.Red:m==TrainMove.CallEast?0x56888b:0x946542;
                y.Box(x,.46f,z,1.48f,.92f,.69f,color);
                y.Box(x,.96f,z,1.57f,.1f,.78f,Yard.Black);
                y.Box(x,.66f,z-.35f,.85f,.09f,.042f,Yard.Gold);
                if(machine||m==TrainMove.CallEast)
                {
                    y.Box(x,1.315f,z,1.35f,.65f,.55f,Yard.Iron);
                    y.Box(x,1.32f,z-.29f,.86f,.4f,.042f,Yard.Jade);
                    y.Box(x,1.31f,z-.327f,.73f,.025f,.02f,Yard.Iron);
                }
                else if(m!=TrainMove.Tape) y.Box(x,1.03f,z,.71f,.06f,.48f,Yard.Paper);
                y.Box(x-.61f,1.22f,z,.04f,.53f,.04f,Yard.Black);
                y.Box(x-.61f,1.48f,z,.31f,.13f,.26f,Yard.Gold);
            }
            y.Finish("站务设备",transform);
            y.Box(0,1.23f,2.12f,.55f,.36f,.12f,0xd84432);
            foreach(int s in new[]{-1,1}) y.Round(s*.12f,1.23f,2.05f,.13f,.13f,.04f,Yard.Paper);
            tape=y.Finish("双面带",transform);
            int i=0;
            foreach(string road in new[]{"tunnel","shuttle","river","dyke","outer"})
            {
                float x=(i++-2)*4.2f;
                sites.Add(new Place(road,x,-4.98f,TrainRoom.Street){road=road});
                for(int j=0;j<8;j++) y.Box(x,.11f+j*.18f,-5.7f,3.75f,.17f,.1f,j%2==1?Yard.Iron:Yard.Black);
                y.Box(x,.81f,-5.78f,3.72f,.09f,.12f,Yard.Red);
                gates.Add(y.Finish(road,transform));
            }
        }
        Place Device(TrainRoom zone,TrainMove m)=>sites.FirstOrDefault(s=>s.room==zone && Array.IndexOf(s.commands,m)>=0);
        void Refresh()
        {
            tape.gameObject.SetActive(field.TapeAvailable);
            eastLamp.gameObject.SetActive(field.Platform=="东");
            westLamp.gameObject.SetActive(field.Platform=="西");
            proposal=null;
            if(field.HasTape && !field.TapeSpent && !finished)
                proposal=field.InterestedBorrower(session.Minute);
            int i=0;
            foreach(var p in field.Passengers(session.Minute))
            {
                var actor=cast[p.Key];actor.room=p.Room;
                Place device=p.Next.HasValue?Device(p.Room,p.Next.Value):null;
                Vector2 anchor=p.Room==TrainRoom.Hall?new Vector2(0,-.13f):
                    p.Room==TrainRoom.Street?StartPos(i):new Vector2(p.Room==TrainRoom.West?-8:8,-.52f);
                Vector2 offset=new Vector2((i%3-1)*.86f,-.25f-.61f*(i/3));
                if(device==null && p.Room==TrainRoom.Hall)
                    offset=new Vector2((i%2==0?1:-1)*(1.38f+i*.37f),-.47f-(i%3)*.41f);
                if(device!=null)
                {
                    anchor=device.at;
                    if(device.commands[0]==TrainMove.Enter) offset=new Vector2((i-3)*1.07f,-.65f-(i%2)*.75f);
                    if(device.commands[0]==TrainMove.Leave) offset=new Vector2((i-3)*.79f,.38f);
                    if(device.commands[0]==TrainMove.Ticket) offset=new Vector2((i-3)*1.12f,-.33f-(i%2)*.79f);
                }
                Vector2 goal=anchor+offset;
                if(p.Room==TrainRoom.Hall) goal=new Vector2(Mathf.Clamp(goal.x,-4.52f,4.52f),Mathf.Max(-1.73f,goal.y));
                if(p.Room==TrainRoom.Street) goal.y=Mathf.Clamp(goal.y,-5.25f,-2.73f);
                if(p.Room==TrainRoom.West||p.Room==TrainRoom.East) goal.y=Mathf.Max(-1.7f,goal.y);
                if(p.Gone) goal=new Vector2(i%2==0?-14:14,-4.3f);
                if(p.Key==proposal && p.Room==field.Position && !Crossing)
                    goal=Inside(hero.pos+new Vector2(hero.pos.x>0?-1.05f:1.05f,-.26f));
                actor.To(goal);i++;
            }
            if(finished && finishTime<0)
            {
                trainStart=train.localPosition.x;finishTime=elapsed;chat=null;pending=null;toast=null;
                hero.To(new Vector2(0,-3.26f));
                foreach(var gate in gates) gate.gameObject.SetActive(!field.Roads.First(r=>r.Key==gate.name).Open);
                Cue(2);
            }
        }
        void Notify(string msg){toast=msg;toastUntil=elapsed+3.9f;}
        void Advance(int until)
        {
            var line=field.News.Last();
            session.Advance(until); clock=0; Refresh();
            if(!finished && field.News.Last()!=line){ Notify(field.News.Last()); Cue(1); }
        }
        bool Send(string command)
        {
            if(!session.Submit(100+session.Minute,session.Revision,SessionAction.Field,command)) return false;
            Cue(0);
            Notify(field.News.Last());
            Advance(session.Minute+1);
            return true;
        }
        bool Use(Place site,TrainMove move)
        {
            if(site==null || site.room!=field.Position || (hero.pos-site.at).magnitude>1.31f ||
                !site.commands.Contains(move) || !Send(move.ToString())) return false;
            if(!finished)
            {
                if(move==TrainMove.Enter) hero.To(new Vector2(0,-.98f));
                if(move==TrainMove.Leave) hero.To(new Vector2(0,-3.57f));
                if(move==TrainMove.Hall) hero.To(new Vector2(Mathf.Sign(hero.pos.x)*4.16f,.56f));
                if(move==TrainMove.East || move==TrainMove.West) hero.To(new Vector2(move==TrainMove.East?5.98f:-5.98f,.56f));
                if(move==TrainMove.Read) Notify("已找到检修章   /   东线通隧道，西线接应滞留者");
            }
            return true;
        }
        bool Travel(Place site)
        {
            if(!finished || arrival!=null || site==null || site.road==null || (hero.pos-site.at).magnitude>1.31f) return false;
            var route=field.Roads.First(r=>r.Key==site.road);
            if(!session.Submit(900,session.Revision,SessionAction.TravelToFerry,site.road)) return false;
            session.Advance(session.Minute+route.Minutes);
            arrival=route.Name+"   /   "+route.Minutes+" 分钟     已抵达渡口";
            Cue(1);return true;
        }
        void OnDestroy(){foreach(var item in assets) if(item) Destroy(item);}
    }
}
