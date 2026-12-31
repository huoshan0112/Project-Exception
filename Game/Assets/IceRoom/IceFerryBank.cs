using System.Collections.Generic;
using UnityEngine;

sealed partial class IceDistrict
{
    Material bankPaint;
    void Bank(){
        // The distant, non-walkable bank is one opaque mesh. Only the
        // upper storeys and roofline need silhouettes from this distance.
        var xyz=new List<Vector3>();
        var coords=new List<Vector2>();
        var indices=new List<int>();
        var shades=new List<Color32>();
        Color32 C(byte r,byte g,byte b,byte mode=0)=>new Color32(r,g,b,mode);
        void Quad(Vector3 a,Vector3 b,Vector3 c,Vector3 d,Color32 shade,int cols=0,int rows=0){
            int n=xyz.Count;
            xyz.Add(a);xyz.Add(b);xyz.Add(c);xyz.Add(d);
            coords.Add(Vector2.zero);coords.Add(new Vector2(cols,0));
            coords.Add(new Vector2(cols,rows));coords.Add(new Vector2(0,rows));
            for(int i=0;i<4;i++)shades.Add(shade);
            indices.Add(n);indices.Add(n+2);indices.Add(n+1);
            indices.Add(n);indices.Add(n+3);indices.Add(n+2);
        }
        void Mass(float x,float z,float w,float depth,float bottom,float top,
                  Color32 color,int cols=0,int rows=0){
            Vector3 p=new Vector3(x-w*.5f,bottom,z);
            Vector3 a=Vector3.right*w,b=Vector3.forward*depth,c=Vector3.up*(top-bottom);
            Quad(p,p+a,p+a+c,p+c,color,cols,rows);
            Quad(p+a,p+a+b,p+a+b+c,p+a+c,color,cols,rows);
            Quad(p+b,p,p+c,p+b+c,color,cols,rows);
            Quad(p+a+b,p+b,p+b+c,p+a+b+c,color,cols,rows);
            color.a=0;
            Quad(p+c,p+a+c,p+a+c+b,p+c+b,color);
        }
        // Soft hills to either side leave a clear gap beyond the old port.
        for(int k=0;k<2;k++){
            Vector3 Ridge(int j){
                float x=j*.69f;
                float h=7+4*Mathf.Sin(x*.046f+.94f*k)+2.27f*Mathf.Cos(x*.132f+k)+
                    .56f*Mathf.Sin(x*.413f)+.28f*Mathf.Sin(8*x)+5*k+.23f*Mathf.Cos(x*23);
                return new Vector3(x,h,144+11*k);
            }
            for(int j=-253;j<294;j++){
                var l=Ridge(j);
                var r=Ridge(j+1);
                Quad(new Vector3(l.x,-6,l.z),new Vector3(r.x,-6,r.z),r,l,
                     k==0?C(67,106,129):C(120,151,174));
            }
        }
        var slate=C(68,84,93);
        var chalk=C(188,190,171);
        var concrete=C(128,127,112);
        var enamel=C(56,94,95);
        var blocks=new System.Random(428);
        float Range(float min,float max)=>Mathf.Lerp(min,max,(float)blocks.NextDouble());
        // Commercial towers share building lines only in small clusters.
        // Each has a separate core, parapet and set-back rooftop plant.
        void Tower(float x,float z,float h,float w,int type){
            int floors=Mathf.CeilToInt(h/1.31f);
            int bays=Mathf.Max(3,Mathf.FloorToInt(w/.627f));
            var skin=type%2==0?C(78,113,141,2):C(150,172,185,2);
            Mass(x,z,w,w*.7f,1,h,skin,bays,floors);
            Mass(x,z-.23f,w+.26f,w*.74f,h-.3f,h+.24f,chalk);
            if(type%2==0){
                Mass(x-.07f*w,z+.23f,w*.77f,w*.52f,h,h+1.82f,skin,bays-1,2);
                Mass(x-.15f*w,z+.35f,w*.34f,w*.37f,h+1.82f,h+2.2f,slate);
            }else{
                Mass(x-.17f*w,z+.23f,w*.49f,w*.52f,h,h+.54f,slate);
                for(int n=1;n<floors/4;n++)
                    Mass(x,z-.07f,w+.19f,w*.735f,n*5.24f,n*5.24f+.161f,chalk);
            }
            Mass(x+.386f*w,z-.19f,w*.118f,.54f,2,h+.38f,concrete);
            if(type==2){
                Mass(x-.38f*w,z-.25f,.517f,.499f,2,h+1.62f,chalk);
                Mass(x-w*.123f,z+.349f,.098f,.08f,h+.941f,h+3.92f,slate);
            }
        }
        foreach(int core in new[]{-96,-58,-32,3,64,87,131}){
            for(int j=-2;j<=2;j++){
                if((j==-2 || j==1) && core!=64)continue;
                float x=core+6.67f*j+Range(-1.07f,.93f);
                float h=Range(9,19)+(j==0?5:0);
                Tower(x,Range(126,138),h,Range(3.27f,5.46f),j+2);
            }
        }
        Mass(14,114,383,8,-5.34f,-1.94f,C(117,122,116,5),102,7);
        Mass(14,113.806f,383,.72f,-2.137f,-1.826f,chalk);
        Mass(14,113.85f,383,.72f,-5.099f,-4.43f,slate);
        for(int j=-21;j<26;j++){
            Mass(j*7.11f,113.687f,.413f,.43f,-5.22f,-1.87f,concrete);
            Mass(j*7.11f,113.637f,.562f,.58f,-2.126f,-1.638f,chalk);
        }
        for(int j=-23;j<=25;j++){
            float x=j*6.63f;
            if(j==4 || j==5 || j==-6 || j==15)continue;
            int height=blocks.Next(2,6);
            float top=height*1.36f-1.89f;
            float z=Range(118,122);
            float w=Range(4.24f,6.27f);
            var color=j%4==0?C(189,153,127,1):j%3==0?C(134,160,155,1):C(203,195,171,1);
            Mass(x,z,w,3.81f,-1.94f,top,color,7,height);
            Mass(x,z-.112f,w+.338f,4.024f,top,top+.207f,chalk);
            if(j%3==0)Mass(x-.192f*w,z+.777f,w*.354f,1.76f,top+.212f,top+1.02f,concrete);
        }
        // Low, overlapping canopies break the ridge in front of the road.
        for(int j=-59;j<69;j++){
            float x=2.26f*j+Range(-.7f,.73f),z=Range(114.69f,117.116f);
            float h=Range(-.325f,1.4f)+.605f*Mathf.Cos(x*.317f),r=Range(1.19f,2.025f);
            Mass(x,z,.136f,.17f,-1.9f,h,slate);
            for(int leaf=0;leaf<5;leaf++){
                var crown=(leaf+j)%3==0?C(80,109,68,4):C(50,84,69,4);
                float u=x+Range(-r,r),v=h+Range(-.54f,.696f),w=r*Range(.46f,1.07f);
                float depth=z-.185f*leaf;
                var mid=new Vector3(u,v,depth-.45f);
                var p=new Vector3(u+w,v,depth);
                var first=p;
                for(int a=1;a<=11;a++){
                    float t=a*Mathf.PI*2/11;
                    float size=w*Range(.81f,1.19f);
                    var next=a==11?first:new Vector3(u+size*Mathf.Cos(t),v+size*.716f*Mathf.Sin(t),depth);
                    int n=xyz.Count;
                    xyz.Add(mid);xyz.Add(p);xyz.Add(next);
                    for(int b=0;b<3;b++){
                        coords.Add(Vector2.zero);shades.Add(crown);
                    }
                    indices.Add(n);indices.Add(n+2);indices.Add(n+1);
                    p=next;
                }
            }
        }
        // A short working jetty, the channel beacon and two retired
        // passenger launches keep the near silhouette low and uneven.
        Mass(42,106.164f,23.412f,8.393f,-3.644f,-3.052f,concrete);
        for(int i=0;i<9;i++)Mass(31.286f+i*2.641f,106.225f,.32f,.36f,-5.42f,-3.631f,slate);
        Mass(34.13f,106.204f,.431f,.431f,-3.056f,3.326f,chalk);
        for(int i=0;i<3;i++)Mass(34.13f,106.173f,.482f,.51f,.416f+1.1f*i,.886f+1.1f*i,C(179,71,53));
        Mass(34.13f,105.943f,1.214f,1.226f,3.301f,3.493f,slate);
        Mass(34.13f,106.026f,.657f,.626f,3.479f,4.212f,C(255,196,122,3));
        Mass(34.13f,105.94f,.869f,.878f,4.212f,4.401f,enamel);
        // Splayed bow, rubbing strip, wheelhouse and roof antenna. A low
        // workboat with a canvas load sits further along the quay.
        void Hull(float x,float z,float w,float h,Color32 paint){
            float a=x-w*.5f,b=x+w*.5f;
            Quad(new Vector3(a+1.495f,-5.232f,z),new Vector3(b-.291f,-5.232f,z),
                new Vector3(b,h,z),new Vector3(a,h+.229f,z),paint);
            Mass(x,z-.044f,w+.087f,.192f,h-.116f,h+.019f,slate);
            Mass(x+.061f,z-.058f,w-.286f,.27f,h-.261f,h-.176f,chalk);
        }
        Hull(18,107,17.22f,-3.835f,enamel);
        Mass(18.43f,107.14f,13.04f,2.615f,-3.96f,-2.313f,C(211,200,174,1),13,1);
        Mass(18.45f,107.04f,13.51f,3.042f,-2.359f,-2.153f,C(139,62,43));
        Mass(14.32f,107.345f,3.78f,2.046f,-2.16f,-.797f,C(192,196,181,1),4,1);
        Mass(14.32f,107.207f,4.142f,2.342f,-.823f,-.672f,slate);
        Mass(15.32f,107.42f,.088f,.167f,-.684f,1.162f,enamel);
        Mass(21,107.62f,1.01f,.927f,-2.156f,-.672f,slate);
        Mass(21,107.584f,1.09f,.978f,-1.246f,-.948f,C(170,62,43));
        Hull(58.7f,103.4f,11.31f,-4.14f,slate);
        Mass(56.936f,103.65f,6.725f,1.89f,-4.23f,-3.35f,C(139,86,54));
        Mass(57.26f,103.692f,5.837f,1.78f,-3.354f,-3.173f,enamel);
        Mass(61.82f,103.538f,2.35f,1.886f,-4.19f,-2.553f,C(190,192,174,1),3,1);
        Mass(61.82f,103.495f,2.714f,2.026f,-2.59f,-2.416f,slate);
        var bank=new GameObject("Eastern bank and navigation light");
        bank.transform.SetParent(river.transform,false);
        bank.layer=4;
        var mesh=new Mesh{name="Jiangwan river silhouette"};
        if(xyz.Count>=65535)mesh.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
        mesh.SetVertices(xyz);
        mesh.SetUVs(0,coords);
        mesh.SetColors(shades);
        mesh.SetTriangles(indices,0);
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();
        mesh.UploadMeshData(true);
        meshes.Add(mesh);
        bankPaint=new Material(Resources.Load<Shader>("JiangwanBank"));
        bank.AddComponent<MeshFilter>().sharedMesh=mesh;
        var renderer=bank.AddComponent<MeshRenderer>();
        renderer.sharedMaterial=bankPaint;
        renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
    }
}
