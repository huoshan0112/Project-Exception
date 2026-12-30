using System;
using System.IO;
using System.Linq;
using ProjectException;

static class VoiceTests
{
    public static VoiceBook Load()
    {
        return new VoiceBook(id=>File.ReadAllText(Path.Combine(
            Environment.GetEnvironmentVariable("EXCEPTION_VOICES"),id+".txt")));
    }
    public static void Run(Action<string,bool> check)
    {
        var book=Load();
        check("126 unique authored performances",book.All.Select(x=>x.Line).Distinct().Count()==126 &&
            book.All.All(x=>x.Gesture.Length>0));
        foreach(var id in VoiceBook.Cast)
        foreach(Cue cue in Enum.GetValues(typeof(Cue)))
        foreach(Bond bond in Enum.GetValues(typeof(Bond)))
            if(book.Get(id,cue,bond).Speaker!=id) throw new Exception("Voice mismatch");
        bool refused=false;
        try {new VoiceBook(id=>"Lead|New|抬头|你好\nLead|New|坐下|再见");}
        catch(FormatException) {refused=true;}
        check("duplicate lines rejected",refused);
        refused=false;
        try {new VoiceBook(id=>"Found|Close|摇头|等我");}
        catch(FormatException) {refused=true;}
        check("missing voices rejected",refused);
    }
}
