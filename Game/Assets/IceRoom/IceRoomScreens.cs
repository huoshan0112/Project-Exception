using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

// Blocks imported from the studio and the tea house are fixed in world
// space. They can still cast shadows when a wall covers the entire bounds.
// Never register a door, a collider, a moving part or the occluder itself
// as a dynamic screen. The pier has its own independent layer and rules.
sealed partial class IceDistrict
{
    static readonly WallSection[] interiors={
        // ice_room.py wall_run and Shell ceiling. Axis 1 uses X/Z extents.
        new WallSection(1,3.97f,-3.96f,3.96f,-2.06f,7.96f),
        new WallSection(0,3.90f,-1.89f,7.96f,.025f,3.85f),
        new WallSection(0,-3.90f,-1.89f,4.91f,.025f,3.85f),
        new WallSection(0,-3.90f,6.37f,7.96f,.025f,3.85f),
        // UpperTea, above the three actual street windows.
        new WallSection(0,3.90f,-1.78f,10.40f,4.10f,7.92f),
        new WallSection(2,8.36f,-3.96f,3.96f,4.10f,7.92f),
        // jiangwan_studio.py shop and shed. The side walls overlap in Z;
        // the gable is deliberately omitted. Do not bridge the passage
        // between x=6.87 and x=8.48, the negative room door or the skylights.
        new WallSection(0,6.395f,-2.20f,13.04f,.025f,3.94f),
        new WallSection(0,10.735f,-2.20f,13.04f,.025f,3.94f),
        new WallSection(0,6.395f,2.55f,9.99f,.025f,6.14f),
        new WallSection(0,10.735f,2.55f,9.99f,.025f,6.14f),
        new WallSection(2,12.99f,6.35f,10.78f,.025f,4.44f),
        new WallSection(2,2.43f,8.51f,10.78f,.025f,3.74f),
        new WallSection(1,3.88f,6.35f,10.78f,-2.23f,2.48f)
    };
    readonly List<FixedPiece> rooms=new List<FixedPiece>();
    Camera roomEye;
    Vector3 selectedAt;
    bool selected;
    public bool ReferenceRooms {get;set;}
    public int HiddenRoomTris {get;private set;}
    public int HiddenRoomCount {get;private set;}

    void RegisterRoomPiece(MeshRenderer r,Mesh mesh){
        if(!r.enabled || r.forceRenderingOff || mesh.subMeshCount!=1 ||
           (r.shadowCastingMode!=ShadowCastingMode.On && r.shadowCastingMode!=ShadowCastingMode.Off))return;
        var b=r.bounds;
        b.Expand(.012f);
        rooms.Add(new FixedPiece{mesh=r,min=b.min,max=b.max,shadows=r.shadowCastingMode,
            triangles=(int)mesh.GetIndexCount(0)/3});
    }
    public int RoomFrustum(Camera cam){
        var planes=GeometryUtility.CalculateFrustumPlanes(cam);
        int visible=0;
        foreach(var part in rooms)if(part.hidden && GeometryUtility.TestPlanesAABB(planes,part.mesh.bounds))
            visible+=part.triangles;
        return visible;
    }

    public void InstallRoomScreens(Camera eye){
        if(!eye || roomEye || rooms.Count==0)return;
        roomEye=eye;
        RenderPipelineManager.beginCameraRendering+=SelectRooms;
    }
    void ReleaseRoomScreens(){
        RenderPipelineManager.beginCameraRendering-=SelectRooms;
        RestoreRooms();
        roomEye=null;
    }
    static void ShowPiece(FixedPiece piece,bool hide){
        if(piece.hidden==hide)return;
        piece.hidden=hide;
        if(piece.shadows==ShadowCastingMode.Off)piece.mesh.forceRenderingOff=hide;
        else piece.mesh.shadowCastingMode=hide?ShadowCastingMode.ShadowsOnly:piece.shadows;
    }
    void RestoreRooms(){
        if(!selected)return;
        selected=false;
        HiddenRoomCount=HiddenRoomTris=0;
        foreach(var piece in rooms)if(piece.hidden && piece.mesh)ShowPiece(piece,false);
    }
    void SelectRooms(ScriptableRenderContext context,Camera camera){
        // Reflections, probe captures, oblique projections and any other
        // camera have different sight lines. Restore before their cull.
        if(camera!=roomEye || ReferenceRooms || camera.orthographic || camera.nearClipPlane>.15f){
            RestoreRooms();
            return;
        }
        var pos=camera.transform.position;
        if(selected && selectedAt.Equals(pos))return;
        selected=true;
        selectedAt=pos;
        HiddenRoomCount=HiddenRoomTris=0;
        foreach(var piece in rooms){
            bool hide=false;
            foreach(var wall in interiors){
                if(wall.Hides(pos,piece.min,piece.max)){hide=true;break;}
            }
            if(hide){
                HiddenRoomCount++;
                HiddenRoomTris+=piece.triangles;
            }
            ShowPiece(piece,hide);
        }
    }
}
