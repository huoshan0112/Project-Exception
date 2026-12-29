using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class Concourse
    {
        // No truth flag or speaker's private intention in the recipient's score.
        int Bid(AidDeal d,int now)
        {
            var helper=team[d.Helper];
            var info=helper.Memory;
            bool rushed=appointments[d.Helper]<=now+3 && info.Read(StationPlanner.Personal,now)!=Belief.Yes;
            int reliability=info.TrustFor(d.Sender,now);
            int reward=d.PromisesPass ? reliability/2 : 0;
            return Disposition.Of(d.Helper).Solidarity+reliability+reward-helper.Profile.Duty-55-(rushed?38:0);
        }

        void Settle(Actor actor,AidDeal d,int now)
        {
            string id=d.Helper;
            var mind=actor.Memory;
            var traits=Disposition.Of(id);
            int score=Bid(d,now);
            int distance=actor.At==Zone.Pier ? 2 : actor.At==Zone.Side ? 0 : 1;
            if(Minute+distance+2>StationPlanner.LastMeet || score<0 ||
                mind.Read(StationPlanner.Need,now)==Belief.No ||
                mind.Read("shift/revoked",now)==Belief.Yes)
            {
                Outcome(d,DealState.Declined,"来不及、已核实无人或收益不足，评分 "+score);
                return;
            }

            bool auditFirst=traits.Caution>=mind.TrustFor(d.Sender,now) ||
                appointments[id]<=now+3;
            if(d.PromisesPass && auditFirst && !Redeem(d))
            {
                Outcome(d,DealState.Declined,"事前核验失败，拒绝委托");
                return;
            }
            Outcome(d,DealState.Active,"双方同意，"+(d.PromisesPass && !auditFirst?"接到人再兑付":"先核验后接应")+"，评分 "+score);
            mind.Observe("aid/duty",true,Minute,8);
        }

        // Only the facility can settle the claim. A trusting helper may actually do the
        // work before learning that the pass cannot be redeemed.
        bool Redeem(AidDeal d)
        {
            if(d.Paid) return true;
            var mind=team[d.Helper].Memory;
            team[d.Sender].Memory.Observe("pass",false,Minute,10);
            d.Paid=passes.Remove(d.Sender);
            Rate(d.Helper,d.Sender,d.Paid);
            if(d.Paid)
            {
                appointments[d.Helper]=9;
                mind.Observe("pass/redeemed",true,Minute,10);
            }
            else mind.Observe("invalid/"+d.Sender,true,Minute,10);
            return d.Paid;
        }

        void ApplyCoordination(Dictionary<string,StationPlan> batch)
        {
            // Only consider offers from the previous batch. New proposals arrive after response.
            int now=Minute-1;
            foreach(var group in deals.Where(d=>d.State==DealState.Offered).GroupBy(d=>d.Helper))
            {
                var sorted=group.OrderByDescending(d=>Bid(d,now)).ThenBy(d=>d.Sender,StringComparer.Ordinal).ToArray();
                bool tied=sorted.Length>1 && Bid(sorted[0],now)==Bid(sorted[1],now);
                foreach(var d in sorted)
                {
                    if(batch[d.Helper].First!=TaskStep.Answer || tied || d!=sorted[0])
                        Outcome(d,DealState.Declined,tied?"同等请求冲突，保留原安排":"已有其他安排");
                    else Settle(team[d.Helper],d,now);
                }
            }
            foreach(var actor in team.Values)
            {
                var id=actor.Profile.Id;
                var plan=batch[id];
                switch(plan.First)
                {
                    case TaskStep.Propose:
                        Offer(actor,now);
                        break;
                    case TaskStep.Count:
                    case TaskStep.Rehearse:
                        if(interrupted.Contains(id))
                        {
                            actor.Memory.Observe("interrupted/"+plan.First,true,Minute,10);
                            trace.Add(Minute+" "+id+" 施术受阻，未产生结果");
                            break;
                        }
                        if(plan.First==TaskStep.Count)
                        {
                            Net=crowd-initialCrowd;
                            actor.Memory.Observe("shortfall",Net<0,Minute,4);
                            trace.Add(Minute+" "+id+" 清点净变化 "+Net+"，身份未知");
                        }
                        else
                        {
                            // One actor, up to three steps from their own knowledge. No world queries.
                            bool canFirst=actor.At==actor.Profile.Destination &&
                                actor.Memory.Read(StationPlanner.Personal,now)!=Belief.Yes &&
                                Minute+1<=appointments[id] && Minute+1+plan.Route.Length<=StationPlanner.LastMeet;
                            Prediction=String.Join("→",plan.Route.Select(x=>x.ToString()));
                            actor.Memory.Observe("forecast/errand",canFirst,Minute,Minute+1);
                            trace.Add(Minute+" "+id+" 排演 "+Prediction+(canFirst?"，可先赴约":"，不宜耽搁"));
                        }
                        break;
                }
            }
            interrupted.Clear();
        }

        void CloseDeals(List<Actor> meeting)
        {
            foreach(var d in deals.Where(x=>x.State==DealState.Active))
            {
                var helper=team[d.Helper];
                if(meeting.Contains(helper))
                {
                    Rate(d.Sender,d.Helper,true);
                    if(d.PromisesPass && !Redeem(d))
                        Outcome(d,DealState.Broken,"接应已完成，事后兑付失败");
                    else Outcome(d,DealState.Kept,"接应完成");
                }
                else if(helper.Memory.Read(StationPlanner.Need,Minute)==Belief.No)
                    Outcome(d,DealState.Cancelled,"接应人核实现场已空");
                else if(Minute>=StationPlanner.LastMeet)
                    Outcome(d,DealState.Expired,"错过窗口，保留实际原因");
            }
        }
    }
}
