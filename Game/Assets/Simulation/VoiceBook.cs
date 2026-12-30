using System;
using System.Linq;
using System.Collections.Generic;

namespace ProjectException
{
    public enum Cue { Lead, Check, Blocked, Broken, Found, Refuse }
    public enum Bond { New, Close, Wary }

    public sealed class Performance
    {
        public readonly string Speaker, Gesture, Line;
        public readonly Cue Context;
        public readonly Bond Relationship;
        internal Performance(string speaker,Cue context,Bond bond,string gesture,string line)
        {
            Speaker=speaker;
            Context=context;
            Relationship=bond;
            Gesture=gesture;
            Line=line;
        }
    }

    // Adapter supplies UTF8 text (in Unity use Resources.Load<TextAsset>("Voices/"+id).text).
    // Lines are presentation only; they never commit a fact or accept an agreement.
    public sealed class VoiceBook
    {
        public static readonly IList<string> Cast=Array.AsReadOnly(
            new[]{"luo","liang","ji","shen","xu","tang","lu"});
        readonly Dictionary<string,Performance> rows=new Dictionary<string,Performance>();
        public IEnumerable<Performance> All { get { return rows.Values.OrderBy(x=>x.Speaker,StringComparer.Ordinal)
            .ThenBy(x=>x.Context).ThenBy(x=>x.Relationship); } }

        public VoiceBook(Func<string,string> read)
        {
            foreach(var id in Cast)
            {
                var lines=read(id).TrimStart('\uFEFF').Split('\n');
                foreach(var raw in lines)
                {
                    if(String.IsNullOrWhiteSpace(raw)) continue;
                    var cells=raw.Split('|').Select(x=>x.Trim()).ToArray();
                    if(cells.Length!=4 || cells.Any(String.IsNullOrWhiteSpace) ||
                       !Enum.IsDefined(typeof(Cue),cells[0]) || !Enum.IsDefined(typeof(Bond),cells[1]))
                        throw new FormatException(id+" malformed: "+raw);
                    var cue=(Cue)Enum.Parse(typeof(Cue),cells[0]);
                    var bond=(Bond)Enum.Parse(typeof(Bond),cells[1]);
                    string key=id+"/"+cue+"/"+bond;
                    if(rows.ContainsKey(key)) throw new FormatException("Duplicate "+key);
                    rows.Add(key,new Performance(id,cue,bond,cells[2],cells[3]));
                }
                foreach(Cue cue in Enum.GetValues(typeof(Cue)))
                foreach(Bond bond in Enum.GetValues(typeof(Bond)))
                    if(!rows.ContainsKey(id+"/"+cue+"/"+bond)) throw new FormatException("Missing "+id+"/"+cue+"/"+bond);
            }
        }

        public Performance Get(string id,Cue cue,Bond bond) { return rows[id+"/"+cue+"/"+bond]; }
    }
}
