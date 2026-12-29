using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public enum Place { Bus, Clinic, Archive, Tower }
    public enum Ending { Open, Player, Lost, Together }

    [Flags]
    internal enum Facts
    {
        Bus=1, Clinic=2, Archive=4, Tower=8, Sites=15,
        Pass=16, Lit=32, Safe=64, Message=128, Report=256, Checked=512, Watched=1024
    }

    internal enum Act { Travel, Search, Mislead, Warn, Restore, Rescue, Check, Publish, Probe }

    internal sealed class Move
    {
        public readonly Act Action;
        public readonly Place Site;
        public readonly Facts Needs, Gives;
        public Move(Act action, Place site, Facts needs, Facts gives)
        {
            Action=action; Site=site; Needs=needs; Gives=gives;
        }
        public static Facts At(Place p) { return (Facts)(1<<(int)p); }
        public override string ToString() { return Action==Act.Publish || Action==Act.Probe || Action==Act.Warn || Action==Act.Mislead
            ? Action.ToString() : Action+"@"+Site; }
    }

    internal sealed class Goal
    {
        public readonly string Name;
        public readonly Facts Desired;
        public readonly int Weight;
        public Goal(string name,Facts desired,int weight)
        { Name=name; Desired=desired; Weight=weight; }
    }

    // Unit-cost forward search. Only facts and operators supplied by this mind are visible.
    internal static class Intent
    {
        public static Move Choose(Facts start, List<Move> moves, List<Goal> goals, out string why)
        {
            var nodes=new Queue<Facts>();
            var paths=new Dictionary<Facts,List<Move>>();
            nodes.Enqueue(start);
            paths[start]=new List<Move>();
            int best=0;
            Move chosen=null;
            why="idle";
            while(nodes.Count>0)
            {
                var state=nodes.Dequeue();
                var path=paths[state];
                if (path.Count>0)
                {
                    foreach(var goal in goals)
                    {
                        if ((start & goal.Desired)==goal.Desired || (state & goal.Desired)!=goal.Desired) continue;
                        int value=goal.Weight-3*path.Count;
                        if(value<=best) continue;
                        best=value;
                        chosen=path[0];
                        why=goal.Name+" "+value+" "+String.Join(" -> ",path.Select(m=>m.ToString()));
                    }
                }
                if (path.Count>=5) continue;
                foreach(var move in moves)
                {
                    if ((state & move.Needs)!=move.Needs) continue;
                    var next=(move.Action==Act.Travel ? state & ~Facts.Sites : state) | move.Gives;
                    if(paths.ContainsKey(next)) continue;
                    paths[next]=new List<Move>(path){move};
                    nodes.Enqueue(next);
                }
            }
            return chosen;
        }
    }

    internal sealed class Mind
    {
        internal readonly string Id;
        internal Place Belief=Place.Archive;
        internal bool HasPass, KnowsGone, ObservedSwap, KnowsLie, Warned;
        internal Facts Done;
        internal Mind(string id) { Id=id; }

        internal Move Plan(Place here, bool lit, bool safe, bool alarm, bool contract,
            bool allied, bool trusted, bool caughtBefore, out string why)
        {
            Facts known=Move.At(here)|Done;
            if(lit) known|=Facts.Lit;
            if(safe) known|=Facts.Safe;
            if(HasPass) known|=Facts.Pass;
            var ops=new List<Move>();
            var goals=new List<Goal>();
            foreach(Place p in Enum.GetValues(typeof(Place)))
                ops.Add(new Move(Act.Travel,p,0,Move.At(p)));
            if(Id=="gu")
            {
                if(!HasPass && !KnowsGone)
                    ops.Add(new Move(Act.Search,Belief,Move.At(Belief),Facts.Pass));
                goals.Add(new Goal("登塔",Facts.Pass|Facts.Tower,85));
                if(!allied && !HasPass && !KnowsGone && Belief==Place.Archive && trusted)
                {
                    ops.Add(new Move(Act.Mislead,here,0,Facts.Message));
                    goals.Add(new Goal("诱导竞争者",Facts.Message,caughtBefore?35:90));
                }
                if(ObservedSwap && !allied)
                {
                    ops.Add(new Move(Act.Probe,here,0,Facts.Watched));
                    goals.Add(new Goal("调查换位",Facts.Watched,98));
                }
                if(HasPass)
                {
                    ops.Add(new Move(Act.Restore,Place.Clinic,Facts.Clinic,Facts.Lit));
                    goals.Add(new Goal(allied?"兑现同行承诺":"恢复塔门电力",Facts.Lit,94));
                }
            }
            if(Id=="lin")
            {
                ops.Add(new Move(Act.Rescue,Place.Clinic,Facts.Clinic,Facts.Safe));
                ops.Add(new Move(Act.Restore,Place.Tower,Facts.Tower,Facts.Lit));
                goals.Add(new Goal("救治",Facts.Safe,alarm?120:35));
                if(contract) goals.Add(new Goal("履约供电",Facts.Lit,85));
            }
            if(Id=="xu")
            {
                ops.Add(new Move(Act.Check,Belief,Move.At(Belief),Facts.Checked));
                ops.Add(new Move(Act.Publish,here,Facts.Checked,Facts.Report));
                goals.Add(new Goal("核查并公示",Facts.Report,75));
                if(KnowsLie && !Warned)
                {
                    ops.Add(new Move(Act.Warn,here,0,Facts.Watched));
                    goals.Add(new Goal("纠正传闻",Facts.Watched,105));
                }
            }
            return Intent.Choose(known,ops,goals,out why);
        }
    }
}
