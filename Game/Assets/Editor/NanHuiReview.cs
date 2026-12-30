using System;
using System.Linq;
using ProjectException;
using UnityEditor;
using UnityEngine;

// Isolated authoring preview. No scene edits, player access to private data or disk saves.
public static class NanHuiReview
{
    [MenuItem("Project Exception/南洄七人/推演三轮（含剧透）")]
    public static void Run()
    {
        var data=Resources.Load<TextAsset>("NanHuiV1");
        if(data==null) throw new InvalidOperationException("Missing NanHuiV1");
        var session=new GameSession(ScheduleMode.District,data.text);
        for(int round=1;round<=3;round++)
        {
            session.Advance(3*GameSession.Midnight);
            var restored=GameSession.Load(session.Save());
            session.Advance(GameSession.End);
            restored.Advance(GameSession.End);
            if(session.Save()!=restored.Save()) throw new InvalidOperationException("V1 continuation "+round);
            var trace=session.DecisionAudit().ToArray();
            for(int day=0;day<=7;day++)
            {
                var lines=trace.Where(x=>x.StartsWith("D"+day+" ",StringComparison.Ordinal)).ToArray();
                if(lines.Length>0) Debug.Log("南洄 · 第 "+round+" 轮 · D"+day+"\n"+String.Join("\n",lines));
            }
            if(round<3) session=session.NextRound();
        }
        Debug.Log("NANHUI_V1_OK");
    }
}
