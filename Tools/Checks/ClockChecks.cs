using System;
using ProjectException;

static class ClockChecks
{
    static bool Invalid(string input)
    {
        try { GameSession.Load(input); return false; }
        catch(FormatException) { return true; }
    }
    static GameSession Request(ScheduleMode mode)
    {
        var s=new GameSession(mode);
        s.Advance(GameSession.Opening);
        if(!s.Submit(1,s.Revision,SessionAction.RequestAudit)) throw new Exception("request");
        return s;
    }
    internal static void Run(Action<string,bool> test)
    {
        int t=GameSession.Opening;
        foreach(ScheduleMode mode in Enum.GetValues(typeof(ScheduleMode)))
        {
            var idle=new GameSession(mode);
            idle.Advance(t+3);
            test("ordinary local shift "+mode,idle.Assignment(1,"liang")==ShiftSite.Local);
            var cancelled=Request(mode);
            cancelled.Advance(t+2);
            test("cancellation before close "+mode,cancelled.Submit(2,cancelled.Revision,SessionAction.CancelAudit));
            cancelled.Advance(t+3);
            test("released for local work "+mode,cancelled.Assignment(1,"liang")==ShiftSite.Local);
            var s=Request(mode);
            string saved=s.Save();
            test("same minute rejection "+mode,!s.Submit(2,s.Revision,SessionAction.CancelAudit) && saved==s.Save());
            s.Advance(t+3);
            test("in transit across midnight "+mode,s.SettledDays==1 && s.InTransit);
            test("single assignment at boundary "+mode,s.Assignment(1,"liang")==ShiftSite.Ferry);
            var restored=GameSession.Load(s.Save());
            test("restore in transit "+mode,restored.Diagnostic()==s.Diagnostic() &&
                !restored.Submit(1,restored.Revision,SessionAction.CancelAudit) &&
                !restored.Submit(2,restored.Revision-1,SessionAction.CancelAudit));
            test("cancel in transit "+mode,restored.Submit(2,restored.Revision,SessionAction.CancelAudit));
            restored=GameSession.Load(restored.Save());
            restored.Advance(t+6);
            test("past shift survives withdrawal "+mode,restored.Assignment(1,"liang")==ShiftSite.Ferry);
            restored.Advance(2*GameSession.Midnight);
            test("return next shift "+mode,restored.Assignment(2,"liang")==ShiftSite.Local);
            test("no receipt after cancel "+mode,restored.AuditState==ErrandState.Cancelled &&
                !restored.Submit(3,restored.Revision,SessionAction.RelayReceipt));
            while(s.AuditState!=ErrandState.Done && s.Minute<t+19) s.Advance(s.Minute+1);
            int arrival=s.Minute;
            test("arrival after midnight "+mode,s.AuditState==ErrandState.Done && arrival<t+16);
            var expired=GameSession.Load(s.Save());
            expired.Advance(arrival+4);
            test("exact expiry "+mode,!expired.Submit(2,expired.Revision,SessionAction.RelayReceipt));
            s.Advance(arrival+3);
            test("relay last minute "+mode,s.Submit(2,s.Revision,SessionAction.RelayReceipt));
            var fast=GameSession.Load(s.Save());
            fast.Advance(GameSession.End);
            while(s.Minute<GameSession.End) s.Advance(s.Minute+1);
            test("seven settlements same "+mode,s.SettledDays==7 && s.Diagnostic()==fast.Diagnostic() &&
                s.Diagnostic()==GameSession.Load(s.Save()).Diagnostic());
            test("closed at end "+mode,!s.Submit(3,s.Revision,SessionAction.Assist,"lu"));
            for(int start=0;start<18;start++)
            {
                var a=new GameSession(mode);
                a.Advance(t+start);
                if(!a.Submit(1,a.Revision,SessionAction.RequestAudit)) throw new Exception("late request");
                bool same=true;
                for(int j=start;j<=30;j++)
                {
                    a.Advance(t+j);
                    var b=GameSession.Load(a.Save());
                    same &= b.Diagnostic()==a.Diagnostic();
                    b.Advance(GameSession.End);
                    var c=GameSession.Load(a.Save());
                    c.Advance(t+30); c.Advance(GameSession.End);
                    same &= c.Diagnostic()==b.Diagnostic();
                }
                test("replay window "+mode+" "+start,same);
            }
        }
        // Every subset of the seven may already be off site. Rotate reservations
        // between days to expose stale locks, substitutions and joint settlements.
        for(int mask=0;mask<128;mask++)
        {
            var station=CivicWeek.Cycles();
            var district=CivicWeek.Campaign.Intrigue().Begin();
            var first=new ShiftBook(); var second=new ShiftBook();
            for(int day=1;day<=7;day++)
            {
                foreach(var id in VoiceBook.Cast)
                    if((mask & (1<<((VoiceBook.Cast.IndexOf(id)+day)%7)))!=0)
                    {
                        first.Claim(day,id,ShiftSite.Ferry);
                        second.Claim(day,id,ShiftSite.Ferry);
                    }
                station.AdvanceWithBook(first);
                district.NextDay(second);
                if(!district.Consistent() || !district.ValidUse() || !district.Balanced() ||
                   !district.SafeContest()) throw new Exception("invalid settlement "+mask+"/"+day);
                foreach(var id in VoiceBook.Cast)
                {
                    bool away=(mask & (1<<((VoiceBook.Cast.IndexOf(id)+day)%7)))!=0;
                    if((first.At(day,id)==ShiftSite.Ferry)!=away ||
                       (second.At(day,id)==ShiftSite.Ferry)!=away) throw new Exception("overlap "+id);
                }
            }
        }
        test("128 rotating roster subsets across two seven-day schedules",true);
        var book=new ShiftBook();
        foreach(var id in VoiceBook.Cast)
        {
            book.Claim(1,id,ShiftSite.Ferry);
            bool rejected=false;
            try { book.Claim(1,id,ShiftSite.Local); } catch(InvalidOperationException) { rejected=true; }
            test("no overlapping locations "+id,rejected && book.At(1,id)==ShiftSite.Ferry);
        }
        var d=new GameSession();
        test("no remote work",!d.Submit(1,d.Revision,SessionAction.Assist,"lu"));
        test("start trip",d.Submit(10,d.Revision,SessionAction.TravelToDistrict));
        d.Advance(2);
        d=GameSession.Load(d.Save());
        test("in transit excludes work",d.Moving && !d.Submit(1,d.Revision,SessionAction.Assist,"lu"));
        d.Advance(3);
        test("daily reservation",d.Submit(1,d.Revision,SessionAction.Assist,"lu"));
        d.Advance(4);
        var trip=Request(ScheduleMode.District);
        trip.Advance(t+1);
        test("leave during inquiry",trip.Submit(2,trip.Revision,SessionAction.TravelToDistrict));
        trip.Advance(t+3);
        trip=GameSession.Load(trip.Save());
        test("no action from road at midnight",trip.Moving && trip.InTransit &&
            !trip.Submit(3,trip.Revision,SessionAction.CancelAudit) &&
            !trip.Submit(3,trip.Revision,SessionAction.Assist,"lu"));
        trip.Advance(t+4);
        test("arrive once, inquiry proceeds off screen",!trip.Moving && !trip.AtFerry &&
            trip.Submit(3,trip.Revision,SessionAction.Assist,"lu"));
        trip.Advance(t+7);
        test("away from receipt",trip.AuditState==ErrandState.Done &&
            !trip.Submit(4,trip.Revision,SessionAction.RelayReceipt));
        test("head back",trip.Submit(4,trip.Revision,SessionAction.TravelToFerry));
        trip.Advance(t+10);
        test("receipt expired on return",trip.AtFerry && !trip.Submit(5,trip.Revision,SessionAction.RelayReceipt));
        test("same day busy",!d.Submit(2,d.Revision,SessionAction.Assist,"ji"));
        d.Advance(1440);
        test("next day opens",d.Submit(2,d.Revision,SessionAction.Assist,"ji") &&
            GameSession.Load(d.Save()).Diagnostic()==d.Diagnostic());
        var longRun=new GameSession();
        for(int i=0;i<GameSession.End;i+=3)
        {
            longRun.Advance(i);
            if(!longRun.Submit(i+1,longRun.Revision,longRun.AtFerry?
                SessionAction.TravelToDistrict:SessionAction.TravelToFerry))
                throw new Exception("travel journal");
        }
        longRun.Advance(GameSession.End);
        test("full travel journal round trip",longRun.Replay().Length>4096 &&
            longRun.Diagnostic()==GameSession.Load(longRun.Save()).Diagnostic());
        test("bad save rejected",Invalid("session-1|0|0|0|") && Invalid("session-2|0|0|0|") && Invalid("session-3|0|1|1|") &&
            Invalid("session-3|0|1|1|0,1,0,") && Invalid("session-3|0|1|1|2,1,4,lu"));
    }
}
