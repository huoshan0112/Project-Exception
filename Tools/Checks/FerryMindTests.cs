using System;
using System.Linq;
using ProjectException;

static class FerryMindTests
{
    static FerryScene Start(bool consent = true)
    {
        var s = new FerryScene(consent);
        s.Advance(5);
        return s;
    }

    public static void Run(Action<string,bool> check)
    {
        var quiet = Start();
        check("net count cannot identify passengers", quiet.CountDelta == 0 && !quiet.Clerk.ConfirmedMissing);
        quiet.Advance(30);
        check("silent baseline leaves evidence", !quiet.Support && quiet.Clerk.ConfirmedMissing);
        var s = Start();
        var before = s.Clerk.Now.Count();
        foreach (var line in new[]{"一号不在吗？","一号没走","二号不在","他没来","一号不在但又回来了","",null})
            s.Say(line);
        check("ambiguous and negated speech cannot assert absence", before == s.Clerk.Now.Count());
        var response = s.Say("我看见1号离开了。");
        check("hearsay isn't sight", response.Contains("核") && !s.Clerk.ConfirmedMissing && !s.Driver.Now.Any());
        s.Advance(6);
        check("clerk verifies, driver still unaware", s.Clerk.ConfirmedMissing && !s.Driver.Now.Any());
        check("evidence in answer", s.Say("一号在吗？").Contains("票"));
        s.Advance(7);
        check("delivered evidence takes another action", s.Driver.ConfirmedMissing && !s.Booked);
        s.Advance(9);
        check("independent driver booking", s.Booked && !s.Support);
        s.Advance(30);
        check("real dispatch closes ledger", s.Support);
        var no = Start(false);
        no.Say("一号不在");
        no.Advance(30);
        check("consent cannot be fabricated", !no.Support && no.Trace.Count(x=>x.Contains("请求接班"))==1);
        check("ferry reset grants no history",!quiet.Next().Clerk.Past.Any() && !quiet.Next().Driver.Past.Any());
        var prior = quiet.HistoricalNext(true,false);
        check("previous perspective not authority", prior.Clerk.Past.Any() && !prior.Driver.Past.Any()
            && !prior.Clerk.ConfirmedMissing && !prior.Booked);
        prior.Advance(30);
        check("memory prompts a fresh check", prior.Support && prior.CountDelta == null);
        var reset = quiet.HistoricalNext(false,false);
        reset.Advance(30);
        check("ordinary reset repeatable", quiet.Trace.SequenceEqual(reset.Trace));
        var call=Start();
        var driverReply=call.TellDriver("一号不在");
        check("two voices two routes", driverReply.Contains("车") && driverReply!=response && !call.Clerk.Pending);
        check("no immediate consent", !call.Driver.ConfirmedMissing && !call.Booked);
        call.Advance(6);
        check("driver asks for human verification", call.Clerk.Pending && !call.Driver.ConfirmedMissing);
        call.Advance(30);
        check("driver initiated independent help", call.Support);
        var anchored=quiet.HistoricalNext(false,true);
        anchored.Advance(30);
        check("driver remembers and initiates", anchored.Support && !anchored.Clerk.Past.Any());
        var refused=Start(false);
        refused.TellDriver("一号不在");
        refused.Advance(14);
        check("declined driver does not promise rescue", refused.TellDriver("一号在吗？").Contains("没人接"));
        var early = new FerryScene(true);
        early.Say("一号不在");
        early.Advance(1);
        check("contradiction preserved", !early.Clerk.ConfirmedMissing && early.Clerk.Now.Any(x=>x.Kind==FerryNote.Present));
        var second=new FerryScene(true);
        second.TellDriver("一号不在");
        second.Advance(1);
        second.Advance(5);
        second.TellDriver("一号不在");
        second.Advance(30);
        check("late driver intervention", second.Support);
        var fresh = new FerryScene(true);
        fresh.Say("一号在这儿");
        fresh.Advance(1);
        fresh.TellDriver("一号在这儿");
        fresh.Advance(5);
        check("first sighting goes stale after exit", fresh.Driver.ConfirmedMissing &&
            fresh.Clerk.Now.Any(x=>x.Kind==FerryNote.Present && x.Minute==1) &&
            fresh.Clerk.Now.Any(x=>x.Kind==FerryNote.Missing && x.Minute==3));
        var retry=new FerryScene(true);
        retry.Say("一号在这儿");
        retry.Advance(1);
        retry.Say("一号离开了");
        retry.Advance(30);
        check("new evidence can overturn old check",retry.Support);
        var last=Start();
        last.Advance(25);
        last.Say("一号不在");
        last.Advance(30);
        check("last possible booking",last.Support);
        var late = Start();
        late.Advance(27);
        late.Say("请核对一下票号");
        late.Advance(30);
        check("too late to authorize a return", !late.Support);
        for(int t=5;t<=30;t++)
        foreach(bool viaDriver in new[]{true,false})
        foreach(bool consent in new[]{true,false})
        {
            var run=Start(consent);
            run.Advance(t);
            if(viaDriver) run.TellDriver("一号不在");
            else run.Say("一号不在");
            run.Advance(30);
            if(run.Support!=(consent && t<=(viaDriver?24:25)))
                throw new Exception("dispatch window mismatch " + t + " driver=" + viaDriver);
        }
        check("104 dispatch windows and recipient/consent combinations",true);
        var step = Start();
        step.Say("我看见1号离开了。");
        for(int i=6;i<=30;i++) step.Advance(i);
        check("same transcript across stepping modes", step.Trace.SequenceEqual(s.Trace));
    }

    public static void Report()
    {
        var quiet=Start();
        quiet.Advance(30);
        var warned=Start();
        warned.Say("一号不在");
        foreach(var s in new[]{quiet,warned,quiet.HistoricalNext(true,false)})
        {
            s.Advance(30);
            foreach(var line in s.Trace) Console.WriteLine(line);
            Console.WriteLine("Support=" + s.Support);
        }
    }
}
