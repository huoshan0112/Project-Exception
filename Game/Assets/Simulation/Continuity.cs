using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        public sealed partial class Campaign
        {
            internal CivicWeek PersonalWorld { get { return w; } }
        }

        void RestorePerspective(Citizen a)
        {
            if(FrozenComparison) return;
            var chapters=minds[a].Open.OrderBy(x=>x.Round).ToArray();
            a.Mind=a.Mind.WithHistory(chapters.SelectMany(x=>x.Statements ?? new Evidence[0]));
            views[a].Restore(chapters.SelectMany(x=>x.Impressions ?? new MotiveView.Note[0]));
        }

        internal void CheckIdentity(bool legacy,bool oldProfile=false)
        {
            if(!natural || cast.Count()!=7 || minds.Count!=7 || !cast.Select(x=>x.Id).SequenceEqual(plans.Keys.OrderBy(x=>x,StringComparer.Ordinal)))
                throw new FormatException("cast");
            foreach(var a in cast)
            {
                if(oldProfile) a.Story=defaults[a.Id];
                if(!oldProfile && a==cast[0]) ValidateCast(cast.Select(x=>x.Story));
                if(a.Story.Traits.Any(x=>x<0 || x>100) || a.Story.Id!=a.Id || a.Story.Sensitivity.Length!=6 || a.Story.Sensitivity.Any(x=>x<0 || x>40) ||
                    !a.Story.Traits.SequenceEqual(new[]{a.Temper.Candor,a.Temper.Caution,a.Temper.Solidarity}))
                    throw new FormatException("profile mismatch");
                var bio=a.Story.Bio;
                if(a.PrivateDays<0 || a.PrivateDays>Day || (bio==null ? a.PrivateDays!=0 :
                    a.PrivateDays>bio.Days || a.Goal!=bio.Work || !cast.Any(x=>x.Id==a.Habit.Partner && x.Story.Bio.Key==bio.Partner)))
                    throw new FormatException("personal time");
                Life life;
                if(!minds.TryGetValue(a,out life) || a.Mind.Owner!=a.Id || a.Mind.Round!=CurrentRound ||
                    !views.ContainsKey(a) || views[a].Owner!=a.Id || views[a].Round!=CurrentRound ||
                    !life.Power.Consistent(!Has(a,Reflex.Handoff)))
                    throw new FormatException("identity");
                if(life.LastRecall<0 || life.LastRecall>(CurrentRound-1)*7+Day) throw new FormatException("recall time");
                var all=life.Open.Concat(life.Sleeping).ToArray();
                if(all.Select(x=>x.Round).Distinct().Count()!=all.Length) throw new FormatException("duplicate chapter");
                foreach(var c in all)
                {
                    if(c.Round<1 || c.Round>=CurrentRound) throw new FormatException("chapter round");
                    if(legacy)
                    {
                        c.Statements=a.Mind.Past.Where(x=>x.Round==c.Round).ToArray();
                        c.Impressions=views[a].At(c.Round);
                    }
                    if(c.Statements==null || c.Impressions==null ||
                        c.Statements.Any(x=>x.Owner!=a.Id || x.Round!=c.Round) ||
                        c.Impressions.Any(x=>x.Fact.Round!=c.Round) ||
                        c.Exchanges.Any(x=>x.Round!=c.Round || (x.Actor!=a.Id && x.Target!=a.Id)))
                        throw new FormatException("chapter owner");
                }
                if(legacy)
                {
                    RestorePerspective(a);
                    if(Day==7) life.Power.Close();
                }
                if(Day==7 && life.Power.Active) throw new FormatException("authority after end");
                if(!life.Open.OrderBy(x=>x.Round).SelectMany(x=>x.Statements).SequenceEqual(a.Mind.Past) ||
                    !life.Open.OrderBy(x=>x.Round).SelectMany(x=>x.Impressions).SequenceEqual(views[a].Prior()))
                    throw new FormatException("inaccessible testimony");
            }
        }

        partial void HistoricalComparison(ref bool frozen);

        bool FrozenComparison
        {
            get { bool value=false; HistoricalComparison(ref value); return value; }
        }

        // Reconsider a specific relationship only after both an old choice and
        // a costly present response. No access to the other actor's diary.
        void Reconsider(Citizen a,Citizen b,Moment now,int fit,int bond)
        {
            if(FrozenComparison) return;
            var life=minds[a]; var self=lives[a]; var t=Link(a,b);
            if(now.Other!=b.Id || !now.Chose || now.Stake<18 || fit<30 || bond<16 || life.Power.Resolved ||
                life.Power.Declined || self.TurningDay==Day || Has(a,Reflex.Handoff)) return;
            var past=life.Open.OrderByDescending(x=>x.Round).SelectMany(x=>x.Scenes.Reverse())
                .FirstOrDefault(x=>x.Other==b.Id && x.Theme==now.Theme && x.Chose && x.Stake>=18);
            int balance=t.Gratitude+t.Respect+t.Attachment-t.Hurt-t.Fear-t.Strain;
            bool repair=!now.Defensive;
            if((repair ? balance : -balance)<18) return;
            if(Changed(a) && self.Repair==repair)
            {
                // The intention may already have changed while the defensive reflex lags behind.
                if(life.Open.Any(c=>c.Scenes.Any(x=>x.Other==b.Id && x.Chose && x.Stake>=18)) &&
                    life.Power.Reframe(!repair))
                    Log("变式",a.Name+" · "+b.Name+" · "+now.Text+" · "+AbilityName(a)+
                        (repair?" · 接纳":" · 执守"),a);
                return;
            }
            if(past==null) return;
            // Repeated behaviour needs independent corroboration from more than one round.
            if(past.Defensive==now.Defensive && life.Open.Count(c=>c.Scenes.Any(x=>x.Other==b.Id &&
                x.Theme==now.Theme && x.Chose && x.Stake>=18 && x.Defensive==now.Defensive))<2) return;
            self.Repair=repair;
            self.TurningDay=Day;
            self.Changes++;
            Log("转折",a.Name+" · "+b.Name+" · "+past.Text+" → "+now.Text+" · "+
                (repair?a.Story.Alternative:a.Story.Desire),a);
            if(life.Power.Reframe(!repair))
                Log("变式",a.Name+" · "+AbilityName(a)+(repair?" · 接纳":" · 执守"),a);
        }
    }
}
