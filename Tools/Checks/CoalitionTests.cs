using System;
using System.Linq;
using ProjectException;

static class CoalitionTests
{
    static Concourse Open()
    {
        var s=new Concourse();
        s.Organize(6);
        return s;
    }

    static Concourse Trade(int paper,bool rush,bool helperBusy)
    {
        var scene=Open();
        if(rush) scene.Appointment("ji",3);
        if(helperBusy) scene.Appointment("shen",3);
        if(paper!=0) scene.IssuePass("ji",paper>0);
        scene.Message("ji",true,Bond.Close);
        return scene;
    }

    static void Show(string title,Concourse scene,string a,string b)
    {
        scene.Run(9);
        Console.WriteLine("# "+title);
        foreach(string line in scene.Trace)
        {
            var parts=line.Split(' ');
            if(parts.Length>2 && ((parts[1]==a || parts[1]==b) && parts[2]!="Wait" ||
               parts[1]=="接到人" || parts[2]=="+" || parts[2]=="→"))
                Console.WriteLine(line);
        }
        Console.WriteLine("= "+scene.Helped+" "+scene.Attended+" "+b+" "+a+" "+scene.Trust(b,a)+" "+scene.Trust(a,b));
    }

    public static void Report()
    {
        var missed=Open();
        missed.Crowd(5);
        Show("无人干预",missed,"liang","luo");
        var lie=Trade(0,true,false);
        Show("先接人，后兑付",lie,"ji","shen");
        var kept=lie.HistoricalNext("shen");
        kept.Appointment("ji",3);
        kept.Message("ji",true,Bond.Close);
        Show("只有沈听澜记得",kept,"ji","shen");
        Show("拿着失效凭条",Trade(-1,true,true),"ji","shen");
        Show("按约兑付",Trade(1,true,true),"ji","shen");
        Show("没有报酬的请求",Trade(0,false,true),"ji","shen");
        foreach(int pressure in new[]{5,95})
        {
            var demand=Trade(0,false,false);
            demand.Run(2);
            demand.Demand("shen",4,pressure);
            Show(pressure==5?"轻微催促":"私事紧急",demand,"ji","shen");
        }
        var route=Open();
        route.Message("lu",true,Bond.Close);
        route.BlockPassage();
        Show("排演遇到未知封路",route,"lu","shen");
        var delay=Open();
        delay.Crowd(5);
        delay.BlockPassage();
        Show("来不及绕路",delay,"liang","luo");
    }

    public static void Run(Action<string,bool> check)
    {
        var scene=Open();
        scene.Crowd(5);
        scene.Run(9);
        check("no player: count prompts an offer and a real rescue",scene.Helped && scene.Net==-1 &&
            scene.Deals.Any(x=>x.State==DealState.Kept));
        var zero=Open();
        zero.Crowd(6);
        zero.Tick();
        check("zero net reveals no identity",zero.Net==0 && zero.Knows("liang")==Belief.Unknown);
        var absent=Open();
        absent.Crowd(5);
        absent.Interrupt("liang");
        absent.Tick();
        check("broken boundary leaves no count",!absent.Net.HasValue && !absent.Deals.Any());
        var tipped=Open();
        tipped.Message("liang",true,Bond.Close);
        tipped.Tick();
        check("specific name takes precedence over count",!tipped.Net.HasValue);
        var play=Open();
        play.Message("lu",true,Bond.Close);
        play.Tick();
        check("rehearsal spends one turn without learning reality",play.Location("lu")==Zone.Hall &&
            play.Knows("lu")==Belief.Likely && play.Prediction!=null);
        var blocked=Open();
        blocked.Message("lu",true,Bond.Close);
        blocked.BlockPassage();
        blocked.Tick();
        check("unseen blockage cannot change forecast",play.Prediction==blocked.Prediction);
        blocked.Run(9);
        check("failed forecast replans",blocked.Helped && blocked.Trace.Any(x=>x.Contains("遇阻")));

        var byPlace=new ObservationOrder(Zone.Hall,null,false);
        var byAbility=new ObservationOrder(null,TaskStep.Count,true);
        var exact=new ObservationOrder(Zone.Hall,TaskStep.Count,true);
        foreach(bool reversed in new[]{true,false})
        {
            var held=Open();
            held.Crowd(5);
            held.Orders(reversed ? new[]{byPlace,byAbility} : new[]{byAbility,byPlace});
            held.Tick();
            check("incomparable scopes suspend without leaking",!held.Net.HasValue &&
                held.Knows("liang")==Belief.Unknown && !held.Deals.Any());
            held.Orders(byPlace,byAbility,exact);
            held.Tick();
            check("precise scope releases pending count",held.Net==-1 &&
                held.Recall("liang",false).Count(x=>x.Topic=="shortfall")==1);
        }
        var forever=Open();
        forever.Orders(byAbility,byPlace);
        forever.Run(9);
        check("ability standoff has bounded retry",forever.Attended==7 && !forever.Net.HasValue &&
            forever.Recall("liang",false).Count(x=>x.Topic=="action/Count")==2);
        var forbidden=Open();
        forbidden.Orders(byPlace);
        forbidden.Message("lu",true,Bond.Close);
        forbidden.Tick();
        check("denied forecast has no result",forbidden.Prediction==null &&
            !forbidden.Recall("lu",false).Any(x=>x.Topic=="forecast/errand"));
        var plain=Open();
        plain.Promise("lu");
        plain.Message("lu",true,Bond.Close);
        plain.Tick();
        check("concrete duty skips rehearsal",plain.Prediction==null && plain.Location("lu")==Zone.Side);
        var lie=Trade(0,true,false);
        lie.Tick();
        var first=lie.Deals.Single();
        check("bluff under deadline without mind reading",first.Audit==Disclosure.Bluff &&
            first.State==DealState.Offered && lie.Trust("shen","ji")==55);
        lie.Tick();
        check("late settlement can induce actual work",first.State==DealState.Active && lie.Trust("shen","ji")==55);
        lie.Run(9);
        check("work and payment settle independently",lie.Helped && lie.Trust("ji","shen")>55);
        check("unpaid promise damages local trust only",first.State==DealState.Broken &&
            lie.Trust("shen","ji")==20 && lie.Trust("xu","ji")==55);
        var error=Trade(-1,true,false);
        error.Run(9);
        check("bad paper is an honest mistake",error.Deals.Single().Audit==Disclosure.Mistake &&
            error.Trust("shen","ji")==lie.Trust("shen","ji"));
        check("recipient cannot know private intent",error.Recall("shen",false).Select(e=>e.Topic)
            .SequenceEqual(lie.Recall("shen",false).Select(e=>e.Topic)));
        var low=Trade(0,false,true);
        low.Run(2);
        check("honest request declined for competing errand",low.Deals.Single().Audit==Disclosure.Ask &&
            low.Deals.Single().State==DealState.Declined);
        low.Run(9);
        check("refusal leaves independent fallback",low.Helped);
        var good=Trade(1,true,true);
        good.Run(2);
        check("real pass extends appointment after bilateral acceptance",good.Deals.Single().Paid &&
            good.Deals.Single().State==DealState.Active);
        good.Run(9);
        check("alliance honors both interests",good.Helped && good.Deals.Single().State==DealState.Kept &&
            good.Trust("ji","shen")>55 && good.Attended==7 && good.Recall("shen",false).Any(e=>e.Topic=="self/attended"));
        var checkedFirst=Trade(-1,true,true);
        checkedFirst.Run(2);
        check("stakes prompt verification before commitment",checkedFirst.Deals.Single().State==DealState.Declined &&
            !checkedFirst.Deals.Single().Paid);
        var cancel=Trade(1,false,true);
        cancel.Run(2);
        cancel.Withdraw("shen");
        cancel.Run(9);
        check("withdrawal releases duty without a second charge",cancel.Deals.Single().State==DealState.Cancelled &&
            cancel.Trust("ji","shen")==20 && cancel.Recall("shen",false).Count(x=>x.Topic=="pass/redeemed")==1);
        lie.Run(9);
        var next=lie.HistoricalNext("shen");
        check("retained distrust is one sided not an inherited alliance",next.Trust("shen","ji")==20 &&
            next.Trust("ji","shen")==55 && !next.Deals.Any());
        next.Appointment("ji",3);
        next.Message("ji",true,Bond.Close);
        next.Run(2);
        check("remembered default changes willingness",next.Deals.Any(x=>x.Sender=="ji" &&
            x.State==DealState.Declined));
        var surprise=Trade(0,false,false);
        surprise.Run(2);
        check("helper originally accepted",surprise.Deals.Single().State==DealState.Active);
        surprise.Demand("shen",4,95);
        check("helper may choose withdrawal on urgent news",surprise.Decide("shen").First==TaskStep.ExitPact);
        surprise.Run(9);
        check("exit costs reputation and issuer resumes",surprise.Deals.Single().State==DealState.Cancelled &&
            surprise.Trust("ji","shen")<55 && surprise.Helped);
        var minor=Trade(0,false,false);
        minor.Run(2);
        minor.Demand("shen",4,5);
        minor.Run(9);
        check("minor demand cannot override an accepted promise",minor.Deals.Single().State==DealState.Kept);
        var crowded=Open();
        crowded.Message("tang",true,Bond.New);
        crowded.Message("liang",true,Bond.New);
        crowded.Run(2);
        check("competing equal requests never win by traversal order",
            crowded.Deals.Count()==2 && crowded.Deals.All(d=>d.State==DealState.Declined));
        var closing=Open();
        closing.Crowd(5);
        closing.BlockPassage();
        closing.Run(9);
        check("last minute detour can break schedule",closing.Deals.Any(x=>x.State==DealState.Expired));
        int cases=0;
        foreach(string id in VoiceBook.Cast)
        foreach(Bond bond in Enum.GetValues(typeof(Bond)))
        foreach(int token in new[]{-1,0,1})
        foreach(bool urgent in new[]{false,true})
        foreach(bool obstacle in new[]{false,true})
        foreach(bool stays in new[]{false,true})
        {
            var run=Open();
            run.Message(id,true,bond);
            if(token!=0) run.IssuePass(id,token>0);
            if(urgent) run.Appointment(id,3);
            if(obstacle) run.BlockPassage();
            if(!stays) run.Leave();
            for(int t=0;t<9;t++)
            {
                run.Tick();
                var partners=run.Deals.Where(d=>d.State==DealState.Active)
                    .SelectMany(d=>new[]{d.Sender,d.Helper}).ToArray();
                if(partners.Distinct().Count()!=partners.Length)
                    throw new Exception("Overlapping obligations "+id);
            }
            if(run.Deals.Any(d=>d.State==DealState.Active || d.State==DealState.Offered ||
                (d.Paid && (token!=1 || d.Sender!=id)) || (d.State==DealState.Kept && !run.Helped)) ||
                (!stays && run.Helped) || run.Deals.Count(d=>d.Paid)>1 ||
                run.Trace.Count(l=>l.Contains(" 接到人 "))>1)
                throw new Exception("Invalid settlement "+id+" "+bond+" "+token);
            foreach(string owner in VoiceBook.Cast)
                if(run.Recall(owner,false).Count(x=>x.Topic.StartsWith("action/"))!=9)
                    throw new Exception("Lost action "+owner);
            cases++;
        }
        check("504 aid scenarios: exclusive contracts, no duplicate payments or unfinished deals",cases==504);
    }
}
