using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    // Small off-screen planning exercise, independent of the anonymous seat ledger.
    // The planner receives no world flags, other minds or execution results in advance.
    public sealed partial class Concourse
    {
        sealed class Actor
        {
            internal Agenda Profile;
            internal PersonalKnowledge Memory;
            internal Zone At;
        }

        readonly SortedDictionary<string,Actor> team=new SortedDictionary<string,Actor>(StringComparer.Ordinal);
        readonly List<string> trace=new List<string>();
        readonly PersonalKnowledge player;
        bool personHere=true, blocked;
        public int Minute { get; private set; }
        public bool Helped { get; private set; }
        public int Attended { get { return team.Values.Count(a=>a.Memory.Read(StationPlanner.Personal,Minute)==Belief.Yes); } }
        public IEnumerable<string> Trace { get { return trace.AsReadOnly(); } }

        public Concourse() : this(VoiceBook.Cast) { }
        public Concourse(IEnumerable<string> cast) : this(cast,null,new string[0]) { }
        Concourse(IEnumerable<string> cast,Concourse old,string[] anchors)
        {
            player=old==null ? new PersonalKnowledge("player") : old.player.Next(false);
            foreach(var id in cast)
            {
                var profile=Agenda.Cast.Single(x=>x.Id==id);
                team.Add(id,new Actor { Profile=profile, At=Zone.Hall,
                    Memory=old==null ? new PersonalKnowledge(id) : old.team[id].Memory.Next(anchors.Contains(id)) });
            }
            if(team.Count!=Agenda.Cast.Length) throw new ArgumentException("Expected the full cast");
        }

        public Concourse Next(params string[] anchors)
        {
            if(Minute!=9 || anchors.Any(id=>!team.ContainsKey(id))) throw new InvalidOperationException();
            var next=new Concourse(team.Keys,this,anchors);
            if(coordinating) next.Organize(initialCrowd);
            return next;
        }
        public Zone Location(string id) { return team[id].At; }
        public Belief Knows(string id) { return team[id].Memory.Read(StationPlanner.Need,Minute); }
        public StationPlan Decide(string id)
        {
            var a=team[id];
            if(coordinating) return Coordinate(a);
            return StationPlanner.Choose(a.Profile,a.Memory,a.At,Minute);
        }
        public void BlockPassage() { blocked=true; }
        public void Leave() { personHere=false; }

        // A missing ticket holder is a lead, not proof that the person is at the side gate.
        // This bounded interaction accepts only an explicit absence report at the initial briefing.
        public Performance Brief(string id,string line,Bond relation,VoiceBook book)
        {
            if(Minute!=0 || FerryDialogue.Parse(line)!=FerrySpeech.ReportAbsent) return null;
            var reply=book.Get(id,Cue.Lead,relation);
            Message(id,true,relation);
            return reply;
        }

        public IEnumerable<Evidence> Recall(string id,bool previous)
        {
            return previous ? team[id].Memory.Past : team[id].Memory.Now;
        }

        public void Message(string id,bool waiting,Bond relation)
        {
            var to=team[id];
            var report=player.Observe(StationPlanner.Need,waiting,Minute,Minute+5);
            to.Memory.Receive(report,Minute,relation==Bond.Close ? 90 : relation==Bond.Wary ? 30 : 60);
        }
        // Accepted commitments and revocations are explicit fixture inputs.
        public void Promise(string id) { team[id].Memory.Observe(StationPlanner.Pact,true,Minute,10); }
        public void Withdraw(string id)
        {
            if(Minute>=9) throw new InvalidOperationException();
            team[id].Memory.Observe("shift/revoked",true,Minute,10);
            if(coordinating) Revoke(id);
        }

        public void Run(int until)
        {
            if(until<Minute || until>9) throw new ArgumentOutOfRangeException("until");
            while(Minute<until) Tick();
        }

        public void Tick()
        {
            if(Minute>=9) throw new InvalidOperationException("End of scene");
            var batch=team.Keys.ToDictionary(id=>id,id=>Decide(id));
            var deliveries=new List<Action>();
            var meeting=new List<Actor>();
            Minute++;
            foreach(var pair in team)
            {
                var actor=pair.Value;
                var mind=actor.Memory;
                var plan=batch[pair.Key];
                var step=plan.First;
                string note="";
                bool succeeded=true;
                switch(step)
                {
                    case TaskStep.ToHall:
                    case TaskStep.ToDesk:
                    case TaskStep.ToSide:
                    case TaskStep.ToPier:
                        Zone dest=step==TaskStep.ToHall?Zone.Hall:step==TaskStep.ToDesk?Zone.Desk:
                            step==TaskStep.ToPier?Zone.Pier:Zone.Side;
                        if(blocked && ((actor.At==Zone.Hall && dest==Zone.Side) ||
                            (actor.At==Zone.Side && dest==Zone.Hall)))
                        {
                            mind.Observe(StationPlanner.Block,true,Minute,10);
                            succeeded=false;
                            note="遇阻，原地停留";
                        }
                        else actor.At=dest;
                        break;
                    case TaskStep.Verify:
                        mind.Observe(StationPlanner.Need,personHere,Minute,Minute+4);
                        note=personHere?"看见有人在等":"现场无人";
                        break;
                    case TaskStep.Call:
                        var source=mind.Now.Last(e=>e.Topic==StationPlanner.Need && e.Parent==null);
                        var contact=team[actor.Profile.Partner];
                        int credibility=coordinating ? contact.Memory.TrustFor(actor.Profile.Id,Minute-1) : 85;
                        deliveries.Add(()=>contact.Memory.Receive(source,Minute,credibility));
                        mind.Observe(StationPlanner.Called,true,Minute,10);
                        note="转告 "+contact.Profile.Id;
                        break;
                    case TaskStep.Meet:
                        if(actor.At!=Zone.Side || Minute>StationPlanner.LastMeet)
                            throw new InvalidOperationException("Invalid rendezvous");
                        if(personHere) meeting.Add(actor);
                        else
                        {
                            mind.Observe(StationPlanner.Need,false,Minute,Minute+4);
                            succeeded=false;
                            note="人已离开";
                        }
                        break;
                    case TaskStep.Attend:
                        mind.Observe(StationPlanner.Personal,true,Minute,10);
                        note=actor.Profile.Errand;
                        break;
                }
                // The actor keeps only its own action and outcome, never the omniscient trace.
                if(step!=TaskStep.Count && step!=TaskStep.Rehearse)
                {
                    held.Remove(pair.Key);
                    mind.Observe("action/"+step,succeeded,Minute,10);
                }
                trace.Add(Minute+" "+pair.Key+" "+step+" "+note+" | "+plan.Summary);
            }
            if(coordinating) ApplyCoordination(batch);
            foreach(var deliver in deliveries) deliver();
            if(meeting.Count!=0)
            {
                Helped=true;
                personHere=false;
                trace.Add(Minute+" 接到人 "+String.Join("+",meeting.Select(x=>x.Profile.Id)));
                foreach(var a in meeting)
                    a.Memory.Observe(StationPlanner.Need,false,Minute,10);
            }
            if(coordinating) CloseDeals(meeting);
            // The station announces the final count to everyone. It discloses no individual plans.
            if(Minute==9)
                foreach(var a in team.Values)
                    a.Memory.Observe(StationPlanner.Miss,!Helped && personHere,Minute,10);
        }
    }
}
