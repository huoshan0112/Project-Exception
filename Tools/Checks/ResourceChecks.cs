using System;
using System.Linq;
using ProjectException;

static class ResourceChecks
{
    internal static void Run(Action<string,bool> test)
    {
        var x=new ResourceBook("test");
        x.Open("seat",1);
        test("reserve last seat",x.Hold("seat","a","one",1) && x["seat"]==0);
        test("no second claimant",!x.Hold("seat","b","two",1));
        test("cannot release another hold",!x.Finish("one","b",2,false));
        test("no reversal before hold",!x.Finish("one","a",0,false));
        test("release once",x.Finish("one","a",2,false) && !x.Finish("one","a",2,false) && x["seat"]==1);
        test("cannot reuse settled id",!x.Hold("seat","a","one",3));
        test("commit once",x.Hold("seat","b","two",3) && x.Finish("two","b",4,true) &&
            !x.Finish("two","b",4,false) && x["seat"]==0 && x.Balanced());
        var a=new Transfer(false);
        a.Advance(5);
        test("seat released before departure",a.UseSeat() && !a.UseSeat() && a.FreeSeats==7);
        a.Advance(15);
        test("seven actual passengers",a.FreeSeats==0 && a.Aboard.Count()==7 && a.SeatsBalanced());
        var b=new Transfer(false);
        b.Advance(20);
        test("retained seat counts once",b.PlayerAboard && b.Aboard.Count()==6 && b.FreeSeats==0 && b.SeatsBalanced());
        int opening=GameSession.Opening;
        var give=new GameSession();
        give.Advance(opening+2);
        test("recall makes room necessary",give.Submit(1,give.Revision,SessionAction.RecallPassenger));
        give.Advance(opening+5);
        test("release reserved seat",give.Submit(2,give.Revision,SessionAction.OfferSeat));
        give.Advance(opening+20);
        test("giver not boarded",!give.Boarded && !GameSession.Load(give.Save()).Boarded);
        for(int offset=-1;offset<=1;offset++)
        {
            var trip=new GameSession();
            trip.Submit(1,trip.Revision,SessionAction.TravelToDistrict);
            trip.Advance(opening+17+offset);
            trip.Submit(2,trip.Revision,SessionAction.TravelToFerry);
            var slow=GameSession.Load(trip.Save());
            trip.Advance(GameSession.End);
            while(slow.Minute<opening+30) slow.Advance(slow.Minute+1);
            slow.Advance(GameSession.End);
            test("departure arrival boundary "+offset,trip.Boarded==(offset<=0) &&
                trip.Diagnostic()==slow.Diagnostic());
        }
        var week=CivicWeek.Campaign.Intrigue().Begin();
        test("district isolated from ferry",week.Remaining("车位")==3 && !week.Supply(null));
        test("single supply",week.Supply("车位") && !week.Supply("车位") && week.Remaining("车位")==4);
        while(week.Day<7) week.NextDay();
        test("conservation and reset",week.Balanced() && week.Remaining("车位")+week.SeatCount==4 &&
            week.Return().Remaining("车位")==3);
    }
}
