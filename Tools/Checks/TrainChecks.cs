using System;
using System.Linq;
using System.IO;
using ProjectException;

static class TrainChecks
{
    static string Text()
    {
        return File.ReadAllText(Path.Combine(Environment.GetEnvironmentVariable("EXCEPTION_VOICES"),"..","NanHuiV1.txt"));
    }
    static GameSession Arrive()
    {
        var s=GameSession.LastTrain(Text());
        if(!s.Submit(1,s.Revision,SessionAction.TravelToDistrict)) throw new Exception("travel");
        s.Advance(3);
        return s;
    }
    static void Do(GameSession s,TrainMove m)
    {
        if(!s.Submit(100+s.Minute,s.Revision,SessionAction.Field,m.ToString())) throw new Exception("failed "+m+" at "+s.Minute);
        s.Advance(s.Minute+1);
    }
    static void Show(GameSession s)
    {
        Console.WriteLine(String.Join("\n",s.Train.News));
        Console.WriteLine("街区至渡口 · "+String.Join(" / ",s.Train.Roads.Select(r=>r.Name+(r.Open?" "+r.Minutes+" 分钟":" 关闭"))));
    }
    internal static void Play()
    {
        Console.WriteLine("江湾站 · 末班车 | 目标：让工程线开通，或者改写这座车站的去向。");
        Console.WriteLine("输入 1 前往车站，输入 0 在场外看结果。");
        string start=Console.ReadLine();
        if(start=="0") { var idle=GameSession.LastTrain(Text()); idle.Advance(TrainField.End); Show(idle);return; }
        if(start!="1") return;
        var s=Arrive();
        string bookmark=null;
        Console.WriteLine("每站台只认首份登记，每人一份。大厅每人广播一次，站台磁带可回放一次并占频两分钟。");
        Console.WriteLine("18 分钟时采用最后广播。未登记的站台会失席。定局后比较绕行时间，失败不致命。");
        int seen=0;
        while(s.Minute<TrainField.End)
        {
            var f=s.Train;
            foreach(var line in f.News.Skip(seen)) Console.WriteLine(line);
            seen=f.News.Count();
            Console.WriteLine("第 "+s.Minute+" 分钟 | "+new[]{"站外","广播厅","东站台","西站台"}[(int)f.Position]+" | 广播 "+f.Platform+" | 东 "+f.EastClaim+" | 西 "+f.WestClaim);
            Console.WriteLine(f.Evidence);
            var moves=s.TrainOptions().ToArray();
            for(int i=0;i<moves.Length;i++) Console.Write("  "+(i+1)+" "+TrainField.Label(moves[i]));
            Console.WriteLine("\n0 等一分钟   F 快进至发车   S 暂存   L 读档   Q 退出");
            var input=Console.ReadLine();
            if(input==null || input=="q" || input=="Q") return;
            int index;
            switch(input.ToUpperInvariant())
            {
                case "F":s.Advance(TrainField.End); break;
                case "S":bookmark=s.Save();break;
                case "L":if(bookmark!=null) { s=GameSession.Load(bookmark); seen=0; } break;
                case "0":s.Advance(s.Minute+1);break;
                default:if(int.TryParse(input,out index) && index>0 && index<=moves.Length) Do(s,moves[index-1]); break;
            }
        }
        Show(s);
        foreach(var r in s.Train.Roads.Where(x=>x.Open)) Console.WriteLine(r.Key+"  "+r.Name);
        Console.WriteLine("输入路线代号实走至渡口，或回车结束。");
        var road=Console.ReadLine();
        if(!String.IsNullOrEmpty(road))
        {
            if(!s.Submit(900,s.Revision,SessionAction.TravelToFerry,road)) Console.WriteLine("这条路目前不通。");
            else
            {
                while(s.Moving) s.Advance(s.Minute+1);
                Console.WriteLine("第 "+s.Minute+" 分钟 · 已到渡口。");
            }
        }
    }
    // Construction only: make every private obligation more pressing than any field plan.
    static string Quiet()
    {
        return String.Join("\n",Text().Split('\n').Select(row=>{
            if(row.StartsWith("#") || row.Trim()=="") return row;
            var f=row.TrimEnd().Split('|');
            f[6]="50,50,50"; f[7]="0,0,0,0,0,0"; f[20]="0";
            f[13]="100,"+f[13].Substring(f[13].IndexOf(',')+1); f[17]="100,1";
            return String.Join("|",f);
        }));
    }
    static bool Rejected(GameSession s,SessionAction action,string move)
    {
        var before=s.Save();
        return !s.Submit(500,s.Revision,action,move) && s.Save()==before;
    }
    internal static void Run(Action<string,bool> check,bool report)
    {
        var talk=Arrive();
        var original=talk.Save();
        check("public movements never mutate the world",talk.Train.Passengers(3).Any(v=>v.Next==TrainMove.Ticket) &&
            original==talk.Save());
        check("cannot invent a helper",Rejected(talk,SessionAction.Field,"askE:stranger"));
        foreach(var m in new[]{TrainMove.Ticket,TrainMove.Enter,TrainMove.Read,TrainMove.Tape,TrainMove.East,TrainMove.SignTunnel,TrainMove.Hall})
            Do(talk,m);
        talk.Advance(12);
        var actors=talk.Train.Passengers(12).ToArray();
        var away=actors.First(v=>v.Room!=TrainRoom.Hall);
        check("no remote persuasion",Rejected(talk,SessionAction.Field,"askE:"+away.Key));
        var opposed=actors.First(v=>v.Room==TrainRoom.Hall && talk.Train.RequestStatus(v.Key,false,12)!="");
        check("opposed passenger refuses",Rejected(talk,SessionAction.Field,"askE:"+opposed.Key));
        var partner=actors.First(v=>talk.Train.RequestStatus(v.Key,false,12)=="");
        var gift=GameSession.Load(talk.Save());
        check("no remote handoff",Rejected(gift,SessionAction.Field,"give:"+away.Key));
        check("tape passes exactly once",gift.Submit(712,gift.Revision,SessionAction.Field,"give:"+partner.Key) &&
            !gift.Train.HasTape && !gift.Train.TapeAvailable && gift.Train.Passengers(12).Single(v=>v.Key==partner.Key).Tape);
        gift.Advance(13);
        check("no duplication after gift",Rejected(gift,SessionAction.Field,"give:"+partner.Key));
        var giftRead=GameSession.Load(gift.Save());
        giftRead.Advance(18); gift.Advance(18);
        check("handoff deterministic",giftRead.Save()==gift.Save());
        var second=GameSession.Load(talk.Save());
        var later=actors.Last(v=>talk.Train.RequestStatus(v.Key,false,12)=="");
        check("multiple valid partners",later!=partner && second.Submit(715,second.Revision,SessionAction.Field,"askE:"+later.Key));
        second.Advance(16);
        var lateBorrower=second.Train.InterestedBorrower(16);
        check("other supporter accepts tape",lateBorrower!=null && second.Submit(716,second.Revision,SessionAction.Field,"give:"+lateBorrower));
        second.Advance(17);
        check("no waste after ally acted",second.Train.Platform=="东" &&
            second.Train.Passengers(17).Single(v=>v.Key==lateBorrower).Tape && second.Train.LastBroadcast==17 &&
            second.Train.News.Count(line=>line.StartsWith("17′ ") && line.Contains("广播东站台"))==1);
        var read=GameSession.Load(talk.Save());
        foreach(var a in new[]{talk,read})
        {
            check("support consumes own channel",a.Submit(711,a.Revision,SessionAction.Field,"askE:"+partner.Key) &&
                a.Train.Platform=="东" && a.Train.LastBroadcast==12 && a.Train.News.Last().Contains(partner.Name));
            check("no same minute second request",Rejected(a,SessionAction.Field,"askW:"+partner.Key));
            a.Advance(16);
            var borrower=a.Train.InterestedBorrower(a.Minute);
            check("broadcast loss motivates a borrower",borrower!=null && a.Train.CanGiveTape(borrower));
            var forecast=GameSession.Load(a.Save());
            var holder=forecast.Train.Passengers(16).Single(v=>v.Key==borrower);
            check("handoff enables timely movement",forecast.Submit(714,forecast.Revision,SessionAction.Field,"give:"+borrower) &&
                forecast.Train.Passengers(16).Any(v=>v.Key==borrower && v.Room==TrainRoom.East && v.Tape));
            var resumed=GameSession.Load(forecast.Save());
            forecast.Advance(18);resumed.Advance(18);
            check("borrower uses tape before deadline",forecast.Train.TunnelOpen && resumed.Save()==forecast.Save() &&
                forecast.Train.News.Any(line=>line.Contains(holder.Name+" · 回放东站广播")));
            check("cannot use one helper twice",Rejected(a,SessionAction.Field,"askE:"+partner.Key));
            a.Advance(18);
            check("no persuasion past deadline",Rejected(a,SessionAction.Field,"askE:"+partner.Key));
        }
        check("cooperation survives reload",talk.Save()==read.Save() && GameSession.Load(talk.Save()).Save()==read.Save());
        var idle=GameSession.LastTrain(Text());
        idle.Advance(18);
        if(report) Show(idle);
        check("offscreen holder and seal",idle.Train.Outcome==TrainOutcome.Seal && idle.Train.Holder!=null &&
            idle.Train.Holder!="player" && idle.CrossingMinutes==5);
        var quiet=GameSession.LastTrain(Quiet());
        quiet.Advance(18);
        check("no winner makes detour",quiet.Train.Holder==null && quiet.Train.Outcome==TrainOutcome.Lost && quiet.CrossingMinutes==7);
        check("load no winner",GameSession.Load(quiet.Save()).Save()==quiet.Save());
        var gate=Arrive();
        check("no ticket no entry",Rejected(gate,SessionAction.Field,"Enter"));
        check("numeric or invalid commands",Rejected(gate,SessionAction.Field,"1") && Rejected(gate,SessionAction.Field,"Unknown"));
        int rev=gate.Revision;
        check("one accepted",gate.Submit(50,rev,SessionAction.Field,"Ticket"));
        check("same tick excluded",Rejected(gate,SessionAction.Field,"Enter"));
        gate.Advance(4);
        var old=gate.Save();
        check("repeated id and stale version",!gate.Submit(50,gate.Revision,SessionAction.Field,"Enter") &&
            !gate.Submit(51,rev,SessionAction.Field,"Enter") && old==gate.Save());
        Do(gate,TrainMove.Enter);
        check("no simultaneous distance action",Rejected(gate,SessionAction.Assist,"lu") && Rejected(gate,SessionAction.TravelToFerry,""));
        Do(gate,TrainMove.East);
        check("no history no signature",Rejected(gate,SessionAction.Field,"SignTunnel"));
        Do(gate,TrainMove.Hall); Do(gate,TrainMove.Read); Do(gate,TrainMove.Leave);
        check("retain information but not entry",gate.Train.HasClue && gate.Train.PlayerWithdrew &&
            Rejected(gate,SessionAction.Field,"Enter"));
        var evacuation=GameSession.LastTrain(Quiet());
        evacuation.Submit(1,0,SessionAction.TravelToDistrict);
        evacuation.Advance(3);
        foreach(var m in new[]{TrainMove.Ticket,TrainMove.Enter,TrainMove.Read,TrainMove.CallWest,TrainMove.West,TrainMove.SignEvacuation}) Do(evacuation,m);
        evacuation.Advance(18);
        check("west evacuation",evacuation.Train.Outcome==TrainOutcome.Evacuation && evacuation.CrossingMinutes==2);
        var byMinute=GameSession.LastTrain(Text());
        for(int i=1;i<=18;i++) byMinute.Advance(i);
        check("fast forward equivalent",idle.Save()==byMinute.Save());
        var s=Arrive();
        foreach(var m in new[]{TrainMove.Ticket,TrainMove.Enter,TrainMove.Read,TrainMove.Tape,TrainMove.East,TrainMove.SignTunnel}) Do(s,m);
        check("no double stamp",Rejected(s,SessionAction.Field,"SignSeal"));
        s.Advance(15);
        check("broadcast contention",s.Train.LastBroadcast==15 && Rejected(s,SessionAction.Field,"ReplayEast"));
        s.Advance(16);
        var without=GameSession.Load(s.Save());
        without.Advance(18);
        if(report) Show(without);
        var ignored=GameSession.LastTrain(Quiet());
        ignored.Submit(1,0,SessionAction.TravelToDistrict);
        ignored.Advance(3);
        foreach(var m in new[]{TrainMove.Ticket,TrainMove.Enter,TrainMove.Read,TrainMove.Tape,TrainMove.West,TrainMove.SignEvacuation}) Do(ignored,m);
        var replay=GameSession.Load(ignored.Save());
        ignored.Advance(18); Do(replay,TrainMove.ReplayWest);replay.Advance(18);
        check("stamp alone insufficient",ignored.Train.Holder==null && replay.Train.Outcome==TrainOutcome.Evacuation);
        check("other participant can support the same line",without.Train.TunnelOpen && without.Train.Holder=="player");
        if(s.Train.Platform=="西") Do(s,TrainMove.ReplayEast);
        check("one tape one use",s.Train.TapeSpent && Rejected(s,SessionAction.Field,"ReplayWest"));
        var restore=GameSession.Load(s.Save());
        s.Advance(18); restore.Advance(18);
        if(report) Show(s);
        check("resume in broadcast",restore.Save()==s.Save());
        check("deadline and no double payment",Rejected(s,SessionAction.Field,"ReplayWest") &&
            Rejected(s,SessionAction.Field,"SignTunnel"));
        check("effect reaches NPC projects",s.DecisionAudit().Any(x=>x.Contains("收到车站消息") && x.Contains("沿渡轮线采集声音")) &&
            !idle.DecisionAudit().Any(x=>x.Contains("收到车站消息") && x.Contains("沿渡轮线采集声音")));
        check("no duplicate broadcast minute",s.Train.News.Where(l=>l.Contains("′") && l.Contains("广播"))
            .GroupBy(l=>l.Split('′')[0]).All(g=>g.Count()==1));
        check("route",s.Train.TunnelOpen && s.Train.Holder=="player");
        check("field save",GameSession.Load(s.Save()).Save()==s.Save());
        foreach(var station in new[]{idle,s,evacuation,quiet})
        {
            foreach(var road in station.Train.Roads)
            {
                var copy=GameSession.Load(station.Save());
                var command=copy.AtFerry ? SessionAction.TravelToDistrict : SessionAction.TravelToFerry;
                if(!road.Open)
                {
                    check("shut "+station.Train.Outcome+" "+road.Key,Rejected(copy,command,road.Key));
                    continue;
                }
                bool accepted=copy.Submit(800,copy.Revision,command,road.Key);
                copy.Advance(18+road.Minutes-1);
                bool stillMoving=copy.Moving;
                copy.Advance(18+road.Minutes);
                check("traverse "+station.Train.Outcome+" "+road.Key,accepted && stillMoving && !copy.Moving &&
                    copy.AtFerry==(command==SessionAction.TravelToFerry));
            }
        }
        check("no transit grant to tower",Rejected(s,SessionAction.TravelToFerry,"tower"));
        var late=GameSession.LastTrain(Text());
        late.Advance(17);
        check("board before route change",late.Submit(11,late.Revision,SessionAction.TravelToDistrict,"river"));
        late.Advance(20);
        check("en route price locked",!late.Moving && !late.Train.Roads.Single(x=>x.Key=="river").Open);
        check("route affects actual travel",s.Submit(444,s.Revision,SessionAction.TravelToFerry) && s.Moving);
        s.Advance(19);
        check("arrival after one minute",s.AtFerry);
        s.Advance(GameSession.End);
        var next=s.NextRound();
        check("old world isolated",new GameSession().Train==null && !new GameSession().TrainOptions().Any());
        check("reset",next.Train.Outcome==TrainOutcome.Pending && next.Train.Holder==null &&
            !next.Train.HasTicket && !next.Train.HasClue && !next.Train.HasTape && next.CrossingMinutes==3);
        var random=new Random(7123);
        int moves=0;
        for(int r=0;r<12;r++)
        {
            var variant=next;
            variant.Submit(1,0,SessionAction.TravelToDistrict);
            variant.Advance(3);
            for(int t=3;t<18;t++)
            {
                string checkpoint=variant.Save();
                var loaded=GameSession.Load(checkpoint);
                var list=variant.TrainOptions().ToArray();
                if(list.Length==0 || random.Next(4)==0)
                {
                    loaded.Advance(t+1);variant.Advance(t+1);
                }
                else
                {
                    var m=list[random.Next(list.Length)];
                    Do(variant,m);Do(loaded,m); moves++;
                }
                if(loaded.Save()!=variant.Save()) throw new Exception("field resume mismatch "+r+"/"+t);
            }
            variant.Advance(GameSession.End);
            next=variant.NextRound();
        }
        check("180 field continuations across 12 rounds",moves>30);
    }
}
