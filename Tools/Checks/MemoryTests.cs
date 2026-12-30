using System;
using System.Linq;
using ProjectException;

static class MemoryTests
{
    public static void Run(Action<string,bool> check)
    {
        var a = new PersonalKnowledge("a");
        var b = new PersonalKnowledge("b");
        var c = new PersonalKnowledge("c");
        var sight = a.Observe("gate",true,1,6);
        check("only witness knows",a.Read("gate",1)==Belief.Yes && b.Read("gate",1)==Belief.Unknown);
        var word=b.Receive(sight,2,80);
        c.Receive(word,3,65);
        c.Receive(sight,3,40);
        check("two paths one original witness",c.Now.Count()==2 && c.Read("gate",3)==Belief.Likely);
        check("hearsay limited by weakest link",c.Now.First().Strength==65 &&
            c.Now.First().Origin=="a" && c.Now.First().From=="b");
        var denial=new PersonalKnowledge("d").Observe("gate",false,2,7);
        c.Receive(denial,3,65);
        check("equal reports require verification",c.Read("gate",3)==Belief.Contested);
        c.Observe("gate",false,4,8);
        check("own sight over reports",c.Read("gate",4)==Belief.No && c.Now.Count()==4);
        check("expired evidence cannot support action",c.Read("gate",8)==Belief.Unknown);
        a.Observe("gate",false,4,5);
        check("old observations do not revive",a.Read("gate",5)==Belief.Unknown);
        var kept=c.Next(true);
        check("anchor stores contradictions only as history",kept.Past.Count()==4 &&
            kept.Read("gate",3)==Belief.Unknown && !c.Next(false).Past.Any());
        check("only previous round",!kept.Next(true).Past.Any());
        bool rejected=false;
        try { kept.Receive(sight,1,99); } catch(ArgumentException) { rejected=true; }
        check("cannot relay prior round as fresh proof",rejected && !kept.Now.Any());
        check("no clairvoyance on rewind",c.Read("gate",2)==Belief.Unknown);
        var fresh=new PersonalKnowledge("e");
        fresh.Receive(b.Receive(a.Now.Last(),4,45),4,90);
        check("a stale relay retains its original expiry",fresh.Read("gate",5)==Belief.Unknown);
    }
}
