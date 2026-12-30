using System;
using System.Linq;
using System.Collections.Generic;
using ProjectException;
static class IntrigueTests
{
    static readonly string[] modes={"旁观","不佯动","不预测","不结盟","不联合","固定形态","多一席","示警"};
    static IEnumerable<CivicWeek.Campaign> Run(string m)
    {
        var s=CivicWeek.Campaign.Intrigue(m!="不佯动",m!="不预测",m!="不结盟",m!="不联合",m!="固定形态");
        for(int i=0;i<5;i++)
        {
            s.Begin();
            while(s.Day<7)
            {
                if(m=="多一席" && s.Day==0) s.Supply("车位");
                if(m=="示警") foreach(var id in s.Challenges()) if(s.Warn(id)) break;
                s.NextDay();
                if(!s.Consistent() || !s.Balanced() || !s.ValidUse() || s.Fooled+s.ChallengesMade+s.Remaining("封条")!=2)
                    throw new Exception("invalid allocation");
            }
            yield return s;
            if(i<4) s=s.Return();
        }
    }
    public static void Report()
    {
        foreach(var m in modes)
        foreach(var s in Run(m))
        {
            Console.WriteLine("## "+m+" R"+s.Round);
            foreach(var l in s.Trace) Console.WriteLine(l.TrimEnd());
            Console.WriteLine(s.Summary());
            Console.WriteLine(s.OutcomeLine());
        }
    }
    static bool Sweep()
    {
        for(int flags=0;flags<32;flags++)
        {
            var s=CivicWeek.Campaign.Intrigue((flags&1)>0,(flags&2)>0,(flags&4)>0,(flags&8)>0,(flags&16)>0);
            for(int r=0;r<4;r++)
            {
                s.Begin();
                while(s.Day<7)
                {
                    if(s.Day==(flags+r)%7) s.Supply("车位");
                    s.NextDay();
                    if(!s.SafeContest() || !s.Consistent() || !s.Balanced() || !s.ValidUse()) return false;
                }
                if(s.SeatCount+s.Remaining("车位")!=4 || s.ChallengesMade+s.Fooled+s.Remaining("封条")!=2) return false;
                var next=s.Return();
                if(next.Feints+next.Coalitions+next.Rituals!=0 || next.Remaining("封条")!=2) return false;
                foreach(var id in VoiceBook.Cast)
                    if((next.Memories(id)>0)!=s.Awake(id)) return false;
                s=next;
            }
        }
        return true;
    }
    public static void CheckAll(Action<string,bool> test)
    {
        var a=new Route("first",1,2,1,null,"A");
        var b=new Route("second",2,4,1,null,"B");
        var c=new Route("third",4,8,1,null,"C");
        var d=new Route("alternate",1,4,4,null,"D");
        var rules=new[]{d,b,c,a};
        var plan=Composition.Discover(1,8,rules);
        test("3 producers replace costly shortcut",plan.SequenceEqual(new[]{a,b,c}));
        test("rediscover after withdrawal",Composition.Discover(1,8,new[]{d,c,a}).SequenceEqual(new[]{d,c}));
        test("no profile labels or order tie",plan.SequenceEqual(Composition.Discover(1,8,rules.Reverse())));
        test("same owner cannot invoke twice",Composition.Discover(1,4,new[]{a,new Route("again",2,4,1,null,"A")})==null);
        test("no component without input",Composition.Discover(0,8,rules)==null);
        test("direct solution is not a ritual",Composition.Discover(4,8,rules)==null);
        test("no redundant ritual",Composition.Discover(1,4,rules)==null);
        var run=Run("旁观").ToArray();
        test("deception successful and detected",run.Any(x=>x.Fooled>0 && x.Verified>0 && x.Feints>x.Fooled));
        test("no misleading trace in control",Run("不佯动").All(x=>x.Fooled==0 && x.Feints==0));
        test("no predictor no costly inspection",Run("不预测").All(x=>x.Verified==0));
        test("real partnership and dissolution",run.Any(x=>x.Transfers>0 && x.Dissolved>0));
        test("no coalition no sharing",Run("不结盟").All(x=>x.Coalitions+x.Transfers==0));
        test("multi owner settlement",run.Any(x=>x.Rituals>0 && x.Favours>=2*x.Rituals));
        test("joint opportunity changes outcome",Run("不联合").Zip(run,(x,y)=>x.Rituals==0 && x.Won!=y.Won).Any(x=>x));
        test("variable requirements",run.Any(x=>x.Trace.Any(l=>l.Contains("补偿·"))) && Run("固定形态").All(x=>x.Variants==0));
        test("exact five life replay",Run("旁观").Zip(run,(x,y)=>x.Trace.SequenceEqual(y.Trace)).All(x=>x));
        test("32 configurations across four lives",Sweep());
    }
}
