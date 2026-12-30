using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        // At most one autobiographical association per judgement, never an extra witness.
        internal sealed class Association
        {
            internal readonly Sign Cue;
            internal readonly int[] Shift;
            internal Association(Sign cue,int[] shift) { Cue=cue; Shift=shift; }
        }

        // Author data only. Temporary needs belong to the citizen, never the shared biography.
        sealed class Biography
        {
            internal readonly string Key, Name, Job, Partner, Wish, Ability;
            internal readonly int[] Prior, Response;
            internal readonly Association Echo;
            internal readonly int Want, Days, PublicBias;
            internal readonly Project Work;

            static int[] Scale(string s,int count,int min,int max)
            {
                var v=s.Split(',').Select(n=>int.Parse(n,NumberStyles.AllowLeadingSign,CultureInfo.InvariantCulture)).ToArray();
                if(v.Length!=count || v.Any(n=>n<min || n>max)) throw new FormatException("biography scale");
                return v;
            }
            static Skill ParseSkill(string s)
            {
                if(!Enum.IsDefined(typeof(Skill),s)) throw new FormatException("specialty");
                return (Skill)Enum.Parse(typeof(Skill),s);
            }
            internal Biography(string[] x)
            {
                Key=x[8]; Name=x[9]; Job=x[10]; Partner=x[11]; Wish=x[16]; Ability=x[21];
                var skills=x[12].Split(',').Select(ParseSkill).ToArray();
                var work=Scale(x[13],3,1,100);
                if(skills.Length!=3 || work[1]>=work[2] || work[2]>14) throw new FormatException("project");
                Work=new Project(Name,skills[0],work[0],x[14],skills[1],work[1],x[15],skills[2],work[2]);
                var desire=Scale(x[17],2,0,100);
                Want=desire[0]; Days=desire[1];
                Prior=Scale(x[18],4,0,6);
                Response=Scale(x[19],4,-32,32);
                PublicBias=Scale(x[20],1,-50,50)[0];
                if(!Enum.IsDefined(typeof(Sign),x[22])) throw new FormatException("memory cue");
                Echo=new Association((Sign)Enum.Parse(typeof(Sign),x[22]),Scale(x[23],4,-6,6));
                Validate();
            }
            internal void Validate()
            {
                if(Echo.Shift.Length!=4 || Echo.Shift.Any(i=>i< -6 || i>6) || Days<1 || Days>7 || Want<0 || Want>100 || PublicBias< -50 || PublicBias>50 ||
                    Prior.Length!=4 || Prior.Any(i=>i<0 || i>6) || Response.Length!=4 ||
                    Response.Any(i=>i< -32 || i>32) || Work.Gate<1 || Work.Total<=Work.Gate ||
                    Work.Total>14 || Work.Drive<1 || Work.Drive>100 || String.IsNullOrWhiteSpace(Key))
                    throw new FormatException("biography");
            }
        }
        static void ValidateCast(IEnumerable<History> stories)
        {
            var people=stories.Where(s=>s.Bio!=null).ToArray();
            if(people.Length==0) return;
            if(people.Length!=VoiceBook.Cast.Count || people.Select(s=>s.Bio.Key).Distinct().Count()!=people.Length ||
                people.Select(s=>s.Bio.Name).Distinct().Count()!=people.Length)
                throw new FormatException("mixed or duplicate biographies");
            foreach(var s in people)
            {
                s.Bio.Validate();
                if(!people.Any(x=>x!=s && x.Bio.Key==s.Bio.Partner) ||
                    (s.Trigger==Reflex.Handoff)!=(s.Bio.Ability=="无")) throw new FormatException("partner or ability");
            }
        }
        internal string SlotFor(string key)
        {
            var person=cast.FirstOrDefault(a=>a.Story.Bio!=null && a.Story.Bio.Key==key);
            return person==null?null:person.Id;
        }
        static void Equip(Citizen a,IEnumerable<History> stories)
        {
            var b=a.Story.Bio;
            a.Goal=b.Work;
            a.Habit=new Agenda(a.Id,b.Wish,Zone.Hall,b.Work.Drive,b.Want,a.Story.Traits[2],0,
                stories.Single(x=>x.Bio.Key==b.Partner).Id);
        }

        string AbilityName(Citizen a)
        {
            return a.Story.Bio==null ? powers[Motif(a)] : a.Story.Bio.Ability;
        }

        // Only this observer's evidence can turn an initial expectation into a judgement.
        int Appraisal(Citizen a,Citizen b)
        {
            var bio=a.Story.Bio;
            if(bio==null || a==b || !perspectives || !apply) return 0;
            var g=views[a].Read(b.Id,Day);
            if(g.Lead==Reading.Undecided) return 0;
            return bio.Response[(int)g.Lead-1]*Math.Min(100,35+g.Margin/10)/100;
        }
        int PersonalPull(Citizen a)
        {
            var b=a.Story.Bio;
            if(b==null || b.Want==0 || a.PrivateDays>=b.Days) return 0;
            var bond=Link(a,Find(a.Habit.Partner));
            int reminder=Math.Min(16,(bond.Hurt+bond.Gratitude+bond.Attachment)/5);
            return b.Want+Math.Max(0,Day-1)*5+reminder-12*a.PrivateDays;
        }
        int Conviction(Citizen a)
        {
            if(a.Story.Bio==null) return 0;
            var fit=minds[a].Today.Select(e=>a.Story.Fit(e.Theme)).DefaultIfEmpty(0).Max();
            return (Changed(a) && lives[a].Repair ? -1 : 1)*fit/2;
        }
        bool TakeTime(Citizen a,int priority)
        {
            int want=PersonalPull(a);
            if(want==0) return false;
            int work=a.Left==0 ? 0 : priority+Math.Max(-18,Math.Min(32,Pressure(a)*10));
            bool personalDay=want>work;
            Log("取舍",a.Name+" · "+a.Story.Bio.Wish+" "+want+" / "+a.Task+" "+work+
                " · "+(personalDay?"留给自己":"继续办事"),a);
            if(!personalDay) return false;
            LocalWork(a);
            a.PrivateDays++;
            Log("私事",a.Name+" · "+a.Story.Bio.Wish+
                (a.Left>0?" · 暂缓"+a.Task:" · 本职已完"),a);
            return true;
        }
    }

    public sealed partial class GameSession
    {
        public bool AssistCitizen(int inputId,int revision,string key)
        {
            var districtSchedule=schedule as DistrictSchedule;
            if(districtSchedule==null) return false;
            var slot=districtSchedule.week.PersonalWorld.SlotFor(key);
            return slot!=null && Submit(inputId,revision,SessionAction.Assist,slot);
        }

        // Developer trace, contains secrets. Never use this as player knowledge.
        public IEnumerable<string> DecisionAudit()
        {
            return mode==ScheduleMode.District ? ((DistrictSchedule)schedule).week.Trace :
                ((StationSchedule)schedule).week.Trace;
        }
    }
}
