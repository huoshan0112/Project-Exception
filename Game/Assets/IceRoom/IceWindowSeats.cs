using System;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// Static window-table props in the metre-based entrance frame of Tools/ice_room.py.
sealed class IceWindowSeats : IDisposable
{
    const float Top=.798f;
    readonly GameObject root;
    readonly Material paper;
    readonly List<Mesh> meshes=new List<Mesh>();
    readonly Dictionary<string,Surface> layers=new Dictionary<string,Surface>();
    readonly Dictionary<string,Material> finishes=new Dictionary<string,Material>();

    // Batch by material, with independent UV islands for the folded paper and curved objects.
    sealed class Surface
    {
        readonly List<Vector3> vertices=new List<Vector3>();
        readonly List<Vector2> uv=new List<Vector2>();
        readonly List<int> indices=new List<int>();
        public void Patch(int w,int h,Func<float,float,Vector3> sample,Rect rect,bool reverse=false){
            int start=vertices.Count;
            for(int y=0;y<=h;y++)for(int x=0;x<=w;x++){
                float u=(float)x/w,v=(float)y/h;
                vertices.Add(sample(u,v));
                uv.Add(new Vector2(rect.x+u*rect.width,rect.y+v*rect.height));
                if(x==w || y==h)continue;
                int a=start+y*(w+1)+x,b=a+1,c=a+w+1,d=c+1;
                if(reverse){indices.Add(a);indices.Add(c);indices.Add(b);indices.Add(b);indices.Add(c);indices.Add(d);}
                else{indices.Add(a);indices.Add(b);indices.Add(c);indices.Add(b);indices.Add(d);indices.Add(c);}
            }
        }
        public Mesh Build(string name){
            var m=new Mesh{name=name};
            m.SetVertices(vertices);m.SetUVs(0,uv);m.SetTriangles(indices,0);
            m.RecalculateNormals();m.RecalculateTangents();m.RecalculateBounds();
            return m;
        }
    }
    static Rect Cut(float x,float y,float w,float h){
        return new Rect(x/1536f,1-(y+h)/1024f,w/1536f,h/1024f);
    }
    static readonly Rect Plain=Cut(51,935,120,39), Kraft=Cut(860,874,130,19);
    static readonly Rect Unit=new Rect(0,0,1,1);
    Surface Layer(string key){
        if(!layers.TryGetValue(key,out var s))layers.Add(key,s=new Surface());
        return s;
    }
    void Wire(string key,Vector3[] path,float radius,Vector3 axis,int sides=10){
        Layer(key).Patch(sides,path.Length-1,(u,v)=>{
            int i=RoundToInt(v*(path.Length-1));
            Vector3 tangent=(path[Min(i+1,path.Length-1)]-path[Max(0,i-1)]).normalized;
            var b=Vector3.Cross(tangent,axis).normalized;
            return path[i]+radius*(Cos(u*2*PI)*Vector3.Cross(b,tangent)+Sin(u*2*PI)*b);
        },Unit);
    }
    void Turn(string key,Vector3 p,params float[] profile){
        int n=profile.Length/2-1;
        Layer(key).Patch(36,n,(u,v)=>{
            int i=2*RoundToInt(v*n);
            return p+new Vector3(profile[i]*Cos(u*2*PI),profile[i+1],-profile[i]*Sin(u*2*PI));
        },Unit);
    }
    void Shade(Vector3 p,float w,float d){
        Layer("Contact").Patch(1,1,(u,v)=>p+new Vector3((u-.5f)*w,0,(.5f-v)*d),Unit);
    }
    void Ring(float x,float z,float r){
        // Broken, nonuniform residue. Modulate the actual stone rather than printing a white square.
        for(int j=0;j<3;j++){
            float start=new[]{.12f,1.23f,4.89f}[j],end=new[]{.92f,4.43f,6.24f}[j];
            Layer("Contact").Patch(36,1,(u,v)=>{
                float t=Lerp(start,end,u);
                float radius=r*(.41f+.006f*Sin(t*5)+v*(.021f+.009f*Cos(t*17)));
                return new Vector3(x+radius*Cos(t),Top,z+radius*Sin(t));
            },new Rect(.47f,.745f,.01f,.19f));
        }
    }
    void Flask(Vector3 p){
        Shade(p,.25f,.25f);
        Turn("Dark",p,0,0,.069f,0,.075f,.004f,.075f,.015f,.071f,.018f);
        Turn("Rose",p,.071f,.014f,.075f,.021f,.076f,.028f,.076f,.242f,.075f,.252f,.073f,.259f,
            .066f,.271f,.052f,.282f,.048f,.288f,.047f,.297f);
        foreach(float y in new[]{.031f,.04f,.226f,.235f})
            Turn("Brass",p,.076f,y,.0769f,y+.0007f,.0769f,y+.0022f,.076f,y+.003f);
        Turn("Dark",p,.049f,.285f,.052f,.29f,.052f,.299f,.048f,.303f);
        Turn("Chrome",p,.049f,.298f,.055f,.301f,.055f,.305f,.052f,.361f,.05f,.366f,.046f,.369f,
            .043f,.369f,.041f,.367f,0,.367f);
        Vector3 away=new Vector3(.25f,0,.968f);
        Vector3 Grip(float z,float y)=>p+away*z+Vector3.up*y;
        Wire("Dark",new[]{Grip(.069f,.079f),Grip(.101f,.079f),Grip(.111f,.083f),
             Grip(.117f,.095f),Grip(.117f,.209f),Grip(.111f,.22f),Grip(.103f,.225f),
             Grip(.069f,.225f)},.012f,Vector3.Cross(Vector3.up,away).normalized,14);
        foreach(string key in new[]{"Brass","Jade"}){
            float r=key=="Brass"?.025f:.022f;
            Layer(key).Patch(36,2,(u,v)=>p+new Vector3(key=="Brass"?-.077f:-.0778f,
                .145f+v*r*1.3f*Sin(2*PI*u),v*r*Cos(2*PI*u)),Unit,true);
        }
    }
    void EveningPaper(){
        Vector3 center=new Vector3(1.674f,Top,2.016f);
        var angle=Quaternion.Euler(0,81,0);
        Vector3 Pos(float x,float z,float y)=>center+angle*new Vector3(x,y,z);
        var sheet=Layer("Paper");
        Shade(center,.575f,.414f);
        for(int n=0;n<5;n++){
            int page=n;
            sheet.Patch(22,28,(u,v)=>{
                float corner=Pow(u,6)*Pow(1-v,5);
                float fold=.0024f*Exp(-Abs(v-.5f)*43);
                float lift=.00085f+.00071f*page+fold+.0008f*Cos(9*u)+.015f*corner;
                return Pos((u-.5f)*.285f+page*.00094f,(v-.5f)*.381f+page*.00127f,lift);
            },n==4?Cut(5,4,758,1016):Plain,true);
        }
        Vector3 Frame(float x,float z,float y)=>Pos(x+.024f,-.105f+z+x*.15f,y);
        foreach(int side in new[]{-1,1}){
            Vector3 Rim(float t,float r)=>Frame(side*.032f+r*.025f*Cos(t),r*.019f*Sin(t),.013f+.003f*Sin(t));
            var rim=new Vector3[49];
            for(int i=0;i<rim.Length;i++)rim[i]=Rim(i*PI/24,1);
            Wire("Ink",rim,.00165f,Vector3.up);
            Layer("Glass").Patch(40,2,(u,v)=>Rim(u*2*PI,v)+Vector3.up*.0014f*(1-v*v),Unit);
            Wire("Brass",new[]{Frame(.055f*side,.006f,.014f),Frame(.066f*side,.009f,.014f),
                Frame(.067f*side,.012f,.006f),Frame(.055f*side,.014f,.006f),
                Frame(-.018f*side,.014f,.006f)},.0013f,Vector3.forward);
            Wire("Ink",new[]{Frame(-.017f*side,.014f,.006f),Frame(-.035f*side,.013f,.006f),
                Frame(-.047f*side,.009f,.006f),Frame(-.055f*side,.004f,.006f)},.0021f,Vector3.up);
        }
        Wire("Brass",new[]{Frame(-.008f,.004f,.014f),Frame(-.004f,.007f,.015f),
            Frame(.004f,.007f,.015f),Frame(.008f,.004f,.014f)},.0016f,Vector3.up);
        sheet.Patch(9,3,(u,v)=>Pos(-.204f+u*.131f-.017f*v,.018f+.054f*v-.024f*u,
            .0059f+.002f*Sin(u*PI)+.003f*Pow(u,5)),Cut(794,542,412,166),true);
        Ring(1.697f,1.747f,.103f);
        Flask(new Vector3(1.974f,Top,2.238f));
    }
    void Takeaway(){
        // Pleated paper gussets close towards the doubled-over rim.
        Vector3 origin=new Vector3(-2.178f,Top,2.014f);
        var angle=Quaternion.Euler(0,78,0);
        Vector3 Bag(float x,float h,float z)=>origin+angle*new Vector3(x,h,z);
        var paperLayer=Layer("Paper");
        Shade(origin,.243f,.202f);
        Vector3 Face(float u,float v,float side){
            float crinkle=.0015f*Sin(u*37+v*4)+.0011f*Sin(18*u-9*v);
            float depth=.047f+.005f*Sin(PI*v)-.045f*SmoothStep(0,1,(v-.52f)*2.1f);
            return Bag((u-.5f)*(.173f+.011f*v),v*(.211f-.006f*u)+crinkle*v,side*(depth+crinkle));
        }
        foreach(int sign in new[]{-1,1}){
            int s=sign;
            paperLayer.Patch(26,19,(u,v)=>Face(u,v,s),s>0?Cut(1209,731,-418,282):Kraft,s<0);
            paperLayer.Patch(6,19,(u,v)=>{
                var a=Face(s<0?0:1,v,-1);
                var b=Face(s<0?0:1,v,1);
                return Vector3.Lerp(a,b,u)-angle*Vector3.right*(s*.024f*(1-Abs(u*2-1))*v);
            },Kraft,s>0);

            paperLayer.Patch(26,2,(u,v)=>Face(u,1,s)+angle*new Vector3(0,-.018f+.019f*v,s*(.008f-.005f*v)),
                Kraft,s<0);
        }
        for(int i=0;i<9;i++){
            var p=new Vector3(-1.915f+.092f*Sin(i*14.1f),.8155f,1.834f+.092f*Cos(i*14.1f));
            float r=.0017f+.001f*(1+Sin(i*7));
            Turn("Canvas",p,0,0,r,0,r*.69f,r,.0002f,r*1.42f);
        }
        Ring(-1.927f,1.591f,.108f);
    }
    void Calendar(){
        var layer=Layer("Paper");
        const float z=1.583f;
        for(int i=0;i<7;i++){
            int page=i;
            layer.Patch(12,12,(u,v)=>new Vector3(3.797f-.003f*page-.012f*Pow(1-v,5)*Pow(u,3),
                1.816f+.523f*v+.00054f*page,z+(.5f-u)*.414f),page==6?Cut(786,2,408,516):Plain,true);
        }
        var apex=new Vector3(3.782f,2.47f,z);
        foreach(float side in new[]{-1,1}){
            Wire("Ink",new[]{apex,new Vector3(3.774f,2.34f,z+side*.17f)},.0022f,Vector3.right);
        }
        Wire("Brass",new[]{new Vector3(3.79f,2.47f,z),new Vector3(3.764f,2.47f,z)},.009f,Vector3.up);
        Wire("Dark",new[]{new Vector3(3.783f,2.34f,z-.214f),new Vector3(3.783f,2.34f,z+.214f)},.011f,Vector3.up);
    }
    public IceWindowSeats(Transform shop){
        var atlas=Resources.Load<Texture2D>("IcePrints");
        if(!atlas)throw new InvalidOperationException("Missing IcePrints");
        foreach(var part in shop.GetComponentsInChildren<MeshRenderer>()){
            var mat=part.sharedMaterial;
            if(mat)finishes[mat.name]=mat;
        }
        paper=new Material(finishes["Ceiling"]){name="Paper"};
        paper.SetTexture("_BaseMap",atlas);
        paper.SetColor("_BaseColor",Color.white);
        paper.SetFloat("_Smoothness",.13f);
        finishes.Add("Paper",paper);
        root=new GameObject("Window seats");
        root.transform.SetParent(shop,false);
        EveningPaper();Takeaway();Calendar();
        foreach(var pair in layers){
            var name="Seats_"+pair.Key;
            var piece=new GameObject(name);
            piece.transform.SetParent(root.transform,false);
            var mesh=pair.Value.Build(name);
            meshes.Add(mesh);
            piece.AddComponent<MeshFilter>().sharedMesh=mesh;
            var renderer=piece.AddComponent<MeshRenderer>();
            renderer.sharedMaterial=finishes[pair.Key];
            if(pair.Key=="Contact" || pair.Key=="Glass")
                renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        }
    }
    public void Show(bool enabled)=>root.SetActive(enabled);
    public void Dispose(){
        UnityEngine.Object.Destroy(root);
        foreach(var m in meshes)UnityEngine.Object.Destroy(m);
        UnityEngine.Object.Destroy(paper);
    }
}
