using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    // Experimental scenario. Positions in the M1 world are stations, not continuous coordinates.
    public sealed class Tower
    {
        readonly World world;
        readonly List<string> phone=new List<string>(), audit=new List<string>();
        Mind gu,lin,xu;
        bool safe,lit,asked,alarm,knowsSwap,distrust,exposed,claim,corrected,caughtBefore;
        public bool Allied { get; private set; }
        public string Owner { get; private set; }
        public Ending End { get; private set; }
        public int Round { get { return world.Round; } }
        public int Tick { get { return world.Now; } }
        public int Day { get { return Tick/2+1; } }
        public readonly int RivalFrom;
        public Place Here { get { return Site("you"); } }
        public bool PowerOn { get { return lit; } }
        public bool Verified { get; private set; }
        public IEnumerable<string> Phone { get { return phone.AsReadOnly(); } }
        public IEnumerable<string> Audit { get { return audit.AsReadOnly(); } }
        public string Contract { get; private set; }

        public string Nearby
        {
            get
            {
                var list=new List<string>();
                if(Site("gu")==Here) list.Add("顾言");
                if(Site("lin")==Here) list.Add("林秋");
                if(Site("xu")==Here) list.Add("许遥");
                return list.Count==0?"无人":String.Join("、",list);
            }
        }

        public string Reason(string cmd)
        {
            switch(cmd)
            {
                case "expose": return "需要顾言的公开假消息和你亲自取得的证据，且只能公布一次。";
                case "deal": return "需与顾言同地、尚未签约、未失信或揭穿他，且你还没有通行证。";
                case "tip": return "他已有判断、已与你结盟或不再相信你。";
                case "ask": return "需在前三天、电力未恢复时首次提出。";
                case "aid": return "需要在医院且伤员尚未稳定。";
                case "summit": return "须持证、在塔下并已供电。";
                case "power": return "仅在医院或白塔未供电时可操作。";
                case "search": return "请在医院查簿或到档案馆取尚未被领走的原件。";
                default: return "指令不可用，输入 help 查询。";
            }
        }

        public Tower(int rivalFrom=4)
        {
            if(rivalFrom<1) throw new ArgumentOutOfRangeException("rivalFrom");
            RivalFrom=rivalFrom;
            world=new World(14,new Entity("you",Power.Swap,0),new Entity("gu",Power.None,0),
                new Entity("lin",Power.None,0),new Entity("xu",Power.None,0),
                new Entity("marker",Power.None,(int)Place.Tower,0,true));
            Start();
        }

        Place Site(string id) { return (Place)world.Get(id).Position; }
        void Tell(string msg) { phone.Add("D"+Day+(Tick%2==0?" 上午 ":" 下午 ")+msg); }
        void Start()
        {
            phone.Clear();
            gu=new Mind("gu"){ObservedSwap=knowsSwap};
            lin=new Mind("lin");
            xu=new Mind("xu"){Belief=Place.Clinic};
            safe=lit=asked=alarm=Allied=Verified=exposed=claim=corrected=false;
            Owner=null;
            Contract="无";
            Tell("公交车停在隧道。林秋在找急救箱，许遥递来手机，顾言问你愿不愿意同行。");
            Tell("广播｜七日内找出唯一通行证，接通电源，在白塔登顶。旧档案和医院都有线索。");
            if(distrust) Tell("顾言｜上次医院的假线索，我还记得。");
            if(knowsSwap) Tell("顾言｜这次，你还打算跟塔边那块路标换位置吗？");
            if(Round>=RivalFrom) Tell("广播｜本轮第七天下午，竞争者也可登顶。持证同行需双方到场。");
        }

        // A false return consumes no time. Read-only phone commands live in the host.
        bool Command(string cmd)
        {
            switch(cmd)
            {
                case "wait": return true;
                case "clinic": world.Get("you").Position=(int)Place.Clinic; return true;
                case "archive": world.Get("you").Position=(int)Place.Archive; return true;
                case "tower": world.Get("you").Position=(int)Place.Tower; return true;
                case "swap":
                    bool seen=Site("gu")==Here;
                    if(!world.Swap("you","you","marker",Field.Position)) return false;
                    if(seen) { gu.ObservedSwap=true; knowsSwap=true; Tell("顾言目睹了换位。"); }
                    return true;
                case "deal":
                    if(Allied || exposed || distrust || Here!=Site("gu") || Owner=="you") return false;
                    Allied=true;
                    Tell(Round<RivalFrom ? "顾言｜我这轮进不去。通电后到塔下等我，我把通行证交给你。" :
                        "顾言｜若我拿证并恢复供电，第七天下午在塔下会合。我带你一起走。");
                    return true;
                case "tip":
                    if(distrust || gu.HasPass || gu.KnowsGone || Allied || gu.Belief==Place.Clinic) return false;
                    gu.Belief=Place.Clinic;
                    Tell("私信｜你告诉顾言通行证在医院。他回复「我去核实」。");
                    return true;
                case "ask":
                    if(asked || lit || Tick>=6) return false;
                    asked=true;
                    Contract="林秋答应第 3 天下午前给白塔供电，急救优先";
                    Tell("协议｜"+Contract);
                    return true;
                case "aid":
                    if(Here!=Place.Clinic || safe) return false;
                    safe=true;
                    Tell("医院｜你已接手救治。");
                    return true;
                case "power":
                    if(lit || (Here!=Place.Clinic && Here!=Place.Tower)) return false;
                    Light("你");
                    return true;
                case "search":
                    if(Here==Place.Clinic)
                    {
                        Verified=true;
                        Tell("亲见｜转交簿写着「原件已转档案馆」。");
                        return true;
                    }
                    if(Here!=Place.Archive || Owner!=null) return false;
                    Owner="you"; Verified=true;
                    Tell("亲见｜拿到通行证。还需供电，到塔后输入 summit。");
                    return true;
                case "expose":
                    if(!claim || !Verified || exposed) return false;
                    exposed=true;
                    caughtBefore=true;
                    if(Allied) { Allied=false; Tell("协议｜公开指控使同行协议失效。"); }
                    Tell("论坛｜你公布原始记录，顾言的消息已被标记为虚假。塔方暂停他的资格。");
                    if(Owner=="gu")
                    {
                        Owner=null; gu.HasPass=false; gu.KnowsGone=true;
                        Tell("广播｜通行证退回档案馆，可重新领取。");
                    }
                    return true;
                case "summit":
                    if(Here!=Place.Tower || !lit || Owner!="you") return false;
                    End=Ending.Player;
                    Tell("结局 · 登顶｜你取得改写权。本局封卷。");
                    return true;
                default: return false;
            }
        }

        void Light(string who)
        {
            lit=true;
            Tell("电网｜"+who+"接通了白塔电源。");
            if(asked && Tick<6)
            {
                Contract=who=="林秋"?"林秋已履约":"他人已供电，委托解除";
                Tell("协议｜"+Contract);
            }
        }

        Move Plan(Mind m)
        {
            string reason;
            var choice=m.Plan(Site(m.Id),lit,safe,alarm,asked && Tick<6,Allied,!distrust,caughtBefore,out reason);
            audit.Add(Round+"/"+Tick+" "+m.Id+" "+reason);
            return choice;
        }

        void Execute(Mind m, Move move)
        {
            if(move==null) return;
            var site=Site(m.Id);
            switch(move.Action)
            {
                case Act.Travel:
                    world.Get(m.Id).Position=(int)move.Site;
                    return;
                case Act.Search:
                    if(site==Place.Clinic)
                    {
                        m.Belief=Place.Archive; distrust=true;
                        Tell("顾言｜转交簿上写的可是档案馆。我会记住这次。");
                    }
                    else if(site==Place.Archive)
                    {
                        if(Owner==null && !exposed)
                        {
                            m.HasPass=true; Owner=m.Id;
                            Tell("广播｜顾言已在档案馆登记领证。");
                        }
                        else m.KnowsGone=true;
                    }
                    return;
                case Act.Mislead:
                    claim=true;
                    Tell("顾言 · 论坛｜原件还在医院，别去档案馆。");
                    break;
                case Act.Probe:
                    Tell("顾言 · 试探｜如果我把塔边的路标挪走，你还过得去吗？");
                    break;
                case Act.Restore:
                    if(!lit) Light(m.Id=="lin"?"林秋":"顾言");
                    break;
                case Act.Rescue:
                    if(!safe) { safe=true; Tell("医院｜林秋已稳定伤员。"); }
                    break;
                case Act.Check:
                    if(site==Place.Clinic) { m.Belief=Place.Archive; m.KnowsLie=claim; }
                    break;
                case Act.Warn:
                    m.Warned=true;
                    corrected=true;
                    Tell("许遥 · 论坛｜顾言说的和医院转交簿矛盾。去医院 search 取证后可 expose。");
                    break;
                case Act.Publish:
                    Tell("许遥 · 论坛｜转交簿显示，原件最初送往档案馆。");
                    break;
            }
            m.Done|=move.Gives;
        }

        public bool Step(string cmd)
        {
            if(End!=Ending.Open || !Command(cmd)) return false;
            if(End!=Ending.Open) return true;
            if(Tick==1 && !safe)
            {
                alarm=true;
                Tell("医院求救｜伤员恶化。"+(asked?"林秋先救人，再尝试供电。":""));
            }
            // Freeze choices before committing. Shared light switch is idempotent.
            var g=Plan(gu); var l=Plan(lin); var x=Plan(xu);
            Execute(gu,g); Execute(lin,l); Execute(xu,x);
            if(claim && !corrected && (xu.Done & Facts.Checked)!=0) xu.KnowsLie=true;
            if(Tick==5 && asked && !lit) { Contract="逾期"; Tell("协议｜林秋未能及时供电。"); }
            if(Round<RivalFrom && Allied && gu.HasPass && lit &&
                Site("gu")==Place.Tower && Here==Place.Tower)
            {
                gu.HasPass=false; gu.KnowsGone=true; Owner="you"; Allied=false;
                Tell("协议｜顾言交出通行证。输入 summit 完成登顶。");
            }
            if(Tick==11 && Owner=="gu" && Round>=RivalFrom)
                Tell(Allied ? "广播｜明天下午顾言可登顶。你须在白塔会合。" :
                    "广播｜明天下午顾言可登顶。本轮可能永久结束。"+(claim?"若有亲见记录，可提交异议。":""));
            if(Tick==13 && Round>=RivalFrom && gu.HasPass && !exposed && lit && Site("gu")==Place.Tower)
            {
                End=Allied && Here==Place.Tower ? Ending.Together : Ending.Lost;
                Tell(End==Ending.Together ? "结局 · 同行｜顾言兑现承诺，你们一起离开。" :
                    "结局 · 迷失｜顾言改写了契约法。你留在同一段清晨，故事到此结束。");
                return true;
            }
            world.Advance(1);
            if(Tick==0) Start();
            return true;
        }
    }
}
