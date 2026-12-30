using System;
using System.Linq;
using ProjectException;

static class BoundaryTests
{
    static World Lane(int fuel)
    {
        return new World(20,
            new Entity("a",Power.Reach,0), new Entity("b",Power.Reject,4,fuel),
            new Entity("c",Power.Delay,1), new Entity("d",Power.Swap,2),
            new Entity("far",Power.None,8), new Entity("near",Power.None,3),
            new Entity("x",Power.None,0,0,true),new Entity("y",Power.None,0,0,true));
    }

    public static void Run(Action<string,bool> check)
    {
        var w=Lane(3);
        w.Shield("b",true);
        var x=w.Throw("a","x","b",1);
        var y=w.Throw("a","y","b",1);
        w.Advance(3);
        check("per shield not per ball",w.Get("b").Fuel==1 && x.State==Phase.Locked && y.State==Phase.Locked);
        w.Advance(1);
        check("simultaneous lethal contacts",!w.Get("b").Alive && x.State==Phase.Hit && y.State==Phase.Hit);
        check("dead target rejected",w.Throw("a","x","b",1)==null);
        w=Lane(-1);
        check("out of range",!w.Swap("d","near","far",Field.Position) && w.Get("near").Position==3 && w.Get("far").Position==8);
        check("unknown property",!w.Swap("d","near","b",(Field)42));
        check("reject self throw",w.Throw("a","x","a",1)==null);
        check("reject invalid times",!w.Proclaim(0,1) && !w.Proclaim(1,19) && w.Throw("a","x","b",20)==null);
        w.Throw("a","x","b",1);
        w.Advance(1);
        check("health swap",w.Swap("d","b","near",Field.Health) && w.Get("near").Health==1 && w.Get("b").Health==2);
        w=Lane(-1);
        w.Proclaim(1,2);
        check("law single",!w.Proclaim(5,2) && !w.Delay("c",w.Events.Single(),1));
        w.Advance(1);
        var death=w.Events.Single(t=>t.Target=="a");
        var other=w.Events.Single(t=>t.Target=="b");
        check("debt bounds",!w.Delay("c",death,0) && !w.Delay("c",death,6) && death.Due==3);
        check("one debt",w.Delay("c",death,2) && !w.Delay("c",other,1));
        w.Advance(4);
        check("obligation after caster death",death.State==Phase.Done && !w.Get("a").Alive);
        w=Lane(-1);
        x=w.Throw("a","x","b",18);
        check("no cross-round delay",!w.Delay("c",x,2) && x.Due==1);
        check("foreign ticket",!Lane(-1).Delay("c",x,1));
        w.Shield("b",true);
        w.Advance(18);
        check("cannot delay lock",!w.Delay("c",x,1) && x.State==Phase.Locked);
        w.Advance(2);
        check("round expiry",x.State==Phase.Cancelled && w.Now==0 && !w.Events.Any() && !w.Get("b").Shielded);
        w=Lane(-1);
        w.Shield("b",true);
        x=w.Throw("a","x","b",2);
        w.Proclaim(1,3);
        w.Join("a","watch");
        w.Advance(4);
        check("death before contact",x.State==Phase.Cancelled && !w.Get("b").Alive);
        w=Lane(-1);
        w.Shield("b",true);
        x=w.Throw("a","x","b",1);
        w.Advance(7);
        check("timeout hit and memory seed",x.State==Phase.Hit && w.Get("b").Health==1 && !w.Get("b").Remembers);
        w.Reset();
        check("production witness cannot retain",!w.Get("b").Remembers && w.Get("b").Health==2);
        w=Lane(-1);
        w.LegacyWitness=true;
        w.Shield("b",true);
        x=w.Throw("a","x","b",1);
        w.Advance(7);
        w.Reset();
        check("only witness remembers",w.Get("b").Remembers && !w.Get("a").Remembers && w.Get("b").Health==2);
        w=Lane(-1);
        w.BanFlights(6);
        x=w.Throw("a","x","b",3);
        y=w.Throw("c","y","near",2);
        w.Advance(1);
        check("edict blocks ordinary throw",y.State==Phase.Miss && x.State==Phase.Waiting);
        w.Advance(2);
        check("specific over edict",x.State==Phase.Hit);
        w.Advance(3);
        y=w.Throw("c","y","near",1);
        w.Advance(1);
        check("edict expired",y.State==Phase.Hit);
        w=Lane(-1);
        x=w.Throw("a","x","b",2);
        w.Delay("c",x,3);
        w.Destroy("x");
        w.Advance(1);
        check("cancel before deferred due",x.State==Phase.Cancelled);
        y=w.Throw("a","y","b",1);
        check("released debt",w.Delay("c",y,2));
        w=Lane(-1);
        w.Shield("b",true);
        x=w.Throw("a","x","b",1);
        w.Advance(1);
        w.Shield("b",false);
        w.Advance(1);
        check("interrupt lock",x.State==Phase.Hit && !w.Log.Any(s=>s.Contains("anomaly")));
        w=Lane(-1);
        w.Throw("a","x","b",1);
        w.Advance(1);
        x=w.Throw("a","x","b",1);
        y=w.Throw("a","y","b",1);
        w.Delay("c",y,2);
        w.Advance(1);
        check("death releases later contact within tick",x.State==Phase.Hit && y.State==Phase.Cancelled);
        Sweep(check);
    }

    static void Sweep(Action<string,bool> check)
    {
        int cases=0;
        for (int fuel=-1; fuel<=7; fuel++)
        for (int deadline=1; deadline<=5; deadline++)
        for (int delay=0; delay<=3; delay++)
        for (int swap=0; swap<=1; swap++)
        {
            var a=Lane(fuel); var b=Lane(fuel);
            foreach(var w in new[]{a,b})
            {
                w.Shield("b",true);
                var ticket=w.Throw("a","x","b",deadline);
                if (delay>0 && !w.Delay("c",ticket,delay)) throw new Exception("delay rejected");
                if (swap==1) w.Swap("d","b","near",Field.Position);
            }
            a.Advance(15);
            for (int i=0;i<15;i++) b.Advance(1);
            bool timeout=fuel==-1 || fuel>6;
            bool hit=swap==0 || !timeout;
            if (!a.Log.SequenceEqual(b.Log) || a.Get("b").Health!=(hit?1:2)
                || a.Events.Single().State!=(hit?Phase.Hit:Phase.Miss)
                || a.Log.Count(s=>s.Contains("anomaly"))!=(timeout?1:0))
                throw new Exception(String.Format("sweep fuel={0} deadline={1} delay={2} swap={3}",fuel,deadline,delay,swap));
            cases++;
        }
        check(cases+" timing combinations and replay equivalence",cases==360);
    }
}

namespace ProjectException
{
    public sealed partial class World
    {
        internal bool LegacyWitness;
        string historicalWitness;
        partial void RecordHistoricalContact(string id) { if(LegacyWitness) historicalWitness=id; }
        partial void RestoreHistoricalContact() { if(historicalWitness!=null) actors[historicalWitness].Remembers=true; }
    }
}
