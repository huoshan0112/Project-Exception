using System;
using System.Linq;
using ProjectException;

static class SessionTests
{
    public static void Run(Action<string,bool> check)
    {
        var preview=new BridgeSession();
        var selected=preview.Select("swap");
        var start=preview.Log.ToArray();
        var blocked=preview.Preview(Clearance.Occupied);
        check("blocked preview",blocked.Step==0 && blocked.Notice.Contains("占用"));
        var moved=preview.Preview(Clearance.Safe);
        check("preview isolated",moved.Guard.Position==5 && preview.Guard.Position==3 &&
            preview.Step==0 && preview.Pending==selected && preview.Log.SequenceEqual(start) && preview.Trace.Count==0);
        check("preview not a reservation",!preview.Confirm(selected,Clearance.Hidden) && preview.Step==0);
        preview.Select("blue");
        check("delay preview",preview.Preview(Clearance.Safe).Balls.Last().Due==4 && preview.Balls.Last().Due==1);
        preview.Confirm(preview.Pending,Clearance.Safe);
        preview.Select("red");
        check("preview retains debt",preview.Preview(Clearance.Safe).Step==1);
        preview.Cancel();
        check("cancel clears preview",preview.Preview(Clearance.Safe)==null);
        preview.Restart();
        preview.Select("swap");
        check("reset clears preview history",preview.Preview(Clearance.Safe).Step==1);
        var walk=new NightBridge.BridgeView();
        walk.Look(Math.PI/2);
        walk.Move(0,1,0,.05);
        check("camera relative motion",walk.X>.19 && Math.Abs(walk.Z+5)<.001);
        walk.Reset();
        for(int k=0;k<17;k++) walk.Move(-1,0,0,.05);
        for(int k=0;k<45;k++) walk.Move(0,1,0,.05);
        check("crew volume",walk.Z<=NightBridge.BridgeView.CrewZ-.65 && walk.Z>-.55);
        var run=new BridgeSession();
        run.Confirm(run.Select("swap"),Clearance.Occupied);
        run.Confirm(run.Select("blue"),Clearance.Safe);
        run.Confirm(run.Select("red"),Clearance.Safe);
        for(int i=1;i<10;i++) run.Confirm(run.Select("wait"),Clearance.Safe);
        var data=run.Export();
        var copy=BridgeSession.Replay(data);
        check("replay mixed attempts",copy.Log.SequenceEqual(run.Log) && copy.Won && copy.Export().SequenceEqual(data));
        check("empty replay",BridgeSession.Replay(new BridgeSession().Export()).Step==0);
        foreach(string invalid in new[]{"","bridge/2","0 swap Safe rejected","1 wait Safe accepted","0 swap 8 rejected","0 other Safe accepted"})
        {
            bool rejected=false;
            try { BridgeSession.Replay(new[]{"bridge/1",invalid}); }
            catch(FormatException) { rejected=true; }
            check("reject invalid replay row "+invalid,rejected);
        }
        var view=new NightBridge.BridgeView();
        var debt=new NightBridge.BridgeView();
        for(int j=0;j<10;j++) { debt.Pick(j==0?4:0); debt.Commit(debt.Probe()); }
        check("debt at bell explained",debt.Session.Won && debt.Hint.Contains("危险"));
        view.Pick(1);
        for(int i=0;i<11;i++) view.Move(-1,0,0,.05);
        for(int i=0;i<21;i++) view.Move(0,1,0,.05);
        check("selection rechecks occupied destination",view.Probe()==Clearance.Occupied &&
            !view.Commit(view.Probe()) && view.Session.Step==0);
        for(int i=0;i<30;i++) view.Move(0,1,0,.05);
        check("post collision",view.Z<=-.70);
        view.Reset();
        for(int i=0;i<100;i++) view.Move(1,0,0,.05);
        check("rail collision",view.X<=4.5 && view.X>4);
        view.Reset();
        check("initial view clear",view.Probe()==Clearance.Safe && view.Index==-1);
        for(int i=0;i<7;i++) { view.Pick(0); view.Commit(view.Probe()); }
        view.Pick(1); view.Commit(view.Probe());
        check("miss explained",view.Session.Notice.Contains("原落点") && view.Session.Guard.Health==2);
        view.Reset();
        check("new view restored",view.Session.Trace.Count==0 && view.Session.Guard.Position==3);
        var s=new BridgeSession();
        var old=s.Select("swap");
        s.Restart();
        check("stale preview", !s.Confirm(old,Clearance.Safe) && s.Step==0);
        foreach(Clearance c in new[]{Clearance.NoFloor,Clearance.Hidden,Clearance.Occupied,Clearance.Unknown})
        {
            var a=s.Select("swap");
            check("abort "+c,!s.Confirm(a,c) && s.Step==0 && s.Guard.Position==3 && s.Box.Position==5);
            check("consume failed preview "+c,!s.Confirm(a,Clearance.Safe));
        }
        var cancel=s.Select("swap"); s.Cancel();
        check("cancel",!s.Confirm(cancel,Clearance.Safe));
        var same=s.Select("wait"); var next=s.Select("wait");
        check("superseded",!s.Confirm(same,Clearance.Safe) && s.Confirm(next,Clearance.Safe));
        check("once",!s.Confirm(next,Clearance.Safe) && s.Step==1);
        check("late delay", !s.Confirm(s.Select("red"),Clearance.Safe) && s.Step==1);
        check("invalid", !s.Confirm(s.Select("oops"),Clearance.Safe) && s.Step==1);
        s.Restart();
        check("reset trace",s.Trace.Count==0 && s.Step==0);
        foreach(string path in new[]{"wait","swap","blue","red","off","wait wait wait wait wait wait wait swap swap","wait wait wait wait wait wait wait wait share"})
        {
            s.Restart();
            var w=Bridge.Start();
            var keys=path.Split(' ');
            for(int i=0;i<10;i++)
            {
                string cmd=i<keys.Length ? keys[i] : "wait";
                if(!Bridge.Act(w,cmd) || !s.Confirm(s.Select(cmd),Clearance.Safe)) throw new Exception(cmd);
                w.Advance(1);
                if(!s.Log.SequenceEqual(w.Log)) throw new Exception("trace mismatch "+cmd);
            }
            check("same as console "+path,s.End && s.Won==Bridge.Won(w) && s.Trace.Count==10);
            check("stop at bell "+path,!s.Confirm(s.Select("wait"),Clearance.Safe) && s.Step==10);
        }
    }
}
