using System;
using System.Linq;
using ProjectException;

static class SnapshotChecks
{
    internal static void Run(Action<string,bool> test)
    {
        CivicWeek.ContinuityChecks(test);
        CivicWeek.CanonChecks(test,false);
        TrainChecks.Run(test,false);
        foreach(ScheduleMode mode in Enum.GetValues(typeof(ScheduleMode)))
        {
            var marked=new GameSession(mode);
            marked.Advance(GameSession.Midnight);
            marked.ProbePeople(true);
            var loaded=GameSession.Load(marked.Save());
            loaded.ProbePeople(false);
            test("seven non-replayable memories and 42 directed ties "+mode,loaded.Save()==marked.Save());
            var s=new GameSession(mode);
            s.Advance(GameSession.Midnight*3);
            string data=s.Save();
            test("legacy import "+mode,GameSession.Load(s.Replay()).Save()==data);
            foreach(string invalid in new[]{data.Substring(0,data.Length-4),data.Replace("r47-a","unknown"),
                data.Substring(0,data.Length-8)+"AAAA"+data.Substring(data.Length-4)})
            {
                bool failed=false;
                try { GameSession.Load(invalid); } catch(FormatException) { failed=true; }
                test("reject damaged or unknown "+mode,failed && s.Save()==data);
            }
            test("snapshot not input replay "+mode,data.StartsWith("world-1|"));
            var copy=GameSession.Load(data);
            test("canonical roundtrip "+mode,copy.Save()==data);
            copy.Advance(GameSession.End);
            test("snapshot isolation "+mode,s.Save()==data);
            s.Advance(GameSession.End);
            test("same future "+mode,s.Save()==copy.Save());
            for(int r=2;r<=6;r++)
            {
                s=s.NextRound(); copy=GameSession.Load(copy.Save()).NextRound();
                if(s.Round!=r || copy.Round!=r) throw new Exception("round");
                for(int d=1;d<=7;d++)
                {
                    s.Advance(d*1440); copy.Advance(d*1440);
                    if(s.Save()!=copy.Save()) throw new Exception(mode+" mismatch R"+r+" D"+d);
                    copy=GameSession.Load(copy.Save());
                }
            }
            test("six rounds, reload every day "+mode,true);
        }
    }
}

namespace ProjectException
{
    public sealed partial class GameSession
    {
        internal void ProbePeople(bool seed)
        {
            if(mode==ScheduleMode.Station) ((StationSchedule)schedule).week.ProbePeople(seed);
            else ((DistrictSchedule)schedule).week.ProbePlans(seed);
        }
    }
    public sealed partial class CivicWeek
    {
        internal void ProbePeople(bool seed)
        {
            for(int i=0;i<7;i++)
            {
                var a=cast[i]; var b=cast[(i+1)%7];
                var incident=new Incident(a.Id,b.Id,Sign.Conflict,a.Mind.Round,Day);
                string topic="private/"+a.Id;
                if(seed)
                {
                    a.Mind.Observe(topic,false,Day,Day+1);
                    views[a].Add(incident,99,Day);
                    a.Diary.Add(topic);
                    for(int j=0;j<7;j++) if(i!=j) Link(a,cast[j]).Guilt=10*i+j;
                }
                if(!a.Diary.Contains(topic) || !views[a].Knows(incident) ||
                    !a.Mind.Now.Any(x=>x.Topic==topic && !x.Value && x.Owner==a.Id) ||
                    b.Mind.Now.Any(x=>x.Topic==topic)) throw new Exception("lost or leaked belief "+a.Id);
                for(int j=0;j<7;j++) if(i!=j && Link(a,cast[j]).Guilt!=10*i+j)
                    throw new Exception("directed tie "+a.Id);
            }
        }
        public sealed partial class Campaign
        {
            internal void ProbePlans(bool seed)
            {
                w.ProbePeople(seed);
                foreach(var a in w.cast)
                {
                    var x=city.Actors[a];
                    if(seed) x.Expected="private plan/"+a.Id;
                    if(x.Expected!="private plan/"+a.Id) throw new Exception("plan lost");
                }
                if(!letters.Any(x=>!x.Closed) || letters.Any(x=>x.Sender!=w.Find(x.Sender.Id) ||
                    x.To!=w.Find(x.To.Id)) || !Consistent()) throw new Exception("appointment identity");
            }
        }
    }
}
