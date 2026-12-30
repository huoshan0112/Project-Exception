using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    // Observable actions only. There is deliberately no reference to Citizen,
    // plans, private intent, or the developer log in this estimator.
    internal enum Sign { NoStrings, OpenOffer, CalledIn, Reversal, Barter, Paid, Missed,
        NoPay, Conflict, Receipt, Blocked, Reassigned, SelfDuty, Verified, Inflated }
    internal enum Reading { Undecided, Care, Trade, Leverage, Deadline }
    internal sealed class Incident
    {
        internal readonly string Source, Subject;
        internal readonly Sign Sign;
        internal readonly int Round, Day;
        internal Incident(string source,string subject,Sign sign,int round,int day)
        {
            Source=source; Subject=subject; Sign=sign; Round=round; Day=day;
        }
        internal string Key { get { return Round+"/"+Day+"/"+Subject+"/"+Source+"/"+Sign; } }
        internal string Text { get { return descriptions[(int)Sign]; } }
        static readonly string[] descriptions={
            "垫了班并说不会索偿","先帮忙，说明可能请人回帮","提起旧人情请人回帮","说过不索偿又来讨人情",
            "来帮忙并约定换班","兑现旧约","约好却没到","到场且没要报酬","两张优先凭据撞期","展示过去的回执","因外部阻断未能到场",
            "核过签到，缺席那班实际去帮了第三人","核过签到，缺席那班实际在办自己的事","核实了真实期限","查出虚报期限"
        };
    }
    internal sealed class MotiveView
    {
        static readonly string[] names={"暂时看不清","真心帮忙","互换所需","想让人欠情","先保自己的事"};
        // Relative support, not calibrated probabilities. Multiple explanations
        // can fit one act. Keeping a promise is consistent with fair exchange.
        static readonly int[][] weights={
            new[]{8,1,3,0},new[]{3,8,1,0},new[]{0,7,3,1},new[]{-5,1,15,1},
            new[]{0,7,1,2},new[]{4,7,-2,0},new[]{-3,-1,5,8},new[]{9,1,2,0},
            new[]{-4,-2,12,4},new[]{1,4,3,0},new[]{1,1,0,1},new[]{5,4,-5,-6},new[]{-2,0,-2,9},
            new[]{4,5,-3,1},new[]{-4,-2,9,5}
        };
        internal sealed class Note
        {
            internal Incident Fact;
            internal int Strength, Heard;
        }
        readonly List<Note> notes=new List<Note>();
        readonly int[] bias;
        [SinceR47] readonly CivicWeek.Association echo;
        readonly bool revise;
        internal readonly string Owner;
        internal readonly int Round;
        internal MotiveView(string owner,int round,bool update,int[] prior,CivicWeek.Association memory=null)
        {
            Owner=owner; Round=round; revise=update; bias=prior.ToArray(); echo=memory;
        }
        internal IEnumerable<Note> Prior() { return notes.Where(n=>n.Fact.Round<Round); }
        internal Note[] At(int round) { return notes.Where(n=>n.Fact.Round==round).ToArray(); }
        internal Note[] Current() { return At(Round); }
        internal void Restore(IEnumerable<Note> past)
        {
            var current=Current();
            notes.Clear();
            notes.AddRange(past.Where(n=>n.Fact.Round<Round));
            notes.AddRange(current);
        }
        internal MotiveView Next(bool keep)
        {
            var result=new MotiveView(Owner,Round+1,revise,bias,echo);
            if(keep) result.notes.AddRange(notes.Where(x=>x.Fact.Round==Round));
            return result;
        }
        internal IEnumerable<Incident> Witnessed
        {
            get { return notes.Where(n=>n.Fact.Source==Owner && n.Fact.Round==Round).Select(n=>n.Fact); }
        }
        internal IEnumerable<Incident> ToCheck()
        {
            return notes.Select(n=>n.Fact).Where(f=>f.Round==Round && f.Sign==Sign.Missed &&
                !notes.Any(n=>n.Fact.Round==Round && n.Fact.Subject==f.Subject && n.Fact.Day==f.Day &&
                    (n.Fact.Sign==Sign.SelfDuty || n.Fact.Sign==Sign.Reassigned)));
        }
        internal bool Knows(Incident f) { return notes.Any(x=>x.Fact.Key==f.Key); }
        internal bool Add(Incident f,int credibility,int heard)
        {
            if((f.Sign==Sign.SelfDuty || f.Sign==Sign.Reassigned) && f.Source!=Owner) return false;
            if(heard<f.Day || f.Subject==Owner || f.Round!=Round || f.Source==f.Subject || Knows(f)) return false;
            if(f.Source!=Owner && credibility<30) return false;
            notes.Add(new Note { Fact=f, Heard=heard, Strength=f.Source==Owner ? 100 : Math.Min(65,credibility*3/4) });
            return true;
        }
        internal sealed class Guess
        {
            internal Reading Lead, Other;
            internal int Margin, Count;
            internal string Label { get { return names[(int)Lead]; } }
            internal string Second { get { return names[(int)Other]; } }
        }
        internal Guess Read(string subject,int day)
        {
            var scores=bias.Select(x=>100*x).ToArray();
            int count=0, salience=0;
            foreach(var n in notes.Where(x=>x.Fact.Subject==subject))
            {
                Incident f=n.Fact;
                if(f.Round==Round && n.Heard>day) continue;
                if(revise && f.Sign==Sign.Missed && notes.Any(other=>other.Fact.Subject==subject &&
                    other.Fact.Round==f.Round && (f.Round<Round || other.Heard<=day) && other.Fact.Day==f.Day &&
                    (other.Fact.Sign==Sign.Reassigned || other.Fact.Sign==Sign.SelfDuty))) continue;
                int age=!revise ? 100 : f.Round<Round ? Math.Max(4,42/(Round-f.Round)) : Math.Max(50,100-9*(day-f.Day));
                for(int i=0;i<4;i++) scores[i]+=weights[(int)f.Sign][i]*n.Strength*age/100;
                if(echo!=null && f.Sign==echo.Cue && f.Source==Owner)
                    salience=Math.Max(salience,age);
                count++;
                if(!revise) break;
            }
            if(count==0) return new Guess();
            if(salience>0)
                for(int i=0;i<4;i++) scores[i]+=echo.Shift[i]*salience;
            var order=Enumerable.Range(0,4).OrderByDescending(i=>scores[i]).ToArray();
            int margin=scores[order[0]]-scores[order[1]];
            return new Guess { Lead=margin<120 ? Reading.Undecided : (Reading)(order[0]+1),
                Other=(Reading)(order[margin<120 ? 0 : 1]+1), Margin=margin,Count=count };
        }
    }
}
