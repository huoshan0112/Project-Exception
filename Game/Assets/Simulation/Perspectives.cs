using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        bool perspectives, hearsay, apply, revise, priors;
        readonly Dictionary<Citizen,MotiveView> views=new Dictionary<Citizen,MotiveView>();

        public static CivicWeek Perspectives(bool hearsay=true,bool revise=true,bool apply=true,bool priors=true)
        {
            var w=Social();
            w.perspectives=true; w.hearsay=hearsay; w.revise=revise; w.apply=apply; w.priors=priors;
            foreach(var c in w.cast)
                w.views[c]=new MotiveView(c.Id,1,revise,priors ? Lens(c) : new int[4]);
            return w;
        }

        // Priors are an observer's habits, never a lookup by the person being judged.
        static int[] Lens(Citizen c)
        {
            switch(histories[c.Id].Trigger)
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
            if(!view.Add(f,Trust(c,Find(f.Source)))) return;
            var after=view.Read(f.Subject,Day);
            string source=f.Source==c.Id ? "亲历" : "听"+Find(f.Source).Name+"转述第 "+f.Day+" 天的事";
            string prefix=c.Name+"看"+Find(f.Subject).Name+" · ";
            Log(before.Count==0 ? "初见" : before.Lead==after.Lead ? "补证" : "改观",
                prefix+source+"「"+f.Text+"」 · "+(before.Count>0 ? before.Label+" → " : "")+
                after.Label+"（另一个可能是"+after.Second+"）",c);
        }
        // One conversation per listener per morning. A witness can volunteer
        // only first-hand events; the listener does not receive the speaker's opinion.
        void Consult()
        {
            if(!hearsay) return;
            foreach(var a in cast)
            {
                var contacts=cast.Where(x=>x!=a && (Allied(a,x) || Familiar(a,x)>0) && Trust(a,x)>=40)
                    .OrderByDescending(x=>Trust(a,x));
                foreach(var b in contacts)
                {
                    if(Trust(b,a)<40) continue;
                    var fact=views[b].Witnessed.Where(f=>f.Subject!=a.Id && f.Day<Day &&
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
