using System;
using System.Collections.Generic;
using System.Linq;
using System.Globalization;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        // id | reflex | biography | boundary | desire | alternative | candor,caution,solidarity |
        // sensitivity to promise, abandonment, sacrifice, trust, truth, loss.
        public const string DefaultProfiles=@"luo|Handoff|替同事答应了末班接驳，回来才知道没人去接|先把接手的人等来|希望有人敢把最后一班交给自己|留下可接手的余地|75,28,78|36,38,35,36,18,39
liang|Recount|班级总人数没错，漏登和重复登记各有一人|原始记录要有人逐项复核|想证明自己没有再漏掉一个人|允许别人复核自己的答案|95,74,70|23,40,25,26,40,38
ji|Consent|替沉默的人点了头，那人后来一直没有回来签字|宁愿付出代价也要拿到本人承诺|想听到对方亲口答应|兑现给对方的选择权|36,85,38|40,25,20,33,38,27
shen|Include|那天合照里有七个人，录音里只有六个人的声音|先给没被叫到的人留一个位置|想让最后一个落单的人跟上|给人拒绝合拍的余地|85,35,80|25,40,38,40,24,40
xu|Witness|一次让熟人先看伤，过后找不到人说明当时的轻重|越熟悉的人越要让别人看见过程|害怕被认为偏袒熟人|把责任交给第三人见证|96,80,65|29,39,35,25,38,38
tang|Edit|撤掉了当事人最后的停顿，成片里犹豫听起来像同意|要把原声找回来，也想自己决定剪法|想保住解释原声的权利|放弃替当事人决定说法|56,72,45|23,32,22,31,40,34
lu|Control|改了临场规则保住队伍，却让候补的人没再上场|想把最后一步留在自己手里|想由自己安排最后一步|把最后的选择留给别人|31,45,51|40,37,32,24,34,38";

        sealed class History
        {
            internal readonly string Id, Memory, Need, Desire, Alternative;
            internal readonly Reflex Trigger;
            [SinceR47] internal readonly Biography Bio;
            internal readonly int[] Traits, Sensitivity;

            static int[] Numbers(string source,int count,int max)
            {
                var values=source.Split(',').Select(x=>int.Parse(x.Trim(),NumberStyles.None,CultureInfo.InvariantCulture)).ToArray();
                if(values.Length!=count || values.Any(x=>x<0 || x>max)) throw new FormatException("profile range");
                return values;
            }
            internal History(string line)
            {
                var x=line.Split('|').Select(a=>a.Trim()).ToArray();
                if((x.Length!=8 && x.Length!=24) || x.Any(String.IsNullOrWhiteSpace) || !VoiceBook.Cast.Contains(x[0]) ||
                    !Enum.IsDefined(typeof(Reflex),x[1])) throw new FormatException("profile row");
                Id=x[0]; Trigger=(Reflex)Enum.Parse(typeof(Reflex),x[1]);
                Memory=x[2]; Need=x[3]; Desire=x[4]; Alternative=x[5];
                Traits=Numbers(x[6],3,100);
                Sensitivity=Numbers(x[7],6,40);
                if(x.Length==24) Bio=new Biography(x);
            }
            internal int Fit(TurningPoint theme) { return theme==TurningPoint.Ordinary?0:Sensitivity[(int)theme-1]; }
        }

        static Dictionary<string,History> Profiles(string text)
        {
            var result=new Dictionary<string,History>(StringComparer.Ordinal);
            foreach(string row in text.TrimStart('\uFEFF').Split('\n').Where(x=>!String.IsNullOrWhiteSpace(x) && !x.TrimStart().StartsWith("#",StringComparison.Ordinal)))
            {
                var story=new History(row);
                if(result.ContainsKey(story.Id)) throw new FormatException("duplicate profile "+story.Id);
                result.Add(story.Id,story);
            }
            if(result.Count!=VoiceBook.Cast.Count) throw new FormatException("incomplete profiles");
            ValidateCast(result.Values);
            return result;
        }
        static readonly Dictionary<string,History> defaults=Profiles(DefaultProfiles);

        static Disposition ProfileTemper(History story)
        {
            var t=story.Traits;
            return new Disposition(t[0],t[1],t[2],story.Bio==null?Disposition.Of(story.Id).Ability:Talent.None);
        }

        internal void Configure(string text)
        {
            if(Day!=0 || CurrentRound!=1) throw new InvalidOperationException("profiles at creation only");
            var data=Profiles(text);
            foreach(var a in cast)
            {
                a.Story=data[a.Id];
                if(a.Story.Bio!=null) Equip(a,data.Values);
                a.Temper=ProfileTemper(a.Story);
                if(perspectives) views[a]=new MotiveView(a.Id,1,revise,priors?Lens(a):new int[4],a.Story.Bio==null?null:a.Story.Bio.Echo);
            }
            minds.Clear();
            StartLives();
        }
    }
}
