using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public enum Zone { Hall, Desk, Side, Pier }
    public enum TaskStep { Wait, ToDesk, ToHall, ToSide, ToPier, Verify, Meet, Call, Attend, Count, Rehearse, Propose, Answer, Reserve, ExitPact }

    public sealed class StationPlan
    {
        public readonly TaskStep First;
        public readonly string Summary;

        public readonly TaskStep[] Route;
        internal StationPlan(TaskStep first,string summary,TaskStep[] route=null)
        {
            Route=route ?? new[]{first};
            First=first;
            Summary=summary;
        }
    }

    internal sealed class Agenda
    {
        internal readonly string Id, Errand, Partner;
        internal readonly Zone Destination;
        internal readonly int Duty, Meet, Relay, ViaDesk;
        internal Agenda(string id,string errand,Zone destination,int duty,int meet,int relay,int viaDesk,string partner)
        {
            Id=id; Errand=errand; Destination=destination; Duty=duty;
            Meet=meet; Relay=relay; ViaDesk=viaDesk; Partner=partner;
        }

        // Tunable scene preferences, not restrictions on the actions an actor can perform.
        internal static readonly Agenda[] Cast={
            new Agenda("luo","找司机换班",Zone.Pier,55,86,55,0,"shen"),
            new Agenda("liang","送两盒蛋挞",Zone.Pier,52,48,89,8,"luo"),
            new Agenda("ji","等摊主来签字",Zone.Desk,81,43,81,6,"shen"),
            new Agenda("shen","去接落单的乐手",Zone.Pier,60,91,49,0,"luo"),
            new Agenda("xu","赶去见证封条",Zone.Desk,76,78,62,5,"shen"),
            new Agenda("tang","取回一份收音记录",Zone.Pier,72,45,74,7,"luo"),
            new Agenda("lu","给没报名的人留位置",Zone.Hall,66,76,60,1,"shen")
        };
    }

    // Bounded uniform-cost search. One edge takes one minute but effort differs.
    // Keys include time so a slower inexpensive path cannot erase a feasible rush.
    internal static class StationPlanner
    {
        internal const int LastMeet=7;
        internal const string Need="side/waiting", Block="hall/closed", Pact="shift/promised",
            Miss="closing/missed", Personal="self/attended", Called="side/reported";

        sealed class Path
        {
            internal readonly Zone At;
            internal readonly bool Checked;
            internal readonly int Cost;
            internal readonly List<TaskStep> Steps;
            internal Path(Zone at,bool seen,int cost,List<TaskStep> steps)
            { At=at; Checked=seen; Cost=cost; Steps=steps; }
            internal Path Add(TaskStep verb,Zone to,int price)
            {
                return new Path(to,Checked || verb==TaskStep.Verify,Cost+price,
                    new List<TaskStep>(Steps){verb});
            }
        }

        sealed class Option
        {
            internal TaskStep[] Route;
            internal int Score;
            internal string Description;
            internal TaskStep First;
        }

        static IEnumerable<Path> Expand(Path p,bool closed,int deskPreference)
        {
            if(p.At!=Zone.Hall && !(p.At==Zone.Side && closed))
                yield return p.Add(TaskStep.ToHall,Zone.Hall,2);
            if(p.At==Zone.Hall || p.At==Zone.Side)
                yield return p.Add(TaskStep.ToDesk,Zone.Desk,2);
            if(p.At==Zone.Desk || (p.At==Zone.Hall && !closed))
                yield return p.Add(TaskStep.ToSide,Zone.Side,3);
            if(p.At==Zone.Hall) yield return p.Add(TaskStep.ToPier,Zone.Pier,2);
            if(!p.Checked && (p.At==Zone.Desk || p.At==Zone.Side))
                yield return p.Add(TaskStep.Verify,p.At,p.At==Zone.Desk?2:2+deskPreference);
        }

        static void Offer(Dictionary<TaskStep,Option> best,Path p,TaskStep verb,int value,int deadline,
            int now,HashSet<TaskStep> late)
        {
            if(now+p.Steps.Count+1>deadline) { late.Add(verb); return; }
            var end=p.Add(verb,p.At,2);
            int score=value-end.Cost;
            Option old;
            if(best.TryGetValue(verb,out old) && old.Score>=score) return;
            best[verb]=new Option {Route=end.Steps.ToArray(), First=end.Steps[0],Score=score,
                Description=String.Join("→",end.Steps.Select(s=>s.ToString()))+" ("+score+")"};
        }

        internal static StationPlan Choose(Agenda who,PersonalKnowledge ledger,Zone here,int now,int appointment=9,bool delegated=false,bool prioritizeErrand=false)
        {
            var status=ledger.Read(Need,now);
            var pact=ledger.Read(Pact,now);
            if(ledger.Read("shift/revoked",now)==Belief.Yes) pact=Belief.No;
            if(ledger.Read("aid/duty",now)==Belief.Yes && ledger.Read("aid/released",now)!=Belief.Yes) pact=Belief.Yes;
            bool risk=ledger.Past.Any(e=>e.Topic==Miss && e.Value);
            // A low-trust lead has a higher opportunity cost. Personal verification removes it.
            int doubt=status==Belief.Contested ? 18 : 0;
            // Familiar speakers can change priorities, never the obligation to verify.
            if(status==Belief.Likely)
            {
                int confidence=ledger.Confidence(Need,true,now);
                if(confidence>=90) doubt=-5;
                if(confidence<50) doubt=32;
            }
            bool concern=status==Belief.Yes || status==Belief.Likely || status==Belief.Contested ||
                ((status==Belief.Unknown && risk) || (status!=Belief.No && pact==Belief.Yes));
            bool blocked=ledger.Read(Block,now)==Belief.Yes;
            bool done=ledger.Read(Personal,now)==Belief.Yes;
            bool sent=ledger.Read(Called,now)==Belief.Yes;
            var excluded=new List<string>();
            if(doubt<0) excluded.Add("信任加权 +"+(-doubt));
            if(doubt>0) excluded.Add("核实前存疑 -"+doubt);
            if(delegated) excluded.Add("盟友已接手");
            if(prioritizeErrand) excluded.Add("优先赴约");
            if(blocked) excluded.Add("直道受阻");
            if(pact==Belief.No) excluded.Add("承诺撤回");
            if(!concern) excluded.Add(status==Belief.No?"现场无人":"没有可靠线索");
            if(sent) excluded.Add("已托人查找");
            if(done) excluded.Add("私事已办");
            var best=new Dictionary<TaskStep,Option>();
            var late=new HashSet<TaskStep>();
            var open=new List<Path>{new Path(here,status==Belief.Yes,0,new List<TaskStep>())};
            var seen=new HashSet<int>();
            while(open.Count>0)
            {
                var p=open.OrderBy(x=>x.Cost).First();
                open.Remove(p);
                int key=(p.Steps.Count*8)+(int)p.At*2+(p.Checked?1:0);
                if(!seen.Add(key)) continue;
                if(!done && p.At==who.Destination)
                    Offer(best,p,TaskStep.Attend,who.Duty+(prioritizeErrand ? 100 : 0),appointment,now,late);
                if(concern && !delegated && p.Checked && (!sent || pact==Belief.Yes))
                {
                    if(p.At==Zone.Side)
                        Offer(best,p,TaskStep.Meet,who.Meet+(pact==Belief.Yes?100:-doubt),LastMeet,now,late);
                    if(!sent && pact!=Belief.Yes)
                        Offer(best,p,TaskStep.Call,who.Relay-doubt,LastMeet-3,now,late);
                }
                if(p.Steps.Count<4) open.AddRange(Expand(p,blocked,who.ViaDesk));
            }
            foreach(var verb in late.OrderBy(x=>x))
                if(!best.ContainsKey(verb)) excluded.Add(verb+"超时");
            var choices=best.Values.OrderByDescending(x=>x.Score).ThenBy(x=>x.Description,StringComparer.Ordinal).ToList();
            string detail=String.Join(" / ",choices.Select(x=>x.Description));
            if(choices.Count==0) detail="Wait";
            return new StationPlan(choices.Count==0?TaskStep.Wait:choices[0].First,
                who.Errand+" ["+status+(risk?"，记得漏接":"")+"] "+detail+" | "+String.Join("，",excluded),
                choices.Count==0 ? null : choices[0].Route);
        }
    }
}
