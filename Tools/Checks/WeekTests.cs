using System;
using System.Linq;
using ProjectException;

static class WeekTests
{
    public static void Report()
    {
        var first=new CivicWeek();
        first.Run();
        foreach(var line in first.Trace) Console.WriteLine(line);
    }
    public static void Run(Action<string,bool> check)
    {
        var first=new CivicWeek();
        first.Run();
        var reverse=new CivicWeek(Agenda.Cast.Reverse().Select(x=>x.Id));
        reverse.Run();
        check("week replay independent of loading order",first.Trace.SequenceEqual(reverse.Trace));
        check("seven shifts per day",first.Trace.Count(x=>x.StartsWith("行动|"))==49);
    }
}
