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
        Print("仅许观山和沈听澜记得",w.Next("xu","shen"));
        foreach(var id in VoiceBook.Cast) Print("移除 "+id+" 的经历偏好",CivicWeek.Personal(id));
    }
    public static void Run(Action<string,bool> check)
    {
        var w=CivicWeek.Personal(); w.Run();
        check("long plan",w.Trace.Any(x=>x.StartsWith("回访|")));
    }
}
