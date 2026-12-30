using UnityEngine;
using UnityEngine.InputSystem;
using System.Linq;
using ProjectException;
using static Jiangwan.Traveller;

namespace Jiangwan
{
    public sealed partial class Station
    {
        readonly AudioClip[] signals=new AudioClip[3];
        void PrepareCues()
        {
            for(int i=0;i<signals.Length;i++)
            {
                const int rate=24000;
                var data=new float[i==2?48000:i==1?14000:3000];
                for(int k=0;k<data.Length;k++)
                {
                    float t=(float)k/rate;
                    float f=i==2?185:i==1?886:1300;
                    float a=2*Mathf.PI*f*t;
                    data[k]=(.22f*Mathf.Sin(a)+.08f*Mathf.Sin(a*2.031f)+.035f*Mathf.Sin(a*3.76f))*
                        Mathf.Min(1,t*180)*Mathf.Exp(-6*k/(float)data.Length);
                }
                signals[i]=AudioClip.Create("站铃"+i,data.Length,1,rate,false);
                signals[i].SetData(data,0);assets.Add(signals[i]);
            }
        }
        void Cue(int i){if(!muted) fx.PlayOneShot(signals[i]);}
        bool Crossing=>Zone(hero.pos)!=field.Position;
        bool Reach(Place p)=>p!=null && p.room==field.Position && (p.at-hero.pos).sqrMagnitude<=1.31f*1.31f;
        bool Visible(Place p)=>finished?p.road!=null:p.road==null && p.room==field.Position;
        bool Near(Traveller v)=>!Crossing && Zone(v.pos)==v.room && v.room==field.Position && (v.pos-hero.pos).sqrMagnitude<=2.25f && field.Answer(v.key)!="";
        Place Closest()=>sites.Where(p=>Visible(p)&&Reach(p)).OrderBy(p=>(hero.pos-p.at).sqrMagnitude).FirstOrDefault();
        void Select(Place p)
        {
            if(!Visible(p)||Crossing) return;
            chat=null; pending=p; focus=0;
            hero.To(p.at);
        }
        bool Give(string key)
        {
            if(!cast.TryGetValue(key,out var person) || !Near(person) || !Send("give:"+key))return false;
            chat=null;return true;
        }
        bool Ask(string key,bool west)
        {
            if(!cast.TryGetValue(key,out var person)|| !Near(person)) return false;
            if(!Send((west?"askW:":"askE:")+key)) return false;
            chat=null;return true;
        }
        void Talk(Traveller person)
        {
            if(Crossing || person.room!=field.Position || field.Answer(person.key)=="") return;
            pending=null;chat=person.key; focus=0;
        }
        void OnApplicationFocus(bool hasFocus)
        {
            if(!hasFocus && !reviewing && session!=null && !intro && arrival==null) paused=true;
        }
        void Update()
        {
            Frame();
            if(reviewing) return;
            var k=Keyboard.current;
            if(k!=null)
            {
                if(k.escapeKey.wasPressedThisFrame)
                {
                    if(instructions) instructions=false;
                    else if(chat!=null) chat=null;
                    else if(!intro && arrival==null) paused=!paused;
                }
                if(k.hKey.wasPressedThisFrame) instructions=!instructions;
                if(k.mKey.wasPressedThisFrame) Mute();
                if(k.enterKey.wasPressedThisFrame && intro && !instructions){intro=false;Frame();return;}
            }
            if(!running) return;
            Step(Time.deltaTime);
            if(k==null || Crossing) return;
            if(!finished && k.spaceKey.wasPressedThisFrame){Advance(session.Minute+1);return;}
            var input=new Vector2((k.dKey.isPressed?1:0)-(k.aKey.isPressed?1:0),(k.wKey.isPressed?1:0)-(k.sKey.isPressed?1:0));
            if(input.sqrMagnitude>0)
            {
                pending=null;chat=null;focus=0;
                hero.To(Inside(hero.pos+input.normalized*.37f));
            }
            if(k.qKey.wasPressedThisFrame&&!finished)
            {
                var other=cast.Values.Where(Near).OrderBy(a=>(a.pos-hero.pos).sqrMagnitude).FirstOrDefault();
                if(other!=null) Talk(other);
            }
            if(k.tabKey.wasPressedThisFrame) focus++;
            if(k.fKey.wasPressedThisFrame && !finished && field.PlayerWithdrew) {Advance(18);return;}
            if(k.eKey.wasPressedThisFrame && debounce<=0)
            {
                if(chat!=null && Near(cast[chat]))
                {
                    int option=focus%(field.CanGiveTape(chat)?3:2);
                    if(option==2)Give(chat);else Ask(chat,option==1);
                    return;
                }
                var p=Closest();
                if(p==null){Notify("靠近设备或点击站内标记");return;}
                var options=Choices(p);
                if(finished) Travel(p);
                else if(options.Length>0) Execute(p,options[focus%options.Length]);
                else Notify(Explain(p));
            }
        }
        void Mute(){muted=!muted;ambience.mute=fx.mute=muted;}
        void Execute(Place p,TrainMove m)
        {
            if(debounce>0) return;
            if(Use(p,m)){pending=null;focus=0;debounce=.29f;}
        }
        Vector2 Inside(Vector2 p)
        {
            float x0=-10.5f,x1=10.5f,z0=-1.78f,z1=3.6f;
            if(field.Position==TrainRoom.Street){z0=-5.46f;z1=-2.47f;}
            if(field.Position==TrainRoom.Hall){x0=-4.65f;x1=4.65f;}
            if(field.Position==TrainRoom.East)x0=5.35f;
            if(field.Position==TrainRoom.West)x1=-5.35f;
            p.x=Mathf.Clamp(p.x,x0,x1);p.y=Mathf.Clamp(p.y,z0,z1);
            foreach(var s in sites)
            {
                if(s.road!=null || s.room!=field.Position || (s.at.y!=1.36f && s.commands[0]!=TrainMove.Ticket)) continue;
                if(Mathf.Abs(p.x-s.at.x)<1 && Mathf.Abs(p.y-s.at.y-.78f)<.63f)
                    p.y=hero.pos.y>s.at.y+.78f?s.at.y+1.43f:s.at.y+.13f;
            }
            return p;
        }
        void Step(float dt)
        {
            elapsed+=dt;debounce-=dt;
            if(!finished && (clock+=dt)>=Interval) Advance(session.Minute+1);
            if(proposal!=null && !Crossing && chat!=proposal)
            {
                var requester=cast[proposal];
                if((requester.pos-hero.pos).sqrMagnitude>2.25f)
                    requester.To(Inside(hero.pos+new Vector2(hero.pos.x>0?-1.05f:1.05f,-.26f)));
            }
            foreach(var c in cast.Values) c.Walk(dt,2.3f);
            if(chat!=null)
            {
                var v=cast[chat];
                if(v.room!=field.Position || field.Answer(chat)==""){chat=null;Notify("对方已离开");}
                else if(!Near(v))hero.To(Inside(v.pos+new Vector2(.49f,-.42f)));
            }
            hero.Walk(dt,4.55f);
            if(finished)
            {
                float t=elapsed-finishTime;
                train.localPosition=new Vector3(trainStart*Mathf.Pow(1-Mathf.Clamp01(t/3.7f),2),0,6.5f);
            }
            else train.localPosition=new Vector3(-34+Mathf.Clamp01((session.Minute+clock/Interval-14)/4)*24,0,6.5f);
        }
        TrainMove[] Choices(Place p)
        {
            var legal=session.TrainOptions().ToArray();
            return p.commands.Where(legal.Contains).ToArray();
        }
        string Explain(Place site)
        {
            switch(site.commands[0])
            {
                case TrainMove.Ticket:return field.HasTicket?"车票在手，去验票闸":"已离场，不能再入站";
                case TrainMove.Enter:return field.PlayerWithdrew?"不能再次入场":"先去取票机";
                case TrainMove.Tape:return field.HasTape?"磁带已带在身上":"磁带被人拿走了";
                case TrainMove.Read:return field.Evidence;
                case TrainMove.CallEast:return session.Minute<field.ChannelFreeAt?"频道正忙":"已经使用过大厅广播";
                default:
                    if(session.Minute<field.ChannelFreeAt && field.HasTape && !field.TapeSpent)
                        return "频道占用中，等广播结束后可尝试回放";
                    return !field.HasClue?"先回大厅查行车簿":"无法再登记或回放，留意广播";
            }
        }
    }
}
