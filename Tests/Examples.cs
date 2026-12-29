using System;
using System.Linq;
using ProjectException;

class Tests
{
    static int count;
    static void Check(string label, bool ok)
    {
        if (!ok) throw new Exception(label);
        Console.WriteLine("PASS " + label);
        count++;
    }
    static void Main(string[] args)
    {
        if (args.Length==2 && args[0]=="replay")
        {
            var s=BridgeSession.Replay(System.IO.File.ReadLines(args[1]));
            foreach(string line in s.Log) Console.WriteLine(line);
            Console.WriteLine("t={0} {1}",s.Step,s.Notice);
            return;
        }
        if (args.Length > 0 && args[0] == "transfer") { TransferGame.Play(args.Skip(1).ToArray()); return; }
        if (args.Length > 0 && args[0] == "demo") { SimulationTests.Demo(); return; }
        if (args.Length > 0 && args[0] == "play") { BridgeConsole.Play(args.Skip(1).ToArray()); return; }
        if (args.Length > 0 && (args[0]=="tower" || args[0]=="trace"))
        { TowerGame.Play(args.Skip(1).ToArray(),args[0]=="trace"); return; }
        if (args.Length > 0) throw new ArgumentException("Expected demo, play, transfer, tower or trace");
        var e = new Scope(Method.Throw, Person.A, Person.B);
        var attack = new Rule("reach-now", Slot.Hit, new Scope(Method.Throw, Person.A, Person.Any), true);
        var shield = new Rule("reject", Slot.Hit, new Scope(Method.Flying, Person.Any, Person.B), false);
        var narrow = new Rule("duel", Slot.Hit, new Scope(Method.Throw, Person.A, Person.B), true);
        var world = new Rule("edict", Slot.Hit, new Scope(Method.Flying, Person.Any, Person.Any), false);
        var safe = new Rule("safe", Slot.Damage, shield.Scope, false);
        var tie = new Rule("tie", Slot.Hit, attack.Scope, false);
        Check("incomparable", !attack.Scope.Within(shield.Scope) && !shield.Scope.Within(attack.Scope));
        Check("standoff", Resolver.Decide(Slot.Hit,e,attack,shield)==Verdict.Standoff);
        Check("same scope opposite", Resolver.Decide(Slot.Hit,e,attack,tie)==Verdict.Standoff);
        Check("hit and damage independent", Resolver.Decide(Slot.Hit,e,attack,safe)==Verdict.Require
            && Resolver.Decide(Slot.Damage,e,attack,safe)==Verdict.Forbid);
        Check("specific beats edict", Resolver.Decide(Slot.Hit,e,world,attack)==Verdict.Require);
        Check("default", Resolver.Decide(Slot.Hit,new Scope(Method.Melee,Person.A,Person.B),attack,shield)==Verdict.NoOverride);
        Check("same direction", Resolver.Decide(Slot.Hit,e,attack,new Rule("yes",Slot.Hit,shield.Scope,true))==Verdict.Require);
        Check("shield only", Resolver.Decide(Slot.Hit,new Scope(Method.Launch,Person.A,Person.B),attack,shield)==Verdict.Forbid);
        var three = new[]{attack,shield,narrow};
        foreach(var a in three) foreach(var b in three.Where(x=>x!=a))
        {
            var c = three.Single(x=>x!=a && x!=b);
            Check("order " + a.Id + "/" + b.Id + "/" + c.Id, Resolver.Decide(Slot.Hit,e,a,b,c)==Verdict.Require);
        }
        SimulationTests.Run(Check);
        BoundaryTests.Run(Check);
        BridgeTests.Run(Check);
        SessionTests.Run(Check);
        TransferTests.Run(Check);
        ScopeOracle.Run(Check);
        TowerTests.Run(Check);
        Console.WriteLine(count + " checks passed");
    }
}
