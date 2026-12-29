using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    public enum Clearance { Unknown, Safe, Hidden, Occupied, NoFloor }

    // A new selection, cancellation or restart invalidates previously queued UI callbacks.
    public sealed class Selection
    {
        public readonly string Command;
        internal Selection(string command) { Command=command; }
    }

    public sealed class BridgeSession
    {
        World world;
        readonly List<string> trace=new List<string>();
        public IList<string> Trace { get { return trace.AsReadOnly(); } }
        public IEnumerable<string> Log { get { return world.Log; } }
        public Selection Pending { get; private set; }
        public int Step { get { return world.Now; } }
        public bool End { get { return Step==10; } }
        public bool Won { get { return Bridge.Won(world); } }
        public Entity Guard { get { return world.Get("guard"); } }
        public Entity Courier { get { return world.Get("courier"); } }
        public Entity Box { get { return world.Get("box"); } }
        public IEnumerable<Ticket> Balls { get { return world.Events; } }
        public string Notice { get; private set; }

        public BridgeSession() { Restart(); }
        public void Restart()
        {
            world=Bridge.Start(); trace.Clear(); committed.Clear(); Pending=null;
            Notice="交班前保住两人，让守卫回到 3 号岗。";
        }
        public Selection Select(string command)
        {
            Pending=End || !Bridge.IsCommand(command) ? null : new Selection(command);
            return Pending;
        }
        public void Cancel() { Pending=null; }

        // Only accepted commands change this encounter. At most ten are needed to
        // reconstruct a private preview, even after arbitrarily many failed attempts.
        readonly List<string> committed=new List<string>();
        public BridgeSession Preview(Clearance observation)
        {
            if(Pending==null) return null;
            var future=new BridgeSession();
            foreach(string command in committed)
                if(!future.Confirm(future.Select(command),Clearance.Safe))
                    throw new InvalidOperationException("Bridge history diverged");
            future.Confirm(future.Select(Pending.Command),observation);
            return future;
        }

        public bool Confirm(Selection selection, Clearance observation)
        {
            if(selection==null || selection!=Pending || End) return false;
            Pending=null;
            string cmd=selection.Command;
            string attempt=Step+" "+cmd+" "+observation;
            if(cmd=="swap" && observation!=Clearance.Safe)
            {
                Notice=observation==Clearance.Hidden ? "目标被遮挡，请换个视角。" :
                    observation==Clearance.NoFloor ? "落点没有支撑。" :
                    observation==Clearance.Occupied ? "落点被占用，请先让开。" : "尚未检查落点。";
                trace.Add(attempt+" rejected");
                return false;
            }
            int before=world.Log.Count();
            if(!Bridge.Act(world,cmd))
            {
                Notice=cmd=="red" || cmd=="blue" ? "球已接触或计时员还有延期债务。" :
                    "行动不可用，请检查屏障和角色状态。";
                trace.Add(attempt+" rejected");
                return false;
            }
            committed.Add(cmd);
            world.Advance(1);
            trace.Add(attempt+" accepted");
            var lines=world.Log.Skip(before).ToArray();
            Notice=End ? (Won ? "交接成功" : !Guard.Alive ? "交接失败 · 守卫阵亡" : "交接失败 · 守卫未归岗") :
                lines.Any(l=>l.Contains("anomaly")) ? "僵持破裂，按原落点结算。" :
                lines.Any(l=>l.Contains("crack")) ? "出现裂纹，僵持还剩三步。" :
                lines.Any(l=>l.Contains("locked:")) ? "必达与拒绝相持，六步后按落点结算。" :
                cmd=="swap" ? "换位成功，球的落点保留在 3 号岗。" :
                cmd=="blue" || cmd=="red" ? "接触和截止同时延期三步。" : "已推进一步。";
            return true;
        }

        // Export the geometry observations as inputs. No machine paths or wall clock.
        public string[] Export()
        {
            return new[]{"bridge/1"}.Concat(trace).ToArray();
        }
        public static BridgeSession Replay(IEnumerable<string> rows)
        {
            var result=new BridgeSession();
            using(var e=rows.GetEnumerator())
            {
                if(!e.MoveNext() || e.Current!="bridge/1") throw new FormatException("Unknown replay version");
                while(e.MoveNext())
                {
                    var fields=(e.Current ?? "").Split(' ');
                    Clearance observation;
                    if(fields.Length!=4 || fields[0]!=result.Step.ToString() || result.End ||
                        !Enum.TryParse(fields[2],out observation) || !Enum.IsDefined(typeof(Clearance),observation)
                        || !Bridge.IsCommand(fields[1])) throw new FormatException("Invalid bridge input");
                    result.Confirm(result.Select(fields[1]),observation);
                    if(result.trace.Last()!=e.Current) throw new FormatException("Replay mismatch");
                }
            }
            return result;
        }

        public string Describe(Ticket t)
        {
            string name=t.Carrier=="red" ? "红球" : "蓝球";
            string phase=t.State==Phase.Locked ? "僵持 · 余 "+(6-(Step-t.LockAt)) :
                t.State==Phase.Hit ? "命中" : t.State==Phase.Miss ? "落空" :
                t.State==Phase.Cancelled ? "撤销" : Step<t.Due ? "待接触" : "等待必达";
            return name+"   "+phase+"    接触 "+t.Due+" / 截止 "+t.Deadline;
        }
    }
}
