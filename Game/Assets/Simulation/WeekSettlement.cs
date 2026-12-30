using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        static int Capacity(Citizen h) { return (h.Preparing ? h.Goal.Gate : h.Goal.Total)-h.Done; }
        void Review(Citizen host,Shift[] team)
        {
            if(team.Length<2) return;
            var members=team.Select(x=>x.Worker).ToArray();
            int total=members.Sum(x=>Units(x,host));
            bool timing=members.Any(x=>CanUse(x) && x.Temper.Ability==Talent.Ensemble);
            bool consent=members.All(x=>Trust(x,host)>=45 || x==host);
            var planner=members.FirstOrDefault(x=>CanUse(x) && x.Temper.Ability==Talent.Rehearse);
            if(planner!=null && team.Length<=3 && rehearsed.Add(planner))
            {
                int serial=Math.Min(Capacity(host),total-1);
                int together=Math.Min(Capacity(host),total);
                if(natural) foreach(var m in members.Where(x=>x!=planner)) Link(m,planner).SawUse=true;
                Realized(planner,Reflex.Control,"排演","完成分班与合班的推演");
                Log("排演",planner.Name+"花掉观察时段，为"+host.Name+"推演交接。分开做 "+serial+
                    "，同时到场 "+together+(timing && consent && together>serial ? "，建议合奏" : "，保留分班"),members);
            }
            if(timing && consent && Capacity(host)>=total && CanSync(host,team))
            {
                foreach(var j in team) j.Sync=true;
                if(natural) foreach(var m in members)
                {
                    minds[m].SawEnsemble=true;
                    var performer=members.Single(x=>x.Temper.Ability==Talent.Ensemble);
                    if(m!=performer) Link(m,performer).SawUse=true;
                }
                Realized(members.Single(x=>x.Temper.Ability==Talent.Ensemble),Reflex.Include,"合奏","全员同意并成功同步");
                Log("合奏",host.Name+"的班组全员自愿，四次对拍后同步开工，省去一次交接",members);
            }
        }
        void Record(Citizen creditor,Citizen debtor,bool ok,string why)
        {
            int prior=Trust(creditor,debtor);
            creditor.Mind.Observe("reliability/"+debtor.Id,ok,Day,8);
            if(social) debtor.Mind.Observe("receipt/"+creditor.Id,ok,Day,8);
            if(inner && !ok) Breach(debtor,creditor);
            Learn(creditor,debtor,ok);
            Notice(creditor,debtor,ok ? Sign.Paid : Sign.Missed);
            Log(ok ? "守约" : "背约",debtor.Name+" → "+creditor.Name+" · "+why,creditor,debtor);
            Log("信用",creditor.Name+"对"+debtor.Name+"的信任 "+prior+" → "+Trust(creditor,debtor),creditor);
        }
        // Mutual release requires a strict gain for both on their own public board.
        // A third worker, interrupted route or unilateral preference blocks release.
        void Release(bool closed,string revoke)
        {
            foreach(var a in cast)
            {
                var one=jobs[a];
                var b=one.Host;
                var two=jobs[b];
                if(one.Amends || two.Amends || a==b || two.Host!=a || (!one.Owed && !two.Owed) || a.Left==0 || b.Left==0) continue;
                if(revoke==a.Id || revoke==b.Id || (closed && (a.Need==Skill.Transit || b.Need==Skill.Transit))) continue;
                if(jobs.Values.Count(j=>!j.Quiet && (j.Host==a || j.Host==b))!=2) continue;
                if(Step(a,a.Done,a)<=Step(a,a.Done,b) || Step(b,b.Done,b)<=Step(b,b.Done,a)) continue;
                Log("协商",a.Name+"和"+b.Name+"各自确认，互换各得 1 点，各做本职各得 2 点，双方同意解约",a,b);
                debts.RemoveAll(d=>d.Due==Day && ((d.Worker==a && d.Host==b) || (d.Worker==b && d.Host==a)));
                jobs[a]=new Shift { Host=a,Worker=a,Why="双方同意改为自办" };
                jobs[b]=new Shift { Host=b,Worker=b,Why="双方同意改为自办" };
            }
        }
        void Work(bool closed,string revoke)
        {
            // Keep jobs indexed for the debt/relationship pass. An absence is neither a
            // delivered parcel nor a present witness.
            foreach(var c in cast.Where(Away))
            {
                jobs[c]=new Shift { Worker=c, Host=c, Quiet=true, Why="另有值班" };
                Log("缺席","本班另有安排",c);
            }
            Release(closed,revoke);
            foreach(var j in jobs.Values.OrderBy(x=>x.Worker.Id,StringComparer.Ordinal))
            {
                if(j.Worker==j.Host) continue;
                if(j.Host.Id==revoke || (closed && j.Host.Need==Skill.Transit))
                {
                    if(j.Quiet) Log("退件",j.Worker.Name+"的材料未投递，改办自己的事",j.Worker);
                    else Log("受阻",j.Worker.Name+"未能支援"+j.Host.Name+
                        (j.Host.Id==revoke ? "，对方撤回许可" : "，现场发现封路")+"，改办自己的事",j.Host,j.Worker);
                    if(!j.Quiet) Notice(j.Host,j.Worker,Sign.Blocked);
                    j.Host=j.Worker; j.Why="支援受阻，重新安排"; j.Quiet=false; j.Aware=false; j.Return=false; j.Gift=false; j.Sync=false;
                }
            }
            if(cycles) ObserveShifts(closed,revoke);
            foreach(var h in cast.Where(x=>x.Left>0 && (!closed || x.Need!=Skill.Transit)))
                Review(h,jobs.Values.Where(j=>j.Host==h && !j.Quiet).OrderBy(x=>x.Worker.Id,StringComparer.Ordinal).ToArray());
            foreach(var d in debts.Where(x=>x.Due==Day))
            {
                var w=d.Worker;
                if(d.Host.Left==0 || d.Host.Id==revoke || (closed && d.Host.Need==Skill.Transit))
                    Log("解除",w.Name+"与"+d.Host.Name+"的还班条件已消失，免除约定",w,d.Host);
                else if(jobs[w].Host==d.Host) Record(d.Host,w,true,"如约还班");
                else Record(d.Host,w,false,perspectives ? "当班未到，去向待核对" : "把班次给了"+(jobs[w].Host==w ? "自己" : jobs[w].Host.Name));
            }
            debts.RemoveAll(x=>x.Due==Day);
            foreach(var h in cast)
            {
                var parcels=jobs.Values.Where(x=>x.Host==h && x.Quiet && !Away(x.Worker)).OrderBy(x=>x.Worker.Id,StringComparer.Ordinal).ToArray();
                var team=jobs.Values.Where(x=>x.Host==h && !x.Quiet).OrderBy(x=>x.Worker.Id,StringComparer.Ordinal).ToArray();
                if(team.Length==0 && parcels.Length==0) continue;
                if(cycles) team=Prioritize(team,h,closed);
                bool stop=closed && h.Need==Skill.Transit;
                bool handoff=team.Length>1 && !team.All(x=>x.Sync);
                int units=0;
                foreach(var j in team)
                {
                    var w=j.Worker;
                    Log("行动",w.Name+" · "+(stop ? "封路等待" : h.Left==0 ? "留守" :
                        (w==h ? "自办" : "支援"+h.Name)+"「"+h.Task+"」")+" · "+j.Why,w);
                    if(stop || h.Left==0) continue;
                    LocalWork(w);
                    if(perspectives) attendance[Day].Add(w.Id,w==h);
                    units+=Units(w,h);
                    if(inner && w!=h) Served(w,h,j.Owed);
                    if(j.Amends && w!=h) Link(w,h).Helped=true;
                    if(j.Aware) Log("援手",w.Name+"明知承诺有问题，仍把今天唯一的班次给"+h.Name+
                        "，只为「"+h.Task+"」。不记还班，保留不信任",w);
                    if(w!=h && !j.Owed)
                    {
                        h.Mind.Observe("reliability/"+w.Id,true,Day,8);
                        Log("互助",h.Name+"记下"+w.Name+"到场帮忙，信任 "+Trust(h,w),h);
                    }
                    if(w!=h && !j.Owed && !j.Gift) Notice(h,w,j.Return ? Sign.Barter : Sign.NoPay);
                    if(j.Gift)
                    {
                        Notice(h,w,aims[w].Concealed ? Sign.NoStrings : Sign.OpenOffer);
                        PredictReturn(h,w);
                        if(perspectives) trace.Add("核对|"+Day+"|"+h.Name+"看"+w.Name+" · 实际已计划回访 · 此时猜测 "+views[h].Read(w.Id,Day).Label);
                        aims[w].Served=true; aims[w].Start=Day;
                        h.Mind.Observe("gift/"+w.Id,aims[w].Concealed,Day,8);
                    }
                    if(j.Return) debts.Add(new Shift { Worker=h,Host=w,Owed=true,Due=j.Due });
                }
                foreach(var parcel in parcels)
                {
                    var donor=parcel.Worker;
                    LocalWork(donor);
                    Log("行动",donor.Name+" · 匿名备料「"+h.Task+"」 · "+parcel.Why,donor);
                    var t=Link(donor,h);
                    t.Helped=true;
                    int material=parcel.Sorted ? Units(donor,h) : 1;
                    int usable=Math.Min(material,Math.Max(0,Capacity(h)-units+(handoff ? 1 : 0)));
                    Log("匿名",donor.Name+"给"+h.Name+"留下材料，未署名、没有回报，投入一班",donor);
                    if(usable==0 || stop) continue;
                    units+=usable;
                    t.Guilt=Math.Max(0,t.Guilt-12);
                    Log("收件",h.Name+"取用未署名材料 "+usable+" 点，没有获得寄件人信息",h);
                }
                if(units==0) continue;
                // A second consecutive shift at the same desk reuses yesterday's setup.
                bool ready=personal && h.Mind.Confidence("setup/"+h.Task,true,Day)>0;
                int gain=Math.Min(Capacity(h),units+(ready ? 1 : 0)-(handoff ? 1 : 0));
                if(personal && !ready) h.Mind.Observe("setup/"+h.Task,true,Day,Day+2);
                if(ready) Log("衔接",h.Name+"沿用昨天的准备，当前阶段最多多推进一点",h);
                h.Done+=gain;
                Log("推进",h.Name+"获得 "+gain+" 点进展"+(handoff ? "，交接花掉 1 点" : "")+
                    (h.Left==0 ? "，达成「"+h.Goal.Finish+"」" : h.Done==h.Goal.Gate ? "，下一班进入「"+h.Task+"」" : ""),
                    team.Select(x=>x.Worker).Concat(new[]{h}).ToArray());
            }
        }
    }
}
