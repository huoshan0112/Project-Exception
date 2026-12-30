using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        // A voluntary shift at the unstaffed drop box. It can only supply a
        // preparatory unit, never a signature, a vote or a private authorization.
        void SecondThoughts()
        {
            foreach(var a in cast)
            {
                if(jobs[a].Host!=a || jobs[a].Owed || !feelings) continue;
                var b=cast.Where(x=>x!=a && x.Left>0 && !Avoid(a,x) && !Link(a,x).Helped &&
                    Link(a,x).LastFailure>0 && Link(a,x).LastFailure<Day &&
                    !debts.Any(d=>d.Worker==a && d.Due==Day))
                    .OrderByDescending(x=>Link(a,x).Guilt+Link(a,x).Gratitude).FirstOrDefault();
                if(b==null) continue;
                var t=Link(a,b);
                int shame=mirror ? Math.Max(0,-t.Reputation) : 0;
                int cost=Math.Max(0,Forecast(a,null)-Forecast(a,new Shift{ Worker=a,Host=b }));
                int will=t.Guilt+t.Gratitude+t.Respect-cost*10;
                if(Changed(a) && lives[a].Repair) will+=24;
                bool privateHelp=shame+t.Fear>a.Temper.Candor && Changed(a);
                // Reframing someone else's story is tempting for a natural editor.
                // An explicit refusal takes precedence over making ourselves feel better.
                if(Has(a,Reflex.Edit) && Changed(a)) privateHelp=false;
                bool rehearsal=adapt && CanUse(a) && Changed(a) && a.Temper.Ability==Talent.Rehearse && rehearsed.Add(a);
                if(rehearsal)
                {
                    int alone=Forecast(a,null);
                    Realized(a,Reflex.Control,"排演","算出让班成本");
                    Log("换位排演",a.Name+"把自己的出场从安排里拿掉，再试只留下材料。自己原可做到 "+
                        alone+"，让出今天预计 "+(alone-cost)+"。"+b.Name+"可以自行决定何时取用",a);
                    // Route choice matters. With preparation, two pieces are sorted
                    // off-site by the worker; no knowledge of the receiver's plans.
                    if(Capacity(b)>=2) will+=Guarded(a) ? 6 : 14;
                }
                Log("两难",a.Name+"想补偿"+b.Name+"。补偿 "+will+" / 原计划 "+jobs[a].Score+
                    "，估计对方对自己 "+(mirror ? t.Reputation.ToString() : "未知"),a);
                if(will<=jobs[a].Score) continue;
                if(!privateHelp)
                {
                    Log("坦白",a.Name+"向"+b.Name+"承认自己把答应的班次让给了别的安排，提出无偿补班",a,b);
                    if(natural) Scene(a,b,TurningPoint.Truth,30,true,false,"冒着被拒绝的风险坦白失约，主动放弃回报");
                    bool permission=Trust(b,a)+b.Temper.Solidarity/2-Guard(b)-(cycles ? Link(b,a).Hurt/2 : 0)>=40;
                    if(natural) Scene(b,a,permission ? TurningPoint.Trust : TurningPoint.Truth,
                        permission ? 26 : 25,true,!permission,permission ?
                        "知道对方曾经失约，仍愿意重新托付" : "即使需要帮忙，也拒绝用一班补偿换取和解");
                    if(!permission)
                    {
                        t.Refused++; t.Helped=true;
                        Log("谢绝",b.Name+"不愿再把工作交给"+a.Name+"。对方保留自己的安排",a,b);
                        continue;
                    }
                    Log("同意",b.Name+"接受"+a.Name+"这次补班，没有承诺原谅",a,b);
                }
                jobs[a]=new Shift { Worker=a,Host=b,Score=will,Amends=true,Quiet=privateHelp,Sorted=rehearsal,
                    Why=privateHelp ? "留给对方自行领取，不留名字" : "不索报酬，主动补偿" };
            }
        }
        // Publish a truthful example for a particular audience. A private
        // history is never copied into the audience's mind.
        void Frame(Citizen a,Citizen b)
        {
            if(!inner || !mirror || !stage || a.Temper.Candor>=70) return;
            var t=Link(a,b);
            if(t.Presented || (t.Expected!=Reading.Leverage && t.Reputation>=0) || (Changed(a) && Has(a,Reflex.Edit))) return;
            var success=a.Mind.Now.FirstOrDefault(e=>e.Topic.StartsWith("receipt/") && e.Value && e.Observed<Day);
            var failure=a.Mind.Now.FirstOrDefault(e=>e.Topic.StartsWith("receipt/") && !e.Value && e.Observed<Day);
            if(success==null || failure==null) return;
            t.Presented=true;
            Log("造势",a.Name+"担心"+b.Name+"觉得自己靠不住，挑出第 "+success.Observed+
                " 天的回执，藏起第 "+failure.Observed+" 天的失约",a);
            b.Mind.Observe("sample/"+a.Id,true,Day,8);
            Log("展示",a.Name+"向"+b.Name+"出示第 "+success.Observed+" 天的履约凭据",a,b);
            Notice(b,a,Sign.Receipt);
            // A memory of personally being let down can make the same display backfire.
            if(Recall(b,"exploited/"+a.Id,true)>0)
            {
                Link(b,a).Fear+=6;
                Log("反感",b.Name+"还记得自己那次落空，怀疑"+a.Name+"在刻意挑选证据",b);
            }
        }
        bool CanSync(Citizen host,Shift[] team)
        {
            if(!inner || !adapt) return true;
            foreach(var j in team.Where(x=>x.Worker.Temper.Ability==Talent.Ensemble && (natural || Changed(x.Worker))))
            {
                var leader=j.Worker;
                bool ready=team.All(x=>x.Worker==leader ||
                    (Trust(x.Worker,leader)>=(Guarded(leader) ? 65 : 50) && Link(x.Worker,leader).Hurt<20 && !x.Amends));
                Log("合奏边界",leader.Name+(ready ? "等到伙伴确认后才起拍" :
                    "不再把别人到场当作愿意合拍，保留分班"),leader);
                if(!ready) return false;
            }
            return true;
        }
    }
}
