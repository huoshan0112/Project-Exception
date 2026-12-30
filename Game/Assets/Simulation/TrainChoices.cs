using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        // Each option competes with staying at work. Only the owner's biography,
        // personal obligations, remembered ties and the public timetable enter here.
        internal IEnumerable<TrainField.Visitor> Candidates()
        {
            foreach(var a in cast)
            {
                var b=a.Story.Bio;
                if(b==null) throw new ArgumentException("V1 biographies required");
                int urgency=PersonalPull(a)/3+a.Goal.Drive/2;
                int shortcut=(100-a.Temper.Caution)/2+a.Story.Fit(TurningPoint.Abandonment)-b.PublicBias/2;
                int rescue=a.Temper.Solidarity/2+a.Story.Fit(TurningPoint.Sacrifice)+b.PublicBias/2;
                int seal=a.Temper.Caution/2+a.Story.Fit(TurningPoint.Loss)-a.Temper.Solidarity/5;
                if(Changed(a))
                {
                    if(lives[a].Repair) rescue+=12;
                    else seal+=12;
                }
                int best=Math.Max(shortcut,Math.Max(rescue,seal));
                if(best<=urgency) continue;
                var aim=best==rescue?TrainOutcome.Evacuation:best==seal?TrainOutcome.Seal:TrainOutcome.Tunnel;
                yield return new TrainField.Visitor(b.Key,a.Name,aim,best-urgency);
            }
        }

        public sealed partial class Campaign
        {
            internal void ApplyField(TrainOutcome result)
            {
                // Domain effect on existing work. Extra progress can release an
                // outstanding appointment through the ordinary settlement rules.
                foreach(var a in w.cast)
                {
                    if(a.Left<=0) continue;
                    bool opened=result==TrainOutcome.Tunnel && a.Need==Skill.Transit;
                    bool helped=result==TrainOutcome.Evacuation && a.Need==Skill.Witness;
                    bool protectedClock=result==TrainOutcome.Seal && a.Need==Skill.Timing;
                    if(!opened && !helped && !protectedClock) continue;
                    Note(a.Name+" 收到车站消息，推进「"+a.Task+"」");
                    w.Log("站务",a.Name+"看见车站公告 · "+result,a);
                    Apply(a,!a.Preparing,1);
                }
            }
        }
    }

    public sealed partial class GameSession
    {
        [SinceField] TrainField train;
        public TrainField Train { get { return train; } }
        public int CrossingMinutes { get { return train==null?3:train.Fastest.Minutes; } }
        void OpenTrain()
        {
            train=new TrainField(((DistrictSchedule)schedule).week.PersonalWorld.Candidates());
        }
        public static GameSession LastTrain(string profiles)
        {
            if(String.IsNullOrWhiteSpace(profiles)) throw new ArgumentException("V1 biographies required");
            var session=new GameSession(ScheduleMode.District,profiles);
            session.OpenTrain();
            return session;
        }
        public IEnumerable<TrainMove> TrainOptions()
        {
            return CanActAtTrain?train.Options(Minute):Enumerable.Empty<TrainMove>();
        }
        public bool CanActAtTrain
        {
            get { return train!=null && district && !Moving && Minute<TrainField.End && lastAction!=Minute; }
        }
    }
}
