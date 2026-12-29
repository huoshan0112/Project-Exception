using System;

namespace ProjectException
{
    public enum Power { None, Reach, Reject, Swap, Delay }
    public enum Field { Position, Health }
    public enum Kind { Contact, Census, Death }
    public enum Phase { Waiting, Locked, Cancelled, Done, Hit, Miss }

    public sealed class Entity
    {
        public readonly string Id;
        public readonly Power Ability;
        public readonly bool Item;
        public int Position { get; internal set; }
        public int Health { get; internal set; }
        public int Fuel { get; internal set; }
        public string Faction { get; internal set; }
        public bool Remembers { get; internal set; }
        public bool Shielded { get; internal set; }
        public bool Alive { get { return Health > 0; } }
        public Entity(string id, Power power, int position, int fuel = 0, bool item = false)
        {
            if (String.IsNullOrWhiteSpace(id) || fuel < -1 || !Enum.IsDefined(typeof(Power),power)
                || (item && power != Power.None)) throw new ArgumentException("Invalid entity");
            Id=id; Ability=power; Position=position; Fuel=fuel; Item=item;
            Health=item ? 1 : 2;
        }

        internal Entity Copy() { return (Entity)MemberwiseClone(); }
    }

    public sealed class Ticket
    {
        public readonly int Id, Round;
        public readonly Kind Kind;
        public readonly string Source, Target, Carrier;
        public int Due { get; internal set; }
        public int Deadline { get; internal set; }
        public Phase State { get; internal set; }
        internal int LockAt, Grace;
        internal string Debtor;
        internal bool Pending { get { return State==Phase.Waiting || State==Phase.Locked; } }

        internal Ticket(int round, int id, Kind kind, int due, string source, string target, string carrier)
        {
            Round=round; Id=id; Kind=kind; Due=due; Deadline=due;
            Source=source; Target=target; Carrier=carrier;
        }
    }

    // Null is a wildcard. A concrete ID stays distinct even with many NPCs.
    internal sealed class Claim
    {
        internal readonly string Source, Target;
        internal readonly Method How;
        internal readonly bool Require;
        internal Claim(string source, string target, Method how, bool require)
        {
            Source=source; Target=target; How=how; Require=require;
        }

        internal bool Covers(Claim b)
        {
            return (Source==null || Source==b.Source) && (Target==null || Target==b.Target)
                && (How & b.How)==b.How;
        }
    }
}
