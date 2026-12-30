using System;
using System.Linq;
using ProjectException;

static class CampaignTests
{
    static readonly string[] modes={"旁观","查证","候补","末班","排班","留席","旧事","坦白","放下","留席三次"};
    static readonly string[] labels={"无人干预","每日最多给一人看期限凭据","帮路遥核清候补席","帮罗建国开通折返车",
        "帮纪衡落实窗口排班","帮路遥预留车位","无人 · 关闭梁素琴旧事反应","无人 · 路遥坦诚度调到满值","无人 · 纪衡目标驱力调至10","只在前三个窗口帮路遥预留车位"};
    static CivicWeek.Campaign Play(string mode)
    {
        var s=new CivicWeek.Campaign(mode=="旧事"?"liang":null,mode=="坦白"?"lu":null,
            mode=="放下"?"ji":null).Begin();
        while(s.Day<7)
        {
            if(mode=="查证")
            {
                foreach(var n in s.Notices())
                    if(n.Claim!=n.Registered && s.ShowRegister(n.Sender,n.Recipient,n.Sent)) break;
            }
            if(mode=="末班") s.Assist("luo",true);
            if(mode=="排班") s.Assist("ji",true);
            if(mode=="留席" || (mode=="留席三次" && s.Day<3)) s.Assist("lu",true);
            if(mode=="候补") s.Assist("lu");
            s.NextDay();
        }
        return s;
    }
    public static void Report()
    {
        for(int i=0;i<modes.Length;i++)
        {
            var s=Play(modes[i]);
            Console.WriteLine("## "+(i+1).ToString("00")+" "+labels[i]);
            foreach(string line in s.Trace) Console.WriteLine(line);
            Console.WriteLine(s.Result());
        }
    }
    static bool Matrix()
    {
        // Intervene on any subset of the seven days for either stage of any project.
        foreach(var id in VoiceBook.Cast)
        for(int stage=0;stage<2;stage++)
        for(int mask=0;mask<128;mask++)
        {
            var s=new CivicWeek.Campaign().Begin();
            while(s.Day<7)
            {
                if((mask & (1<<s.Day))!=0 && s.Assist(id,stage==1) && s.Assist(id,stage==1)) return false;
                s.NextDay();
                if(!s.Consistent()) return false;
            }
            if(s.Notices().Any() || s.Assist(id) || s.Exposed>s.Lies || s.Used+s.Informed>s.Lies) return false;
        }
        return true;
    }
    public static void Run(Action<string,bool> test)
    {
        var runs=modes.Select(Play).ToArray();
        var baseline=runs[0];
        test("autonomous concurrent requests",baseline.Parallel>0 && baseline.Peak>=2);
        test("multi day appointments",baseline.Longest>=3 && baseline.Ahead>0);
        test("delayed verification displaces work",baseline.Investigations>0);
        test("concealment separate from deadline lies",baseline.Concealed>0 && baseline.Used>0);
        test("can still help after knowing",baseline.Informed>0);
        test("proof can prevent uninformed work",runs[1].Used<baseline.Used);
        test("early assistance has indirect cost",runs[2].Used>baseline.Used);
        test("alternate line frees transit worker",runs[5].Completed>runs[2].Completed && runs[5].Progress("luo")>runs[2].Progress("luo"));
        test("history changes actions",runs[6].Informed!=baseline.Informed);
        test("candor changes false claims",runs[7].Lies<baseline.Lies);
        test("drive changes actual completion",runs[8].Progress("ji")<baseline.Progress("ji"));
        test("equal action budget and different objectives",runs[2].Trace.Count(x=>x.Contains("玩家协助"))==3 &&
            runs[9].Trace.Count(x=>x.Contains("玩家协助"))==3 && runs[9].Completed>runs[2].Completed);
        var a=new CivicWeek.Campaign();
        test("no activity before planning",!a.Assist("ji") && !a.ShowRegister("ji","shen"));
        a.Begin();
        var before=a.Trace.Count();
        test("invented receipt no side effects",!a.ShowRegister("ji","shen",42) && before==a.Trace.Count());
        test("local proof only",a.ShowRegister("ji","shen",0) && a.Trust("shen","ji")==20 && a.Trust("luo","ji")==55);
        test("one action per window",!a.ShowRegister("lu","luo") && !a.Assist("ji"));
        a.NextDay();
        test("cannot repeat old proof",!a.ShowRegister("ji","shen",0));
        var replay=new CivicWeek.Campaign(roster:VoiceBook.Cast.Reverse()).Begin();
        while(replay.Day<7) replay.NextDay();
        test("reverse roster exact replay",replay.Trace.SequenceEqual(baseline.Trace));
        bool rejected=false;
        try { replay.NextDay(); } catch(InvalidOperationException) { rejected=true; }
        test("no day eight",rejected && replay.Trace.SequenceEqual(baseline.Trace));
        var board=new ErrandBoard();
        board.Register(new ShiftWorker("other","record",1,60));
        var absent=board.Appointment("client","record","chosen");
        board.Tick(); board.Tick();
        test("no silent substitution",absent.State==ErrandState.Expired);
        test("1792 schedules balanced",Matrix());
    }
}
