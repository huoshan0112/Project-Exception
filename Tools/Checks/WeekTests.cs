using System;
using System.Linq;
using ProjectException;

static class WeekTests
{
    static CivicWeek Play(int day=0,string revoke=null,string notify=null)
    {
        var w=new CivicWeek();
        for(int i=1;i<=7;i++) w.Advance(i==day,i==day ? revoke : null,i==day ? notify : null);
        return w;
    }
    static void Print(string title,CivicWeek w)
    {
        Console.WriteLine("# "+title);
        foreach(var line in w.Trace) Console.WriteLine(line);
    }
    public static void Report()
    {
        var first=Play();
        Print("无人干预",first);
        var again=first.HistoricalNext("shen","xu");
        again.Run();
        Print("沈听澜和许观山记得上一轮",again);
        Print("第二天码头封路",Play(2));
        Print("同一封路，额外通知罗建国",Play(2,null,"luo"));
        Print("同一封路，路遥撤回许可",Play(2,"lu"));
    }
    static bool Has(CivicWeek w,string text) { return w.Trace.Any(x=>x.Contains(text)); }
    internal static bool Valid(CivicWeek w)
    {
        var rows=w.Trace.Select(x=>x.Split('|')).ToArray();
        var moves=rows.Where(x=>x[0]=="行动").ToArray();
        var paid=rows.Where(x=>x[0]=="守约").ToArray();
        return w.Day==7 && w.Outstanding==0 && moves.Length==49 &&
            moves.Select(x=>x[1]+x[2].Split(' ')[0]).Distinct().Count()==49 &&
            paid.Select(x=>x[1]+x[2].Split(' ')[0]).Distinct().Count()==paid.Length &&
            rows.Count(x=>x[0]=="进度")==49 && rows.Count(x=>x[0]=="排演")<=7;
    }
    public static void Run(Action<string,bool> check)
    {
        var first=Play();
        var reverse=new CivicWeek(Agenda.Cast.Reverse().Select(x=>x.Id));
        reverse.Run();
        check("week replay independent of loading order",first.Trace.SequenceEqual(reverse.Trace));
        check("week 49 unique actions and no duplicate settlements",Valid(first));
        check("week plans beyond tomorrow",Has(first,"结盟|3|") && first.Trace.Any(x=>x.StartsWith("结盟|3|") && x.EndsWith("第 5 天一班")));
        check("week false priority and diversion to new ally",Has(first,"隐情|") && Has(first,"路遥 → 沈听澜 · 把班次给了罗建国"));
        check("week three-person crew and exit",Has(first,"梁素琴、唐见微、许观山") && Has(first,"退盟|6|许观山"));
        check("week rehearsal with and without feasible ensemble",Has(first,"建议合奏") && Has(first,"合奏|2|") && Has(first,"保留分班"));
        check("week no player message in baseline",!Has(first,"消息|"));
        var again=first.HistoricalNext("shen","xu");
        check("week private recall",VoiceBook.Cast.All(id=>again.Recalled(id).Any()==(id=="shen" || id=="xu"))
            && !again.Recalled("shen").Any(x=>x.StartsWith("隐情|")) && again.Outstanding==0);
        check("week directional trust retained only by anchors",again.Trust("shen","ji")==20 && again.Trust("ji","shen")==55);
        again.Run();
        check("week retained memory changes accepted shifts",Valid(again) && !again.Trace.Where(x=>x.StartsWith("行动")).SequenceEqual(first.Trace.Where(x=>x.StartsWith("行动"))));
        var clear=first.Next(); clear.Run();
        check("week reset with no anchors reproduces baseline",clear.Trace.SequenceEqual(first.Trace));
        var closed=Play(2); var warned=Play(2,null,"luo");
        check("week single tip relayed and changes plans",Has(warned,"转告|2|") && !Has(closed,"转告|") &&
            !closed.Trace.Where(x=>x.StartsWith("行动")).SequenceEqual(warned.Trace.Where(x=>x.StartsWith("行动"))));
        var denied=Play(2,"lu");
        check("week withdrawn permission prevents work",Has(denied,"对方撤回许可") && !denied.Trace.Any(x=>x.StartsWith("行动|2|") && x.Contains("支援路遥")));
        var falseAlarm=new CivicWeek(); falseAlarm.Advance(false,null,"luo");
        check("week false tip checked before relay",Has(falseAlarm,"核验|") && !Has(falseAlarm,"转告|"));
        int size=first.Trace.Count();
        try { first.Advance(); } catch(InvalidOperationException) {}
        check("week no eighth day",first.Day==7 && first.Trace.Count()==size);
        bool release=false;
        foreach(var id in VoiceBook.Cast)
        foreach(var day in Enumerable.Range(1,7))
        foreach(var recipient in VoiceBook.Cast.Concat(new string[]{null}))
        {
            var run=Play(day,id,recipient);
            if(!Valid(run)) throw new Exception("bad week "+day+" "+id+" "+recipient);
            release|=Has(run,"协商|");
        }
        check("392 weeks with closures, revocations and messages",true);
        check("week mutually beneficial release observed",release);
    }
}
