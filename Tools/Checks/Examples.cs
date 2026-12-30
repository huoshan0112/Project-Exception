using System;
using System.Linq;
using ProjectException;

class Tests
{
    static int count;
    static void Check(string label, bool ok)
    {
        if (!ok) { Console.WriteLine("FAIL "+label); throw new Exception(label); }
        Console.WriteLine("PASS " + label);
        count++;
    }
    static void Main(string[] args)
    {
        if(args.Length==1 && args[0]=="last-train") { TrainChecks.Play();return; }
        if(args.Length==1 && args[0]=="train")
        {
            try { TrainChecks.Run(Check,true); }
            catch(Exception failure) { Console.WriteLine("FAIL "+failure.Message+" "+failure.StackTrace); Environment.ExitCode=1; }
            return;
        }
        if(args.Length==1 && args[0]=="canon") { CivicWeek.CanonChecks(Check,true); return; }
        if (args.Length==2 && args[0]=="replay")
        {
            var s=BridgeSession.Replay(System.IO.File.ReadLines(args[1]));
            foreach(string line in s.Log) Console.WriteLine(line);
            Console.WriteLine("t={0} {1}",s.Step,s.Notice);
            return;
        }
        if (args.Length==1 && args[0]=="intrigue-report") { IntrigueTests.Report(); return; }
        if (args.Length==1 && args[0]=="district-report") { DistrictTests.Report(); return; }
        if (args.Length==1 && args[0]=="loop-report") { LoopTests.Report(); return; }
        if (args.Length==1 && args[0]=="campaign-report") { CampaignTests.Report(); return; }
        if (args.Length==1 && args[0]=="event-report") { ErrandTests.Report(); return; }
        if (args.Length==1 && args[0]=="ferry-report") { FerryMindTests.Report(); return; }
        if (args.Length==1 && args[0]=="cast-report") { ConcourseTests.Report(); return; }
        if (args.Length==1 && args[0]=="aid-report") { CoalitionTests.Report(); return; }
        if (args.Length==1 && args[0]=="week-report") { WeekTests.Report(); return; }
        if (args.Length==1 && args[0]=="motives-report") { MotiveTests.Report(); return; }
        if (args.Length==1 && args[0]=="social-report") { SocialTests.Report(); return; }
        if (args.Length==1 && args[0]=="belief-report") { BeliefTests.Report(); return; }
        if (args.Length==1 && args[0]=="awakening-report") { AwakeningTests.Report(); return; }
        if (args.Length==1 && args[0]=="cycle-report") { CycleTests.Report(); return; }
        if (args.Length==1 && args[0]=="inner-report") { InnerTests.Report(); return; }
        if (args.Length > 0) throw new ArgumentException("Expected no arguments or replay <file> or intrigue-report or district-report or loop-report or campaign-report or event-report or ferry-report or cast-report or aid-report or week-report or motives-report or social-report or belief-report or inner-report");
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
        SnapshotChecks.Run(Check);
        ResourceChecks.Run(Check);
        ClockChecks.Run(Check);
        CivicWeek.Campaign.ShiftChecks(Check);
        CivicWeek.Campaign.ExchangeChecks(Check);
        SimulationTests.Run(Check);
        BoundaryTests.Run(Check);
        BridgeTests.Run(Check);
        SessionTests.Run(Check);
        TransferTests.Run(Check);
        ErrandTests.Run(Check);
        CampaignTests.Run(Check);
        LoopTests.Run(Check);
        DistrictTests.RunTests(Check);
        IntrigueTests.CheckAll(Check);
        ScopeOracle.Run(Check);
        TowerTests.Run(Check);
        FerryMindTests.Run(Check);
        MemoryTests.Run(Check);
        VoiceTests.Run(Check);
        ConcourseTests.Run(Check);
        CoalitionTests.Run(Check);
        WeekTests.Run(Check);
        MotiveTests.Run(Check);
        SocialTests.Run(Check);
        BeliefTests.Run(Check);
        InnerTests.Run(Check);
        CycleTests.Run(Check);
        AwakeningTests.Run(Check);
        Console.WriteLine(count + " checks passed");
    }
}
