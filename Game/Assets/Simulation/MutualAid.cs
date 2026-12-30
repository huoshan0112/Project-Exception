using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    public enum DealState { Offered, Declined, Active, Kept, Broken, Expired, Cancelled }
    public enum Disclosure { Ask, Pledge, Mistake, Bluff }

    // Audit only. NPCs receive the offer and the settlement, never the hidden intent.
    public sealed class AidDeal
    {
        public readonly string Sender, Helper;
        public readonly int OfferedAt;
        public readonly bool BelievedValid;
        public readonly Disclosure Audit;
        public bool PromisesPass { get { return Audit!=Disclosure.Ask; } }
        public DealState State { get; internal set; }
        public bool Paid { get; internal set; }
        public string Reason { get; internal set; }
        internal AidDeal(string sender,string helper,int at,bool belief,Disclosure audit)
        {
            Sender=sender; Helper=helper; OfferedAt=at; BelievedValid=belief; Audit=audit;
            State=DealState.Offered;
        }
    }

    internal enum Talent { None, Count, Rehearse, Ensemble }

    internal sealed class Disposition
    {
        internal readonly int Candor, Caution, Solidarity;
        internal readonly Talent Ability;
        internal Disposition(int candor,int caution,int solidarity,Talent ability=Talent.None)
        { Candor=candor; Caution=caution; Solidarity=solidarity; Ability=ability; }

        static readonly Dictionary<string,Disposition> traits=new Dictionary<string,Disposition> {
            {"luo", new Disposition(75,28,78)},
            {"liang",new Disposition(95,74,70,Talent.Count)},
            {"ji",new Disposition(36,85,38)},
            {"shen",new Disposition(85,35,80,Talent.Ensemble)},
            {"xu",new Disposition(96,80,65)},
            {"tang",new Disposition(56,72,45)},
            {"lu",new Disposition(31,45,51,Talent.Rehearse)}
        };
        internal static Disposition Of(string id) { return traits[id]; }
    }

    // Optional protocol over the existing station clock. The return pass extends one
    // appointment; it never proves who is at the gate and cannot bypass verification.
    public sealed partial class Concourse
    {
        readonly List<AidDeal> deals=new List<AidDeal>();
        readonly Dictionary<string,int> appointments=new Dictionary<string,int>();
        readonly HashSet<string> passes=new HashSet<string>();
        readonly HashSet<string> interrupted=new HashSet<string>();
        bool coordinating;
        int initialCrowd, crowd;
        public int? Net { get; private set; }
        public string Prediction { get; private set; }
        public IEnumerable<AidDeal> Deals { get { return deals.AsReadOnly(); } }

        public void Organize(int count)
        {
            if(Minute!=0 || coordinating || count<0) throw new InvalidOperationException();
            coordinating=true;
            crowd=initialCrowd=count;
            foreach(var id in team.Keys) appointments[id]=9;
        }

        public void Crowd(int count)
        {
            if(!coordinating || count<0) throw new ArgumentException();
            crowd=count;
        }

        public void Interrupt(string id)
        {
            if(!coordinating || !team.ContainsKey(id)) throw new ArgumentException();
            interrupted.Add(id);
        }

        public void Appointment(string id,int due)
        {
            if(!coordinating || Minute!=0 || due<1 || due>9 || !team.ContainsKey(id))
                throw new ArgumentException();
            appointments[id]=due;
        }

        readonly Dictionary<string,int> stakes=new Dictionary<string,int>();

        // A private change of circumstances, never an instruction to break the deal.
        public void Demand(string id,int due,int importance)
        {
            if(!coordinating || due<=Minute || due>9 || importance<0 || importance>100 ||
                !team.ContainsKey(id)) throw new ArgumentException();
            stakes[id]=importance;
            appointments[id]=due;
            team[id].Memory.Observe("appointment/changed",true,Minute,due+1);
        }

        public void IssuePass(string id,bool valid)
        {
            if(!coordinating || Minute!=0 || !team.ContainsKey(id) || team[id].Memory.Now.Any(e=>e.Topic=="pass"))
                throw new ArgumentException();
            if(valid) passes.Add(id);
            // The paper looks genuine. Only the station can verify it.
            team[id].Memory.Observe("pass",true,Minute,10);
        }

        public int Trust(string who,string other) { return team[who].Memory.TrustFor(other,Minute); }

        AidDeal ActiveFor(string id)
        {
            return deals.FirstOrDefault(d=>d.State==DealState.Active && (d.Helper==id || d.Sender==id));
        }

        // Chooses from publicly known roles and remembered conduct, not another mind's plans.
        string Partner(Actor actor,int time)
        {
            return Agenda.Cast.Where(p=>p.Id!=actor.Profile.Id)
                .OrderByDescending(p=>p.Meet+actor.Memory.TrustFor(p.Id,time)+
                    (actor.Profile.Partner==p.Id ? 18 : 0))
                .ThenBy(p=>p.Id,StringComparer.Ordinal).First().Id;
        }

        StationPlan Coordinate(Actor a)
        {
            string id=a.Profile.Id;
            var mind=a.Memory;
            var traits=Disposition.Of(id);
            var pact=ActiveFor(id);
            int importance;
            if(pact!=null && pact.Helper==id && stakes.TryGetValue(id,out importance) &&
                mind.Read(StationPlanner.Personal,Minute)!=Belief.Yes && appointments[id]<=Minute+3)
            {
                int cost=traits.Solidarity+traits.Candor/2+mind.TrustFor(pact.Sender,Minute)/3;
                int benefit=a.Profile.Duty+importance;
                var solo=StationPlanner.Choose(a.Profile,mind,a.At,Minute+1,appointments[id],true,true);
                if(benefit>cost && solo.Route.Last()==TaskStep.Attend)
                    return new StationPlan(TaskStep.ExitPact,"私事提前，放弃接应 "+benefit+" 对守约 "+cost);
            }
            bool outgoing=deals.Any(x=>x.Sender==id && x.State==DealState.Offered);
            bool incoming=deals.Any(x=>x.Helper==id && x.State==DealState.Offered);
            if(incoming && !outgoing && pact==null)
                return new StationPlan(TaskStep.Answer,"比较报酬、时间、可信度与个人安排");
            if(outgoing)
            {
                // While the request is in flight, advance the personal errand without
                // treating the other party as committed or collecting their reward.
                var routeToDuty=StationPlanner.Choose(a.Profile,mind,a.At,Minute,appointments[id],false,true);
                if(routeToDuty.Route.Last()==TaskStep.Attend)
                    return new StationPlan(routeToDuty.First,"等答复，先赴约。"+routeToDuty.Summary,routeToDuty.Route);
                return new StationPlan(TaskStep.Reserve,"等对方答复，不把邀请当作同意");
            }

            bool committed=pact!=null || mind.Read(StationPlanner.Pact,Minute)==Belief.Yes;
            var lead=mind.Read(StationPlanner.Need,Minute);
            bool warning=mind.Past.Any(x=>x.Topic==StationPlanner.Miss && x.Value);
            bool specific=lead!=Belief.Unknown || warning;
            bool potential=lead==Belief.Likely || lead==Belief.Yes || lead==Belief.Contested ||
                (lead==Belief.Unknown && (warning || mind.Read("shortfall",Minute)==Belief.Yes));
            bool urgent=appointments[id]<=Minute+3 && mind.Read(StationPlanner.Personal,Minute)!=Belief.Yes;
            StationPlan pending;
            if(!committed && !urgent && held.TryGetValue(id,out pending) &&
                ((pending.First==TaskStep.Count && !specific) ||
                 (pending.First==TaskStep.Rehearse && lead==Belief.Likely &&
                  Minute+1+pending.Route.Length<=StationPlanner.LastMeet))) return pending;
            if(!committed && !urgent && Minute==0 && a.At==Zone.Hall &&
                traits.Ability==Talent.Count && !specific)
                return new StationPlan(TaskStep.Count,"人数未知，留在候车区比较两次观察");
            if(!committed && potential && Minute<=2 && !deals.Any(x=>x.Sender==id) &&
                (urgent || a.Profile.Relay>a.Profile.Meet))
                return new StationPlan(TaskStep.Propose,"请求分工，备选自行核验。候选 "+Partner(a,Minute));

            bool planned=mind.Read("forecast/errand",Minute)==Belief.Yes;
            var route=StationPlanner.Choose(a.Profile,mind,a.At,Minute,appointments[id],
                pact!=null && pact.Sender==id,planned);
            if(!committed && !urgent && traits.Ability==Talent.Rehearse && lead==Belief.Likely &&
                !mind.Now.Any(e=>e.Topic=="action/Rehearse") && Minute+1+route.Route.Length<=StationPlanner.LastMeet &&
                route.Route.Length>=2 && route.Route.Length<=3)
                return new StationPlan(TaskStep.Rehearse,"花一回合检查能否先赴约，再按已知路线接人",route.Route);
            return route;
        }

        void Offer(Actor actor,int time)
        {
            string id=actor.Profile.Id;
            string partner=Partner(actor,time);
            var self=actor.Memory;
            int trust=self.TrustFor(partner,time);
            bool believes=self.Read("pass",time)==Belief.Yes;
            int urgency=appointments[id]<=time+3 && self.Read(StationPlanner.Personal,time)!=Belief.Yes ? 55 : 0;
            int benefit=urgency+actor.Profile.Duty/3;
            int risk=Disposition.Of(id).Candor+Math.Max(0,55-trust);
            bool bluff=!believes && benefit>risk;
            // Ledger validity is used for the developer audit only, after the speech choice.
            var audit=believes ? (passes.Contains(id)?Disclosure.Pledge:Disclosure.Mistake) :
                (bluff ? Disclosure.Bluff : Disclosure.Ask);
            var deal=new AidDeal(id,partner,Minute,believes,audit);
            deals.Add(deal);
            self.Observe("offer/"+partner,deal.PromisesPass,Minute,10);
            team[partner].Memory.Observe("proposal/"+id,deal.PromisesPass,Minute,10);
            trace.Add(Minute+" "+id+" → "+partner+" 请求接应，"+audit+" 收益 "+benefit+" 风险 "+risk);
        }

        void Outcome(AidDeal deal,DealState state,string reason)
        {
            deal.State=state;
            deal.Reason=reason;
            foreach(string id in new[]{deal.Sender,deal.Helper})
            {
                string other=deal.Sender==id ? deal.Helper : deal.Sender;
                team[id].Memory.Observe("deal/"+other+"/"+state,true,Minute,10);
            }
            trace.Add(Minute+" "+deal.Sender+" + "+deal.Helper+" "+state+" "+reason);
        }

        void Rate(string audience,string subject,bool kept)
        {
            team[audience].Memory.Observe("reliability/"+subject,kept,Minute,10);
        }

        void Revoke(string id)
        {
            foreach(var d in deals.Where(x=>(x.Sender==id || x.Helper==id) &&
                (x.State==DealState.Active || x.State==DealState.Offered)))
            {
                if(d.State==DealState.Active)
                {
                    Rate(id==d.Helper ? d.Sender : d.Helper,id,false);
                    team[d.Helper].Memory.Observe("aid/released",true,Minute,10);
                }
                Outcome(d,DealState.Cancelled,"一方退出，停止委托，已花的时间不返还");
            }
        }
    }
}
