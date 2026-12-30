using System;
using System.Linq;
using System.Collections.Generic;
using ProjectException;

static class ErrandTests
{
    static FerryActions Play(FerryActions scene,Action<FerryActions> act=null)
    {
        if(act!=null) act(scene);
        scene.Advance(30);
        return scene;
    }
    static void Help(FerryActions s)
    {
        s.Advance(8); s.Volunteer();
    }
    static void Alert(FerryActions s)
    {
        s.Advance(2); s.Inspect(); s.Advance(3); s.Relay();
    }
    static IEnumerable<KeyValuePair<string,FerryActions>> Runs()
    {
        yield return Pair("01 无人干预",Play(new FerryActions()));
        yield return Pair("02 无人干预 · 一号未离队",Play(new FerryActions(false)));
        yield return Pair("03 无人干预 · 近站没有私约",Play(new FerryActions(reliefCost:0)));
        yield return Pair("04 无人干预 · 消息延迟",Play(new FerryActions(delivery:14)));
        yield return Pair("05 同样延迟 · 玩家转交证据",Play(new FerryActions(delivery:14),Alert));
        yield return Pair("06 无人干预 · 第15分钟封路",Play(new FerryActions(),s=>{s.Advance(15);s.CloseNearRoad();}));
        yield return Pair("07 同样封路 · 玩家替班",Play(new FerryActions(),s=>{Help(s);s.Advance(15);s.CloseNearRoad();}));
        yield return Pair("08 玩家替班后反悔",Play(new FerryActions(),s=>{Help(s);s.Advance(10);s.Withdraw();}));
        yield return Pair("09 玩家只召回",Play(new FerryActions(),s=>{s.Advance(10);s.Recall();}));
        yield return Pair("10 玩家召回并让席",Play(new FerryActions(),s=>{s.Advance(10);s.Recall();s.Advance(11);s.GiveSeat();}));
        yield return Pair("11 玩家提前召回",Play(new FerryActions(),s=>{s.Advance(3);s.Recall();}));
        yield return Pair("12 玩家报错 · 一号在场",Play(new FerryActions(false),s=>{s.Advance(3);s.TellClerk(true);}));
        yield return Pair("13 玩家发布核票委托但保留消息",Play(new FerryActions(delivery:14),s=>{s.AskForAudit();}));
        yield return Pair("14 同一委托 · 玩家转交核验结果",Play(new FerryActions(delivery:14),s=>{s.AskForAudit();s.Advance(5);s.Relay();}));
        yield return Pair("15 玩家另开核票线占用值班员",Play(new FerryActions(),s=>{s.Advance(7);s.AskForAudit();}));
        yield return Pair("16 司机无人顶班且备选太远",Play(new FerryActions(counterTravel:24,backupTravel:26)));
        yield return Pair("17 同样无人顶班 · 私约提前结束",Play(new FerryActions(counterTravel:24,backupTravel:26,dutyUntil:18)));
    }
    static KeyValuePair<string,FerryActions> Pair(string k,FerryActions v)
    {
        return new KeyValuePair<string,FerryActions>(k,v);
    }
    public static void Report()
    {
        foreach(var run in Runs())
        {
            Console.WriteLine("## "+run.Key);
            foreach(var line in run.Value.Trace) Console.WriteLine(line);
            Console.WriteLine();
        }
    }
    static ErrandBoard Chain(bool reverse,int interest=0)
    {
        var b=new ErrandBoard();
        var people=new[]{
            new ShiftWorker("A","调查",2,20,"值守",90),
            new ShiftWorker("B","值守",2,interest,"转交",95),
            new ShiftWorker("C","转交",1,50),
            new ShiftWorker("D","调查",11,40)};
        foreach(var w in reverse?people.Reverse():people) b.Register(w);
        b.Request("委托人","调查",17,40);
        for(int i=0;i<17;i++) b.Tick();
        return b;
    }
    static bool Sweep()
    {
        for(int lag=1;lag<=9;lag++)
        for(int t=0;t<=30;t++)
        for(int variant=0;variant<3;variant++)
        {
            var s=new FerryActions(delivery:lag);
            s.Advance(t);
            if(variant==0) s.CloseNearRoad();
            if(variant==1) s.Recall();
            if(variant==2) s.AskForAudit();
            for(int i=t;i<=30;i++)
            {
                s.Advance(i);
                if(s.Jobs.Where(j=>j.State==ErrandState.Travelling).GroupBy(j=>j.Worker).Any(g=>g.Count()>1)) return false;
                if(s.Collected && (s.Ride==null || s.Ride.State!=ErrandState.Done || s.Ride.Arrival>=i)) return false;
                if(s.Jobs.Any(j=>j.State==ErrandState.Done && j.Arrival>j.Deadline)) return false;
            }
            if(s.Jobs.Any(j=>j.State==ErrandState.Open || j.State==ErrandState.Travelling)) return false;
            if(s.Support!=s.Collected) return false; // no player seat offered in these cases
        }
        return true;
    }
    public static void Run(Action<string,bool> test)
    {
        test("837 timing, road, recall and inquiry combinations",Sweep());
        var all=Runs().Select(x=>x.Value).ToArray();
        var last=Play(new FerryActions(counterTravel:24,backupTravel:21));
        test("minute 29 arrival can still collect at 30",last.Ride.Arrival==29 && last.Support);
        var refuse=new FerryActions();
        refuse.Advance(8);
        test("declining is not breaking a promise",refuse.Decline() && !refuse.Volunteer());
        refuse.Advance(30);
        test("declining leaves independent plans intact",refuse.Support && refuse.PlayerStanding==55 && refuse.Ride.Arrival==17);
        test("clerk only recalls checks",all[0].AskClerk().Count()==1 && !all[0].AskClerk().Any(x=>x.Contains("接回")));
        test("desk can reconstruct actual recovery",all[0].AskDispatch().Last()=="21 一号实际接回" &&
            !all[3].AskDispatch().Any(x=>x.Contains("接回")));
        test("private audit cannot leak to desk",!all[12].AskDispatch().Any(x=>x.StartsWith("05")));
        var basic=all[0];
        test("autonomous nested job and standby",basic.Jobs.Count()==2 && basic.Ride.Worker=="近站司机" &&
            basic.Ride.Arrival==17 && basic.Trace.Any(s=>s.Contains("远站司机 愿意候补")) && basic.Support);
        test("no departure no request",!all[1].Jobs.Any() && all[1].Outcome.Contains("missing=[7]"));
        test("no obligation no subjob",all[2].Jobs.Count()==1 && all[2].Ride.Arrival==12);
        test("late report cannot invent a recovery",!all[3].Support && !all[3].Collected &&
            all[3].Ride.State==ErrandState.Expired);
        test("same delay earlier player evidence",all[4].Support && all[4].Ride.Arrival==14);
        test("failure activates standby",all[5].Ride.Worker=="远站司机" && all[5].Ride.Arrival==28 && all[5].Collected);
        test("earlier handoff avoids closure",all[6].Ride.Worker=="近站司机" && all[6].Ride.Arrival==15);
        test("withdraw reassigns duty",all[7].Jobs.Last().Worker=="值班员" && all[7].Support);
        test("recall does not create a seat",!all[8].Support && all[8].Outcome.Contains("missing=[7]"));
        test("cancel releases whole chain",all[8].Jobs.All(j=>j.State==ErrandState.Cancelled));
        test("seat has real player cost",all[9].Support && all[9].SeatGiven && !all[9].Collected);
        test("early resolution suppresses request",!all[10].Jobs.Any());
        test("false lead checked rather than trusted",!all[11].Jobs.Any() && all[11].Trace.First(t=>t.Contains("梁核票")).StartsWith("04"));
        test("identical runs replay",Runs().SelectMany(x=>x.Value.Trace).SequenceEqual(all.SelectMany(x=>x.Trace)));
        test("private inquiry only helps when relayed",!all[12].Support && all[13].Support &&
            all[12].Audit.State==ErrandState.Done && all[13].Ride.Arrival==16);
        test("second demand occupies counter",all[14].Audit.Arrival==12 && all[14].Ride.Arrival==20);
        test("no qualified backup",!all[15].Support);
        test("driver remembers only own dealings",all[7].PlayerStanding==20 && all[6].PlayerStanding==71 && basic.PlayerStanding==55);
        var pending=new FerryActions();pending.Advance(14);
        test("reported promise is not arrival",pending.AskDriver().Contains("先别算") && !pending.Collected);
        pending.Advance(17);
        test("arrival is not pickup",pending.AskDriver().Contains("还得等") && !pending.Collected);
        var withdrawn=new FerryActions();withdrawn.AskForAudit();withdrawn.Advance(2);
        test("cancel private inquiry",withdrawn.CancelAudit() && !withdrawn.CancelAudit());
        withdrawn.Advance(5);
        test("withdrawn request no evidence",!withdrawn.Relay());
        var a=new FerryActions();a.Advance(2);
        test("cannot forward absent receipt",!a.Relay() && a.Inspect() && !a.Relay());
        a.Advance(6);test("expired receipt rejected",!a.Relay());
        var c=new FerryActions();c.Advance(6);c.Recall();c.Advance(30);
        test("outdated report after recall",!c.Jobs.Any());
        var z=new FerryActions();Help(z);z.Advance(9);
        test("cannot work in two places",!z.Inspect() && !z.Recall());
        z.Advance(30);
        test("sealed scene immutable",!z.Recall() && !z.Inspect() && !z.GiveSeat() && !z.Volunteer() && !z.Withdraw());
        var b=Chain(false);
        test("willing helper skips subcontract",Chain(false,20).Jobs.Count()==2);
        test("unrelated skills produce a three level chain",b.Jobs.Count()==3 && b.Jobs.All(x=>x.State==ErrandState.Done) && b.Jobs.First().Worker=="A");
        test("registration order invariant",b.History.SequenceEqual(Chain(true).History));
        var board=new ErrandBoard();
        board.Register(new ShiftWorker("one","carry",3,10));
        var later=board.Request("a","carry",6,80);
        var first=board.Request("b","carry",4,50);
        board.Tick();
        test("earlier deadline exclusive reservation",first.Worker=="one" && later.Worker==null);
        for(int i=0;i<5;i++) board.Tick();
        test("only actual arrival counts",first.State==ErrandState.Done && later.State==ErrandState.Expired);
        var repeat=new ErrandBoard();
        repeat.Register(new ShiftWorker("old","test",3,20));
        repeat.Request("client","test",5,40);
        for(int n=0;n<4;n++) repeat.Tick();
        repeat.Register(new ShiftWorker("new","test",2,20));
        var returned=repeat.Request("client","test",10,40); repeat.Tick();
        test("trust justifies slower choice",returned.Worker=="old" && repeat.Trust("stranger","old")==55);
        test("private appointment ends and driver calls back",all[16].Support && all[16].Ride.Arrival==22);
        var clash=new ErrandBoard();
        clash.Register(new ShiftWorker("a","deliver",3,10,null,95,4,8));
        clash.Request("urgent","deliver",4,55);
        var next=clash.Request("next","deliver",11,55);
        for(int i=0;i<7;i++) clash.Tick();
        test("standby cannot ignore later conflict",next.State==ErrandState.Open);
        for(int i=7;i<11;i++) clash.Tick();
        test("last legal departure accepted",next.State==ErrandState.Done && next.Arrival==11);
        var cycle=new ErrandBoard();
        cycle.Register(new ShiftWorker("one","carry",1,0,"help",100));
        cycle.Register(new ShiftWorker("two","help",1,0,"carry",100));
        cycle.Request("other","carry",10,10);
        for(int i=0;i<10;i++) cycle.Tick();
        test("no cyclic subcontract",cycle.Jobs.Count()==2 && cycle.Jobs.All(x=>x.State==ErrandState.Expired));
    }
}
