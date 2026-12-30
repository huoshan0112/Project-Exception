using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        bool verify;
        bool perspectives, hearsay, apply, revise, priors;
        readonly Dictionary<Citizen,MotiveView> views=new Dictionary<Citizen,MotiveView>();

        public static CivicWeek Perspectives(bool hearsay=true,bool revise=true,bool apply=true,bool priors=true,bool verify=true)
        {
            var w=Social();
            w.perspectives=true; w.verify=verify; w.hearsay=hearsay; w.revise=revise; w.apply=apply; w.priors=priors;
            foreach(var c in w.cast)
                w.views[c]=new MotiveView(c.Id,1,revise,priors ? Lens(c) : new int[4]);
            return w;
        }

        // Forecast a falsifiable action, distinct from the private reason.
        sealed class Expectation
        {
            internal Citizen Helper, Recipient;
            internal int At;
            internal Reading Initial;
            internal bool Asked;
        }
        readonly List<Expectation> expectations=new List<Expectation>();
        void PredictReturn(Citizen recipient,Citizen helper)
        {
            if(!perspectives) return;
            var g=views[recipient].Read(helper.Id,Day);
            expectations.Add(new Expectation { Helper=helper, Recipient=recipient, At=Day, Initial=g.Lead });
            string prediction=g.Lead==Reading.Undecided ? "还不能判断他会不会来讨人情" :
                g.Lead==Reading.Care ? "这周不会拿这件事换我的班" :
                "这周可能会来请我帮忙做「"+helper.Goal.Finish+"」";
            Log("预判",recipient.Name+"猜"+helper.Name+" · "+prediction,recipient);
        }
        void ResolveReturn(Citizen h,Citizen c)
        {
            foreach(var e in expectations.Where(x=>x.Helper==h && x.Recipient==c && !x.Asked))
            {
                e.Asked=true;
                Log("应验",c.Name+"在第 "+e.At+" 天对"+h.Name+"的预判 · "+
                    (e.Initial==Reading.Undecided ? "当时没下判断" :
                     e.Initial==Reading.Care ? "猜错，对方真的来讨人情" : h.Task==h.Goal.Finish ? "回访和具体事项都猜中" : "只猜中会回访，猜错了具体事项")+
                    " · 请求是「"+h.Task+"」",c);
            }
        }
        void CheckRemaining()
        {
            foreach(var e in expectations.Where(x=>!x.Asked))
                Log("未回访",e.Recipient.Name+"等到最后也没等到"+e.Helper.Name+"提起旧人情。"+
                    (e.Initial==Reading.Undecided ? "此前保留了判断" : e.Initial==Reading.Care ? "这次预测没有回访" : "猜错了会回访")+
                    "。没开口不代表从没打算开口",e.Recipient);
        }

        // Priors are an observer's habits, never a lookup by the person being judged.
        static int[] Lens(Citizen c)
        {
            if(c.Story.Bio!=null) return c.Story.Bio.Prior;
            switch(c.Story.Trigger)
            {
                case Reflex.Handoff:return new[]{2,0,0,2};
                case Reflex.Recount:return new[]{0,2,1,0};
                case Reflex.Consent:return new[]{0,3,2,0};
                case Reflex.Include:return new[]{4,0,0,1};
                case Reflex.Witness:return new[]{0,1,1,3};
                case Reflex.Edit:return new[]{0,0,4,1};
                default:return new[]{0,0,3,2};
            }
        }
        void Notice(Citizen owner,Citizen other,Sign sign)
        {
            if(perspectives) Interpret(owner,new Incident(owner.Id,other.Id,sign,owner.Mind.Round,Day));
        }
        void Interpret(Citizen c,Incident f)
        {
            var view=views[c];
            var before=view.Read(f.Subject,Day);
            if(!view.Add(f,Trust(c,Find(f.Source)),Day)) return;
            var after=view.Read(f.Subject,Day);
            string source=f.Source==c.Id ? (f.Day==Day ? "亲历" : "核实第 "+f.Day+" 天") : "听"+Find(f.Source).Name+"转述第 "+f.Day+" 天的事";
            if(c.Story.Bio!=null && f.Source==c.Id && f.Sign==c.Story.Bio.Echo.Cue &&
                !view.Witnessed.Any(x=>x.Sign==f.Sign && x!=f))
                Log("联想",c.Name+" · "+Find(f.Subject).Name+f.Text+" · "+c.Story.Memory+" · "+after.Label,c);
            string prefix=c.Name+"看"+Find(f.Subject).Name+" · ";
            Log(before.Count==0 ? "初见" : before.Lead==after.Lead ? "补证" : "改观",
                prefix+source+"「"+f.Text+"」 · "+(before.Count>0 ? before.Label+" → " : "")+
                after.Label+"（另一个可能是"+after.Second+"）",c);
        }
        // Access to the attendance desk needs a concrete report and consumes
        // today's conversation. A shift record can refute a story, not reveal intent.
        readonly Dictionary<int,Dictionary<string,bool>> attendance=new Dictionary<int,Dictionary<string,bool>>();
        bool Investigate(Citizen a)
        {
            if(!verify || a.Temper.Caution+Guard(a)<45) return false;
            var clue=views[a].ToCheck().Where(f=>f.Day<Day)
                .OrderByDescending(f=>f.Source==a.Id).ThenByDescending(f=>f.Day).FirstOrDefault();
            if(clue==null) return false;
            var b=Find(clue.Subject);
            Log("查证",a.Name+"用掉今日打听机会，查"+b.Name+"第 "+clue.Day+" 天的签到。签到只能说明去向",a);
            bool self;
            if(attendance[clue.Day].TryGetValue(b.Id,out self))
                Interpret(a,new Incident(a.Id,b.Id,self ? Sign.SelfDuty : Sign.Reassigned,b.Mind.Round,clue.Day));
            else Log("无结果",a.Name+"没查到有效签到，不能下结论",a);
            return true;
        }

        // One conversation per listener per morning. A witness can volunteer
        // only first-hand events; the listener does not receive the speaker's opinion.
        void Consult()
        {
            foreach(var a in cast)
            {
                if(Investigate(a) || !hearsay) continue;
                var contacts=cast.Where(x=>x!=a && (Allied(a,x) || Familiar(a,x)>0) && Trust(a,x)>=40)
                    .OrderByDescending(x=>Trust(a,x));
                foreach(var b in contacts)
                {
                    if(Trust(b,a)<40) continue;
                    var fact=views[b].Witnessed.Where(f=>f.Subject!=a.Id && f.Day<Day && f.Sign!=Sign.SelfDuty && f.Sign!=Sign.Reassigned &&
                        !views[a].Knows(f) && (b.Temper.Candor>=60 || f.Sign!=Sign.Paid))
                        .OrderByDescending(f=>f.Sign==Sign.Missed || f.Sign==Sign.Reversal)
                        .ThenByDescending(f=>f.Day).FirstOrDefault();
                    if(fact==null) continue;
                    Log("传话",b.Name+"把自己与"+Find(fact.Subject).Name+"的经历告诉"+a.Name+" · "+fact.Text,a,b);
                    Interpret(a,fact); break;
                }
            }
        }
        int Regard(Citizen a,Citizen b)
        {
            if(!perspectives || !apply) return 0;
            var g=views[a].Read(b.Id,Day);
            int scale=Math.Min(100,g.Margin/4);
            int value=g.Lead==Reading.Care ? a.Temper.Solidarity/4 :
                g.Lead==Reading.Trade ? 9 : g.Lead==Reading.Leverage ? -a.Temper.Caution/3 :
                g.Lead==Reading.Deadline ? -14 : 0;
            return value*scale/100;
        }
        void ReadOffer(Citizen c,Shift bid)
        {
            if(!perspectives || !apply || bid.Score<0 || bid.Aware) return;
            var h=bid.Host;
            var g=views[c].Read(h.Id,Day);
            int change=Regard(c,h);
            if(change==0) return;
            // A known transactional partner is less convincing when offering
            // no return. A recipient may still go for the sake of the project.
            if(!bid.Return && g.Lead==Reading.Trade) change=-change;
            bid.Score+=change;
            Log("动机权衡",c.Name+"猜"+h.Name+"是「"+g.Label+"」，这份邀约调整 "+change+" 分",c);
        }
        void EndDay()
        {
            foreach(var a in cast)
            foreach(var b in cast.Where(x=>x!=a))
            {
                var g=views[a].Read(b.Id,Day);
                Log("印象",a.Name+" · "+b.Name+" · "+(g.Count==0 ? "没有线索" : g.Label)+" · "+g.Count,a);
            }
        }
    }
}
