using System.Collections.Generic;
using UnityEngine;

sealed partial class IceDistrict
{
    // Door coordinates belong to the district, never to a saved run.
    // The slab, pulls and collider move together into an opaque pocket.
    sealed class Pocket
    {
        public Transform leaf;
        public Vector3 closed, axis;
        public float travel, offset;
        public bool opening;
        public Vector3 Delta(Vector3 eye)=>eye-closed-Vector3.up*1.55f;
        public bool Occupied(Vector3 eye){
            var d=Delta(eye);
            float along=Vector3.Dot(axis,d);
            float across=axis.x*d.z-axis.z*d.x;
            return Mathf.Abs(d.y)<1.83f && Mathf.Abs(along)<travel*.5f+.316f &&
                   Mathf.Abs(across)<.452f;
        }
    }
    readonly List<Pocket> pockets=new List<Pocket>(3);
    int moving;

    void PocketDoor(Vector3 at,float width,float height,bool alongZ,bool open){
        Cell("Sliding panel");
        Box("Wood",0,height*.5f,0,width,height-.016f,.052f,true);
        for(int s=-1;s<=1;s+=2){
            Box("Jade",0,1.434f,.028f*s,width-.146f,.984f,.009f);
            Box("Canvas",0,1.432f,.033f*s,width-.201f,.931f,.007f);
            for(int j=-2;j<=2;j++)
                Box("Wood",j*(width-.214f)/6,1.432f,.038f*s,.025f,.933f,.008f);
            for(int j=-1;j<=1;j++)
                Box("Wood",0,1.431f+j*.238f,.039f*s,width-.192f,.026f,.007f);
            Box("Jade",0,.461f,.03f*s,width-.156f,.697f,.012f);
            Box("Dark",width/2-.117f,.971f,.039f*s,.071f,.214f,.008f);
            Box("Brass",width/2-.117f,.971f,.044f*s,.041f,.169f,.004f);
        }
        Flush();
        var axis=alongZ?Vector3.forward:Vector3.right;
        var panel=new Pocket{leaf=cell.transform,closed=at,axis=axis,travel=width+.012f,
                             offset=open?width+.012f:0,opening=open};
        panel.leaf.SetPositionAndRotation(at-axis*panel.offset,Quaternion.Euler(0,alongZ?-90:0,0));
        pockets.Add(panel);
    }

    public bool UseDoor(Vector3 eye){
        Pocket best=null;
        float range=1.53f*1.53f;
        foreach(var door in pockets){
            var delta=door.Delta(eye);
            if(Mathf.Abs(Vector3.Dot(delta,door.axis))>door.travel*.5f+.32f)continue;
            if(delta.sqrMagnitude>=range)continue;
            best=door;
            range=delta.sqrMagnitude;
        }
        if(best==null || (best.opening && best.Occupied(eye)))return false;
        if(best.offset==(best.opening?best.travel:0))moving++;
        best.opening=!best.opening;
        return true;
    }

    public void SlideDoors(Vector3 eye,float dt){
        if(moving==0)return;
        moving=0;
        foreach(var door in pockets){
            float goal=door.opening?door.travel:0;
            if(door.offset==goal)continue;
            // Reverse before the leading edge can reach a moving capsule.
            if(!door.opening && door.Occupied(eye)){
                door.opening=true;
                goal=door.travel;
            }
            door.offset=Mathf.MoveTowards(door.offset,goal,1.773f*dt);
            door.leaf.position=door.closed-door.axis*door.offset;
            if(door.offset!=goal)moving++;
        }
        Physics.SyncTransforms();
    }
}
