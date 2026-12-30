using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        readonly System.Collections.Generic.HashSet<Citizen> achieved=new System.Collections.Generic.HashSet<Citizen>();
        internal bool Eligible(string id) { return cycles && (natural ? Anchor(Find(id)) : achieved.Contains(Find(id))); }
        void Realized(Citizen a,Reflex required,string name,string effect)
        {
            if(!cycles || !CanUse(a) || required==Reflex.Handoff || !Has(a,required)) return;
            if(achieved.Add(a)) Log("达成",a.Name+" · "+name+" · "+effect,a);
        }

        // Only ready, visible workers. A cancelled shift or a private parcel is not a witness.
        void ObserveShifts(bool closed,string revoke)
        {
            foreach(var h in cast.Where(x=>x.Left>0 && x.Id!=revoke && (!closed || x.Need!=Skill.Transit)))
            {
                var team=cast.Where(a=>jobs[a].Host==h && !jobs[a].Quiet).ToArray();
                if(team.Length==0) continue;
                if(CanUse(h) && Has(h,Reflex.Recount) && (!Guarded(h) || team.Length>1))
                {
                    // The desk is empty before check-in. Read a difference, never the names.
                    int net=team.Length;
                    h.Mind.Observe("count/extra",net>1,Day,Day+1);
                    Realized(h,Reflex.Recount,"清点","清点窗口签到净增 "+net+" 人");
                }
                if(team.Length>=2)
                {
                    var viewer=cast.First(x=>Has(x,Reflex.Edit));
                    if(CanUse(viewer) && (!Guarded(viewer) || Link(viewer,h).Hurt>0) && viewer!=h && !team.Contains(viewer) && !contacted[viewer].Contains(h) &&
                        !contacted[h].Contains(viewer) && !jobs[viewer].Quiet &&
                        !viewer.Mind.Now.Any(e=>e.Topic=="witness/shift" && e.Observed==Day))
                    {
                        // Passive recording of the public signal before work, not private dialogue.
                        viewer.Mind.Observe("witness/shift",true,Day,Day+1);
                        Log("旁观",viewer.Name+"记录"+h.Name+"窗口多人签到，未参与该窗口",viewer);
                        Realized(viewer,Reflex.Edit,"旁观","取得未干预窗口的签到记录");
                    }
                }
                // One desk sign-off can be delegated to a present worker. Both may decline.
                if(CanUse(h) && Has(h,Reflex.Consent) && (!Guarded(h) || Link(h,team[0]).Recognized) && !team.Contains(h) && jobs[h].Host!=h &&
                    !jobs[h].Quiet && (!closed || jobs[h].Host.Need!=Skill.Transit) && Trust(h,team[0])>=55 && Trust(team[0],h)>=55 &&
                    debts.Any(d=>d.Due==Day && d.Worker==team[0] && d.Host==h) && jobs[team[0]].Owed && (!Changed(h) || lives[h].Repair || Link(h,team[0]).Recognized))
                {
                    var proxy=team[0];
                    h.Mind.Observe("desk/delegated",true,Day,Day+1);
                    proxy.Mind.Observe("desk/signed/"+h.Id,true,Day,Day+1);
                    Log("代签",h.Name+"与"+proxy.Name+"确认本次窗口交接，原持有人让出签收，由到场者代签一次",h,proxy);
                    if(natural) Link(proxy,h).SawUse=true;
                    Realized(h,Reflex.Consent,"前提","一次代理签收已完成");
                }
            }
        }
        Shift[] Prioritize(Shift[] team,Citizen h,bool closed)
        {
            if(team.Length<2 || h.Left==0 || team.Any(x=>x.Sync) || (closed && h.Need==Skill.Transit)) return team;
            var owner=team.FirstOrDefault(x=>Has(x.Worker,Reflex.Witness));
            if(owner==null || !CanUse(owner.Worker)) return team;
            var first=(natural ? !Guarded(owner.Worker) : Changed(owner.Worker) && lives[owner.Worker].Repair) ?
                team.First(x=>x!=owner) : owner;
            if(first==team[0]) return team;
            var sorted=new[]{first}.Concat(team.Where(j=>j!=first)).ToArray();
            if(natural) foreach(var j in team.Where(x=>x!=owner)) Link(j.Worker,owner.Worker).SawUse=true;
            Realized(owner.Worker,Reflex.Witness,"先后","改变已就绪班组的交接顺序");
            Log("调序",owner.Worker.Name+"让"+first.Worker.Name+"先交接，不增加班次",team.Select(j=>j.Worker).ToArray());
            return sorted;
        }
    }
}
