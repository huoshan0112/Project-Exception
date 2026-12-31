using System.Collections;
using System.Linq;
using UnityEngine;

public sealed partial class IceRoomWalk
{
    // Step along one continuous path in both the paced player and the
    // collision review. One coordinate unit is a metre. Headings unwrap
    // across north to avoid accidental full turns at a segment boundary.
    static void QuarterWalk(out Vector4[] path,out int[] frames){
        path=new[]{
            new Vector4(2.45f,-14.61f,-67,0),
            new Vector4(-3.32f,-14.56f,-8,4),
            new Vector4(-3.32f,-8.43f,33,-9),
            new Vector4(-3.15f,-4.23f,60,-2),
            new Vector4(0,-4.23f,55,-4),
            new Vector4(5.03f,-4.23f,0,-4),
            new Vector4(5.03f,.46f,0,-3),
            new Vector4(5.03f,5.06f,1,4),
            new Vector4(5.03f,10.91f,-26,-3),
            new Vector4(4.77f,13.31f,-85,-1),
            new Vector4(.37f,13.31f,-190,1),
            new Vector4(.37f,13.31f,-268,-6),
            new Vector4(.37f,13.31f,-339,-12),
            new Vector4(-5.02f,13.31f,-509,0),
            new Vector4(-5.02f,9.97f,-540,4),
            new Vector4(-5.02f,3.17f,-540,1),
            new Vector4(-5.02f,-4.23f,-607,-5),
            new Vector4(2.03f,-4.23f,-652,-9),
            new Vector4(9.17f,-4.23f,-671,-12),
            new Vector4(13.24f,-3.78f,-708,-11),
            new Vector4(16.44f,-3.51f,-712,-4),
            new Vector4(16.44f,2.34f,-795,-8),
            new Vector4(14.92f,2.745f,-805,1),
            new Vector4(13.247f,2.745f,-720,42),
            new Vector4(13.247f,2.745f,-794,-8),
            new Vector4(14.92f,2.745f,-707,-4),
            new Vector4(16.44f,2.34f,-654,-8),
            new Vector4(16.44f,5.51f,-708,-5),
            new Vector4(16.48f,7.97f,-667,-3),
            new Vector4(21.16f,11.82f,-670,-3),
            new Vector4(24.29f,14.71f,-699,-3),
            new Vector4(25.37f,17.53f,-707,-2),
            new Vector4(28.72f,17.768f,-649,1),
            new Vector4(29.42f,20.48f,-716,7),
            new Vector4(29.42f,20.48f,-716,-10),
            new Vector4(29.42f,20.48f,-877,-1),
            new Vector4(28.72f,17.768f,-941,1),
            new Vector4(25.37f,17.53f,-989,0),
            new Vector4(24.29f,14.71f,-942,3),
            new Vector4(21.16f,11.82f,-946,0),
            new Vector4(16.48f,7.97f,-915,-1),
            new Vector4(16.44f,5.51f,-880,-6),
            new Vector4(16.44f,-3.51f,-941,-2),
            new Vector4(9.17f,-4.23f,-996,-1),
            new Vector4(-5.02f,-4.23f,-1068,0),
            new Vector4(-5.02f,5.06f,-1080,3),
            new Vector4(-5.02f,13.31f,-993,1),
            new Vector4(5.03f,13.31f,-926,-2),
            new Vector4(5.03f,3.17f,-900,0),
            new Vector4(5.03f,-4.23f,-984,-4),
            new Vector4(-3.32f,-4.23f,-925,1),
            new Vector4(-3.32f,-14.56f,-815,1),
            new Vector4(ExitX,LandingZ,-704.5f,StartTilt)
        };
        // Second visit goes through the other opening, returning via the
        // photographer. Keep this reverse walk independent of the quay.
        var last=new Vector2(ExitX,LandingZ);
        frames=new int[path.Length];
        float yaw=StartYaw;
        for(int i=0;i<path.Length;i++){
            var point=path[i];
            var end=new Vector2(point.x,point.y);
            float turn=Mathf.Abs(point.z-yaw)/111;
            float travel=Vector2.Distance(last,end)/2.26f;
            frames[i]=Mathf.CeilToInt(Mathf.Max(.41f,turn,travel)*24);
            last=end;
            yaw=point.z;
        }
    }

    IEnumerator QuarterReview(){
        yield return null;
        if(!CheckDistrict()){Application.Quit(38);yield break;}
        var cameraRig=GetComponent<Camera>();
        cameraRig.enabled=false;
        var rt=new RenderTexture(1280,720,24,optics.FrameFormat){antiAliasing=optics.Samples};
        cameraRig.targetTexture=rt;
        QuarterWalk(out var path,out var frames);
        int steps=0,pics=0;
        string[] names={"east","incline","yard","receiving","home","west","emerging",
                        "square","banyan","game","studio","lane","bend","turn","river","tower","back","reverse"};
        int[] shots={5,7,9,10,12,14,16,18,21,23,24,28,29,30,33,34,40,46};
        var last=new Vector2(ExitX,LandingZ);
        for(int i=0;i<path.Length;i++){
            var p=path[i];
            var end=new Vector2(p.x,p.y);
            int count=frames[i]*5/2;
            for(int j=1;j<=count;j++){
                var goal=Vector2.Lerp(last,end,(float)j/count);
                var pos=transform.position;
                var delta=new Vector3(goal.x-pos.x,0,goal.y-pos.z);
                if(delta.magnitude>.19f || pos.y<1.42f || pos.y>2.13f ||
                   (goal.y>11 && Mathf.Abs(goal.x)<6 && Mathf.Abs(pos.y-2.03f)>.08f)){
                    Debug.LogError($"Blocked quarter {i} step {j} at {pos} toward {goal}");
                    Application.Quit(36);yield break;
                }
                Walk(Vector3.ClampMagnitude(delta*25,1),1f/60);
                steps++;
            }
            last=end;
            transform.rotation=Quaternion.Euler(p.w,p.z,0);
            int shot=System.Array.IndexOf(shots,i);
            if(shot<0)continue;
            foreach(int light in new[]{0,3,1}){
                SetLook(light);
                pavement.Preview(false);
                if(!Capture(cameraRig,rt,"quarter-"+names[shot]+"-"+light)){Application.Quit(37);yield break;}
                pics++;
                yield return null;
            }
        }
        cameraRig.targetTexture=null;
        Destroy(rt);
        Debug.Log($"ICE_QUARTER_OK {pics} {steps} {frames.Sum()} {transform.position}");
        Application.Quit();
    }
}
