using System;
using System.Collections.Generic;

namespace ProjectException
{
    // The same input contract applies to a player and an NPC. One instance per life.
    public enum TurningPoint { Ordinary, Promise, Abandonment, Sacrifice, Trust, Truth, Loss }
    public enum AwakeningChoice { Accept, Decline, Resolve }
    public enum AwakeningForm { Dormant, Open, Grasping }

    public sealed class Awakening
    {
        readonly HashSet<string> considered=new HashSet<string>(StringComparer.Ordinal);
        readonly HashSet<TurningPoint> themes=new HashSet<TurningPoint>();
        readonly bool candidate;
        bool ended;
        public bool Resolved { get; private set; }
        public bool Declined { get; private set; }
        public bool Awakened { get; private set; }
        public AwakeningForm Form { get; private set; }
        public int Threshold { get; private set; }
        public int LastScore { get; private set; }
        public bool Active { get { return Awakened && !ended && !Resolved; } }

        public Awakening(bool hasException,bool remembered,bool prior,bool resolved=false)
        {
            candidate=hasException;
            Resolved=resolved;
            Threshold=remembered ? 79 : prior ? 84 : 88;
        }

        // A single incident can affect several people independently. Neither a
        // second notification nor a stronger retelling of the same fact counts.
        public Awakening NextLife()
        {
            return new Awakening(candidate,Awakened,Threshold<88 || Awakened,Resolved);
        }

        internal bool Reframe(bool defensive)
        {
            if(!Active) return false;
            var form=defensive ? AwakeningForm.Grasping : AwakeningForm.Open;
            if(form==Form) return false;
            Form=form;
            return true;
        }
        internal bool Consistent(bool hasException)
        {
            return candidate==hasException && (!Awakened || candidate && !Declined) &&
                (!Resolved || Awakened || Threshold<88) &&
                (Form!=AwakeningForm.Dormant)==(Awakened && !Resolved);
        }
        internal void Close() { ended=true; }

        public bool Face(string incident,TurningPoint theme,int affinity,int bond,int stake,
            bool chose,bool defensive,AwakeningChoice choice)
        {
            LastScore=0;
            if(ended || Resolved || Declined || !candidate || String.IsNullOrWhiteSpace(incident) ||
                theme==TurningPoint.Ordinary) return false;
            if(!Enum.IsDefined(typeof(TurningPoint),theme) || !Enum.IsDefined(typeof(AwakeningChoice),choice) ||
                (choice==AwakeningChoice.Resolve && !Active) || !considered.Add(incident)) return false;
            if(!chose || affinity<30 || stake<14) return false;
            themes.Add(theme);
            LastScore=Math.Min(40,affinity)+Math.Min(30,Math.Max(0,bond))+
                Math.Min(30,stake)+Math.Min(8,(themes.Count-1)*4);
            if(LastScore<Threshold) return false;
            if(choice==AwakeningChoice.Resolve)
            {
                Resolved=true; Form=AwakeningForm.Dormant;
                return true;
            }
            if(Awakened) return false;
            if(choice==AwakeningChoice.Decline) { Declined=true; return true; }
            Awakened=true;
            Form=defensive ? AwakeningForm.Grasping : AwakeningForm.Open;
            return true;
        }

        // The final experienced event is evaluated before closing the life.
        public bool LastMoment(string incident,TurningPoint theme,int affinity,int bond,int stake,
            bool chose,bool defensive,AwakeningChoice choice)
        {
            bool changed=Face(incident,theme,affinity,bond,stake,chose,defensive,choice);
            Close();
            return changed;
        }
    }
}
