using System;
using System.Linq;
using ProjectException;
using System.Collections.Generic;

static class LoopTests
{
    static readonly string[] modes={"旁观","单次示警","示警","见证","举证","留席","只首轮","禁用","关闭推测","关闭情感","无换班"};
    static IEnumerable<CivicWeek.Campaign> RunMode(string mode)
    {
        var s=CivicWeek.Campaign.Loop(abilities:mode!="禁用",forecast:mode!="关闭推测",affects:mode!="关闭情感",convene:mode!="无换班");
        for(int r=1;r<=5;r++)
        {
            s.Begin();
            while(s.Day<7)
            {
                if(mode=="见证" && s.Challenges().Any()) s.Protect(s.Challenges().First());
                if(mode=="示警" || (mode=="单次示警" && r==2 && s.Warnings==0))
                    foreach(var id in s.Challenges()) if(s.Warn(id)) break;
                if(mode=="举证") foreach(var n in s.Notices())
                    if(n.Registered!=n.Claim && s.ShowRegister(n.Sender,n.Recipient,n.Sent)) break;
                if((mode=="留席" || (mode=="只首轮" && r==1)) && s.Day<3) s.Assist("lu",true);
                s.NextDay();
            }
            yield return s;
            if(r<5) s=s.Return();
        }
    }
    public static void Report()
    {
        foreach(var mode in modes)
        foreach(var s in RunMode(mode))
        {
            Console.WriteLine("## "+mode+" R"+s.Round);
            foreach(var line in s.Trace) Console.WriteLine(line);
            Console.WriteLine(s.Result());
            Console.WriteLine("结果 "+s.Completed+" 记"+s.Returns+" 会"+s.Calls+" 换"+s.Deals+" 借"+s.Borrowed+" 自"+s.UsedBySelf+" 转"+s.Turns+" 推"+s.Reconsidered+" 谎"+s.Lies+" 邀"+s.Targeted+" 应"+s.TargetUses+" 警"+s.Warnings+" 复"+s.FollowUps);
        }
    }
    static bool Sweep()
    {
        for(int mask=0;mask<128;mask++)
        {
            var s=CivicWeek.Campaign.Loop();
            for(int round=1;round<=3;round++)
            {
                s.Begin();
                while(s.Day<7)
                {
                    if((mask & (1<<s.Day))!=0)
                    {
                        foreach(var id in s.Challenges()) if(s.Warn(id) || s.Protect(id)) break;
                    }
                    s.NextDay();
                    if(!s.Consistent() || !s.ValidUse() || s.Awake("luo")) return false;
                }
                var next=s.Return();
                if(next.Round!=round+1 || next.Challenges().Any() || next.Notices().Any()) return false;
                foreach(var id in VoiceBook.Cast)
                    if(next.Awake(id) || next.Progress(id)!=0 || (next.Memories(id)>0)!=s.Awake(id)) return false;
                s=next;
            }
        }
        return true;
    }
    public static void Run(Action<string,bool> test)
    {
        var baseRun=RunMode("旁观").ToArray();
        var once=RunMode("单次示警").ToArray();
        var off=RunMode("禁用").ToArray();
        var proof=RunMode("示警").ToArray();
        test("one warning in five rounds",once.Sum(x=>x.Warnings)==1 && once[0].Trace.SequenceEqual(baseRun[0].Trace));
        test("identified holder can refuse",baseRun[1].TargetUses>once[1].TargetUses && once[1].Borrowed==0);
        test("ability actually divides one shift",baseRun[1].Coordinated>0 && off[1].Coordinated==0);
        test("awakening alone qualifies",off[0].Borrowed==0 && off[0].UsedBySelf==0 && off[1].Returns>0);
        test("no invitation without a meeting",RunMode("无换班").All(x=>x.Calls==0 && x.Targeted==0));
        test("deception and self planning",baseRun.Any(s=>s.UsedBySelf>0 && s.Lies>0));
        test("repeated warning changes later outcomes",proof.Zip(baseRun,(a,b)=>a.Completed!=b.Completed).Any(x=>x));
        test("second order affects calendar",RunMode("关闭推测").Zip(baseRun,(a,b)=>a.Calls!=b.Calls || a.Completed!=b.Completed).Any(x=>x));
        test("affect changes allocation",RunMode("关闭情感").Zip(baseRun,(a,b)=>a.Completed!=b.Completed || a.Borrowed!=b.Borrowed).Any(x=>x));
        test("deterministic five round diaries",RunMode("旁观").Zip(baseRun,(a,b)=>a.Trace.SequenceEqual(b.Trace)).All(x=>x));
        var scene=baseRun[0].Return().Begin();
        scene.NextDay();
        int before=scene.Trace.Count();
        test("no phantom invitation",!scene.Warn("unknown") && before==scene.Trace.Count());
        int trust=scene.Trust("luo","lu");
        test("warning private and consumes turn",scene.Warn("lu") && !scene.Warn("lu") && !scene.Protect("lu") &&
            !scene.Assist("ji") && scene.Trust("luo","lu")==trust);
        bool early=false;
        try { scene.Return(); } catch(InvalidOperationException) { early=true; }
        test("no premature carry",early);
        test("remembered private intention prompts fresh check",baseRun[0].FollowUps==0 &&
            baseRun[1].FollowUps>0 && baseRun[1].Trace.Any(x=>x.Contains("依照亲历优先复核")));
        var current=baseRun.Last().Return();
        test("R4 sixth round follows personal qualification",VoiceBook.Cast.All(id=>
            (current.Memories(id)>0)==baseRun.Last().Awake(id) && !current.Awake(id)));
        CivicWeek.Campaign sixth;
        CivicWeek.Frozen=true;
        try { sixth=RunMode("旁观").Last().Return(); } finally { CivicWeek.Frozen=false; }
        test("continuity cannot replace awakening",VoiceBook.Cast.All(id=>sixth.Memories(id)==0) &&
            sixth.Begin().FollowUps==0);
        test("128 intervention calendars across three lives",Sweep());
    }
}

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        internal static bool Frozen;
        partial void HistoricalComparison(ref bool frozen) { frozen=Frozen; }
    }
}
