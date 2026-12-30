using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;

namespace ProjectException
{
    internal enum ShiftSite { Free, Ferry, Local }
    // A key identifies a single settlement, not a permanent assignment or permission.
    internal sealed class ShiftBook
    {
        readonly Dictionary<string,ShiftSite> slots=new Dictionary<string,ShiftSite>();
        static string Key(int day,string id)
        {
            if(day<1 || day>7 || !VoiceBook.Cast.Contains(id)) throw new ArgumentException("shift key");
            return day.ToString(CultureInfo.InvariantCulture)+"/"+id;
        }
        internal ShiftSite At(int day,string id)
        {
            ShiftSite result;
            slots.TryGetValue(Key(day,id),out result);
            return result;
        }
        internal void Claim(int day,string id,ShiftSite site)
        {
            if(site!=ShiftSite.Local && site!=ShiftSite.Ferry) throw new ArgumentException("site");
            if(At(day,id)!=ShiftSite.Free) throw new InvalidOperationException("overlapping shift");
            slots.Add(Key(day,id),site);
        }
        internal string Summary()
        {
            return String.Join(",",slots.OrderBy(k=>k.Key,StringComparer.Ordinal).Select(k=>k.Key+"="+k.Value));
        }
    }

    public enum ScheduleMode { District, Station }
    public enum SessionAction { RequestAudit, CancelAudit, RelayReceipt, OfferSeat, Assist, TravelToDistrict, TravelToFerry, RecallPassenger, Field }

    // One clock per session. Never run the two alternative planners against the same cast.
    public sealed partial class GameSession
    {
        public const int Midnight=1440, Opening=Midnight-3, End=7*Midnight;
        const string Format="session-3";
        readonly ScheduleMode mode;
        readonly FerryActions ferry=new FerryActions(sessionRoster:true);
        readonly ShiftBook shifts=new ShiftBook();
        internal ShiftSite Assignment(int day,string id) { return shifts.At(day,id); }
        readonly List<string> journal=new List<string>();
        readonly HashSet<int> accepted=new HashSet<int>();
        readonly ISchedule schedule;
        int lastAction=-1;
        bool district;
        int arrival;
        public bool Moving { get { return arrival>Minute; } }
        public bool AtFerry { get { return !district && !Moving; } }
        public int Minute { get; private set; }
        public int Revision { get { return Minute+journal.Count; } }
        public int SettledDays { get { return schedule.Day; } }
        public ErrandState? AuditState { get { return ferry.Audit==null?(ErrandState?)null:ferry.Audit.State; } }
        public bool Boarded { get { return ferry.PlayerBoarded; } }
        public bool InTransit { get { return AuditState==ErrandState.Travelling; } }

        interface ISchedule
        {
            int Day { get; }
            ISchedule Next();
            void CloseDay(ShiftBook book);
            bool Assist(string id);
            string State();
        }
        sealed class DistrictSchedule : ISchedule
        {
            internal readonly CivicWeek.Campaign week;
            internal DistrictSchedule(CivicWeek.Campaign current) { week=current.Begin(); }
            public ISchedule Next() { return new DistrictSchedule(week.Return()); }
            public int Day { get { return week.Day; } }
            public void CloseDay(ShiftBook book)
            {
                week.NextDay(book);
                if(!week.Consistent() || !week.Balanced() || !week.SafeContest() || !week.ValidUse())
                    throw new InvalidOperationException("invalid district settlement");
            }
            public bool Assist(string id) { return week.Assist(id); }
            public string State()
            {
                return week.ResourceHistory+"|"+week.Result()+"|"+week.Summary()+"|"+week.OutcomeLine()+"|"+
                    String.Join(",",VoiceBook.Cast.Select(id=>week.Progress(id)+"/"+week.Awake(id)));
            }
        }
        sealed class StationSchedule : ISchedule
        {
            internal readonly CivicWeek week;
            internal StationSchedule(CivicWeek current) { week=current; }
            public ISchedule Next() { return new StationSchedule(week.Returning()); }
            public int Day { get { return week.Day; } }
            public void CloseDay(ShiftBook book) { week.AdvanceWithBook(book); }
            public bool Assist(string id) { return false; }
            public string State() { return String.Join(",",VoiceBook.Cast.Select(id=>week.SessionProgress(id))); }
        }
        public GameSession(ScheduleMode variant=ScheduleMode.District) : this(variant,(string)null) {}
        public GameSession(ScheduleMode variant,string profiles)
        {
            if(!Enum.IsDefined(typeof(ScheduleMode),variant)) throw new ArgumentException("mode");
            mode=variant;
            if(mode==ScheduleMode.District)
            {
                var campaign=CivicWeek.Campaign.Intrigue();
                if(profiles!=null) campaign.PersonalWorld.Configure(profiles);
                schedule=new DistrictSchedule(campaign);
            }
            else
            {
                var station=CivicWeek.Cycles();
                if(profiles!=null) station.Configure(profiles);
                schedule=new StationSchedule(station);
            }
        }
        GameSession(ScheduleMode variant,ISchedule next)
        {
            mode=variant; schedule=next;
        }
        public GameSession NextRound()
        {
            if(Minute!=End) throw new InvalidOperationException("unfinished round");
            var next=new GameSession(mode,schedule.Next());
            if(train!=null) next.OpenTrain();
            return next;
        }
        public int Round
        {
            get { return mode==ScheduleMode.District?((DistrictSchedule)schedule).week.Round:
                ((StationSchedule)schedule).week.CurrentRound; }
        }
        public void Advance(int until)
        {
            if(until<Minute || until>End) throw new ArgumentOutOfRangeException("until");
            while(Minute<until)
            {
                int boundary=(SettledDays+1)*Midnight;
                int before=Minute;
                Minute=Math.Min(boundary,until);
                if(train!=null && before<TrainField.End)
                    for(int tick=before+1;tick<=Math.Min(Minute,TrainField.End);tick++)
                        train.Tick(tick,((DistrictSchedule)schedule).week);
                // Ferry processes every local minute including arrivals before day settlement.
                if(Minute>Opening)
                    ferry.Advance(Math.Min(30,Minute-Opening),!district && arrival<=Opening+20);
                if(Minute==boundary)
                {
                    int day=SettledDays+1;
                    if(ferry.Minute<30)
                        foreach(var j in ferry.Jobs.Where(x=>x.State==ErrandState.Travelling &&
                            VoiceBook.Cast.Contains(x.Worker))) shifts.Claim(day,j.Worker,ShiftSite.Ferry);
                    schedule.CloseDay(shifts);
                }
            }
        }
        static string N(int i) { return i.ToString(CultureInfo.InvariantCulture); }
        public bool Submit(int id,int version,SessionAction action,string target="")
        {
            if(id<=0 || version!=Revision || accepted.Contains(id) || lastAction==Minute ||
                Minute==End || target==null) return false;
            bool ok;
            if(Moving) return false;
            if(action==SessionAction.Field)
                ok=district && train!=null && train.Play(target,Minute);
            else if(train!=null && train.Inside) return false;
            else if(action==SessionAction.TravelToDistrict || action==SessionAction.TravelToFerry)
            {
                bool destination=action==SessionAction.TravelToDistrict;
                if(district==destination) return false;
                int cost=CrossingMinutes;
                if(target!="")
                {
                    var road=train==null?null:train.Roads.FirstOrDefault(r=>r.Key==target);
                    if(road==null || !road.Open) return false;
                    cost=road.Minutes;
                }
                if(Minute>End-cost) return false;
                district=destination;
                arrival=Minute+cost;
                ok=true;
            }
            else if(action==SessionAction.Assist)
                ok=district && VoiceBook.Cast.Contains(target) && schedule.Assist(target);
            else
            {
                if(!AtFerry || target!="" || Minute<Opening || Minute>=Opening+30) return false;
                switch(action)
                {
                    case SessionAction.RequestAudit: ok=ferry.AskForAudit(); break;
                    case SessionAction.CancelAudit: ok=ferry.CancelAudit(); break;
                    case SessionAction.RelayReceipt: ok=ferry.Relay(); break;
                    case SessionAction.RecallPassenger: ok=ferry.Recall(); break;
                    case SessionAction.OfferSeat: ok=ferry.GiveSeat(); break;
                    default: return false;
                }
            }
            if(!ok) return false;
            lastAction=Minute; accepted.Add(id);
            journal.Add(N(Minute)+","+N(id)+","+N((int)action)+","+target);
            return true;
        }
        // Replay only accepted input, never deserialize mutable NPC state or grant a receipt.
        internal string Replay()
        {
            return Format+"|"+N((int)mode)+"|"+N(Minute)+"|"+N(journal.Count)+"|"+String.Join(";",journal);
        }
        static int Number(string s)
        {
            int value;
            if(!int.TryParse(s,NumberStyles.None,CultureInfo.InvariantCulture,out value))
                throw new FormatException("invalid number");
            return value;
        }
        static GameSession ImportReplay(string data)
        {
            if(data==null || data.Length>262144) throw new FormatException("save size");
            var fields=data.Split('|');
            if(fields.Length!=5 || fields[0]!=Format) throw new FormatException("unsupported save");
            int variant=Number(fields[1]), until=Number(fields[2]);
            if(!Enum.IsDefined(typeof(ScheduleMode),variant) || until>End) throw new FormatException("header");
            var actions=fields[4]==""?new string[0]:fields[4].Split(';');
            if(actions.Length!=Number(fields[3])) throw new FormatException("journal length");
            var result=new GameSession((ScheduleMode)variant);
            foreach(var row in actions)
            {
                var parts=row.Split(',');
                if(parts.Length!=4) throw new FormatException("action");
                int time=Number(parts[0]);
                if(time<result.Minute || time>until) throw new FormatException("time");
                result.Advance(time);
                if(!result.Submit(Number(parts[1]),result.Revision,(SessionAction)Number(parts[2]),parts[3]))
                    throw new FormatException("rejected action");
            }
            result.Advance(until);
            if(result.Replay()!=data) throw new FormatException("noncanonical save");
            return result;
        }
        internal string Diagnostic()
        {
            return Replay()+"|"+ferry.SeatHistory+"|"+shifts.Summary()+"|"+district+"|"+arrival+"|"+SettledDays+"|"+schedule.State()+"|"+ferry.Minute+"|"+ferry.Support+
                "|"+ferry.Collected+"|"+ferry.SeatGiven+"|"+String.Join(";",ferry.Jobs.Select(j=>
                    j.State+"/"+j.Worker+"/"+j.Arrival+"/"+j.Deadline));
        }
    }

    public sealed partial class CivicWeek
    {
        ShiftBook activeBook;
        bool Away(Citizen c) { return activeBook!=null && activeBook.At(Day,c.Id)==ShiftSite.Ferry; }
        void LocalWork(Citizen c)
        {
            if(activeBook!=null) activeBook.Claim(Day,c.Id,ShiftSite.Local);
        }
        internal void AdvanceWithBook(ShiftBook book)
        {
            activeBook=book;
            try { Advance(); } finally { activeBook=null; }
        }
        internal int CurrentRound { get { return cast[0].Mind.Round; } }
        internal string SessionProgress(string id)
        {
            return Find(id).Done+"/"+Eligible(id);
        }
    }
}
