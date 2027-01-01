using System;
using UnityEngine;

sealed partial class IceDistrict
{
    GameObject studioLamps;
    Material prints,printroom;
    void BindRoom(MeshRenderer r,Mesh m){
        var map=Resources.Load<Texture2D>("JiangwanPrintroom");
        if(!map || map.width!=1024 || map.height!=1024 || map.mipmapCount<8 ||
           !m.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0) ||
           m.GetIndexCount(0)!=102 || printroom)
            throw new InvalidOperationException("Incomplete studio interior");
        printroom=new Material(Shader.Find("Universal Render Pipeline/Lit"));
        printroom.SetTexture("_BaseMap",map);
        printroom.SetFloat("_Smoothness",.16f);
        r.sharedMaterial=printroom;
        Debug.Log($"ICE_PRINTROOM 17 {map.mipmapCount} {map.format}");
    }
    void BindPrints(MeshRenderer r,Mesh m){
        var sheet=Resources.Load<Texture2D>("JiangwanPrints");
        if(!sheet || sheet.width!=1024 || sheet.height!=1024 || sheet.mipmapCount<8 ||
           !m.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0) ||
           m.GetIndexCount(0)!=66 || prints)
            throw new InvalidOperationException("Incomplete studio contact sheet");
        prints=new Material(Shader.Find("Universal Render Pipeline/Lit"));
        prints.SetTexture("_BaseMap",sheet);
        prints.SetFloat("_Smoothness",.22f);
        r.sharedMaterial=prints;
        r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        Debug.Log("ICE_PROOFS 3");
        Debug.Log($"ICE_PRINTS 8 {sheet.mipmapCount} {sheet.format}");
    }
    void Studio(Quaternion orientation){
        var source=Resources.Load<GameObject>("JiangwanStudio");
        if(!source)throw new InvalidOperationException("Missing JiangwanStudio");
        var shop=UnityEngine.Object.Instantiate(source,root,false);
        shop.transform.localRotation=orientation;
        AttachBlock(shop,"STUDIO");
        Cell("Photographer prints and register");
        Label("江\n湾\n茶\n行",18.448f,6.912f,-2.009f,.597f);
        Label("底 片 库",9.815f,2.665f,9.793f,.146f);
        Label("取 相 处",9.551f,.666f,.21f,.184f);
        Label("老 渡 口",9.909f,1.194f,-2.169f,.064f);
        Label("岭 南 冰 室",8.997f,1.069f,-2.175f,.052f);
        var service=sign("江 湾 老 照 片   ·   翻 拍",9.556f,2.785f,2.32f,.14f);
        service.color=new Color(.24f,.105f,.066f);
        service.transform.SetParent(cell.transform,true);
        Label("摄  影  棚",7.708f,2.877f,2.307f,.167f);
        PocketDoor(new Vector3(9.816f,0,9.982f),1.212f,2.16f,false,false);
        studioLamps=new GameObject("Portrait studio lighting");
        var lights=studioLamps.transform;
        lights.SetParent(root,false);
        // These small engraved titles are legible only within the shop.
        // Retire them with the existing local lights outside its block.
        string[] subjects={"木座机","旧宅天井","渡口钟","候船厅","西街"};
        for(int i=0;i<subjects.Length;i++){
            var tag=sign(subjects[i],6.569f,1.617f+.103f*Mathf.Sin(i*2),-1.272f+i*.691f,.027f);
            tag.color=new Color(.114f,.074f,.04f);
            tag.transform.rotation=Quaternion.Euler(0,-90,0);
            tag.transform.SetParent(lights,true);
        }
        RoomLight(lights,new Vector3(9.671f,2.519f,-1.742f),new Color(1,.865f,.623f),2.94f,3.8f,true);
        RoomLight(lights,new Vector3(8.191f,2.859f,.894f),new Color(1,.804f,.582f),2.64f,4.2f,false);
        RoomLight(lights,new Vector3(8.944f,4.917f,6.193f),new Color(.806f,.937f,1),8.62f,6.94f,true);
        RoomLight(lights,new Vector3(7.946f,3.123f,7.69f),new Color(1,.869f,.714f),4.6f,3.92f,true);
        RoomLight(lights,new Vector3(9.012f,2.099f,12.219f),new Color(1,.24f,.087f),3.14f,3.1f,false);
    }
}
