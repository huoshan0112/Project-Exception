using System;
using System.Linq;
using ProjectException;
static class InnerTests
{
    static void Print(string title,CivicWeek w)
    {
        w.Run();
        Console.WriteLine("# "+title);
        foreach(var line in w.Trace) Console.WriteLine(line);
    }
    public static void Report()
    {
        var w=CivicWeek.InnerLife();
        Print("无人干预",w);
        Print("不推测别人怎么看自己",CivicWeek.InnerLife(mirror:false));
        Print("情感不参与决策",CivicWeek.InnerLife(feelings:false));
        Print("执念保持不变",CivicWeek.InnerLife(change:false));
        Print("例外沿用旧用法",CivicWeek.InnerLife(adapt:false));
        Print("关闭选择性引导",CivicWeek.InnerLife(stage:false));
        Print("仅路遥与沈听澜保留记忆",w.HistoricalNext("lu","shen"));
    }
    static bool Has(CivicWeek w,string s) { return w.Trace.Any(x=>x.StartsWith(s)); }
    static CivicWeek Finish(CivicWeek w) { w.Run(); return w; }
    public static void Run(Action<string,bool> check)
    {
        var w=CivicWeek.InnerLife(); w.Run();
        check("inner baseline",WeekTests.Valid(w) && w.Trace.Count(x=>x.StartsWith("隐愿|"))==7);
        check("second order can be wrong",Has(w,"镜像|3|路遥 · 沈听澜 · 想让人欠情 · 先保自己的事"));
        check("breach before turning",Has(w,"背约|3|路遥") && Has(w,"转折|3|路遥") && Has(w,"转折|3|沈听澜"));
        check("private amends",Has(w,"匿名|5|路遥") && Has(w,"收件|5|沈听澜取用未署名材料 2"));
        check("coexisting gratitude and hurt",Has(w,"心绪|6|许观山对唐见微 · 主动来帮忙 · 感激 14，依赖 9，受伤 17"));
        check("confession can be accepted",Has(w,"坦白|6|唐见微") && Has(w,"同意|6|许观山"));
        var anchored=w.HistoricalNext("lu","shen");
        var shen=anchored.Recalled("shen");
        check("anonymous donor and inner state not disclosed",shen.Any(x=>x.StartsWith("收件|5|")) &&
            !shen.Any(x=>x.StartsWith("镜像|") || x.StartsWith("匿名|") || x.StartsWith("两难|5|路遥") ||
                x.StartsWith("换位排演|5|路遥") || x.StartsWith("造势|5|路遥") || x.StartsWith("隐愿|1|路遥")));
        anchored.Run();
        check("only anchors keep growth",anchored.Trace.Count(x=>x.StartsWith("隐愿|") && x.Contains("记得上一轮"))==2);
        check("fresh run identical",w.Trace.SequenceEqual(Finish(w.Next()).Trace));
        var plain=Finish(CivicWeek.InnerLife(mirror:false));
        check("without imagined judgment public repair",!Has(plain,"造势|") && Has(plain,"坦白|5|路遥"));
        var numb=Finish(CivicWeek.InnerLife(feelings:false));
        check("emotion affects sacrifice",!Has(numb,"转折|") && Has(numb,"行动|5|路遥 · 自办"));
        var fixedSelf=Finish(CivicWeek.InnerLife(change:false));
        check("vow can change decision",!Has(fixedSelf,"转折|") && Has(fixedSelf,"行动|5|路遥 · 自办"));
        var fixedAbility=Finish(CivicWeek.InnerLife(adapt:false));
        check("same cost alternate use",Has(fixedAbility,"收件|5|沈听澜取用未署名材料 1") && !Has(fixedAbility,"换位排演|") &&
            Has(w,"换位排演|5|") && Has(w,"合奏边界|6|"));
        var honest=Finish(CivicWeek.InnerLife(stage:false));
        check("presentation may backfire",Has(w,"造势|5|路遥") && Has(w,"反感|5|沈听澜") && !Has(honest,"造势|") && !Has(honest,"反感|"));
        var blocked=CivicWeek.InnerLife();
        for(int i=1;i<=7;i++) blocked.Advance(false,i==5 ? "shen" : null);
        check("withdrawal before anonymous delivery",Has(blocked,"退件|5|路遥") && !Has(blocked,"收件|5|沈听澜"));
        CivicWeek.InnerBoundaries(check);
        int runs=0, declines=0, silences=0;
        foreach(var day in Enumerable.Range(1,7))
        foreach(var id in VoiceBook.Cast)
        foreach(var to in VoiceBook.Cast.Concat(new string[]{null}))
        {
            var run=CivicWeek.InnerLife();
            for(int d=1;d<=7;d++) run.Advance(d==day,d==day ? id : null,d==day ? to : null);
            if(!WeekTests.Valid(run) || run.Trace.Where(x=>x.StartsWith("换位排演|") || x.StartsWith("排演|"))
                .GroupBy(x=>x.Split('|')[1]).Any(g=>g.Count()>1)) throw new Exception("bad inner schedule");
            if(Has(run,"谢绝|")) declines++;
            if(run.Trace.Any(x=>x.StartsWith("合奏边界|") && x.Contains("保留分班"))) silences++;
            runs++;
        }
        check("392 inner weeks, refused amends "+declines+", sync declined "+silences,runs==392);
    }
}
