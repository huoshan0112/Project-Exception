using System;
using System.Linq;
using ProjectException;

static class ConcourseTests
{
    public static void Report()
    {
        var voices=VoiceTests.Load();
        foreach(var id in VoiceBook.Cast)
        foreach(Bond bond in Enum.GetValues(typeof(Bond)))
        {
            var test=new Concourse();
            var reply=test.Brief(id,"一号不在",bond,voices);
            Console.WriteLine("# "+id+" "+bond+" | "+reply.Gesture+" | "+reply.Line);
            test.Run(9);
            foreach(var entry in test.Trace)
                if(!entry.Contains(" Wait ") && (entry.Split(' ')[1]==id ||
                    entry.Contains("接到人") || entry.Contains("转告"))) Console.WriteLine(entry);
            Console.WriteLine("Helped="+test.Helped+" Attended="+test.Attended);
        }
    }

    public static void Run(Action<string,bool> check)
    {
        var book=VoiceTests.Load();
        var stranger=new Concourse();
        var friend=new Concourse();
        check("question is not a lead",friend.Brief("luo","一号不在吗？",Bond.Close,book)==null &&
            !friend.Recall("luo",false).Any());
        var q=stranger.Brief("luo","一号不在",Bond.Wary,book);
        var r=friend.Brief("luo","一号不在",Bond.Close,book);
        check("trust changes both performance and action",q.Line!=r.Line && q.Gesture!=r.Gesture &&
            stranger.Decide("luo").First==TaskStep.ToPier && friend.Decide("luo").First==TaskStep.ToSide);
        var cautious=new Concourse();
        var familiar=new Concourse();
        cautious.Message("ji",true,Bond.New);
        familiar.Message("ji",true,Bond.Close);
        cautious.Run(2);
        familiar.Run(2);
        check("close friend changes priority but still verifies",cautious.Knows("ji")==Belief.Likely &&
            familiar.Knows("ji")==Belief.Yes && !familiar.Helped);
        var quiet=new Concourse();
        var told=new Concourse();
        told.Message("liang",true,Bond.Close);
        check("recipient only",told.Decide("luo").Summary==quiet.Decide("luo").Summary &&
            told.Decide("liang").Summary!=quiet.Decide("liang").Summary);
        check("hearsay creates a check not a rescue",told.Decide("liang").First!=TaskStep.Meet &&
            told.Decide("liang").Summary.Contains("Verify"));
        var detour=new Concourse();
        detour.Message("luo",true,Bond.Close);
        detour.BlockPassage();
        var before=detour.Decide("luo");
        check("unseen barrier has no cost oracle",before.First==TaskStep.ToSide);
        detour.Tick();
        check("failed move leads to detour",detour.Location("luo")==Zone.Hall &&
            detour.Decide("luo").First==TaskStep.ToDesk);
        var broken=new Concourse();
        broken.Promise("ji");
        var old=broken.Decide("ji");
        broken.Withdraw("ji");
        check("withdrawal cancels old plan",old.Summary.Contains("Meet") && !broken.Decide("ji").Summary.Contains("Meet") &&
            broken.Decide("ji").Summary.Contains("撤回"));
        var mistaken=new Concourse();
        mistaken.Message("luo",true,Bond.Close);
        mistaken.Leave();
        check("private change unknown",mistaken.Decide("luo").First==before.First);
        mistaken.Run(4);
        check("empty site overturns rumor", !mistaken.Helped && mistaken.Knows("luo")==Belief.No);
        var relay=new Concourse();
        relay.Message("liang",true,Bond.Close);
        relay.Run(3);
        check("clerk alerts driver using observed evidence",relay.Knows("luo")==Belief.Likely);
        relay.Run(9);
        check("a real meetup follows a relay",relay.Helped);
        quiet.Run(9);
        check("independent schedules without player",quiet.Attended==7 && !quiet.Helped);
        check("no roster grant",!quiet.Next().Recall("luo",true).Any());
        var one=quiet.HistoricalNext("luo","liang");
        check("old experiences carry no new facts",one.Knows("luo")==Belief.Unknown &&
            one.Knows("ji")==Belief.Unknown && one.Decide("ji").Summary==new Concourse().Decide("ji").Summary);
        check("each anchor remembers own actions only",one.Recall("luo",true).Any(x=>x.Topic=="action/Attend")
            && one.Recall("liang",true).All(x=>x.Owner=="liang") && !one.Recall("ji",true).Any());
        one.Run(9);
        check("two anchors avert previous miss",one.Helped);
        var repeat=new Concourse(VoiceBook.Cast.Reverse());
        repeat.Message("liang",true,Bond.Close);
        repeat.Run(9);
        check("same world under reversed cast input",relay.Trace.SequenceEqual(repeat.Trace));
        var joint=new Concourse();
        joint.Promise("luo");
        joint.Promise("shen");
        joint.Run(9);
        check("joint meet resolves once",joint.Helped && joint.Trace.Count(x=>x.Contains("接到人"))==1);
        foreach(var id in VoiceBook.Cast)
        foreach(Bond bond in Enum.GetValues(typeof(Bond)))
        foreach(bool road in new[]{false,true})
        foreach(int exit in new[]{0,3,10})
        {
            var scene=new Concourse();
            scene.Brief(id,"一号不在",bond,book);
            if(road) scene.BlockPassage();
            for(int tick=0;tick<9;tick++)
            {
                if(exit==tick) scene.Leave();
                scene.Tick();
            }
            if((exit==0 && scene.Helped) || scene.Trace.Count(x=>x.Contains("接到人"))>1 ||
                scene.Trace.Any(x=>x.StartsWith("8 接到人") || x.StartsWith("9 接到人")))
                throw new Exception("Bad closure "+id+bond+road+exit);
            foreach(var name in VoiceBook.Cast)
            {
                var own=scene.Recall(name,false).ToList();
                if(own.Any(x=>x.Owner!=name) || own.Count(x=>x.Topic.StartsWith("action/"))!=9)
                    throw new Exception("Invalid perspective "+name);
            }
        }
        check("126 roster x relationship x barrier x departure runs",true);
        var late=new Concourse();
        late.Run(5);
        late.Message("tang",true,Bond.New);
        check("late plan has deadline rejection",late.Decide("tang").Summary.Contains("超时"));
    }
}
