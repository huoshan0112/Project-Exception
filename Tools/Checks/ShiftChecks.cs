using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        public sealed partial class Campaign
        {
            internal static void ShiftChecks(Action<string,bool> check)
            {
                var s=Intrigue().Begin();
                while(s.Day<7) s.NextDay();
                s=s.Return().Begin();
                for(int day=1;day<=7;day++)
                {
                    s.NextDay();
                    check("R2 ledger D"+day,s.Consistent());
                    if(day!=2 && day!=3) continue;
                    var r=s.ledger.Single(x=>x.Date==day && x.Worker.Id=="luo");
                    var b=r.Second;
                    check("actual day and split "+day,r.Units==1 && b.Slot==day &&
                        r.First.Sender.Id=="shen" && b.Sender.Id=="lu" && !b.CanInvestigate(day));
                    var duplicate=new ErrandBoard().Appointment(r.First.Sender.Id,r.First.Need.ToString(),"luo");
                    duplicate.State=ErrandState.Done; duplicate.Worker="luo";
                    int count=s.ledger.Count;
                    bool rejected=false;
                    try { s.Settle(r.First,duplicate); } catch(InvalidOperationException) { rejected=true; }
                    check("duplicate delivery has no effect "+day,rejected && s.ledger.Count==count && s.Consistent());
                    var fake=new Letter {Sender=r.First.Sender,To=r.Worker,Closed=true,Slot=day,Future=r.First.Future};
                    rejected=false;
                    try { s.Settle(fake,duplicate); } catch(InvalidOperationException) { rejected=true; }
                    check("second full shift refused "+day,rejected && !fake.Served && s.Consistent());
                }
                check("two different receipts survive daily cleanup",s.ledger.Count(x=>x.Worker.Id=="luo" && x.Second!=null)>=2);
                check("no carryover of old receipts",s.Return().ledger.Count==0);
            }
        }
    }
}
