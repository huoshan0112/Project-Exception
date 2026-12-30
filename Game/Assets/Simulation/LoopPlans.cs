using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        public sealed partial class Campaign
        {
            readonly bool powersEnabled=true, emotions=true, secondOrder=true, arrange=true;
            Campaign(CivicWeek world,bool abilities,bool affects,bool forecast,bool convene)
            {
                w=world; powersEnabled=abilities; emotions=affects; secondOrder=forecast; arrange=convene;
                foreach(var a in w.cast) stored.Add(a,0);
            }
            public static Campaign Loop(bool abilities=true,bool affects=true,bool forecast=true,bool convene=true)
            {
                return new Campaign(Cycles(),abilities,affects,forecast,convene);
            }
            public Campaign Return()
            {
                if(!w.cycles || Day!=7) throw new InvalidOperationException();
                var next=new Campaign(w.Returning(),powersEnabled,emotions,secondOrder,arrange);
                foreach(var key in intentions)
                    if(Awake(key.Split('/')[0])) next.scrutiny.Add(key);
                if(city!=null) next.city=new District {Counters=city.Counters,Changes=city.Changes,Magic=city.Magic};
                if(game!=null) next.game=game.Fresh();
                return next;
            }
            public int Round { get { return w.cast.First().Mind.Round; } }
            public bool Awake(string id) { return w.Eligible(id); }
            public int Memories(string id) { return w.Recalled(id).Count(); }
            public int Deals { get; private set; }
            public int Calls { get; private set; }
            public int Borrowed { get; private set; }
            public int Reconsidered { get; private set; }
            public int Returns { get; private set; }
            public int Turns { get; private set; }
            public int UsedBySelf { get; private set; }
            int traceCursor;
            internal bool ValidUse()
            {
                return scrutiny.All(x=>w.Find(x.Split('/')[0]).Previous.Count>0) && spent.All(x=>w.Eligible(x.Id)) && TargetUses<=Borrowed &&
                    joint.All(k=>k.Key.Served && k.Value.Served && k.Key.To==k.Value.To &&
                    k.Key.Sender!=k.Value.Sender && k.Key.Need==k.Value.Need);
            }
            readonly HashSet<string> scrutiny=new HashSet<string>();
            readonly HashSet<string> intentions=new HashSet<string>();
            public int FollowUps { get; private set; }
            void ResolveToCheck()
            {
                foreach(var a in w.cast)
                {
                    var other=w.cast.Where(x=>x!=a && w.Link(a,x).Caught)
                        .OrderByDescending(x=>w.Link(a,x).Hurt).ThenBy(x=>x.Id,StringComparer.Ordinal).FirstOrDefault();
                    if(other==null) continue;
                    var t=w.Link(a,other);
                    if(t.Hurt+t.Fear<=t.Gratitude || a.Left==0 && t.Hurt<35) continue;
                    intentions.Add(a.Id+"/"+other.Id);
                    string plan=a.Name+" 下次接到"+other.Name+"的请求，要先核对原表";
                    Note("私下打算 · "+plan);
                    w.Log("私下打算",plan,a);
                }
            }
            void FollowUp(Citizen b,List<Letter> inbox)
            {
                var target=inbox.Where(l=>scrutiny.Contains(b.Id+"/"+l.Sender.Id))
                    .OrderBy(l=>l.Claim).FirstOrDefault();
                if(target==null) return;
                FollowUps++;
                scrutiny.Remove(b.Id+"/"+target.Sender.Id);
                Check(target,"依照亲历优先复核",true);
            }
            void Wake()
            {
                foreach(var a in w.cast)
                {
                    if(a.Previous.Count==0) continue;
                    Returns++;
                    Note(a.Name+" 记得 "+w.minds[a].Open.Count+" 轮，个人记录 "+a.Previous.Count+" 条，例外仍需重觉醒");
                }
            }
            void Record(Citizen a,Citizen b,string work,string text,ExchangeKind kind=ExchangeKind.Other)
            {
                w.ObserveExchange(a,b,kind);
                w.Log("交涉",a.Name+" → "+b.Name+" · "+work+" · "+text,a,b);
            }
            int Feeling(Citizen a,Citizen b)
            {
                if(!w.cycles || !emotions) return 0;
                var t=w.Link(a,b);
                return Math.Min(36,Math.Max(-50,Pull(t,Owes(a,b)>0)+(t.Gratitude+t.Guilt-t.Hurt-t.Fear)/3));
            }
            int AnticipatedRefusal(Citizen a,Citizen b)
            {
                if(!w.cycles || !secondOrder) return 0;
                var t=w.Link(a,b);
                // A repeated confrontation costs more than a routine scheduling refusal.
                return Math.Min(90,Math.Max(0,-t.Reputation)+18*t.Revealed);
            }
            int Forecast(Citizen a,Citizen b)
            {
                if(!w.cycles || !secondOrder) return 0;
                var t=w.Link(a,b);
                // My model of how you see me, from confrontations and replies I witnessed.
                int estimate=t.Reputation;
                int penalty=AnticipatedRefusal(a,b);
                if(penalty>0)
                {
                    Reconsidered++;
                    Note(a.Name+" 估计"+b.Name+"对自己评价 "+estimate+"，虚报门槛提高 "+penalty);
                }
                return penalty;
            }
            void Reaction(Letter l,bool voluntary)
            {
                var a=l.Sender; var b=l.To;
                if(l.Claim==l.Due)
                {
                    if(w.GrowthEnabled && voluntary)
                    {
                        var tie=w.Link(b,a);
                        bool risk=tie.Caught || tie.Hurt>0 || l.Served;
                        tie.Respect+=risk?12:4;
                        w.Scene(b,a,TurningPoint.Truth,risk?25:16,true,false,"核对后确认对方这次没有虚报");
                    }
                    w.Log("验真",a.Name+"的登记期限相符",b);
                    return;
                }
                var hurt=w.Link(b,a); var shame=w.Link(a,b);
                hurt.Hurt+=l.Served?39:21; hurt.Fear+=9; hurt.Caught=true;
                hurt.Strain+=l.Served?32:0; hurt.Rivalry+=13;
                shame.Revealed++; shame.Guilt+=l.Served?32:16; shame.Broken++;
                Record(b,a,"对质","真实期限 "+l.Due,ExchangeKind.Confront);
                w.Scene(b,a,TurningPoint.Truth,l.Served?30:22,true,true,"拿出原表质问对方");
                w.Scene(a,b,TurningPoint.Promise,24,false,true,"被对方当面追问期限");
            }
            void Deliver(Letter l)
            {
                var a=l.Sender; var b=l.To;
                var t=w.Link(a,b); var u=w.Link(b,a);
                if(a.Story.Bio!=null) w.Notice(a,b,Sign.Paid);
                t.Gratitude+=20; t.Attachment+=12; t.Respect+=10; t.Received++; t.Accepted++;
                u.Sent++; u.Attachment+=12; u.Delivered++;
                if(b.Left>0) u.Longing+=9;
                bool knew=l.Checked && l.Due!=l.Claim;
                if(knew) { t.Guilt+=22; u.Respect+=12; }
                t.Latest=u.Latest=b.Name+"替"+a.Name+"办"+l.Purpose;
                Record(b,a,l.Purpose,knew?"知道对方虚报仍赴约":"按约出工");
                bool costly=b.Left>0 && b.Left>=(7-Day);
                w.Scene(b,a,knew?TurningPoint.Trust:costly?TurningPoint.Sacrifice:TurningPoint.Promise,
                    knew?30:costly?27:16,true,false,knew?"明知虚报仍然帮忙":"腾出自己的时段赴约");
                w.Scene(a,b,TurningPoint.Trust,22,false,false,"收到了提前准备的材料");
            }
            void Reflect()
            {
                foreach(var a in w.cast)
                {
                    if(emotions && w.minds[a].Today.Count>0) w.Evolve(a);
                    w.Consider(a);
                }
                foreach(var line in w.trace.Skip(traceCursor))
                {
                    string kind=line.Split('|')[0];
                    if(kind=="转折" || kind=="成长") Turns++;
                    if(kind=="联想" || kind=="取舍" || kind=="私事" || (w.cast[0].Story.Bio!=null && (kind=="初见" || kind=="改观" || kind=="补证")))
                        Note(kind+" · "+line.Substring(line.LastIndexOf('|')+1));
                    if(kind=="成长" || kind=="变式" || kind=="转折" || kind=="觉醒" || kind=="唤回" || kind=="释怀" || kind=="放弃觉醒")
                        Note(kind+" · "+line.Substring(line.LastIndexOf('|')+1));
                }
                traceCursor=w.trace.Count;
                if(Day==7) ResolveToCheck();
                if(Day==7) Note("下轮留存 ["+String.Join("、",w.cast.Where(w.Anchor).Select(x=>x.Name))+"]");
            }
            sealed class Offer
            {
                internal Letter Bid,Existing;
                internal bool Fixed,Warned;
                internal Citizen Invited;
            }
            readonly List<Offer> offers=new List<Offer>();
            public IEnumerable<string> Challenges()
            {
                return offers.Select(o=>o.Bid.Sender.Id).ToArray();
            }
            public bool Protect(string initiator)
            {
                var o=offers.FirstOrDefault(x=>x.Bid.Sender.Id==initiator);
                if(acted || o==null || Day>=7) return false;
                acted=true; o.Fixed=true;
                Note("玩家为"+o.Existing.Sender.Name+"保留原约，阻止"+o.Bid.Sender.Name+"调班");
                Record(o.Bid.Sender,o.Existing.Sender,"原约","玩家见证不改期");
                return true;
            }
            // A rejected proposal can be reopened by convening a public exchange.
            // Only a voluntary signal, or an actual prior encounter, can name a prospective ally.
            readonly Dictionary<Citizen,string> advertised=new Dictionary<Citizen,string>();
            public int Targeted { get; private set; }
            public int Warnings { get; private set; }
            public int TargetUses { get; private set; }
            Offer resolving;
            void Announce()
            {
                foreach(var v in w.cast.Where(x=>w.CanUse(x) && !advertised.ContainsKey(x)))
                {
                    if(!powersEnabled || w.Guarded(v) || v.Temper.Solidarity+v.Temper.Candor<v.Temper.Caution+25) continue;
                    advertised[v]=powers[w.Motif(v)];
                    Note(v.Name+" 主动公开能提供「"+advertised[v]+"」协助");
                    w.Log("公告",v.Name+"愿提供"+advertised[v],w.cast.ToArray());
                }
            }
            void Recruit(Offer o)
            {
                var a=o.Bid.Sender;
                var b=o.Bid.To;
                // Estimate from published capability and my own relationships, never current willingness.
                var candidates=w.cast.Where(x=>x!=a && (advertised.ContainsKey(x) || w.Link(a,x).SawUse));
                var target=candidates.Select(x=>new {Actor=x,
                    Score=Fit(x,o)+Feeling(a,x)+w.Familiar(a,x)-Forecast(a,x)-Owes(a,x)*8})
                    .OrderByDescending(x=>x.Score).ThenBy(x=>x.Actor.Id,StringComparer.Ordinal).FirstOrDefault();
                if(target==null || target.Score<=0) return;
                o.Invited=target.Actor;
                Targeted++;
                Note(a.Name+" 看中"+o.Invited.Name+"的「"+powers[w.Motif(o.Invited)]+"」，"+
                    (advertised.ContainsKey(o.Invited)?"据公开招募":"凭亲历试探，未知本轮是否觉醒")+
                    "，想借"+b.Name+"的时段，报称第"+o.Bid.Claim+"日截止");
                Record(a,o.Invited,"请托","报称第"+o.Bid.Claim+"日截止");
            }
            int Fit(Citizen v,Offer o)
            {
                switch(v.Story.Trigger)
                {
                    case Reflex.Include: return 48;
                    case Reflex.Witness: return 32;
                    case Reflex.Control: return 22;
                    case Reflex.Consent: return o.Existing.Sender==v ? 30 : -100;
                    default: return o.Bid.Claim!=o.Bid.Due ? -100 : 16;
                }
            }
            public IEnumerable<string> Invitations()
            {
                return offers.Where(o=>o.Invited!=null).Select(o=>o.Bid.Sender.Id+" "+o.Invited.Id+" "+o.Bid.Claim+" "+o.Bid.Due).ToArray();
            }
            public bool Warn(string sender)
            {
                var o=offers.FirstOrDefault(x=>x.Invited!=null && x.Bid.Sender.Id==sender);
                if(acted || o==null || o.Bid.Claim==o.Bid.Due || o.Invited==o.Bid.To && o.Bid.Checked) return false;
                var a=o.Bid.Sender; var v=o.Invited;
                acted=true; Warnings++; o.Warned=true;
                if(v==o.Bid.To) Check(o.Bid,"玩家递交原表");
                else
                {
                    v.Mind.Observe("reliability/"+a.Id,false,Day,9);
                    var t=w.Link(v,a);
                    t.Hurt+=22; t.Caught=true; t.Strain+=12;
                    w.Link(a,v).Revealed++;
                    Record(v,a,"质问请托期限","原登记第"+o.Bid.Due+"日",ExchangeKind.DeadlineChallenge);
                    w.Scene(v,a,TurningPoint.Truth,22,true,true,"看到原表后追问借用例外的人");
                }
                Note("玩家向"+v.Name+"出示原表，"+a.Name+"实际期限为第"+o.Bid.Due+"日");
                return true;
            }
            void Convene()
            {
                offers.Clear();
                if(!arrange) return;
                Announce();
                foreach(var bid in letters.Where(x=>x.Sent==Day && x.Closed && x.Slot==0)
                    .OrderByDescending(x=>Drive(x.Sender)+Gap(x.Sender,x.Future)))
                {
                    var a=bid.Sender; var b=bid.To;
                    var current=letters.FirstOrDefault(x=>!x.Closed && x.To==b && x.Slot==Day+1);
                    if(current==null || current.Sender==a || offers.Any(o=>o.Bid.Sender==a || o.Bid.To==b)) continue;
                    int motive=Drive(a)+Gap(a,bid.Future)*4-Feeling(a,current.Sender)-Forecast(a,b);
                    if(motive<a.Temper.Caution/2+24) continue;
                    // Compare tomorrow's disputed time with public vacancies. No access to anyone's private bid scores.
                    if(w.Has(a,Reflex.Control) && Will(a,a))
                    {
                        int next=Enumerable.Range(Day+2,6-Day).FirstOrDefault(d=>!Reserved(b,d) && d<=bid.Due);
                        int cost=next==0?100:(next-Day-1)*10;
                        int conflict=10+AnticipatedRefusal(a,b)+Math.Max(0,Feeling(a,current.Sender));
                        Invoke(a,a,"推演争位代价 "+conflict+"，另约代价 "+cost);
                        if(next!=0 && cost<conflict)
                        {
                            Note(a.Name+" 决定等空档，不争明日时段");
                            continue;
                        }
                    }
                    offers.Add(new Offer { Bid=bid, Existing=current });
                    Recruit(offers.Last());
                    Calls++;
                    Note(a.Name+" 主动召集换班会，争取"+b.Name+"给"+current.Sender.Name+"的第"+current.Slot+"日时段");
                    w.Log("邀约",a.Name+"提议借用"+b.Name+"的时段",a,b,current.Sender);
                }
            }
            readonly HashSet<Citizen> spent=new HashSet<Citizen>();
            bool Will(Citizen owner,Citizen seeker)
            {
                if(!powersEnabled || !w.CanUse(owner) || spent.Contains(owner)) return false;
                if(owner==seeker) return true;
                int score=owner.Temper.Solidarity+Feeling(owner,seeker)+w.Trust(owner,seeker)-55+
                    (owner.Need==seeker.Goal.Specialty?18:0)+Owes(owner,seeker)*16;
                if(resolving!=null && resolving.Invited==owner)
                {
                    if(resolving.Warned) score-=owner.Temper.Caution;
                    else if(resolving.Bid.Claim<=Day) score+=12;
                }
                return score>=owner.Temper.Caution/2+(w.Guarded(owner)?20:0);
            }
            void Invoke(Citizen owner,Citizen seeker,string effect)
            {
                if(!spent.Add(owner) || !w.CanUse(owner)) throw new InvalidOperationException("invalid use");
                if(resolving!=null && resolving.Invited==owner) TargetUses++;
                string power=powers[w.Motif(owner)];
                if(owner==seeker) UsedBySelf++;
                else { Borrowed++; w.Link(seeker,owner).SawUse=true; Credit(seeker,owner); }
                Note(seeker.Name+(owner==seeker?" 自用":" 借助"+owner.Name)+"「"+power+"」"+effect);
                Record(owner,seeker,power,effect);
            }
            // A specialist has two units. Even coordinated service never creates a third.
            readonly Dictionary<Letter,Letter> joint=new Dictionary<Letter,Letter>();
            public int Coordinated { get; private set; }
            public int Deferred { get; private set; }
            public int Declines { get; private set; }
            Citizen Respond(Citizen seeker,Reflex ability)
            {
                if(!powersEnabled) return null;
                foreach(var holder in w.cast.Where(x=>w.Has(x,ability) && w.CanUse(x) && !spent.Contains(x)))
                {
                    if(Will(holder,seeker)) return holder;
                    Declines++; // silent, no identity or ability is reported to the asker
                }
                return null;
            }
            bool Alternative(Offer o,int later)
            {
                var bid=o.Bid; var old=o.Existing;
                var a=bid.Sender; var b=bid.To; var c=old.Sender;
                if(Value(bid,Day)<=0 || (bid.Checked && bid.Due!=bid.Claim && w.Trust(b,a)<30)) return false;
                bool acceptsHalf=Gap(c,old.Future)==1 || c.Temper.Solidarity+Feeling(c,a)+
                    (c.Need==a.Goal.Specialty?15:0)>=Drive(c)/2;
                int before=Gap(a,bid.Future);
                var adviser=Respond(a,Reflex.Control);
                if(adviser!=null && later>0 && later<=bid.Due)
                {
                    // Compare public dates, not the other party's hidden utility.
                    int wait=Math.Min(2,before)*10-3*(later-Day);
                    int split=Math.Min(1,before)*10;
                    Invoke(adviser,a,"测算等候 "+wait+"、合办 "+split);
                    if(wait>=split && Value(bid,later)>0)
                    {
                        bid.Slot=later; bid.Closed=false; Deferred++;
                        Longest=Math.Max(Longest,later-bid.Sent);
                        Record(a,b,"改约","自愿等待至 "+later);
                        Note(a.Name+" 放弃插队，另约"+b.Name+"第"+later+"天");
                        return true;
                    }
                }
                // The owner can delegate one registered handover to a consenting substitute.
                if(w.Has(c,Reflex.Consent) && Will(c,a) && w.Trust(c,a)>=55 && Value(old,Day)>0)
                {
                    var proxy=w.cast.Where(x=>x!=b && x!=a && x!=c && x.Goal.Specialty==old.Need &&
                        !w.Away(x) && !Reserved(x,Day) && w.Trust(c,x)>=55 && w.Trust(x,c)>=55 &&
                        x.Temper.Solidarity+Feeling(x,c)>=Drive(x)/2).FirstOrDefault();
                    if(proxy!=null)
                    {
                        Invoke(c,a,"由"+proxy.Name+"自愿代办原约");
                        old.To=proxy; old.Checked=false; bid.Slot=Day; bid.Closed=false; Deals++;
                        Record(c,proxy,"代理签收",old.Purpose);
                        return true;
                    }
                }
                if(!acceptsHalf || (old.Checked && old.Claim!=old.Due && Value(old,Day)<=0)) return false;
                // Either align two participants or order two ready handovers when one only needs a half shift.
                var lead=Respond(a,Reflex.Include);
                bool simultaneous=lead!=null;
                if(!simultaneous && (before==1 || Gap(c,old.Future)==1))
                    lead=Respond(a,Reflex.Witness);
                if(lead==null) return false;
                Invoke(lead,a,simultaneous?"三方同意同步办理，各用一份工时":"先交只差一份的工作，再交另一份");
                joint.Add(old,bid);
                Coordinated++;
                Record(a,c,"共用时段",b.Name+"各办一份");
                Note(b.Name+" 原定只帮"+c.Name+"，现在与"+a.Name+"共享时段");
                return true;
            }
            void Share(Letter old)
            {
                var l=joint[old];
                if(!l.Secondary || l.Receipt!=old.Receipt) throw new InvalidOperationException("missing share");
                Note(l.To.Name+" 同一时段另为"+l.Sender.Name+"办理一份「"+l.Purpose+"」");
                Deliver(l);
                if(l.Claim!=l.Due) { if(l.Checked) Informed++; else Used++; }
                Apply(l.Sender,l.Future,l.Receipt.Units);
                Credit(l.Sender,l.To);
                l.Sender.Mind.Observe("reliability/"+l.To.Id,true,Day,9);
                if(!l.Checked && (l.Masked || l.To.Temper.Caution>=50)) Check(l,"合办后核对");
            }
            void ResolveOffers()
            {
                spent.Clear(); joint.Clear();
                foreach(var o in offers)
                {
                    resolving=o;
                    var old=o.Existing; var bid=o.Bid;
                    var a=bid.Sender; var b=bid.To; var c=old.Sender;
                    if(o.Fixed || old.Closed || Gap(a,bid.Future)==0 || Gap(c,old.Future)==0) continue;
                    if(o.Invited!=null && !Will(o.Invited,a))
                        Note(o.Invited.Name+" 未答应"+a.Name+"的定向请托");
                    // The organizer publishes a question, not a command to a hidden power.
                    foreach(var v in w.cast.Where(x=>Will(x,a)))
                    {
                        var role=v.Story.Trigger;
                        if(role==Reflex.Recount && (!old.Checked || !bid.Checked))
                        {
                            int count=new[]{old,bid}.Count(x=>x.Claim!=x.Due);
                            Invoke(v,a,"核对两笔登记，期限不符共 "+count+" 笔");
                            if(count>0) { Check(old,"会上逐笔核实"); Check(bid,"会上逐笔核实"); }
                            break;
                        }
                        if(role==Reflex.Edit && v!=a && v!=b && v!=c && !old.Checked)
                        {
                            Invoke(v,a,"提供公开申报时的原始期限，交当事人核对");
                            Check(old,"旁观记录与登记对照"); break;
                        }
                    }
                    int later=Enumerable.Range(Day+1,7-Day).FirstOrDefault(d=>d<=old.Due && !Reserved(b,d));
                    int priority=Value(bid,Day)-Value(old,Day);
                    if(bid.Checked && bid.Claim!=bid.Due && Value(bid,Day)<=0) continue;
                    bool exposed=old.Checked && old.Due!=old.Claim;
                    bool willing=exposed || (later>0 && c.Temper.Solidarity+Feeling(c,a)>=Drive(c)/2+8*(later-Day));
                    if(!willing || Value(bid,Day)<=0 || (!exposed && priority< -25))
                    {
                        if(Alternative(o,later)) continue;
                        Note("换班未成，"+b.Name+"与"+c.Name+"保留原约");
                        w.Link(a,b).Refused++;
                        continue;
                    }
                    if(!exposed && priority<0)
                    {
                        var first=w.cast.FirstOrDefault(x=>w.Has(x,Reflex.Witness) && Will(x,a));
                        if(first==null) { Alternative(o,later); continue; }
                        Invoke(first,a,"两项都已同意交接，调整先后");
                    }
                    if(exposed) old.Closed=true; else { old.Slot=later; Longest=Math.Max(Longest,later-old.Sent); }
                    bid.Slot=Day; bid.Closed=false;
                    Deals++;
                    Note(a.Name+" 争得"+b.Name+"，"+c.Name+(exposed?"的原约因虚报取消":"改至第"+later+"日"));
                    Record(a,c,"换班",exposed?"原约取消":"延至 "+later);
                    w.Link(c,a).Strain+=14; w.Link(c,a).Rivalry+=14;
                    w.Scene(c,a,TurningPoint.Abandonment,26,!exposed,true,"同意把自己的时段让给竞争者");
                }
                resolving=null; offers.Clear();
            }
        }
    }
}
