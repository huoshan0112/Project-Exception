using System;
using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;

// Geometry and collision share coordinates. Each corner is batched by
// finish, with its own bounds so Unity can cull the walk behind the shops.
sealed partial class IceDistrict : IDisposable
{
    readonly Transform root;
    readonly Func<string,float,float,float,float,TextMesh> sign;
    readonly Dictionary<string,Material> finishes=new Dictionary<string,Material>();
    readonly List<Mesh> meshes=new List<Mesh>();
    readonly List<Vector3> positions=new List<Vector3>();
    readonly List<Vector2> uv=new List<Vector2>();
    readonly Dictionary<string,List<int>> faces=new Dictionary<string,List<int>>();
    GameObject cell;
    GameObject river;
    Transform marks;
    readonly List<Renderer> dining=new List<Renderer>();
    bool hidden;
    readonly bool ferry=Array.IndexOf(Environment.GetCommandLineArgs(),"-iceFerry")>=0;

    public void DiningVisible(bool visible){
        bool next=!visible;
        if(hidden==next)return;
        hidden=next;
        foreach(var item in dining)if(item)item.forceRenderingOff=hidden;
    }

    // Through the new side door the wall mirror turns edge-on and then
    // faces away. Keep the breakfast tables visible through the aperture,
    // but let the shopfront fall back to the existing room probes. The
    // cabinet in line with the doorway keeps its separate close-up rule.
    public float TeaReflection(Vector3 eye,bool silvered){
        if(!ferry || eye.z<4.54f || eye.x> -3.44f)return 1;
        float side=Mathf.InverseLerp(silvered?-3.44f:-3.74f,silvered?-3.718f:-4.39f,eye.x);
        float along=Mathf.InverseLerp(4.54f,4.95f,eye.z);
        return 1-Mathf.SmoothStep(0,1,side*along);
    }

    // These meshes have their final transforms after the district is built.
    // Their screen motion comes entirely from the eye. Reusing object matrices
    // here produced spurious velocities even on a stationary camera. Keep
    // object vectors for animated meshes and all parts of each pocket door.
    public void SetFixedMotion(Transform rotor){
        int fixedCount=0,movingCount=0;
        foreach(var mesh in root.parent.GetComponentsInChildren<MeshRenderer>(true)){
            var t=mesh.transform;
            bool animated=t.IsChildOf(rotor);
            foreach(var door in pockets){
                if(t.IsChildOf(door.leaf)){animated=true;break;}
            }
            if(animated){movingCount++;continue;}
            if(mesh.motionVectorGenerationMode!=MotionVectorGenerationMode.Object)continue;
            mesh.motionVectorGenerationMode=MotionVectorGenerationMode.Camera;
            fixedCount++;
        }
        Debug.Log($"ICE_FIXED_MOTION {fixedCount} {movingCount} {pockets.Count}");
    }

    // These lights were authored at fixed power. Keep the near side fully
    // lit, then taper just beyond the former boundary. Cache once at startup.
    sealed class RoomLamps
    {
        readonly GameObject parent;
        readonly Light[] lamps;
        readonly float[] level;
        float last=1;

        public RoomLamps(GameObject group){
            parent=group;
            lamps=group.GetComponentsInChildren<Light>(true);
            level=new float[lamps.Length];
            for(int i=0;i<lamps.Length;i++)level[i]=lamps[i].intensity;
        }
        public void Apply(float edge,bool stepped){
            float weight=stepped?(edge>0?1:0):Mathf.SmoothStep(0,1,Mathf.InverseLerp(-2.4f,0,edge));
            if(weight==last)return;
            last=weight;
            if(weight>0){
                for(int i=0;i<lamps.Length;i++)lamps[i].intensity=weight*level[i];
            }
            if(parent.activeSelf!=(weight>0))parent.SetActive(weight>0);
        }
    }
    readonly RoomLamps teaLightGroup,studioLightGroup;
    public void SelectRoomLights(Vector3 eye,bool stepped=false){
        teaLightGroup?.Apply(Mathf.Min(5-eye.x,Mathf.Min(eye.z+6,18-eye.z)),stepped);
        studioLightGroup?.Apply(Mathf.Min(Mathf.Min(eye.x-4.2f,13-eye.x),
            Mathf.Min(eye.z+7.4f,14-eye.z)),stepped);
    }

    public bool Select(Vector3 eye){
        if(ferry)SelectPier(eye);
        SelectRoomLights(eye);
        // The bank mesh spans the valley. Its large bounds would otherwise
        // intersect the shop frustum even behind both rows of houses.
        bool open=eye.x>10.85f && eye.z>-4;
        if(river.activeSelf!=open)river.SetActive(open);
        float distance=(eye-new Vector3(13.247f,.84f,3.762f)).sqrMagnitude;
        bool readable=distance<(marks.gameObject.activeSelf?30:25);
        if(readable!=marks.gameObject.activeSelf)marks.gameObject.SetActive(readable);
        bool behind=eye.z>10.44f || (eye.z>0 && Mathf.Abs(eye.x)>4.04f) ||
                    (eye.z> -2.31f && eye.x>10.89f);
        // From the annex the arch can frame the tea counter right across
        // the old west wall. Keep the original dining room in that view.
        if(ferry && eye.x< -3.76f && eye.x> -16.85f && eye.z>4.54f && eye.z<12.25f && eye.y<4)
            behind=false;
        // The upper floor is continuous across the front room. The
        // three real upstairs windows have their own single-pass glass.
        if(ferry && eye.y>4.06f && eye.z> -1.84f && eye.x<4)behind=true;
        DiningVisible(!behind);
        return behind;
    }

    public IceDistrict(Transform shop,Func<string,float,float,float,float,TextMesh> label){
        sign=label;
        root=new GameObject("Old ferry neighbourhood").transform;
        root.SetParent(shop,false);
        foreach(var r in shop.GetComponentsInChildren<MeshRenderer>()){
            // Only omit items entirely behind the closed masonry. Keep
            // outer walls, sill and roof casting into the alleys.
            var box=r.bounds;
            if(r.enabled && !r.forceRenderingOff && box.min.x> -3.79f && box.max.x<3.79f &&
               box.min.y>-.02f && box.max.y<3.87f && box.min.z>.028f && box.max.z<10.2f)
                dining.Add(r);
            var tokens=r.name.Split('_');
            if(tokens.Length==2 && !finishes.ContainsKey(tokens[1]))
                finishes.Add(tokens[1],r.sharedMaterial);
        }
        foreach(var b in shop.Find("Collision").GetComponents<BoxCollider>()){
            if((Mathf.Abs(b.center.z+1.47f)<.001f && Mathf.Abs(b.size.x-4.2f)<.001f) ||
               (Mathf.Abs(b.center.x-8)<.001f && Mathf.Abs(b.size.z-13.7f)<.001f))
                b.enabled=false;
        }
        finishes.Add("River",new Material(Resources.Load<Shader>("IceEstuary")));
        Lanes();
        Square();
        ContactSheets();
        if(ferry)Ferry(shop);
        else Quay();
        if(teaLamps)teaLightGroup=new RoomLamps(teaLamps);
        if(studioLamps)studioLightGroup=new RoomLamps(studioLamps);
        Flush();
    }
    public void Dispose(){
        ReleaseRoomScreens();
        DiningVisible(true);
        foreach(var mesh in meshes)Object.Destroy(mesh);
        Object.Destroy(finishes["River"]);
        ReleaseFerryMaterials();
        if(bankPaint)Object.Destroy(bankPaint);
        if(plaster)Object.Destroy(plaster);
        if(panes)Object.Destroy(panes);
        if(root)Object.Destroy(root.gameObject);
    }
    void Cell(string name){
        Flush();
        cell=new GameObject(name);
        cell.transform.SetParent(root,false);
    }
    void Flush(){
        if(positions.Count==0)return;
        var mesh=new Mesh{name=cell.name};
        if(positions.Count>=65535)mesh.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
        meshes.Add(mesh);
        mesh.SetVertices(positions);
        mesh.SetUVs(0,uv);
        mesh.subMeshCount=faces.Count;
        var mats=new Material[faces.Count];
        int i=0;
        foreach(var part in faces){
            mats[i]=finishes[part.Key];
            mesh.SetTriangles(part.Value,i++,false);
        }
        mesh.RecalculateNormals();
        mesh.RecalculateTangents();
        mesh.RecalculateBounds();
        mesh.UploadMeshData(true);
        cell.AddComponent<MeshFilter>().sharedMesh=mesh;
        cell.AddComponent<MeshRenderer>().sharedMaterials=mats;
        positions.Clear();uv.Clear();faces.Clear();
    }
    void Face(string key,Vector3 p,Vector3 u,Vector3 v){
        if(!faces.TryGetValue(key,out var indices))
            faces.Add(key,indices=new List<int>());
        int n=positions.Count;
        positions.Add(p);positions.Add(p+u);positions.Add(p+u+v);positions.Add(p+v);
        Vector2 o=new Vector2(Vector3.Dot(p,u.normalized),Vector3.Dot(p,v.normalized));
        Vector2 w=Vector2.right*u.magnitude,h=Vector2.up*v.magnitude;
        uv.Add(o);uv.Add(o+w);uv.Add(o+w+h);uv.Add(o+h);
        indices.Add(n);indices.Add(n+1);indices.Add(n+2);
        indices.Add(n);indices.Add(n+2);indices.Add(n+3);
    }
    void Block(Vector3 at,Vector3 size,Quaternion rotation){
        var obj=cell;
        if(rotation!=Quaternion.identity){
            obj=new GameObject("Incline or return");
            obj.transform.SetParent(cell.transform,false);
            obj.transform.SetPositionAndRotation(at,rotation);
            at=Vector3.zero;
        }
        var collider=obj.AddComponent<BoxCollider>();
        collider.center=at;collider.size=size;
    }
    void Box(string key,float x,float y,float z,float w,float h,float d,bool solid=false,float yaw=0,float slope=0){
        var q=Quaternion.Euler(slope,yaw,0);
        var a=q*Vector3.right*w;
        var b=q*Vector3.up*h;
        var c=q*Vector3.forward*d;
        var center=new Vector3(x,y,z);
        var p=center-(a+b+c)*.5f;
        Face(key,p,b,a);Face(key,p+c,a,b);
        Face(key,p,c,b);Face(key,p+a,b,c);
        Face(key,p,a,c);Face(key,p+b,c,a);
        if(solid)Block(center,new Vector3(w,h,d),q);
    }
    void Label(string words,float x,float h,float z,float size,float angle=0){
        var text=sign(words,x,h,z,size);
        text.transform.rotation=Quaternion.Euler(0,angle,0);
        text.transform.SetParent(cell.transform,true);
    }
    // End points on the centre line. The long side runs along local Z.
    void Run(string mat,float x,float z,float u,float v,float y,float height,float thick,bool solid=false){
        float dx=u-x,dz=v-z,angle=Mathf.Atan2(dx,dz)*Mathf.Rad2Deg;
        Box(mat,(x+u)/2,y,(z+v)/2,thick,height,Mathf.Sqrt(dx*dx+dz*dz),solid,angle);
    }

    void Lanes(){
        foreach(int s in new[]{1,-1}){
            Cell(s>0?"Photographer's passage":"Ironmonger's passage");
            float axis=s*5.14f;
            if(ferry && s<0){
                Box("Lime",s*6.11f,1.56f,-1.06f,.41f,3.12f,2.84f,true);
                Block(new Vector3(s*8.58f,1.5f,.01f),new Vector3(4.6f,3,4.89f),Quaternion.identity);
                foreach(float x in new[]{4.04f,5.923f})
                    Block(new Vector3(s*x,1.33f,-2.193f),new Vector3(.154f,2.66f,.13f),Quaternion.identity);
                Box("Lamp",axis,3.705f,-.582f,.814f,.072f,.14f);
                Box("Jade",axis,3.775f,-.582f,1.003f,.081f,.223f);
                continue;
            }
            // Street paving ends at z=0. A 1:14 ramp gives handcarts
            // access to the raised court without entering the kitchen.
            Box("Stone",axis,-.09f,2.5f,2.35f,.18f,5);
            const float rise=.39f,length=5.46f;
            float slope=-Mathf.Atan2(rise,length)*Mathf.Rad2Deg;
            float d=Mathf.Sqrt(rise*rise+length*length);
            Box("Stone",axis,rise*.5f-.09f,7.736f,2.35f,.18f,d,true,0,slope);
            // The existing floor remains below the new stone ramp.
            Box("Lime",s*6.11f,1.56f,-1.06f,.41f,3.12f,2.84f,true);
            if(!ferry){
                Block(new Vector3(s*8.58f,1.5f,.01f),new Vector3(4.6f,3,4.89f),Quaternion.identity);
                Box("Lime",s*8.55f,3.51f,7.79f,4.51f,7.48f,10.58f,true);
            }
            Box("Tile",s*6.284f,.84f,6.54f,.044f,1.68f,8.13f);
            Box("Jade",s*6.235f,1.69f,6.54f,.095f,.081f,8.13f);
            foreach(float x in new[]{4.04f,5.923f})
                Block(new Vector3(s*x,1.33f,-2.193f),new Vector3(.154f,2.66f,.13f),Quaternion.identity);
            // Stone joints and a service drain run with the grade.
            for(int j=0;j<18;j++){
                float z=.314f+j*.577f;
                float y=.002f+Mathf.Max(0,(z-5)/14);
                Box("Dark",axis,y,z,2.24f,.003f,.014f,false,0,z>5?slope:0);
                for(int k=0;k<3;k++)
                    Box("Dark",s*4.192f,y,z+(k-1)*.055f,.214f,.005f,.021f,false,0,z>5?slope:0);
            }
            for(int j=0;j<3;j++){
                float z=3.61f+j*3.06f;
                // Shutters and lintels at the neighbouring upper landing.
                Box("Dark",s*6.25f,4.99f,z,.134f,1.93f,1.68f);
                for(int k=0;k<2;k++){
                    Box(j==1?"WarmPane":"Ink",s*6.17f,5,z+.372f*(2*k-1),.061f,1.776f,.682f);
                    Box("Jade",s*6.119f,5.34f,z+.372f*(2*k-1),.052f,.059f,.709f);
                }
                Box("Lime",s*6.132f,3.995f,z,.496f,.182f,1.96f);
                Box("Chrome",s*6.20f,3.52f,z+1.04f,.072f,6.93f,.092f);
                for(int k=0;k<4;k++)
                    Box("Dark",s*6.20f,.72f+1.67f*k,z+1.04f,.132f,.052f,.139f);
            }
            // Low side door, meter bank, conduit and lamp.
            Box("Wood",s*6.221f,1.309f,5.51f,.132f,2.31f,1.42f);
            for(int k=0;k<9;k++)Box("Jade",s*6.142f,1.32f,4.91f+.15f*k,.063f,2.14f,.138f);
            Box("Brass",s*6.064f,1.25f,5.98f,.13f,.064f,.07f);
            for(int k=0;k<3;k++){
                float z=7.32f+k*.343f;
                Box("Chrome",s*6.139f,2.15f,z,.211f,.425f,.307f);
                Box("Ink",s*6.028f,2.183f,z,.024f,.125f,.19f);
                Box("Jade",s*6.18f,2.891f,z,.053f,1.084f,.042f);
            }
            Box("Lamp",axis,3.705f,-.582f,.814f,.072f,.14f);
            Box("Jade",axis,3.775f,-.582f,1.003f,.081f,.223f);
            Box("Wood",axis,3.556f,2.53f,2.36f,.418f,.324f);
        }
        Court();
    }

    void Court(){
        Cell("Upper yard");
        Box("Stone",0,.28f,13.47f,12.68f,.22f,6.08f,true);
        // An offset stoop keeps the cart line between the two ramps clear.
        Box("Tile",1.12f,.497f,15.92f,5.03f,.219f,1.184f,true);
        Box("Jade",1.12f,.608f,15.37f,5.03f,.036f,.119f);
        for(int i=-1;i<=1;i++){
            float x=i*4.24f,z=i==0?17.88f:18.58f;
            float height=i==0?9.36f:i==1?7.12f:10.31f;
            Box(i==1?"Lime":i<0?"Tile":"Paint",x,height*.5f,z,4.24f,height,4.02f,true);
            Box("Lime",x,height,z-1.93f,4.3f,.18f,.814f);
            Box("Jade",x,1.005f,z-2.038f,4.24f,1.25f,.081f);
            Box("Tile",x,1.631f,z-2.111f,4.24f,.095f,.106f);
            float door=x-.88f;
            Box("Wood",door,1.632f,z-2.165f,1.51f,2.509f,.194f);
            for(int j=0;j<9;j++)
                Box(i!=0?"Jade":"Rose",door-.533f+j*.133f,1.636f,z-2.274f,.125f,2.339f,.04f);
            Box("Brass",door+.389f,1.449f,z-2.319f,.083f,.055f,.073f);
            Box("Dark",door,3.011f,z-2.16f,1.83f,.163f,1.131f);
            Box("Lamp",door,2.918f,z-2.493f,.416f,.061f,.14f);
            for(int j=0;j<(i==1?2:3);j++){
                float y=1.997f+j*2.691f;
                for(int k=j==0?1:0;k<2;k++){
                    float u=x+.96f*(2*k-1);
                    Box("Jade",u,y,z-2.121f,1.509f,1.665f,.196f);
                    Box(j==1 && k!=0?"WarmPane":"Dark",u,y,z-2.236f,1.403f,1.448f,.078f);
                    for(int bar=-2;bar<=2;bar++)
                        Box("Jade",u+.242f*bar,y,z-2.316f,.037f,1.55f,.046f);
                    Box("Lime",u,y-.851f,z-2.219f,1.702f,.119f,.476f);
                }
            }
            Box("Lime",x,3.641f,z-2.422f,4.144f,.163f,1.425f);
            Box("Jade",x,4.589f,z-3.095f,4.13f,.059f,.062f);
            for(int bar=-10;bar<=10;bar++)
                Box("Jade",x+.198f*bar,4.134f,z-3.095f,.034f,.91f,.038f);
            // Folded linen on the rail. Vary both the drop and overlap.
            for(int j=0;j<3;j++){
                float u=x+Mathf.Sin(i*3)*.73f+(j-1)*.618f;
                float len=.47f+.19f*(j+1);
                Box(j==0?"Cotton":j==1?"Canvas":"Jade",u,4.63f-len*.5f,z-3.153f,.557f,len,.041f);
                Box("Wood",u-.152f,4.607f,z-3.146f,.031f,.104f,.082f);
            }
        }
        foreach(int side in new[]{-1,1}){
            if(ferry && side<0)continue;
            Box("Lime",side*6.397f,1.761f,15.111f,.23f,3.52f,4.235f,true);
            Box("Tile",side*6.394f,3.547f,15.111f,.365f,.147f,4.305f);
            // Cap the café side walls and enclose the upper storey.
            Box("Paint",side*3.977f,6.09f,6.311f,.157f,4.34f,8.38f);
            for(int i=0;i<3;i++){
                float z=3.452f+i*2.699f;
                Box("Jade",side*4.079f,5.779f,z,.129f,1.897f,1.761f);
                Box("Ink",side*4.149f,5.779f,z,.041f,1.723f,1.593f);
                for(int k=0;k<8;k++)
                    Box("Jade",side*4.193f,5.058f+.201f*k,z,.058f,.049f,1.618f);
            }
        }
        if(ferry){
            Box("Paint",-3.977f,6.07f,9.339f,.157f,4.34f,2.18f);
            Box("Paint",-3.977f,6.09f,3.45f,.157f,4.34f,2.66f);
        }
        // In the ferry district the rear elevation and the coping are
        // part of JiangwanHouse so the vents sit on the wall they belong to.
        if(!ferry){
            Box("Paint",0,6.072f,10.411f,8.116f,4.298f,.174f);
            Box("Lime",0,8.258f,6.353f,8.482f,.249f,8.933f);
        }
        // The kitchen stays private. The hatch, tray stack and bottle
        // empties belong to the same ice room as the front delivery sign.
        Box("Tile",0,.934f,10.479f,7.97f,1.269f,.094f);
        Box("Jade",0,1.558f,10.541f,7.971f,.077f,.123f);
        Box("Wood",2.51f,1.611f,10.571f,1.779f,2.456f,.212f);
        Box("Jade",2.51f,1.571f,10.714f,1.574f,2.365f,.147f);
        for(int j=0;j<2;j++){
            float x=2.51f+(j-.5f)*.768f;
            Box("Dark",x,2.027f,10.811f,.659f,.903f,.071f);
            for(int i=0;i<6;i++)Box("Chrome",x,1.726f+.119f*i,10.859f,.661f,.034f,.045f);
            Box("Brass",2.51f+(j-.5f)*.207f,1.399f,10.843f,.028f,.385f,.108f);
        }
        Box("Rose",2.51f,3.05f,10.593f,2.113f,.427f,.167f);
        Label("岭 南 冰 室   ·   收 货",2.51f,3.05f,10.683f,.151f,180);
        Box("Jade",.148f,3.423f,10.969f,7.294f,.147f,1.294f);
        Box("Dark",-.984f,2.207f,10.551f,3.656f,1.139f,.154f);
        for(int j=0;j<12;j++)
            Box("Jade",-2.582f+.291f*j,2.207f,10.676f,.047f,1.125f,.102f);
        Box("Lamp",-.422f,3.32f,11.298f,1.215f,.071f,.148f);
        Box("Wood",-.981f,.915f,10.956f,3.62f,.094f,.724f,true);
        foreach(float x in new[]{-2.641f,-1.841f,.651f})foreach(float z in new[]{10.712f,11.199f})
            Box("Jade",x,.628f,z,.086f,.493f,.078f);
        for(int k=0;k<2;k++){
            for(int i=0;i<5+k;i++)
                Box("Chrome",-.563f+.642f*k,.982f+i*.041f,10.987f,.508f,.033f,.398f,false,i*1.738f);
            float x=-2.272f+k*.626f;
            Box("Rose",x,.997f,10.981f,.577f,.066f,.443f);
            for(int j=0;j<3;j++)
                Box("Rose",x,1.052f+.096f*j,11.201f,.577f,.048f,.053f);
            for(int j=-2;j<=2;j++){
                Box("Rose",x+.131f*j,1.149f,11.203f,.033f,.298f,.041f);
                Box("Jade",x+.106f*j,1.158f,11.029f,.085f,.252f,.103f);
                Box("Dark",x+.106f*j,1.326f,11.029f,.034f,.108f,.037f);
            }
        }
    }

    void Square(){
        Cell("Arcade to banyan court");
        // Match the existing kerb, carriageway and shop apron heights.
        Block(new Vector3(12.86f,-.1f,-4),new Vector3(9.72f,.2f,8),Quaternion.identity);
        Block(new Vector3(12.86f,-.215f,-11),new Vector3(9.72f,.2f,6),Quaternion.identity);
        Block(new Vector3(12.86f,-.11f,-15),new Vector3(9.72f,.2f,2),Quaternion.identity);
        Block(new Vector3(12.86f,1.48f,-15.33f),new Vector3(9.72f,3,.16f),Quaternion.identity);
        Block(new Vector3(17.71f,1.43f,-8.5f),new Vector3(.17f,3,13.14f),Quaternion.identity);
        Block(new Vector3(14.35f,2,-13.57f),new Vector3(.186f,4,.186f),Quaternion.identity);
        Box("Stone",16.16f,-.11f,4.41f,11.73f,.216f,8.82f,true);
        if(!ferry)
            Box("Stone",18.05f,-.11f,15.31f,17.5f,.216f,12.98f,true);
        if(!ferry)Box("Lime",10.718f,3.59f,4.79f,.218f,7.32f,5.72f,true);
        Block(new Vector3(13.081f,3.45f,8.96f),new Vector3(4.54f,7.14f,4.94f),Quaternion.identity);
        Block(new Vector3(13.64f,1.19f,1.24f),new Vector3(1.994f,2.38f,1.769f),Quaternion.identity);
        Block(new Vector3(17.73f,2.4f,1.44f),new Vector3(.228f,5.33f,7.48f),Quaternion.identity);
        Box("Lime",19.927f,3.679f,5.26f,4.689f,7.48f,3.777f,true);
        // A sheltered seat in two pieces, leaving the roots unboxed.
        for(int s=0;s<2;s++){
            float x=s==0?12.01f:13.43f,z=s==0?1.61f:-.247f;
            Box("Stone",x,.19f,z,s==0?.434f:2.646f,.388f,s==0?2.259f:.435f,true);
            for(int k=-2;k<=2;k++)
                Box("Wood",x+(s==0?k*.092f:0),.42f,z+(s==0?0:k*.092f),
                    s==0?.085f:2.76f,.082f,s==0?2.373f:.085f);
        }
        for(int j=0;j<9;j++){
            float x=11.195f+.694f*j;
            Box("Tile",x,.004f,4.552f,.671f,.014f,.298f);
            Box("Jade",x,.004f,4.806f,.68f,.014f,.089f);
        }
        for(int i=0;i<3;i++){
            float z=i*2.774f-.675f;
            // Deep shuttered arcade on the east, open pedestrian path below.
            Box("Tile",17.505f,1.612f,z,.188f,3.324f,2.754f);
            Box("Shutter",17.37f,1.461f,z,.119f,2.928f,2.365f,true);
            Box("Jade",17.25f,3.31f,z,.368f,.665f,2.763f);
            Box("Lime",16.53f,3.815f,z,2.398f,.215f,2.774f);
            Box("Lime",15.521f,1.864f,z-1.22f,.391f,3.761f,.393f,true);
            Box("Jade",15.521f,.389f,z-1.22f,.456f,.792f,.459f);
            Box("Lamp",16.53f,3.676f,z,.167f,.075f,1.103f);
            Box("Jade",17.47f,5.417f,z,.285f,1.918f,1.81f);
            Box("Ink",17.307f,5.417f,z,.068f,1.75f,1.65f);
            for(int k=-3;k<=3;k++)Box("Wood",17.236f,5.417f,z+k*.239f,.082f,1.728f,.048f);
            Box("Lime",17.213f,4.383f,z,.762f,.129f,1.957f);
        }
        Label("茶 叶",17.044f,3.316f,-.675f,.268f,90);
        Label("棉 纱",17.044f,3.316f,2.099f,.268f,90);
        Label("渔 具",17.044f,3.316f,4.873f,.268f,90);
    }

    void Quay(){
        Cell("Ferry lane");
        // The store walls frame the tower above the passage. A low return
        // hides the water line until the player has turned past the corner.
        Run("Lime",15.17f,10.15f,24.4f,17.56f,3.15f,6.48f,.412f,true);
        Run("Tile",15.32f,9.973f,24.55f,17.383f,.692f,1.416f,.083f);
        Run("Jade",15.32f,9.973f,24.55f,17.383f,1.456f,.092f,.139f);
        Run("Lime",15.17f,10.15f,24.4f,17.56f,6.423f,.195f,.828f);
        Run("Paint",17.709f,6.827f,26.808f,13.72f,3.781f,7.681f,.442f,true);
        Run("Tile",17.572f,7.015f,26.671f,13.908f,.534f,1.069f,.122f);
        Run("Dark",17.709f,6.827f,26.808f,13.72f,7.65f,.156f,.793f);
        for(int j=0;j<5;j++){
            float x=18.34f+1.728f*j,z=7.641f+1.309f*j;
            Box("Jade",x,4.53f,z,1.649f,1.982f,.176f,false,-37.14f);
            Box("Ink",x-.07f,4.545f,z+.092f,1.51f,1.848f,.081f,false,-37.14f);
            Box("Wood",x-.107f,4.545f,z+.136f,.074f,1.889f,.071f,false,-37.14f);
            Box("Lime",x-.107f,3.531f,z+.136f,1.761f,.199f,.615f,false,-37.14f);
            float a=16.043f+1.742f*j,b=10.511f+1.397f*j;
            Box("Chrome",a,3.23f,b,.095f,6.33f,.112f,false,-38.75f);
            for(int i=0;i<6;i++)Box("Jade",a,1.339f+.868f*i,b,.136f,.052f,.158f,false,-38.75f);
            Box("Jade",a,4.21f,b,1.472f,1.629f,.102f,false,-38.75f);
            for(int i=-3;i<=3;i++)Box("Dark",a+.065f,4.21f+.213f*i,b-.091f,1.33f,.114f,.153f,false,-38.75f);
        }
        Box("Lime",24.388f,2.317f,19.632f,.467f,4.732f,4.512f,true);
        Box("Jade",24.388f,4.728f,19.632f,.59f,.135f,4.575f);
        Box("Dark",24.195f,2.178f,16.748f,.077f,.629f,.564f);
        Box("Rose",24.36f,2.178f,16.431f,.516f,1.02f,.099f);
        Label("旧\n渡\n口",24.36f,2.178f,16.371f,.212f);
        Box("Stone",31.8f,-.11f,17.31f,10,.216f,8.98f,true);
        Box("Paint",31.58f,3.472f,13.409f,9.91f,7.21f,.751f,true);
        Box("Lime",34.431f,1.09f,17.737f,.573f,2.378f,8.334f,true);
        Wharf();
        Cell("River balustrade");
        Box("Stone",29.3f,.128f,21.59f,10.157f,.261f,.411f);
        Block(new Vector3(29.3f,1.328f,21.676f),new Vector3(10.19f,2.744f,.322f),Quaternion.identity);
        for(int j=0;j<9;j++){
            float x=24.584f+1.197f*j;
            Box("Lime",x,.614f,21.58f,.217f,1.261f,.217f);
            Box("Tile",x,1.26f,21.58f,.295f,.09f,.295f);
        }
        foreach(float y in new[]{.468f,.721f,1.029f})Box("Jade",29.311f,y,21.581f,9.777f,.06f,.069f);
        // Ferry signal tower on the opposite bank.
        Cell("River and far bank");
        river=cell;
        Box("Stone",25,-1.05f,68,146,2.98f,6.5f);
        for(int i=-4;i<=6;i++){
            float x=25+i*6.89f,h=4.1f+Mathf.Abs(Mathf.Sin(9.66f*i))*5.749f;
            float z=70.4f+2.614f*Mathf.Sin(2.64f*i);
            Box(i%2==0?"Paint":"Lime",x,h*.46f,z,6.868f,h,4.786f);
            Box("Jade",x,h*.951f,z,7.093f,.204f,5.216f);
            if(i%3==0)Drum("Chrome",x+.901f,h*.961f,z,.863f,1.592f);
            Box("Jade",x,1.174f,z-2.407f,6.888f,.134f,.583f);
            for(int k=-1;k<=1;k++){
                Box((i+k)%4==0?"WarmPane":"Dark",x+2.103f*k,2.598f,z-2.436f,1.456f,1.341f,.301f);
                Box("Wood",x+2.103f*k,2.598f,z-2.613f,.117f,1.473f,.083f);
                if(h>6)Box("Dark",x+2.103f*k,5.274f,z-2.437f,1.456f,1.341f,.301f);
            }
        }
        FerryLight();
        Box("River",27,-1.6f,43.52f,122,.21f,46.19f);
    }
}
