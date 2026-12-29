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
        Print("仅路遥与沈听澜保留记忆",w.Next("lu","shen"));
    }
    public static void Run(Action<string,bool> check)
    {
        var w=CivicWeek.InnerLife(); w.Run();
        check("private amends",w.Trace.Any(x=>x.StartsWith("匿名|")));
    }
}
