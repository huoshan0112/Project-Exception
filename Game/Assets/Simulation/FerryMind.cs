using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;

namespace ProjectException
{
    // Bounded language for a single dispatch fixture. Unknown speech never creates evidence.
    public enum FerrySpeech { Clarify, Ask, ReportAbsent, ReportPresent, Check, Count, Why }

    public static class FerryDialogue
    {
        public static FerrySpeech Parse(string input)
        {
            if (String.IsNullOrWhiteSpace(input) || input.Length > 80) return FerrySpeech.Clarify;
            string s = Regex.Replace(input, @"\s+", "").TrimEnd('。','!','！');
            if (Regex.IsMatch(s, @"^(?:一|1|１)号(?:乘客|持票人)?(?:在|不在|没来|还在|走了|到齐了)(?:吗|么)[?？]?$"))
                return FerrySpeech.Ask;
            if (Regex.IsMatch(s, @"^(?:为什么|怎么回事|你怎么知道的)[?？]?$")) return FerrySpeech.Why;
            string claim = @"^(?:我(?:看到|看见|听说))?(?:一|1|１)号(?:乘客|持票人)?";
            if (Regex.IsMatch(s, claim+@"(?:不在|不见了|离开了|走了|没来|下车了)$")) return FerrySpeech.ReportAbsent;
            if (Regex.IsMatch(s, claim+@"(?:还在|在这儿|回来了|在车上)$")) return FerrySpeech.ReportPresent;
            if (Regex.IsMatch(s, @"^(?:请|帮我|麻烦你)?(?:核对|查|核)(?:一下)?(?:票号|车票|名单)$")) return FerrySpeech.Check;
            if (Regex.IsMatch(s, @"^(?:请|帮我)?(?:清点|数)(?:一下)?(?:人数|人)$")) return FerrySpeech.Count;
            return FerrySpeech.Clarify;
        }
    }

    public enum FerryNote { RumorAbsent, RumorPresent, Request, Baseline, Delta, Missing, Present,
                            Sent, Refused, Accepted, Booked, Collected }

    public sealed class FerryMemory
    {
        public readonly int Round, Minute;
        public readonly FerryNote Kind;
        public readonly string Source, Detail;
        internal FerryMemory(int round,int minute,FerryNote kind,string source,string detail)
        {
            Round=round;
            Minute=minute;
            Kind=kind;
            Source=source;
            Detail=detail;
        }
    }

    public sealed class FerryMind
    {
        readonly List<FerryMemory> current = new List<FerryMemory>();
        readonly FerryMemory[] previous;
        public IEnumerable<FerryMemory> Now { get { return current.AsReadOnly(); } }
        public IEnumerable<FerryMemory> Past { get { return Array.AsReadOnly(previous); } }

        internal FerryMind(FerryMind retained)
        {
            previous=retained==null ? new FerryMemory[0] : retained.Now.ToArray();
        }
        internal void Remember(FerryMemory entry) { current.Add(entry); }
        internal bool Has(FerryNote kind) { return current.Any(x=>x.Kind==kind); }
        internal FerryMemory Evidence
        {
            get { return current.LastOrDefault(x=>x.Kind==FerryNote.Missing ||
                x.Kind==FerryNote.Present || x.Kind==FerryNote.Collected); }
        }
        public bool ConfirmedMissing { get { return Evidence!=null && Evidence.Kind==FerryNote.Missing; } }
        internal bool RequestForwarded
        {
            get
            {
                int sent=current.FindLastIndex(x=>x.Kind==FerryNote.Sent);
                return sent>=0 && sent>current.FindLastIndex(x=>x.Kind==FerryNote.Request ||
                    x.Kind==FerryNote.RumorPresent || x.Kind==FerryNote.RumorAbsent);
            }
        }
        internal bool SentLatest
        {
            get { return Evidence!=null && current.Skip(current.IndexOf(Evidence)+1).Any(x=>x.Kind==FerryNote.Sent); }
        }
        internal bool AnticipatesRisk { get { return previous.Any(x=>x.Kind==FerryNote.Missing); } }
        internal bool Pending
        {
            get
            {
                var e=Evidence;
                return current.Skip(e==null ? 0 : current.IndexOf(e)+1).Any(x=>
                    x.Kind==FerryNote.RumorAbsent || x.Kind==FerryNote.RumorPresent || x.Kind==FerryNote.Request);
            }
        }
    }
}
