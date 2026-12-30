using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        // Independent seven-day fixture, sharing the cast, biography reactions and ledger.
        public sealed partial class Campaign
        {
            sealed class Letter
            {
                internal Citizen Sender, To;
                internal int Sent, Due, Claim, Slot, Weight;
                internal bool Future, Checked, Closed, Masked;
                internal WorkSlot Receipt;
                internal bool Served { get { return Receipt!=null; } }
                internal bool Secondary { get { return Served && Receipt.Second==this; } }
                internal bool CanInvestigate(int today) { return Served && !Checked && Receipt.Date<today; }
                internal string Purpose { get { return Future ? Sender.Goal.Finish : Sender.Goal.Prepare; } }
                internal Skill Need { get { return Future ? Sender.Goal.Last : Sender.Goal.First; } }
            }
            // A board appointment consumes one shift, even when two letters share it.
            sealed class WorkSlot
            {
                internal readonly int Date;
                internal readonly Citizen Worker;
                internal readonly Letter First,Second;
                internal int Units { get { return Second==null?2:1; } }
                internal WorkSlot(int day,Letter first,Letter second)
                {
                    Date=day; Worker=first.To; First=first; Second=second;
                }
                internal bool Matches(Letter l)
                {
                    return l.Closed && l.Receipt==this && l.Slot==Date && l.To==Worker && l.Sent<Date;
                }
                internal bool Valid()
                {
                    return Matches(First) && (Second==null || (Matches(Second) &&
                        First.Sender!=Second.Sender && First.Need==Second.Need));
                }
            }
            readonly List<WorkSlot> ledger=new List<WorkSlot>();
            void Settle(Letter first,Errand job)
            {
                Letter second;
                joint.TryGetValue(first,out second);
                if(job.State!=ErrandState.Done || job.Worker!=first.To.Id || job.Owner!=first.Sender.Id ||
                   job.Skill!=first.Need.ToString() || first.Served || !first.Closed || first.Slot!=Day ||
                   first.Sent>=Day || ledger.Any(x=>x.Worker==first.To && x.Date==Day) ||
                   (second!=null && (second.Served || !second.Closed || second.Slot!=0 || second.Sent>=Day ||
                   second.To!=first.To || first.Sender==second.Sender || first.Need!=second.Need)))
                    throw new InvalidOperationException("invalid shift");
                var receipt=new WorkSlot(Day,first,second);
                ledger.Add(receipt);
                first.Receipt=receipt;
                if(second!=null) { second.Slot=Day; second.Receipt=receipt; }
            }
            readonly CivicWeek w;
            readonly List<Letter> letters=new List<Letter>();
            readonly List<string> log=new List<string>();
            readonly Dictionary<Citizen,int> stored=new Dictionary<Citizen,int>();

            readonly Dictionary<string,int> debts=new Dictionary<string,int>();
            readonly string candid, quiet;
            bool acted;
            public Campaign(string omitHistory=null,string candidActor=null,string lowerDrive=null,IEnumerable<string> roster=null)
            {
                w=new CivicWeek(roster??VoiceBook.Cast) { personal=true, omitted=omitHistory };
                foreach(var id in new[]{omitHistory,candidActor,lowerDrive})
                    if(id!=null && !plans.ContainsKey(id)) throw new ArgumentException();
                candid=candidActor; quiet=lowerDrive;
                foreach(var a in w.cast) { stored[a]=0; }
            }
            public int Day { get { return w.Day; } }
            public IEnumerable<string> Trace { get { return log.AsReadOnly(); } }
            public int Completed { get { return w.cast.Count(a=>a.Left==0); } }
            public int Lies { get; private set; }
            public int Exposed { get; private set; }
            public int Used { get; private set; }
            public int Investigations { get; private set; }
            public int Concealed { get; private set; }
            public int Informed { get; private set; }
            public int Parallel { get; private set; }
            public int Ahead { get; private set; }
            public int Longest { get; private set; }
            public int Peak { get; private set; }
            public int Trust(string observer,string subject) { return w.Trust(observer,subject); }
            public int Progress(string id) { return w.Find(id).Done; }
            void Note(string msg) { log.Add("D"+Day+" "+msg); }
            int Drive(Citizen a)
            {
                int baseValue=a.Id==quiet?10:a.Goal.Drive+w.Conviction(a);
                return !w.cycles || !w.Changed(a) ? baseValue :
                    Math.Max(5,Math.Min(100,baseValue+(w.lives[a].Repair?-18:15)));
            }
            int Honesty(Citizen a) { return a.Id==candid ? 100 : a.Temper.Candor; }
            int Gap(Citizen a,bool future)
            {
                return future ? a.Goal.Total-Math.Max(a.Goal.Gate,a.Done)-stored[a] : Math.Max(0,a.Goal.Gate-a.Done);
            }
            int Owes(Citizen a,Citizen b)
            {
                int amount; debts.TryGetValue(a.Id+"/"+b.Id,out amount); return amount;
            }
            void Credit(Citizen a,Citizen b)
            {
                if(Owes(b,a)>0) debts[b.Id+"/"+a.Id]--;
                else debts[a.Id+"/"+b.Id]=Owes(a,b)+1;
            }
            bool Reserved(Citizen a,int slot) { return letters.Any(l=>!l.Closed && l.To==a && l.Slot==slot); }
            int Due(Citizen a,bool future)
            {
                // Public project calendar. The final work needs enough days after preparation.
                return future ? 7 : Math.Max(1,7-(a.Goal.Total-a.Goal.Gate+1)/2);
            }
            Letter Propose(Citizen a,bool future)
            {
                int gap=Gap(a,future);
                var pending=letters.Where(x=>x.Sender==a && x.Future==future && !x.Closed).ToArray();
                if(gap<=pending.Length*2) return null;
                int urge=Drive(a)+gap*5+w.Impulse(a,a,false)/2;
                if(future && a.Preparing && urge+a.Habit.Relay<150) return null;
                var need=future?a.Goal.Last:a.Goal.First;
                var candidates=w.cast.Where(b=>a!=b && b.Goal.Specialty==need &&
                    !pending.Any(x=>x.To==b) && !letters.Any(x=>x.Sender==a && x.To==b && x.Sent==Day));
                var target=candidates.OrderByDescending(b=>Feeling(a,b)-AnticipatedRefusal(a,b)+w.Seek(a,b)+w.Trust(a,b)+w.Familiar(a,b)
                    -letters.Count(x=>x.Sender==a && x.To==b && (x.Slot==0 || x.Secondary))*24
                    -letters.Count(x=>x.Sender==a && x.To==b && !x.Closed)*18)
                    .ThenBy(b=>b.Id,StringComparer.Ordinal).FirstOrDefault();
                if(target==null || urge<48 || (!future && Day>=Due(a,false))) return null;
                int due=Due(a,future);
                // A useful specialist may still be too risky. Delay optional solicitations
                // when this observer expects a debt trap and still has time to work alone.
                if(a.Story.Bio!=null && due>Day+1 && w.Appraisal(a,target)<0)
                {
                    int riskOfDebt=-w.Appraisal(a,target)+a.Temper.Caution/4+Owes(a,target)*10;
                    int benefit=gap*3+Math.Max(0,Day+gap-due)*6+w.Familiar(a,target);
                    if(riskOfDebt>benefit)
                    {
                        Note(a.Name+" 暂缓求助"+target.Name+" · "+w.views[a].Read(target.Id,Day).Label+
                            "，先保留自己办事的余地");
                        return null;
                    }
                }
                // An actor knows their own history of being challenged, never the other ledger.
                int risk=letters.Count(x=>x.Sender==a && x.Checked && x.Claim!=x.Due)*30;
                int resistance=letters.Count(x=>x.Sender==a && x.To==target && (x.Slot==0 || x.Secondary))*6;
                int pressure=urge+resistance-Forecast(a,target)+Math.Max(0,Day+gap-due)*4;
                bool bluff=due>Day+1 && pressure>Honesty(a)*2+a.Temper.Caution/2+risk;
                var l=new Letter { Sender=a, To=target, Future=future, Sent=Day, Due=due, Claim=bluff?Day+1:due };
                // Omit the beneficiary when competition for a scarce specialist is costly.
                l.Masked=!bluff && future && a.Preparing && Honesty(a)<Drive(a) &&
                    (w.cast.Count(x=>x.Goal.Specialty==need)==1 || resistance>0) && Honesty(a)<60;
                if(l.Masked) Concealed++;
                if(bluff) Lies++;
                letters.Add(l);
                if(w.GrowthEnabled && (w.Link(a,target).Caught || w.Link(a,target).Hurt>0 || w.Link(a,target).Revealed>0))
                {
                    bool conceal=bluff || l.Masked;
                    int stake=Math.Min(30,14+resistance+risk/3+Math.Max(0,Day+gap-due));
                    w.Scene(a,target,conceal?TurningPoint.Truth:TurningPoint.Trust,stake,true,conceal,
                        conceal?"在合作受挫后仍选择隐瞒":"冒着再次被拒绝的风险说明实情");
                }
                if(w.cycles) Record(a,target,l.Masked?"只报工种 "+need:l.Purpose,"声称期限 "+l.Claim);
                Note(a.Name+" → "+target.Name+" 约办「"+l.Purpose+"」"+(a.Preparing && future?"（提前铺路）":"")+
                    (l.Masked?"〔只报工种，隐去用途〕":"")+"，称第"+l.Claim+"日截止"+(bluff?"〔实际第"+due+"日〕":""));
                return l;
            }
            void Check(Letter l,string source,bool voluntary=false)
            {
                if(l.Checked) return;
                l.Checked=true;
                if(w.cycles) Reaction(l,voluntary);
                bool honest=l.Due==l.Claim;
                if(l.To.Story.Bio!=null) w.Notice(l.To,l.Sender,honest?Sign.Verified:Sign.Inflated);
                if(!honest) Exposed++;
                l.To.Mind.Observe("reliability/"+l.Sender.Id,honest,Day,9);
                Note(source+"，"+l.To.Name+"核实"+l.Sender.Name+(honest?"所言属实":"虚报期限")+(honest?"":"并向发信人质问")+"，信任 "+w.Trust(l.To,l.Sender));
            }
            int Value(Letter l,int slot)
            {
                var b=l.To; var a=l.Sender;
                int trust=w.Trust(b,a);
                int urgency=(l.Checked?l.Due:l.Claim)<=slot ? 30 : 0;
                int cost=b.Left==0?0:Drive(b)/2+Math.Max(0,b.Left-(8-slot))*3;
                if(b.Story.Bio!=null) cost=Math.Max(cost,w.PersonalPull(b)/2);
                int leverage=Owes(b,a)*27+((b.Left>0 && b.Need==a.Goal.Specialty)?18:0);
                // A private task cannot trigger empathy for a purpose the recipient never saw.
                int affinity=l.Masked ? 8-b.Temper.Caution/3 : w.Impulse(b,a,false)/2;
                if(l.Masked) affinity+=w.Appraisal(b,a);
                return b.Temper.Solidarity+trust-55+Feeling(b,a)+urgency+affinity+
                    w.Familiar(b,a)+leverage-cost-(l.Checked && l.Claim!=l.Due ? 28:0);
            }
            void Book()
            {
                foreach(var a in w.cast)
                {
                    var first=Propose(a,false);
                    var last=Propose(a,true);
                    if(first!=null && last!=null) Parallel++;
                }
                foreach(var b in w.cast)
                {
                    var inbox=letters.Where(l=>l.To==b && l.Sent==Day).ToList();
                    if(w.cycles) FollowUp(b,inbox);
                    foreach(var l in inbox)
                        if(l.Claim==Day+1 && b.Temper.Caution-w.Appraisal(b,l.Sender)>w.Trust(b,l.Sender)+12 &&
                            !letters.Any(x=>x.To==b && x.Sent==Day && x.Checked))
                            Check(l,"用去今日一次事前核验",true);
                    for(int slot=Day+1;slot<=7 && inbox.Count>0;slot++)
                    {
                        if(Reserved(b,slot)) continue;
                        var pick=inbox.Where(l=>slot<=Math.Max(Day+1,l.Checked?l.Due:l.Claim))
                            .OrderByDescending(l=>Value(l,slot)).ThenBy(l=>l.Sender.Id,StringComparer.Ordinal).FirstOrDefault();
                        if(pick==null || Value(pick,slot)<=0) break;
                        pick.Slot=slot; pick.Weight=Value(pick,slot);
                        Longest=Math.Max(Longest,slot-Day);
                        Note(b.Name+" 预留第"+slot+"日给"+pick.Sender.Name+"，净意愿 "+pick.Weight+
                            (Owes(b,pick.Sender)>0?"，有旧人情":"")+
                            (b.Left>0 && b.Need==pick.Sender.Goal.Specialty?"，对方也能帮到自己":""));
                        inbox.Remove(pick);
                    }
                    foreach(var l in inbox)
                    {
                        l.Closed=true;
                        if(w.cycles) { w.Link(l.Sender,b).Refused++; Record(b,l.Sender,"拒绝","没有预约"); }
                        Note(b.Name+" 未接"+l.Sender.Name+"的请求，意愿不足或排期冲突");
                    }
                }
                if(w.cycles) { Convene(); Reflect(); }
                Peak=Math.Max(Peak,w.cast.Max(a=>letters.Count(l=>l.Sender==a && !l.Closed)));
            }
            // A public register gives dates, never motives. One player action per planning window.
            public sealed class Notice
            {
                public readonly string Sender,Recipient,Work;
                public readonly int Claim,Registered,Sent;
                internal Notice(string a,string b,string work,int claim,int registered,int sent)
                { Sender=a; Recipient=b; Work=work; Claim=claim; Registered=registered; Sent=sent; }
            }
            public IEnumerable<Notice> Notices()
            {
                return letters.Where(l=>!l.Closed).Select(l=>new Notice(l.Sender.Id,l.To.Id,
                    l.Masked?l.Need.ToString():l.Purpose,l.Claim,l.Due,l.Sent)).ToArray();
            }
            public bool ShowRegister(string sender,string recipient,int sent=-1)
            {
                if(!started || acted || Day>=7) return false;
                var l=letters.FirstOrDefault(x=>!x.Closed && !x.Checked && x.Sender.Id==sender && x.To.Id==recipient && (sent<0 || x.Sent==sent));
                if(l==null) return false;
                Check(l,"玩家递交登记表");
                acted=true; return true;
            }
            public bool Assist(string id,bool future=false)
            {
                if(!started || acted || Day>=7 || !plans.ContainsKey(id)) return false;
                var a=w.Find(id);
                if(Gap(a,future)==0) return false;
                acted=true;
                if(w.cycles) w.Log("玩家协助",future?a.Goal.Finish:a.Goal.Prepare,a);
                Note("玩家协助"+a.Name+"「"+(future?a.Goal.Finish:a.Goal.Prepare)+"」");
                Apply(a,future,1); return true;
            }
            void Apply(Citizen a,bool future,int amount)
            {
                int n=Math.Min(amount,Gap(a,future));
                if(future && a.Preparing)
                {
                    stored[a]+=n;
                    if(n>0) { Ahead++; Note(a.Name+" 留存后续材料 "+n+"，准备尚未完成"); }
                    return;
                }
                a.Done+=n;
                if(!a.Preparing && stored[a]>0)
                {
                    Note(a.Name+" 启用提前备好的 "+stored[a]+" 份材料");
                    a.Done+=stored[a]; stored[a]=0;
                }
                if(n>0 && a.Left==0) Note(a.Name+" 完成「"+a.Goal.Finish+"」");
            }
            public Campaign Begin()
            {
                if(started) throw new InvalidOperationException();
                started=true;
                foreach(var a in w.cast) Note(a.Name+" · "+(w.omitted==a.Id?"旧事反应关闭":a.Story.Need)+" · "+a.Goal.Prepare+" → "+a.Goal.Finish);
                if(w.cycles) Wake();
                if(city!=null) OpenDistrict();
                Book(); return this;
            }
            bool started;
            public void NextDay() { NextDay(null); }
            internal void NextDay(ShiftBook book)
            {
                w.activeBook=book;
                try { SettleDay(); } finally { w.activeBook=null; }
            }
            void SettleDay()
            {
                if(!started || Day>=7) throw new InvalidOperationException();
                w.Day++; acted=false;
                var busy=new HashSet<Citizen>(w.cast.Where(w.Away));
                foreach(var l in letters.Where(x=>!x.Closed && x.Slot==Day && w.Away(x.To)))
                {
                    l.Closed=true;
                    Note(l.To.Name+" 未到班，释放预约");
                    w.Log("缺席","未等到"+l.To.Name,l.Sender);
                }
                if(w.cycles) ResolveOffers();
                var board=new ErrandBoard();
                foreach(var b in w.cast) board.Register(new ShiftWorker(b.Id,b.Goal.Specialty.ToString(),1,60));
                var shifts=new Dictionary<Letter,Errand>();
                foreach(var l in letters.Where(x=>!x.Closed && x.Slot==Day))
                {
                    var a=l.Sender; var b=l.To;
                    l.Closed=true;
                    if(Gap(a,l.Future)<=2*shifts.Keys.Count(k=>k.Sender==a && k.Future==l.Future)) { Note(a.Name+" 撤销已补齐的工作，释放"+b.Name); continue; }
                    if(l.Checked && l.Claim!=l.Due && Value(l,Day)<=0)
                    { Note(b.Name+" 得知真实期限后退出，"+a.Name+"需另找人"); continue; }
                    if(!busy.Add(b)) throw new InvalidOperationException("overbooked");
                    shifts.Add(l,board.Appointment(a.Id,l.Need.ToString(),b.Id));
                }
                board.Tick(); board.Tick();
                foreach(var l in letters.Where(x=>shifts.ContainsKey(x)))
                {
                    var a=l.Sender; var b=l.To;
                    w.LocalWork(b);
                    Settle(l,shifts[l]);
                    if(w.cycles) Deliver(l);
                    if(l.Masked) Note(b.Name+" 接受只列工种的任务，交件时才知道用途");
                    if(l.Claim!=l.Due) { if(l.Checked) Informed++; else Used++; }
                    Note(b.Name+" 为"+a.Name+" 办「"+l.Purpose+"」"+(l.Claim==l.Due?"":l.Checked?"，知情仍帮忙":"，尚未识破虚报")+
                        (b.Left>0?"，放下自己的「"+b.Task+"」":""));
                    Apply(a,l.Future,l.Receipt.Units);
                    if(joint.ContainsKey(l)) Share(l);
                    Credit(a,b);
                    a.Mind.Observe("reliability/"+b.Id,true,Day,9);
                    if(!l.Checked && (l.Masked || b.Temper.Caution>=50)) Check(l,"交件时对照存根");
                }
                // Follow-up investigation competes with working on one's own project.
                foreach(var b in w.cast.Where(x=>!busy.Contains(x)))
                {
                    var suspect=letters.Where(x=>x.CanInvestigate(Day) && x.To==b &&
                        x.Claim<=x.Slot && letters.Any(y=>y.Sender==x.Sender && y.To==b && y.Sent>=x.Slot))
                        .OrderBy(x=>x.Slot).FirstOrDefault();
                    if(suspect==null) continue;
                    int doubt=b.Temper.Caution-w.Appraisal(b,suspect.Sender)+Day*5+55-w.Trust(b,suspect.Sender);
                    if(b.Left>0 && doubt<Drive(b)) continue;
                    w.LocalWork(b);
                    Investigations++;
                    busy.Add(b);
                    Check(suspect,"又收到同一人的请求，"+b.Name+"花一天回查旧单",true);
                }
                foreach(var a in w.cast.Where(x=>!busy.Contains(x)))
                {
                    if(w.TakeTime(a,Drive(a))) busy.Add(a);
                }
                foreach(var a in w.cast.Where(x=>!busy.Contains(x) && x.Left>0))
                {
                    w.LocalWork(a);
                    if(w.cycles) w.Log("自办",a.Task,a);
                    Note(a.Name+" 自办「"+a.Task+"」");
                    Apply(a,!a.Preparing,a.Need==a.Goal.Specialty?2:1);
                }
                foreach(var l in letters.Where(x=>!x.Closed && Gap(x.Sender,x.Future)==0))
                { l.Closed=true; Note(l.Sender.Name+" 提前撤回第"+l.Slot+"日预约，通知"+l.To.Name); }
                if(city!=null) Evening();
                if(w.cycles) Reflect();
                if(Day<7) Book();
            }
            internal bool Consistent()
            {
                return w.cast.All(a=>a.Done>=0 && a.Left>=0 && stored[a]>=0 &&
                    stored[a]<=a.Goal.Total-Math.Max(a.Done,a.Goal.Gate) && (a.Preparing || stored[a]==0)) &&
                    letters.All(l=>l.Closed || (l.Slot>Day && l.Slot<=7)) &&
                    letters.Where(l=>!l.Closed).GroupBy(l=>new {l.To,l.Slot}).All(g=>g.Count()==1) &&
                    ledger.All(x=>x.Date>=1 && x.Date<=Day && x.Valid()) &&
                    ledger.GroupBy(x=>new {x.Worker,x.Date}).All(g=>g.Count()==1) &&
                    letters.Count(l=>l.Served)==ledger.Sum(x=>x.Second==null?1:2) &&
                    letters.Where(l=>l.Served).All(l=>ledger.Contains(l.Receipt) &&
                        (l.Receipt.First==l || l.Secondary));
            }
            public string Result()
            {
                return String.Join("，",w.cast.Select(a=>a.Name+" "+a.Done+"/"+a.Goal.Total))+
                    " | 完成 "+Completed+"，虚报 "+Lies+"，识破 "+Exposed+"，不知情出工 "+Used+
                    "，知情仍出工 "+Informed+"，双线发信 "+Parallel+"，最长预约 "+Longest+" 天，提前备料 "+Ahead+"，事后调查 "+Investigations+"，隐去用途 "+Concealed;
            }
        }
    }
}
