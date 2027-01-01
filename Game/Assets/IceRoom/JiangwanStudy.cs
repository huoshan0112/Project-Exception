using UnityEngine;

// Daylight studies only. No simulation time, save data or per-frame update.
// The new regulator faces the opposite way from the two public clocks.
// Keep both original renderers and their occlusion and shadow settings.
sealed class JiangwanStudy
{
    public static readonly bool Active=Flag("-iceFerry");
    public static readonly bool Morning=Active && !Flag("-iceAfternoon");
    static bool Flag(string option)=>System.Array.IndexOf(System.Environment.GetCommandLineArgs(),option)>=0;
    static int Minutes(int look){
        switch(look){
            case 1:return 20*60;
            case 2:return 10*60+15;
            case 3:return 18*60+10;
            default:return Morning?8*60:16*60+30;
        }
    }

    sealed class Face
    {
        readonly MeshFilter renderer;
        readonly Mesh original,hands;
        readonly Vector3[] centres,rights,shape;
        readonly float reach,thickness;
        public Face(MeshFilter filter,Vector3 at,float radius,float width,bool repair=false){
            renderer=filter;
            original=renderer.sharedMesh;
            // The regulator faces north. The two pavement dials face
            // opposite directions. Batch their hands in the same mesh.
            centres=repair?new[]{at,new Vector3(-5.474f,2.804f,-14.576f),
                   new Vector3(-5.736f,2.804f,-14.576f)}:new[]{at};
            rights=repair?new[]{Vector3.left,Vector3.forward,Vector3.back}:new[]{Vector3.right};
            shape=new Vector3[16*centres.Length];
            reach=radius;
            thickness=width;
            hands=new Mesh{name="Jiangwan clock hands"};
        }
        void Blade(int index,int start,float turns,float length,float wide,float depth){
            float a=turns*(2*Mathf.PI);
            var right=rights[index];
            var radial=right*Mathf.Sin(a)+Vector3.up*Mathf.Cos(a);
            var cross=right*Mathf.Cos(a)-Vector3.up*Mathf.Sin(a);
            var normal=Vector3.Cross(right,Vector3.up);
            for(int j=0;j<8;j++){
                var p=centres[index]+radial*((j&2)==0?-reach*.139f:length)
                    +cross*wide*((j&1)==0?-1:1)*((j&2)==0?1:.62f)
                    +normal*(depth+((j&4)==0?0:thickness*.42f));
                shape[start+j]=renderer.transform.InverseTransformPoint(p);
            }
        }
        float Heading(int index,int tip){
            var p=renderer.transform.TransformPoint((shape[tip]+shape[tip+1])*.5f)-centres[index];
            return Mathf.Atan2(Vector3.Dot(p,rights[index]),p.y)*Mathf.Rad2Deg;
        }
        public int Set(int minutes){
            for(int i=0;i<centres.Length;i++){
                float size=i==0?reach:.29f;
                Blade(i,i*16,minutes%60/60f,size,thickness,-thickness*.62f);
                Blade(i,i*16+8,minutes%720/720f,.676f*size,thickness*1.38f,0);
            }
            hands.vertices=shape;
            if(renderer.sharedMesh!=hands){
                int[] box={0,2,1,1,2,3,4,5,6,5,7,6,0,1,4,1,5,4,2,6,3,3,6,7,
                           0,4,2,2,4,6,1,3,5,3,7,5};
                var tris=new int[box.Length*2*centres.Length];
                for(int j=0;j<tris.Length;j++)tris[j]=box[j%box.Length]+8*(j/box.Length);
                hands.triangles=tris;
                renderer.sharedMesh=hands;
            }
            hands.RecalculateBounds();
            hands.RecalculateNormals();
            for(int i=0;i<centres.Length;i++){
                float minute=Heading(i,i*16+2),hour=Heading(i,i*16+10);
                if(Mathf.Abs(Mathf.DeltaAngle(minute,minutes*6))>.1f ||
                   Mathf.Abs(Mathf.DeltaAngle(hour,minutes*.5f))>.1f)
                    throw new System.InvalidOperationException("Clock face orientation "+i);
            }
            return (Mathf.RoundToInt(Heading(0,10)*2)+720)%720;
        }
        public void Dispose(){
            if(renderer && renderer.sharedMesh==hands)renderer.sharedMesh=original;
            Object.Destroy(hands);
        }
    }

    readonly Face tea,pier,regulator;
    readonly GameObject repairHands;
    // Street luminaires have the same imported enamel as active kitchen
    // lights. Switch only the exterior renderers, never the shared asset.
    readonly System.Collections.Generic.List<MeshRenderer> street=new System.Collections.Generic.List<MeshRenderer>();
    readonly System.Collections.Generic.List<Material> lit=new System.Collections.Generic.List<Material>();
    Material diffusePane,unlitBulb;
    void DayDress(Transform district){
        foreach(var r in district.GetComponentsInChildren<MeshRenderer>(true)){
            bool bulb=r.name=="Pavement_Lamp" || r.name=="FarBlocks_Lamp";
            bool pane=r.name=="Frontage_WarmPane" || r.name=="FarBlocks_WarmPane" ||
                      r.name=="StreetBackdrop_WarmPane";
            // The house shader already bakes the glazing response. Never
            // reuse that material for other, unpainted, URP panes.
            if(pane && r.sharedMaterial.shader.name=="Nanhui/JiangwanHouse")continue;
            if(!bulb && !pane)continue;
            street.Add(r);
            lit.Add(r.sharedMaterial);
            if(bulb && !unlitBulb){
                unlitBulb=new Material(r.sharedMaterial);
                unlitBulb.SetColor("_EmissionColor",Color.black);
                unlitBulb.SetColor("_BaseColor",new Color(.75f,.759f,.71f));
            }
            if(pane && !diffusePane){
                diffusePane=new Material(r.sharedMaterial);
                diffusePane.SetColor("_BaseColor",new Color(.515f,.519f,.474f));
                diffusePane.SetColor("_EmissionColor",new Color(.087f,.064f,.039f));
            }
        }
    }
    void SwitchLights(bool day){
        for(int i=0;i<street.Count;i++){
            var r=street[i];
            if(r)r.sharedMaterial=day?(r.name.EndsWith("_Lamp",System.StringComparison.Ordinal)?unlitBulb:diffusePane):lit[i];
        }
    }
    public JiangwanStudy(Transform district){
        if(Morning)DayDress(district);
        Material ink=null;
        foreach(var f in district.GetComponentsInChildren<MeshFilter>(true)){
            if(f.name!="Clock_Ink")continue;
            Vector3 c=f.GetComponent<Renderer>().bounds.center;
            var near=new Vector3(-2.89f,3.01f,7.581f);
            var far=new Vector3(24.6f,5.32f,28.58f);
            if(Vector3.Distance(c,near)<.32f){
                tea=new Face(f,near,.248f,.014f);
                ink=f.GetComponent<MeshRenderer>().sharedMaterial;
            }
            else if(Vector3.Distance(c,far)<.81f)pier=new Face(f,far,.895f,.056f);
        }
        if(tea==null || pier==null || !ink)throw new System.InvalidOperationException("Missing civic clock hands");
        repairHands=new GameObject("Repair hands");
        repairHands.transform.SetParent(district,false);
        var centre=new Vector3(-4.994f,2.046f,-17.981f);
        repairHands.transform.position=centre;
        var filter=repairHands.AddComponent<MeshFilter>();
        var renderer=repairHands.AddComponent<MeshRenderer>();
        renderer.sharedMaterial=ink;
        renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        regulator=new Face(filter,centre,.324f,.014f,true);
    }
    public void Apply(int look){
        SwitchLights(look==0);
        int time=Minutes(look);
        int room=tea.Set(time),tower=pier.Set(time),shop=regulator.Set(time);
        if(shop!=room || shop!=tower)throw new System.InvalidOperationException("Repair clock drift");
        Debug.Log($"ICE_REGULATOR {look} {shop} 3");
        Debug.Log($"ICE_CLOCKS {look} {time} {room} {tower}");
    }
    public void Dispose(){
        SwitchLights(false);
        if(unlitBulb)Object.Destroy(unlitBulb);
        if(diffusePane)Object.Destroy(diffusePane);
        tea.Dispose();
        pier.Dispose();
        regulator.Dispose();
        Object.Destroy(repairHands);
    }
}
