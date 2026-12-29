using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class World
    {
        public Ticket Throw(string id, string carrier, string target, int deadline)
        {
            var a=Get(id); var b=Get(target); var item=Get(carrier);
            if (!Human(a) || !Human(b) || a==b || !Live(item) || !item.Item || !Near(a,item)
                || deadline<1 || deadline>=length-Now || events.Any(x=>x.Pending && x.Carrier==carrier))
                return null;
            // The ball is parked at the original contact site in this discrete model.
            item.Position=b.Position;
            var t=Add(Kind.Contact,Now+1,id,target,carrier);
            t.Deadline=Now+deadline;
            Trace(t,id+" threw "+carrier+" deadline "+t.Deadline);
            return t;
        }

        void Contacts(Ticket[] due)
        {
            // Charge per maintained shield, not per projectile. A lost carrier cannot incur upkeep.
            var guards=due.Where(t=>t.State==Phase.Locked && Human(Get(t.Target))
                && Live(Get(t.Carrier))).Select(t=>Get(t.Target)).Distinct().ToArray();
            foreach(var g in guards.Where(x=>x.Shielded && x.Fuel>0))
            {
                g.Fuel--;
                if (g.Fuel==0) g.Shielded=false;
                Trace(null,g.Id+" fuel "+g.Fuel);
            }
            // All simultaneous contacts see the same living targets.
            var hits=new List<Entity>();
            foreach(var t in due)
            {
                var target=Get(t.Target);
                if (!Human(target) || !Live(Get(t.Carrier)))
                {
                    t.State=Phase.Cancelled;
                    Trace(t,"cancelled missing participant");
                    continue;
                }
                DecideContact(t,target);
                if (t.State==Phase.Hit) hits.Add(target);
            }
            foreach(var group in hits.GroupBy(e=>e))
            {
                Entity e=group.Key;
                e.Health=Math.Max(0,e.Health-group.Count());
                if (!e.Alive) e.Shielded=false;
                Trace(null,e.Id+" health "+e.Health);
            }
        }

        void DecideContact(Ticket t, Entity target)
        {
            bool natural=Get(t.Carrier).Position==target.Position;
            bool reach=Get(t.Source).Ability==Power.Reach;
            var claims=new List<Claim>();
            if (Now<banUntil) claims.Add(new Claim(null,null,Method.Flying,false));
            if (target.Shielded) claims.Add(new Claim(null,t.Target,Method.Flying,false));
            if (reach && Now>=t.Deadline) claims.Add(new Claim(t.Source,null,Method.Throw,true));
            var point=new Claim(t.Source,t.Target,Method.Throw,true);
            var verdict=Resolver.Resolve(claims.Where(c=>c.Covers(point)).ToArray(),
                (a,b)=>b.Covers(a) && !a.Covers(b), c=>c.Require);
            if (verdict==Verdict.Standoff)
            {
                if (t.State!=Phase.Locked)
                {
                    t.LockAt=Now;
                    t.State=Phase.Locked;
                    Trace(t,"locked: Reach vs Reject");
                }
                int age=Now-t.LockAt;
                if (age==3) Trace(t,"crack");
                if (age<6) return;
                witnesses.Add(t.Target);
                Trace(t,"anomaly: natural result");
                verdict=Verdict.NoOverride;
            }
            bool hit=verdict==Verdict.Require || (verdict==Verdict.NoOverride && natural);
            if (!hit && reach && Now<t.Deadline)
            {
                if (Now==t.Due) Trace(t,"promise pending");
                return;
            }
            t.State=hit ? Phase.Hit : Phase.Miss;
            Trace(t,t.State+" via "+verdict);
        }
    }
}
