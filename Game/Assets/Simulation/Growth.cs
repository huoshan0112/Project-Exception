using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        // A single act can carry multiple meanings. Only personal observations count.
        int Resonance(Citizen a,Moment e,Tie t)
        {
            int fit=a.Story.Fit(e.Theme);
            if(!GrowthEnabled || !e.Chose) return fit;
            int secondary=0;
            if(t.Caught || t.Revealed>0 || t.Lied || t.Respect>=20 && e.Theme==TurningPoint.Trust)
                secondary=Math.Max(secondary,a.Story.Fit(TurningPoint.Truth));
            if(t.Missed || t.SawMiss || t.Broken>0)
                secondary=Math.Max(secondary,a.Story.Fit(TurningPoint.Abandonment));
            if(t.Recognized || t.Received>0 && t.Sent>0)
                secondary=Math.Max(secondary,a.Story.Fit(TurningPoint.Trust));
            if(t.Delivered>0 && e.Theme==TurningPoint.Sacrifice)
                secondary=Math.Max(secondary,a.Story.Fit(TurningPoint.Promise));
            if(e.Stake>=22 && a.Left>0 && e.Theme!=TurningPoint.Truth)
                secondary=Math.Max(secondary,a.Story.Fit(e.Defensive?TurningPoint.Loss:TurningPoint.Sacrifice));
            return Math.Max(fit,secondary-3);
        }

        partial void CompareR4(ref bool old);
        bool GrowthEnabled
        {
            get { bool old=false; CompareR4(ref old); return natural && !old && !FrozenComparison; }
        }

        // Signed willingness to relinquish control. Never grants memory or an action right.
        int Direction(Citizen a,Citizen b,Moment e)
        {
            var p=a.Temper; var t=Link(a,b);
            int support=t.Gratitude+t.Respect+t.Attachment;
            int risk=t.Hurt+t.Fear+t.Strain+t.Rivalry;
            int social=Math.Max(-32,Math.Min(32,(support-risk)/3));
            int temperament=(p.Solidarity+p.Candor-2*p.Caution)/7;
            int previous=0;
            foreach(var chapter in minds[a].Open.OrderByDescending(x=>x.Round).Take(3))
            {
                var last=chapter.Scenes.LastOrDefault(x=>x.Other==b.Id && x.Chose);
                if(last!=null) previous+=last.Defensive?-4:4;
            }
            return social+temperament+previous+(e.Defensive?-18:12)+t.Intuition*2;
        }

        void LearnFromChoice(Citizen a,Citizen b,Moment e,int fit,int bond)
        {
            var l=minds[a]; var s=lives[a];
            if(!e.Chose || fit<28 || e.Stake<18 || l.Power.Resolved || l.Power.Declined) return;
            int direction=Direction(a,b,e);
            int prior=l.Scenes.Count(x=>x!=e && x.Chose && x.Other==b.Id && x.Stake>=18 && (x.Theme!=e.Theme || x.Defensive!=e.Defensive));
            int weight=fit+bond+e.Stake;
            bool linked=l.Open.Any(x=>x.Scenes.Any(m=>m.Other==b.Id && m.Chose && (m.Theme!=e.Theme || m.Defensive!=e.Defensive)));
            bool repair=direction>0;
            if((linked || prior>0) && weight>=72 && Math.Abs(direction)>=26 &&
                (s.TurningDay<=0 || Day-s.TurningDay>=2) && (!Changed(a) || s.Repair!=repair))
            {
                s.Repair=repair; s.TurningDay=Day; s.Changes++;
                Log("成长",a.Name+" · "+b.Name+" · "+e.Text+" · "+
                    (repair?a.Story.Alternative:a.Story.Desire),a);
            }
            // A current exception can follow a changed intention. Handoff has no active power.
            if(Changed(a) && s.Repair==repair && (linked || prior>0) && Math.Abs(direction)>=28 &&
                weight>=76 && l.Power.Reframe(!repair))
                Log("变式",a.Name+" · "+b.Name+" · "+e.Text+" · "+powers[Motif(a)]+
                    (repair?" · 接纳":" · 执守"),a);
        }

        AwakeningChoice Intention(Citizen a,Citizen b,Moment e,AwakeningChoice initial)
        {
            if(!GrowthEnabled || initial!=AwakeningChoice.Accept || !e.Chose || e.Stake<18) return initial;
            var l=minds[a]; var t=Link(a,b); var s=lives[a];
            int familiar=l.Open.Count(x=>x.Scenes.Any(m=>m.Other==b.Id && m.Chose));
            int direction=Direction(a,b,e);
            int pressure=t.Guilt+t.Fear+t.Hurt+t.Strain;
            if(!l.Power.Awakened && familiar>0 && e.Defensive && direction<0 &&
                l.Fatigue>=2 && l.Fatigue*6+pressure+a.Temper.Caution>110+t.Gratitude)
                return AwakeningChoice.Decline;
            if(l.Power.Active && Changed(a) && s.Repair && familiar>=2 && !e.Defensive &&
                pressure==0 && direction>=45 && t.Received>0 && t.Sent>0)
                return AwakeningChoice.Resolve;
            return initial;
        }

        int RecallStrength(Citizen a,Moment e,int score)
        {
            var l=minds[a]; int date=(a.Mind.Round-1)*7+Day;
            if((l.LastRecall>0 && date-l.LastRecall<14) || e.Stake<20) return 0;
            var past=l.Sleeping.OrderByDescending(x=>x.Round).SelectMany(x=>x.Scenes)
                .FirstOrDefault(x=>x.Other==e.Other && x.Theme==e.Theme);
            if(past==null) return 0;
            bool contrast=past.Defensive!=e.Defensive || past.Chose!=e.Chose;
            bool distinct=l.Scenes.Any(x=>x!=e && x.Other==e.Other && x.Theme!=e.Theme && x.Chose);
            if(!contrast && (!distinct || e.Stake<=past.Stake)) return 0;
            return score-(contrast?0:8)-(distinct?0:5);
        }
    }
}
