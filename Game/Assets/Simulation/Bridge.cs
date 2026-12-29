using System.Linq;

namespace ProjectException
{
    public static class Bridge
    {
        static readonly string[] Commands={"wait","swap","share","red","blue","off","on"};
        public static bool IsCommand(string name) { return Commands.Contains(name); }
        public static string CommandAt(int index) { return Commands[index]; }
        public static int CommandCount { get { return Commands.Length; } }

        public static World Start()
        {
            var w=new World(20,
                new Entity("sender",Power.Reach,0),
                new Entity("guard",Power.Reject,3,-1),
                new Entity("courier",Power.Swap,1),
                new Entity("clock",Power.Delay,2),
                new Entity("box",Power.None,5,0,true),
                new Entity("red",Power.None,0,0,true),
                new Entity("blue",Power.None,0,0,true));
            w.Shield("guard",true);
            w.Throw("sender","red","guard",2);
            w.Throw("sender","blue","guard",4);
            return w;
        }

        public static bool Act(World w,string command)
        {
            if (w.Now>=10) return false;
            switch(command)
            {
                case "wait": return true;
                case "swap": return w.Swap("courier","guard","box",Field.Position);
                case "share": return w.Swap("courier","guard","courier",Field.Health);
                case "off": return w.Shield("guard",false);
                case "on": return w.Shield("guard",true);
                case "red": case "blue":
                    return w.Delay("clock",w.Events.Single(x=>x.Carrier==command),3);
                default: return false;
            }
        }

        public static bool Won(World w)
        {
            return w.Now==10 && w.Get("guard").Alive && w.Get("courier").Alive
                && w.Get("guard").Position==3;
        }
    }
}
