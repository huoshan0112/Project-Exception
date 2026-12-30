using System;
using System.Linq;
namespace ProjectException
{
    // Synthetic preconditions kept out of the shipped Unity assembly.
    public sealed partial class CivicWeek
    {
        internal static void InnerBoundaries(Action<string,bool> check)
        {
            var w=BeforeAwakening();
            w.Day=5;
            var a=w.Find("tang");
            var b=w.Find("xu");
            var leader=w.Find("shen");
            var t=w.Link(a,b);
            t.Failed=1; t.Guilt=70; t.Gratitude=35; t.LastFailure=3;
            w.lives[a].TurningDay=3; w.lives[a].Repair=true;
            foreach(var c in w.cast) w.jobs[c]=new Shift { Host=c,Worker=c };
            int guess=t.Reputation;
            b.Mind.Observe("reliability/"+a.Id,false,3,8);
            b.Mind.Observe("hurt",true,2,8);
            b.Mind.Observe("hurt",true,3,8);
            w.views[b].Add(new Incident(b.Id,a.Id,Sign.Missed,1,3),100,3);
            check("changing private opinion cannot update actor estimate",guess==t.Reputation);
            w.SecondThoughts();
            check("apology refused without assigning shift",w.trace.Any(x=>x.StartsWith("谢绝|")) && w.jobs[a].Host==a &&
                w.Trust(b,a)==20);
            w.lives[leader].TurningDay=4;
            var pair=new[]{new Shift{ Host=b,Worker=b },new Shift{ Host=b,Worker=leader }};
            w.Link(b,leader).Hurt=22;
            w.Review(b,pair);
            check("veto keeps independent shifts",pair.All(x=>!x.Sync) &&
                w.trace.Any(x=>x.StartsWith("合奏边界|") && x.Contains("保留分班")));
            check("declined sync earns no memory chance",!w.Eligible(leader.Id));
            w.Link(b,leader).Hurt=0;
            w.Review(b,pair);
            check("consent allows sync",pair.All(x=>x.Sync));
            check("no shared unlock",w.Eligible(leader.Id) && !w.Eligible(b.Id));
            w.Review(b,pair);
            check("attainment recorded once",w.trace.Count(x=>x.StartsWith("达成|"))==1);
            w.Realized(b,Reflex.Include,"wrong","ignored");
            check("wrong power not accepted",!w.Eligible(b.Id));
        }
    }
}
