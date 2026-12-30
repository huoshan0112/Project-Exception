using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public enum TrainMove { Ticket, Enter, Read, Tape, CallEast, CallWest, East, West,
        Hall, SignTunnel, SignEvacuation, SignSeal, ReplayEast, ReplayWest, Leave }
    public enum TrainOutcome { Pending, Tunnel, Evacuation, Seal, Lost }
    public enum TrainRoom { Street, Hall, East, West }

    // One shared departure with separate, public claims. A stamp secures one
    // platform only. Sound selects which stamp is read when the train arrives.
    public sealed partial class TrainField
    {
        public const int End=18;
        internal sealed class Visitor
        {
            internal string Key, Name;
            internal TrainRoom Room;
            internal bool Ticket, Record, Tape, Used, Left, Called;
            internal TrainOutcome Aim;
            internal int Initiative;
            internal Visitor(string key,string name,TrainOutcome aim,int initiative)
            { Key=key; Name=name; Aim=aim; Initiative=initiative; }
        }
        readonly Visitor player=new Visitor("player","你",TrainOutcome.Pending,0);
        readonly List<Visitor> others=new List<Visitor>();
        readonly List<string> log=new List<string>();
        Visitor east,west,tape;
        TrainOutcome eastOrder,westOrder;
        bool westCall;
        int occupied=-1, available;
        public int ChannelFreeAt { get { return available; } }
        public int LastBroadcast { get { return occupied; } }
        public bool PlayerWithdrew { get { return player.Left; } }
        public bool HasTape { get { return player.Tape; } }
        public bool TapeSpent { get { return player.Used; } }
        public TrainOutcome Outcome { get; private set; }
        public string Holder { get; private set; }
        public TrainRoom Position { get { return player.Room; } }
        public bool Inside { get { return Position!=TrainRoom.Street; } }
        public bool HasTicket { get { return player.Ticket; } }
        public string Evidence
        {
            get { return player.Record ?
                "残页 · 发车簿写着停运，背面的检修章却指向东站台。东线通隧道，西线接应滞留者。任一线可封站。" :
                "大厅有一份互相矛盾的行车记录。"; }
        }
        public bool HasClue { get { return player.Record; } }
        public bool TunnelOpen { get { return Outcome==TrainOutcome.Tunnel; } }
        public string Platform { get { return westCall?"西":"东"; } }
        public string EastClaim { get { return Claim(east,eastOrder); } }
        public string WestClaim { get { return Claim(west,westOrder); } }
        public IEnumerable<string> News { get { return log.AsReadOnly(); } }
        // Read-only projections. No route or tower permission is stored on a
        // client. A later change never reprices an already departed journey.
        public sealed class Road
        {
            public readonly string Key, Name;
            public readonly int Minutes;
            public readonly bool Open;
            internal Road(string key,string name,int minutes,bool open)
            { Key=key; Name=name; Minutes=minutes; Open=open; }
        }
        public IEnumerable<Road> Roads
        {
            get
            {
                yield return new Road("tunnel","工程隧道",1,TunnelOpen);
                yield return new Road("shuttle","救援车道",2,Outcome==TrainOutcome.Evacuation);
                yield return new Road("river","沿江栈道",3,Outcome!=TrainOutcome.Seal && Outcome!=TrainOutcome.Lost);
                yield return new Road("dyke","堤顶步道",5,Outcome!=TrainOutcome.Lost);
                yield return new Road("outer","老街外环",7,true);
            }
        }
        public Road Fastest { get { return Roads.Where(r=>r.Open).OrderBy(r=>r.Minutes).First(); } }
        public string Streetscape
        {
            get
            {
                switch(Outcome)
                {
                    case TrainOutcome.Tunnel:return "工程线亮灯，隧道卷闸升起";
                    case TrainOutcome.Evacuation:return "接驳车出站，街口开辟救援车道";
                    case TrainOutcome.Seal:return "防潮门闭合，街灯仍亮，沿堤绕行";
                    case TrainOutcome.Lost:return "站牌失去文字，静潮截断沿堤路";
                    default:return "隧道上锁，沿堤通行";
                }
            }
        }
        static string Claim(Visitor v,TrainOutcome aim)
        {
            return v==null?"空缺":v.Name+" · "+(aim==TrainOutcome.Tunnel?"工程线":aim==TrainOutcome.Seal?"封站":"撤离");
        }
        internal TrainField(IEnumerable<Visitor> candidates)
        {
            others.AddRange(candidates.OrderByDescending(v=>v.Initiative).ThenBy(v=>v.Key,StringComparer.Ordinal));
            log.Add("非致命 · 持票入场。第18分钟末班车读取最后广播对应的站台。落选者失去占用的时间。");
        }
        internal IEnumerable<TrainMove> Options(int now)
        {
            return Enum.GetValues(typeof(TrainMove)).Cast<TrainMove>().Where(m=>Allowed(player,m) &&
                (available<=now || !Broadcast(m))).ToArray();
        }
        static bool Broadcast(TrainMove m)
        {
            return m==TrainMove.CallEast || m==TrainMove.CallWest || m==TrainMove.ReplayEast || m==TrainMove.ReplayWest;
        }
        bool Allowed(Visitor v,TrainMove m)
        {
            if(Outcome!=TrainOutcome.Pending || v.Left) return false;
            bool hall=v.Room==TrainRoom.Hall;
            bool platform=v.Room==TrainRoom.East || v.Room==TrainRoom.West;
            switch(m)
            {
                case TrainMove.Ticket:return v.Room==TrainRoom.Street && !v.Ticket;
                case TrainMove.Enter:return v.Room==TrainRoom.Street && v.Ticket;
                case TrainMove.Read:return hall && !v.Record;
                case TrainMove.Tape:return hall && tape==null;
                case TrainMove.CallEast:return hall && !v.Called && westCall;
                case TrainMove.CallWest:return hall && !v.Called && !westCall;
                case TrainMove.East:case TrainMove.West:return hall;
                case TrainMove.Hall:return platform;
                case TrainMove.SignTunnel:return v.Record && v.Room==TrainRoom.East && east==null && west!=v;
                case TrainMove.SignEvacuation:return v.Record && v.Room==TrainRoom.West && west==null && east!=v;
                case TrainMove.SignSeal:return v.Record && east!=v && west!=v &&
                    ((v.Room==TrainRoom.East && east==null)||(v.Room==TrainRoom.West && west==null));
                case TrainMove.ReplayEast:case TrainMove.ReplayWest:
                    return platform && v.Tape && !v.Used && westCall==(m==TrainMove.ReplayEast);
                case TrainMove.Leave:return hall;
                default:return false;
            }
        }
        internal bool Play(string command,int minute)
        {
            if(command.StartsWith("give:",StringComparison.Ordinal)) return GiveTape(command.Substring(5),minute);
            if(command.StartsWith("askE:",StringComparison.Ordinal) || command.StartsWith("askW:",StringComparison.Ordinal))
                return Request(command.Substring(5),command[3]=='W',minute);
            if(!Enum.IsDefined(typeof(TrainMove),command) || minute>=End) return false;
            return Act(player,(TrainMove)Enum.Parse(typeof(TrainMove),command),minute);
        }
        bool Act(Visitor v,TrainMove m,int minute)
        {
            if(!Allowed(v,m)) return false;
            if(Broadcast(m))
            {
                if(minute<available) return false;
                // A two-minute recording monopolizes the channel for its entire playback.
                available=minute+(v.Room==TrainRoom.Hall?1:2);
                occupied=minute;
                if(v.Room==TrainRoom.Hall) v.Called=true;
            }
            switch(m)
            {
                case TrainMove.Ticket:v.Ticket=true;break;
                case TrainMove.Enter:v.Room=TrainRoom.Hall;break;
                case TrainMove.Read:v.Record=true;break;
                case TrainMove.Tape:tape=v; v.Tape=true;break;
                case TrainMove.East:v.Room=TrainRoom.East;break;
                case TrainMove.West:v.Room=TrainRoom.West;break;
                case TrainMove.Hall:v.Room=TrainRoom.Hall;break;
                case TrainMove.Leave:v.Room=TrainRoom.Street;v.Left=true;break;
                case TrainMove.SignTunnel:case TrainMove.SignEvacuation:case TrainMove.SignSeal:
                    var result=m==TrainMove.SignTunnel?TrainOutcome.Tunnel:
                        m==TrainMove.SignEvacuation?TrainOutcome.Evacuation:TrainOutcome.Seal;
                    if(v.Room==TrainRoom.East) { east=v; eastOrder=result; }
                    else { west=v; westOrder=result; }
                    break;
                case TrainMove.ReplayEast:case TrainMove.ReplayWest:
                    v.Used=true; goto case TrainMove.CallEast;
                case TrainMove.CallEast:case TrainMove.CallWest:
                    westCall=m==TrainMove.CallWest || m==TrainMove.ReplayWest;break;
                default:throw new InvalidOperationException();
            }
            // Public loudspeaker and register only. Do not publish private plans.
            if(v==player || Broadcast(m) ||
                m==TrainMove.SignTunnel || m==TrainMove.SignEvacuation || m==TrainMove.SignSeal)
                log.Add(minute+"′ "+v.Name+" · "+Label(m));
            return true;
        }
        public static string Label(TrainMove m)
        {
            return new[]{"领取临时票","验票进站","查行车簿","取唯一的双面录音带","广播东站台","广播西站台",
                "去东站台","去西站台","回广播厅","登记工程线","登记撤离线","登记封站","回放东站广播",
                "回放西站广播","带线索离场（不可重入）"}[(int)m];
        }
        internal void Tick(int minute,CivicWeek.Campaign week)
        {
            if(minute==End)
            {
                var winner=westCall?west:east;
                Outcome=winner==null?TrainOutcome.Lost:westCall?westOrder:eastOrder;
                Holder=winner==null?null:winner.Key;
                log.Add("18′ "+(winner==null?"无人定局":winner.Name+"定局")+" · "+Streetscape);
                foreach(var v in others.Concat(new[]{player})) v.Room=TrainRoom.Street;
                week.ApplyField(Outcome);
            }
            else if(minute>=5 && minute%2==1)
                foreach(var v in others) Decide(v,minute,week.PersonalWorld);
        }

        // Plan from remaining actions, visible registration and broadcast.
        // Visitors can support an existing claim even if they did not submit it.
        void Decide(Visitor v,int minute,CivicWeek world)
        {
            var move=Plan(v,minute);
            if(move==TrainMove.Leave) OfferBeforeLeaving(v,minute,world);
            if(move.HasValue) Act(v,move.Value,minute);
        }
        TrainMove? Plan(Visitor v,int minute)
        {
            TrainMove? move=null;
            Func<TrainMove,bool> tryMove=m=>{
                if(!Allowed(v,m) || (Broadcast(m) && minute<available)) return false;
                move=m; return true;
            };
            if(v.Left) return move;
            int remaining=(End-minute+1)/2;
            bool wantsWest=v.Aim==TrainOutcome.Evacuation ||
                (v.Aim==TrainOutcome.Seal && (westOrder==v.Aim || (eastOrder!=v.Aim && (east!=null || (west==null && westCall)))));
            TrainRoom dest=wantsWest?TrainRoom.West:TrainRoom.East;
            var claimant=wantsWest?west:east;
            bool satisfied=claimant!=null && (wantsWest?westOrder:eastOrder)==v.Aim;
            bool switchNeeded=westCall!=wantsWest;
            if(!v.Ticket) { tryMove(TrainMove.Ticket);return move; }
            if(v.Room==TrainRoom.Street) { tryMove(TrainMove.Enter);return move; }
            if(satisfied)
            {
                if(!switchNeeded) return move;
                if(v.Room==TrainRoom.Hall)
                {
                    if(!v.Called) tryMove(wantsWest?TrainMove.CallWest:TrainMove.CallEast);
                    else if(v.Tape && !v.Used) tryMove(wantsWest?TrainMove.West:TrainMove.East);
                    else tryMove(TrainMove.Tape);
                }
                else if(!tryMove(wantsWest?TrainMove.ReplayWest:TrainMove.ReplayEast))
                    tryMove(TrainMove.Hall);
                return move;
            }
            if(claimant!=null)
            {
                if(v.Room!=TrainRoom.Hall) tryMove(TrainMove.Hall);
                else if(!v.Record) tryMove(TrainMove.Read);
                else tryMove(TrainMove.Leave);
                return move;
            }
            if(!v.Record) { tryMove(TrainMove.Read);return move; }
            if(v.Room==dest)
            {
                tryMove(v.Aim==TrainOutcome.Seal?TrainMove.SignSeal:
                    wantsWest?TrainMove.SignEvacuation:TrainMove.SignTunnel);
                return move;
            }
            if(v.Room!=TrainRoom.Hall) { tryMove(TrainMove.Hall);return move; }
            if(switchNeeded && remaining>=3)
            {
                if(remaining>=4 && tryMove(TrainMove.Tape)) return move;
                if(tryMove(wantsWest?TrainMove.CallWest:TrainMove.CallEast)) return move;
            }
            tryMove(wantsWest?TrainMove.West:TrainMove.East);
            return move;
        }
        internal bool Valid(int minute,CivicWeek week)
        {
            if(available<occupied+1 || available>occupied+2 || occupied< -1 || occupied>minute || occupied>=End ||
                (east==null ? eastOrder!=TrainOutcome.Pending : eastOrder!=TrainOutcome.Tunnel && eastOrder!=TrainOutcome.Seal) ||
                (west==null ? westOrder!=TrainOutcome.Pending : westOrder!=TrainOutcome.Evacuation && westOrder!=TrainOutcome.Seal)) return false;
            if((minute<End)!=(Outcome==TrainOutcome.Pending) || player.Key!="player" || others.Count>7 ||
                others.Any(v=>week.SlotFor(v.Key)==null) || others.Select(v=>v.Key).Distinct().Count()!=others.Count) return false;
            var all=others.Concat(new[]{player}).ToArray();
            if(all.Any(v=>(v.Room!=TrainRoom.Street && (!v.Ticket || v.Left || minute>=End)) || v.Tape!=(v==tape) || (v.Used && !v.Tape))) return false;
            if((east!=null && (east==west || !all.Contains(east) || !east.Record)) ||
                (west!=null && (!all.Contains(west) || !west.Record)) || (tape!=null && !all.Contains(tape))) return false;
            var winner=westCall?west:east;
            return minute<End ? Holder==null :
                Holder==(winner==null?null:winner.Key) && Outcome==(winner==null?TrainOutcome.Lost:westCall?westOrder:eastOrder);
        }
    }
}
