using UnityEngine;

// Daylight studies only. No simulation time, save data or per-frame update.
// Keep the two existing hands renderers. Pier culling, room occlusion,
// material and shadow settings all remain on their original objects.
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
        readonly Vector3 centre;
        readonly float reach,thickness;
        readonly Vector3[] shape=new Vector3[16];
        public Face(MeshFilter filter,Vector3 at,float radius,float width){
            renderer=filter;
            original=renderer.sharedMesh;
            centre=at;
            reach=radius;
            thickness=width;
            hands=new Mesh{name="Jiangwan clock hands"};
        }
        void Blade(int start,float turns,float length,float wide,float depth){
            float a=turns*(2*Mathf.PI);
            var radial=new Vector3(Mathf.Sin(a),Mathf.Cos(a),0);
            var cross=new Vector3(radial.y,-radial.x,0);
            for(int j=0;j<8;j++){
                var p=centre+radial*((j&2)==0?-reach*.139f:length)
                    +cross*wide*((j&1)==0?-1:1)*((j&2)==0?1:.62f)
                    +Vector3.forward*(depth+((j&4)==0?0:thickness*.42f));
                shape[start+j]=renderer.transform.InverseTransformPoint(p);
            }
        }
        float Heading(int tip){
            var p=renderer.transform.TransformPoint((shape[tip]+shape[tip+1])*.5f)-centre;
            return Mathf.Atan2(p.x,p.y)*Mathf.Rad2Deg;
        }
        public int Set(int minutes){
            Blade(0,minutes%60/60f,reach,thickness,-thickness*.62f);
            Blade(8,minutes%720/720f,.676f*reach,thickness*1.38f,0);
            hands.vertices=shape;
            if(renderer.sharedMesh!=hands){
                int[] box={0,2,1,1,2,3,4,5,6,5,7,6,0,1,4,1,5,4,2,6,3,3,6,7,
                           0,4,2,2,4,6,1,3,5,3,7,5};
                var tris=new int[box.Length*2];
                for(int j=0;j<box.Length;j++){
                    tris[j]=box[j];
                    tris[j+box.Length]=box[j]+8;
                }
                hands.triangles=tris;
                renderer.sharedMesh=hands;
            }
            hands.RecalculateBounds();
            hands.RecalculateNormals();
            // Read the two hand tips back in the street's XY plane.
            float minute=Heading(2),hour=Heading(10);
            if(Mathf.Abs(Mathf.DeltaAngle(minute,minutes*6))>.1f ||
               Mathf.Abs(Mathf.DeltaAngle(hour,minutes*.5f))>.1f)
                throw new System.InvalidOperationException("Clock face orientation");
            return (Mathf.RoundToInt(hour*2)+720)%720;
        }
        public void Dispose(){
            if(renderer && renderer.sharedMesh==hands)renderer.sharedMesh=original;
            Object.Destroy(hands);
        }
    }

    readonly Face tea,pier;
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
        foreach(var f in district.GetComponentsInChildren<MeshFilter>(true)){
            if(f.name!="Clock_Ink")continue;
            Vector3 c=f.GetComponent<Renderer>().bounds.center;
            var near=new Vector3(-2.89f,3.01f,7.581f);
            var far=new Vector3(24.6f,5.32f,28.58f);
            if(Vector3.Distance(c,near)<.32f)tea=new Face(f,near,.248f,.014f);
            else if(Vector3.Distance(c,far)<.81f)pier=new Face(f,far,.895f,.056f);
        }
        if(tea==null || pier==null)throw new System.InvalidOperationException("Missing civic clock hands");
    }
    public void Apply(int look){
        SwitchLights(look==0);
        int time=Minutes(look);
        int room=tea.Set(time),tower=pier.Set(time);
        Debug.Log($"ICE_CLOCKS {look} {time} {room} {tower}");
    }
    public void Dispose(){
        SwitchLights(false);
        if(unlitBulb)Object.Destroy(unlitBulb);
        if(diffusePane)Object.Destroy(diffusePane);
        tea.Dispose();
        pier.Dispose();
    }
}
