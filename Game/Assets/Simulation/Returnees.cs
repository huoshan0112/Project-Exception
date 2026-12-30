using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        bool cycles;
        public static CivicWeek Cycles(int seed=17,bool schedule=true)
        {
            var w=InnerLife();
            w.cycles=true; w.StartLives(); w.weather=(uint)seed; w.director=schedule;
            return w;
        }
        internal sealed partial class Tie
        {
            internal int Intuition;
            internal int Attachment, Longing, Rivalry, Strain;
            internal string Latest, LastMeeting;
            internal bool SawUse, Recognized, Asked, Lied, HeardClaim, Caught;
            internal int Broken, Received, Sent;
            internal bool SawMiss, Missed;
            internal int Weight { get { return Attachment+Longing+Guilt+Hurt+Gratitude+Reliance; } }
            internal void Fade()
            {
                LastMeeting=Latest; Latest=null;
                Asked=Recognized=false;
                Broken=Received=Sent=Strain=0;
                Gratitude=Cool(Gratitude); Respect=Cool(Respect); Hurt=Cool(Hurt);
                Guilt=Cool(Guilt); Reliance=Cool(Reliance); Fear=Cool(Fear);
                Attachment=Cool(Attachment); Longing=Cool(Longing); Rivalry=Cool(Rivalry);
                Accepted/=2; Refused/=2; Failed/=2; Delivered/=2; Revealed/=2;
            }
        }
        static int Cool(int n) { return Math.Min(60,n*3/4); }
        void Remember(Citizen a)
        {
            lives[a].Continuity++;
            foreach(var t in lives[a].Bonds.Values) t.Fade();
        }
        // Experimental anchor: unfinished emotional business, never a public flag.
        bool Anchor(Citizen a)
        {
            if(natural) return minds[a].Power.Awakened;
            return achieved.Contains(a) && lives[a].Bonds.Values.Any(t=>t.Latest!=null &&
                (t.Guilt+t.Longing>=16+5*lives[a].Continuity || t.Hurt+t.Rivalry>=26+5*lives[a].Continuity ||
                t.Attachment+t.Gratitude>=82+22*lives[a].Continuity || (t.Caught && t.HeardClaim) || t.Lied));
        }
        public CivicWeek Returning()
        {
            if(!cycles || Day!=7) throw new InvalidOperationException();
            return Next(cast.Where(Anchor).Select(x=>x.Id).ToArray());
        }
        void Encounter(Citizen a,Citizen b,bool served)
        {
            var t=Link(a,b); var u=Link(b,a);
            if(natural) Experience(a,b,served);
            t.Latest=u.Latest="上轮第 "+Day+" 天"+a.Name+
                (served ? "支援" : "失约于")+b.Name+"的「"+b.Task+"」";
            if(served)
            {
                t.Sent++; u.Received++;
                t.Attachment+=6; u.Attachment+=10;
                t.Longing=Math.Max(0,t.Longing-8);
                u.Strain=Math.Max(0,u.Strain-8);
                t.Broken=0;
            }
            else
            {
                t.Broken++; u.Strain+=22;
                u.Attachment=Math.Max(0,u.Attachment-5);
                t.Missed=u.SawMiss=true;
                u.Received=0;
            }
        }
        void Reunion()
        {
            foreach(var a in cast)
            {
                var s=lives[a];
                Log("醒来",a.Name+" · 连续记得 "+s.Continuity+" 轮 · "+
                    (Changed(a) ? (s.Repair ? "愿意补偿" : "优先自保") : needs[Motif(a)]),a);
                var b=cast.Where(x=>x!=a && Link(a,x).LastMeeting!=null && !Link(a,x).Recognized)
                    .OrderByDescending(x=>Link(a,x).Weight).FirstOrDefault();
                if(b==null) continue;
                var t=Link(a,b);
                Log("旧事",a.Name+"记起"+t.LastMeeting,a);
                Log("试探",a.Name+"问"+b.Name+"是否记得上次在哪个岗位碰面",a,b);
                // Only the respondent checks their own history before answering.
                string reply=Link(b,a).LastMeeting;
                if(reply==t.LastMeeting)
                {
                    t.Recognized=Link(b,a).Recognized=true;
                    Log("相认",a.Name+"与"+b.Name+"对上了细节 · "+reply,a,b);
                }
                else
                {
                    t.Longing+=12;
                    Log("陌生",a.Name+"等不到"+b.Name+"的答案，决定重新认识对方",a);
                }
            }
        }
        static int Pull(Tie t,bool owed)
        {
            int comfort=t.Attachment/2+t.Longing/2+(t.Recognized ? 14 : 0);
            int caution=t.Rivalry/2+t.Strain/2+(t.Caught ? 32 : 0);
            return t.Intuition+Math.Min(30,Math.Max(-45,comfort-(owed ? caution/3 : caution)));
        }
        void AfterHours()
        {
            foreach(var a in cast)
            {
                var s=lives[a];
                var focus=cast.Where(x=>x!=a && Link(a,x).Latest!=null)
                    .OrderByDescending(x=>Link(a,x).Weight).FirstOrDefault();
                if(focus!=null && a.Left>0)
                {
                    var t=Link(a,focus);
                    // Only a worker sharing the same visible shift can feel displaced.
                    var j=jobs[a]; var k=jobs[focus];
                    if(!j.Quiet && !k.Quiet && j.Host==k.Host && j.Host!=a && j.Host!=focus &&
                        t.Attachment>=10 && attendance[Day].ContainsKey(a.Id) && attendance[Day].ContainsKey(focus.Id))
                    {
                        t.Rivalry+=a.Temper.Caution/4;
                        Log("吃味",a.Name+"与"+focus.Name+"都去帮"+j.Host.Name+"，却惦记着自己的缺口",a);
                    }
                }
                Evolve(a);
                if(natural) Consider(a);
                if(Day!=7) continue;
                if(natural) trace.Add("轮末|"+Day+"|"+a.Name+" · "+(Anchor(a) ? "留存" : "中断")+" · "+(achieved.Contains(a) ? "已使用" : "未使用"));
                else trace.Add("回望|"+Day+"|"+a.Name+" · "+(Anchor(a) ? "符合留存条件" : achieved.Contains(a) ? "有机会，未留存" : "未达成例外，无机会")+" · 累计转折 "+s.Changes);
                foreach(var b in cast.Where(x=>x!=a))
                {
                    var t=Link(a,b);
                    Log("牵挂",a.Name+" · "+b.Name+" · 依恋 "+t.Attachment+"，想念 "+t.Longing+
                        "，介意 "+t.Rivalry+"，感激 "+t.Gratitude+"，受伤 "+t.Hurt+"，愧疚 "+t.Guilt+
                        "，下次接邀倾向 "+Pull(t,false),a);
                }
            }
        }
        void Evolve(Citizen a)
        {
            var s=lives[a];
            if(s.TurningDay>0 && Day-s.TurningDay<2) return;
            foreach(var b in cast.Where(x=>x!=a).OrderByDescending(x=>Link(a,x).Weight))
            {
                var t=Link(a,b);
                bool wound=t.Strain>=22 || (t.Caught && t.Strain>0);
                bool amend=t.Broken>0 && t.Guilt>=28 && t.Gratitude>=12;
                bool recover=Changed(a) && !s.Repair && t.Received>=2 && t.Gratitude>t.Hurt && !t.Caught;
                bool retreat=Changed(a) && s.Repair && !t.Recognized && t.Longing>=12 && t.Sent>0 && t.Received==0;
                if(!wound && !amend && !recover && !retreat) continue;
                bool repair=!wound && !retreat;
                if(Changed(a) && s.Repair==repair) continue;
                if(natural && (wound || retreat))
                    Scene(a,b,TurningPoint.Abandonment,25,true,true,"不再把自己的安排交给对方");
                s.TurningDay=Day; s.Changes++; s.Repair=repair;
                string reason=wound ? (t.Caught ? "先前听到的说辞出现矛盾" : "把工作交出去却落了空") : retreat ? "单方面记得，付出也没有回音" :
                    recover ? "接连得到帮助，愿意再试一次" : "失约后仍惦记着旧情";
                Log("转折",a.Name+" · "+b.Name+" · "+reason+" · "+(repair ? releases[Motif(a)] :
                    "重新抓紧自己的事，"+needs[Motif(a)]),a);
                foreach(var tie in s.Bonds.Values) tie.Strain=tie.Broken=tie.Sent=tie.Received=0;
                return;
            }
        }
    }
}
