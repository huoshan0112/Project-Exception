using System;
using System.Linq;
using System.IO;
using System.Windows;
using System.Windows.Input;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Media.Media3D;
using System.Diagnostics;
using System.Windows.Threading;

namespace NightBridge
{
    sealed class Preview : Window
    {
        readonly BridgeView v=new BridgeView();
        readonly PerspectiveCamera camera=new PerspectiveCamera();
        readonly Viewport3D scene=new Viewport3D();
        readonly Grid page=new Grid();
        readonly Stage guard=new Stage(), player=new Stage(), crate=new Stage(), shield=new Stage();
        readonly Stage[] balls={new Stage(),new Stage()};
        readonly TextBlock heading, stats, info, prompt, log;
        readonly Button[] buttons=new Button[7];
        static Brush Paint(string c) { return new SolidColorBrush(Stage.Ink(c)); }
        TextBlock Label(Panel parent,double size,string tint,string content)
        {
            var label=new TextBlock{FontSize=size,Foreground=Paint(tint),Text=content,Margin=new Thickness(4)};
            parent.Children.Add(label);
            return label;
        }
        StackPanel PanelAt(HorizontalAlignment x, VerticalAlignment y)
        {
            var p=new StackPanel{HorizontalAlignment=x,VerticalAlignment=y,Margin=new Thickness(18),Background=Paint("EB0B1828")};
            page.Children.Add(p);
            return p;
        }
        public Preview()
        {
            Title="未至之日    /    夜桥     ·     Windows 试演";
            Width=1180; Height=738; MinWidth=940; MinHeight=600;
            FontFamily=new FontFamily("Microsoft YaHei UI");
            Content=page;
            page.Background=new LinearGradientBrush(Stage.Ink("0A182E"),Stage.Ink("C07D83"),90);
            scene.Camera=camera; camera.FieldOfView=68;
            page.Children.Add(scene);
            var city=new Stage(); city.City();
            player.Figure("285C69","+90FFF1"); guard.Figure("B0592F","+FFC071");
            crate.Box("995F3A",0,.51,0,1,1,1);
            foreach(int k in new[]{-1,1}) crate.Box("EDB56B",k*.32,.51,0,.10,1.03,1.03);
            foreach(int k in new[]{-1,1}) shield.Box("+6DEEEB",k*.67,1,0,.055,2,.055);
            shield.Box("+6DEEEB",0,2,0,1.4,.05,.055);
            balls[0].Ball("FF374D");
            balls[1].Ball("319AFF");
            foreach(var part in new[]{city,player,guard,crate,shield,balls[0],balls[1]})
                scene.Children.Add(new ModelVisual3D{Content=part.Group});
            var left=PanelAt(HorizontalAlignment.Left,VerticalAlignment.Top);
            heading=Label(left,21,"82EBDD","");
            stats=Label(left,14,"F1F4F4","");
            Label(left,13,"C3CFDE","  交班条件    双人生还   /   橙衣守卫回到三号岗  ");
            var right=PanelAt(HorizontalAlignment.Right,VerticalAlignment.Top);
            info=Label(right,15,"F4D6A8","");
            log=Label(right,12,"BDD9ED","");
            var bottom=PanelAt(HorizontalAlignment.Center,VerticalAlignment.Bottom);
            prompt=Label(bottom,18,"FDD79E","");
            var row=new StackPanel{Orientation=Orientation.Horizontal};
            bottom.Children.Add(row);
            for(int i=0;i<7;i++)
            {
                int j=i;
                var b=new Button{Content=(i+1)+"   "+BridgeView.Labels[i],Width=110,Height=36,
                    Margin=new Thickness(3),BorderThickness=new Thickness(0),Focusable=false,FontSize=15};
                b.Click+=delegate { v.Pick(j); RefreshHud(); };
                buttons[i]=b; row.Children.Add(b);
            }
            Label(bottom,14,"B7CBD9","  WASD  移动      Q E  转向      1–7  选择      Enter  确认      Esc  取消      Tab  记录      R  重开      F5  保存回放");
            PreviewKeyDown+=Handle;
            var watch=Stopwatch.StartNew();
            var timer=new DispatcherTimer{Interval=TimeSpan.FromMilliseconds(16)};
            timer.Tick+=delegate {
                double dt=watch.Elapsed.TotalSeconds; watch.Restart();
                if(!IsActive) return;
                int dx=Axis(Key.D,Key.A), dz=Axis(Key.W,Key.S), dy=Axis(Key.E,Key.Q);
                if(dx!=0 || dz!=0 || dy!=0) { v.Move(dx,dz,dy,dt); Pose(); }
            };
            Loaded+=delegate { timer.Start(); };
            Closed+=delegate { timer.Stop(); };
            RefreshHud();
        }
        static int Axis(Key a,Key b) { return (Keyboard.IsKeyDown(a)?1:0)-(Keyboard.IsKeyDown(b)?1:0); }
        void Handle(object sender,KeyEventArgs e)
        {
            e.Handled=true;
            if(e.IsRepeat) return;
            if(e.Key>=Key.D1 && e.Key<=Key.D7) v.Pick(e.Key-Key.D1);
            else if(e.Key==Key.Enter) v.Commit(v.Probe());
            else if(e.Key==Key.R) v.Reset();
            else if(e.Key==Key.F5)
            {
                var picker=new Microsoft.Win32.SaveFileDialog{FileName="NightBridge.txt",Filter="Replay|*.txt"};
                if(picker.ShowDialog(this)==true)
                {
                    try { File.WriteAllLines(picker.FileName,v.Session.Export()); }
                    catch(IOException ex) { MessageBox.Show(ex.Message); }
                    catch(UnauthorizedAccessException ex) { MessageBox.Show(ex.Message); }
                }
            }
            else if(e.Key==Key.Tab) v.Debug=!v.Debug;
            else if(e.Key==Key.Escape) v.Cancel();
            else { e.Handled=false; return; }
            RefreshHud();
        }
        void Pose()
        {
            player.Place(v.X,0,v.Z,v.Yaw);
            double a=Math.Sin(v.Yaw), b=Math.Cos(v.Yaw);
            camera.Position=new Point3D(v.X-4.7*a,3.85,-v.Z+4.7*b);
            camera.LookDirection=new Vector3D(a,-.32,-b);
        }
        void RefreshHud()
        {
            Pose();
            var s=v.Session;
            double gx=BridgeView.Post(s.Guard.Position);
            guard.Place(gx,s.Guard.Alive?.06:-4,0,Math.PI);
            shield.Place(gx,s.Guard.Shielded?.06:-4,0,0);
            crate.Place(BridgeView.Post(s.Box.Position),.05,0,0);
            int i=0;
            foreach(var t in s.Balls)
            {
                bool alive=t.State==ProjectException.Phase.Waiting || t.State==ProjectException.Phase.Locked;
                balls[i].Place(-2.2+(i==0?-.20:.50),alive?2.56:-4,Math.Min(0,s.Step-t.Due)*.6,0);
                i++;
            }
            heading.Text="  夜桥    /    交班    "+s.Step.ToString("00")+"   /   10  ";
            stats.Text="  "+v.Status+"  ";
            info.Text=String.Join("\n",s.Balls.Select(t=>"  "+s.Describe(t)+"  "));
            log.Text=v.Debug?v.Details:""; log.Visibility=v.Debug?Visibility.Visible:Visibility.Collapsed;
            prompt.Text="  "+v.Prompt;
            for(int j=0;j<7;j++) buttons[j].Background=Paint(v.Index==j?"FFBD73":"BDE7E7");
        }
        void Capture(string file)
        {
            page.Measure(new Size(1180,720)); page.Arrange(new Rect(0,0,1180,720)); page.UpdateLayout();
            var target=new RenderTargetBitmap(1180,720,96,96,PixelFormats.Pbgra32);
            target.Render(page);
            var enc=new PngBitmapEncoder(); enc.Frames.Add(BitmapFrame.Create(target));
            using(var stream=File.Create(file)) enc.Save(stream);
        }
        [STAThread]
        public static void Main(string[] args)
        {
            var app=new Application();
            var w=new Preview();
            if(args.Length==0) { app.Run(w); return; }
            w.Capture(args[0]);
            foreach(int cmd in new[]{0,0,0,0,0,0,0,1,1,0})
            {
                w.v.Pick(cmd);
                if(!w.v.Commit(w.v.Probe())) throw new InvalidOperationException();
                w.RefreshHud();
            }
            if(!w.v.Session.Won) throw new InvalidOperationException();
            w.Capture(args[0]+".win.png");
            File.WriteAllLines(args[0]+".replay.txt",w.v.Session.Export());
        }
    }
}
