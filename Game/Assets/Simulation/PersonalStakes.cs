using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        // Candidate recollections for the fixture. Only the owner sees this text.
        enum Reflex { Handoff, Recount, Consent, Include, Witness, Edit, Control }
        sealed class History
        {
            internal readonly Reflex Trigger;
            internal readonly string Memory, Need;
            internal History(Reflex trigger,string memory,string need)
            { Trigger=trigger; Memory=memory; Need=need; }
        }
        static readonly Dictionary<string,History> histories=new Dictionary<string,History> {
            {"luo",new History(Reflex.Handoff,"替同事答应了末班接驳，回来才知道没人去接","先把接手的人等来")},
            {"liang",new History(Reflex.Recount,"班级总人数没错，漏登和重复登记各有一人","原始记录要有人逐项复核")},
            {"ji",new History(Reflex.Consent,"替沉默的人点了头，那人后来一直没有回来签字","宁愿付出代价也要拿到本人承诺")},
            {"shen",new History(Reflex.Include,"那天合照里有七个人，录音里只有六个人的声音","先给没被叫到的人留一个位置")},
            {"xu",new History(Reflex.Witness,"一次让熟人先看伤，过后找不到人说明当时的轻重","越熟悉的人越要让别人看见过程")},
            {"tang",new History(Reflex.Edit,"撤掉了当事人最后的停顿，成片里犹豫听起来像同意","要把原声找回来，也想自己决定剪法")},
            {"lu",new History(Reflex.Control,"改了临场规则保住队伍，却让候补的人没再上场","想把最后一步留在自己手里")}
        };
        bool personal;
        string omitted;
        public static CivicWeek Personal(string omit=null)
        {
            if(omit!=null && !plans.ContainsKey(omit)) throw new ArgumentException();
            return new CivicWeek { personal=true, omitted=omit };
        }
        bool Has(Citizen c,Reflex r) { return personal && c.Id!=omitted && histories[c.Id].Trigger==r; }

        // Only own evidence and the public project board are inputs.
        int Impulse(Citizen c,Citizen h,bool promise)
        {
            if(!personal || c.Id==omitted) return 0;
            bool own=c==h;
            bool close=Trust(c,h)>55 || Familiar(c,h)>0;
            bool hurt=c.Mind.Past.Concat(c.Mind.Now).Any(x=>x.Topic=="reliability/"+h.Id && !x.Value);
            switch(histories[c.Id].Trigger)
            {
                case Reflex.Handoff: return promise ? 36 : own ? -12 : h.Need==Skill.Transit ? 29 : 7;
                case Reflex.Recount: return h.Need==Skill.Records ? 32 : own ? 12 : -12;
                case Reflex.Consent: return promise ? 52 : own && c.Preparing ? 28 : -13;
                case Reflex.Include: return own ? -14 : hurt ? -45 : h.Preparing && !close ? 36 : 11;
                case Reflex.Witness: return own ? 15 : close && !Allied(c,h) ? -46 : 14;
                case Reflex.Edit: return own && c.Preparing ? 42 : h.Need==Skill.Witness ? 23 : -16;
                case Reflex.Control: return own ? 24 : h.Goal.Specialty==c.Goal.Last ? 34 : -21;
                default: return 0;
            }
        }
        // Who gets approached is a decision too. No access to the target's diary.
        int Seek(Citizen a,Citizen b)
        {
            if(!personal || a.Id==omitted) return 0;
            bool saidNo=a.Mind.Confidence("refused/"+b.Id,true,Day)>0;
            bool close=Familiar(a,b)>0 || Allied(a,b);
            switch(histories[a.Id].Trigger)
            {
                case Reflex.Handoff: return close ? 42 : b.Need==Skill.Transit ? 12 : 0;
                case Reflex.Recount: return b.Goal.Specialty==Skill.Records ? 28 : 0;
                case Reflex.Consent: return saidNo ? -100 : b.Goal.Specialty==Skill.Witness ? 40 : 0;
                case Reflex.Include: return b.Preparing && !close ? 40 : -8;
                case Reflex.Witness: return close ? -38 : 12;
                case Reflex.Edit: return b.Goal.Specialty==Skill.Witness ? 49 : 0;
                case Reflex.Control: return b.Goal.Specialty==a.Goal.Last ? 46 : -10;
                default: return 0;
            }
        }
        bool Boundary(Citizen c,Citizen h)
        {
            if(Has(c,Reflex.Handoff) && c.Mind.Now.Any(x=>x.Topic=="gift/"+h.Id && x.Value)
                && Trust(c,h)<55) return true;
            if(Has(c,Reflex.Include) && c.Mind.Now.Any(x=>x.Topic.StartsWith("reliability/") && !x.Value)
                && c.Left>0 && Pressure(c)>=0 && !h.Preparing) return true;
            if(Has(c,Reflex.Edit) && c.Preparing) return true;
            if(Has(c,Reflex.Witness) && Trust(c,h)>55 && !Allied(c,h) &&
                !circles.Any(g=>g.Contains(h) && g.Count>=2)) return true;
            return false;
        }
        sealed class Investment
        {
            internal Citizen Contact;
            internal int Start, Ask;
            internal bool Concealed, Served, Called;
        }
        readonly Dictionary<Citizen,Investment> aims=new Dictionary<Citizen,Investment>();
        void Prepare()
        {
            foreach(var a in cast)
            {
                var story=histories[a.Id];
                if(a.Id!=omitted) Log("往事",a.Name+" · "+story.Memory+"。"+story.Need,a);
                // Choose a partner for the bottleneck after the gate, including the
                // cost of missing today's shift. A day of help is never free.
                var candidates=cast.Where(b=>a!=b && Trust(a,b)>=40)
                    .Select(b=>new { Friend=b, Value=(b.Goal.Specialty==a.Goal.Last ? 38 : 0)
                        +Seek(a,b)/2+Units(a,b)*10+Familiar(a,b)+Trust(a,b)/3+Impulse(a,b,false)-Impulse(a,a,false)/2 })
                    .OrderByDescending(x=>x.Value);
                var best=candidates.FirstOrDefault();
                if(best==null || best.Value<40) { Log("独办",a.Name+"找不到值得先垫一班的人，保留自己的时间",a); continue; }
                var aim=new Investment { Contact=best.Friend, Start=Day,
                    Ask=Math.Min(6,Day+Math.Max(2,Horizon(a,a.Done)-Horizon(a,a.Goal.Gate))),
                    Concealed=!Has(a,Reflex.Consent) && a.Goal.Drive>a.Temper.Candor+12 };
                aims.Add(a,aim);
                Log("布局",a.Name+"准备先帮"+aim.Contact.Name+"，第 "+aim.Ask+" 天再争取对方帮助「"+a.Goal.Finish+"」"+
                    (aim.Concealed ? "。打算否认自己有交换目的" : "。先说清以后可能请对方帮忙"),a);
            }
        }
        void Invest()
        {
            foreach(var a in cast.Where(x=>aims.ContainsKey(x)))
            {
                var plan=aims[a];
                var b=plan.Contact;
                if(plan.Called || plan.Served) continue;
                if(Has(a,Reflex.Edit) && a.Preparing)
                {
                    Log("保留",a.Name+"要亲自找回原始录音，不把这一班交出去",a);
                    continue;
                }
                if(Day>=plan.Ask || b.Left==0 || Avoid(a,b) || jobs[a].Owed) continue;
                int stake=55+Units(a,b)*11+Impulse(a,b,false)+a.Goal.Drive/4;
                if(stake<=jobs[a].Score)
                {
                    Log("搁置",a.Name+"暂缓给"+b.Name+"垫班，先做「"+a.Task+"」。垫班 "+stake+" / 当前安排 "+jobs[a].Score,a);
                    continue;
                }
                if(Trust(b,a)<40 || (Has(b,Reflex.Witness) && Familiar(b,a)>0 && !Allied(a,b))) continue;
                jobs[a]=new Shift { Worker=a,Host=b,Gift=true,Score=stake,Why="提前到场帮忙" };
                Log("垫班",a.Name+"主动支援"+b.Name+(plan.Concealed ? "，明确说以后不会来讨人情" : "，说明日后可能请对方回帮"),a,b);
                if(plan.Concealed) Log("隐情",a.Name+"已有索取回报的安排，刻意隐瞒",a);
            }
        }
        bool Calling(Citizen h,Citizen c)
        {
            Investment p;
            return aims.TryGetValue(h,out p) && p.Contact==c && p.Served && !p.Called && Day>=p.Ask;
        }
        void Reconsider()
        {
            foreach(var a in cast.Where(x=>aims.ContainsKey(x)))
            {
                var plan=aims[a];
                if(plan.Called || a.Left==0) continue;
                var b=plan.Contact;
                if(plan.Served)
                {
                    if(Trust(a,b)<40)
                    {
                        plan.Called=true;
                        Log("放弃",a.Name+"不再指望"+b.Name+"回帮，已投入的班次无法收回",a);
                    }
                    continue;
                }
                if(Day<plan.Ask) continue;
                plan.Called=true;
                Log("改道",a.Name+"没能提前帮助"+b.Name+"，改为直接找人商量，不能索取人情",a);
            }
        }
        int RecallFavor(Citizen h,Citizen c)
        {
            var p=aims[h]; p.Called=true;
            if(perspectives) ResolveReturn(h,c);
            Log("回访",h.Name+"向"+c.Name+"提起第 "+p.Start+" 天垫过的班，请对方今日回帮",h,c);
            if(c.Mind.Confidence("gift/"+h.Id,true,Day)>0)
            {
                c.Mind.Observe("reliability/"+h.Id,false,Day,8);
                if(inner) Link(h,c).Revealed++;
                Learn(c,h,false);
                Notice(c,h,Sign.Reversal);
                Log("识破",c.Name+"记得"+h.Name+"说过不会来讨人情，信任降至 "+Trust(c,h),c);
                return 55-c.Temper.Caution;
            }
            Notice(c,h,Sign.CalledIn);
            return c.Temper.Solidarity/2+15;
        }
    }
}
