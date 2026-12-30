using System;
using System.Linq;
using ProjectException;

static class AwakeningTests
{
    public static void Report()
    {
        var w=CivicWeek.Cycles();
        for(int r=1;r<=12;r++)
        {
            w.Run();
            Console.WriteLine("# 第 "+r+" 轮");
            foreach(string s in w.Trace) Console.WriteLine(s);
            w=w.Returning();
        }
    }
    static bool Decide(Awakening a,string key,AwakeningChoice choice,bool defensive=false)
    {
        return a.Face(key,TurningPoint.Trust,40,30,30,true,defensive,choice);
    }
    static void Boundaries(Action<string,bool> check)
    {
        var one=new Awakening(true,false,false);
        var two=new Awakening(true,false,false);
        check("two participants decide independently",Decide(one,"same",AwakeningChoice.Accept) &&
            Decide(two,"same",AwakeningChoice.Accept,true) && one.Form!=two.Form);
        check("duplicates ignored",!Decide(one,"same",AwakeningChoice.Resolve));
        var again=one.NextLife();
        check("awakening earns recall without use",one.Awakened && !again.Active && again.Threshold<one.Threshold);
        check("no input can give noncandidate a power",!Decide(new Awakening(false,true,true),"test",AwakeningChoice.Accept));
        check("decline closes this round",Decide(again,"decline",AwakeningChoice.Decline) &&
            !Decide(again,"new",AwakeningChoice.Accept) && !again.Awakened);
        check("can reconsider next round",Decide(again.NextLife(),"again",AwakeningChoice.Accept));
        check("resolution ends use but earned memory survives",Decide(two,"let go",AwakeningChoice.Resolve) &&
            two.Awakened && !two.Active && !Decide(two.NextLife(),"again",AwakeningChoice.Accept));
        var end=new Awakening(true,false,false);
        check("last choice before death",end.LastMoment("final",TurningPoint.Loss,40,30,30,true,false,AwakeningChoice.Accept) &&
            !end.Active && end.Awakened && !Decide(end,"late",AwakeningChoice.Resolve));
        var mundane=new Awakening(true,false,false);
        check("no agency, no awakening",!mundane.Face("no",TurningPoint.Loss,40,30,30,false,true,AwakeningChoice.Accept));
        check("retelling cannot promote an event",!Decide(mundane,"no",AwakeningChoice.Accept));
        check("routine repetition cannot farm",Enumerable.Range(1,100).All(i=>
            !mundane.Face("repeat"+i,TurningPoint.Promise,40,30,9,true,true,AwakeningChoice.Accept)));
        CivicWeek.CheckSleeping(check);
    }
    public static void Run(Action<string,bool> check)
    {
        var w=CivicWeek.Cycles();
        Boundaries(check);
        w.Advance();
        check("no automatic powers on ordinary check-in",!w.Trace.Any(x=>x.StartsWith("达成|")));
        w.Run();
        var n=w.Next("luo");
        check("unspent ensemble carries; mask ignored",n.Recalled("shen").Any() && !n.Recalled("luo").Any() &&
            !w.Trace.Any(x=>x.Contains("沈听澜 · 合奏 · 全员")));
        check("replay stable",w.Trace.SequenceEqual(Complete(CivicWeek.Cycles()).Trace));
        var directed=CivicWeek.Cycles();
        check("one voluntary opportunity per day",!directed.OfferAlternative("missing",true) &&
            directed.OfferAlternative("lu",true) && !directed.OfferAlternative("shen",true));
        check("player opportunity cannot grant power",!VoiceBook.Cast.Any(directed.Eligible));
        int divergent=0;
        foreach(var id in VoiceBook.Cast)
        foreach(bool shield in new[]{false,true})
        {
            var copy=CivicWeek.Cycles();
            copy.OfferAlternative(id,shield);
            copy.Run();
            if(!Actions(copy).SequenceEqual(Actions(w))) divergent++;
        }
        check("alternative changes actual work",divergent>0);
        int total=0, unused=0, empty=0;
        for(int seed=13;seed<=20;seed++)
        {
            var play=CivicWeek.Cycles(seed);
            for(int r=0;r<16;r++)
            {
                play.Run();
                var next=play.Returning();
                if(!WeekTests.Valid(play) || next.Outstanding!=0) throw new Exception("schedule");
                var earned=play.Trace.Where(x=>x.StartsWith("觉醒|")).ToArray();
                var uses=play.Trace.Where(x=>x.StartsWith("达成|")).ToArray();
                if(earned.Length==0) empty++;
                foreach(var used in uses)
                    if(!earned.Any(x=>x.Split('|')[2].Split(' ')[0]==used.Split('|')[2].Split(' ')[0] &&
                        int.Parse(x.Split('|')[1])<int.Parse(used.Split('|')[1]))) throw new Exception("power before choice");
                foreach(var id in VoiceBook.Cast)
                {
                    if(play.Eligible(id)!=next.Recalled(id).Any() || next.Eligible(id) || next.Recalled(id).Any(x=>
                        x.StartsWith("触动|") || x.StartsWith("轮末|") || x.StartsWith("镜像|"))) throw new Exception("memory leak");
                }
                total+=earned.Length;
                unused+=earned.Length-uses.Length;
                play=next;
            }
        }
        check("128 weeks, "+total+" awakenings, "+unused+" unused, "+empty+" quiet weeks",unused>0 && empty>0);
    }
    static CivicWeek Complete(CivicWeek w) { w.Run(); return w; }
    static System.Collections.Generic.IEnumerable<string> Actions(CivicWeek w)
    {
        return w.Trace.Where(x=>x.StartsWith("行动|"));
    }
}
namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        internal static void CheckSleeping(Action<string,bool> check)
        {
            var w=Cycles();
            var a=w.Find("lu");
            var b=w.Find("shen");
            var life=w.minds[a];
            var scene=new Moment { Key="old",Other=b.Id,Theme=TurningPoint.Trust,Text="old encounter" };
            for(int r=1;r<=3;r++) life.Sleeping.Add(new Chapter {
                Round=r,Chain=r==1 ? 1 : 2,Entries=new[]{"private "+r},Scenes=new[]{scene} });
            w.RecallScene(a,new Moment{Other="xu",Theme=TurningPoint.Trust},100);
            check("different partner does not recall",!a.Previous.Any());
            w.RecallScene(a,scene,80);
            w.RecallScene(a,scene,80);
            check("fragment once",a.Previous.SequenceEqual(new[]{"old encounter"}));
            w.RecallScene(a,scene,93);
            check("one chapter only",a.Previous.Contains("private 3") && !a.Previous.Contains("private 2"));
            life.Sleeping.Add(new Chapter {Round=4,Chain=2,Entries=new[]{"private 4"},Scenes=new[]{scene}});
            w.RecallScene(a,scene,100);
            check("chain bounded by gap",a.Previous.Contains("private 2") && a.Previous.Contains("private 4") &&
                !a.Previous.Contains("private 1") && !b.Previous.Any() && !w.Eligible(a.Id));
            var start=Cycles();
            start.Run();
            var old=start.Returning();
            old.Run();
            var third=old.Returning();
            check("two full subjective diaries",third.Recalled("lu").SequenceEqual(
                start.Find("lu").Diary.Concat(old.Find("lu").Diary)));
            check("lost chain inaccessible",!third.Recalled("shen").Any() && third.minds[third.Find("shen")].Sleeping.Count==1);
            check("faint initial reactions only",third.cast.All(x=>third.cast.All(y=>Math.Abs(third.Link(x,y).Intuition)<=1)));
        }
    }
}
