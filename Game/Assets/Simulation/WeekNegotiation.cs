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
            internal bool Return, Owed, Sync, Gift, Favor, Aware, Quiet, Sorted, Amends;
            internal int Score, Due;
            internal string Why;
        }
        readonly HashSet<Citizen> rehearsed=new HashSet<Citizen>();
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
        int Horizon(Citizen c,int progress)
        {
            if(personal)
            {
                int count=0;
                bool ready=progress==c.Done && c.Mind.Confidence("setup/"+c.Task,true,Day)>0;
                while(progress<c.Goal.Total)
                {
                    int gate=progress<c.Goal.Gate ? c.Goal.Gate : c.Goal.Total;
                    progress=Math.Min(gate,Step(c,progress,c)+(ready ? 1 : 0));
                    ready=!ready && progress<gate;
                    count++;
                }
                return count;
            }
            int first=Math.Max(0,c.Goal.Gate-progress);
            int last=c.Goal.Total-Math.Max(c.Goal.Gate,progress);
            return (c.Goal.Specialty==c.Goal.First ? (first+1)/2 : first)
                +(c.Goal.Specialty==c.Goal.Last ? (last+1)/2 : last);
        }
        int Pressure(Citizen c)
        {
            return Horizon(c,c.Done)-(8-Day);
        }
        // Project the solo fallback to the deadline with and without a new trade.
        static int Step(Citizen c,int progress,Citizen worker)
        {
            bool early=progress<c.Goal.Gate;
            int ceiling=early ? c.Goal.Gate : c.Goal.Total;
            return Math.Min(ceiling,progress+(worker.Goal.Specialty==(early ? c.Goal.First : c.Goal.Last) ? 2 : 1));
        }
        int Forecast(Citizen c,Shift offer)
        {
            int n=c.Done;
            bool prepared=personal && c.Mind.Confidence("setup/"+c.Task,true,Day)>0;
            for(int day=Day;day<=7;day++)
            {
                if(personal)
                {
                    int gate=n<c.Goal.Gate ? c.Goal.Gate : c.Goal.Total;
                    bool self=!(offer!=null && day==Day) && !debts.Any(x=>x.Worker==c && x.Due==day && x.Host.Left>0);
                    var helpers=debts.Where(x=>x.Host==c && x.Due==day).Select(x=>x.Worker).ToList();
                    if(offer!=null && offer.Return && day==offer.Due) helpers.Add(offer.Host);
                    if(self) helpers.Add(c);
                    int gain=helpers.Sum(w=>Step(c,n,w)-n);
                    if(helpers.Count>1) gain--;
                    if(gain>0 && prepared) gain++;
                    n=Math.Min(gate,n+Math.Max(0,gain));
                    prepared=!prepared && gain>0 && n<gate;
                    continue;
                }
                if(offer!=null && day==Day) continue;
                if(!debts.Any(x=>x.Worker==c && x.Due==day && x.Host.Left>0))
                    n=Step(c,n,c);
                if(offer!=null && offer.Return && day==offer.Due) n=Step(c,n,offer.Host);
            }
            return n;
        }
        int Own(Citizen c)
        {
            if(c.Left==0) return 0;
            return c.Goal.Drive/2+Conviction(c)+PersonalPull(c)/4+Units(c,c)*9+Math.Max(-20,Math.Min(38,Pressure(c)*14));
        }
        int Affinity(Citizen a,Citizen b)
        {
            return (Allied(a,b) ? 7 : 0)+a.Temper.Solidarity/2+Familiar(a,b)+(Trust(a,b)-55)/2+Units(a,b)*6;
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
        // Only yesterday's refused sender remembers the refusal. A trusted creditor
        // can introduce a partner they have personally seen keep a promise.
        int Prospect(Citizen host,Citizen c)
        {
            bool refused=host.Mind.Confidence("refused/"+c.Id,true,Day)>0;
            int introduction=host.Mind.Confidence("reference/"+c.Id,true,Day);
            int future=host.Preparing && Capacity(host)<=2 && c.Goal.Specialty==host.Goal.Last ? 13 : 0;
            return Opportunity(host,c)+(cycles ? Pull(Link(host,c),false) : 0)+Regard(host,c)+(social ? Prediction(host,c)+JointValue(host,c) : 0)+Seek(host,c)+(Allied(host,c) ? 12 : 0)+future+Units(c,host)*25+Trust(host,c)+Familiar(host,c)
                +(c.Left==0 ? 16 : 0)-(refused ? 48 : 0)+introduction/3;
        }
        readonly List<List<Citizen>> circles=new List<List<Citizen>>();
        bool Allied(Citizen a,Citizen b) { return circles.Any(g=>g.Contains(a) && g.Contains(b)); }
        void Councils()
        {
            // One regular crew per citizen. Each member has veto power over admission.
            foreach(var g in circles.ToArray())
            {
                var leaving=g.Where(a=>g.Any(b=>Trust(a,b)<45)).ToArray();
                foreach(var a in leaving)
                    Log("退盟",a.Name+"不愿再与失信者长期排班，退出互助组",g.ToArray());
                g.RemoveAll(x=>leaving.Contains(x));
                if(g.Count<2) circles.Remove(g);
            }
            foreach(var host in cast)
            {
                var g=circles.FirstOrDefault(x=>x.Contains(host)) ?? new List<Citizen>{host};
                if(g.Count>=(personal ? 7 : 3)) continue;
                var next=cast.Where(c=>c!=host && !circles.Any(x=>x.Contains(c))
                    && Trust(c,host)>=71 && Trust(host,c)>=71
                    && g.All(m=>Trust(m,c)>=50 && Trust(c,m)>=50))
                    .OrderByDescending(c=>Trust(host,c)+Familiar(host,c)).FirstOrDefault();
                if(next==null) continue;
                if(g.Count==1) circles.Add(g);
                g.Add(next);
                Log("组队",host.Name+"邀请"+next.Name+"，全员同意优先互助 · "+String.Join("、",g.Select(x=>x.Name)),g.ToArray());
            }
        }
        void Introduce()
        {
            foreach(var a in cast.Where(x=>x.Left>0 && Pressure(x)>=0))
            {
                var ally=cast.Where(x=>x!=a && Trust(a,x)>=71)
                    .OrderByDescending(x=>Trust(a,x)).FirstOrDefault();
                if(ally==null || Trust(ally,a)<45) continue;
                var other=cast.Where(x=>x!=a && x!=ally && Trust(ally,x)>=71 && Trust(a,x)==55 && a.Mind.Confidence("reference/"+x.Id,true,Day)==0)
                    .OrderByDescending(x=>Units(x,a)).FirstOrDefault();
                if(other==null) continue;
                var recommendation=ally.Mind.Observe("reference/"+other.Id,true,Day,Day+2);
                a.Mind.Receive(recommendation,Day,Trust(a,ally));
                Log("引荐",ally.Name+"向"+a.Name+"推荐曾到场帮忙的"+other.Name+"，只作选人参考",ally,a);
            }
        }
        void Negotiate()
        {
            jobs.Clear(); contacted.Clear(); rehearsed.Clear(); Councils(); Introduce();
            foreach(var c in cast)
            {
                contacted[c]=new HashSet<Citizen>();
                int score=c.Left==0 ? 0 : Own(c)+Impulse(c,c,false)+SelfWeight(c);
                var best=new Shift { Worker=c,Host=c,Score=score,Why=c.Left==0 ? "留作候补" :
                    "自办还需 "+Horizon(c,c.Done)+" 班，剩 "+(8-Day)+" 班"};
                foreach(var d in debts.Where(x=>x.Due==Day && x.Worker==c && x.Host.Left>0 && !Avoid(c,x.Host)))
                {
                    d.Score=Affinity(c,d.Host)+c.Temper.Candor/2+22+Impulse(c,d.Host,true)+Urge(c,d.Host,true);
                    d.Why="兑现此前答应的班次";
                    Log("抉择",c.Name+" · 还班给"+d.Host.Name+" "+d.Score+" / 自办 "+score+
                        " · "+c.Task+"尚需 "+Horizon(c,c.Done)+" 班，余 "+(8-Day)+" 班",c);
                    if(d.Score>best.Score) best=new Shift { Worker=c,Host=d.Host,Score=d.Score,Owed=true,Why=d.Why };
                }
                jobs[c]=best;
            }
            if(personal) { Reconsider(); Invest(); }
            if(inner) SecondThoughts();
            // Two private rounds. Each host makes at most one bid per round.
            // All candidates in a round decide on the same snapshot.
            for(int wave=0;wave<2;wave++)
            {
                var bids=new List<Shift>();
                foreach(var host in cast.Where(x=>x.Left>0))
                {
                    int enlisted=jobs.Values.Count(j=>!j.Quiet && j.Host==host && j.Worker!=host && !j.Owed && !j.Gift);
                    bool recall=cast.Any(x=>Calling(host,x) || Backup(host,x));
                    if(personal && !recall && wave>0 && (enlisted>0 || Pressure(host)<=0)) continue;
                    if(enlisted>0 && (Pressure(host)<0 || host.Left<=2)) continue;
                    if(Avoid(host,host)) continue;
                    if(!recall && Pressure(host)<0 && jobs[host].Host==host && host.Temper.Solidarity>60) continue;
                    var target=cast.Where(c=>c!=host && !contacted[host].Contains(c)
                        && !debts.Any(d=>d.Due==Day && d.Worker==c && d.Host==host))
                        .OrderByDescending(c=>Calling(host,c) ? 1000 : Backup(host,c) ? 900 : Prospect(host,c)).FirstOrDefault();
                    if(target==null) continue;
                    contacted[host].Add(target);
                    if(social)
                    {
                        Approach(host,target);
                        Frame(host,target);
                        if(JointValue(host,target)>0)
                            Log("联动",host.Name+"预计与"+target.Name+"对拍可少一次交接，尝试邀请，仍要等本人同意",host);
                    }
                    int due=Day+1;
                    bool taken=debts.Any(x=>x.Worker==host && x.Due==due)
                        || jobs.Values.Any(x=>x.Host==host && x.Return && x.Due==due);
                    bool favor=Calling(host,target);
                    bool lie=!Has(host,Reflex.Consent) && !favor && taken && Day<7 && target.Left>0 &&
                        host.Goal.Drive+Pressure(host)*8>host.Temper.Candor+40;
                    // Reserve tomorrow for a reachable milestone, or honour a prior booking.
                    if(Changed(host) && lives[host].Repair && lie)
                    {
                        Log("克制",host.Name+"放弃把已经许出去的班次再许一次",host);
                        lie=false;
                    }
                    if(!lie && Day<6 && (taken || (host.Preparing && Capacity(host)<=Units(host,host)+1
                        && host.Goal.Drive>75))) due++;
                    bool occupied=debts.Any(x=>x.Worker==host && x.Due==due)
                        || jobs.Values.Any(x=>x.Host==host && x.Return && x.Due==due);
                    if(debts.Any(x=>x.Worker==host && x.Host==target && x.Due==due)) { lie=false; due=8; }
                    bool trade=!favor && due<=7 && target.Left>0 && (!occupied || lie);
                    if(lie) Log("隐情",host.Name+"已把明天的班许给别人，仍向"+target.Name+"保证优先还班",host);
                    bids.Add(new Shift { Host=host,Worker=target,Favor=favor,Return=trade,Due=due });
                }
                foreach(var group in bids.GroupBy(x=>x.Worker))
                {
                    var c=group.Key;
                    // The requester can observe a missed response, never the private errand.
                    if(Away(c)) continue;
                    var old=jobs[c];
                    foreach(var bid in group)
                    {
                        var h=bid.Host;
                        if(cycles) Account(h,c);
                        int favor=bid.Favor ? RecallFavor(h,c) : 0;
                        bool contradiction=social && ((bid.Favor && c.Mind.Confidence("gift/"+h.Id,true,Day)>0) || CompareReceipts(bid));
                        bool requestedReturn=bid.Return;
                        int trust=Trust(c,h);
                        int baseline=Forecast(c,null), projected=Forecast(c,bid);
                        bool nextStage=c.Preparing && Capacity(c)<=bid.Due-Day && h.Goal.Specialty==c.Goal.Last;
                        int value=bid.Return ? (Units(h,c)*18+15+(nextStage ? 13 : 0))*trust/55-(bid.Due-Day-1)*6 : 0;
                        if(CanUse(c) && c.Temper.Ability==Talent.Rehearse && bid.Return && wave==0 &&
                            !(social && bids.Any(x=>x.Host==c && JointValue(c,x.Worker)>0)) && rehearsed.Add(c))
                        {
                            int solo=Math.Min(Capacity(c),Units(c,c));
                            int repaid=Math.Min(Capacity(c),Units(h,c));
                            int delta=repaid-solo;
                            value+=delta*18;
                            Realized(c,Reflex.Control,"排演","完成自办与换班的推演");
                            Log("排演",c.Name+"用观察时段比较自办与换班。自己做 "+solo+"，若"+h.Name+
                                "兑现可得 "+repaid+"，无法预知是否兑现",c);
                        }
                        int stakes=(projected-baseline)*c.Goal.Drive/7;
                        if(baseline==c.Goal.Total && projected<baseline) stakes-=c.Goal.Drive/2;
                        bid.Score=Affinity(c,h)+Urge(c,h,false)+value+stakes+Impulse(c,h,false)+favor-(bid.Return ? c.Temper.Caution/6 : 0);
                        if(natural) bid.Score+=WillIntervene(c,h);
                        bid.Why=bid.Favor ? "回报先前的帮助" : bid.Return ? "换第 "+bid.Due+" 天一班" : "自愿支援";
                        if(!contradiction && Boundary(c,h)) Log("底线",c.Name+"拒绝"+h.Name+"的交易 · "+c.Story.Need,c);
                        if(Boundary(c,h) || Avoid(c,h) || trust<30 || (old.Host!=c && !old.Owed))
                            bid.Score=-1;
                        if(social) Conscience(bid,old,contradiction);
                        ReadOffer(c,bid);
                        if(cycles) Qualify(bid);
                        if(contradiction) projected=Forecast(c,bid);
                        Log("邀约",h.Name+" → "+c.Name+" · "+h.Task+(requestedReturn ? "，承诺第 "+bid.Due+" 天优先回班" : "，请求无偿支援"),h,c);
                        Log("权衡",c.Name+"考虑"+h.Name+" · 信任 "+trust+" · "+(bid.Score<0 ? "婉拒，已有安排、存疑或路阻" :
                            "评估 "+bid.Score+(personal && !contradiction ? "（经历影响 "+Impulse(c,h,false)+"）" : "")+" / 原计划 "+old.Score+" · 独办与换班预计终点 "+baseline+" / "+projected),c);
                    }
                    var top=group.OrderByDescending(x=>x.Score).First();
                    if(top.Score>old.Score && group.Count(x=>x.Score==top.Score)==1)
                    {
                        jobs[c]=top;
                        if(inner) Link(top.Host,c).Accepted++;
                        if(social) top.Host.Mind.Observe("answered/"+c.Id,true,Day,8);
                        Log("结盟",c.Name+"答应支援"+top.Host.Name+"，"+top.Why,c,top.Host);
                    }
                    foreach(var miss in group.Where(x=>x!=jobs[c]))
                    {
                        if(inner) Link(miss.Host,c).Refused++;
                        if(social) miss.Host.Mind.Observe("answered/"+c.Id,false,Day,8);
                        miss.Host.Mind.Observe("refused/"+c.Id,true,Day,Day+2);
                        Log("拒绝",c.Name+"没有接下"+miss.Host.Name+"的邀请，后者明天会优先另找人",c,miss.Host);
                    }
                }
            }
        }
    }
}
