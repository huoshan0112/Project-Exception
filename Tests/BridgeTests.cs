using System;
using System.Linq;
using ProjectException;

static class BridgeTests
{
    static World Replay(string commands)
    {
        var w=Bridge.Start();
        foreach(string cmd in commands.Split(' '))
        {
            if (!Bridge.Act(w,cmd)) throw new Exception(cmd);
            w.Advance(1);
        }
        w.Advance(10-w.Now);
        return w;
    }

    public static void Run(Action<string,bool> check)
    {
        check("bridge no input loses",!Bridge.Won(Replay("wait")));
        check("bridge staying away loses",!Bridge.Won(Replay("swap")));
        var escape=Replay("wait wait wait wait wait wait wait swap swap");
        check("bridge evade and return",Bridge.Won(escape) && escape.Events.First().State==Phase.Miss);
        var share=Replay("wait wait wait wait wait wait wait wait share");
        check("bridge share",Bridge.Won(share) && share.Get("courier").Health==1);
        var defer=Replay("blue");
        check("bridge defer past bell",Bridge.Won(defer) && defer.Events.Last().State==Phase.Locked);
        defer.Advance(3);
        check("post-bell debt persists",!defer.Get("guard").Alive);
    }
}
