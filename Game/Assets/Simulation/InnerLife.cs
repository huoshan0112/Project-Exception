using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        bool inner, mirror, feelings, change, adapt, stage;
        public static CivicWeek InnerLife(bool mirror=true,bool feelings=true,bool change=true,bool adapt=true,bool stage=true)
        {
            var w=Perspectives();
            w.inner=true; w.mirror=mirror; w.feelings=feelings;
            w.change=change; w.adapt=adapt; w.stage=stage;
            foreach(var a in w.cast) w.lives.Add(a,new Self());
            return w;
        }
        // No target mind, no observer view and no true trust read in these estimates.
        internal sealed partial class Tie
        {
            internal int Gratitude, Reliance, Hurt, Guilt, Respect, Fear;
            internal int Accepted, Refused, Failed, Delivered, Revealed, LastFailure;
            internal bool Helped, Presented;
            internal Reading Expected
            {
                get
                {
                    if(Revealed>0 || Reputation< -10) return Reading.Leverage;
                    if(Failed>Delivered) return Reading.Deadline;
                    if(Delivered>0 && Reputation>10) return Reading.Care;
                    if(Accepted>Refused && Reputation>=0) return Reading.Trade;
                    return Reading.Undecided;
                }
            }
            internal int Reputation
            {
                get { return Math.Max(-80,Math.Min(80,Accepted*6-Refused*5-Failed*36+
                    Delivered*14-Revealed*24)); }
            }
            internal Tie Carry()
            {
                var copy=(Tie)MemberwiseClone();
                copy.LastFailure=0; copy.Presented=false; copy.Helped=false;
                return copy;
            }
        }
        sealed class Self
        {
            internal readonly Dictionary<string,Tie> Bonds=new Dictionary<string,Tie>();
            internal int TurningDay;
            internal int Continuity, Changes;
            internal bool Repair;
            internal Tie To(string id)
            {
                if(!Bonds.ContainsKey(id)) Bonds[id]=new Tie();
                return Bonds[id];
            }
            internal Self Carry()
            {
                var x=new Self { TurningDay=TurningDay==0 ? 0 : -1, Repair=Repair, Continuity=Continuity, Changes=Changes };
                foreach(var kv in Bonds) x.Bonds.Add(kv.Key,kv.Value.Carry());
                return x;
            }
        }
        readonly Dictionary<Citizen,Self> lives=new Dictionary<Citizen,Self>();
        Tie Link(Citizen a,Citizen b) { return lives[a].To(b.Id); }
        bool Changed(Citizen a) { return inner && lives[a].TurningDay!=0; }
        // Writing candidates, kept out of public project boards and dialogue.
        static readonly string[] needs={
            "希望有人敢把最后一班交给自己","想证明自己没有再漏掉一个人","想听到对方亲口答应",
            "想让最后一个落单的人跟上","害怕被认为偏袒熟人","想保住解释原声的权利","想由自己安排最后一步"
        };
        static readonly string[] releases={
            "留下可接手的余地","允许别人复核自己的答案","兑现给对方的选择权",
            "给人拒绝合拍的余地","把责任交给第三人见证","放弃替当事人决定说法","把最后的选择留给别人"
        };
        int Motif(Citizen a) { return (int)histories[a.Id].Trigger; }
        void Feel(Citizen a,Citizen b,string cause)
        {
            var t=Link(a,b);
            Log("心绪",a.Name+"对"+b.Name+" · "+cause+" · 感激 "+t.Gratitude+"，依赖 "+t.Reliance+
                "，受伤 "+t.Hurt+"，愧疚 "+t.Guilt+"，敬重 "+t.Respect+"，畏惧 "+t.Fear,a);
        }
        void Served(Citizen a,Citizen b,bool owed)
        {
            var t=Link(b,a);
            t.Gratitude+=owed ? 4 : 14; t.Respect+=owed ? 10 : 4;
            if(Units(a,b)==2) t.Reliance+=9;
            t.Hurt=Math.Max(0,t.Hurt-5);
            var self=Link(a,b);
            self.Delivered++; self.Guilt=Math.Max(0,self.Guilt-8);
            if(cycles) Encounter(a,b,true);
            Feel(b,a,owed ? "如约出现" : "主动来帮忙");
        }
        void Breach(Citizen a,Citizen b)
        {
            var t=Link(a,b); var loss=Link(b,a);
            t.Failed++; t.LastFailure=Day;
            t.Guilt+=18+t.Gratitude/2+a.Temper.Candor/8;
            t.Fear+=10+t.Reliance/2;
            loss.Hurt+=22+loss.Reliance/2; loss.Fear+=9;
            if(cycles) Encounter(a,b,false);
            Feel(a,b,"没能兑现"); Feel(b,a,"等了一场空");
        }
        static string Describe(Reading x)
        {
            return x==Reading.Care ? "真心帮忙" : x==Reading.Leverage ? "想让人欠情" :
                x==Reading.Trade ? "互换所需" : x==Reading.Deadline ? "先保自己的事" : "暂时看不清";
        }
        void Reflect()
        {
            foreach(var a in cast)
            {
                var self=lives[a];
                foreach(var b in cast.Where(x=>x!=a))
                {
                    var t=Link(a,b);
                    if(mirror && (t.Failed+t.Accepted+t.Delivered+t.Refused+t.Revealed>0))
                    {
                        string guess=Describe(t.Expected);
                        // Diagnostics only, never copied to either participant's diary.
                        var actual=views[b].Read(a.Id,Day);
                        trace.Add("镜像|"+Day+"|"+a.Name+" · "+b.Name+" · "+guess+" · "+
                            (actual.Count==0 ? "没有线索" : actual.Label));
                        Log("揣摩",a.Name+"猜"+b.Name+"怎么看自己 · "+guess+" · 自己曾失约 "+t.Failed+
                            " 次，对方拒绝过 "+t.Refused+" 次，估计 "+t.Reputation,a);
                    }
                    if(cycles || !change || !feelings || Changed(a)) continue;
                    bool repair=t.Guilt>=28 && t.Gratitude>=12;
                    bool protect=t.Hurt>=22 && (t.Gratitude+t.Respect>=8 || a.Temper.Solidarity>=70);
                    if(!repair && !protect) continue;
                    self.TurningDay=Day; self.Repair=repair;
                    Log("转折",a.Name+"因与"+b.Name+"的经历，开始重新考虑「"+needs[Motif(a)]+"」 · "+
                        (repair ? "先补上欠下的事，" : "先保护自己的选择，")+releases[Motif(a)],a);
                }
            }
        }
        int Urge(Citizen a,Citizen b,bool owed)
        {
            if(!inner) return 0;
            var t=Link(a,b);
            int affection=feelings ? (t.Gratitude+t.Respect+t.Reliance+t.Guilt-t.Hurt-t.Fear)/5 : 0;
            if(cycles) affection+=Pull(t,owed);
            int image=mirror ? (owed ? Math.Max(0,-t.Reputation)/3 : t.Reputation/5) : 0;
            if(Changed(a))
            {
                if(lives[a].Repair && owed) affection+=18;
                // The same event has different lasting consequences. A former
                // negotiator protects signed commitments; a conductor stops
                // automatically volunteering to rescue a familiar partner.
                if(Has(a,Reflex.Consent) && owed) affection+=12;
                if(Has(a,Reflex.Include) && !owed && t.Reliance>0) affection-=9;
                if(Has(a,Reflex.Handoff) && owed && t.Gratitude>0) affection+=9;
                if(Has(a,Reflex.Recount) && !owed && t.Hurt>0) affection-=9;
                if(Has(a,Reflex.Witness) && !owed && !Allied(a,b)) affection-=9;
                if(!lives[a].Repair && !owed && t.Hurt>0) affection-=30;
            }
            return Math.Min(35,Math.Max(-45,affection+image));
        }
        int SelfWeight(Citizen a)
        {
            if(!Changed(a)) return 0;
            return lives[a].Repair ? -18 : 17;
        }
    }
}
