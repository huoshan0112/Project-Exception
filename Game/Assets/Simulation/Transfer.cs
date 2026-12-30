using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    // Small scheduling fixture. Time is minutes since opening; IDs 1..6 hold tickets.
    // Waiting order does not imply ticket priority. Dispatch is deterministic at minute 20.
    public sealed class Transfer
    {
        readonly bool firstLeaves;
        public Transfer() : this(true) {}
        readonly ResourceBook seats=new ResourceBook("ferry");
        public Transfer(bool firstLeaves)
        {
            this.firstLeaves=firstLeaves;
            seats.Open("seat",7);
            if(!seats.Hold("seat","player","staff",0)) throw new InvalidOperationException();
        }
        internal int FreeSeats { get { return seats["seat"]; } }
        internal string SeatHistory { get { return seats.History; } }
        internal bool SeatsBalanced()
        {
            return seats.Balanced() && seats.Used("seat")==aboard.Count+(PlayerAboard?1:0) &&
                FreeSeats+aboard.Count+(SeatGiven || NoShow?0:1)==7;
        }
        readonly SortedSet<int> waiting=new SortedSet<int>(Enumerable.Range(1,6));
        readonly List<int> aboard=new List<int>();
        public int Minute { get; private set; }
        public int ReturnMinute { get; private set; }
        public bool Driver { get; private set; }
        public bool SeatGiven { get; private set; }
        public bool Collected { get; private set; }
        public bool Departed { get { return Minute>=20; } }
        internal bool NoShow { get; private set; }
        public bool PlayerAboard { get { return Departed && !SeatGiven && !NoShow; } }
        public bool Support { get { return Minute==30 && !Missing.Any(); } }
        public IEnumerable<int> Waiting { get { return waiting.ToArray(); } }
        public IEnumerable<int> Aboard { get { return aboard.AsReadOnly(); } }
        public IEnumerable<int> Missing
        {
            get
            {
                if(!Departed) return Enumerable.Empty<int>();
                return Enumerable.Range(1,7).Where(i=>!aboard.Contains(i) && !(i==1 && Collected)).ToArray();
            }
        }
        public bool Recall()
        {
            if(Departed || Minute<2 || !waiting.Add(1)) return false;
            ReturnMinute=0;
            return true;
        }
        public bool UseSeat()
        {
            if(Departed || SeatGiven || waiting.Count<=6) return false;
            if(!seats.Finish("staff","player",Minute,false)) return false;
            SeatGiven=true;
            return true;
        }
        // Consent is an external fact. The player UI cannot choose the driver's answer.
        public bool Ask(bool consent)
        {
            if(!consent || Driver || Minute>=30 || (Departed && !Missing.Contains(1))) return false;
            Driver=true;
            return true;
        }
        public bool Book(int ticket,int at)
        {
            if(!Driver || ReturnMinute!=0 || at<=Math.Max(20,Minute) || at>30 || Minute<2 ||
                ticket!=1 || (Departed ? !Missing.Contains(ticket) : waiting.Contains(ticket))) return false;
            ReturnMinute=at;
            return true;
        }
        public void Advance(int minutes) { Advance(minutes,true); }
        internal void Advance(int minutes,bool presentAtDeparture)
        {
            if(minutes<0 || minutes>30-Minute) throw new ArgumentOutOfRangeException("minutes");
            for(int n=0;n<minutes;n++)
            {
                Minute++;
                if(firstLeaves && Minute==2) waiting.Remove(1);
                if(Minute==5) waiting.Add(7);
                if(Minute==20)
                {
                    NoShow=!SeatGiven && !presentAtDeparture;
                    if(!SeatGiven && !seats.Finish("staff","player",Minute,presentAtDeparture))
                        throw new InvalidOperationException("missing reserved seat");
                    foreach(int ticket in waiting.Take(FreeSeats))
                    {
                        seats.Spend("seat","ticket-"+ticket,Minute);
                        aboard.Add(ticket);
                    }
                    if(!SeatsBalanced()) throw new InvalidOperationException("seat imbalance");
                    waiting.ExceptWith(aboard);
                }
                if(Minute==ReturnMinute && Missing.Contains(1)) Collected=true;
            }
        }
        public string Report
        {
            get
            {
                return String.Format("t={0} waiting=[{1}] aboard=[{2}] missing=[{3}] driver={4} return={5} seat={6} collected={7} support={8}",
                    Minute,String.Join(",",Waiting),String.Join(",",Aboard),String.Join(",",Missing),
                    Driver,ReturnMinute,SeatGiven,Collected,Support);
            }
        }
    }
}
