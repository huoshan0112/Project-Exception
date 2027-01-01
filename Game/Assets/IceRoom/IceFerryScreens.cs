using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

sealed partial class IceDistrict
{
    // A screen is a rectangle wholly inside solid masonry in approaches().
    // Do not use a window, the shop doors, the tree or the clock as a screen.
    readonly struct WallSection
    {
        readonly int axis,side,up;
        readonly float plane,left,right,low,high;
        public WallSection(int normal,float at,float a,float b,float y0,float y1){
            axis=normal;side=normal==1?0:2-normal;up=normal==1?2:1;
            plane=at;left=a;right=b;low=y0;high=y1;
        }

        // Project the two nearest/farthest faces of the box onto the wall.
        // Between those depths all intersections are convex combinations.
        public bool Hides(Vector3 eye,Vector3 min,Vector3 max){
            float distance=plane-eye[axis];
            if(distance>0){
                if(distance<.48f || min[axis]<=plane)return false;
            }else if(distance>-.48f || max[axis]>=plane)return false;
            float a=distance/(min[axis]-eye[axis]);
            float b=distance/(max[axis]-eye[axis]);
            float x=eye[side];
            float l=min[side]-x,r=max[side]-x,d=min[up]-eye[up],u=max[up]-eye[up];
            return x+Mathf.Min(l*a,l*b)>left && x+Mathf.Max(r*a,r*b)<right &&
                   eye[up]+Mathf.Min(d*a,d*b)>low && eye[up]+Mathf.Max(u*a,u*b)<high;
        }
    }

    static readonly WallSection[] masonry={
        new WallSection(0,13.88f,11.52f,31.92f,-.18f,6.28f),
        new WallSection(2,12.47f,11.36f,15.27f,-.18f,6.28f),
        new WallSection(2,8.25f,17.68f,43.01f,-3.65f,3.88f),
        // Only the wall behind the recessed workshop door is solid.
        new WallSection(2,14.34f,30.25f,38.5f,-3.65f,4.01f),
        new WallSection(0,36.2f,13.43f,33.14f,-3.65f,4.01f),
        new WallSection(2,22.8f,34.51f,38.49f,-3.65f,5.34f),
        new WallSection(2,14.09f,17.72f,28.59f,-3.65f,-.107f)
    };

    sealed class FixedPiece
    {
        public MeshRenderer mesh;
        public Vector3 min,max;
        public ShadowCastingMode shadows;
        public int triangles;
        public bool hidden;
    }
    readonly List<FixedPiece> fixedPier=new List<FixedPiece>();
    void RegisterPier(MeshRenderer mesh){
        var box=mesh.bounds;
        fixedPier.Add(new FixedPiece{
            mesh=mesh,min=box.min,max=box.max,shadows=mesh.shadowCastingMode,
            triangles=(int)mesh.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0)/3
        });
    }

    // Review only. Isolating this model also removes all unrelated
    // occluders, so no other building can hide an erroneous selection.
    public void PierReviewLayer(bool isolate){
        foreach(var piece in fixedPier)piece.mesh.gameObject.layer=isolate?31:4;
    }

    bool wasScreened;

    // Only the main camera sees layer 4. Retain shadow casters to avoid
    // changing the light on nearby visible walls. Never switch a collider.
    public int SelectPier(Vector3 eye,bool reference=false){
        // In the open precinct the row is beside us and each group is
        // already close. Restore visibility once as we pass the junction.
        bool screen=!reference && (eye.z<7.12f || eye.x<11.25f);
        if(!screen && !wasScreened)return 0;
        wasScreened=screen;
        int total=0;
        foreach(var piece in fixedPier){
            bool hide=false;
            if(screen){
                foreach(var wall in masonry){
                    if(!wall.Hides(eye,piece.min,piece.max))continue;
                    hide=true;
                    break;
                }
            }
            if(hide)total+=piece.triangles;
            if(hide==piece.hidden)continue;
            piece.hidden=hide;
            if(piece.shadows==ShadowCastingMode.Off)piece.mesh.forceRenderingOff=hide;
            else piece.mesh.shadowCastingMode=hide?ShadowCastingMode.ShadowsOnly:piece.shadows;
        }
        return total;
    }
}
