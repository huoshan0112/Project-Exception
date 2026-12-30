using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    // Seven-day planning fixture. Project boards and specialties are public.
    // Promises, conversations and evaluations belong to the participants.
    public sealed partial class CivicWeek
    {
        enum Skill { Transit, Records, Witness, Timing }
        sealed class Project
        {
            internal readonly string Name, Prepare, Finish;
            internal readonly Skill Specialty, First, Last;
            internal readonly int Gate, Total, Drive;
            internal Project(string name,Skill specialty,int drive,string prepare,Skill first,int gate,string finish,Skill last,int total)
            {
                Name=name; Specialty=specialty; Drive=drive; Prepare=prepare; First=first;
                Gate=gate; Finish=finish; Last=last; Total=total;
            }
        }
        static readonly Dictionary<string,Project> plans=new Dictionary<string,Project> {
            {"luo",new Project("罗建国",Skill.Transit,61,"找到接班司机",Skill.Timing,3,"开通末班折返车",Skill.Transit,9)},
            {"liang",new Project("梁素琴",Skill.Records,74,"复核漏登人数",Skill.Records,4,"逐户核对遗漏名单",Skill.Witness,10)},
            {"ji",new Project("纪衡",Skill.Witness,92,"收齐本人签字",Skill.Witness,4,"落实代理窗口排班",Skill.Timing,12)},
            {"shen",new Project("沈听澜",Skill.Timing,55,"找到落单乐手",Skill.Transit,3,"排出全员到场的合练",Skill.Timing,9)},
            {"xu",new Project("许观山",Skill.Witness,77,"找第三方见证",Skill.Witness,3,"公示急诊轮候次序",Skill.Records,10)},
            {"tang",new Project("唐见微",Skill.Records,86,"找回缺失的原声",Skill.Records,4,"让被剪掉的人作证",Skill.Witness,11)},
            {"lu",new Project("路遥",Skill.Timing,94,"核清候补席",Skill.Records,4,"为未报名者留出末班车位",Skill.Transit,11)}
        };
        sealed class Citizen
        {
            internal string Id;
            internal Project Goal;
            internal Agenda Habit;
            [SinceR45] internal History Story;
            internal Disposition Temper;
            internal PersonalKnowledge Mind;
            internal int Done;
            [SinceR47] internal int PrivateDays;
            internal int Left { get { return Goal.Total-Done; } }
            internal bool Preparing { get { return Done<Goal.Gate; } }
            internal Skill Need { get { return Preparing ? Goal.First : Goal.Last; } }
            internal string Task { get { return Preparing ? Goal.Prepare : Goal.Finish; } }
            internal string Name { get { return Goal.Name; } }
            internal readonly List<string> Diary=new List<string>();
            internal readonly List<string> Previous=new List<string>();
        }
        readonly List<Citizen> cast=new List<Citizen>();
        readonly List<string> trace=new List<string>();
        public IEnumerable<string> Trace { get { return trace.AsReadOnly(); } }
        internal int Outstanding { get { return debts.Count; } }
        public int Day { get; private set; }
        public CivicWeek() : this(VoiceBook.Cast) {}
        public CivicWeek(IEnumerable<string> roster)
        {
            foreach(string id in roster.OrderBy(x=>x,StringComparer.Ordinal))
                cast.Add(new Citizen { Id=id, Goal=plans[id], Habit=Agenda.Cast.Single(x=>x.Id==id),
                    Story=defaults[id], Temper=ProfileTemper(defaults[id]), Mind=new PersonalKnowledge(id) });
            if(!cast.Select(x=>x.Id).SequenceEqual(plans.Keys.OrderBy(x=>x,StringComparer.Ordinal)))
                throw new ArgumentException("Expected seven distinct citizens");
        }
        Citizen Find(string id) { return cast.Single(x=>x.Id==id); }
        public IEnumerable<string> Recalled(string id) { return Find(id).Previous.AsReadOnly(); }
        public int Trust(string owner,string other) { return Find(owner).Mind.TrustFor(other,Day); }
        // In the current simulation an input list cannot force OR suppress memory.
        // Historical test fixtures alone retain the old mask semantics.
        public CivicWeek Next(params string[] anchors)
        {
            return ResetWeek(anchors);
        }
        partial void HistoricalRetention(string[] requested,Citizen was,ref bool keep);
        CivicWeek ResetWeek(string[] anchors)
        {
            if(Day!=7 || anchors.Any(id=>!plans.ContainsKey(id))) throw new InvalidOperationException();
            var next=inner ? InnerLife(mirror,feelings,change,adapt,stage) : perspectives ? Perspectives(hearsay,revise,apply,priors,verify) : social ? Social(allowMercy,infer,reserves,anticipate) : personal ? Personal(omitted) : new CivicWeek();
            foreach(var c in next.cast)
            {
                var prior=Find(c.Id);
                c.Story=prior.Story;
                c.Goal=prior.Goal; c.Habit=prior.Habit;
                c.Temper=prior.Temper;
            }
            next.cycles=cycles;
            if(natural) { next.StartLives(); next.director=director; next.weather=weather; }
            foreach(var c in next.cast)
            {
                var was=Find(c.Id);
                bool keep=natural && Anchor(was);
                if(!natural) HistoricalRetention(anchors,was,ref keep);
                c.Mind=was.Mind.Next(keep);
                if(perspectives) next.views[c]=views[was].Next(keep);
                if(inner && keep) next.lives[c]=lives[was].Carry();
                if(cycles && keep) next.Remember(c);
                if(natural) PassOn(was,next,c,keep);
                else if(keep) c.Previous.AddRange(was.Diary);
            }
            return next;
        }
        void Log(string kind,string text,params Citizen[] witnesses)
        {
            string line=kind+"|"+Day+"|"+text;
            trace.Add(line);
            foreach(var c in witnesses.Distinct()) c.Diary.Add(line);
        }
        public void Run() { while(Day<7) Advance(); }
        public void Advance(bool closePier=false,string revoke=null,string notify=null)
        {
            if(Day>=7 || (revoke!=null && !plans.ContainsKey(revoke)) ||
                (notify!=null && !plans.ContainsKey(notify))) throw new InvalidOperationException();
            Day++;
            if(Day==1) foreach(var c in cast) Log("目标",c.Name+" · "+c.Goal.Prepare+" → "+c.Goal.Finish,c);
            if(inner && Day==1) foreach(var c in cast) Log("隐愿",c.Name+" · "+(Changed(c) ? "记得上一轮的选择，"+(cycles && !lives[c].Repair ? c.Story.Desire : c.Story.Alternative) : c.Story.Desire),c);
            if(cycles && Day==1) Reunion();
            if(natural) Opportunities(ref closePier);
            if(notify!=null) Notify(Find(notify),closePier);
            if(personal && Day==1) Prepare();
            if(social && reserves && Day==1) SoundOut();
            if(perspectives) Consult();
            Negotiate();
            if(perspectives) attendance.Add(Day,new Dictionary<string,bool>());
            Work(closePier,revoke);
            if(natural) request=null;
            if(inner) Reflect();
            if(cycles) AfterHours();
            if(perspectives) EndDay();
            if(perspectives && Day==7) CheckRemaining();
            foreach(var c in cast)
                Log("进度",c.Name+" · "+(c.Left==0 ? "已完成" : c.Task)+" · "+c.Done+"/"+c.Goal.Total,c);
        }
    }
}
