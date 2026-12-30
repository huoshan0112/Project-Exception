using System;
using System.Linq;
using ProjectException;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        partial void HistoricalAnchor(Citizen a,ref bool result)
        {
            result=achieved.Contains(a) && lives[a].Bonds.Values.Any(t=>t.Latest!=null &&
                (t.Guilt+t.Longing>=16+5*lives[a].Continuity || t.Hurt+t.Rivalry>=26+5*lives[a].Continuity ||
                t.Attachment+t.Gratitude>=82+22*lives[a].Continuity || (t.Caught && t.HeardClaim) || t.Lied));
        }
        internal static CivicWeek BeforeAwakening() { var w=InnerLife(); w.cycles=true; return w; }
        // Old injected-memory experiments exist only in the check executable.
        bool inject;
        partial void HistoricalRetention(string[] requested,Citizen was,ref bool keep)
        {
            keep=requested.Contains(was.Id) && (cycles ? Anchor(was) : inject);
        }
        internal CivicWeek HistoricalNext(params string[] ids)
        {
            if(cycles) throw new InvalidOperationException();
            inject=true;
            try { return ResetWeek(ids); } finally { inject=false; }
        }
    }
}
static class CycleTests
{
    static CivicWeek Finish(CivicWeek w) { w.Run(); return w; }
    static void Print(string label,CivicWeek w)
    {
        Console.WriteLine("# "+label);
        foreach(var line in w.Trace) Console.WriteLine(line);
    }
    public static void Report()
    {
        var first=Finish(CivicWeek.BeforeAwakening());
        var w=first;
        for(int i=1;i<=10;i++)
        {
            Print("第 "+i+" 轮",w);
            if(i<10) w=Finish(w.Returning());
        }
        Print("对照 · 都忘记",Finish(first.Next()));
        Print("对照 · 只路遥记得",Finish(first.Next("lu")));
        Print("对照 · 只沈听澜记得",Finish(first.Next("shen")));
        Print("对照 · 两人都记得",Finish(first.Next("lu","shen")));
    }
    public static void Run(Action<string,bool> check)
    {
        var first=Finish(CivicWeek.BeforeAwakening());
        var single=first.Next("lu");
        var legacy=Finish(CivicWeek.InnerLife());
        check("old modes cannot grant memory",!legacy.Next("lu").Recalled("lu").Any());
        check("unearned names cannot force recall",!first.Next("luo","ji").Recalled("luo").Any() &&
            !first.Next("luo","ji").Recalled("ji").Any());
        check("personal attainment only",first.Eligible("shen") && first.Eligible("lu") && !first.Eligible("luo"));
        check("private recall",single.Recalled("lu").Any() && !single.Recalled("shen").Any() && single.Outstanding==0);
        check("forgetting reproduces opening",first.Trace.SequenceEqual(Finish(first.Next()).Trace));
        single.Run();
        check("recognition requires both",single.Trace.Any(x=>x.StartsWith("陌生|1|路遥")) &&
            !single.Trace.Any(x=>x.StartsWith("相认|")));
        var pair=Finish(first.Next("lu","shen"));
        check("both can answer",pair.Trace.Any(x=>x.StartsWith("相认|1|路遥与沈听澜")));
        check("memory changes a shift",!pair.Trace.Where(x=>x.StartsWith("行动|")).SequenceEqual(
            single.Trace.Where(x=>x.StartsWith("行动|"))));
        var w=first;
        int chances=0, skipped=0;
        for(int round=1;round<=30;round++)
        {
            var next=w.Returning();
            if(!WeekTests.Valid(w) || next.Outstanding!=0 || next.Day!=0 ||
                w.Trace.Count(x=>x.StartsWith("达成|"))!=VoiceBook.Cast.Count(w.Eligible))
                throw new Exception("bad settlement at "+round);
            foreach(var id in VoiceBook.Cast)
            {
                bool recall=next.Recalled(id).Any();
                if(recall && (!w.Eligible(id) || id=="luo")) throw new Exception("unearned memory");
                if(next.Recalled(id).Any(x=>x.StartsWith("镜像|") || x.StartsWith("回望|") || x.StartsWith("核对|")))
                    throw new Exception("audit in memory");
                if(w.Eligible(id)) { chances++; if(!recall) skipped++; }
            }
            if(round==3) check("previous chance expires",!w.Eligible("xu") && !next.Recalled("xu").Any());
            if(round==4) check("old lie hidden from forgetful listener",
                w.Trace.Any(x=>x.StartsWith("掩饰|")) && !w.Trace.Any(x=>x.Contains("发现唐见微前后")));
            if(round==5) check("confession after return",w.Trace.Any(x=>x.StartsWith("改口|")));
            if(round==6) check("qualifying alone insufficient",w.Eligible("tang") &&
                !w.Next("tang").Recalled("tang").Any());
            if(round==7) check("no resurrected memories",!w.Trace.Any(x=>x.StartsWith("旧事|") && x.Contains("唐见微记起")));
            w=Finish(next);
        }
        check("30 rounds, chances "+chances+", not retained "+skipped,skipped>0 && skipped<chances);
        var ids=VoiceBook.Cast.ToArray();
        for(int mask=0;mask<128;mask++)
        {
            var selected=ids.Where((id,i)=>(mask & (1<<i))!=0).ToArray();
            var variant=first.Next(selected);
            foreach(var id in ids)
                if(variant.Recalled(id).Any()!=(selected.Contains(id) && first.Eligible(id)))
                    throw new Exception("bad anchor mask");
            if(!WeekTests.Valid(Finish(variant))) throw new Exception("variant invalid");
        }
        check("128 memory subsets, stable parent replay",Finish(first.Returning()).Trace.SequenceEqual(
            Finish(first.Returning()).Trace));
    }
}
