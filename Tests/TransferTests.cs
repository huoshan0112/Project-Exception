using System;
using System.Linq;
using ProjectException;

static class TransferTests
{
    static Transfer Start()
    {
        var t=new Transfer();
        t.Advance(5);
        return t;
    }
    public static void Run(Action<string,bool> check)
    {
        var a=new Transfer();
        check("start roster",a.Waiting.Count()==6 && a.Waiting.Contains(1));
        a.Advance(2);
        check("exit",a.Waiting.Count()==5 && !a.Waiting.Contains(1));
        a.Advance(3);
        check("net zero",a.Waiting.Count()==6 && a.Waiting.Contains(7) && !a.Waiting.Contains(1));
        check("seat reserved",!a.UseSeat() && !a.SeatGiven);
        check("cannot promise without agreement",!a.Book(1,25) && a.ReturnMinute==0);
        check("declined",!a.Ask(false) && !a.Book(1,25));
        check("driver accepts",a.Ask(true) && !a.Ask(true));
        check("invalid booking",!a.Book(7,25) && !a.Book(1,20) && !a.Book(1,31) && !a.Book(2,25));
        check("valid booking",a.Book(1,25) && !a.Book(1,26));
        a.Advance(15);
        check("first departure",a.Aboard.Count()==6 && a.Missing.Single()==1 && !a.Collected);
        a.Advance(4);
        check("pickup not early",!a.Collected && !a.Book(1,29));
        a.Advance(1);
        check("pickup on time",a.Collected && !a.Missing.Any() && a.Aboard.Count()==6);
        var b=Start();
        check("recall",b.Recall() && !b.Recall() && b.Waiting.Count()==7);
        check("give seat",b.UseSeat() && !b.UseSeat());
        b.Advance(15);
        check("walking route",b.Aboard.Count()==7 && !b.PlayerAboard && !b.Missing.Any());
        var c=Start();
        c.Advance(15);
        check("offscreen departure",c.Missing.Single()==1 && c.PlayerAboard && !c.Recall());
        check("late arrangement",c.Ask(true) && c.Book(1,27));
        c.Advance(10);
        check("late pickup",c.Collected && c.Support);
        var d=Start(); d.Advance(25);
        check("timeout",!d.Support && !d.Book(1,31) && !d.Ask(true) && d.Missing.Single()==1);
        var e=Start(); e.Recall(); e.Advance(15);
        check("actual unboarded passenger",e.Missing.Single()==7 && !e.Aboard.Contains(7));
        var f=Start(); f.Ask(true); f.Book(1,25); f.Recall(); f.Advance(25);
        check("invalidated rescue",!f.Collected && !f.Support && f.ReturnMinute==0);
        int count=0;
        foreach(int when in Enumerable.Range(0,31))
        foreach(int mask in Enumerable.Range(0,16))
        {
            var x=new Transfer(); var y=new Transfer();
            foreach(var t in new[]{x,y})
            {
                t.Advance(when);
                if((mask&1)!=0) t.Ask(true);
                if((mask&2)!=0) t.Book(1,26);
                if((mask&4)!=0) t.Recall();
                if((mask&8)!=0) t.UseSeat();
            }
            x.Advance(30-when);
            while(y.Minute<30) y.Advance(1);
            if(x.Report!=y.Report || x.Aboard.Count()+(x.PlayerAboard?1:0)>7 ||
                x.Aboard.Concat(x.Missing).Concat(x.Collected?new[]{1}:new int[0]).Distinct().Count()!=7 ||
                x.Missing.Any(id=>x.Aboard.Contains(id))) throw new Exception("accounting "+when+" "+mask);
            count++;
        }
        check("496 schedules balance",count==496);
    }
}
