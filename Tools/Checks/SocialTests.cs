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
        Print("只有沈听澜和罗建国记得",w.Next("shen","luo"));
    }
    public static void Run(Action<string,bool> check)
    {
        var w=CivicWeek.Social(); w.Run();
        check("aid despite manipulation",w.Trace.Any(x=>x.StartsWith("援手|")));
    }
}
