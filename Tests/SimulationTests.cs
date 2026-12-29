using System;
using System.Linq;
using ProjectException;

static class SimulationTests
{
    static World Street(int fuel)
    {
        return new World(30,
            new Entity("sender", Power.Reach, 0),
            new Entity("guard", Power.Reject, 3, fuel),
            new Entity("courier", Power.Swap, 1),
            new Entity("clock", Power.Delay, 2),
            new Entity("ball", Power.None, 0, 0, true),
            new Entity("box", Power.None, 5, 0, true));
    }

    public static void Demo()
    {
        var w = Street(-1);
        w.Shield("guard",true);
        w.Throw("sender","ball","guard",2);
        w.Advance(5);
        w.Swap("courier","guard","box",Field.Position);
        w.Advance(8);
        foreach (string line in w.Log) Console.WriteLine(line);
        Console.WriteLine("Guard health: " + w.Get("guard").Health);
    }

    public static void Run(Action<string,bool> check)
    {
        var w = Street(-1);
        check("one power", !w.Shield("courier",true) && !w.Swap("clock","guard","box",Field.Position));
        check("guard opens",w.Shield("guard",true));
        var shot = w.Throw("sender","ball","guard",3);
        check("no double throw",shot != null && w.Throw("sender","ball","guard",3)==null);
        w.Advance(2);
        check("future promise waits",shot.State==Phase.Waiting && w.Get("guard").Health==2);
        w.Shield("guard",false);
        w.Advance(1);
        check("release",shot.State==Phase.Hit && w.Get("guard").Health==1);
        w.Advance(8);
        check("exactly once", w.Get("guard").Health==1);
        w = Street(-1);
        w.Shield("guard",true);
        shot = w.Throw("sender","ball","guard",2);
        w.Advance(2);
        check("deadline", shot.State==Phase.Locked);
        w.Advance(3);
        check("crack",w.Log.Count(x=>x.Contains("crack"))==1);
        check("third party",w.Swap("courier","guard","box",Field.Position));
        w.Advance(3);
        check("natural miss after swap",shot.State==Phase.Miss && w.Get("guard").Health==2);
        check("one anomaly",w.Log.Count(x=>x.Contains("anomaly"))==1);
        w = Street(2);
        w.Shield("guard",true);
        shot = w.Throw("sender","ball","guard",1);
        w.Advance(2);
        check("fuel per tick",w.Get("guard").Fuel==1 && shot.State==Phase.Locked);
        w.Advance(1);
        check("fuel ends",w.Get("guard").Fuel==0 && shot.State==Phase.Hit);
        w = Street(-1);
        shot = w.Throw("sender","ball","guard",2);
        w.Destroy("ball");
        w.Advance(3);
        check("missing carrier",shot.State==Phase.Cancelled && w.Get("guard").Health==2);
        w = Street(-1);
        check("reject invalid pair",!w.Swap("courier","guard","box",Field.Health) && w.Get("guard").Health==2);
        check("range fails atomically",!w.Swap("courier","sender","unknown",Field.Position) && w.Get("sender").Position==0);
        check("no self swap",!w.Swap("courier","box","box",Field.Position));
        w = Street(-1);
        w.Join("guard","night");
        check("schedule law", w.Proclaim(2,2));
        w.Advance(2);
        var death = w.Events.Single(x=>x.Kind==Kind.Death && x.Target=="sender");
        check("law snapshot",!w.Events.Any(x=>x.Kind==Kind.Death && x.Target=="guard"));
        w.Join("sender","night");
        check("delay", w.Delay("clock",death,3) && death.Due==7);
        check("no repeated delay",!w.Delay("clock",death,1) && death.Due==7);
        w.Advance(2);
        check("independent deaths",w.Get("sender").Alive && !w.Get("courier").Alive);
        w.Advance(3);
        check("late join no pardon",death.State==Phase.Done && !w.Get("sender").Alive);
        check("dead cannot cast",!w.Shield("clock",true) && !w.Delay("clock",death,1));
        w = Street(-1);
        shot = w.Throw("sender","ball","guard",3);
        check("delay deadline and contact",w.Delay("clock",shot,2) && shot.Due==3 && shot.Deadline==5);
        w.Advance(2);
        check("not early",w.Get("guard").Health==2);
        w.Advance(1);
        check("delayed contact",shot.State==Phase.Hit);
        w = Street(-1);
        w.Proclaim(1,3);
        w.Advance(1);
        death = w.Events.First(x=>x.Kind==Kind.Death);
        w.Reset();
        check("reset clears pending",w.Now==0 && w.Round==2 && !w.Events.Any() && !w.Delay("clock",death,1));
        w.Advance(5);
        check("no ghost deaths",w.Get("sender").Alive && w.Get("guard").Alive);
    }
}
