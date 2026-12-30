using System;
using System.Linq;
using System.Collections.Generic;
using ProjectException;
static class DistrictTests
{
    static readonly string[] modes={"旁观","追加车位","补电池","首轮副本","送副本","示警","首轮举证","关闭反制","固定初衷","夜间禁用例外"};
    static IEnumerable<CivicWeek.Campaign> Run(string mode)
    {
        var s=CivicWeek.Campaign.DistrictLoop(mode!="关闭反制",mode!="固定初衷",mode!="夜间禁用例外");
        for(int i=0;i<5;i++)
        {
            s.Begin();
            while(s.Day<7)
            {
                if(s.Day==0 && mode=="追加车位") s.Supply("车位");
                if(s.Day==0 && mode=="补电池") s.Supply("电池");
                if(s.Day==0 && (mode=="送副本" || (i==0 && mode=="首轮副本"))) s.ReleaseRecord("shen");
                if(mode=="示警") foreach(var id in s.Challenges()) if(s.Warn(id)) break;
                if(mode=="首轮举证" && i==0) foreach(var n in s.Notices())
                    if(n.Claim!=n.Registered && s.ShowRegister(n.Sender,n.Recipient,n.Sent)) break;
                s.NextDay();
                if(!s.Balanced()) throw new Exception("ledger");
            }
            yield return s;
            if(i<4) s=s.Return();
        }
    }
    public static void Report()
    {
        foreach(string mode in modes)
        foreach(var s in Run(mode))
        {
            Console.WriteLine("## "+mode+" R"+s.Round);
            foreach(var line in s.Trace) Console.WriteLine(line.TrimEnd());
            Console.WriteLine(s.Summary());
        }
    }
    static bool Calendars()
    {
        foreach(string stock in new[]{"电池","车位","见证席"})
        for(int mask=0;mask<128;mask++)
        {
            var s=CivicWeek.Campaign.DistrictLoop();
            int seats=3;
            s.Begin();
            while(s.Day<7)
            {
                if((mask & (1<<s.Day))!=0)
                {
                    if(!s.Supply(stock) || s.Supply(stock) || s.ReleaseRecord("ji")) return false;
                    if(stock=="车位") seats++;
                }
                s.NextDay();
                if(!s.Balanced() || !s.ValidUse() || s.SeatCount+s.Remaining("车位")!=seats ||
                    s.ChallengesMade+s.Remaining("封条")!=2) return false;
            }
            if(s.Supply(stock)) return false;
            var next=s.Return();
            if(next.Remaining("车位")!=3 || next.SeatCount!=0 || next.Remaining("封条")!=2) return false;
        }
        return true;
    }
    public static void RunTests(Action<string,bool> test)
    {
        var ops=new[]{new Route("fast",0,4,9),new Route("left",0,1),new Route("right",0,2),
            new Route("combine",3,4),new Route("cycle",4,1)};
        test("regress both prerequisites",Route.Plan(0,4,ops,3).Count==3);
        test("short expensive option under deadline",Route.Plan(0,4,ops,2).Single().Name=="fast");
        test("no circular proof",Route.Plan(0,4,ops.Skip(2),7)==null);
        test("new rule without actor labels",Route.Plan(0,4,ops.Concat(new[]{new Route("direct",0,4)}),3).Single().Name=="direct");
        test("known facts reused",Route.Plan(3,4,ops,1).Single().Name=="combine");
        test("goal already met",Route.Plan(4,4,ops,0).Count==0);
        test("stable regression",Route.Plan(0,4,ops,3).SequenceEqual(Route.Plan(0,4,ops.Reverse(),3)));
        var baseline=Run("旁观").ToArray();
        var player=Run("首轮举证").ToArray();
        test("public challenge reroutes",baseline.Any(s=>s.ChallengesMade>0 && s.Replans>0 && s.Blocks>0));
        test("cleared review is not a seat",baseline[1].Blocks>0 && baseline[1].SeatCount==3 && baseline[1].Won<7);
        test("night cooperation is optional",baseline.Sum(s=>s.Favours)>0 && Run("夜间禁用例外").All(s=>s.Favours==0));
        test("counter switch",Run("关闭反制").All(s=>s.ChallengesMade==0));
        CivicWeek.OldGrowth=true;
        try { test("real alternative goal",Run("旁观").First().Aim("shen")!=Run("固定初衷").First().Aim("shen")); }
        finally { CivicWeek.OldGrowth=false; }
        var fixedGoals=Run("固定初衷").ToArray();
        test("R4.5 personal experience changes goal next life",baseline[0].Aim("shen")==fixedGoals[0].Aim("shen") &&
            baseline[1].Aim("shen")!=fixedGoals[1].Aim("shen") && baseline[1].Aim("xu")!=fixedGoals[1].Aim("xu"));
        test("later consequences after intervention ends",baseline[1].Aim("shen")!=player[1].Aim("shen") &&
            !player[1].Trace.Any(l=>l.Contains("玩家递交")));
        test("personal confrontation changes subsequent aim",baseline[0].Awake("shen") &&
            baseline[1].Trace.Any(l=>l.Contains("改志 沈听澜") && l.Contains("曾亲自对质")));
        test("stock changes outcome",Run("追加车位").First().Won>baseline[0].Won);
        test("district replay",Run("旁观").Zip(baseline,(x,y)=>x.Trace.SequenceEqual(y.Trace)).All(t=>t));
        test("384 budgets checked",Calendars());
    }
}
