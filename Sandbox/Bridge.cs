using System;
using System.Linq;
using ProjectException;

static class BridgeConsole
{
    static void Status(World w)
    {
        var g=w.Get("guard");
        Console.WriteLine("t={0}/10   守卫 HP {1}  站点 {2}  屏障 {3}   信使 HP {4}",
            w.Now,g.Health,g.Position,g.Shielded?"开":"关",w.Get("courier").Health);
        foreach(var t in w.Events)
            Console.WriteLine("  {0}  接触 {1}  截止 {2}  {3}",t.Carrier,t.Due,t.Deadline,t.State);
    }

    public static void Play(string[] script)
    {
        Console.WriteLine("夜桥 / t=10 结算后，守卫与信使都要活着，守卫必须在 3 号站点。");
        Console.WriteLine("每回合一条指令。wait 等待 | swap 守卫和箱子换位 | share 交换两人生命");
        Console.WriteLine("red 或 blue 延期三步 | off 或 on 关闭或开启屏障 | restart 重开 | quit 退出");
        World w=Bridge.Start();
        int index=0;
        while(true)
        {
            Status(w);
            if(w.Now==10)
            {
                Console.WriteLine(Bridge.Won(w) ? "WIN 夜班交接成功" : "LOSS 夜班交接失败");
                return;
            }
            string cmd;
            if (script.Length>0)
                cmd=index<script.Length ? script[index++] : "wait";
            else
            {
                Console.Write("> ");
                cmd=Console.ReadLine();
                if (cmd==null) return;
            }
            cmd=cmd.Trim().ToLowerInvariant();
            if (cmd=="quit") return;
            if (cmd=="restart") { w=Bridge.Start(); continue; }
            int lines=w.Log.Count();
            if(!Bridge.Act(w,cmd))
            {
                if(script.Length>0) throw new ArgumentException("Invalid command: "+cmd);
                Console.WriteLine("未生效。检查命令、角色状态与延期窗口，本回合未消耗。");
                continue;
            }
            w.Advance(1);
            foreach(string line in w.Log.Skip(lines)) Console.WriteLine(line);
        }
    }
}
