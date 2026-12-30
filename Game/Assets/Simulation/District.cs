using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    // Regress a conjunction of facts through all applicable producers. Costs are positive.
    internal sealed class Route
    {
        internal readonly string Name;
        internal readonly int Needs, Adds, Cost;
        internal readonly string Stock, Ally;
        internal Route(string name,int needs,int adds,int cost=1,string stock=null,string ally=null)
        {
            if(cost<=0 || adds<=0 || needs<0 || (adds|needs)>65535) throw new ArgumentException();
            Name=name; Needs=needs; Adds=adds; Cost=cost; Stock=stock; Ally=ally;
        }
        internal static List<Route> Plan(int known,int goal,IEnumerable<Route> choices,int time)
        {
            var queue=new Queue<int>();
            var best=new Dictionary<int,int>();
            var paths=new Dictionary<int,List<Route>>();
            // High bits encode remaining step budget; a cheap long route cannot crowd out a short one.
            if(time<0 || time>32 || known<0 || goal<0 || (known|goal)>65535) throw new ArgumentException();
            int start=goal & ~known;
            if(start==0) return new List<Route>();
            queue.Enqueue(start); best[start]=0; paths[start]=new List<Route>();
            int winner=-1;
            var options=choices.OrderBy(x=>x.Name,StringComparer.Ordinal).ToArray();
            while(queue.Count!=0)
            {
                int key=queue.Dequeue(), pending=key&65535;
                int depth=paths[key].Count;
                if(depth>=time) continue;
                foreach(var op in options)
                {
                    if((pending&op.Adds)==0) continue;
                    int next=((pending&~op.Adds)|op.Needs)&~known;
                    if(next==pending) continue;
                    int index=next|((depth+1)<<16), cost=best[key]+op.Cost;
                    if(best.ContainsKey(index) && best[index]<=cost) continue;
                    best[index]=cost;
                    paths[index]=new List<Route>{op}; paths[index].AddRange(paths[key]);
                    if(next!=0) queue.Enqueue(index);
                    else if(winner<0 || cost<best[winner]) winner=index;
                }
            }
            return winner<0?null:paths[winner];
        }
    }

    public sealed partial class CivicWeek
    {
        public sealed partial class Campaign
        {
            const int Key=1, File=2, Proof=4, Phone=8, Signature=16, Permit=32, Public=64,
                Passage=128, Alarm=256, Shield=512;
            sealed class Strategy
            {
                internal int Facts, Goal, Moves;
                internal string Expected;
                internal bool Changed, Finished;
                internal Citizen Rival;
                internal readonly HashSet<string> Refused=new HashSet<string>();
            }
            sealed class District
            {
                internal readonly Dictionary<Citizen,Strategy> Actors=new Dictionary<Citizen,Strategy>();
                internal readonly ResourceBook Stock=new ResourceBook("district");
                internal District()
                {
                    Stock.Open("钥匙",2); Stock.Open("电池",3); Stock.Open("原件",3);
                    Stock.Open("见证席",3); Stock.Open("车位",3); Stock.Open("封条",2);
                }
                internal bool Counters, Changes, Magic;
            }
            District city;
            public static Campaign DistrictLoop(bool counters=true,bool changes=true,bool magic=true)
            {
                var s=Loop();
                s.city=new District {Counters=counters,Changes=changes,Magic=magic};
                return s;
            }
            public int SeatCount { get { return city.Actors.Values.Count(x=>(x.Facts&Passage)!=0); } }
            public int Blocks {get; private set;}
            public int ChallengesMade {get; private set;}
            public int Switched {get; private set;}
            public int Replans {get; private set;}
            public int Favours {get; private set;}
            public int Won {get { return city.Actors.Values.Count(x=>x.Finished); }}
            internal string ResourceHistory { get { return city.Stock.History; } }
            public int Remaining(string item) { return city.Stock[item]; }
            public string Aim(string id) { return Title(city.Actors[w.Find(id)].Goal); }
            static string Title(int goal) { return goal==Passage?"争取车位":"公开原始名册"; }
            void OpenDistrict()
            {
                foreach(var a in w.cast)
                {
                    int protect=a.Temper.Caution+w.Impulse(a,a,false)/2+(a.Story.Bio==null?0:a.Story.Bio.PublicBias);
                    int claim=a.Goal.Drive+a.Habit.Meet/4;
                    var x=new Strategy { Goal=protect>=claim?Public:Passage };
                    city.Actors.Add(a,x);
                    Note("初衷 "+a.Name+" · "+Title(x.Goal));
                    w.Log("初衷",Title(x.Goal),a);
                }
            }
            public bool Supply(string item)
            {
                if(!started || acted || city==null || Day>=7 || !city.Stock.ContainsKey(item)) return false;
                acted=true; city.Stock.Supply(item,Day,"player");
                Note("玩家投入一份"+item);
                return true;
            }
            public bool ReleaseRecord(string id)
            {
                if(!started || acted || city==null || Day>=7 || !plans.ContainsKey(id)) return false;
                var a=w.Find(id); var x=city.Actors[a];
                if((x.Facts&File)!=0 || x.Finished) return false;
                acted=true; x.Facts|=File;
                Note("玩家向"+a.Name+"交付名册副本"); w.Log("交付","收到玩家名册副本",a);
                return true;
            }
            void Rethink(Citizen a,Strategy x)
            {
                if(!city.Changes || x.Changed || x.Finished) return;
                var b=w.cast.Where(v=>v!=a).OrderByDescending(v=>w.Link(a,v).Hurt+w.Link(a,v).Guilt+w.Link(a,v).Gratitude).First();
                var t=w.Link(a,b);
                int debt=t.Guilt+t.Gratitude;
                bool history=w.Recalls(a,a,b,ExchangeKind.Confront) ||
                    w.Recalls(a,a,b,ExchangeKind.DeadlineChallenge);
                bool injured=t.Caught && t.Hurt+ t.Fear>=40;
                bool repair=w.Changed(a) && w.lives[a].Repair && debt>=30;
                bool expose=x.Goal==Passage && (history || injured || repair);
                bool leave=x.Goal==Public && injured && !repair && w.Changed(a) && !w.lives[a].Repair;
                if(!expose && !leave) return;
                x.Changed=true; Switched++;
                string previous=Title(x.Goal);
                x.Goal=expose?Public:Passage;
                string why=history?"记得曾亲自对质":repair?"想补偿曾伸手的人":"查明对方失信后重新考虑";
                string entry=a.Name+" 放弃「"+previous+"」，改为「"+Title(x.Goal)+"」，因"+b.Name+" · "+why;
                Note("改志 "+entry); w.Log("改志",entry,a);
                x.Expected=null;
            }
            IEnumerable<Route> Choices(Citizen a,Strategy x)
            {
                yield return new Route("领档案钥匙",0,Key,1,"钥匙");
                yield return new Route("取名册原件",Key,File,1,"原件");
                yield return new Route("给手机通电",0,Phone,1,"电池");
                yield return new Route("向档案台索取副本",Phone,File,2);
                yield return new Route("等候开放查阅",0,File,5);
                yield return new Route("请人见证",File,Signature,1,"见证席");
                yield return new Route("逐户核签",File,Signature,4);
                yield return new Route("对照签名取证",File|Signature,Proof,2);
                yield return new Route("用手机发布名册",Phone|Proof,Public);
                yield return new Route("张贴证据",Proof,Public,3);
                yield return new Route("登记独占申请",File,Permit);
                yield return new Route("申请公示通行证",Proof,Shield,2);
                yield return new Route("凭公示证领席",Shield,Passage,1,"车位");
                if((x.Facts&Alarm)==0) yield return new Route("凭申请领席",Permit,Passage,1,"车位");
                if(!city.Magic) yield break;
                foreach(var b in w.cast.Where(v=>v!=a && (advertised.ContainsKey(v)||w.Link(a,v).SawUse)
                    && !x.Refused.Contains(v.Id)))
                {
                    int cost=Feeling(a,b)<-10?5:1;
                    switch(b.Story.Trigger)
                    {
                        case Reflex.Include:
                            yield return new Route("同步核签/"+b.Name,File,Signature|Proof,cost,null,b.Id); break;
                        case Reflex.Witness:
                            yield return new Route("优先复核/"+b.Name,Signature,Shield,cost,null,b.Id); break;
                        case Reflex.Consent:
                            yield return new Route("委托代签/"+b.Name,File,Signature,cost,null,b.Id); break;
                        case Reflex.Edit:
                            yield return new Route("调阅旁观记录/"+b.Name,Phone,File|Proof,cost,null,b.Id); break;
                        case Reflex.Recount:
                            yield return new Route("清点差额取证/"+b.Name,File,Proof,cost,null,b.Id); break;
                    }
                }
            }
            bool Intercept(Citizen a,Strategy x)
            {
                if(!city.Counters || city.Stock["封条"]<=0 || city.Stock["车位"]<=0 ||
                    (x.Facts&(Phone|File))==0 || x.Rival!=null) return false;
                // Only public application notices are visible. A change of heart can make the inference wrong.
                var threat=city.Actors.Where(k=>k.Key!=a && Visible(a,k.Key,k.Value))
                    .OrderByDescending(k=>AnticipatedRefusal(a,k.Key)-Feeling(a,k.Key))
                    .ThenBy(k=>k.Key.Id,StringComparer.Ordinal).FirstOrDefault();
                if(threat.Key==null) return false;
                if((x.Facts&Permit)!=0 && x.Goal==Passage && city.Stock["车位"]==1) return false;
                int pressure=Drive(a)+w.Link(a,threat.Key).Hurt-Feeling(a,threat.Key);
                if(pressure<60 || x.Goal!=Passage && !w.Link(a,threat.Key).Caught) return false;
                if(game!=null && InspectNotice(a,threat.Key)) return true;
                city.Stock.Spend("封条",a.Id,Day);
                x.Rival=threat.Key;
                threat.Value.Facts|=Alarm;
                ChallengesMade++;
                Note("反制 "+a.Name+" 根据公开申请推测"+threat.Key.Name+"要抢车位，耗一枚封条要求复核");
                Record(a,threat.Key,"异议","暂停普通申请，仍可公示取证",ExchangeKind.Protest);
                w.Link(threat.Key,a).Rivalry+=18;
                return true;
            }
            void Evening()
            {
                Announce();
                foreach(var a in w.cast) Rethink(a,city.Actors[a]);
                if(game!=null) PrepareContest();
                foreach(var a in w.cast.OrderByDescending(v=>Drive(v)+v.Habit.Relay/3).ThenBy(v=>v.Id,StringComparer.Ordinal))
                {
                    var x=city.Actors[a];
                    if(x.Finished || w.Away(a)) continue;
                    if(game!=null && (Together(a,x) || Lure(a,x) || Copy(a,x))) { x.Moves++; continue; }
                    if(Intercept(a,x)) { x.Moves++; continue; }
                    // A refusal is observed only on asking. Retry another route before spending stock.
                    for(int trial=0;trial<=w.cast.Count;trial++)
                    {
                        var path=Route.Plan(x.Facts,x.Goal,Choices(a,x).Select(k=>Shape(a,k)).Where(k=>k.Stock==null || city.Stock[k.Stock]>0),8-Day);
                        if(path==null || path.Count==0)
                        {
                            if(x.Expected!=null) Note("受阻 "+a.Name+" 余下时间或资源不足，无法继续"+x.Expected);
                            x.Expected=null; break;
                        }
                        var op=path[0];
                        if(x.Expected!=null && op.Name!=x.Expected)
                        {
                            Replans++;
                            Note("重排 "+a.Name+" 从「"+x.Expected+"」改走「"+op.Name+"」");
                        }
                        if(op.Ally!=null)
                        {
                            var b=w.Find(op.Ally);
                            if(!Will(b,a))
                            {
                                x.Refused.Add(b.Id);
                                x.Expected=op.Name;
                                Note("婉拒 "+a.Name+"未获"+b.Name+"协助，另找办法");
                                continue;
                            }
                            Invoke(b,a,op.Name);
                            Favours++;
                        }
                        if(op.Stock!=null) city.Stock.Spend(op.Stock,a.Id,Day);
                        if((x.Facts&Alarm)!=0 && op.Adds==Shield) Blocks++;
                        if(game!=null && op.Adds==Permit) Contest.Forget(game.Notices,a);
                        x.Facts|=op.Adds;
                        x.Moves++;
                        x.Expected=path.Count>1?path[1].Name:null;
                        string action=a.Name+" 为「"+Title(x.Goal)+"」执行 "+op.Name;
                        Note("行动 "+action+(path.Count==1?"":" · 后续 "+String.Join(" → ",path.Skip(1).Select(k=>k.Name))));
                        w.Log("行动",action,a);
                        if((x.Facts&x.Goal)!=0)
                        {
                            x.Finished=true;
                            Note("达成 "+a.Name+" · "+Title(x.Goal));
                        }
                        break;
                    }
                }
            }
            internal bool Balanced()
            {
                return city.Stock.Balanced() && city.Stock.Used("车位")==SeatCount &&
                    city.Stock.Used("封条")==ChallengesMade+Fooled && city.Actors.Values.All(x=>x.Moves<=Day &&
                    x.Finished==((x.Goal&x.Facts)!=0) && (x.Facts&(Passage|Public))!=(Passage|Public));
            }
            public string Summary()
            {
                return "晚间 "+Won+" 改志 "+Switched+" 异议 "+ChallengesMade+" 解封 "+Blocks+
                    " 重排 "+Replans+" 夜借 "+Favours+" 白天 "+Completed+" 留存 "+Returns+
                    " | "+String.Join("，",w.cast.Select(a=>a.Name+" "+Title(city.Actors[a].Goal)+(city.Actors[a].Finished?"✓":"未成")));
            }
        }
    }
}
