using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class GameSession
    {
        internal CivicWeek Station { get { return ((StationSchedule)schedule).week; } }
        internal string OldFormat() { return Encode(3); }
        internal string PreviousFormat() { return Encode(4); }
    }
    public sealed partial class CivicWeek
    {
        static bool Choose(Awakening p,string key,AwakeningChoice choice)
        {
            return p.Face(key,TurningPoint.Trust,40,30,30,true,true,choice);
        }

        internal static void ContinuityChecks(Action<string,bool> check)
        {
            var session=new GameSession(ScheduleMode.Station);
            var initial=session.Station;
            var source=initial.Find("lu");
            var witness=initial.Find("shen");
            var report=witness.Mind.Observe("wrong",false,0,20);
            source.Mind.Receive(report,0,60);
            var allegation=new Incident(witness.Id,"ji",Sign.Missed,1,1);
            initial.views[source].Add(allegation,80,1);
            initial.Log("亲历","before awakening",source);
            session.Advance(GameSession.End);
            var invalid=GameSession.Load(session.Save());
            var fake=new Awakening(true,false,false);
            Choose(fake,"invalid",AwakeningChoice.Accept);
            fake.Close();
            invalid.Station.minds[invalid.Station.Find("luo")].Power=fake;
            bool rejected=false;
            try { GameSession.Load(invalid.Save()); } catch(FormatException) { rejected=true; }
            check("recomputed checksum cannot turn noncandidate into holder",rejected);
            var legacy=GameSession.Load(session.OldFormat());
            check("R3 first round migrates without new rights",legacy.Save()==session.Save());
            for(int r=1;r<=3;r++)
            {
                if(r>1) session.Advance(GameSession.End);
                var w=session.Station;
                var a=w.Find("lu");
                // Controlled final decision, independent of the natural path exercised in the sweep.
                var power=new Awakening(true,r>1,r>1);
                w.minds[a].Power=power;
                check("last moment earns unused memory "+r,power.LastMoment("end",TurningPoint.Promise,40,30,30,
                    true,true,AwakeningChoice.Accept) && !w.CanUse(a));
                session=GameSession.Load(session.Save()).NextRound();
                w=session.Station; a=w.Find("lu");
                check("own history without authority "+r,w.minds[a].Open.Count==r &&
                    a.Previous.Any(x=>x.Contains("before awakening")) && !w.CanUse(a) && !w.Eligible(a.Id) &&
                    a.Mind.Past.Single(x=>x.Topic=="wrong").Origin=="shen" && w.views[a].Knows(allegation) &&
                    a.Mind.Read("wrong",0)==Belief.Unknown && !w.views[w.Find("ji")].Knows(allegation));
                if(r==1) check("R3 existing chapter migrates",GameSession.Load(session.OldFormat()).Save()==session.Save());
            }
            session.Advance(GameSession.End);
            var old=session.Station;
            var past=old.Find("lu");
            var declined=new Awakening(true,true,true);
            old.minds[past].Power=declined;
            Choose(declined,"decline",AwakeningChoice.Decline);
            declined.Close();
            session=GameSession.Load(session.Save()).NextRound();
            session=GameSession.Load(session.Save());
            var gap=session.Station;
            var person=gap.Find("lu");
            var life=gap.minds[person];
            check("interrupted chain hides all structured observations",life.Sleeping.Count==3 && !life.Open.Any() &&
                !person.Previous.Any() && !person.Mind.Past.Any() && !gap.views[person].Knows(allegation) &&
                life.Power.Threshold==84 && !gap.CanUse(person));
            var memory=new Moment { Other="shen",Theme=TurningPoint.Promise,Key="private",
                Chose=true,Defensive=true,Stake=25,Text="a promise" };
            foreach(var chapter in life.Sleeping) chapter.Scenes=new[]{memory};
            gap.RecallScene(person,memory,80);
            check("fragment is not proof of a broken promise",!gap.Link(person,gap.Find("shen")).Missed &&
                !gap.views[person].Knows(allegation) && !person.Mind.Past.Any());
            gap.RecallScene(person,memory,97);
            check("chain recall preserves source without reviving powers",life.Open.Count==3 &&
                gap.views[person].Knows(allegation) && person.Mind.Past.Any(x=>x.Topic=="wrong") &&
                person.Mind.Read("wrong",0)==Belief.Unknown && !gap.CanUse(person) &&
                GameSession.Load(session.Save()).Save()==session.Save());
            check("reawakening after a gap",Choose(life.Power,"again",AwakeningChoice.Accept));
            gap.Day=2;
            var partner=gap.Find("shen");
            var tie=gap.Link(person,partner);
            tie.Gratitude=90;
            var now=new Moment {Other=partner.Id,Theme=TurningPoint.Promise,Key="new",Stake=28,Chose=true,Text="kept"};
            gap.Reconsider(person,gap.Find("ji"),now,40,30);
            check("unrelated partner cannot reshape",gap.Guarded(person) && !gap.Changed(person));
            life.Today.Add(now);
            gap.Consider(person);
            check("old defensive promise plus costly trust changes motive and form",
                gap.SelfWeight(person)==-18 && !gap.Guarded(person) && gap.CanUse(person) &&
                life.Power.Form==AwakeningForm.Open && gap.Has(person,Reflex.Control));
            var weary=Cycles();
            var clerk=weary.Find("liang");
            weary.lives[clerk].Continuity=3;
            weary.minds[clerk].Fatigue=8;
            weary.Link(clerk,weary.Find("lu")).Fear=90;
            weary.Scene(clerk,weary.Find("lu"),TurningPoint.Truth,30,true,true,"another allegation");
            weary.Consider(clerk);
            check("fatigue plus defensive pressure can decline without scripted choice",
                weary.minds[clerk].Power.Declined && !weary.Eligible(clerk.Id) && !weary.CanUse(clerk));
            CheckResolution(check);
            NaturalHistory(check);
            GrowthChecks(check);
        }

        internal static void NaturalHistory(Action<string,bool> check)
        {
            int awaken=0, recall=0, change=0, form=0, decline=0, release=0, noUse=0;
            for(int seed=13;seed<=20;seed++)
            {
                var w=Cycles(seed);
                for(int r=1;r<=16;r++)
                {
                    w.Run();
                    w.CheckIdentity(false);
                    var next=w.Returning();
                    next.CheckIdentity(false);
                    foreach(var a in w.cast)
                    {
                        var b=next.Find(a.Id);
                        var today=w.minds[a]; var future=next.minds[b];
                        if(today.Power.Awakened)
                        {
                            awaken++;
                            if(!w.achieved.Contains(a)) noUse++;
                            if(future.Open.Count!=today.Open.Count+1 || future.Open.Last().Round!=r ||
                                !future.Open.Last().Entries.SequenceEqual(a.Diary)) throw new Exception("broken chapter");
                        }
                        else if(future.Open.Count!=0 || b.Previous.Any() || b.Mind.Past.Any() ||
                            future.Sleeping.Count!=today.Open.Count+today.Sleeping.Count) throw new Exception("unearned recall");
                        if(next.CanUse(b) || future.Power.Awakened || future.Power.Resolved!=today.Power.Resolved ||
                            b.Story.Memory!=a.Story.Memory) throw new Exception("identity drift");
                        if(today.Power.Declined) decline++;
                        if(today.Power.Resolved && today.Power.Awakened) release++;
                    }
                    recall+=w.trace.Count(x=>x.StartsWith("唤回|"));
                    change+=w.trace.Count(x=>x.StartsWith("转折|") && x.Contains(" → "));
                    form+=w.trace.Count(x=>x.StartsWith("变式|"));
                    w=next;
                }
            }
            check("R4.5 natural 896 person-rounds awake="+awaken+" unused="+noUse+" recall="+recall+
                " reconsider="+change+" form="+form+" decline="+decline+" release="+release,awaken>0 && noUse>0 && recall>0 && change>0 && form>0);
        }

        static void CheckResolution(Action<string,bool> check)
        {
            var s=new GameSession(ScheduleMode.Station);
            var w=s.Station; var a=w.Find("liang");
            var p=w.minds[a].Power;
            check("cannot resolve before awakening",!Choose(p,"premature",AwakeningChoice.Resolve));
            Choose(p,"awake",AwakeningChoice.Accept);
            w.lives[a].Changes=3;
            w.Link(a,w.Find("lu")).Gratitude=90;
            w.Scene(a,w.Find("lu"),TurningPoint.Truth,30,true,false,"admitted");
            w.Consider(a);
            check("resolution ends use but not earned history",p.Resolved && !w.CanUse(a) && w.Eligible(a.Id));
            s=GameSession.Load(s.Save());
            s.Advance(GameSession.End);
            s=GameSession.Load(s.Save()).NextRound();
            w=s.Station; a=w.Find("liang"); p=w.minds[a].Power;
            check("resolution cannot be undone by loading",w.Recalled("liang").Any() && !w.Eligible(a.Id) &&
                p.Resolved && !Choose(p,"again",AwakeningChoice.Accept) && !w.CanUse(a));
            s.Advance(GameSession.End);
            var next=GameSession.Load(s.Save()).NextRound().Station;
            check("no extra round after release",!next.Recalled("liang").Any() &&
                next.minds[next.Find("liang")].Power.Resolved);
        }
    }
}
