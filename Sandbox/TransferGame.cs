using System;
using System.Linq;
using ProjectException;

static class TransferGame
{
    public static void Play(string[] script)
    {
        Console.WriteLine("旧站调度实验   /   六个余座，另有你的工作席。18:00 发车。");
        Console.WriteLine("看人 list   查票 check   看侧门 camera   回拨 call   召回 recall   让席 seat");
        Console.WriteLine("问接班 ask   登记返程 book   等一分钟 wait   到发车 leave   看结局 end   重开 restart   退出 quit");
        var t=new Transfer();
        int input=0;
        bool proof=false;
        while(t.Minute<30)
        {
            Console.WriteLine("{0:00}:{1:00}   {2}   {3}   {4}",(1060+t.Minute)/60,(1060+t.Minute)%60,
                t.Departed?"已发车":"候车 "+t.Waiting.Count()+" 人",
                t.SeatGiven?"已让席":"保留工作席",t.ReturnMinute>0?"返程已登记":t.Driver?"司机同意":"尚无接班");
            string cmd=script.Length>0 ? (input<script.Length ? script[input++] : "end") : Console.ReadLine();
            if(cmd==null) return;
            cmd=cmd.Trim().ToLowerInvariant();
            bool ok=true;
            switch(cmd)
            {
                case "quit": return;
                case "restart": t=new Transfer(); proof=false; continue;
                case "list":
                    Console.WriteLine(t.Departed ? "乘车编号 "+String.Join(" ",t.Aboard) : "候车编号 "+String.Join(" ",t.Waiting));
                    continue;
                case "check":
                    Console.WriteLine("已发票号 1 至 6。");
                    if(t.Minute>=2 && !(t.Departed ? t.Aboard : t.Waiting).Contains(1))
                    { proof=true; Console.WriteLine("1 号不在名单上。"); }
                    break;
                case "camera":
                    Console.WriteLine(t.Minute<2 ? "侧门没有动静。" : t.Minute<5 ? "1 号走出了侧门。" : "1 号离开过，7 号从后门进来。");
                    proof|=t.Minute>=2; break;
                case "call":
                    Console.WriteLine(t.Minute<2 ? "1 号就在这里。" :
                        (t.Collected || (t.Departed ? t.Aboard : t.Waiting).Contains(1)) ? "1 号已经归队。" :
                        "1 号说他去了另一条队伍找人。值班员确认他要找的人已经上车。");
                    proof|=t.Minute>=2; break;
                case "recall": ok=proof && t.Recall(); break;
                case "seat": ok=t.UseSeat(); break;
                case "ask":
                    ok=t.Ask(proof);
                    Console.WriteLine(ok?"接班司机同意补接，请登记返程。":"请先核实缺席票号，并检查是否还有接班时间。");
                    break;
                case "book":
                    int at=Math.Max(25,t.Minute+2);
                    ok=proof && t.Book(1,at);
                    if(ok) Console.WriteLine("登记成功，18:{0:00} 补接 1 号。",at-20);
                    break;
                case "leave": if(t.Departed) { ok=false; break; } t.Advance(20-t.Minute); continue;
                case "wait": break;
                case "end": t.Advance(30-t.Minute); continue;
                default: ok=false; break;
            }
            if(ok) t.Advance(1);
            else
            {
                if(script.Length>0) throw new ArgumentException("Rejected at "+t.Minute+": "+cmd);
                Console.WriteLine("未执行。检查时间、证据、席位与接班状态。");
            }
        }
        Console.WriteLine("次日回电   /   "+(t.Collected?"接班人按时接到了 1 号。":t.Support?"全员到齐。":"站里安置了 "+String.Join(" ",t.Missing)+" 号，对方不愿背书。"));
        Console.WriteLine(t.PlayerAboard?"你按时过河。":"你走了检修通道，错过晚间查档。");
    }
}
