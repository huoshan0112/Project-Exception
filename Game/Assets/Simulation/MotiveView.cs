using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    // Observable actions only. There is deliberately no reference to Citizen,
    // plans, private intent, or the developer log in this estimator.
    internal enum Sign { NoStrings, OpenOffer, CalledIn, Reversal, Barter, Paid, Missed,
        NoPay, Conflict, Receipt, Blocked }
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
            "来帮忙并约定换班","兑现旧约","约好却没到","到场且没要报酬","两张优先凭据撞期","展示过去的回执","因外部阻断未能到场"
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
            new[]{-4,-2,12,4},new[]{1,4,3,0},new[]{1,1,0,1}
        };
        sealed class Note
        {
            internal Incident Fact;
            internal int Strength;
        }
        readonly List<Note> notes=new List<Note>();
        readonly int[] bias;
        readonly bool revise;
        internal readonly string Owner;
        internal readonly int Round;
        internal MotiveView(string owner,int round,bool update,int[] prior)
        {
            Owner=owner; Round=round; revise=update; bias=prior.ToArray();
        }
        internal MotiveView Next(bool keep)
        {
            var result=new MotiveView(Owner,Round+1,revise,bias);
            if(keep) result.notes.AddRange(notes.Where(x=>x.Fact.Round==Round));
            return result;
        }
        internal IEnumerable<Incident> Witnessed
        {
            get { return notes.Where(n=>n.Fact.Source==Owner && n.Fact.Round==Round).Select(n=>n.Fact); }
        }
        internal bool Knows(Incident f) { return notes.Any(x=>x.Fact.Key==f.Key); }
        internal bool Add(Incident f,int credibility)
        {
            if(f.Subject==Owner || f.Round!=Round || f.Source==f.Subject || Knows(f)) return false;
            if(f.Source!=Owner && credibility<30) return false;
            notes.Add(new Note { Fact=f, Strength=f.Source==Owner ? 100 : Math.Min(65,credibility*3/4) });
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
            int count=0;
            foreach(var n in notes.Where(x=>x.Fact.Subject==subject))
            {
                Incident f=n.Fact;
                if(f.Round==Round && f.Day>day) continue;
                int age=!revise ? 100 : f.Round<Round ? 42 : Math.Max(50,100-9*(day-f.Day));
                for(int i=0;i<4;i++) scores[i]+=weights[(int)f.Sign][i]*n.Strength*age/100;
                count++;
                if(!revise) break;
            }
            if(count==0) return new Guess();
            var order=Enumerable.Range(0,4).OrderByDescending(i=>scores[i]).ToArray();
            int margin=scores[order[0]]-scores[order[1]];
            return new Guess { Lead=margin<120 ? Reading.Undecided : (Reading)(order[0]+1),
                Other=(Reading)(order[margin<120 ? 0 : 1]+1), Margin=margin,Count=count };
        }
    }
}
