using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        uint weather;
        bool director;
        Citizen desk, helper;
        readonly System.Collections.Generic.Dictionary<Citizen,Citizen> offers=
            new System.Collections.Generic.Dictionary<Citizen,Citizen>();
        readonly System.Collections.Generic.Dictionary<Citizen,Citizen> shielded=
            new System.Collections.Generic.Dictionary<Citizen,Citizen>();
        readonly System.Collections.Generic.Dictionary<Citizen,Citizen> provoking=
            new System.Collections.Generic.Dictionary<Citizen,Citizen>();
        Citizen request;
        bool shield;

        // Player actions only change the availability of a public alternative.
        // They cannot command an NPC, create evidence or set the awakening flag.
        public bool OfferAlternative(string id,bool removePressure)
        {
            if(!natural || Day>=7 || request!=null || !plans.ContainsKey(id)) return false;
            request=Find(id); shield=removePressure;
            return true;
        }
        void Opportunities(ref bool closed)
        {
            provoking.Clear(); shielded.Clear(); offers.Clear(); desk=helper=null;
            if(director)
            {
                weather=unchecked(weather*1664525u+1013904223u);
                if((weather>>24)<32)
                {
                    closed=true;
                    Log("环境","水位过高，码头停运。到场后才知道道路受阻");
                }
                // A single public referral slot. Use only board information and
                // public specialties. No access to private motives or awakenings.
                var open=cast.Where(a=>a.Left>0).OrderByDescending(a=>a.Left).ToArray();
                if(open.Length>1)
                {
                    desk=open[(weather>>16)%(uint)Math.Min(3,open.Length)];
                    helper=cast.Where(b=>b!=desk).OrderByDescending(b=>Units(b,desk))
                        .ThenBy(b=>b.Left).First();
                    Log("公示",desk.Name+"的「"+desk.Task+"」有空位，值班台建议联系"+helper.Name,desk,helper);
                }
            }
            foreach(var a in cast)
            {
                // A repeated omission or a personally witnessed breakdown can
                // motivate protection, including an attempt to prevent a crisis.
                var target=cast.Where(b=>b!=a && b.Left>0 && Link(a,b).Latest!=null &&
                    Link(a,b).Weight>=36 && (Link(a,b).Hurt>0 || Link(a,b).Guilt>0 || Link(a,b).Longing>0))
                    .OrderByDescending(b=>Link(a,b).Weight).FirstOrDefault();
                if(a.Previous.Count>0)
                {
                    // The observed performance is public to those who worked on it.
                    // Inferring a trigger from that history may be entirely wrong.
                    var seen=cast.FirstOrDefault(b=>b!=a && Link(a,b).SawUse && Link(a,b).LastMeeting!=null);
                    if(seen!=null && a.Left>0)
                    {
                        var bond=Link(a,seen);
                        if(bond.Fear+bond.Hurt>=20 || Trust(a,seen)<45)
                        {
                            shielded[a]=seen;
                            Log("阻止",a.Name+"猜测压力会让"+seen.Name+"再次觉醒，计划绕开对方并接下负担",a);
                        }
                        else if(a.Goal.Drive>60 && Trust(a,seen)>=55)
                        {
                            provoking[a]=seen;
                            Log("促成",a.Name+"想再次见到"+seen.Name+"的例外，打算邀其协作重现当时的局面",a);
                        }
                    }
                    // Only a prior shared incident and a remembered setback justify
                    // trying to prevent a repeat. Never inspect the target's state.
                    var old=cast.FirstOrDefault(b=>b!=a && Link(a,b).LastMeeting!=null &&
                        (Link(a,b).SawMiss || Link(a,b).Missed) && b.Left>0);
                    if(old!=null && !shielded.ContainsKey(a) && !provoking.ContainsKey(a) && a.Temper.Caution+Link(a,old).Fear>=50)
                    {
                        shielded[a]=old;
                        Log("避险",a.Name+"记得上次与"+old.Name+"失约，打算自己分担，避免对方再次陷入两难",a);
                    }
                }
                if(target==null || a.Temper.Solidarity<50) continue;
                offers[a]=target;
                Log("干预",a.Name+"想让"+target.Name+"有退路，愿在收到请求时优先分担",a);
            }
            if(request!=null) Log("备选",request.Name+(shield ? "收到可减轻压力的替班建议" : "收到主动接手难题的建议"),request);
        }
        int Opportunity(Citizen a,Citizen b)
        {
            if(!natural) return 0;
            int delta=desk==a && helper==b ? 32 : 0;
            if(shielded.ContainsKey(a) && shielded[a]==b) delta-=36;
            if(provoking.ContainsKey(a) && provoking[a]==b) delta+=40;
            if(request!=null && ((shield && request==a) || (!shield && request==b))) delta+=18;
            return delta;
        }
        int WillIntervene(Citizen a,Citizen b)
        {
            int bonus=offers.ContainsKey(a) && offers[a]==b ? 16 : 0;
            if(shielded.ContainsKey(a) && shielded[a]==b) bonus+=22;
            if(request==(shield ? b : a) && Trust(a,b)>=45) bonus+=16;
            return bonus;
        }
    }
}
