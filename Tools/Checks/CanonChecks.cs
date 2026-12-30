using System;
using System.IO;
using System.Linq;

namespace ProjectException
{
    public sealed partial class GameSession
    {
        internal string Old45() { return Encode(5); }
        internal CivicWeek CanonWorld { get { return ((DistrictSchedule)schedule).week.PersonalWorld; } }
    }
    public sealed partial class CivicWeek
    {
        static string CanonText()
        {
            return File.ReadAllText(Path.Combine(Environment.GetEnvironmentVariable("EXCEPTION_VOICES"),"..","NanHuiV1.txt"));
        }
        internal static void CanonChecks(Action<string,bool> check,bool report)
        {
            string text=CanonText();
            var normal=new GameSession();
            normal.Advance(GameSession.Midnight);
            check("R45 layout migration",GameSession.Load(normal.Old45()).Save()==normal.Save());
            foreach(var broken in new[]{text.Replace("|chen|陈","|su|陈"),text.Replace("|84,2|","|101,2|"),
                text.Replace("|gu|Transit","|lin|Transit"),text.Replace("|Timing,Timing","|Bad,Timing")})
            {
                bool rejected=false;
                try { new GameSession(ScheduleMode.District,broken); } catch(FormatException) { rejected=true; }
                check("invalid V1 rejected",rejected);
            }
            PersonalEvidence(check,text);
            var first=new GameSession(ScheduleMode.District,text);
            var world=first.CanonWorld;
            string rows=String.Join("\n",text.Split('\n').Reverse());
            check("stable authored order",new GameSession(ScheduleMode.District,rows).Save()==first.Save());
            check("unknown citizen not accepted",!first.AssistCitizen(1,0,"unlisted"));
            check("seven authored projects",world.cast.All(a=>a.Name==a.Story.Bio.Name && a.Habit.Partner!=a.Id));
            for(int r=1;r<=3;r++)
            {
                for(int d=0;d<7;d++)
                {
                    var save=first.Save();
                    var resumed=GameSession.Load(save);
                    int next=(d+1)*GameSession.Midnight;
                    first.Advance(next); resumed.Advance(next);
                    check("V1 day continuation "+r+"/"+d,first.Save()==resumed.Save());
                }
                var w=first.CanonWorld;
                check("V1 identities and private time "+r,w.cast.All(a=>a.Name==a.Story.Bio.Name &&
                    a.PrivateDays<=a.Story.Bio.Days && !w.CanUse(a)) && !w.Eligible("luo"));
                check("no prototype powers "+r,!first.DecisionAudit().Any(x=>x.Contains("觉醒 · ") && powers.Skip(1).Any(y=>x.Contains(" · "+y+" · "))));
                check("associations at most once per life "+r,w.cast.All(a=>a.Diary.Count(x=>x.StartsWith("联想|"))<=1));
                if(report) foreach(var line in first.DecisionAudit()) Console.WriteLine(r+" "+line);
                if(r==1)
                {
                    check("unfinished task actually set aside",first.DecisionAudit().Any(x=>x.Contains(" 私事 · ") && x.Contains(" · 暂缓")));
                    check("judgement revised after contact",first.DecisionAudit().Any(x=>x.Contains(" 改观 · ")));
                    Compare(check,text,first);
                }
                first=GameSession.Load(first.Save()).NextRound();
            }
        }

        static void PersonalEvidence(Action<string,bool> check,string text)
        {
            var w=Cycles();
            w.Configure(text);
            foreach(var a in w.cast)
            {
                var b=w.Find(a.Habit.Partner);
                var cue=a.Story.Bio.Echo.Cue;
                var v=w.views[a];
                var control=new MotiveView(a.Id,1,true,Lens(a));
                var seen=new Incident(a.Id,b.Id,cue,1,1);
                check("no evidence no judgement "+a.Name,v.Read(b.Id,1).Count==0 && w.Appraisal(a,b)==0);
                control.Add(seen,100,1);
                v.Add(seen,100,1);
                var x=v.Read(b.Id,1); var y=control.Read(b.Id,1);
                check("specific memory changes interpretation "+a.Name,(x.Lead!=y.Lead || x.Margin!=y.Margin)
                    && x.Count==1 && !v.Add(seen,100,1) && v.Read(b.Id,0).Count==0 &&
                    v.Next(false).Read(b.Id,1).Count==0);
                var hearsay=new MotiveView(a.Id,1,true,Lens(a),a.Story.Bio.Echo);
                var generic=new MotiveView(a.Id,1,true,Lens(a));
                var third=w.cast.First(t=>t!=a && t!=b);
                var rumor=new Incident(third.Id,b.Id,cue,1,1);
                check("rumor not autobiography "+a.Name,hearsay.Add(rumor,75,1) && generic.Add(rumor,75,1) &&
                    hearsay.Read(b.Id,1).Margin==generic.Read(b.Id,1).Margin);
                w.Day=1;
                check("private time competes with unfinished work "+a.Name,
                    !w.TakeTime(a,200) && w.TakeTime(a,0) && a.PrivateDays==1 && a.Done==0);
            }
        }
        static void Compare(Action<string,bool> check,string text,GameSession first)
        {
            foreach(var pair in new[]{
                new[]{"personality","44,87,39","44,87,95"},
                new[]{"experience","|Paid|0,0,6,0","|Paid|6,-6,-6,0"},
                new[]{"memoryGu","|Paid|0,0,6,0","|Paid|0,-6,6,0"},
                new[]{"memoryLin","|Paid|6,0,0,0","|Paid|0,0,6,0"},
                new[]{"memoryZhou","|Verified|5,0,0,0","|Verified|0,0,6,0"},
                new[]{"memoryFu","|Verified|0,4,0,0","|Verified|0,0,6,0"},
                new[]{"memoryChen","|Paid|0,5,0,0","|Paid|0,0,6,0"},
                new[]{"fixation","|91,4,10|","|35,4,10|"},
                new[]{"private","|84,2|","|100,2|"},
                new[]{"sensitivity","24,40,29,38,19,36","24,5,5,5,19,36"}})
            {
                var altered=new GameSession(ScheduleMode.District,text.Replace(pair[1],pair[2]));
                altered.Advance(GameSession.End);
                var delta=Actions(altered).Except(Actions(first)).FirstOrDefault() ?? Actions(first).Except(Actions(altered)).FirstOrDefault();
                if(pair[0].StartsWith("memory",StringComparison.Ordinal))
                {
                    Console.WriteLine("OBSERVE "+pair[0]+" "+(delta??"same actions"));
                    continue;
                }
                check("action delta "+pair[0]+" "+delta,delta!=null);
                if(pair[0]=="experience")
                    check("memory changes actual request",altered.DecisionAudit().Any(x=>x.Contains("顾野 → 林晚舟 约办") &&
                        !first.DecisionAudit().Contains(x)) && Actions(altered).Except(Actions(first)).Any(x=>x.Contains("顾野 → 林晚舟 约办")));
            }
            foreach(var row in text.Split('\n').Where(x=>x.Contains("|") && !x.StartsWith("#")))
            {
                var fields=row.Trim().Split('|');
                fields[17]="100,7";
                fields[13]="10,"+fields[13].Substring(fields[13].IndexOf(',')+1);
                var changed=new GameSession(ScheduleMode.District,text.Replace(row.Trim(),String.Join("|",fields)));
                changed.Advance(GameSession.End);
                string name=fields[9];
                var own=Actions(changed).Where(x=>x.Substring(3).StartsWith(name+" ",StringComparison.Ordinal) || x.Contains("私事 · "+name+" · "));
                check("editable competing priorities "+name,own.Except(Actions(first)).Any());
            }
            var another=new GameSession(ScheduleMode.District,text);
            another.Submit(1,0,SessionAction.TravelToDistrict);
            another.Advance(3);
            check("intervention accepted",another.AssistCitizen(2,another.Revision,"he"));
            another.Advance(GameSession.End);
            Console.WriteLine("ASSIST "+Actions(another).Except(Actions(first)).FirstOrDefault());
            check("intervention changes agency",!Actions(first).SequenceEqual(Actions(another)));
        }
        static string[] Actions(GameSession session)
        {
            return session.DecisionAudit().Where(x=>x.Contains(" 预留第") || x.Contains(" 暂缓求助") || x.Contains(" 自办「") || x.Contains(" 约办「") || x.Contains(" 私事 · ")).Select(x=>x.Split('，')[0].Split(new[]{" · 想让"," · 互换"," · 先保"," · 真心"},StringSplitOptions.None)[0]).ToArray();
        }
    }
}
