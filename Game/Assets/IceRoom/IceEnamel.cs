using System;
using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;

// Hand-drawn shop lettering and the river frieze share a tiny indexed
// enamel palette. Bake each wall to a single static mesh at construction.
sealed partial class IceEnamel : IDisposable
{
    readonly List<Vector3> xyz=new List<Vector3>();
    readonly List<Vector2> uv=new List<Vector2>();
    readonly List<int> indices=new List<int>();
    readonly Material paint;
    readonly Texture2D colors;
    readonly List<Mesh> meshes=new List<Mesh>();
    readonly List<GameObject> panels=new List<GameObject>();
    readonly Transform parent;
    const int Cream=0,Gold=1,Edge=2,Ink=3,Sea=4,Hills=5,Red=6,Smoke=7;
    public IceEnamel(Transform shop){
        parent=shop;
        colors=new Texture2D(16,1,TextureFormat.RGBA32,false){
            name="Jiangwan sign enamels",filterMode=FilterMode.Point,wrapMode=TextureWrapMode.Clamp
        };
        colors.SetPixels32(new[]{
            new Color32(255,232,174,255),new Color32(232,165,71,255),
            new Color32(92,38,29,255),new Color32(20,68,63,255),
            new Color32(47,124,119,255),new Color32(120,164,144,255),
            new Color32(180,66,37,255),new Color32(225,208,163,255),
            new Color32(249,243,221,255),new Color32(223,210,181,255),
            new Color32(193,167,129,255),new Color32(118,98,72,255),
            new Color32(192,111,42,255),new Color32(239,174,79,255),
            new Color32(72,55,44,255),new Color32(101,135,136,255)});
        colors.Apply(false,true);
        paint=new Material(Shader.Find("Universal Render Pipeline/Lit"));
        paint.SetTexture("_BaseMap",colors);
        paint.SetFloat("_Smoothness",.36f);
        Fascia();
        Mount("Raised characters",new Vector3(0,4.16f,-2.255f),false);
        Ferry();
        Mount("Jiangwan ferry",new Vector3(0,3.279f,.107f),true,false);
        Grocer();
        Mount("Grocer across Jiangwan Road",new Vector3(0,0,-15.52f),true);
    }
    void Mount(string title,Vector3 at,bool inward,bool castShadows=true){
        var mesh=new Mesh{name=title};
        mesh.SetVertices(xyz);mesh.SetUVs(0,uv);mesh.SetTriangles(indices,0);
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();
        mesh.UploadMeshData(true);
        meshes.Add(mesh);
        var panel=new GameObject(title);
        panels.Add(panel);
        panel.transform.SetParent(parent,false);
        panel.transform.SetPositionAndRotation(at,Quaternion.Euler(0,inward?180:0,0));
        panel.AddComponent<MeshFilter>().sharedMesh=mesh;
        var surface=panel.AddComponent<MeshRenderer>();
        surface.sharedMaterial=paint;
        if(!castShadows)surface.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        xyz.Clear();uv.Clear();indices.Clear();
    }
    public void Dispose(){
        foreach(var item in panels)Object.Destroy(item);
        foreach(var m in meshes)Object.Destroy(m);
        Object.Destroy(paint);Object.Destroy(colors);
    }
    void Quad(Vector3 a,Vector3 b,Vector3 c,Vector3 d,int tint){
        int i=xyz.Count;
        xyz.Add(a);xyz.Add(b);xyz.Add(c);xyz.Add(d);
        for(int n=0;n<4;n++)uv.Add(new Vector2((tint+.5f)/colors.width,.5f));
        indices.Add(i);indices.Add(i+1);indices.Add(i+2);
        indices.Add(i+2);indices.Add(i+3);indices.Add(i);
    }
    // Centimetre coordinates, Y up. Bevels on the lettering catch side sun.
    void Band(float x,float y,float u,float v,float width,float end,int tint,float depth,bool raised=false){
        var dir=new Vector3(u-x,v-y,0).normalized;
        var normal=new Vector3(-dir.y,dir.x,0);
        var p=new Vector3(x,y,-depth)*.01f;
        var q=new Vector3(u,v,-depth)*.01f;
        Vector3 a=p+normal*(width*.005f),b=q+normal*(end*.005f);
        Vector3 c=q-normal*(end*.005f),d=p-normal*(width*.005f);
        Quad(a,b,c,d,tint);
        if(!raised)return;
        var outline=new[]{a,b,c,d};
        var bevel=new Vector3[4];
        for(int i=0;i<4;i++)
            bevel[i]=outline[i]+.0026f*((i==0||i==3?-dir:dir)+(i<2?normal:-normal)+Vector3.forward);
        for(int i=0;i<4;i++){
            int j=(i+1)%4;
            Quad(outline[j],outline[i],bevel[i],bevel[j],Gold);
            var back=Vector3.forward*(.01f*depth-.0026f);
            Quad(bevel[j],bevel[i],bevel[i]+back,bevel[j]+back,Edge);
        }
    }
    void Stripe(float x,float y,float u,float v,float w,int color,float depth){
        Band(x,y,u,v,w,w,color,depth);
    }
    void Disk(float x,float y,float r,int tint,float depth){
        for(int i=0;i<12;i++){
            float a=i*Mathf.PI/12,b=(i+1)*Mathf.PI/12;
            float l=r*Mathf.Cos(a),h=r*Mathf.Cos(b);
            Band(x+l,y,x+h,y,2*r*Mathf.Sin(a),2*r*Mathf.Sin(b),tint,depth);
        }
    }

    void Fascia(){
        float center=-134;
        // Each stroke is specified on a 100 unit calligrapher's square.
        void S(float x,float y,float u,float v,float width=9,float taper=0){
            float X(float i){return center+(i-50)*.711f;}
            float Y(float j){return (50-j)*.644f;}
            Band(X(x),Y(y),X(u),Y(v),width*.644f,(taper==0?width:taper)*.644f,Cream,3.3f,true);
        }
        // 岭
        S(8,33,8,83,8);S(8,79,35,76,8);S(21,10,21,78,10);S(35,30,35,81,7);
        S(65,5,39,43,12,6);S(63,10,95,42,6,13);
        S(60,34,71,46,7,10);S(43,54,87,53,8);
        S(86,52,67,80,11,7);S(50,70,79,94,6,13);
        // 南
        center=-45;
        S(6,19,94,16,8);S(50,4,48,34,13,9);S(14,34,14,95,11);
        S(12,35,88,33,7);S(86,31,86,91,11);S(87,90,72,87,11,5);
        S(33,42,39,53,7,10);S(67,41,60,54,10,6);S(26,56,74,55,7);
        S(24,72,76,71,7);S(50,55,50,93,10);
        // 冰
        center=45;
        S(8,14,24,30,8,13);S(10,86,26,50,14,6);
        S(28,41,48,39,8);S(47,37,39,64,10,8);S(40,62,24,83,9,5);
        S(56,5,56,91,12);S(56,90,39,86,11,5);
        S(60,36,74,67,7,11);S(73,64,94,84,10,14);S(88,24,68,47,13,6);
        // 室
        center=134;
        S(45,4,54,15,8,12);S(9,18,92,16,8);S(11,15,10,35,10);S(89,15,87,33,11);
        S(24,33,76,32,7);S(43,34,27,53,11,7);S(20,54,77,50,8);
        S(63,40,80,58,6,11);S(50,54,50,89,11);S(17,70,83,68,8);
        S(6,90,94,88,9);
        // Gold lines narrow towards the lamp brackets.
        foreach(int s in new[]{-1,1}){
            foreach(int y in new[]{-21,21}){
                Band(s*221,y,s*271,y,.5f,1.6f,Gold,.5f);
                Band(s*297,y,s*347,y,1.6f,.5f,Gold,.5f);
                Disk(s*284,y,2.6f,Gold,.5f);
            }
        }
    }
    // A faded vitreous enamel panorama over the door. The dark lower hull,
    // ochre sun and the arcade roofs are readable from the back of the shop.
    void Ferry(){
        Stripe(-274,0,274,0,74,Ink,.12f);
        Stripe(-272,0,272,0,70,Gold,.29f);
        Stripe(-271,0,271,0,68,Smoke,.46f);
        Disk(56,10,19,Red,.62f);
        // Shoreline under the hills. Draw continuous strips to avoid seams.
        void Ridge(float[] peaks,int tint,float z){
            float step=538f/(peaks.Length-1);
            for(int i=0;i<peaks.Length-1;i++){
                float a=-269+step*i,b=a+step;
                Quad(new Vector3(a,peaks[i],-z)*.01f,new Vector3(b,peaks[i+1],-z)*.01f,
                    new Vector3(b,-11,-z)*.01f,new Vector3(a,-11,-z)*.01f,tint);
            }
        }
        Ridge(new float[]{9,7,11,19,12,15,21,15,9,11,6,4,5,3,0,4,6,11,10,19,14,11,16,13,6,8},Hills,.8f);
        Ridge(new float[]{3,6,1,-1,3,7,5,2,-2,1,-3,-5,-4,-5,-5,-4,-1,-4,1,5,3,8,4,6,1,-2,3},Sea,1);
        // Quayside buildings, colonnades and mooring posts.
        for(int bank=-1;bank<=1;bank+=2){
            for(int i=0;i<7;i++){
                float x=bank*(122+i*19);
                float h=2+(i*13+bank*5+19)%10;
                Stripe(x-9,-5+h*.5f,x+9,-5+h*.5f,h+10,Ink,1.15f);
                Stripe(x-10,h,x+10,h,1.5f,Ink,1.17f);
                for(int j=-1;j<=1;j++){
                    Stripe(x+j*5,h-2,x+j*5,h-5,2,Smoke,1.3f);
                    Stripe(x+j*5,-4,x+j*5,-10,3,Gold,1.3f);
                }
            }
            foreach(int x in new[]{96,103,240,247})
                Stripe(bank*x,-12,bank*x,1,2,Ink,1.35f);
        }
        Stripe(-269,-21,269,-21,22,Sea,1.5f);
        for(int i=0;i<41;i++){
            float x=-261+(i*83)%503,y=-13-(i*7)%18;
            Stripe(x,y,x+7+i%6*3,y,1.1f,i%3==0?Smoke:Hills,1.65f);
        }
        // Two decks, wheelhouse, exhaust stack and a pennant.
        Stripe(-61,-5,29,-5,14,Cream,1.8f);
        Stripe(-64,2,32,2,3,Ink,2);
        for(int i=0;i<12;i++)
            Stripe(-55+i*7.1f,-1,-55+i*7.1f,-8,4.4f,Ink,2);
        Stripe(-47,7,18,7,9,Cream,2.2f);
        for(int i=0;i<9;i++)
            Stripe(-42+i*7,4,-42+i*7,10,4,Sea,2.4f);
        Stripe(-50,12,21,12,2.2f,Ink,2.5f);
        Stripe(-24,13,-24,22,7,Red,2.5f);
        Stripe(-24,21,-24,24,8,Ink,2.65f);
        Stripe(8,13,8,29,1.3f,Ink,2.65f);
        Band(8,26,-3,25,5,.25f,Red,2.85f);
        Stripe(-60,-14,31,-14,10,Ink,2.9f);
        Band(28,-14,46,-9,10,.8f,Ink,2.9f);
        Band(-60,-14,-71,-10,10,.8f,Ink,2.9f);
        Stripe(-64,-11,36,-11,2.3f,Red,3.1f);
        Stripe(-78,-20,35,-20,2,Smoke,3.3f);
        Stripe(-58,-24,1,-24,1.6f,Hills,3.3f);
        for(int i=0;i<3;i++){
            float x=-119+i*18,y=19+i%2*6;
            Band(x,y,x-7,y+3,2.2f,.5f,Ink,1.3f);
            Band(x,y,x+6,y+4,2.2f,.5f,Ink,1.3f);
        }
        foreach(int x in new[]{-267,-90,90,267})
            foreach(int y in new[]{-29,29})Disk(x,y,1.3f,Edge,3.4f);
    }
    // The small grocer opposite fills the doorway from behind the till.
    // Everything below the canopy stays behind the existing kerb-side
    // collision plane (27 cm from this origin). Local units are centimetres.
    void Grocer(){
        Vector3 Point(float x,float y,float z){return new Vector3(x,y,-z)*.01f;}
        void Box(float x,float y,float z,float w,float h,float depth,int color){
            float l=x-w/2,r=x+w/2,t=y+h/2,b=y-h/2;
            Vector3 a=Point(l,t,z),c=Point(r,t,z),e=Point(r,b,z),f=Point(l,b,z);
            var back=new Vector3(0,0,depth*.01f);
            Quad(a,c,e,f,color);
            Quad(c,a,a+back,c+back,color);Quad(f,e,e+back,f+back,color);
            Quad(a,f,f+back,a+back,color);Quad(e,c,c+back,e+back,color);
        }
        // The original metal hood projects 60 cm. A retractable cotton
        // extension slopes from it and has a sewn scalloped hem.
        for(int i=0;i<19;i++){
            float x=(i-9)*20,l=x-10,r=x+10;
            float EdgeY(float v){return 254+2*v*v/36100;}
            int color=i%2==0?Red:Smoke;
            var tl=Point(l,291,58);var tr=Point(r,291,58);
            var bl=Point(l,EdgeY(l),123);var br=Point(r,EdgeY(r),123);
            Quad(tl,tr,br,bl,color);
            Quad(bl,br,tr,tl,color);
            for(int j=0;j<5;j++){
                float a=l+j*4,b=a+4;
                float Hem(float v){return EdgeY(v)-12-6*Mathf.Sqrt(Mathf.Max(0,1-(v-x)*(v-x)*.01f));}
                Quad(Point(a,EdgeY(a),123),Point(b,EdgeY(b),123),
                     Point(b,Hem(b),124),Point(a,Hem(a),124),color);
            }
        }
        Box(0,255,123,381,3,4,Edge);
        foreach(int side in new[]{-1,1}){
            float x=side*181;
            var a=Point(x,202,0);var b=Point(x,253,122);
            var d=Vector3.up*.035f;
            Quad(a,b,b+d,a+d,Ink);Quad(a+d,b+d,b,a,Ink);
            Box(x,145,6,6,289,10,Ink);
        }

        // Old painted sill, with one bay converted into a cold drinks case.
        Box(-105,51,4,139,101,7,Sea);
        Box(-105,101,14,145,7,18,Edge);
        foreach(int x in new[]{-157,-131,-105,-79,-53})
            Box(x,50,7,4,90,3,Ink);
        Box(-105,130,9,140,6,12,Ink);
        Box(-105,230,8,142,9,10,Ink);
        for(int i=0;i<3;i++){
            float x=-151+i*46;
            Box(x,117,15,43,25,14,i==1?Edge:Red);
            for(int j=0;j<3;j++)Box(x,108+j*8,16,39,3,1,Gold);
            Box(x,128,17,12,7,1,Cream);
        }
        // Recessed rack, crown and side returns. Distinct bottle heights
        // keep the silhouette legible without individual bottle renderers.
        Box(127,110,20,91,218,24,Red);
        Box(127,114,21,79,155,1,Ink);
        Box(127,203,21,76,18,1,Cream);
        Disk(127,203,7,Gold,22);
        Band(128,207,136,211,3,1,Sea,22.3f);
        for(int i=0;i<3;i++)Box(127,11+i*6,21,62,3,1,Edge);
        for(int row=0;row<5;row++){
            float y=40+row*30;
            Box(127,y,25,76,3,4,Smoke);
            for(int i=0;i<6;i++){
                if((i+row*3)%11==3)continue;
                float x=97+i*12,h=13+(i*2+row*3)%5;
                int tint=row==0||row==3?Sea:row==2?Gold:Red;
                Box(x,y+2+h*.5f,23,9,h,2,tint);
                Box(x,y+4+h,23,4,7,2,tint);
                Box(x,y+7+h,24,5,2,1,Smoke);
                Box(x,y+9,24,9,5,1,(row+i)%3==0?Gold:Cream);
            }
        }
        // The narrow display alongside the door carries a round soda sign.
        Box(57,171,8,41,116,11,Sea);
        Disk(57,177,19,Ink,10);Disk(57,177,17,Cream,10.4f);
        Disk(57,175,12,Gold,11);
        Band(55,185,66,191,6,1,Sea,11.6f);
        Box(57,129,9,30,4,1,Cream);
        foreach(int side in new[]{-1,1})Box(side*36,122,8,5,244,10,Ink);
    }
}
