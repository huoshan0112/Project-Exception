using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    // One call covers one event, one tick, one binary decision.
    public enum Slot { Hit, Damage }
    public enum Verdict { NoOverride, Require, Forbid, Standoff }

    [Flags] public enum Method { Throw = 1, Launch = 2, Melee = 4, Flying = Throw | Launch, Any = Flying | Melee }
    [Flags] public enum Person { A = 1, B = 2, Other = 4, Any = A | B | Other }

    public sealed class Scope
    {
        public readonly Method How;
        public readonly Person Source, Target;

        public Scope(Method how, Person source, Person target)
        {
            if (how == 0 || source == 0 || target == 0 ||
                (how & ~Method.Any) != 0 || (source & ~Person.Any) != 0 || (target & ~Person.Any) != 0)
                throw new ArgumentException("Empty or unknown scope");
            How = how; Source = source; Target = target;
        }

        public bool Within(Scope other)
        {
            return (How & other.How) == How && (Source & other.Source) == Source
                && (Target & other.Target) == Target;
        }

        public bool NarrowerThan(Scope other)
        {
            return Within(other) && !other.Within(this);
        }

        public bool IsPoint()
        {
            return Single((int)How) && Single((int)Source) && Single((int)Target);
        }

        static bool Single(int n) { return (n & (n - 1)) == 0; }
    }

    public sealed class Rule
    {
        public readonly string Id;
        public readonly Slot Slot;
        public readonly Scope Scope;
        public readonly bool Require;

        public Rule(string id, Slot slot, Scope scope, bool require)
        {
            Id = id; Slot = slot; Scope = scope; Require = require;
        }
    }

    public static class Resolver
    {
        // Only pass eligible rules active for this event. Never specialize a rule to the observed point.
        public static Verdict Decide(Slot slot, Scope point, params Rule[] rules)
        {
            if (!point.IsPoint()) throw new ArgumentException("Expected one concrete event");
            var applicable = rules.Where(r => r.Slot == slot && point.Within(r.Scope)).ToArray();
            return Resolve(applicable, (a,b) => a.Scope.NarrowerThan(b.Scope), r => r.Require);
        }

        public static Verdict Resolve<T>(T[] applicable, Func<T,T,bool> narrower, Func<T,bool> requires)
        {
            var frontier = applicable.Where(r => !applicable.Any(s => narrower(s,r))).ToArray();
            if (frontier.Length == 0) return Verdict.NoOverride;
            if (frontier.All(requires)) return Verdict.Require;
            if (frontier.All(r => !requires(r))) return Verdict.Forbid;
            return Verdict.Standoff;
        }
    }
}
