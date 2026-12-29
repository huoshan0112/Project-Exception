using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    // Local observation orders, restricted to this fixture. Null means every member
    // of a dimension. Only compare the original scopes, never the observed point.
    public sealed class ObservationOrder
    {
        readonly Zone? area;
        readonly TaskStep? ability;
        readonly bool allow;
        public ObservationOrder(Zone? area,TaskStep? ability,bool allow)
        {
            if(ability.HasValue && ability!=TaskStep.Count && ability!=TaskStep.Rehearse)
                throw new ArgumentException("Expected an observation ability");
            this.area=area;
            this.ability=ability;
            this.allow=allow;
        }
        bool Within(ObservationOrder other)
        {
            return (!other.area.HasValue || area==other.area) &&
                (!other.ability.HasValue || ability==other.ability);
        }
        internal static Verdict Decide(ObservationOrder[] rules,Zone at,TaskStep action)
        {
            var matching=rules.Where(x=>(!x.area.HasValue || x.area==at) &&
                (!x.ability.HasValue || x.ability==action)).ToArray();
            return Resolver.Resolve(matching,(a,b)=>a.Within(b) && !b.Within(a),x=>x.allow);
        }
    }

    public sealed partial class Concourse
    {
        ObservationOrder[] orders=new ObservationOrder[0];
        readonly Dictionary<string,StationPlan> held=new Dictionary<string,StationPlan>();

        public void Orders(params ObservationOrder[] current)
        {
            if(!coordinating || current==null || current.Any(x=>x==null)) throw new ArgumentException();
            orders=current.ToArray();
        }

        bool ObserveReady(Actor actor,StationPlan plan)
        {
            string id=actor.Profile.Id;
            bool retry=held.Remove(id);
            if(interrupted.Contains(id))
            {
                actor.Memory.Observe("interrupted/"+plan.First,true,Minute,10);
                trace.Add(Minute+" "+id+" 施术受阻，未产生结果");
                return false;
            }
            var verdict=ObservationOrder.Decide(orders,actor.At,plan.First);
            if(verdict==Verdict.Forbid || verdict==Verdict.Standoff)
            {
                if(verdict==Verdict.Standoff && !retry) held[id]=plan;
                actor.Memory.Observe("ruling/"+verdict,true,Minute,10);
                trace.Add(Minute+" "+id+" "+verdict+(held.ContainsKey(id)?"，等一拍复判":"，改用普通办法"));
                return false;
            }
            return true;
        }
    }
}
