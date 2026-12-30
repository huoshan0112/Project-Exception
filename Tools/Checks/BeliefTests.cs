using System;
using System.Linq;
using ProjectException;
static class BeliefTests
{
    static void Print(string title,CivicWeek w)
    {
        w.Run();
        Console.WriteLine("# "+title);
        foreach(var line in w.Trace) Console.WriteLine(line);
    }
    public static void Report()
    {
        var w=CivicWeek.Perspectives();
        Print("无人干预",w);
        Print("只听亲历",CivicWeek.Perspectives(hearsay:false));
        Print("固定第一印象",CivicWeek.Perspectives(revise:false));
        Print("只观察不影响决定",CivicWeek.Perspectives(apply:false));
        Print("只有罗建国和沈听澜记得",w.HistoricalNext("luo","shen"));
        Print("取消个人先入之见",CivicWeek.Perspectives(priors:false));
        Print("不能查签到",CivicWeek.Perspectives(verify:false));
    }
    static bool Has(CivicWeek w,string value) { return w.Trace.Any(x=>x.Contains(value)); }
    static string Decisions(CivicWeek w)
    {
        w.Run();
        return String.Join("/",w.Trace.Where(x=>x.StartsWith("行动|"))
            .Select(x=>x.Split('·')[0]+x.Split('·')[1].Split('「')[0]).OrderBy(x=>x,StringComparer.Ordinal));
    }
    static void Evidence(Action<string,bool> check)
    {
        var view=new MotiveView("one",1,true,new int[4]);
        var first=new Incident("one","two",Sign.NoStrings,1,1);
        var missed=new Incident("three","two",Sign.Missed,1,2);
        check("nothing inferred without testimony",view.Read("two",1).Count==0);
        check("accept heard once reject echo",view.Add(first,100,1) && view.Add(missed,60,3) && !view.Add(missed,90,3));
        check("past query excludes newer testimony",view.Read("two",2).Count==1 && view.Read("two",1).Lead==Reading.Care);
        check("never retransmit hearsay",view.Witnessed.Count()==1 && !view.Witnessed.Contains(missed));
        check("untrusted and private records rejected",!view.Add(new Incident("four","two",Sign.Paid,1,1),20,1)
            && !view.Add(new Incident("three","two",Sign.SelfDuty,1,2),90,3));
        check("next round selective carry without old permits",view.Next(false).Read("two",1).Count==0 &&
            view.Next(true).Read("two",1).Count==2 && !view.Next(true).Witnessed.Any() && !view.Next(true).Add(first,100,1));
        var crisis=new MotiveView("a",1,true,new int[4]);
        crisis.Add(new Incident("a","b",Sign.Missed,1,2),100,2);
        check("one accessible attendance check",crisis.ToCheck().Count()==1);
        crisis.Add(new Incident("a","b",Sign.Reassigned,1,2),100,3);
        check("verified context replaces inference",crisis.Read("b",2).Lead==Reading.Deadline && !crisis.ToCheck().Any() && crisis.Read("b",3).Lead!=Reading.Deadline);
    }
    public static void Run(Action<string,bool> check)
    {
        Evidence(check);
        var w=CivicWeek.Perspectives(); w.Run();
        check("full observer ledger",WeekTests.Valid(w) && w.Trace.Count(x=>x.StartsWith("印象|"))==294);
        check("wrong prediction on record",Has(w,"罗建国猜路遥 · 这周不会") && Has(w,"猜错，对方真的来讨人情"));
        check("partial forecast acknowledged",Has(w,"只猜中会回访") && Has(w,"回访和具体事项都猜中"));
        check("personal and relayed signals differ",Has(w,"沈听澜看路遥 · 听罗建国转述") &&
            Has(w,"沈听澜看路遥 · 亲历「约好却没到」"));
        check("correct a misreading",Has(w,"许观山看唐见微 · 核实第 5 天") && Has(w,"先保自己的事 → 暂时看不清"));
        var again=w.Next(); again.Run();
        check("repeat without anchors",w.Trace.SequenceEqual(again.Trace));
        var memory=w.HistoricalNext("luo","shen");
        check("no one reads audit",!memory.Recalled("luo").Any(x=>x.StartsWith("核对|") || x.StartsWith("隐情|1|路遥")));
        string actual=Decisions(w);
        check("retention changes priorities",actual!=Decisions(memory));
        var alone=CivicWeek.Perspectives(hearsay:false);
        check("relay changes work",actual!=Decisions(alone) && !Has(alone,"传话|"));
        var fixedView=CivicWeek.Perspectives(revise:false);
        check("revising matters",actual!=Decisions(fixedView) && !Has(fixedView,"改观|"));
        var silent=CivicWeek.Perspectives(apply:false);
        check("attribution affects choice",actual!=Decisions(silent) && Has(silent,"援手|4|罗建国") && !Has(w,"援手|4|罗建国"));
        check("observer history matters",actual!=Decisions(CivicWeek.Perspectives(priors:false)));
        var noDesk=CivicWeek.Perspectives(verify:false); noDesk.Run();
        check("no desk no private location",!Has(noDesk,"核过签到") && !Has(noDesk,"查证|"));
        int n=0;
        foreach(var id in VoiceBook.Cast)
        foreach(var day in Enumerable.Range(1,7))
        foreach(var who in VoiceBook.Cast.Concat(new string[]{null}))
        {
            var run=CivicWeek.Perspectives();
            for(int d=1;d<=7;d++) run.Advance(d==day,d==day ? id : null,d==day ? who : null);
            if(!WeekTests.Valid(run) || run.Trace.Count(x=>x.StartsWith("印象|"))!=294) throw new Exception("invalid ledger");
            n++;
        }
        check("392 viewpoint weeks",n==392);
    }
}
