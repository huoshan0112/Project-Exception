using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        internal string StationPartner(string id)
        {
            return cast.First(a=>a.Story.Bio.Key==id).Story.Bio.Partner;
        }
    }
    public sealed partial class TrainField
    {
        // Position and visible movements only. A forecast never reserves a resource.
        public sealed class Passenger
        {
            public readonly string Key, Name;
            public readonly TrainRoom Room;
            public readonly bool Gone, Ticket, Tape;
            public readonly TrainMove? Next;
            internal Passenger(Visitor v,TrainMove? next)
            {
                Key=v.Key; Name=v.Name; Room=v.Room; Gone=v.Left; Ticket=v.Ticket;
                Tape=v.Tape && !v.Used; Next=next;
            }
        }
        public bool TapeAvailable { get { return tape==null; } }
        public IEnumerable<Passenger> Passengers(int minute)
        {
            int next=Math.Max(5,minute+1+minute%2);
            foreach(var v in others)
                yield return new Passenger(v,next>=End?null:Plan(v,next));
        }

        // The requester cannot operate another person's controls remotely.
        Visitor Nearby(string id)
        {
            return Outcome!=TrainOutcome.Pending || player.Left?null:
                others.Find(v=>v.Key==id && !v.Left && v.Room==player.Room);
        }
        public string Answer(string id)
        {
            var v=Nearby(id);
            if(v==null) return "";
            if(v.Aim==TrainOutcome.Seal) return "水位还在涨。哪边肯关闸，我就替哪边喊。";
            if(v.Aim==TrainOutcome.Evacuation) return "西边还有人等车。先把他们接回来。";
            return "他们把工程线划掉了。我得从东边过去。";
        }
        // A witness may ask for the tape if the current broadcast would
        // suppress their own line and the ordinary microphone is out of reach.
        public string InterestedBorrower(int minute)
        {
            if(minute<0 || minute>=End-1 || available>=End || tape!=player || player.Used || player.Left || !Inside || Outcome!=TrainOutcome.Pending) return null;
            var favoured=westCall?westOrder:eastOrder;
            var threatened=westCall?eastOrder:westOrder;
            if(threatened==TrainOutcome.Pending || favoured==threatened) return null;
            var candidate=others.Where(v=>v.Room==player.Room && !v.Left && v.Aim==threatened &&
                (v.Called || v.Room!=TrainRoom.Hall))
                .OrderByDescending(v=>v==east || v==west).ThenByDescending(v=>v.Initiative).FirstOrDefault();
            return candidate==null?null:candidate.Key;
        }
        public bool CanGiveTape(string id)
        {
            var receiver=Nearby(id);
            return receiver!=null && player.Room!=TrainRoom.Street && tape==player && !player.Used;
        }
        bool GiveTape(string id,int minute)
        {
            if(!CanGiveTape(id) || minute>=End) return false;
            var recipient=Nearby(id);
            TransferTape(player,recipient,minute);
            // Respond to the handoff now, using the same planner. Only allow
            // movement here. The next ordinary turn still owns the replay.
            if(recipient.Room==TrainRoom.Hall && recipient.Called && minute<End-1)
            {
                var reply=Plan(recipient,minute);
                if(reply==TrainMove.East || reply==TrainMove.West)
                    Act(recipient,reply.Value,minute);
            }
            return true;
        }
        void TransferTape(Visitor from,Visitor to,int minute)
        {
            from.Tape=false; tape=to; to.Tape=true;
            log.Add(minute+"′ "+from.Name+" 把录音带交给"+to.Name);
        }
        // A departing carrier can still help a compatible witness. Prefer a
        // partner who has already spent their ordinary broadcast.
        void OfferBeforeLeaving(Visitor v,int minute,CivicWeek world)
        {
            if(v!=tape || v.Used || minute>=End-1) return;
            var friend=world.StationPartner(v.Key);
            var partner=others.Where(a=>a!=v && a.Room==v.Room && (a.Aim==v.Aim || a.Key==friend) && !a.Left)
                .OrderByDescending(a=>a.Called).ThenByDescending(a=>a.Record)
                .FirstOrDefault(a=>eastOrder==a.Aim || westOrder==a.Aim ||
                    (a.Aim==TrainOutcome.Tunnel && east==null) ||
                    (a.Aim==TrainOutcome.Evacuation && west==null) ||
                    (a.Aim==TrainOutcome.Seal && (east==null || west==null)));
            if(partner!=null) TransferTape(v,partner,minute);
        }
        public string RequestStatus(string id,bool toWest,int minute)
        {
            var v=Nearby(id);
            if(v==null || minute>=End) return "已经走远";
            var line=toWest?westOrder:eastOrder;
            if(v.Room==TrainRoom.Street) return "进站再说";
            if(line==TrainOutcome.Pending) return "得先有人签字";
            if(v.Aim!=line) return "这趟车我不能帮你";
            if(toWest==westCall) return "已经是这条线";
            if(minute<available) return "等广播结束";
            if(v.Room==TrainRoom.Hall ? v.Called : !v.Tape || v.Used) return "手上没法改播";
            return "";
        }
        bool Request(string id,bool toWest,int minute)
        {
            if(RequestStatus(id,toWest,minute)!="") return false;
            var v=Nearby(id);
            var m=v.Room==TrainRoom.Hall?(toWest?TrainMove.CallWest:TrainMove.CallEast):
                (toWest?TrainMove.ReplayWest:TrainMove.ReplayEast);
            if(!Act(v,m,minute)) return false;
            log.Add(minute+"′ "+v.Name+" 应你的请求改播"+(toWest?"西":"东")+"台");
            return true;
        }
    }
}
