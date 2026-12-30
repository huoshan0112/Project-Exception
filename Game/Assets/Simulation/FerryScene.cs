using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    // Scenario adapter for Transfer. A tick represents one minute at the same boarding gate.
    public sealed class FerryScene
    {
        enum Choice { Wait, Count, Check, Tell, Ask, Book, Confirm }
        readonly Transfer gate = new Transfer();
        readonly List<string> trace = new List<string>();
        readonly bool reliefConsent;
        readonly int round;
        readonly int? baseline;
        public FerryMind Clerk { get; private set; }
        public FerryMind Driver { get; private set; }
        public int? CountDelta { get; private set; }
        public IEnumerable<string> Trace { get { return trace.AsReadOnly(); } }
        public bool Support { get { return gate.Support; } }
        public bool Booked { get { return gate.ReturnMinute!=0; } }

        public FerryScene(bool consent) : this(consent,1,null,null) { }

        FerryScene(bool consent,int cycle,FerryMind clerk,FerryMind driver)
        {
            reliefConsent=consent;
            round=cycle;
            Clerk=new FerryMind(clerk);
            Driver=new FerryMind(driver);
            if (!Clerk.AnticipatesRisk)
            {
                baseline=gate.Waiting.Count();
                Record(Clerk,FerryNote.Baseline,"现场","清点开始，划定候车区");
            }
            else trace.Add("00 梁素琴 记得上轮漏接，预留核票时间");
        }

        public FerryScene Next(bool keepClerk,bool keepDriver)
        {
            if (gate.Minute!=30) throw new InvalidOperationException("Complete the dispatch before reset.");
            return new FerryScene(reliefConsent,round+1,keepClerk?Clerk:null,keepDriver?Driver:null);
        }

        void Record(FerryMind who,FerryNote kind,string source,string text)
        {
            who.Remember(new FerryMemory(round,gate.Minute,kind,source,text));
            trace.Add(gate.Minute.ToString("00")+(who==Clerk?" 梁素琴 ":" 罗建国 ")+text);
        }

        // The driver can request a roll call, but cannot see the clerk's evidence directly.
        public string TellDriver(string line)
        {
            if (gate.Minute==30) return "票根留着。今天这趟收车了。";
            var speech=FerryDialogue.Parse(line);
            if (speech==FerrySpeech.Clarify) return "慢点说。哪张票？";
            if (Driver.Has(FerryNote.Refused)) return "没人接这班。别跟人说我答应了，得另找车。";
            if (Driver.Has(FerryNote.Booked)) return "回程车约了。人接到以前，这张票我先留着。";
            if (Driver.Has(FerryNote.Accepted)) return "有人肯跑，时间还没敲定。";
            if (Driver.ConfirmedMissing) return gate.Minute>=28 ? "赶不上了。别让他在原地空等。"
                : "缺一号。我找人跑回程，等我电话。";
            if (speech==FerrySpeech.Ask || speech==FerrySpeech.Why || speech==FerrySpeech.Count)
            {
                if (Driver.Has(FerryNote.Present)) return "刚才对票的时候人在。";
                if (Driver.Has(FerryNote.Sent)) return "我托梁老师对票了，等她回话。";
                return Driver.AnticipatesRisk ? "上回我开走了，落下一个人。这回我得问清楚。"
                    : "我这儿只有发出去的票。人上没上，得问门口。";
            }
            if (Driver.Has(FerryNote.Sent) && !Driver.Has(FerryNote.Present))
                return "已经托人查了。别催她，催急了容易看漏。";
            Record(Driver,speech==FerrySpeech.ReportAbsent ? FerryNote.RumorAbsent :
                speech==FerrySpeech.ReportPresent ? FerryNote.RumorPresent : FerryNote.Request,"玩家",line);
            return "先别追车。票根收好，我叫梁老师对一遍。";
        }

        // Only the addressee hears the player's speech. Replies quote the time of observation.
        public string Say(string line)
        {
            if (gate.Minute==30) return "这班车已经封账了。";
            var speech=FerryDialogue.Parse(line);
            var evidence=Clerk.Evidence;
            switch(speech)
            {
                case FerrySpeech.ReportAbsent:
                case FerrySpeech.ReportPresent:
                case FerrySpeech.Check:
                    if(Clerk.ConfirmedMissing)
                        return Clerk.SentLatest ? "我已经跟司机说了，等他回音。" : "票已经核过了，我去告诉司机。";
                    Record(Clerk,speech==FerrySpeech.Check ? FerryNote.Request :
                        speech==FerrySpeech.ReportAbsent ? FerryNote.RumorAbsent : FerryNote.RumorPresent,
                        "玩家",line);
                    return gate.Minute>=26 ? "我去核票。现在才约接班，怕是来不及了。" : "我去核一下票，光数人可说不准。";
                case FerrySpeech.Count:
                    if(CountDelta.HasValue) return "前后人数差了 "+CountDelta+"。我可没说是同一批人。";
                    return baseline.HasValue && gate.Minute<5 ? "刚才划了范围，等人站稳了再比。" : "这回我要看票，一张一张看。";
                case FerrySpeech.Ask:
                case FerrySpeech.Why:
                    if(evidence!=null) return (evidence.Minute<20?"17:"+(40+evidence.Minute):"18:"+(evidence.Minute-20).ToString("00"))+" 核票时，一号"+(Clerk.ConfirmedMissing?"不在。":"还在。");
                    if(Clerk.Pending) return "你告诉我的事，我还没核过。";
                    if(Clerk.AnticipatesRisk) return "上次漏了一个。这回得重新看票。";
                    return "还没对票，光数人我答不了。";
                default: return "你是问一号在不在，还是想让我核对票号？";
            }
        }

        // Choose from personal observations and the public clock only.
        Choice PlanCheck(int minute)
        {
            if (Clerk.Pending) return Choice.Check;
            if (Clerk.ConfirmedMissing && !Clerk.SentLatest) return Choice.Tell;
            if (Clerk.Evidence!=null && Clerk.Evidence.Kind==FerryNote.Present &&
                Clerk.Now.Any(x=>x.Source=="罗建国") && !Clerk.SentLatest) return Choice.Tell;
            if (minute>=5 && Clerk.AnticipatesRisk &&
                (Clerk.Evidence==null || Clerk.Evidence.Minute<5)) return Choice.Check;
            if (minute>=5 && baseline.HasValue && !CountDelta.HasValue
                && (Clerk.Evidence==null || Clerk.Evidence.Minute<5)) return Choice.Count;
            return Choice.Wait;
        }

        Choice PlanReturn(int minute)
        {
            if (!Driver.ConfirmedMissing && ((Driver.Pending && !Driver.RequestForwarded)
                || (minute>=5 && Driver.AnticipatesRisk && !Driver.Has(FerryNote.Sent)))) return Choice.Confirm;
            if (!Driver.ConfirmedMissing || Driver.Has(FerryNote.Refused) || Driver.Has(FerryNote.Booked))
                return Choice.Wait;
            if (Driver.Has(FerryNote.Accepted)) return minute<30 ? Choice.Book : Choice.Wait;
            return minute<=28 ? Choice.Ask : Choice.Wait;
        }

        public void Advance(int until)
        {
            if (until<gate.Minute || until>30) throw new ArgumentOutOfRangeException("until");
            while(gate.Minute<until)
            {
                gate.Advance(1);
                int t=gate.Minute;
                // Both agents decide before either writes. A report can affect the next minute only.
                Choice clerk=PlanCheck(t), driver=PlanReturn(t);
                if(clerk==Choice.Count)
                {
                    CountDelta=gate.Waiting.Count()-baseline.Value;
                    Record(Clerk,FerryNote.Delta,"清点","候车区净变化 "+CountDelta);
                }
                if(clerk==Choice.Check)
                {
                    bool present=gate.Departed ? gate.Aboard.Contains(1) : gate.Waiting.Contains(1);
                    Record(Clerk,present?FerryNote.Present:FerryNote.Missing,"票册",
                        present?"现场有一号票":"核票发现缺一号");
                }
                if(clerk==Choice.Tell)
                {
                    Record(Clerk,FerryNote.Sent,"本人","向司机通报核票结果");
                    Record(Driver,Clerk.Evidence.Kind,"梁素琴",Clerk.ConfirmedMissing ?
                        "收到缺一号的核票结果" : "收到一号在场的核票结果");
                }
                if(driver==Choice.Confirm)
                {
                    Record(Driver,FerryNote.Sent,"本人","向门口请求核票");
                    if (!Clerk.ConfirmedMissing && !(clerk==Choice.Check && Clerk.Now.Any(x=>x.Source=="罗建国")))
                        Record(Clerk,FerryNote.Request,"罗建国","司机请求核对一号票");
                }
                if(driver==Choice.Ask)
                {
                    bool ok=gate.Ask(reliefConsent);
                    Record(Driver,ok?FerryNote.Accepted:FerryNote.Refused,"接班人",
                        ok?"请求接班，获同意":"请求接班，遭拒绝");
                }
                if(driver==Choice.Book)
                {
                    int at=Math.Max(21,t+1);
                    bool ok=gate.Book(1,at);
                    Record(Driver,ok?FerryNote.Booked:FerryNote.Refused,"调度台",
                        ok?"已预约第 "+at+" 分钟补接":"预约失败，停止重试");
                }
                if(t==30)
                {
                    if(gate.Collected) Record(Driver,FerryNote.Collected,"封账","已接到一号");
                    else if(gate.Missing.Contains(1))
                    {
                        Record(Clerk,FerryNote.Missing,"封账","封账确认一号落单");
                        Record(Driver,FerryNote.Missing,"封账","封账确认一号落单");
                    }
                }
            }
        }
    }
}
