using System;
using System.Linq;
using ProjectException;

static class TowerTests
{
    static void Play(Tower t, string steps)
    {
        foreach (var cmd in steps.Split(' '))
            if (!t.Step(cmd)) throw new Exception("Rejected: "+cmd+" at "+t.Tick);
    }

    public static void Run(Action<string,bool> check)
    {
        var t=new Tower();
        check("invalid command no time",!t.Step("summit") && t.Tick==0);
        Play(t,"archive search tower power summit");
        check("first loop is winnable",t.End==Ending.Player && t.Round==1);
        check("no action after victory",!t.Step("wait") && t.Tick==4);
        t=new Tower();
        for(int i=1;i<4;i++)
        {
            Play(t,"wait wait wait wait wait wait wait wait wait wait wait wait wait");
            check("no early NPC winner "+i,t.End==Ending.Open && t.Round==i && t.Day==7);
            Play(t,"wait");
            check("fixed restart "+i,t.Tick==0 && t.Round==i+1 && t.Owner==null && t.Here==Place.Bus && !t.Allied);
        }
        Play(t,"wait wait wait wait wait wait wait wait wait wait wait wait wait");
        check("last action interrupt window",t.End==Ending.Open && t.Owner=="gu" && t.Day==7);
        Play(t,"wait");
        check("lost in loop",t.End==Ending.Lost && t.Round==4 && !t.Step("wait"));
        t=new Tower(1);
        Play(t,"deal tower wait wait wait wait wait wait wait wait wait wait wait wait");
        check("pact ending", t.End==Ending.Together);
        t=new Tower();
        Play(t,"deal tower wait wait wait wait");
        check("early agreement hands over pass",t.Owner=="you" && t.End==Ending.Open);
        Play(t,"summit");
        check("early agreement can win",t.End==Ending.Player);
        t=new Tower();
        Play(t,"ask wait wait wait wait");
        check("alternate supplier resolves promise",t.Contract=="他人已供电，委托解除");
        t=new Tower();
        Play(t,"ask archive search wait wait");
        check("private message not omniscient",!t.Phone.Any(s=>s.Contains("Travel@")));
        t=new Tower(1);
        Play(t,"deal wait wait wait wait wait wait wait wait wait wait wait wait wait");
        check("no teleport on pact",t.End==Ending.Lost);
        t=new Tower(1);
        Play(t,"clinic search wait expose archive search tower power summit");
        check("verify then intervene",t.End==Ending.Player);
        t=new Tower();
        Play(t,"ask archive search wait wait");
        check("triage before promise",t.PowerOn && t.Contract=="林秋已履约" && t.Audit.Any(a=>a.Contains("救治")));
        t=new Tower();
        Play(t,"tip wait");
        check("deceived rival checks false lead",t.Audit.Any(a=>a.Contains("Search@Clinic")) && t.Owner==null);
        Play(t,"wait wait");
        check("replan after falsification",t.Owner=="gu");
        t=new Tower();
        Play(t,"swap wait wait wait wait wait wait wait wait wait wait wait wait wait");
        check("witness remembers swap",t.Phone.Any(s=>s.Contains("路标")));
        Play(t,"wait");
        check("memory changes strategy",t.Audit.Any(s=>s.StartsWith("2/0 gu 调查")));
        t=new Tower(1);
        Play(t,"clinic search wait wait wait wait wait wait wait wait wait wait wait expose");
        check("last move can prevent loss",t.End==Ending.Open && t.Round==2);
        for(int i=0;i<100;i++)
        {
            Play(t,"archive search wait wait wait wait wait wait wait wait wait wait wait wait");
            if(t.End!=Ending.Open || t.Tick!=0 || t.PowerOn || t.Owner!=null || t.Verified ||
                t.Allied || t.Phone.Count()!=3 || t.Nearby!="顾言、林秋、许遥")
                throw new Exception("loop leakage at "+i);
        }
        Play(t,"archive search tower power summit");
        check("still winnable after 101 resets",t.End==Ending.Player && t.Round==102);
        t=new Tower();
        Play(t,"tip wait wait wait wait wait wait wait wait wait wait wait wait wait");
        check("distrust survives",!t.Step("deal") && t.Tick==0);
        Play(t,"archive search tower power summit");
        check("distrust cannot lock solo path",t.End==Ending.Player);
        t=new Tower();
        Play(t,"wait deal clinic search expose");
        check("betrayal ends pact",!t.Allied && !t.Step("deal"));
        t=new Tower();
        Play(t,"clinic search wait expose wait wait wait wait wait wait wait wait wait wait");
        Play(t,"wait");
        check("exposure deters repeating lie",!t.Phone.Any(s=>s.Contains("原件还在医院")) &&
            t.Audit.Any(s=>s.StartsWith("2/0 gu 登塔")));
        t=new Tower(1);
        Play(t,"archive search tower power wait wait wait wait wait wait wait wait wait summit");
        check("last input wins before reset",t.End==Ending.Player && t.Round==1);
    }
}
