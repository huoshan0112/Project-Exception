using System;
using System.Linq;
using ProjectException;
static class SocialTests
{
    static void Print(string title,CivicWeek w)
    {
        w.Run();
        Console.WriteLine("# "+title);
        foreach(var line in w.Trace) Console.WriteLine(line);
    }
    public static void Report()
    {
        var w=CivicWeek.Social();
        Print("无人干预",w);
        Print("识破后一律拒绝",CivicWeek.Social(false));
        Print("只有沈听澜和罗建国记得",w.HistoricalNext("shen","luo"));
        Print("关闭答复预测",CivicWeek.Social(inferChoices:false));
        Print("不预先接洽第二人",CivicWeek.Social(prepareBackup:false));
        Print("不预判能力组合",CivicWeek.Social(pairAbilities:false));
    }
    static bool Has(CivicWeek w,string t) { return w.Trace.Any(x=>x.StartsWith(t)); }
    static string Actions(CivicWeek w)
    {
        w.Run();
        return String.Join("/",w.Trace.Where(x=>x.StartsWith("行动|")).Select(x=>x.Split('·')[0]+x.Split('·')[1]).OrderBy(x=>x,StringComparer.Ordinal));
    }
    public static void Run(Action<string,bool> check)
    {
        var w=CivicWeek.Social(); w.Run();
        check("aware aid with evidence and waived return",Has(w,"识破|4|罗建国") && Has(w,"援手|4|罗建国") &&
            Has(w,"行动|4|罗建国 · 支援路遥") && !Has(w,"守约|5|路遥 → 罗建国"));
        var strict=CivicWeek.Social(false); strict.Run();
        check("same situation before mercy choice",w.Trace.TakeWhile(x=>!x.StartsWith("取舍")).SequenceEqual(strict.Trace.TakeWhile(x=>!x.StartsWith("取舍"))));
        check("refusal changes shift and result",!Has(strict,"援手") && Has(strict,"行动|4|罗建国 · 支援沈听澜") &&
            Has(w,"进度|7|路遥 · 已完成") && !Has(strict,"进度|7|路遥 · 已完成"));
        check("independent credit and partial repair",Has(w,"信用|4|罗建国对路遥的信任 36 → 52") && Has(w,"松动|4|"));
        check("second contact exercised later",Has(w,"探路|1|") && Has(w,"后手|4|") && Actions(w)!=Actions(CivicWeek.Social(prepareBackup:false)));
        check("answer history changes actual work",Has(w,"揣测|") && Actions(w)!=Actions(CivicWeek.Social(inferChoices:false)));
        check("ability prediction changes work",Has(w,"联动|2|") && Has(w,"排演|2|") && Has(w,"合奏|2|") &&
            Actions(w)!=Actions(CivicWeek.Social(pairAbilities:false)));
        check("private omission not shared",Has(w,"取样|5|路遥") && w.HistoricalNext("lu").Recalled("lu").Any(x=>x.StartsWith("取样|")) &&
            VoiceBook.Cast.Where(x=>x!="lu").All(id=>!w.Next(id).Recalled(id).Any(x=>x.StartsWith("取样|5|路遥"))));
        var reset=w.Next(); reset.Run();
        check("social reset",w.Trace.SequenceEqual(reset.Trace));
        var retained=w.HistoricalNext("shen","luo");
        check("memory reshapes actions",Actions(w)!=Actions(retained) && WeekTests.Valid(retained));
        CivicWeek.EvidenceChecks(check);
        int n=0, receipts=0, witnesses=0;
        foreach(var id in VoiceBook.Cast)
        foreach(var day in Enumerable.Range(1,7))
        foreach(var who in VoiceBook.Cast.Concat(new string[]{null}))
        {
            var run=CivicWeek.Social();
            for(int d=1;d<=7;d++) run.Advance(d==day,d==day ? id : null,d==day ? who : null);
            if(!WeekTests.Valid(run)) throw new Exception("bad schedule");
            if(Has(run,"对单|")) receipts++;
            if(Has(run,"旁证|")) witnesses++;
            n++;
        }
        check("392 social weeks, receipts "+receipts+", witnesses "+witnesses,n==392);
    }
}
