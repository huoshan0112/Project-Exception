using System;
using UnityEngine;

sealed partial class IceDistrict
{
    GameObject studioLamps;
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
        Label("白 塔 岭",8.984f,1.069f,-2.169f,.064f);
        Label("江 湾 老 照 片   ·   翻 拍",9.556f,2.785f,2.32f,.14f);
        Label("摄  影  棚",7.708f,2.877f,2.307f,.167f);
        PocketDoor(new Vector3(9.816f,0,9.982f),1.212f,2.16f,false,false);
        studioLamps=new GameObject("Portrait studio lighting");
        var lights=studioLamps.transform;
        lights.SetParent(root,false);
        RoomLight(lights,new Vector3(9.671f,2.519f,-1.742f),new Color(1,.865f,.623f),2.94f,3.8f,true);
        RoomLight(lights,new Vector3(8.191f,2.859f,.894f),new Color(1,.804f,.582f),2.64f,4.2f,false);
        RoomLight(lights,new Vector3(8.944f,4.917f,6.193f),new Color(.806f,.937f,1),8.62f,6.94f,true);
        RoomLight(lights,new Vector3(7.946f,3.123f,7.69f),new Color(1,.869f,.714f),4.6f,3.92f,true);
        RoomLight(lights,new Vector3(9.012f,2.099f,12.219f),new Color(1,.24f,.087f),3.14f,3.1f,false);
    }
}
