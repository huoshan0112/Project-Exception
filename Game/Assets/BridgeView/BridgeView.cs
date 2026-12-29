using System;
using System.Linq;
using ProjectException;

namespace NightBridge
{
    // Both hosts use metres, positive Z towards the far end. The observer does not cast powers.
    public sealed class BridgeView
    {
        public readonly BridgeSession Session=new BridgeSession();
        static readonly string[] Commands={"wait","swap","share","red","blue","off","on"};
        public static readonly string[] Labels={"等待","换位","交换生命","延红球","延蓝球","关屏障","开屏障"};
        public double X { get; private set; }
        public double Z { get; private set; }
        public double Yaw { get; private set; }
        public bool Debug;
        public int Index { get; private set; }
        public static double Post(int id) { return id==3 ? -2.2 : 2.2; }
        public BridgeView() { Reset(); }
        public void Reset()
        {
            Session.Restart(); X=0; Z=-5; Yaw=0; Index=-1; Debug=false;
        }
        public void Move(double right,double forward,double turn,double seconds)
        {
            if(Session.End || seconds<=0) return;
            double dt=Math.Min(.05,seconds);
            Yaw+=turn*dt*1.7;
            double d=dt*4/Math.Max(1,Math.Sqrt(right*right+forward*forward));
            double x=X+d*(right*Math.Cos(Yaw)+forward*Math.Sin(Yaw));
            double z=Z+d*(forward*Math.Cos(Yaw)-right*Math.Sin(Yaw));
            if(Math.Abs(x)>4.5 || z< -7 || z>8 || (Math.Abs(x)<.85 && Math.Abs(z-5)<.85)) return;
            if(Math.Abs(Math.Abs(x)-2.2)<.70 && Math.Abs(z)<.70) return;
            X=x; Z=z;
        }
        public Clearance Probe()
        {
            foreach(int post in new[]{3,5})
            {
                double x=Post(post);
                if(Math.Abs(x-X)<1.05 && Math.Abs(Z)<1.05) return Clearance.Occupied;
                // Finite segment from eye to post against the central support.
                double dx=x-X, dz=-Z;
                double t=Math.Max(0,Math.Min(1,(-X*dx+(5-Z)*dz)/(dx*dx+dz*dz)));
                if(Math.Pow(X+t*dx,2)+Math.Pow(Z+t*dz-5,2)<.55*.55) return Clearance.Hidden;
            }
            return Clearance.Safe;
        }
        public void Pick(int i)
        {
            if(i<0 || i>=Commands.Length || Session.End) return;
            Session.Select(Commands[i]); Index=i;
        }
        public void Cancel() { Session.Cancel(); Index=-1; }
        public bool Commit(Clearance fresh)
        {
            Index=-1;
            return Session.Confirm(Session.Pending,fresh);
        }
        public string Status
        {
            get
            {
                var s=Session;
                return "守卫  "+s.Guard.Health+" / 2     ·     "+s.Guard.Position+" 号岗       信使  "+s.Courier.Health+" / 2       拒绝  "+(s.Guard.Shielded?"开":"关");
            }
        }
        public string Prompt
        {
            get
            {
                if(Session.End) return Session.Notice+"     R  再试一次";
                return Index<0 ? Session.Notice : Labels[Index]+"     Enter 确认     Esc 取消";
            }
        }
        public string Details
        {
            get
            {
                return String.Join("\n",Session.Trace.Skip(Math.Max(0,Session.Trace.Count-3)))+"\n"+
                    String.Join("\n",Session.Log.Reverse().Take(5).Reverse());
            }
        }
    }
}
