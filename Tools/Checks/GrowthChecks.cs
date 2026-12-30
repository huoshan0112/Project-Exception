using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        internal static bool OldGrowth;
        partial void CompareR4(ref bool old) { old=OldGrowth; }

        static void GrowthChecks(Action<string,bool> check)
        {
            var station=new GameSession(ScheduleMode.Station);
            var custom=DefaultProfiles.Replace("想由自己安排最后一步","试着允许别人接手")
                .Replace("31,45,51","100,0,100").Replace("40,37,32,24,34,38","8,10,20,40,40,10");
            var altered=new GameSession(ScheduleMode.Station,custom);
            var alternate=altered.Station.Find("lu");
            var normal=station.Station.Find("lu");
            var act=new Moment{Theme=TurningPoint.Promise,Chose=true,Stake=20,Other="shen"};
            check("same event different personal interpretation",alternate.Story.Fit(act.Theme)==8 &&
                normal.Story.Fit(act.Theme)==40 && station.Station.Direction(normal,station.Station.Find("shen"),act) <
                altered.Station.Direction(alternate,altered.Station.Find("shen"),act));
            foreach(string broken in new[]{custom.Replace("100,0,100","101,0,100"),
                custom.Replace("lu|Control","luo|Control"),custom.Replace("lu|Control","lu|Invalid"),
                custom.Substring(custom.IndexOf('\n')+1)})
            {
                bool rejected=false;
                try { new GameSession(ScheduleMode.Station,broken); } catch(FormatException) { rejected=true; }
                check("invalid authorship rejected",rejected);
            }
            altered.Advance(GameSession.End); station.Advance(GameSession.End);
            check("profile edits change real choices",!station.Station.Trace.Where(x=>x.StartsWith("行动|"))
                .SequenceEqual(altered.Station.Trace.Where(x=>x.StartsWith("行动|"))));
            string data=altered.Save();
            var restored=GameSession.Load(data);
            check("old R4 layout imports",GameSession.Load(station.PreviousFormat()).Round==1);
            check("profile survives snapshot and return",restored.Save()==data &&
                restored.NextRound().Station.Find("lu").Story.Desire=="试着允许别人接手" &&
                station.NextRound().Station.Find("lu").Temper.Candor==31);
            var inert=new GameSession(ScheduleMode.Station,DefaultProfiles
                .Replace("lu|Control","lu|Handoff"));
            inert.Advance(GameSession.End);
            check("editing exception eligibility is local",!inert.Station.Eligible("lu") &&
                !inert.Station.minds[inert.Station.Find("lu")].Power.Active && !station.Station.Has(normal,Reflex.Handoff));

            var baseText=DefaultProfiles.Replace("想由自己安排最后一步","只是改写这一句");
            var textOnly=new GameSession(ScheduleMode.Station,baseText);
            textOnly.Advance(GameSession.End);
            check("prose is not executable",station.Station.Trace.Where(x=>x.StartsWith("行动|"))
                .SequenceEqual(textOnly.Station.Trace.Where(x=>x.StartsWith("行动|"))));
            var original=new GameSession(ScheduleMode.District);
            var edited=new GameSession(ScheduleMode.District,custom);
            edited.Advance(4320);
            var resumed=GameSession.Load(edited.Save());
            edited.Advance(GameSession.End);
            resumed.Advance(GameSession.End);
            original.Advance(GameSession.End);
            check("edited district replay and migration",edited.Save()==resumed.Save() &&
                edited.NextRound().Save()==resumed.NextRound().Save() && edited.Save()!=original.Save());
            var old=Sample(true);
            var now=Sample(false);
            int oldRecall=old.Values.Sum(x=>x.Skip(5).Sum()), newRecall=now.Values.Sum(x=>x.Skip(5).Sum());
            check("same seeds fewer recalls "+oldRecall+" -> "+newRecall,newRecall>0 && newRecall*2<oldRecall);
            foreach(var id in VoiceBook.Cast)
            {
                var row=now[id];
                var a=station.Station.Find(id);
                bool capable=!station.Station.Has(a,Reflex.Handoff);
                check("natural "+id+" turns/awake/decline/release/form/fragment/whole/chain "+String.Join("/",row),
                    row[0]>0 && (capable?row[1]>0 && row[4]>0:row[1]+row[4]==0));
            }
            check("autonomous choices include refusal and resolution",now.Values.Sum(x=>x[2])>0 &&
                now.Values.Sum(x=>x[3])>0 && now.Values.Sum(x=>x[7])>0);
        }

        static Dictionary<string,int[]> Sample(bool old)
        {
            var totals=VoiceBook.Cast.ToDictionary(id=>id,id=>new int[8]);
            OldGrowth=old;
            try
            {
                for(int seed=13;seed<=20;seed++)
                {
                    var last=VoiceBook.Cast.ToDictionary(id=>id,id=>-100);
                    var w=Cycles(seed);
                    for(int round=1;round<=16;round++)
                    {
                        w.Run();
                        foreach(var a in w.cast)
                        {
                            var power=w.minds[a].Power;
                            var row=totals[a.Id];
                            if(power.Awakened) row[1]++;
                            if(power.Declined) row[2]++;
                            if(power.Resolved && power.Awakened) row[3]++;
                            foreach(var entry in a.Diary)
                            {
                                var fields=entry.Split('|');
                                if(fields[0]=="成长" || fields[0]=="转折") row[0]++;
                                if(fields[0]=="变式") row[4]++;
                                if(fields[0]!="唤回") continue;
                                int date=(round-1)*7+Int32.Parse(fields[1]);
                                if(!old && date-last[a.Id]<14) throw new Exception("recall cooldown");
                                last[a.Id]=date;
                                row[entry.Contains("片段")?5:entry.Contains("整轮")?6:7]++;
                            }
                        }
                        w=w.Returning();
                    }
                }
            }
            finally { OldGrowth=false; }
            return totals;
        }
    }
}
