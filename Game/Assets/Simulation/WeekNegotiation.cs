using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        sealed class Shift
        {
            internal Citizen Worker, Host;
            internal bool Return, Owed, Sync;
            internal int Score;
            internal string Why;
        }
        readonly List<Shift> debts=new List<Shift>();
        readonly Dictionary<Citizen,Shift> jobs=new Dictionary<Citizen,Shift>();
        readonly Dictionary<Citizen,HashSet<Citizen>> contacted=new Dictionary<Citizen,HashSet<Citizen>>();
        int Trust(Citizen a,Citizen b) { return a.Mind.TrustFor(b.Id,Day); }
        int Familiar(Citizen a,Citizen b) { return a.Habit.Partner==b.Id ? 8 : 0; }
        static int Units(Citizen worker,Citizen host)
        {
            return worker.Goal.Specialty==host.Need ? 2 : 1;
        }
        // Minimum remaining shifts with one's own skills, respecting the stage gate.
        static int Horizon(Citizen c,int progress)
        {
            int first=Math.Max(0,c.Goal.Gate-progress);
            int last=c.Goal.Total-Math.Max(c.Goal.Gate,progress);
            return (c.Goal.Specialty==c.Goal.First ? (first+1)/2 : first)
                +(c.Goal.Specialty==c.Goal.Last ? (last+1)/2 : last);
        }
        int Pressure(Citizen c)
        {
            return Horizon(c,c.Done)-(8-Day);
        }
        int Own(Citizen c)
        {
            if(c.Left==0) return 0;
            return c.Goal.Drive/2+Units(c,c)*9+Math.Max(-20,Math.Min(38,Pressure(c)*14));
        }
        int Affinity(Citizen a,Citizen b)
        {
            return a.Temper.Solidarity/2+Familiar(a,b)+(Trust(a,b)-55)/2+Units(a,b)*6;
        }
        void Notify(Citizen c,bool blocked)
        {
            var player=new PersonalKnowledge("player");
            for(int i=1;i<c.Mind.Round;i++) player=player.Next(false);
            c.Mind.Receive(player.Observe("pier",true,Day,Day+1),Day,65);
            Log("消息",c.Name+"收到码头封路的消息，向值班台核对",c);
            var fact=c.Mind.Observe("pier",blocked,Day,Day+1);
            if(!blocked) { Log("核验",c.Name+"确认仍通行，没有转告",c); return; }
            var friend=Find(c.Habit.Partner);
            friend.Mind.Receive(fact,Day,Trust(friend,c));
            Log("转告",c.Name+"确认封路，告知"+friend.Name+"，对方信任 "+Trust(friend,c),c,friend);
        }
        bool Avoid(Citizen a,Citizen b)
        {
            return b.Need==Skill.Transit && a.Mind.Confidence("pier",true,Day)>=50;
        }
        void Negotiate()
        {
            jobs.Clear(); contacted.Clear();
            foreach(var c in cast)
            {
                contacted[c]=new HashSet<Citizen>();
                int score=Own(c);
                var best=new Shift { Worker=c,Host=c,Score=score,Why=c.Left==0 ? "留作候补" :
                    "自办还需 "+Horizon(c,c.Done)+" 班，剩 "+(8-Day)+" 班"};
                foreach(var d in debts.Where(x=>x.Worker==c && x.Host.Left>0 && !Avoid(c,x.Host)))
                {
                    d.Score=Affinity(c,d.Host)+c.Temper.Candor/2+22;
                    d.Why="偿还昨日的人情";
                    if(d.Score>best.Score) best=d;
                }
                jobs[c]=best;
            }
            // Two private rounds. Each host makes at most one bid per round.
            // All candidates in a round decide on the same snapshot.
            for(int wave=0;wave<2;wave++)
            {
                var bids=new List<Shift>();
                foreach(var host in cast.Where(x=>x.Left>0))
                {
                    int enlisted=jobs.Values.Count(j=>j.Host==host && j.Worker!=host && !j.Owed);
                    if(enlisted>0 && (Pressure(host)<0 || host.Left<=2)) continue;
                    if(Pressure(host)<0 && jobs[host].Host==host && host.Temper.Solidarity>60) continue;
                    var target=cast.Where(c=>c!=host && !contacted[host].Contains(c)
                        && !debts.Any(d=>d.Worker==c && d.Host==host))
                        .OrderByDescending(c=>Units(c,host)*25+Trust(host,c)+Familiar(host,c)
                            + (c.Left==0 ? 16 : 0)).FirstOrDefault();
                    if(target==null) continue;
                    contacted[host].Add(target);
                    bool trade=Day<7 && target.Left>0 && enlisted==0;
                    bool lie=Day<7 && target.Left>0 && enlisted>0 &&
                        host.Goal.Drive+Pressure(host)*8>host.Temper.Candor+40;
                    if(lie) Log("隐情",host.Name+"已把明天的班许给别人，仍向"+target.Name+"保证优先还班",host);
                    bids.Add(new Shift { Host=host,Worker=target,Return=trade || lie });
                }
                foreach(var group in bids.GroupBy(x=>x.Worker))
                {
                    var c=group.Key;
                    var old=jobs[c];
                    foreach(var bid in group)
                    {
                        var h=bid.Host;
                        int trust=Trust(c,h);
                        int value=bid.Return ? (Units(h,c)*18+15)*trust/55 : 0;
                        bid.Score=Affinity(c,h)+value-(bid.Return ? c.Temper.Caution/6 : 0);
                        bid.Why=bid.Return ? "换明天一班" : "自愿支援";
                        if(Avoid(c,h) || trust<30 || (old.Host!=c && !old.Owed))
                            bid.Score=-1;
                        Log("邀约",h.Name+" → "+c.Name+" · "+h.Task+(bid.Return ? "，承诺明天优先回班" : "，请求无偿支援")+
                            " · 信任 "+trust+" · "+(bid.Score<0 ? "婉拒，已有安排、存疑或路阻" :
                            "评估 "+bid.Score+" / 原计划 "+old.Score),h,c);
                    }
                    var top=group.OrderByDescending(x=>x.Score).First();
                    if(top.Score>old.Score && group.Count(x=>x.Score==top.Score)==1)
                    {
                        jobs[c]=top;
                        Log("结盟",c.Name+"答应支援"+top.Host.Name+"，"+top.Why,c,top.Host);
                    }
                }
            }
        }
    }
}
