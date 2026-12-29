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
        Print("只有罗建国和沈听澜记得",w.Next("luo","shen"));
        Print("取消个人先入之见",CivicWeek.Perspectives(priors:false));
    }
    public static void Run(Action<string,bool> check)
    {
        var w=CivicWeek.Perspectives(); w.Run();
        check("first impressions change",w.Trace.Any(x=>x.StartsWith("改观|")));
    }
}
