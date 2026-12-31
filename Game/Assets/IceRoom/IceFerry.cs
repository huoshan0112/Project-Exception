using System;
using UnityEngine;

// The existing J3 layout stays available for like-for-like measurements.
// The new block replaces its lane and quay, never both pieces of terrain.
sealed partial class IceDistrict
{
    Material plaster, panes;
    void AttachBlock(GameObject model,string kind){
        int faces=0,collision=0;
        foreach(var r in model.GetComponentsInChildren<MeshRenderer>()){
            var mesh=r.GetComponent<MeshFilter>().sharedMesh;
            if(r.name=="Ferry_Collision"){
                r.enabled=false;
                r.gameObject.AddComponent<MeshCollider>().sharedMesh=mesh;
                collision=(int)mesh.GetIndexCount(0)/3;
            }else{
                var finish=r.name.Split('_')[1];
                if(finish=="Glass"){
                    r.sharedMaterial=panes;
                    r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                }else if(finish.StartsWith("Plaster",StringComparison.Ordinal))r.sharedMaterial=plaster;
                else r.sharedMaterial=finishes[finish];
                faces+=(int)mesh.GetIndexCount(0)/3;
            }
        }
        if(collision==0)throw new InvalidOperationException("No collision surface in "+kind);
        Debug.Log($"ICE_{kind}_MESH {faces} {collision}");
    }
    void Ferry(Transform shop){
        plaster=new Material(finishes["Paint"]);
        plaster.SetColor("_BaseColor",new Color(.88f,.827f,.727f,1));
        plaster.SetFloat("_Smoothness",.207f);
        panes=new Material(finishes["Paint"]);
        panes.SetColor("_BaseColor",new Color(.26f,.48f,.46f,.23f));
        panes.SetFloat("_Surface",1);
        panes.SetFloat("_SrcBlend",(int)UnityEngine.Rendering.BlendMode.SrcAlpha);
        panes.SetFloat("_DstBlend",(int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        panes.SetFloat("_ZWrite",0);
        panes.SetFloat("_Cull",0);
        panes.SetFloat("_Smoothness",.76f);
        panes.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
        panes.SetOverrideTag("RenderType","Transparent");
        panes.renderQueue=3000;
        Flush();
        // Old background flats span a street that can now be entered.
        foreach(var r in shop.GetComponentsInChildren<MeshRenderer>())
            if(r.name.StartsWith("FarBlocks_",StringComparison.Ordinal))r.enabled=false;
        var prefab=Resources.Load<GameObject>("JiangwanFerry");
        if(!prefab)throw new InvalidOperationException("Missing JiangwanFerry");
        var model=UnityEngine.Object.Instantiate(prefab,root,false);
        var clock=model.transform.Find("Clock_Porcelain").GetComponent<MeshRenderer>();
        if(clock.bounds.center.z<0)model.transform.Rotate(Vector3.up,180,Space.World);
        if(Vector3.Distance(clock.bounds.center,new Vector3(24.6f,5.32f,28.685f))>.035f)
            throw new InvalidOperationException("Ferry scale or axes "+clock.bounds);
        AttachBlock(model,"FERRY");
        // All four original planar cameras are on the other side of
        // the arcade blocks. Use their existing secondary exclusion layer.
        // Only the renderers move layers, never the walkable mesh collider.
        foreach(var r in model.GetComponentsInChildren<MeshRenderer>())
            if(r.enabled)r.gameObject.layer=4;
        TeaRoom(shop,model.transform.localRotation);
        Cell("Dispatch boards");
        string[] windows={"问  询","市  区","南  涌","江  湾","寄  存"};
        for(int i=0;i<5;i++)
            Label(windows[i],24.6f+(2-i)*1.86f,-.766f,34.061f,.271f,180);
        string[] boards={"船  期","临  时  调  度","行  李  寄  存"};
        string[] lines={"上行    08  15\n下行    08  40","东栈桥    检修\n请走西栈桥","凭票领取\n当日有效"};
        for(int i=0;i<3;i++){
            Label(boards[i],19.989f,-1.098f,38.71f+i*3.12f,.169f,-90);
            Label(lines[i],19.987f,-1.68f,38.71f+i*3.12f,.133f,-90);
        }
        for(int i=1;i<=12;i++){
            float theta=i*Mathf.PI/6;
            var digit=sign(i.ToString(),24.6f+.843f*Mathf.Sin(theta),5.32f+.843f*Mathf.Cos(theta),28.629f,.226f);
            digit.color=new Color(.116f,.171f,.155f);
            digit.transform.SetParent(cell.transform,true);
        }
        foreach(var r in cell.GetComponentsInChildren<Renderer>())r.gameObject.layer=4;
        Cell("Navigation channel");
        river=cell;
        Box("River",27,-5.05f,104,230,.19f,102);
        Box("Stone",26,-5.62f,117,174,4.17f,7.45f);
        // Differing pier lines leave the eye a gap to the other shore.
        for(int i=-4;i<=5;i++){
            float x=29+i*10.8f, height=8+Mathf.Abs(Mathf.Sin(i*7.17f))*21;
            float z=121+Mathf.Abs(Mathf.Cos(i*9.13f))*21;
            Box(i%3==0?"Tile":"Lime",x,height*.5f-5,z,8.12f,height,7.1f);
            for(int j=1;j*3.14f<height-1;j++)
                Box("Dark",x,j*3.14f-5,z-3.56f,7.41f,1.41f,.08f);
        }
    }
}
