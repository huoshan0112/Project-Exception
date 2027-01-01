using System;
using UnityEngine;

sealed partial class IceDistrict
{
    GameObject teaLamps;
    void TeaLight(Vector3 at,Color tint,float intensity,float range,bool spot){
        RoomLight(teaLamps.transform,at,tint,intensity,range,spot);
    }
    static void RoomLight(Transform rooms,Vector3 at,Color tint,float intensity,float range,bool spot){
        var lamp=new GameObject("Room bounce");
        lamp.transform.SetParent(rooms,false);
        lamp.transform.position=at;
        var light=lamp.AddComponent<Light>();
        light.type=spot?LightType.Spot:LightType.Point;
        if(spot){
            light.transform.rotation=Quaternion.Euler(90,0,0);
            light.spotAngle=134;
            light.innerSpotAngle=74;
        }
        light.color=tint;
        light.range=range;
        light.intensity=intensity;
        light.shadows=LightShadows.None;
    }

    void TeaRoom(Transform shop,Quaternion orientation){
        var source=Resources.Load<GameObject>("TeaShell");
        if(!source)throw new InvalidOperationException("Missing TeaShell");
        // The arch and its two piers are lime over masonry. Keep the
        // coarse stone on the independent room study and on paving.
        int changed=0,trim=0;
        foreach(var target in shop.GetComponentsInChildren<MeshFilter>()){
            switch(target.name){
            case "Shell_Stone":
                var map=Resources.Load<Texture2D>("JiangwanFootway");
                if(!map || map.width!=4096 || map.height!=1024 || map.mipmapCount!=13 || footway ||
                   !target.sharedMesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0))
                    throw new InvalidOperationException("Check tea house footway");
                // Original stone UVs are metres, x = -18..18, z = -8..0.
                // Keep the same Lit shader, sun cookie and per-light response.
                var ground=target.GetComponent<MeshRenderer>();
                footway=new Material(ground.sharedMaterial);
                footway.SetTexture("_BaseMap",map);
                footway.SetTextureScale("_BaseMap",new Vector2(1f/36,1f/8));
                footway.SetTextureOffset("_BaseMap",new Vector2(.5f,1));
                ground.sharedMaterial=footway;
                Debug.Log($"ICE_FOOTWAY {map.width} {map.height} {map.mipmapCount} {map.format}");
                break;
            case "Arch_Lime":case "Shell_Lime":
                target.GetComponent<MeshRenderer>().sharedMaterial=aggregate;
                trim++;
                break;
            case "Shell_Paint":case "Shell_Glaze":case "Shell_Jade":
            case "Shell_Tile":case "Shell_Dark":
                var alternate=source.transform.Find(target.name);
                if(!alternate)throw new InvalidOperationException("Missing tea wall "+target.name);
                target.sharedMesh=alternate.GetComponent<MeshFilter>().sharedMesh;
                changed++;
                break;
            }
        }
        var walls=shop.Find("Collision").GetComponents<BoxCollider>();
        int opened=0;
        foreach(var wall in walls)
            if(Mathf.Abs(wall.center.x+3.9f)<.001f && Mathf.Abs(wall.size.z-8)<.001f){
                wall.enabled=false;
                opened++;
            }
        if(changed!=5 || opened!=1 || trim!=2 || !footway)throw new InvalidOperationException("Tea door or wall mismatch");
        Cell("New entrance to the old dining room");
        Block(new Vector3(-3.9f,2,2.475f),new Vector3(.24f,4,4.95f),Quaternion.identity);
        Block(new Vector3(-3.9f,2,7.165f),new Vector3(.24f,4,1.67f),Quaternion.identity);
        Block(new Vector3(-3.9f,3.305f,5.64f),new Vector3(.24f,1.39f,1.38f),Quaternion.identity);
        Box("Rose",-3.735f,2.898f,5.64f,.093f,.413f,1.266f);
        Label("雅 座", -3.68f,2.898f,5.64f,.196f,-90);
        var annex=Resources.Load<GameObject>("JiangwanTea");
        if(!annex)throw new InvalidOperationException("Missing JiangwanTea");
        var instance=UnityEngine.Object.Instantiate(annex,root,false);
        instance.transform.localRotation=orientation;
        AttachBlock(instance,"TEA");
        var elevation=Resources.Load<GameObject>("JiangwanHouse");
        if(!elevation)throw new InvalidOperationException("Missing JiangwanHouse");
        // A one-mesh FBX carries its Blender basis on the root.
        var anchor=new GameObject("Tea house alignment").transform;
        anchor.SetParent(root,false);
        anchor.localRotation=orientation;
        var houseFront=UnityEngine.Object.Instantiate(elevation,anchor,false);
        var front=houseFront.GetComponentInChildren<MeshRenderer>();
        var surface=front.GetComponent<MeshFilter>().sharedMesh;
        if(!surface.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color) ||
           front.bounds.min.z> -2.82f || front.bounds.max.y<11.8f || surface.subMeshCount!=1)
            throw new InvalidOperationException("Incomplete tea house elevation "+front.bounds);
        front.sharedMaterial=house;
        front.gameObject.layer=4;
        Debug.Log($"ICE_HOUSE {surface.GetIndexCount(0)/3}");
        string[] names={"一 九 八 五","一 九 九 八","二 零 一 二"};
        string[] specials={"冰 花\n红 豆","金 黄\n西 多","冻 柠\n七 喜"};
        for(int i=0;i<3;i++){
            float z=7.367f+1.39f*i;
            Label(names[i],-12.951f,1.618f,z,.064f,-90);
            Label(specials[i],-12.948f,1.984f,z,.143f,-90);
        }
        Label("白 塔",.695f,6.731f,4.15f,.146f,90);
        Label("晚 渡",.695f,6.731f,7.07f,.146f,90);
        var ledger=sign("收 支", -12.017f,4.896f,7.901f,.028f);
        ledger.color=new Color(.19f,.142f,.097f);
        ledger.transform.rotation=Quaternion.Euler(90,180,0);
        ledger.transform.SetParent(cell.transform,true);
        foreach(float z in new[]{4.165f,7.085f})
            PocketDoor(new Vector3(.772f,4.06f,z),1.117f,2.347f,true,true);
        teaLamps=new GameObject("Old dining lights");
        teaLamps.transform.SetParent(root,false);
        var honey=new Color(1,.737f,.424f);
        TeaLight(new Vector3(-11.927f,2.52f,8.67f),honey,3.82f,3.87f,true);
        TeaLight(new Vector3(-5.677f,2.52f,8.471f),honey,3.65f,3.79f,true);
        TeaLight(new Vector3(-8.97f,3.35f,8.36f),new Color(1,.93f,.814f),4.5f,5.41f,false);
        TeaLight(new Vector3(-12.58f,5.238f,7.94f),honey,1.14f,1.61f,false);
        TeaLight(new Vector3(2.566f,6.59f,3.78f),honey,2.95f,3.24f,true);
        TeaLight(new Vector3(2.566f,6.59f,6.7f),honey,2.95f,3.24f,true);
    }
}
