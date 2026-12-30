using System.Collections.Generic;
using UnityEngine;

namespace Jiangwan
{
    // Bake repeated parts into vertex-coloured meshes once. Units are metres.
    internal sealed class Yard
    {
        readonly Dictionary<PrimitiveType,Mesh> sources=new Dictionary<PrimitiveType,Mesh>();
        readonly List<Vector3> points=new List<Vector3>(), normals=new List<Vector3>();
        readonly List<Color32> colors=new List<Color32>();
        readonly List<int> indices=new List<int>();
        readonly Material paint;
        readonly List<Object> owned;
        public Yard(Shader shader,List<Object> resources)
        {
            owned=resources;
            paint=new Material(shader);
            owned.Add(paint);
            foreach(var type in new[]{PrimitiveType.Cube,PrimitiveType.Cylinder,PrimitiveType.Sphere})
            {
                var obj=GameObject.CreatePrimitive(type);
                obj.SetActive(false);
                sources[type]=obj.GetComponent<MeshFilter>().sharedMesh;
                Object.Destroy(obj);
            }
        }
        public void Box(float x,float y,float z,float w,float h,float d,int ink,float tilt=0,float pitch=0,
            PrimitiveType shape=PrimitiveType.Cube)
        {
            var mesh=sources[shape];
            var m=Matrix4x4.TRS(new Vector3(x,y,z),Quaternion.Euler(pitch,0,tilt),
                new Vector3(w,shape==PrimitiveType.Cylinder?h*.5f:h,d));
            int start=points.Count;
            var c=new Color32((byte)(ink>>16),(byte)(ink>>8),(byte)ink,255);
            foreach(var v in mesh.vertices){points.Add(m.MultiplyPoint3x4(v)); colors.Add(c);}
            var nm=m.inverse.transpose;
            foreach(var v in mesh.normals) normals.Add(nm.MultiplyVector(v).normalized);
            foreach(var v in mesh.triangles) indices.Add(start+v);
        }
        public void Round(float x,float y,float z,float w,float h,float d,int color)
            =>Box(x,y,z,w,h,d,color,0,0,PrimitiveType.Sphere);
        public Transform Finish(string name,Transform parent)
        {
            var obj=new GameObject(name);
            var mesh=new Mesh{name=name,indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};
            owned.Add(mesh);
            mesh.SetVertices(points); mesh.SetNormals(normals); mesh.SetColors(colors);
            mesh.SetTriangles(indices,0);
            obj.AddComponent<MeshFilter>().sharedMesh=mesh;
            obj.AddComponent<MeshRenderer>().sharedMaterial=paint;
            obj.transform.SetParent(parent,false);
            points.Clear(); normals.Clear(); colors.Clear(); indices.Clear();
            return obj.transform;
        }
        public const int Black=0x10212a, Iron=0x254352, Jade=0x4ffadc, Gold=0xffbd60, Red=0xe0523e, Paper=0xe4dabb;
        public void Town(Transform parent)
        {
            var rng=new System.Random(723);
            Box(0,-1,0,120,1,100,Black);
            for(int i=-17;i<18;i++)
            {
                float h=2+rng.Next(11), x=i*1.8f,z=10+rng.Next(8);
                Box(x,h/2,z,1.7f,h,1.6f,i%2==0?0x162d3a:0x11212d);
                for(int a=-2;a<=2;a++)
                    for(float y=.7f;y<h-.1f;y+=.55f)
                        if(rng.Next(4)==0) Box(x+.29f*a,y,z-.81f,.18f,.23f,.04f,rng.Next(3)==1?0xe2aa66:0x60a2af);
            }
            Box(0,-.18f,-.9f,60,.36f,11,0x253d49);
            Box(0,.015f,4.23f,60,.025f,.14f,Gold);
            for(int i=-70;i<=70;i++)
            {
                Box(i*.25f,.018f,3.94f,.13f,.027f,.18f,0xe1b052);
                Box(i*.3f,-.28f,6.45f,.2f,.16f,3.1f,0x473e39);
            }
            foreach(float z in new[]{5.6f,7.3f}) Box(0,-.09f,z,80,.21f,.11f,0x8ca4aa);
            for(int i=-4;i<=4;i++)
            {
                float x=i*5;
                Box(x,2.47f,4.37f,.22f,4.94f,.21f,Iron);
                Box(x,.45f,4.37f,.46f,.9f,.44f,Black);
                Box(x,1.18f,4.23f,.24f,.26f,.05f,Gold);
                foreach(int side in new[]{-1,1})
                    Box(x+side*.8f,4.05f,4.37f,.13f,2.5f,.17f,Iron,-side*44);
                Box(x,4.79f,4.1f,.18f,.26f,2.54f,Black);
                Box(x,4.43f,3.2f,2.8f,.09f,.1f,0xffdf96);
                Box(x,4.56f,3.2f,3,.16f,.28f,Black);
            }
            Box(0,4.99f,4.34f,50,.13f,2.65f,0x365661);
            Box(0,4.97f,3,50,.26f,.1f,Black);
            Box(0,4.87f,2.93f,50,.038f,.04f,Jade);
            for(int i=-90;i<=90;i++) Box(i*.22f,5.08f,4.34f,.052f,.052f,2.63f,0x517581);
            for(int i=-1;i<=1;i++)
            {
                float x=i*7.85f;
                Box(x,3.62f,3.32f,4,1.15f,.21f,Black);
                Box(x,3.1f,3.2f,4,.065f,.05f,i<0?Gold:Jade);
                foreach(int s in new[]{-1,1}) Box(x+1.5f*s,4.38f,3.32f,.041f,1,.05f,Black);
            }
            // Enamel barriers and floor markings leave three actual passageways.
            foreach(int s in new[]{-1,1})
            {
                for(int i=0;i<2;i++) Rail(s*5,i==0?-1.32f:2.98f,i==0?1.4f:2.3f);
                for(int i=0;i<12;i++)
                {
                    Box(s*(1.65f+i*.75f),.02f,-2.13f,.73f,.04f,.07f,0xd5b884);
                    if(i%2==0) Box(s*(2+i*.75f),.36f,-2.13f,.089f,.72f,.089f,Iron);
                }
                Box(s*6,.68f,-2.13f,9.05f,.08f,.08f,Iron);
                Box(s*6,.73f,-2.13f,9.05f,.025f,.08f,0x789a9c);
                for(int i=0;i<7;i++) Box(s*(2+i*.4f),.012f,.48f,.28f,.02f,.07f,s<0?0xe9af60:0x4ac7bc);
                Box(s*1.1f,.49f,-2.1f,.38f,.98f,.83f,Iron);
                Box(s*1.1f,1,-2.1f,.35f,.05f,.73f,Jade);
                Box(s*9.6f,.25f,2.3f,.48f,.5f,1.8f,0x774f39);
                Box(s*9.87f,.64f,2.3f,.11f,.55f,1.8f,0x976443);
            }
            for(int i=-40;i<=40;i++) Box(i*.35f,.014f,-5.84f,.22f,.027f,.085f,Paper);
            Box(0,.02f,-6,50,.04f,.08f,0xe09d4b);
            Finish("江湾 · 雨棚与城市",parent);
        }
        public void Furnish(Transform parent)
        {
            // Rain gutters, enameled signs, ticket windows, luggage and service fittings.
            for(int i=-5;i<=5;i++)
            {
                float x=i*2.5f;
                Box(x,5.04f,3,.05f,.29f,.14f,0x738892);
                for(int j=0;j<12;j++)
                {
                    float u=j/12f;
                    Box(x+u*2.5f,4.81f-.86f*u*(1-u),2.91f,.23f,.029f,.02f,Black,
                        Mathf.Atan((2*u-1)*.344f)*Mathf.Rad2Deg);
                }
                if(i%2!=0) Box(x+1.25f,4.53f,2.9f,.1f,.19f,.1f,Gold);
            }
            foreach(int s in new[]{-1,1})
            {
                // Vintage double-sided platform clocks.
                float x=5*s;
                Box(x,3.59f,4.1f,.95f,.2f,.95f,Black,0,90,PrimitiveType.Cylinder);
                Box(x,3.59f,3.98f,.81f,.08f,.81f,Paper,0,90,PrimitiveType.Cylinder);
                for(int i=0;i<12;i++)
                    Box(x+.34f*Mathf.Sin(i*Mathf.PI/6),3.59f+.34f*Mathf.Cos(i*Mathf.PI/6),3.92f,.038f,.038f,.05f,Black);
                Box(x,3.72f,3.88f,.042f,.31f,.04f,Black);
                Box(x-.11f,3.52f,3.87f,.29f,.041f,.05f,Red,32);
                Box(10.7f*s,1.59f,2.95f,.17f,3.18f,.17f,Iron);
                Box(10.7f*s,3.15f,2.95f,.38f,.81f,.4f,Gold);
                Box(10.7f*s,3.6f,2.95f,.58f,.13f,.53f,Black);
                for(int i=0;i<3;i++)
                {
                    float z=-1.36f+.43f*i;
                    float bx=s*(9.92f+(i%2)*.42f);
                    Box(bx,.38f,z,.61f,.76f,.37f,i==2?Red:0x766047);
                    Box(bx,.81f,z,.26f,.09f,.09f,Black);
                    Box(bx,.57f,z,.64f,.041f,.394f,Paper);
                }
                for(int i=0;i<7;i++)
                {
                    float x0=s*(6.53f+i*.44f);
                    Box(x0,1.01f,-2.13f,.14f,.24f,.16f,i%2==0?Gold:0xaa5630);
                }
                for(int i=0;i<2;i++)
                {
                    float bx=s*(i==0?11.27f:5.62f);
                    Box(bx,.31f,-1.54f,.73f,.62f,.74f,0x803f2d);
                    Box(bx,.64f,-1.54f,.84f,.1f,.81f,0xba744f);
                    for(int j=0;j<7;j++)
                        Box(bx+(j-3)*.13f,.96f,-1.61f+(j%3)*.08f,.19f,.76f+(j%2)*.46f,.12f,j%2==0?0x397967:0x205b4d,(3-j)*16);
                }
                // Ballast, service grilles and warning stripes.
                for(int j=0;j<11;j++) Box(s*(7.1f+.15f*j),.37f,1.78f,.056f,.22f,.05f,Black);
                for(int j=0;j<6;j++)
                {
                    Box(s*(1.76f+.13f*j),.39f,-2.12f,.087f,.51f,.05f,j%2==0?Gold:Black,-17);
                    Box(s*(7.1f+.13f*j),1.14f,2.22f,.092f,.19f,.09f,0xd7cb96);
                }
            }
            // Amplifier, twin spools and individual paper slips.
            for(int j=0;j<10;j++) Box(2.9f+j*.072f,1.29f,1.73f,.038f,.05f+(j*7%4)*.045f,.05f,Iron);
            for(int j=0;j<4;j++)
            {
                Box(-3.42f+j*.153f,1.04f+j*.014f,2.11f,.52f,.022f,.51f,j%2==0?Paper:0xb59770);
                Box(-3.57f+j*.113f,1.25f,-3.17f,.063f,.14f,.04f,Black);
            }
            Finish("江湾 · 候车设施",parent);
        }
        void Rail(float x,float z,float length)
        {
            Box(x,.42f,z,.095f,.84f,length,Iron);
            Box(x,.86f,z,.11f,.04f,length,Jade);
        }
        public Transform Train(Transform parent)
        {
            for(int i=-1;i<=1;i++)
            {
                float x=i*12;
                Box(x,1.41f,0,11.84f,2.61f,2.61f,0xc2c4a9);
                Box(x,.57f,0,11.92f,.94f,2.66f,0xa6382d);
                Box(x,1.78f,-1.32f,11.83f,1.18f,.06f,Black);
                Box(x,.39f,-1.35f,11.86f,.049f,.04f,Paper);
                Box(x,2.77f,0,11.73f,.23f,2.47f,Iron);
                for(int j=-5;j<=5;j++)
                {
                    bool door=Mathf.Abs(j)==3;
                    if(door) Box(x+j,1.22f,-1.37f,1,2.31f,.08f,0x717e78);
                    Box(x+j,1.83f,-1.43f,door?.53f:.86f,.78f,.06f,(j+i)%4==0?0x44606a:0xffd395);
                    if(door)
                    {
                        Box(x+j,1.3f,-1.49f,.038f,2.21f,.02f,Black);
                        Box(x+j,.63f,-1.49f,.81f,.04f,.02f,Gold);
                    }
                    else if((j+i*3)%3!=0)
                    {
                        float cx=x+j+.128f*Mathf.Sin(j*17);
                        Round(cx,1.79f,-1.49f,.23f,.26f,.09f,Iron);
                        Round(cx,1.51f,-1.48f,.46f,.29f,.09f,Iron);
                    }
                    if(!door) Box(x+j,2.02f,-1.48f,.86f,.04f,.02f,Iron);
                }
            }
            return Finish("最后一班",parent);
        }
    }
}
