using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class World
    {
        readonly HashSet<string> witnesses = new HashSet<string>(StringComparer.Ordinal);
        int banUntil;
        readonly Entity[] initial;
        readonly int length;
        readonly List<Ticket> events = new List<Ticket>();
        readonly List<string> log = new List<string>();
        Dictionary<string,Entity> actors;
        public int Now { get; private set; }
        public int Round { get; private set; }
        public IEnumerable<Ticket> Events { get { return events.AsReadOnly(); } }
        public IEnumerable<string> Log { get { return log.AsReadOnly(); } }

        public World(int length, params Entity[] setup)
        {
            if (length < 2 || length > 1000000) throw new ArgumentOutOfRangeException("length");
            this.length=length;
            initial=setup.Select(x=>x.Copy()).OrderBy(x=>x.Id,StringComparer.Ordinal).ToArray();
            Reset();
        }

        public Entity Get(string id)
        {
            Entity e;
            return id!=null && actors.TryGetValue(id,out e) ? e : null;
        }

        void Trace(Ticket t, string message)
        {
            log.Add(String.Format("R{0} t={1} {2} {3}",Round,Now,
                t==null ? "world" : "#"+t.Id+" "+t.Kind+" "+t.Target,message));
        }

        public void Reset()
        {
            foreach (var t in events.Where(x=>x.Pending)) t.State=Phase.Cancelled;
            events.Clear();
            actors=initial.ToDictionary(x=>x.Id,x=>x.Copy(),StringComparer.Ordinal);
            foreach(var id in witnesses) actors[id].Remembers=true;
            banUntil=0;
            Round++;
            Now=0;
            Trace(null,"round start");
        }

        static bool Live(Entity e) { return e!=null && e.Alive; }
        static bool Human(Entity e) { return Live(e) && !e.Item; }
        static bool Near(Entity a, Entity b) { return Math.Abs((long)a.Position-b.Position)<=5; }
        static bool Can(Entity e, Power power) { return Human(e) && e.Ability==power; }

        Ticket Add(Kind kind, int due, string source, string target, string carrier)
        {
            var t=new Ticket(Round,events.Count+1,kind,due,source,target,carrier);
            events.Add(t);
            Trace(t,"scheduled "+due);
            return t;
        }

        public bool Join(string id, string faction)
        {
            var e=Get(id);
            if (!Human(e) || String.IsNullOrWhiteSpace(faction)) return false;
            e.Faction=faction;
            Trace(null,id+" joined "+faction);
            return true;
        }

        public bool Shield(string id, bool on)
        {
            var e=Get(id);
            if (!Can(e,Power.Reject) || (on && e.Fuel==0) || e.Shielded==on) return false;
            e.Shielded=on;
            Trace(null,id+" reject="+on);
            return true;
        }

        public bool Destroy(string id)
        {
            var e=Get(id);
            if (!Live(e) || !e.Item) return false;
            e.Health=0;
            Trace(null,id+" destroyed");
            return true;
        }

        public bool Swap(string id, string first, string second, Field field)
        {
            var user=Get(id); var a=Get(first); var b=Get(second);
            if (!Can(user,Power.Swap) || a==b || !Live(a) || !Live(b) || !Near(user,a) || !Near(user,b))
                return false;
            if (field==Field.Position)
            {
                int old=a.Position; a.Position=b.Position; b.Position=old;
            }
            else if (field==Field.Health && Human(a) && Human(b))
            {
                int old=a.Health; a.Health=b.Health; b.Health=old;
            }
            else return false;
            Trace(null,id+" swapped "+field+" "+first+" <-> "+second);
            return true;
        }

        public bool Delay(string id, Ticket t, int ticks)
        {
            var e=Get(id);
            if (!Can(e,Power.Delay) || t==null || t.Round!=Round || !events.Contains(t)
                || t.State!=Phase.Waiting || t.Due<=Now || t.Kind==Kind.Census || t.Debtor!=null
                || ticks<1 || ticks>5 || t.Deadline+ticks>=length || !Human(Get(t.Target))
                || !Near(e,Get(t.Target)) || events.Any(x=>x.Pending && x.Debtor==id)) return false;
            t.Due+=ticks;
            t.Deadline+=ticks;
            t.Debtor=id;
            Trace(t,"delayed by "+id+" until "+t.Due+" deadline "+t.Deadline);
            return true;
        }

        public bool BanFlights(int until)
        {
            if (until<=Now+1 || until>length || banUntil>Now) return false;
            banUntil=until;
            Trace(null,"flight ban until "+until+" exclusive");
            return true;
        }

        // One census in a round. Membership is sampled once, not at execution.
        public bool Proclaim(int at, int grace)
        {
            if (at<=Now || at>=length || grace<1 || grace>=length-at || events.Any(t=>t.Kind==Kind.Census))
                return false;
            Add(Kind.Census,at,null,null,null).Grace=grace;
            return true;
        }

        void Census(Ticket t)
        {
            t.State=Phase.Done;
            Trace(t,"membership checked");
            foreach(var seed in initial)
            {
                var e=Get(seed.Id);
                if (Human(e) && e.Faction==null) Add(Kind.Death,Now+t.Grace,null,e.Id,null);
            }
        }

        public void Advance(int ticks)
        {
            if (ticks<0) throw new ArgumentOutOfRangeException("ticks");
            for (int i=0; i<ticks; i++)
            {
                if (++Now==length) { Reset(); continue; }
                // Freeze the work list. New events must be due in a later tick.
                var due=events.Where(t=>t.Pending && t.Due<=Now).ToArray();
                foreach(var t in due.Where(t=>t.Kind==Kind.Census)) Census(t);
                foreach(var t in due.Where(t=>t.Kind==Kind.Death))
                {
                    var e=Get(t.Target);
                    t.State=Human(e) ? Phase.Done : Phase.Cancelled;
                    e.Health=0; e.Shielded=false;
                    Trace(t,t.State.ToString());
                }
                CancelInvalidContacts();
                Contacts(due.Where(t=>t.Pending && t.Kind==Kind.Contact).ToArray());
                // Simultaneous hits can also invalidate a later promise in this tick.
                CancelInvalidContacts();
            }
        }

        void CancelInvalidContacts()
        {
            foreach(var t in events.Where(t=>t.Pending && t.Kind==Kind.Contact
                && (!Human(Get(t.Target)) || !Live(Get(t.Carrier)))))
            {
                t.State=Phase.Cancelled;
                Trace(t,"cancelled missing participant");
            }
        }
    }
}
