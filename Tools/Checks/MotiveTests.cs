using System;
using System.Linq;
using ProjectException;
static class MotiveTests
{
    static void Print(string title,CivicWeek w)
    {
        w.Run();
        Console.WriteLine("# "+title);
        foreach(var line in w.Trace) Console.WriteLine(line);
    }
    public static void Report()
    {
        var w=CivicWeek.Personal();
        Print("无人干预",w);
        Print("仅许观山和沈听澜记得",w.HistoricalNext("xu","shen"));
        foreach(var id in VoiceBook.Cast) Print("移除 "+id+" 的经历偏好",CivicWeek.Personal(id));
    }
    static string[] Choices(CivicWeek w,string name,bool workOnly)
    {
        return w.Trace.Select(s=>s.Split('|')).Where(x=>x[2].StartsWith(name) &&
            (x[0]=="行动" || (!workOnly && x[0]=="邀约")))
            .Select(x=>x[0]+x[1]+x[2].Split('·')[1].Split('「')[0].Trim()+
                (x[0]=="邀约" ? x[2].Split('·')[0] : "")).ToArray();
    }
    static bool Has(CivicWeek w,string part) { return w.Trace.Any(s=>s.Contains(part)); }
    public static void Run(Action<string,bool> check)
    {
        var w=CivicWeek.Personal(); w.Run();
        check("personal replay",WeekTests.Valid(w) && w.Trace.Count(x=>x.StartsWith("往事|"))==7);
        var reset=w.Next(); reset.Run();
        check("fresh loop no plans inherited",reset.Trace.SequenceEqual(w.Trace));
        check("early cost and delayed collection",Has(w,"行动|1|路遥 · 支援罗建国") && Has(w,"回访|4|路遥向罗建国"));
        check("visible contradiction before loss of confidence",Has(w,"识破|4|罗建国") && Has(w,"底线|4|罗建国"));
        check("two creditors and exactly one shift",Has(w,"隐情|4|路遥") && Has(w,"守约|5|路遥 → 罗建国") && Has(w,"背约|5|路遥 → 沈听澜"));
        check("injured party leaves",Has(w,"退盟|6|沈听澜"));
        var next=w.HistoricalNext("shen","xu");
        check("hidden plan stays private",!next.Recalled("shen").Any(x=>x.StartsWith("隐情|") || x.Contains("路遥准备先帮")));
        next.Run();
        check("hurt changes next loop investment",Has(w,"垫班|1|沈听澜主动支援路遥") && !Has(next,"垫班|1|沈听澜主动支援路遥"));
        int changed=0, cases=0;
        foreach(var id in VoiceBook.Cast)
        {
            var test=CivicWeek.Personal(id); test.Run();
            string name=w.Trace.Where(x=>x.StartsWith("目标|")).Select(x=>x.Split('|')[2].Split(' ')[0])
                .Single(n=>!Has(test,"往事|1|"+n+" · "));
            check("single profile changes own choice "+id,!Choices(w,name,false).SequenceEqual(Choices(test,name,false)));
            if(!Choices(w,name,true).SequenceEqual(Choices(test,name,true))) changed++;
            foreach(var day in Enumerable.Range(1,7))
            foreach(var who in VoiceBook.Cast.Concat(new string[]{null}))
            {
                var run=CivicWeek.Personal();
                for(int d=1;d<=7;d++) run.Advance(d==day,d==day ? id : null,d==day ? who : null);
                if(!WeekTests.Valid(run)) throw new Exception("invalid schedules");
                if(run.Trace.Any(x=>x.StartsWith("行动|"+day+"|") && x.Contains("支援"+name+"「"))) throw new Exception("revoked");
                cases++;
            }
        }
        check("at least six profiles change actual work",changed>=6);
        check("392 personal weeks no work under revoked permits",cases==392);
        var blocked=CivicWeek.Personal(); blocked.Advance(false,"luo"); blocked.Run();
        check("failed first day help cannot be cashed as day one",!Has(blocked,"路遥向罗建国提起第 1 天"));
    }
}
