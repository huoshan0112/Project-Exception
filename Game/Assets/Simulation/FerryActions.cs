using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    // Adapter for one transfer window. No test flag sets a driver's answer.
    public sealed class FerryActions
    {
        const string Absent="ticket/1/absent", Drive="补接", Duty="核票", Player="玩家";
        readonly Transfer gate;
        readonly ErrandBoard board=new ErrandBoard();
        readonly PersonalKnowledge clerk=new PersonalKnowledge("梁素琴");
        readonly PersonalKnowledge driver=new PersonalKnowledge("罗建国");
        readonly PersonalKnowledge player=new PersonalKnowledge(Player);
        readonly List<string> trace=new List<string>();
        readonly int audit,delay;
        int logged,action=-1;
        readonly List<Evidence> mail=new List<Evidence>();
        Evidence receipt;
        public Errand Audit { get; private set; }
        public int PlayerStanding { get { return board.Trust("近站司机",Player); } }
        public string AskDriver()
        {
            if(Minute==30) return gate.Support ? "人都安置好了。" : "还有人没上车。";
            if(gate.Collected) return "一号已经接回来了。";
            if(Ride==null) return driver.Read(Absent,Minute)==Belief.No ? "一号在，座还得另外数。" : "还没核清楚。";
            if(Ride.State==ErrandState.Cancelled) return "一号回来了，补接撤了。";
            if(driver.Read(Absent,Minute)==Belief.No) return "一号在，座还得另外数。";
            if(Ride.State==ErrandState.Done) return "接班的人到了，还得等接到人。";
            if(Ride.State==ErrandState.Travelling) return Ride.Worker+"说第 "+Ride.Arrival+" 分钟到，先别算他到了。";
            return Ride.State==ErrandState.Open ? "我在等人回话。" : "没赶上。";
        }
        bool volunteered, declined;
        readonly List<string> desk=new List<string>(), checks=new List<string>();
        public IEnumerable<string> AskDispatch() { return desk.AsReadOnly(); }
        public IEnumerable<string> AskClerk() { return checks.AsReadOnly(); }
        public bool Decline()
        {
            if(!CanVolunteer) return false;
            declined=true; action=Minute;
            Note("玩家拒绝替班，其他候选继续");
            return true;
        }
        public int Minute { get { return gate.Minute; } }
        public Errand Ride { get; private set; }
        public IEnumerable<Errand> Jobs { get { return board.Jobs; } }
        public IEnumerable<string> Trace { get { return trace.AsReadOnly(); } }
        public bool Support { get { return gate.Support; } }
        public bool Collected { get { return gate.Collected; } }
        public bool SeatGiven { get { return gate.SeatGiven; } }
        internal string SeatHistory { get { return gate.SeatHistory; } }
        public string Outcome { get { return gate.Report; } }
        public bool CanVolunteer
        {
            get { return Free && !declined && !volunteered && Jobs.Any(j=>j.Owner!=Player && j.Skill==Duty &&
                j.State==ErrandState.Open && j.Deadline>=Minute+3); }
        }
        bool Free
        {
            get { return Minute<30 && action!=Minute &&
                !Jobs.Any(j=>j.Worker==Player && j.State==ErrandState.Travelling); }
        }
        public FerryActions(bool leaves=true,int auditMinute=6,int delivery=1,
            int reliefCost=96,int counterTravel=4,int backupTravel=12,int dutyUntil=31,bool sessionRoster=false)
        {
            if(auditMinute<2 || auditMinute>=20 || delivery<1 || delivery>30)
                throw new ArgumentOutOfRangeException();
            gate=new Transfer(leaves);
            audit=auditMinute;
            delay=delivery;
            board.Register(new ShiftWorker("近站司机",Drive,4,30,Duty,reliefCost,0,dutyUntil));
            board.Register(new ShiftWorker("远站司机",Drive,backupTravel,55));
            board.Register(new ShiftWorker(sessionRoster?"liang":"值班员",Duty,counterTravel,45));
        }
        void Note(string text) { trace.Add(Minute.ToString("00")+" "+text); }
        void Flush()
        {
            foreach(string text in board.History.Skip(logged)) { trace.Add(text); logged++; }
        }
        public void CloseNearRoad() { board.Block("近站司机"); Note("近站道路封闭，出发后才能发现"); }

        // Reports can prompt a check, but only the clerk's own ledger can confirm absence.
        public bool TellClerk(bool absent)
        {
            if(!Free || gate.Departed) return false;
            var claim=player.Observe("claim",absent,Minute,Minute+3);
            clerk.Receive(claim,Minute,clerk.TrustFor(Player,Minute));
            action=Minute;
            Note("玩家私下说一号"+(absent?"不在":"在场")+"，梁准备复核");
            return true;
        }
        public bool Inspect()
        {
            if(!Free || gate.Departed) return false;
            receipt=player.Observe(Absent,!gate.Waiting.Contains(1),Minute,Minute+4);
            action=Minute;
            Note("玩家独自核票，一号"+(receipt.Value?"不在":"在场"));
            return true;
        }
        public bool Relay()
        {
            if(!Free || receipt==null || receipt.Expires<=Minute || gate.Departed) return false;
            driver.Receive(receipt,Minute,90);
            Note("玩家交给罗第 "+receipt.Observed+" 分钟的核票记录");
            receipt=null; action=Minute; return true;
        }
        // The player can start a parallel check instead of doing it personally.
        // The same finite pool handles roster checks and the driver's duty.
        public bool AskForAudit()
        {
            if(!Free || Audit!=null || Minute>=18) return false;
            Audit=board.Request(Player,Duty,19,45);
            action=Minute; Flush(); return true;
        }
        public bool CancelAudit()
        {
            if(!Free || Audit==null || !board.Cancel(Audit)) return false;
            action=Minute; Flush(); return true;
        }
        public bool Volunteer()
        {
            if(!CanVolunteer) return false;
            board.Register(new ShiftWorker(Player,Duty,2,60));
            action=Minute; volunteered=true;
            Note("玩家报名替班"); return true;
        }
        public bool Withdraw()
        {
            if(!volunteered || action==Minute || !Jobs.Any(j=>j.Owner!=Player && j.Skill==Duty &&
                (j.State==ErrandState.Open || (j.Worker==Player && j.State==ErrandState.Travelling)))) return false;
            if(!board.Withdraw(Player)) return false;
            action=Minute; Flush(); Note("玩家退出替班"); return true;
        }
        public bool Recall()
        {
            if(!Free || !gate.Recall()) return false;
            action=Minute; Note("玩家召回一号"); Recheck(); return true;
        }
        public bool GiveSeat()
        {
            if(!Free || !gate.UseSeat()) return false;
            action=Minute; Note("玩家让出工作席，放弃随车离开"); return true;
        }
        // A return through the gate is visible at the desk. Older messages can still arrive.
        void Recheck()
        {
            driver.Observe(Absent,false,Minute,31);
            desk.Add(Minute.ToString("00")+" 一号回队");
            if(Ride!=null && board.Cancel(Ride)) Flush();
        }
        void Decide()
        {
            if(Audit!=null && Audit.State==ErrandState.Done && Audit.Arrival==Minute)
            {
                var witness=new PersonalKnowledge(Audit.Worker);
                receipt=player.Receive(witness.Observe(Absent,!gate.Waiting.Contains(1),Minute,Minute+4),Minute,85);
                Note("受托人只向玩家交回票据，一号"+(receipt.Value?"不在":"在场"));
            }
            foreach(var pending in mail.Where(x=>Minute>=x.Observed+delay).ToArray())
            {
                if(Minute<pending.Expires)
                {
                    driver.Receive(pending,Minute,95);
                    Note("罗收到梁的核票结果");
                }
                else Note("梁的消息到达时已过期");
                mail.Remove(pending);
            }
            if(!gate.Departed && (Minute==audit || clerk.Now.Any(e=>e.Topic=="claim" && e.Heard==Minute-1)))
            {
                var pending=clerk.Observe(Absent,!gate.Waiting.Contains(1),Minute,Minute+8);
                mail.Add(pending);
                checks.Add(Minute.ToString("00")+" 核票，一号"+(pending.Value?"不在":"在场"));
                Note("梁核票，一号"+(pending.Value?"不在":"在场"));
            }
            if(Minute==20)
            {
                bool missing=gate.Missing.Contains(1);
                driver.Observe(Absent,missing,Minute,31);
                desk.Add(Minute.ToString("00")+" 未上车 "+(gate.Missing.Any()?String.Join(",",gate.Missing):"无"));
                Note("发车核对，未上车 "+(gate.Missing.Any()?String.Join(",",gate.Missing):"无"));
            }
            var belief=driver.Read(Absent,Minute);
            if(Ride==null && Minute<29 && (belief==Belief.Likely || belief==Belief.Yes))
            {
                Ride=board.Request(driver.Owner,Drive,29,60);
                desk.Add(Minute.ToString("00")+" 请求补接一号");
            }
        }
        internal bool PlayerBoarded { get { return gate.PlayerAboard; } }
        public void Advance(int until) { Advance(until,true); }
        internal void Advance(int until,bool presentAtDeparture)
        {
            if(until<Minute || until>30) throw new ArgumentOutOfRangeException();
            while(Minute<until)
            {
                gate.Advance(1,presentAtDeparture);
                board.Tick();
                Flush();
                Decide();
                Flush();
                if(gate.Departed && !gate.Driver && Ride!=null && Ride.State==ErrandState.Done &&
                    gate.Missing.Contains(1) && gate.Ask(Ride.Arrival<=Minute))
                {
                    if(!gate.Book(1,Minute+1)) throw new InvalidOperationException("Invalid dispatch");
                    desk.Add(Minute.ToString("00")+" "+Ride.Worker+" 报到");
                    Note(Ride.Worker+" 已到，调度台确认下一分钟补接");
                }
                if(Minute==gate.ReturnMinute)
                {
                    desk.Add(Minute.ToString("00")+" 一号实际接回");
                    Note("一号实际接回");
                }
                if(Minute==30) Note("封账 "+Outcome);
            }
        }
    }
}
