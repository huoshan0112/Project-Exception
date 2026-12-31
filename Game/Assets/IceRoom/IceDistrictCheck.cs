using System.Collections.Generic;
using UnityEngine;

public sealed partial class IceRoomWalk
{
    // A single guided line can miss walkable gaps behind a prop. Flood the
    // supported floor separately with the controller's radius and step.
    // This runs only for the still review, outside every frame sample.
    bool CheckDistrict(){
        bool was=body.enabled;
        body.enabled=false;
        try{
            Physics.SyncTransforms();
            const float cell=.18f;
            var found=new Dictionary<Vector2Int,float>();
            var pending=new Queue<Vector2Int>();
            var start=new Vector2Int(27,-83);
            found.Add(start,.01f);
            pending.Enqueue(start);
            var offsets=new[]{Vector2Int.right,Vector2Int.left,Vector2Int.up,Vector2Int.down};
            bool court=false,quay=false,cafe=false,square=false;
            float r=body.radius-body.skinWidth;
            while(pending.Count!=0){
                var current=pending.Dequeue();
                float y=found[current];
                foreach(var delta in offsets){
                    var tile=current+delta;
                    if(found.ContainsKey(tile))continue;
                    float x=tile.x*cell,z=tile.y*cell;
                    var point=new Vector3(x,y,z);
                    // A down ray may start inside walls. Reject a blocked
                    // capsule before interpreting a miss as an open edge.
                    var up=Vector3.up;
                    if(Physics.CheckCapsule(point+up*(r+.17f),point+up*(body.height-r),r,
                                            ~0,QueryTriggerInteraction.Ignore))continue;
                    if(!Physics.Raycast(point+up*.28f,Vector3.down,out var floor,.56f,~0,QueryTriggerInteraction.Ignore)){
                        Debug.LogError($"Unsupported edge at {point} from {current}");
                        return false;
                    }
                    float height=floor.point.y;
                    if(height>y+body.stepOffset+.005f)continue;
                    if(height<-.15f || height>.68f || z>21.47f || x>34.3f || x< -8 || z< -15.3f){
                        Debug.LogError($"Outside block at {x} {height} {z}");
                        return false;
                    }
                    if(x>28 && z>20)quay=true;
                    if(z>12 && z<14 && Mathf.Abs(x)<1 && height>.35f)court=true;
                    if(z>3 && z<4 && Mathf.Abs(x)<1)cafe=true;
                    if(x>11 && x<14 && z>3 && z<5)square=true;
                    found.Add(tile,height);
                    pending.Enqueue(tile);
                }
            }
            if(!court || !quay || !cafe || !square){
                Debug.LogError($"Disconnected {court} {quay} {cafe} {square} {found.Count}");return false;
            }
            // Test with and without a wall in front of the same embankment.
            int blocked=0,open=0;
            for(int i=0;i<17;i++){
                var rail=new Vector3(25+.5f*i,.84f,21.2f);
                if(Physics.Linecast(new Vector3(16.48f,1.63f,7.97f),rail))blocked++;
                if(!Physics.Linecast(new Vector3(29.42f,1.63f,19.04f),rail))open++;
            }
            bool signal= !Physics.Linecast(new Vector3(27.24f,1.63f,18.82f),new Vector3(34.13f,19.2f,63));
            Debug.Log($"ICE_SIGHT {blocked} {open} {signal}");
            if(blocked!=17 || open<15 || !signal)return false;
            Debug.Log($"ICE_SUPPORTED {found.Count} {court} {quay} {cafe} {square}");
            return true;
        }finally{
            body.enabled=was;
            Physics.SyncTransforms();
        }
    }
}
