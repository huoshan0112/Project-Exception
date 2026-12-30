using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        public sealed partial class Campaign
        {
            internal static void ExchangeChecks(Action<string,bool> check)
            {
                var s=Intrigue().Begin();
                while(s.Day<7) s.NextDay();
                var a=s.w.Find(VoiceBook.Cast.First(s.Awake));
                var b=s.w.Find("luo");
                var third=s.w.cast.First(x=>x!=a && x!=b);
                int unseen=s.w.minds[third].Observed.Count;
                var kinds=new[]{ExchangeKind.Protest,ExchangeKind.Confront,
                    ExchangeKind.DeadlineChallenge,ExchangeKind.EmptyFiling};
                foreach(var k in kinds) s.Record(b,a,"unrelated display","…",k);
                var observed=s.w.minds[a].Observed;
                check("only parties see exchange",s.w.minds[third].Observed.Count==unseen &&
                    s.w.minds[b].Observed.Last()==observed.Last());
                check("ordered event identity",observed.Last().Day==7 && observed.Last().Round==s.Round &&
                    observed.Select(e=>e.Sequence).Distinct().Count()==observed.Count);
                var next=s.Return();
                var u=next.w.Find(a.Id); var v=next.w.Find(b.Id);
                foreach(var k in kinds)
                    check("directional, personal recall "+k,next.w.Recalls(u,v,u,k) &&
                        !next.w.Recalls(v,v,u,k) && !next.w.Recalls(u,u,u,k));
                int score=next.Risk(u,v);
                for(int i=0;i<u.Previous.Count;i++) u.Previous[i]="renamed / localized";
                check("cosmetic rewrite cannot change risk",score==next.Risk(u,v));
                var life=next.w.minds[u];
                life.Sleeping.AddRange(life.Open); life.Open.Clear();
                u.Previous.Add(v.Name+" → "+u.Name+" · 异议");
                check("forged text cannot restore sleeping protest",next.Risk(u,v)==score-30);
                life.Open.AddRange(life.Sleeping); life.Sleeping.Clear();
                check("restored chapter restores protest",next.Risk(u,v)==score);
                var hidden=next.w.cast.First(x=>x!=u && x!=v);
                next.Record(hidden,v,"private","hidden",ExchangeKind.Protest);
                check("unseen exchange cannot change risk",next.Risk(u,v)==score);
                var left=Intrigue(); var right=Intrigue();
                bool same=true;
                for(int i=0;i<12;i++)
                {
                    left.Begin(); right.Begin();
                    while(left.Day<7)
                    {
                        left.NextDay(); right.NextDay();
                        foreach(var person in right.w.cast)
                            for(int j=0;j<person.Diary.Count;j++)
                                person.Diary[j]="alternate text";
                        same &= left.Trace.SequenceEqual(right.Trace) && left.Summary()==right.Summary();
                    }
                    left=left.Return(); right=right.Return();
                }
                check("12 rounds changing all diary text",same);
            }
        }
    }
}
