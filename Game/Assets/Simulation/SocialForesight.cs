using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        bool social, allowMercy;
        public static CivicWeek Social(bool allowCostlyHelp=true)
        {
            return new CivicWeek { personal=true, social=true, allowMercy=allowCostlyHelp };
        }

        // No reading other agents' scores, promises, or hidden investment motives.
        // These estimates count personal encounters, not global events.
        static int Recall(Citizen a,string key,bool yes)
        {
            return a.Mind.Past.Concat(a.Mind.Now).Count(e=>e.Parent==null && e.Topic==key && e.Value==yes);
        }
        int Prediction(Citizen a,Citizen b)
        {
            int favors=Recall(a,"answered/"+b.Id,true);
            int declines=Recall(a,"answered/"+b.Id,false);
            int scars=Recall(a,"exploited/"+b.Id,true);
            return Math.Max(-32,Math.Min(30,9*favors-6*declines-20*scars));
        }
        int Guard(Citizen a)
        {
            // Careful with everyone after being used. Earned repairs can reduce the effect.
            int wounds=Recall(a,"hurt",true), repairs=Recall(a,"repair",true);
            return Math.Max(0,Math.Min(20,12*wounds-6*repairs));
        }
        void Learn(Citizen a,Citizen b,bool honored)
        {
            if(!social) return;
            if(!honored)
            {
                a.Mind.Observe("hurt",true,Day,8);
                a.Mind.Observe("exploited/"+b.Id,true,Day,8);
                Log("戒心",a.Name+"今后要给口头回报多留 "+Guard(a)+" 分风险余量",a);
            }
            else if(Guard(a)>0 && Recall(a,"exploited/"+b.Id,true)>Recall(a,"repaired/"+b.Id,true))
            {
                a.Mind.Observe("repair",true,Day,8);
                a.Mind.Observe("repaired/"+b.Id,true,Day,8);
                Log("松动",b.Name+"这次真的来了。"+a.Name+"的风险余量降到 "+Guard(a),a);
            }
        }
        sealed class Option
        {
            internal Citizen Partner;
            internal int Earliest;
            internal bool Ready, Used;
        }
        readonly Dictionary<Citizen,Option> alternatives=new Dictionary<Citizen,Option>();
        void SoundOut()
        {
            foreach(var a in cast)
            {
                Investment p; aims.TryGetValue(a,out p);
                var b=cast.Where(x=>x!=a && (p==null || x!=p.Contact) && Trust(a,x)>=40)
                    .OrderByDescending(x=>Prediction(a,x)+(x.Goal.Specialty==a.Goal.Last ? 24 : 0)
                        +(x.Temper.Ability==Talent.Ensemble && a.Temper.Ability==Talent.Rehearse ? 32 : 0)
                        +Familiar(a,x)).FirstOrDefault();
                if(b==null) continue;
                int day=p==null ? 3 : Math.Min(7,p.Ask+1);
                // The contact makes the decision privately. Neither party reserves a shift.
                bool yes=Trust(b,a)+b.Temper.Solidarity/2-Guard(b)>=65 && Pressure(b)<3;
                alternatives[a]=new Option { Partner=b, Earliest=day, Ready=yes };
                Log("探路",a.Name+"另外问过"+b.Name+"能否在第 "+day+" 天以后帮忙。"+
                    (yes ? "愿意再谈，尚未许班" : "对方没有答应"),a,b);
            }
        }
        bool Backup(Citizen h,Citizen b)
        {
            Option opt;
            if(!alternatives.TryGetValue(h,out opt) || opt.Used || !opt.Ready || opt.Partner!=b || Day<opt.Earliest)
                return false;
            Investment first;
            return !aims.TryGetValue(h,out first) || (first.Called &&
                (!first.Served || h.Mind.Confidence("refused/"+first.Contact.Id,true,Day)>0
                 || Trust(h,first.Contact)<45 || Pressure(h)>0));
        }
        void Approach(Citizen h,Citizen b)
        {
            if(Backup(h,b))
            {
                alternatives[h].Used=true;
                Log("后手",h.Name+"再次联系第一天留过话的"+b.Name+"，占用本轮邀约机会",h,b);
            }
            int estimate=Prediction(h,b);
            if(estimate!=0)
                Log("揣测",h.Name+"估计"+b.Name+"愿意接手的倾向 "+estimate+"，此前答应 "+
                    Recall(h,"answered/"+b.Id,true)+" 次，拒绝 "+Recall(h,"answered/"+b.Id,false)+" 次",h);
        }

        // A creditor may show their own receipt privately. An unshared booking
        // and the issuer's intent are never inputs to the recipient's choice.
        bool CompareReceipts(Shift bid)
        {
            if(!bid.Return) return false;
            var w=bid.Worker;
            foreach(var d in debts.Where(x=>x.Worker==bid.Host && x.Due==bid.Due && x.Host!=w))
            {
                var witness=d.Host;
                if(!Allied(w,witness) || Trust(witness,w)<50 || witness.Temper.Candor<60) continue;
                Log("对单",witness.Name+"向"+w.Name+"出示"+bid.Host.Name+"给自己的第 "+bid.Due+" 天优先约定，两份承诺冲突",witness,w);
                w.Mind.Observe("reliability/"+bid.Host.Id,false,Day,8);
                Learn(w,bid.Host,false);
                return true;
            }
            return false;
        }
        void Conscience(Shift bid,Shift old,bool contradiction)
        {
            Citizen c=bid.Worker, h=bid.Host;
            int cost=Forecast(c,null)-Forecast(c,new Shift { Worker=c,Host=h });
            int publicValue=Impulse(c,h,false)+c.Temper.Solidarity+Units(c,h)*15+(h.Left>7-Day ? 12 : 0);
            int sacrifice=Math.Max(0,cost)*18+Guard(c)+c.Temper.Caution/3;
            bool protect=old.Host!=c || (Has(c,Reflex.Edit) && c.Preparing) || Avoid(c,h) || Guard(c)>=20;
            if(contradiction)
            {
                // Explicitly waive the offered payment. No future debt or implied forgiveness.
                bid.Return=false;
                bid.Score=allowMercy && !protect && TrustFloor(c,h) ? publicValue-sacrifice : -1;
                bid.Aware=true;
                bid.Why="只帮「"+h.Task+"」，不收还班";
                Log("取舍",c.Name+"看出"+h.Name+"的说法有矛盾。按零回报算，帮助价值 "+publicValue+
                    "（经历影响 "+Impulse(c,h,false)+"），风险与代价 "+sacrifice+"，原安排 "+old.Score+
                    (allowMercy ? (protect ? "，不能挪用当前班次" : "") : "，对照规则禁止接受"),c);
            }
            else if(bid.Return && bid.Score>=0) bid.Score-=Guard(c);
        }
        int JointValue(Citizen host,Citizen partner)
        {
            if(host.Temper.Ability!=Talent.Rehearse || partner.Temper.Ability!=Talent.Ensemble ||
                Trust(host,partner)<45 || jobs[host].Host!=host || Capacity(host)<Units(host,host)+Units(partner,host)) return 0;
            return 18;
        }
        bool TrustFloor(Citizen c,Citizen h) { return Trust(c,h)>=25; }
    }
}
