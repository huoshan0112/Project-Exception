using System;
using System.Collections.Generic;
using System.Linq;
using ProjectException;

// Independent reference: enumerate all concrete events and compare their sets.
static class ScopeOracle
{
    static HashSet<int> Expand(Claim r)
    {
        var set=new HashSet<int>();
        int n=0;
        foreach(var source in new[]{"a","b","c"})
        foreach(var target in new[]{"a","b","c"})
        foreach(var method in new[]{Method.Throw,Method.Launch,Method.Melee})
        {
            bool match=(r.Source==null || r.Source==source) && (r.Target==null || r.Target==target);
            if (match && r.How.HasFlag(method)) set.Add(n);
            n++;
        }
        return set;
    }
    public static void Run(Action<string,bool> check)
    {
        var ids=new[]{null,"a","b","c"};
        var claims=(from s in ids from t in ids from m in Enumerable.Range(1,7)
                    select new Claim(s,t,(Method)m,true)).ToArray();
        var sets=claims.ToDictionary(r=>r,Expand);
        int pairs=0;
        foreach(var a in claims) foreach(var b in claims)
        {
            if (a.Covers(b)!=sets[b].IsSubsetOf(sets[a])) throw new Exception("scope mismatch");
            pairs++;
        }
        check(pairs+" scope pairs vs explicit sets", pairs==12544);
    }
}
