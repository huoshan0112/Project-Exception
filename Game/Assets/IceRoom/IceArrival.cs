using System.Collections;
using System.Linq;
using UnityEngine;

// Ground-level handoff and collision study only. The time of day, bus model,
// companion identity and cutscene belong to later work.
public sealed partial class IceRoomWalk
{
    const float ExitX=4.82f,LandingZ=-14.91f;
    const float StartYaw=15.5f,StartTilt=-10;
    const float DeckY=.11f;
    static readonly Vector3 BusCentre=new Vector3(2.17f,1.47f,-12.05f);
    static readonly Vector3 BusSize=new Vector3(8.2f,3.12f,2.4f);

    // One route drives both the walkthrough and paced test. Durations are
    // in 24 Hz samples, rounded cumulatively by the 60 Hz timing harness.
    static void NorthWalk(out Vector4[] path,out int[] frames){
        path=new[]{
            new Vector4(ExitX,LandingZ,47,-10),new Vector4(ExitX,LandingZ,-22,-9),
            new Vector4(2.62f,-14.67f,-64,-2),new Vector4(.45f,-13.96f,-164,2),
            new Vector4(.45f,-13.96f,-88,-3),new Vector4(-3.32f,-14.56f,-12,7),
            new Vector4(-3.32f,-11,4,9),new Vector4(-3.32f,-8.43f,27,-12),
            new Vector4(-3.15f,-5.39f,30,-8),new Vector4(0,-3,0,1),
            new Vector4(0,.54f,2,2),new Vector4(0,2.16f,70,16),
            new Vector4(0,2.16f,162,5),new Vector4(0,-3,196,2),
            new Vector4(-3.15f,-5.39f,200,3),new Vector4(-3.32f,-8.43f,180,8),
            new Vector4(-3.32f,-14.56f,148,2),new Vector4(.03f,-14.62f,90,0),
            new Vector4(ExitX,LandingZ,48,-9),new Vector4(ExitX,LandingZ,StartYaw,StartTilt)
        };
        frames=new[]{21,30,29,36,30,46,45,33,40,48,44,22,34,63,48,38,75,43,60,19};
    }

    bool CheckBus(){
        Physics.SyncTransforms();
        // Tyre contact is at -0.115. Leave 25 mm above the road for the
        // clearance query. The test bus must not occupy the crossing.
        float kerbGap=IceEnamel.PlatformEdge-(BusCentre.z-BusSize.z*.5f);
        if(kerbGap>=0 || kerbGap<-.2f || BusCentre.x-BusSize.x*.5f<=-2.409f ||
           Physics.CheckBox(BusCentre,BusSize*.5f,Quaternion.identity,~0,QueryTriggerInteraction.Ignore))
            return false;
        return true;
    }
    static CharacterController Rider(GameObject rig){
        var passenger=rig.AddComponent<CharacterController>();
        passenger.height=1.8f;
        passenger.radius=.29f;
        passenger.skinWidth=.022f;
        passenger.center=new Vector3(0,-.72f,0);
        passenger.stepOffset=.16f;
        return passenger;
    }
    // Use the same collision step, speed, eye height and gravity as free walk.
    static bool Approach(CharacterController passenger,float x,float z){
        for(int step=0;step<300;step++){
            var pos=passenger.transform.position;
            var offset=new Vector3(x-pos.x,0,z-pos.z);
            if(offset.magnitude<.025f)return true;
            if(pos.y<1.44f || pos.y>1.8f)return false;
            passenger.Move((Vector3.ClampMagnitude(offset*60,2.4f)-Vector3.up*3)/60);
        }
        return false;
    }

    IEnumerator ArrivalReview(){
        yield return null;
        var deck=new GameObject("Temporary bus door envelope");
        var slab=deck.AddComponent<BoxCollider>();
        slab.center=new Vector3(BusCentre.x,DeckY-.08f,BusCentre.z);
        slab.size=new Vector3(BusSize.x,.16f,BusSize.z);
        foreach(float side in new[]{-1f,1f}){
            var jamb=deck.AddComponent<BoxCollider>();
            jamb.center=new Vector3(ExitX+.66f*side,1.23f,-13.20f);
            jamb.size=new Vector3(.08f,2.24f,.10f);
        }
        var second=new GameObject("Passenger clearance study");
        second.transform.position=new Vector3(ExitX,DeckY+1.64f,-11.9f);
        var companion=Rider(second);
        Physics.SyncTransforms();
        if(!Approach(body,ExitX,LandingZ) || !Approach(body,3.67f,LandingZ) ||
           !Approach(companion,ExitX,-14.76f) || !Approach(companion,6.8f,-14.76f) ||
           !Approach(body,ExitX,LandingZ) || Mathf.Abs(body.transform.position.y-1.63f)>.055f ||
           Mathf.Abs(second.transform.position.y-1.63f)>.055f){
            Debug.LogError($"Blocked exit {body.transform.position} {second.transform.position}");
            Application.Quit(31);yield break;
        }
        Debug.Log($"ICE_EXIT_OK {body.transform.position} {second.transform.position}");
        Destroy(second);
        Destroy(deck);
        yield return null;

        var cam=GetComponent<Camera>();
        cam.enabled=false;
        var shot=new RenderTexture(1280,720,24,optics.FrameFormat){antiAliasing=optics.Samples};
        cam.targetTexture=shot;
        NorthWalk(out var points,out var lengths);
        int pics=0;
        for(int i=-1;i<points.Length;i++){
            var p=i<0?new Vector4(ExitX,LandingZ,StartYaw,StartTilt):points[i];
            bool lane=i==6 || i==7 || i==15;
            if(!Approach(body,p.x,p.y) || Mathf.Abs(transform.position.y-(lane?1.527f:1.64f))>.065f){
                Debug.LogError($"Arrival detour at {i} {transform.position}");
                Application.Quit(32);yield break;
            }
            transform.rotation=Quaternion.Euler(p.w,p.z,0);
            string view=i<0?"landing":i==0?"routes":i==1?"arcade":i==3?"grocer":
                i==5?"crossing":i==7?"kerb":i==11?"breakfast":i==12?"outward":i==17?"return":null;
            if(view!=null){
                foreach(int light in new[]{0,3,1}){
                    SetLook(light);
                    pavement.Preview(false);
                    if(!Capture(cam,shot,"north-"+view+"-"+light)){Application.Quit(33);yield break;}
                    pics++;
                    yield return null;
                }
            }
        }
        cam.targetTexture=null;
        Destroy(shot);
        Debug.Log($"ICE_ARRIVAL_OK {pics} {lengths.Sum()} {transform.position}");
        Application.Quit();
    }
}
