using System;
using System.Linq;
using ProjectException;

static class TowerGame
{
    static void Help()
    {
        Console.WriteLine("目标：七日内持证登顶。每条有效行动用半天。");
        Console.WriteLine("archive 档案馆 | clinic 医院 | tower 白塔 | search 在档案馆领证或在医院核实");
        Console.WriteLine("power 塔或医院接电 | summit 持证在塔登顶 | swap 与路标换位 | aid 在医院救人");
        Console.WriteLine("deal 同地约顾言同行 | ask 委托林秋供电 | tip 向顾言报假线索 | expose 凭证据揭穿他");
        Console.WriteLine("wait 等半天 | skip 快进至第七天上午 | phone 手机 | help 帮助 | quit 退出");
        Console.WriteLine("顾言第 4 轮起可在第七天下午登顶。行动前可随时查看手机。");
    }

    static string Location(Place p)
    {
        return new[]{"隧道公交车","医院","档案馆","白塔"}[(int)p];
    }

    public static void Play(string[] script,bool debug)
    {
        var t=new Tower();
        Help();
        int index=0;
        foreach(var msg in t.Phone) Console.WriteLine(msg);
        while(t.End==Ending.Open)
        {
            Console.WriteLine("第 {0} 轮 · D{1} {2} · {3} | {4} | {5} | 同地 {6}",
                t.Round,t.Day,t.Tick%2==0?"上午":"下午",Location(t.Here),
                t.PowerOn?"有电":"无电",t.Owner=="you"?"持证":"未持证",t.Nearby);
            string line;
            if(script.Length>0)
            {
                if(index>=script.Length) break;
                line=script[index++];
                Console.WriteLine("> "+line);
            }
            else { Console.Write("> "); line=Console.ReadLine(); if(line==null) break; }
            string cmd=line.Trim().ToLowerInvariant();
            if(cmd=="quit") break;
            if(cmd=="help") { Help(); continue; }
            if(cmd=="phone")
            {
                Console.WriteLine("协议｜"+t.Contract+"，顾言同行"+(t.Allied?"已约定":"未约定"));
                Console.WriteLine("笔记｜"+(t.Verified?"已核实转交记录":"尚未取得原件或转交记录"));
                foreach(var msg in t.Phone) Console.WriteLine(msg);
                continue;
            }
            int times=cmd=="skip"?Math.Max(0,12-t.Tick):1;
            if(times==0) Console.WriteLine("已到最后一天，请逐步行动。");
            for(int i=0;i<times && t.End==Ending.Open;i++)
            {
                int start=t.Phone.Count(),round=t.Round,log=t.Audit.Count();
                if(!t.Step(cmd=="skip"?"wait":cmd))
                {
                    Console.WriteLine(t.Reason(cmd)+" 未消耗时间。");
                    if(script.Length>0) throw new ArgumentException("Rejected: "+cmd);
                    break;
                }
                if(debug) foreach(var item in t.Audit.Skip(log)) Console.WriteLine("  [AI] "+item);
                if(round!=t.Round)
                {
                    Console.WriteLine("末班钟响，无人登顶。你又在同一辆车上醒来。");
                    start=0;
                }
                foreach(var msg in t.Phone.Skip(start)) Console.WriteLine(msg);
            }
        }
    }
}
