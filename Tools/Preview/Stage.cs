using System;
using System.Collections.Generic;
using System.Windows.Media;
using System.Windows.Media.Media3D;

namespace NightBridge
{
    // Flat-shaded geometry for the optional Windows review host. No external assets.
    sealed class Stage
    {
        public readonly Model3DGroup Group=new Model3DGroup();
        readonly Dictionary<string,MeshGeometry3D> meshes=new Dictionary<string,MeshGeometry3D>();
        public static Color Ink(string hex) { return (Color)ColorConverter.ConvertFromString("#"+hex); }
        public void Box(string color,double x,double y,double z,double w,double h,double d)
        {
            MeshGeometry3D mesh;
            if(!meshes.TryGetValue(color,out mesh))
            {
                mesh=new MeshGeometry3D();
                meshes[color]=mesh;
                var brush=new SolidColorBrush(Ink(color.TrimStart('+')));
                Material mat=color.StartsWith("+") ? (Material)new EmissiveMaterial(brush) : new DiffuseMaterial(brush);
                Group.Children.Add(new GeometryModel3D(mesh,mat){BackMaterial=mat});
            }
            int start=mesh.Positions.Count;
            for(int i=0;i<8;i++)
                mesh.Positions.Add(new Point3D(x+((i&1)-.5)*w,y+(((i>>1)&1)-.5)*h,-z+(((i>>2)&1)-.5)*d));
            foreach(int i in new[]{0,2,3,0,3,1,4,5,7,4,7,6,0,4,6,0,6,2,1,3,7,1,7,5,0,1,5,0,5,4,2,6,7,2,7,3})
                mesh.TriangleIndices.Add(start+i);
        }
        public void Ball(string color)
        {
            var m=new MeshGeometry3D();
            for(int row=0;row<=12;row++)
            {
                double phi=(row-6)*Math.PI/12;
                for(int j=0;j<=18;j++)
                {
                    double a=j*Math.PI/9,r=.18*Math.Cos(phi);
                    int n=m.Positions.Count;
                    m.Positions.Add(new Point3D(r*Math.Cos(a),.18*Math.Sin(phi),r*Math.Sin(a)));
                    if(j*row==0) continue;
                    foreach(int index in new[]{n,n-1,n-20,n,n-20,n-19}) m.TriangleIndices.Add(index);
                }
            }
            var mat=new DiffuseMaterial(new SolidColorBrush(Ink(color)));
            Group.Children.Add(new GeometryModel3D(m,mat){BackMaterial=mat});
        }
        public void Place(double x,double y,double z,double yaw)
        {
            var t=new Transform3DGroup();
            t.Children.Add(new RotateTransform3D(new AxisAngleRotation3D(new Vector3D(0,1,0),-yaw*180/Math.PI)));
            t.Children.Add(new TranslateTransform3D(x,y,-z));
            Group.Transform=t;
        }
        public void Figure(string coat,string stripe)
        {
            foreach(int side in new[]{-1,1})
            {
                Box("192033",side*.15,.36,0,.22,.72,.29);
                Box("0C1925",side*.15,.10,.04,.25,.19,.42);
                Box(coat,side*.36,1,0,.15,.56,.29);
                Box(stripe,side*.36,1.1,0,.16,.09,.3);
            }
            Box(coat,0,1,0,.59,.78,.4);
            Box(stripe,0,1.22,0,.61,.08,.41);
            Box("BB8465",0,1.59,0,.37,.4,.38);
            Box("1B2434",0,1.76,0,.48,.18,.51);
            Box("1B2434",0,1.58,-.18,.42,.28,.12);
            Box(stripe,0,1.4,0,.54,.12,.47);
        }
        public void City()
        {
            Group.Children.Add(new AmbientLight(Ink("ACB5CF")));
            Group.Children.Add(new DirectionalLight(Ink("FFE4BE"),new Vector3D(-.5,-1,.35)));
            var rng=new Random(345);
            Box("102A40",0,-3,0,200,.1,200);
            for(int i=0;i<84;i++)
            {
                double a=(i+.5)*Math.PI/42,r=28+rng.Next(25),x=Math.Sin(a)*r,z=Math.Cos(a)*r;
                double h=rng.Next(3,13);
                Box(i%2==0?"183249":"203C52",x,h/2-3,z,4,h,4);
                for(int k=0;k<6;k++)
                {
                    double yy=h-4-k*1.3;
                    if(yy<0 || rng.Next(3)==0) continue;
                    Box(k==1 && i%3==0?"+D39962":"+39627A",x,yy,z,4.02,.18,4.02);
                }
            }
            Box("334252",0,-.24,0,10,.48,30);
            for(int i=-7;i<=7;i++)
            {
                Box("A99E80",0,.01,2*i,.08,.02,1);
                foreach(int side in new[]{-1,1})
                {
                    Box("566174",side*4.9,.53,2*i,.14,1.06,.16);
                    if(i%3!=0 || i==0) continue;
                    Box("172332",side*4.83,2.3,2*i,.14,4.6,.14);
                    Box("172332",side*4.33,4.57,2*i,1.12,.13,.16);
                    Box("+FFCF85",side*4.07,4.46,2*i,.62,.1,.23);
                }
            }
            foreach(int side in new[]{-1,1})
            {
                Box("63738A",side*4.9,1,0,.13,.12,30);
                Box("+67B3B6",side*4.9,.2,0,.10,.055,30);
                Box("E4C788",side*3.85,.01,0,.085,.02,30);
                double x=side*2.2;
                string edge=side<0?"+6EF2DD":"+FCD79E";
                Box("172937",x,.019,0,2,.03,2);
                foreach(int k in new[]{-1,1})
                {
                    Box(edge,x+k,.05,0,.055,.04,2);
                    Box(edge,x,.05,k,2,.04,.055);
                }
                int n=side<0?3:5;
                for(int k=0;k<n;k++) Box(edge,x+.20*(k-(n-1)/2.0),.04,-1.32,.10,.04,.25);
            }
            Box("50586A",0,1.65,5,.84,3.3,.84);
            Box("+F9A95E",0,2.95,5,.86,.15,.86);
        }
    }
}
