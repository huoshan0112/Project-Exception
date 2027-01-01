using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public sealed partial class IceRoomWalk
{
    static Crossing[] TeaPath(){
        const float high=4.06f;
        return new[]{
            new Crossing(ExitX,LandingZ,0),
            new Crossing(-3.32f,-14.56f,0),new Crossing(-3.32f,-4.23f,0),
            new Crossing(0,-4.23f,0),new Crossing(0,3.13f,0),
            new Crossing(-3.28f,3.13f,0),new Crossing(-3.28f,5.616f,0,"arch",-90,-4),
            new Crossing(-5.19f,5.602f,0,"counter",95,3),
            new Crossing(-8.93f,5.60f,0,"well",0,-10),
            new Crossing(-8.93f,8.15f,0,"light",0,-73),
            new Crossing(-8.93f,8.15f,0,"table",-82,13),
            new Crossing(-8.54f,11.03f,0,"up",180,-42),
            new Crossing(-8.93f,8.15f,0),
            new Crossing(-8.93f,5.65f,0),new Crossing(-14.04f,5.65f,0,"stair",0,-17),
            new Crossing(-14.04f,11.17f,high/2),new Crossing(-15.77f,11.17f,high/2),
            new Crossing(-15.77f,5.54f,high,"turn",90,1),
            new Crossing(-11.75f,5.54f,high),new Crossing(-9.27f,5.54f,high,"gallery",10,17),
            new Crossing(-8.54f,6.62f,high,"down",0,42),
            new Crossing(-8.54f,5.54f,high),
            new Crossing(-6.49f,5.54f,high),new Crossing(-6.49f,11.1f,high),
            new Crossing(-11.35f,11.1f,high),new Crossing(-11.35f,9.17f,high,"office",203,28),
            new Crossing(-11.35f,11.1f,high),new Crossing(-6.49f,11.1f,high),
            new Crossing(-6.49f,5.54f,high),new Crossing(0,5.54f,high),
            new Crossing(0,7.02f,high),new Crossing(1.61f,7.02f,high,"room",99,15),
            new Crossing(0,7.02f,high),new Crossing(0,4.16f,high),new Crossing(1.61f,4.16f,high,"tower",100,12),
            new Crossing(0,4.16f,high),new Crossing(-.56f,-1.303f,high,"window",152,12)
        };
    }

    static Crossing[] TeaLane(){
        return new[]{
            new Crossing(-3.32f,-14.56f,0),new Crossing(-3.32f,-4.23f,0),
            new Crossing(-5.04f,-4.23f,0),new Crossing(-5.04f,3.55f,0,"lane",-90,0),
            new Crossing(-18.12f,3.55f,0,"return",79,-14),new Crossing(-18.12f,13.54f,.39f,"back",90,0),
            new Crossing(5.03f,13.54f,.39f,"flue",-124,-17),new Crossing(5.03f,-4.23f,0),
            new Crossing(-3.32f,-4.23f,0),new Crossing(-3.32f,-14.56f,0),new Crossing(ExitX,LandingZ,0)
        };
    }

    static List<Crossing> TeaTour(){
        var route=new List<Crossing>(TeaPath());
        for(int i=route.Count-2;i>=2;i--)route.Add(route[i]);
        var lane=TeaLane();
        for(int i=2;i<lane.Length;i++)route.Add(lane[i]);
        return route;
    }

    bool TeaSurvey(){
        bool active=body.enabled;
        body.enabled=false;
        try{
            Physics.SyncTransforms();
            var sky=new Vector3(-8.93f,1.6f,8.15f);
            if(Physics.Raycast(sky,Vector3.up,10)||
               Physics.Linecast(new Vector3(-8.54f,1.62f,11.03f),new Vector3(-8.54f,5.68f,6.62f))){
                Debug.LogError("Blocked well or gallery sight");
                return false;
            }
            var seen=new HashSet<Vector3Int>();
            var queue=new Queue<Vector3>();
            queue.Enqueue(new Vector3(-9,0,8));
            int mask=0;
            while(queue.Count>0){
                Vector3 here=queue.Dequeue();
                foreach(Vector3 dir in Directions){
                    Vector3 next=here+dir*.2f;
                    // Only the interior wing and its opening into the old shop.
                    if(next.y<.1f && next.x> -3.52f)continue;
                    if(!CanStand(ref next,out bool unsupported)){
                        if(!unsupported)continue;
                        Debug.LogError($"Tea unsupported {next} from {here}");
                        return false;
                    }
                    if(next.x< -16.82f || next.x>4 || next.z< -1.92f || next.z>12.14f ||
                       next.y< -.02f || next.y>4.15f || (next.y<.1f && next.z<4.6f)){
                        Debug.LogError($"Tea boundary {next} from {here}");
                        return false;
                    }
                    var key=new Vector3Int(Mathf.RoundToInt(next.x*5),Mathf.RoundToInt(next.y/.62f),
                                           Mathf.RoundToInt(next.z*5));
                    if(!seen.Add(key))continue;
                    if(next.x> -4 && next.y<.1f)mask|=1;
                    if(next.y>4){
                        if(next.z<0)mask|=2;
                        if(next.x< -11 && next.x> -13 && next.z>8 && next.z<10)mask|=4;
                        if(next.x>1.2f && next.z>3 && next.z<5)mask|=8;
                        if(next.x>1.2f && next.z>6 && next.z<8)mask|=16;
                        if(next.x> -10 && next.x< -8 && next.z>10.5f)mask|=32;
                    }
                    queue.Enqueue(next);
                }
            }
            Debug.Log($"ICE_TEA_SUPPORT {seen.Count} {mask}");
            return mask==63;
        }finally{
            body.enabled=active;
            Physics.SyncTransforms();
        }
    }

    // Compare both projectors at the same eye, with a third view of the
    // panes without reflection to measure the visible contribution.
    bool TeaWindow(Camera cam,RenderTexture rt,string name,float yaw){
        var saved=transform.rotation;
        var pixels=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        var data=cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        bool post=data.renderPostProcessing;
        try{
            transform.rotation=Quaternion.Euler(0,yaw,0);
            data.SetRenderer(1);
            data.renderPostProcessing=false;
            byte[] Draw(){
                cam.Render();
                ReadDisplay(rt,pixels);
                return pixels.GetRawTextureData();
            }
            glass.Render(fullWindow:true);
            if(!glass.DiningProjection(false))return false;
            var wide=Draw();
            var control=Draw();
            glass.Render();
            if(!glass.DiningProjection(true))return false;
            var band=Draw();
            glass.Render(false);
            var clear=Draw();
            long error=0,signal=0,drift=0;
            int visible=0;
            for(int i=0;i<wide.Length;i++){
                error+=Mathf.Abs(wide[i]-band[i]);
                drift+=Mathf.Abs(wide[i]-control[i]);
                int gain=Mathf.Abs(wide[i]-clear[i]);
                signal+=gain;
                if(gain>8)visible++;
            }
            Debug.Log($"ICE_TEA_GLASS {name} {visible} {error} {signal} {drift}");
            return visible>1000 && drift*100<signal && error*4<signal;
        }finally{
            transform.rotation=saved;
            data.SetRenderer(0);
            data.renderPostProcessing=post;
            Destroy(pixels);
            glass.Render();
        }
    }

    IEnumerator TeaReview(){
        yield return null;
        var cam=GetComponent<Camera>();
        cam.enabled=false;
        var rt=new RenderTexture(1280,720,24,optics.FrameFormat){antiAliasing=optics.Samples};
        cam.targetTexture=rt;
        Physics.SyncTransforms();
        if(!PassPair("tea",new Vector3(-6.49f,4.06f,8.24f),new Vector3(-6.49f,4.06f,11.31f),.72f) ||
           !PassPair("westLane",new Vector3(-6.87f,0,3.55f),new Vector3(-17.37f,0,3.55f),.79f) ||
           !PassPair("backLane",new Vector3(-17.04f,.39f,13.54f),new Vector3(-6.89f,.39f,13.54f),.83f) ||
           !TeaSurvey()){Application.Quit(58);yield break;}
        var path=TeaPath();
        int count=0;
        for(int pass=0;pass<3;pass++){
            if(pass==1)System.Array.Reverse(path);
            if(pass==2){
                // Extra stills only. Preserve the original timed turns and
                // the two end points of the handcart passage.
                var inspection=new List<Crossing>(TeaLane());
                inspection.Insert(3,new Crossing(-4.67f,-1.014f,0,"post",-90,-4));
                inspection.Insert(8,new Crossing(4.705f,-1.018f,0,"proofs",90,-5));
                path=inspection.ToArray();
            }
            for(int i=0;i<path.Length;i++){
                var node=path[i];
                int n=0;
                while(true){
                    var pos=transform.position;
                    var delta=node.floor-pos;
                    delta.y=0;
                    if(delta.magnitude<.034f)break;
                    if(++n>750 || pos.y<1.35f || pos.y>6){
                        Debug.LogError($"Blocked tea {pass} leg {i} at {pos} toward {node.floor}");
                        Application.Quit(55);yield break;
                    }
                    Walk(Vector3.ClampMagnitude(delta*24,1),1f/60);
                }
                if(Mathf.Abs(transform.position.y-1.62f-node.floor.y)>.1f){
                    Debug.LogError($"Tea level mismatch {pass} leg {i} at {transform.position} toward {node.floor}");
                    Application.Quit(56);yield break;
                }
                if(pass==1 && (i==31 || i==32) &&
                   !TeaWindow(cam,rt,i==31?"turn":"aisle",i==31?163:180)){
                    Debug.LogError("Dining projection mismatch "+i);
                    Application.Quit(68);yield break;
                }
                if(node.frame==null || pass==1)continue;
                transform.rotation=Quaternion.Euler(node.tilt,node.heading,0);
                SetLook(0);
                pavement.Preview(false);
                if(!Capture(cam,rt,"tea-"+node.frame)){Application.Quit(57);yield break;}
                if((node.frame=="room" || node.frame=="tower") && !CheckPanel(node.frame,Vector3.left,false)){
                    Debug.LogError("Blocked tea panel "+node.frame);
                    Application.Quit(66);yield break;
                }
                count++;
                yield return null;
            }
            Debug.Log($"ICE_TEA_PATH {pass} {path.Length} {transform.position}");
        }
        cam.targetTexture=null;
        Destroy(rt);
        if(!CheckFerryTour(true)){Application.Quit(59);yield break;}
        Debug.Log($"ICE_TEA_OK {count}");
        Application.Quit();
    }
}
