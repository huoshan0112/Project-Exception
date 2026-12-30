using System;
using System.Linq;

namespace ProjectException
{
    // Pure checks build only. Isolate rare disclosures without putting scripted
    // evidence in the seven-day simulation or shipping test hooks in Unity.
    public sealed partial class CivicWeek
    {
        internal static void EvidenceChecks(Action<string,bool> check)
        {
            var w=Social(); w.Day=3;
            var source=w.Find("lu");
            var witness=w.Find("luo");
            var observer=w.Find("xu");
            var bid=new Shift { Host=source, Worker=observer, Return=true, Due=4 };
            w.debts.Add(new Shift { Worker=source,Host=witness,Due=4,Owed=true });
            check("private receipt inaccessible without consent",!w.CompareReceipts(bid) && w.Trust("xu","lu")==55);
            w.circles.Add(new System.Collections.Generic.List<Citizen>{observer,witness});
            bid.Due=5;
            check("different days do not conflict",!w.CompareReceipts(bid));
            bid.Due=4;
            check("ally shows competing receipt",w.CompareReceipts(bid) && w.Trust("xu","lu")==20 &&
                w.Trust("shen","lu")==55);
            var r=Social(); r.Day=4;
            source=r.Find("lu"); observer=r.Find("xu"); witness=r.Find(observer.Habit.Partner);
            source.Mind.Observe("receipt/ji",true,2,8);
            source.Mind.Observe("receipt/"+witness.Id,false,3,8);
            witness.Mind.Observe("reliability/"+source.Id,false,3,8);
            int trust=observer.Mind.TrustFor(source.Id,4);
            check("witness warning is evidence not personal harm",r.References(source,observer)<0 &&
                observer.Mind.Now.Any(x=>x.Parent!=null && x.Origin==witness.Id) &&
                observer.Mind.TrustFor(source.Id,4)==trust);
            check("same selective proof has no second bonus",r.References(source,observer)==0);
        }
    }
}
