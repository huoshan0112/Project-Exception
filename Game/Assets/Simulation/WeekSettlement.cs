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
            bool timing=members.Any(x=>x.Goal.Specialty==Skill.Timing && x.Temper.Ability!=Talent.Rehearse);
            bool consent=members.All(x=>Trust(x,host)>=45 || x==host);
            var planner=members.FirstOrDefault(x=>x.Temper.Ability==Talent.Rehearse);
            if(planner!=null && team.Length<=3)
            {
                int serial=Math.Min(Capacity(host),total-1);
                int together=Math.Min(Capacity(host),total);
                Log("排演",planner.Name+"花掉观察时段，为"+host.Name+"推演交接。分开做 "+serial+
                    "，同时到场 "+together+(timing && consent && together>serial ? "，建议合奏" : "，保留分班"),members);
            }
            if(timing && consent && Capacity(host)>=total)
            {
                foreach(var j in team) j.Sync=true;
                Log("合奏",host.Name+"的班组全员自愿，四次对拍后同步开工，省去一次交接",members);
            }
        }
        void Record(Citizen creditor,Citizen debtor,bool ok,string why)
        {
            int prior=Trust(creditor,debtor);
            creditor.Mind.Observe("reliability/"+debtor.Id,ok,Day,8);
            Log(ok ? "守约" : "背约",debtor.Name+" → "+creditor.Name+" · "+why+" · "+creditor.Name+
                "的信任 "+prior+" → "+Trust(creditor,debtor),creditor,debtor);
        }
        void Work(bool closed,string revoke)
        {
            foreach(var h in cast) Review(h,jobs.Values.Where(j=>j.Host==h).ToArray());
            foreach(var j in jobs.Values)
            {
                if(j.Worker==j.Host) continue;
                if(j.Host.Id==revoke || (closed && j.Host.Need==Skill.Transit))
                {
                    Log("受阻",j.Worker.Name+"未能支援"+j.Host.Name+
                        (j.Host.Id==revoke ? "，对方撤回许可" : "，现场发现封路")+"，改办自己的事",j.Host,j.Worker);
                    j.Host=j.Worker; j.Why="支援受阻，重新安排"; j.Return=false; j.Sync=false;
                }
            }
            foreach(var d in debts)
            {
                var w=d.Worker;
                if(d.Host.Left==0 || d.Host.Id==revoke || (closed && d.Host.Need==Skill.Transit))
                    Log("解除",w.Name+"与"+d.Host.Name+"的还班条件已消失，免除约定",w,d.Host);
                else if(jobs[w].Host==d.Host) Record(d.Host,w,true,"如约还班");
                else Record(d.Host,w,false,"把班次给了"+(jobs[w].Host==w ? "自己" : jobs[w].Host.Name));
            }
            debts.Clear();
            foreach(var h in cast)
            {
                var team=jobs.Values.Where(x=>x.Host==h).OrderBy(x=>x.Worker.Id,StringComparer.Ordinal).ToArray();
                if(team.Length==0) continue;
                bool stop=closed && h.Need==Skill.Transit;
                bool handoff=team.Length>1 && !team.All(x=>x.Sync);
                int units=0;
                foreach(var j in team)
                {
                    var w=j.Worker;
                    Log("行动",w.Name+" · "+(stop ? "封路等待" : h.Left==0 ? "留守" :
                        (w==h ? "自办" : "支援"+h.Name)+"「"+h.Task+"」")+" · "+j.Why,w);
                    if(stop || h.Left==0) continue;
                    units+=Units(w,h);
                    if(j.Return) debts.Add(new Shift { Worker=h,Host=w,Owed=true });
                }
                if(units==0) continue;
                int gain=Math.Min(Capacity(h),units-(handoff ? 1 : 0));
                h.Done+=gain;
                Log("施工",h.Name+"获得 "+gain+" 点进展"+(handoff ? "，交接花掉 1 点" : "")+
                    (h.Left==0 ? "，达成「"+h.Goal.Finish+"」" : h.Done==h.Goal.Gate ? "，下一班进入「"+h.Task+"」" : ""),
                    team.Select(x=>x.Worker).Concat(new[]{h}).ToArray());
            }
        }
    }
}
