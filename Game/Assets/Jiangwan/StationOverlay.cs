using ProjectException;
using System.Linq;
using UnityEngine;
using static Jiangwan.Traveller;

namespace Jiangwan
{
    public sealed partial class Station
    {
        static readonly Color Ink=new Color(.033f,.079f,.11f,.97f), Panel=new Color(.065f,.145f,.18f,.96f),
            Aqua=new Color(.44f,.96f,.86f), Sand=new Color(1,.782f,.431f), White=new Color(.96f,.945f,.87f),
            Dim=new Color(.64f,.76f,.77f), Faint=new Color(.027f,.073f,.092f,.79f);
        float W,H,scale;
        GUIStyle style;
        static void Fill(Rect r,Color c){GUI.color=c;GUI.DrawTexture(r,Texture2D.whiteTexture);GUI.color=Color.white;}
        void Type(Rect r,string text,float size,Color color,bool left=false,bool bold=false)
        {
            style.fontSize=(int)size;style.fontStyle=bold?FontStyle.Bold:FontStyle.Normal;
            style.alignment=left?TextAnchor.MiddleLeft:TextAnchor.MiddleCenter;
            style.normal.textColor=color;
            GUI.Label(r,text,style);
        }
        bool Hit(Rect r)
        {
            if(Event.current.type!=EventType.Repaint || clicked==Time.frameCount) return false;
            var mouse=UnityEngine.InputSystem.Mouse.current;
            if(mouse==null || !mouse.leftButton.wasPressedThisFrame) return false;
            var xy=mouse.position.ReadValue();
            if(!r.Contains(new Vector2(xy.x,Screen.height-xy.y)/scale)) return false;
            clicked=Time.frameCount;
            return true;
        }
        int clicked=-1;
        bool Button(Rect r,string title,bool active=true,bool major=false,int size=16)
        {
            bool hover=active&&r.Contains(Event.current.mousePosition);
            Fill(r,!active?Panel:hover?White:major?Sand:Ink);
            if(active&&!major) Fill(new Rect(r.x,r.yMax-2,r.width,2),Aqua);
            Type(r,title,size,active?(hover||major?Ink:White):Dim,false,major);
            return active && Hit(r);
        }
        Vector2 ScreenAt(Vector2 p,float h)
        {
            var v=lens.WorldToScreenPoint(At(p,h));
            return new Vector2(v.x/scale,H-v.y/scale);
        }
        Rect Center(Vector2 p,float w,float h)=>new Rect(p.x-w/2,p.y-h/2,w,h);
        void OnGUI()
        {
            if(session==null || Event.current.type!=EventType.Repaint) return;
            if(style==null) style=new GUIStyle{font=font,clipping=TextClipping.Clip};
            scale=Mathf.Min(Screen.width/1280f,Screen.height/720f);
            W=Screen.width/scale;H=Screen.height/scale;
            var old=GUI.matrix;
            GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));

            Weather();
            foreach(int s in new[]{-1,0,1})
            {
                Vector2 p=ScreenAt(new Vector2(s*7.85f,3.18f),3.64f);
                Type(Center(p,189,32),s==0?"江   湾   站":s<0?"01    西  ·  撤 离":"东  ·  工 程    02",s==0?23:18,
                    s==0?White:s<0?Sand:Aqua,false,true);
            }
            if(intro && !instructions)
            {
                Fill(new Rect(0,0,W,61),Faint);
                Type(new Rect(35,0,W-70,61),"未 至 之 日      /      南 洄 市     +     七 月 二 十 三 日                                      J I A N G W A N    ·    2 3 : 4 5",16,White,true);
                float top=H-238;
                Fill(new Rect(0,top,W,238),Ink); Fill(new Rect(49,top,92,4),Sand);
                Type(new Rect(49,top+23,365,75),"末 班 车",52,White,true,true);
                Type(new Rect(51,top+100,350,30),"T H E   L A S T   T R A I N",16,Sand,true);
                Type(new Rect(412,top+28,810,36),"还有十五分钟。两份行车记录，只有一份会成真。",22,White,true,true);
                Type(new Rect(412,top+75,820,30),"去东台开通隧道，或帮西台撤离人群。两边也都能选择封站。",17,Dim,true);
                Type(new Rect(412,top+106,840,30),"每台只认第一份登记，午夜只认最后一次广播。你不动手，他们也会。",17,Dim,true);
                if(Button(new Rect(49,top+158,290,49),"前往江湾站    Enter",true,true,19))intro=false;
                if(Button(new Rect(411,top+158,192,49),"操作说明    H")) instructions=true;
                Type(new Rect(644,top+158,600,49),"点击地点走近，再点动作  ·  16 秒或一次行动推进 1 分钟",16,Dim,true);
            }
            else if(!instructions && !paused && arrival==null)
            {
                Markers();
                Header();
                Footer();
            }
            if(paused||instructions||arrival!=null) Modal();
            GUI.matrix=old;
        }
        void Weather()
        {
            if(Event.current.type!=EventType.Repaint) return;
            float t=Time.unscaledTime;
            for(int i=0;i<180;i++)
            {
                float y=Mathf.Repeat(i*103.2f+t*(370+i%8*52),H);
                float x=Mathf.Repeat(i*77.147f-y*.09f,W);
                Fill(new Rect(x,y,1,5+i%14),new Color(.72f,.89f,.92f,.12f));
            }
        }
        void Header()
        {
            Fill(new Rect(0,0,W,78),Ink);
            Type(new Rect(28,7,173,36),"末 班 车",23,White,true,true);
            Type(new Rect(29,41,200,27),"江湾站    /    07.23",14,Dim,true);
            for(int i=0;i<2;i++)
            {
                float x=W/2+(i==0?-364:110);
                bool hit=field.Platform==(i==0?"西":"东");
                Type(new Rect(x,9,253,26),(i==0?"01   西站台":"02   东站台")+(hit?"    ◀  广播":""),15,hit?Sand:Dim,true);
                Type(new Rect(x,34,255,36),i==0?field.WestClaim:field.EastClaim,19,White,true,true);
            }
            int secs=finished?0:Mathf.CeilToInt((18-session.Minute-clock/Interval)*60);
            Type(new Rect(W/2-98,4,196,44),finished?"已 发 车":$"{secs/60:00} : {secs%60:00}",29,secs<=180?Sand:White,false,true);
            Type(new Rect(W/2-100,43,200,24),finished?"00:00":session.Minute<field.ChannelFreeAt?"频 道 占 用":"距 离 发 车",14,Dim);
            Fill(new Rect(0,76,W*(secs/900f),2),Sand);
            if(Button(new Rect(W-236,17,102,41),"说明  H")) instructions=true;
            if(Button(new Rect(W-124,17,100,41),"暂停  Esc")) paused=true;
        }
        void Markers()
        {
            var placed=new System.Collections.Generic.List<Rect>();
            foreach(var site in sites.Where(Visible))
            {
                float h=site.commands.Length==0?.43f:(site.at.y==1.36f||site.at.y== -3.6f?2.15f:1.22f);
                placed.Add(Center(ScreenAt(site.at,h),106,36));
            }
            foreach(var actor in cast.Values)
            {
                var p=ScreenAt(actor.pos,2.01f);
                if(p.x<0 || p.x>W)continue;
                bool contact=actor.room==field.Position && !finished && Zone(actor.pos)==actor.room && field.Answer(actor.key)!="";
                if(!contact || intro || (chat!=null && chat!=actor.key)) continue;
                var rect=Center(p,74,23);
                for(int n=0;n<8 && placed.Any(a=>a.Overlaps(rect));n++) rect.y-=25;
                placed.Add(rect);
                bool help=field.RequestStatus(actor.key,true,session.Minute)=="" || field.RequestStatus(actor.key,false,session.Minute)=="";
                Fill(rect,Faint); Type(rect,actor.name+(help?" !":""),13,help?Sand:White);
                if(Hit(rect)) Talk(actor);
            }
            if(chat!=null && Near(cast[chat])) return;
            var hp=ScreenAt(hero.pos,2.02f);
            Type(Center(hp,48,26),"▼",19,Sand);
            foreach(var p in sites.Where(Visible))
            {
                bool door=p.commands.Length>0 && (p.commands[0]==TrainMove.Enter||p.commands[0]==TrainMove.Leave||
                    p.commands[0]==TrainMove.East||p.commands[0]==TrainMove.West||p.commands[0]==TrainMove.Hall);
                var point=ScreenAt(p.at,finished?.43f:door?1.22f:2.15f);
                var road=finished?field.Roads.First(r=>r.Key==p.road):null;
                bool open=finished?road.Open:Choices(p).Length>0;
                string text=finished?road.Name+(open?"  "+road.Minutes+"′":"  封闭"):p.title;
                if(!finished && !open && (p.commands[0]==TrainMove.Read||p.commands[0]==TrainMove.Ticket||p.commands[0]==TrainMove.Tape))
                    continue;
                var rect=Center(point,finished?150:100,33);
                if(Button(rect,text,!Crossing && (!finished||open),open && (pending==p||Reach(p)),15)) Select(p);
            }
        }
        void Footer()
        {
            float y=H-126;
            Fill(new Rect(0,y,W,126),Ink);
            var site=Reach(pending)?pending:Closest();
            string goal=finished?field.News.Last():field.PlayerWithdrew?"已离场   /   按 F 快进至末班车":
                !field.HasTicket?"在站外领取临时票":!field.Inside?"持票前往验票闸":!field.HasClue?"去大厅查看行车簿":
                field.Position==TrainRoom.Hall?"选择站台登记，或留在大厅控制广播":"登记线路，留意广播指向";
            string detail=finished?"点击开放路线，走近后确认出发":field.News.Last();
            if(!finished && field.HasClue && !field.PlayerWithdrew)
            {
                bool signed=field.EastClaim.StartsWith("你") || field.WestClaim.StartsWith("你");
                if(signed) goal=(field.Platform=="东"?field.EastClaim:field.WestClaim).StartsWith("你")?
                    "你的登记正在广播   /   留意他人改播":"广播已转向   /   尝试回放、请求改播或返回大厅";
            }
            if(!finished && chat!=null && Near(cast[chat]))
            {
                goal=cast[chat].name+"    /    "+Line(chat);
                detail=field.Answer(chat)+(chat==proposal?"  磁带能借给我吗？":"");
                bool give=field.CanGiveTape(chat);
                int choice=focus%(give?3:2);
                for(int i=0;i<2;i++)
                {
                    var why=field.RequestStatus(chat,i==1,session.Minute);
                    if(Button(new Rect(W-640+i*196,y+17,189,43),(i==0?"东  ":"西  ")+(why==""?"请求改播":why),why=="",i==choice,14))
                    {Ask(chat,i==1);break;}
                }
                if(give && chat!=null && Button(new Rect(W-248,y+17,130,43),"交出磁带",true,choice==2))Give(chat);
                if(Button(new Rect(W-111,y+17,86,43),"结束"))chat=null;
            }
            else if(site!=null && !Crossing)
            {
                if(finished)
                {
                    var road=field.Roads.First(r=>r.Key==site.road);
                    if(Button(new Rect(W-320,y+17,290,44),"E    经"+road.Name+"前往渡口",road.Open,true)) Travel(site);
                }
                else
                {
                    var choices=Choices(site);
                    if(choices.Length==0 && (toast==null || elapsed>=toastUntil)) detail=Explain(site);
                    for(int i=0;i<choices.Length;i++)
                    {
                        float width=choices.Length==1?265:185;
                        if(Button(new Rect(W-20-(width+8)*(choices.Length-i),y+17,width,44),
                            (focus%choices.Length==i?"E   ":"")+TrainField.Label(choices[i]),true,i==focus%choices.Length,15))
                            Execute(site,choices[i]);
                    }
                }
            }
            if(chat==null && !finished && field.HasTape && !field.TapeSpent && proposal!=null)
            {
                var volunteer=cast[proposal];
                if(Button(new Rect(W-372,90,346,38),volunteer.name+"  想借你的磁带   /   交谈",true,false,15)) Talk(volunteer);
            }
            if(!finished && toast!=null&&elapsed<toastUntil && chat==null && toast!=detail && !detail.StartsWith("残页"))
            {
                Fill(new Rect(W/2-446,y-42,892,36),Faint);
                Type(new Rect(W/2-440,y-42,880,36),toast,15,Sand);
            }
            Type(new Rect(26,y+8,W-655,34),goal,chat!=null?16:18,White,true,true);
            Type(new Rect(26,y+40,W-470,29),detail,15,Aqua,true);
            Fill(new Rect(26,y+78,W-52,1),Panel);
            Type(new Rect(26,y+83,W-480,36),"WASD  移动     E  操作     Tab  切换     Q  交谈     空格  等待一分钟     M  "+(muted?"恢复声音":"静音"),14,Dim,true);
            Type(new Rect(W-468,y+83,442,36),(field.HasTicket?"已取票":"无票")+"    /    "+(field.HasClue?"已读行车簿":"未读行车簿")+"    /    "+(field.HasTape?(field.TapeSpent?"磁带已用":"持有磁带"):"无磁带"),14,Sand);
        }
        void Modal()
        {
            Fill(new Rect(0,0,W,H),Faint);
            float x=W/2-360,y=H/2-207;
            Fill(new Rect(x,y,720,414),Ink); Fill(new Rect(x,y,720,3),Sand);
            Type(new Rect(x+34,y+22,650,54),instructions?"站务须知":arrival!=null?"渡口  /  抵达":"暂停",26,White,true,true);
            var lines=instructions?new[]{
                "点击地点走近，再点击下方动作。也可以用 WASD 移动，E 操作。",
                "先取票、验票、查行车簿。两台各收第一份登记，每人限一份。",
                "大厅可改播一次。带走唯一的磁带可在任一站台回放，占频两分钟。",
                "点击同区姓名或靠近按 Q 交谈。对方愿意时能替你改播。",
                "每 16 秒或每次有效操作推进一分钟。出站不能重入。午夜按广播定局。"
            }:arrival!=null?new[]{field.News.Last(),arrival,"当轮车站的结果已经写入街区。"}:new[]{field.Evidence,
                field.EastClaim+"   /   "+field.WestClaim,"重新开始会放弃本次推演。"};
            for(int i=0;i<lines.Length;i++)Type(new Rect(x+34,y+87+i*44,655,39),lines[i],16,White,true);
            if(instructions)
            {
                if(Button(new Rect(x+34,y+329,654,50),"返回     H",true,true))instructions=false;
            }
            else
            {
                if(Button(new Rect(x+34,y+329,209,50),arrival==null?"继续":"再来一局",true,true))
                { if(arrival!=null)StartSession();else paused=false; }
                if(Button(new Rect(x+255,y+329,205,50),arrival==null?"重新开始":"操作说明"))
                { if(arrival!=null)instructions=true;else StartSession(); }
                if(Button(new Rect(x+472,y+329,215,50),"退出游戏")) Application.Quit();
            }
        }
    }
}
