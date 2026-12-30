using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    // One place of work per person at a time. Travel includes performing the errand.
    public sealed class ShiftWorker
    {
        public readonly string Id, Skill, Duty;
        public readonly int Travel, Interest, Cost, BusyFrom, BusyUntil;
        public ShiftWorker(string id,string skill,int travel,int interest,string duty=null,int cost=0,
            int busyFrom=0,int busyUntil=Int32.MaxValue)
        {
            if(busyFrom<0 || busyUntil<=busyFrom || String.IsNullOrWhiteSpace(id)||String.IsNullOrWhiteSpace(skill)||travel<1||
                travel>10000||interest<0||interest>100||cost<0||cost>100||
                (duty!=null && String.IsNullOrWhiteSpace(duty))) throw new ArgumentException();
            Id=id; Skill=skill; Travel=travel; Interest=interest; Duty=duty; Cost=cost;
            BusyFrom=busyFrom; BusyUntil=busyUntil;
        }
    }

    public enum ErrandState { Open, Travelling, Done, Cancelled, Expired }

    public sealed class Errand
    {
        public readonly string Owner,Skill;
        public readonly int Deadline,Priority;
        public ErrandState State { get; internal set; }
        public string Worker { get; internal set; }
        public int Arrival { get; internal set; }
        internal readonly HashSet<string> Tried=new HashSet<string>();
        internal readonly List<ShiftWorker> Standby=new List<ShiftWorker>();
        internal readonly Dictionary<string,Errand> Cover=new Dictionary<string,Errand>();
        internal readonly Errand Parent;
        internal readonly int Depth;
        internal readonly HashSet<string> Lost=new HashSet<string>();
        internal bool Holding;
        internal string Recipient;
        internal readonly int Sent;
        internal Errand(string owner,string skill,int deadline,int priority,int sent,Errand parent)
        {
            Owner=owner; Skill=skill; Deadline=deadline; Priority=priority; Sent=sent; Parent=parent; Depth=parent==null ? 0 : parent.Depth+1;
        }
        internal bool InChain(string id)
        {
            return Owner==id || (Parent!=null && Parent.InChain(id));
        }
    }

    // Only public specialties, quoted travel times and received replies inform dispatch.
    // An offer is conditional. An accepted trip occupies its worker until completion.
    public sealed class ErrandBoard
    {
        readonly List<ShiftWorker> workers=new List<ShiftWorker>();
        readonly List<Errand> jobs=new List<Errand>();
        readonly HashSet<string> unavailable=new HashSet<string>();
        readonly HashSet<string> blocked=new HashSet<string>();
        readonly Dictionary<string,PersonalKnowledge> ledgers=new Dictionary<string,PersonalKnowledge>();
        public int Trust(string owner,string worker)
        {
            return ledgers.ContainsKey(owner) ? ledgers[owner].TrustFor(worker,Minute) : 55;
        }
        void Record(Errand j,bool delivered)
        {
            if(!ledgers.ContainsKey(j.Owner)) ledgers[j.Owner]=new PersonalKnowledge(j.Owner);
            ledgers[j.Owner].Observe("reliability/"+j.Worker,delivered,Minute,Int32.MaxValue);
        }
        readonly List<string> history=new List<string>();
        public int Minute { get; private set; }
        public IEnumerable<string> History { get { return history.AsReadOnly(); } }
        public IEnumerable<Errand> Jobs { get { return jobs.AsReadOnly(); } }
        public void Register(ShiftWorker w)
        {
            if(w==null || workers.Any(x=>x.Id==w.Id)) throw new ArgumentException();
            workers.Add(w);
        }
        void Log(Errand j,string text)
        {
            history.Add(Minute.ToString("00")+" "+j.Owner+" / "+j.Skill+"  "+text);
        }
        public Errand Request(string owner,string skill,int deadline,int priority)
        {
            if(String.IsNullOrWhiteSpace(owner)||String.IsNullOrWhiteSpace(skill)||
                deadline<=Minute||priority<0||priority>100) throw new ArgumentException();
            return Post(owner,skill,deadline,priority,null);
        }
        Errand Post(string owner,string skill,int deadline,int priority,Errand parent)
        {
            var j=new Errand(owner,skill,deadline,priority,Minute,parent);
            jobs.Add(j);
            Log(j,"发出请求，最迟 "+deadline);
            return j;
        }
        internal Errand Appointment(string owner,string skill,string recipient)
        {
            var j=Request(owner,skill,Minute+2,50);
            j.Recipient=recipient;
            return j;
        }
        public void Block(string id) { blocked.Add(id); }
        public bool Cancel(Errand j)
        {
            if(!jobs.Contains(j) || (j.State!=ErrandState.Open && j.State!=ErrandState.Travelling)) return false;
            Close(j,ErrandState.Cancelled,"需求撤回");
            return true;
        }
        void Close(Errand j,ErrandState state,string why)
        {
            if(state==ErrandState.Done) Record(j,true);
            j.State=state;
            Log(j,why);
            foreach(var other in j.Cover.OrderBy(x=>x.Key,StringComparer.Ordinal)) Cancel(other.Value);
            j.Standby.Clear();
        }
        public bool Withdraw(string id)
        {
            if(!workers.Any(w=>w.Id==id) || !unavailable.Add(id)) return false;
            foreach(var j in jobs.Where(x=>x.State==ErrandState.Open || x.State==ErrandState.Travelling).ToArray())
            {
                if(j.Worker==id) { Record(j,false); Fail(j,"撤回承诺"); }
                if(j.Standby.RemoveAll(w=>w.Id==id)>0) { Log(j,id+" 撤回候补"); }
                if(j.Cover.ContainsKey(id) && j.Lost.Add(id)) Cancel(j.Cover[id]);
            }
            return true;
        }
        void Fail(Errand j,string reason)
        {
            Log(j,j.Worker+" "+reason+"，重排");
            j.Lost.Add(j.Worker); j.Worker=null; j.Arrival=0; j.State=ErrandState.Open;
        }
        bool Busy(string id)
        {
            return jobs.Any(j=>j.State==ErrandState.Travelling && j.Worker==id);
        }
        bool Clashes(ShiftWorker w)
        {
            return Minute<w.BusyUntil && Minute+w.Travel>w.BusyFrom;
        }
        int Benefit(Errand j,ShiftWorker w)
        {
            return w.Interest+j.Priority-w.Travel+(Trust(w.Id,j.Owner)-55);
        }
        void Answer(Errand j,ShiftWorker w)
        {
            j.Tried.Add(w.Id);
            int benefit=Benefit(j,w);
            int cost=Clashes(w) ? w.Cost : 0;
            if(benefit<=0 || (cost>=benefit && w.Duty==null))
            {
                Log(j,w.Id+" 拒绝，收益不足或已有不可替代的约定");
                return;
            }
            if(cost>=benefit)
            {
                // Cover must actually finish before the latest possible departure.
                int by=j.Deadline-w.Travel;
                if(j.Depth>=3 || by<=Minute+1 || !workers.Any(x=>x.Skill==w.Duty && x.Id!=w.Id && !j.InChain(x.Id)))
                {
                    Log(j,w.Id+" 找不到可行的转托，拒绝");
                    return;
                }
                Log(j,w.Id+" 先找人接手自己的事（原约代价 "+cost+"，接单意愿 "+benefit+"）");
                j.Cover[w.Id]=Post(w.Id,w.Duty,by,Math.Min(100,w.Cost),j);
            }
            else
            {
                j.Standby.Add(w);
                Log(j,w.Id+" 愿意候补");
            }
        }
        // One minute of tolerated extra travel for every ten points of earned trust.
        int Score(Errand j,ShiftWorker w)
        {
            return w.Travel*10+55-Trust(j.Owner,w.Id);
        }
        void Plan(Errand j)
        {
            if(j.State!=ErrandState.Open || j.Sent>=Minute) return;
            // A standby reply is not a reservation. Recheck the actual departure window.
            foreach(var w in workers.Where(x=>x.Skill==j.Skill && j.Tried.Contains(x.Id) &&
                !j.Lost.Contains(x.Id) && !unavailable.Contains(x.Id)).OrderBy(x=>x.Id,StringComparer.Ordinal))
            {
                if(j.Standby.Contains(w) && Clashes(w) && w.Cost>=Benefit(j,w))
                {
                    j.Standby.Remove(w);
                    if(!j.Cover.ContainsKey(w.Id)) j.Tried.Remove(w.Id);
                    Log(j,w.Id+" 候补期间撞上私约，重新评估");
                }
                if(!Clashes(w) && w.Cost>0 && Minute>=w.BusyUntil && !j.Standby.Contains(w) &&
                    Benefit(j,w)>0 && Minute+w.Travel<=j.Deadline)
                {
                    if(j.Cover.ContainsKey(w.Id)) Cancel(j.Cover[w.Id]);
                    j.Standby.Add(w);
                    Log(j,w.Id+" 私约结束，主动回电");
                }
            }
            foreach(var w in workers.Where(x=>x.Skill==j.Skill && (j.Recipient==null || j.Recipient==x.Id) && !j.InChain(x.Id) &&
                !unavailable.Contains(x.Id) && !j.Tried.Contains(x.Id) && Minute+x.Travel<=j.Deadline)
                .OrderBy(x=>x.Travel).ThenBy(x=>x.Id,StringComparer.Ordinal))
                Answer(j,w);

            // A better route may be worth waiting for, but don't lose the last backup.
            var ready=j.Standby.Concat(workers.Where(w=>j.Cover.ContainsKey(w.Id) &&
                j.Cover[w.Id].State==ErrandState.Done))
                .Where(w=>!unavailable.Contains(w.Id) && !Busy(w.Id) && w.Travel+Minute<=j.Deadline && !j.Lost.Contains(w.Id))
                .OrderBy(w=>Score(j,w)).ThenBy(w=>w.Id,StringComparer.Ordinal).FirstOrDefault();
            if(ready==null) return;
            if(Minute+ready.Travel<j.Deadline && workers.Any(w=>Score(j,w)<Score(j,ready) &&
                j.Cover.ContainsKey(w.Id) && Pending(j.Cover[w.Id]) &&
                (Earliest(j.Cover[w.Id])-Minute)*10+Score(j,w)<Score(j,ready)))
            {
                if(!j.Holding) Log(j,"保留 "+ready.Id+"，等待更快的线路");
                j.Holding=true;
                return;
            }
            j.Standby.Remove(ready);
            j.Worker=ready.Id;
            j.Arrival=Minute+ready.Travel;
            j.State=ErrandState.Travelling;
            Log(j,ready.Id+" 承诺并出发，预计 "+j.Arrival);
            foreach(var c in j.Cover.OrderBy(x=>x.Key,StringComparer.Ordinal)) Cancel(c.Value);
        }
        static bool Pending(Errand j)
        {
            return j.State==ErrandState.Open || j.State==ErrandState.Travelling;
        }
        int Earliest(Errand j)
        {
            if(j.State==ErrandState.Travelling) return j.Arrival;
            return Minute+1+workers.Where(w=>w.Skill==j.Skill && !j.InChain(w.Id) && !j.Lost.Contains(w.Id) && !unavailable.Contains(w.Id))
                .Select(w=>w.Travel).DefaultIfEmpty(10001).Min();
        }
        public void Tick()
        {
            Minute++;
            foreach(var j in jobs.Where(x=>x.State==ErrandState.Travelling).ToArray())
            {
                if(blocked.Contains(j.Worker)) Fail(j,"途中受阻");
                else if(j.Arrival==Minute) Close(j,ErrandState.Done,j.Worker+" 到场履约");
            }
            foreach(var j in jobs.Where(x=>x.State==ErrandState.Open && x.Deadline<=Minute).ToArray())
                if(Pending(j)) Close(j,ErrandState.Expired,"到期无人完成");
            foreach(var j in jobs.Where(x=>x.State==ErrandState.Open)
                .OrderBy(x=>x.Deadline).ThenByDescending(x=>x.Priority)
                .ThenBy(x=>x.Owner,StringComparer.Ordinal).ThenBy(x=>x.Skill,StringComparer.Ordinal).ToArray())
                Plan(j);
        }
    }
}
