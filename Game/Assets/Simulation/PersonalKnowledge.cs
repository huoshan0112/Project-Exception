using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    // Immutable entries. CivicWeek rebuilds the accessible history from personal chapters.
    internal sealed class Journal<T>
    {
        internal readonly List<T> Entries = new List<T>();
        internal readonly IList<T> Previous;
        internal Journal(Journal<T> retained)
        {
            Previous=Array.AsReadOnly(retained==null ? new T[0] : retained.Entries.ToArray());
        }
    }

    public enum Belief { Unknown, Likely, Unlikely, Contested, Yes, No }

    public sealed class Evidence
    {
        public readonly string Topic, Owner, Origin;
        public readonly bool Value;
        public readonly int Round, Observed, Heard, Expires, Strength;
        public readonly Evidence Parent;
        public string From { get { return Parent==null ? Owner : Parent.Owner; } }

        internal Evidence(string owner,int round,string topic,bool value,int minute,int expiry)
        {
            Owner=Origin=owner;
            Round=round;
            Topic=topic;
            Value=value;
            Observed=Heard=minute;
            Expires=expiry;
            Strength=100;
        }
        internal Evidence(string owner,Evidence parent,int minute,int trust)
        {
            Owner=owner;
            Parent=parent;
            Origin=parent.Origin;
            Round=parent.Round;
            Topic=parent.Topic;
            Value=parent.Value;
            Observed=parent.Observed;
            Expires=parent.Expires;
            Heard=minute;
            Strength=Math.Min(trust,parent.Strength);
        }
    }

    // Queries read one person's ledger only. Never provide the world log to the planner.
    public sealed class PersonalKnowledge
    {
        readonly Journal<Evidence> book;
        public readonly string Owner;
        public readonly int Round;
        public IEnumerable<Evidence> Now { get { return book.Entries.AsReadOnly(); } }
        public IEnumerable<Evidence> Past { get { return book.Previous; } }

        public PersonalKnowledge(string id) : this(id,1,null) { }

        PersonalKnowledge(string id,int round,Journal<Evidence> previous)
        {
            if(String.IsNullOrWhiteSpace(id)) throw new ArgumentException("Missing owner");
            Owner=id;
            Round=round;
            book=new Journal<Evidence>(previous);
        }
        internal PersonalKnowledge WithHistory(IEnumerable<Evidence> past)
        {
            var history=new Journal<Evidence>(null);
            history.Entries.AddRange(past.Where(e=>e.Owner==Owner && e.Round<Round));
            var result=new PersonalKnowledge(Owner,Round,history);
            result.book.Entries.AddRange(Now);
            return result;
        }
        public PersonalKnowledge Next(bool retain)
        {
            return new PersonalKnowledge(Owner,Round+1,retain ? book : null);
        }
        public Evidence Observe(string topic,bool value,int minute,int expiry)
        {
            if(String.IsNullOrWhiteSpace(topic) || minute<0 || expiry<=minute)
                throw new ArgumentException("Invalid observation");
            var entry=new Evidence(Owner,Round,topic,value,minute,expiry);
            book.Entries.Add(entry);
            return entry;
        }
        public Evidence Receive(Evidence message,int minute,int trust)
        {
            if(message==null || message.Round!=Round || minute<message.Heard || trust<0 || trust>100)
                throw new ArgumentException("Invalid relay");
            var entry=new Evidence(Owner,message,minute,trust);
            book.Entries.Add(entry);
            return entry;
        }
        // A later observation retires all older copies from this original witness.
        public int Confidence(string topic,bool value,int minute)
        {
            var visible=book.Entries.Where(x=>x.Topic==topic && x.Heard<=minute);
            int best=0;
            foreach(var origin in visible.GroupBy(x=>x.Origin,StringComparer.Ordinal))
            {
                int latest=origin.Max(e=>e.Observed);
                foreach(var e in origin.Where(e=>e.Observed==latest && e.Expires>minute && e.Value==value))
                    best=Math.Max(best,e.Strength);
            }
            return best;
        }

        // Only firsthand dealings change trust. A bad voucher proves nonpayment, not intent.
        public int TrustFor(string other,int minute)
        {
            string topic="reliability/"+other;
            int score=55;
            foreach(var e in Past.Concat(Now.Where(x=>x.Heard<=minute)))
                if(e.Parent==null && e.Topic==topic) score+=(e.Value ? 16 : -35)/Math.Max(1,Round-e.Round);
            return Math.Min(95,Math.Max(5,score));
        }

        public Belief Read(string topic,int minute)
        {
            // Latest observation per original source supersedes older reports, even after expiry.
            // Repeated copies never vote twice. Equal-time contradictions remain visible.
            var visible=book.Entries.Where(x=>x.Topic==topic && x.Heard<=minute);
            var direct=visible.Where(x=>x.Parent==null).OrderByDescending(x=>x.Observed).FirstOrDefault();
            if(direct!=null && direct.Expires>minute)
            {
                if(visible.Any(x=>x.Parent==null && x.Observed==direct.Observed &&
                    x.Expires>minute && x.Value!=direct.Value)) return Belief.Contested;
                return direct.Value ? Belief.Yes : Belief.No;
            }
            int yes=0,no=0;
            foreach(var source in visible.GroupBy(x=>x.Origin,StringComparer.Ordinal))
            {
                int latest=source.Max(x=>x.Observed);
                var recent=source.Where(x=>x.Observed==latest && x.Expires>minute).ToArray();
                if(recent.Length==0 || source.Key==Owner) continue;
                if(recent.Any(x=>x.Value!=recent[0].Value)) return Belief.Contested;
                int weight=recent.Max(x=>x.Strength);
                if(recent[0].Value) yes+=weight;
                else no+=weight;
            }
            if(yes+no==0) return Belief.Unknown;
            if(yes==no) return Belief.Contested;
            return yes>no ? Belief.Likely : Belief.Unlikely;
        }
    }
}
