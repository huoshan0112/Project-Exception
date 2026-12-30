using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    internal static class Composition
    {
        // Each link must use an earlier output. Require distinct owners and a minimal proof.
        internal static List<Route> Discover(int known,int goal,IEnumerable<Route> rules)
        {
            var available=rules.Where(x=>!String.IsNullOrEmpty(x.Ally))
                .OrderBy(x=>x.Name,StringComparer.Ordinal).ToArray();
            if((known&goal)==goal || available.Any(x=>(known&x.Needs)==x.Needs &&
                ((known|x.Adds)&goal)==goal)) return null;
            var open=new Queue<List<Route>>();
            open.Enqueue(new List<Route>());
            List<Route> winner=null;
            while(open.Count>0)
            {
                var path=open.Dequeue();
                int facts=path.Aggregate(known,(v,x)=>v|x.Adds);
                if((facts&goal)==goal)
                {
                    if(path.Any(p=>Possible(known,goal,path.Where(x=>x!=p)))) continue;
                    if(winner==null || winner.Sum(x=>x.Cost)>path.Sum(x=>x.Cost)) winner=path;
                    continue;
                }
                if(path.Count==4) continue;
                foreach(var op in available)
                {
                    if((facts&op.Needs)!=op.Needs || (facts|op.Adds)==facts ||
                        path.Any(x=>x.Ally==op.Ally) || (path.Count>0 && (op.Needs&~known)==0)) continue;
                    open.Enqueue(new List<Route>(path){op});
                }
            }
            return winner;
        }
        static bool Possible(int facts,int goal,IEnumerable<Route> path)
        {
            foreach(var op in path) if((op.Needs&facts)==op.Needs) facts|=op.Adds;
            return (facts&goal)==goal;
        }
    }

    public sealed partial class CivicWeek
    {
        public sealed partial class Campaign
        {
            sealed class Contest
            {
                internal bool Bait,Forecast,Pact,Combine,Adapt;
                internal readonly Dictionary<Citizen,int> Notices=new Dictionary<Citizen,int>();
                internal readonly HashSet<string> VerifiedReal=new HashSet<string>();
                internal readonly HashSet<Citizen> Placed=new HashSet<Citizen>();
                internal readonly Dictionary<Citizen,Citizen> Partners=new Dictionary<Citizen,Citizen>();
                internal readonly HashSet<Citizen> Shared=new HashSet<Citizen>();
                internal readonly Dictionary<Citizen,string> Shapes=new Dictionary<Citizen,string>();
                // Reused dictionary slots would otherwise reorder a new alliance after loading.
                internal static void Forget<T>(Dictionary<Citizen,T> map,Citizen key)
                {
                    if(!map.Remove(key)) return;
                    var remaining=map.OrderBy(x=>x.Key.Id,StringComparer.Ordinal).ToArray();
                    map.Clear();
                    foreach(var pair in remaining) map.Add(pair.Key,pair.Value);
                }
                internal Contest Fresh()
                {
                    return new Contest { Bait=Bait,Forecast=Forecast,Pact=Pact,Combine=Combine,Adapt=Adapt };
                }
            }
            Contest game;
            public static Campaign Intrigue(bool bait=true,bool forecast=true,bool pact=true,bool combine=true,bool adapt=true)
            {
                var s=DistrictLoop();
                s.game=new Contest {Bait=bait,Forecast=forecast,Pact=pact,Combine=combine,Adapt=adapt};
                return s;
            }
            public int Feints {get; private set;}
            public int Fooled {get; private set;}
            public int Verified {get; private set;}
            public int Coalitions {get; private set;}
            public int Transfers {get; private set;}
            public int Rituals {get; private set;}
            public int Variants {get; private set;}
            public int Dissolved {get; private set;}
            bool Partners(Citizen a,Citizen b)
            {
                return game!=null && game.Partners.ContainsKey(a) && game.Partners[a]==b;
            }
            int Gain(Citizen a,Citizen b)
            {
                return Feeling(a,b)+w.Trust(a,b)-55+w.Familiar(a,b)+
                    a.Temper.Solidarity/2-AnticipatedRefusal(a,b)/2+Owes(a,b)*8;
            }
            void Align()
            {
                foreach(var a in w.cast)
                {
                    if(!game.Partners.ContainsKey(a)) continue;
                    var b=game.Partners[a];
                    if(city.Actors[a].Goal==city.Actors[b].Goal && Gain(a,b)>=0 && Gain(b,a)>=0) continue;
                    Contest.Forget(game.Partners,a); Contest.Forget(game.Partners,b); Dissolved++;
                    Note("散伙 "+a.Name+" 与"+b.Name+"失去共同目标或信任");
                    Record(a,b,"解约","停止互助");
                }
                if(!game.Pact) return;
                foreach(var a in w.cast.Where(x=>!game.Partners.ContainsKey(x) && !city.Actors[x].Finished))
                {
                    var b=w.cast.Where(v=>v!=a && !game.Partners.ContainsKey(v) && !city.Actors[v].Finished &&
                        city.Actors[v].Goal==city.Actors[a].Goal && Gain(v,a)>=20 && Gain(a,v)>=20)
                        .OrderByDescending(v=>Gain(a,v)).ThenBy(v=>v.Id,StringComparer.Ordinal).FirstOrDefault();
                    if(b==null) continue;
                    game.Partners[a]=b; game.Partners[b]=a; Coalitions++;
                    Record(a,b,"互助","不提异议，可共享档案副本");
                    Note("结盟 "+a.Name+" 与"+b.Name+" · "+Title(city.Actors[a].Goal));
                }
            }
            bool Copy(Citizen a,Strategy x)
            {
                if(!game.Partners.ContainsKey(a) || (x.Facts&File)!=0) return false;
                var b=game.Partners[a];
                if((city.Actors[b].Facts&File)==0 || game.Shared.Contains(b) || Gain(b,a)<25) return false;
                game.Shared.Add(b); Transfers++; x.Facts|=File;
                Credit(a,b); Record(b,a,"共享副本","欠一次人情");
                Note("互助 "+a.Name+" 取走"+b.Name+"的档案副本，原件仍由对方持有");
                return true;
            }
            int Risk(Citizen a,Citizen other)
            {
                // The observer knows confrontations, previous protests and visible public filings only.
                var t=w.Link(a,other);
                return 35+AnticipatedRefusal(a,other)+t.Rivalry-Feeling(a,other)+
                    (w.Recalls(a,other,a,ExchangeKind.Protest)?30:0);
            }
            bool Lure(Citizen a,Strategy x)
            {
                if(!game.Bait || Day>4 || city.Stock["封条"]==0 || city.Stock["车位"]==0 ||
                    (x.Facts&(File|Phone))==0 || (x.Facts&Permit)!=0 || game.Placed.Contains(a)) return false;
                var target=w.cast.Where(v=>v!=a && !Partners(a,v))
                    .OrderByDescending(v=>Risk(a,v)).ThenBy(v=>v.Id,StringComparer.Ordinal).First();
                int risk=game.Forecast?Risk(a,target):35;
                int incentive=Drive(a)+risk-Honesty(a)-a.Temper.Caution/3;
                if(incentive<55 || x.Goal!=Passage && !game.Partners.ContainsKey(a)) return false;
                game.Placed.Add(a); game.Notices[a]=Day; Feints++;
                string text=a.Name+" 预测"+target.Name+"可能质疑，风险 "+risk+"，用一晚挂出不兑付的预申请";
                Note("佯动 "+text); w.Log("佯动",text,a);
                return true;
            }
            bool Visible(Citizen a,Citizen b,Strategy y)
            {
                if(Partners(a,b)) return false;
                return (y.Facts&(Permit|Alarm|Passage))==Permit || (game!=null && game.Notices.ContainsKey(b));
            }
            bool InspectNotice(Citizen a,Citizen b)
            {
                bool fake=game.Notices.ContainsKey(b);
                string refId=a.Id+"/"+b.Id;
                if(!fake && game.VerifiedReal.Contains(refId)) return false;
                bool check=game.Forecast && (a.Temper.Caution+Risk(a,b)>110 ||
                    w.Recalls(a,b,a,ExchangeKind.EmptyFiling));
                if(!fake && !check) return false;
                if(check)
                {
                    Verified++;
                    Note("核查 "+a.Name+" 花一晚查"+b.Name+"的回执，"+(fake?"发现空单，保留封条":"确认有效，但错过当天异议"));
                    if(!fake) { game.VerifiedReal.Add(refId); return true; }
                }
                else
                {
                    Fooled++; city.Stock.Spend("封条",a.Id,Day); city.Actors[a].Rival=b;
                    Note("中计 "+a.Name+" 用掉一枚封条，"+b.Name+"的预申请没有绑定真实车位");
                }
                Contest.Forget(game.Notices,b);
                w.Link(a,b).Hurt+=22; w.Link(a,b).Caught=true; w.Link(b,a).Revealed++;
                a.Mind.Observe("reliability/"+b.Id,false,Day,9);
                Record(b,a,"空单","预申请没有绑定车位",ExchangeKind.EmptyFiling);
                return true;
            }
            void PrepareContest()
            {
                foreach(var stale in game.Notices.Where(k=>Day-k.Value>1).Select(k=>k.Key).ToArray())
                    Contest.Forget(game.Notices,stale);
                Align();
                foreach(var v in w.cast.Where(x=>w.CanUse(x) && advertised.ContainsKey(x)))
                {
                    string form="常态";
                    if(game.Adapt && w.Changed(v)) form=w.lives[v].Repair?"补偿":"自保";
                    string old;
                    if(game.Shapes.TryGetValue(v,out old) && old==form) continue;
                    game.Shapes[v]=form;
                    if(form!="常态") Variants++;
                    Note("表现 "+v.Name+" 公开「"+powers[w.Motif(v)]+"」"+form+"形态");
                }
            }
            Route Shape(Citizen beneficiary,Route op)
            {
                if(game==null || op.Ally==null) return op;
                var v=w.Find(op.Ally);
                string form;
                if(!game.Shapes.TryGetValue(v,out form) || form=="常态") return op;
                // Defensive holders want an extra receipt. Reparative holders can use a copy.
                int needs=op.Needs;
                if(form=="自保") needs|=Phone;
                if(form=="补偿")
                {
                    if((needs&Signature)!=0) needs=(needs&~Signature)|Proof;
                    if((needs&File)!=0 && (city.Actors[beneficiary].Facts&Phone)!=0)
                        needs=(needs&~File)|Phone;
                }
                if(needs==op.Needs && (form!="补偿" || op.Cost==1)) return op;
                return new Route(form+"·"+op.Name,needs,op.Adds,form=="补偿"?1:op.Cost,op.Stock,op.Ally);
            }
            bool Together(Citizen a,Strategy x)
            {
                if(!game.Combine || !city.Magic || x.Goal!=Passage || city.Stock["车位"]<=0 ||
                    (x.Facts&Shield)!=0 || (x.Facts&Alarm)==0 && (x.Facts&Permit)!=0) return false;
                var options=Choices(a,x).Where(op=>op.Ally!=null).Select(op=>Shape(a,op)).ToList();
                while(options.Count>1)
                {
                    var chain=Composition.Discover(x.Facts,Shield,options);
                    if(chain==null) break;
                    if((x.Facts&Alarm)==0 && (x.Facts&File)!=0 && chain.Sum(k=>k.Cost)>2) break;
                    var refuse=chain.FirstOrDefault(op=>!Will(w.Find(op.Ally),a));
                    if(refuse!=null)
                    {
                        Note("协商 "+a.Name+" 未能约齐，保留所有人的发动机会");
                        options.RemoveAll(op=>op.Ally==refuse.Ally);
                        continue;
                    }
                    foreach(var op in chain)
                    {
                        Invoke(w.Find(op.Ally),a,op.Name);
                        x.Facts|=op.Adds; Favours++;
                    }
                    if((x.Facts&Alarm)!=0) Blocks++;
                    Rituals++; x.Expected=null;
                    Note("联合 "+a.Name+" 自行串联 "+String.Join(" → ",chain.Select(op=>op.Name))+"，完成公示复核，仍需领席");
                    return true;
                }
                return false;
            }
            internal bool SafeContest()
            {
                return game.Partners.All(k=>k.Key!=k.Value && Partners(k.Value,k.Key)) &&
                    game.Notices.All(k=>k.Value>=Day-1 && game.Placed.Contains(k.Key)) &&
                    Fooled<=Feints && Favours>=2*Rituals && game.Placed.Count==Feints;
            }
            public string OutcomeLine()
            {
                return "晚间 "+Won+" 诱饵 "+Feints+" 中计 "+Fooled+" 核验 "+Verified+" 结盟 "+Coalitions+
                    " 共享 "+Transfers+" 解约 "+Dissolved+" 联合 "+Rituals+" 变体 "+Variants+" 改志 "+Switched;
            }
        }
    }
}
