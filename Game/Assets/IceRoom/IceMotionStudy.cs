using System.Collections;
using System.IO;
using System.Linq;
using UnityEngine;

public sealed partial class IceRoomWalk
{
    static void CheckStationaryVelocity(string view){
        var tx=Shader.GetGlobalTexture("_MotionVectorTexture") as RenderTexture;
        if(!tx || !tx.IsCreated() || tx.width!=1280 || tx.height!=720){
            Debug.LogError("Motion vector texture unavailable");Application.Quit(83);return;
        }
        var buf=new Texture2D(tx.width,tx.height,TextureFormat.RGBAFloat,false,true);
        var swap=RenderTexture.active;
        var dst=RenderTexture.GetTemporary(tx.width,tx.height,0,RenderTextureFormat.ARGBFloat);
        try{
            Graphics.Blit(tx,dst);
            RenderTexture.active=dst;
            buf.ReadPixels(new Rect(0,0,tx.width,tx.height),0,0,false);
            int moving=0;
            var pixels=buf.GetRawTextureData<Color>();
            for(int i=0;i<pixels.Length;i++){
                var v=pixels[i];
                if(!(Mathf.Abs(v.r)<=.0001f && Mathf.Abs(v.g)<=.0001f))moving++;
            }
            Debug.Log($"ICE_STATIC_VELOCITY {view} {moving}");
        }finally{
            RenderTexture.active=swap;
            RenderTexture.ReleaseTemporary(dst);
            Destroy(buf);
        }
    }
    // Separate probes for temporal noise and actual window pacing. No
    // readback, screenshot encoding or log I/O in the timed frame loop.
    IEnumerator MotionStudy(string[] args){
        yield return null;
        var cam=GetComponent<Camera>();
        if(!optics.Temporal || Screen.width!=1280 || Screen.height!=720){
            Debug.LogError("Motion study needs 1280x720 TAA");Application.Quit(80);yield break;
        }
        SetNight(false);
        bool timed=args.Contains("-iceWindow");
        bool reflectFront=!args.Contains("-iceProbeGlass");
        bool warm=args.Contains("-iceCold")==false;
        QualitySettings.vSyncCount=0;
        Application.targetFrameRate=timed?60:-1;
        var stops=new[]{
            new Crossing(ExitX,LandingZ,0,"stop",StartYaw,StartTilt),
            new Crossing(-3.32f,-4.23f,0,"arcade",29,-8),
            new Crossing(-3.32f,-4.23f,0,"shops",-175,-14),
            new Crossing(0,3.12f,0,"cafe",-90,0),
            new Crossing(16.47f,11.08f,0,"fork",46,1),
            new Crossing(27.82f,47.46f,-3.36f,"hall",-112,-18)
        };
        if(args.Contains("-iceSweepStudy"))stops=new[]{
            new Crossing(-3.32f,-4.23f,0,"stop",37,1),
            new Crossing(-2.65f,-1.47f,0,"arcade",13,1),
            new Crossing(0,-2.4f,0,"shops",37,-4),
            new Crossing(0,3.12f,0,"cafe",-90,0),
            new Crossing(0,1.75f,0,"fork",143,3),
            new Crossing(0,5.3f,0,"hall",-138,6)
        };
        bool stride=args.Contains("-iceStride");
        if(stride)stops=new[]{
            new Crossing(-3.32f,-4.23f,0,"street",25,-5),
            new Crossing(-2.65f,-1.47f,0,"window",0,4),
            new Crossing(0,-2.4f,0,"door",0,2),
            new Crossing(0,1.75f,0,"mirror",-112,2),
            new Crossing(0,5.3f,0,"counter",-138,6),
            new Crossing(16.47f,7.95f,0,"bend",20,-6)
        };
        if(stride && !timed){
            Debug.LogError("Stride needs a timed window");Application.Quit(82);yield break;
        }
        Debug.Log($"ICE_MOTION {SystemInfo.graphicsDeviceName} fov={cam.fieldOfView} near={cam.nearClipPlane} far={cam.farClipPlane} window={timed}");
        var dir=Path.Combine(Application.dataPath,"..","MotionStudy");
        RenderTexture rt=null;
        Texture2D rgb=null;
        if(!timed){
            Directory.CreateDirectory(dir);
            cam.enabled=false;
            rt=new RenderTexture(1280,720,24,optics.FrameFormat);
            cam.targetTexture=rt;
            rgb=new Texture2D(1280,720,TextureFormat.RGB24,false);
        }
        // Cuts are setup only. Each timed sample is an uninterrupted turn
        // at eye height, with the same controller, camera and fan as play.
        const int cycle=120;
        int frame=0;
        using(var trace=timed?new IceFrameTrace(cam,cycle*stops.Length,true):null){
            foreach(var stop in stops){
                body.enabled=false;
                body.transform.position=stop.floor+Vector3.up*1.63f;
                body.enabled=true;
                transform.rotation=Quaternion.Euler(stop.tilt,stop.heading,0);
                optics.ResetEye();
                if(timed && frame>0){
                    // Pause measurement across cuts, including settle frames.
                    trace.Pause();
                }
                for(int k=0;k<(timed?(warm?24:2):24);k++){
                    glass.Render(reflectFront);
                    if(!timed)cam.Render();
                    yield return null;
                }
                if(timed){
                    if(frame==0)trace.Start();else trace.Resume();
                    for(int k=0;k<cycle;k++){
                        float yawOffset=k<12?90f*k/12:k<32?90f-180f*(k-12)/20:
                            k<68?-90f+360f*(k-32)/36:k<76?270f:
                            k<96?270f+180f*(k-76)/20:k<108?450f-90f*(k-96)/12:360f;
                        transform.rotation=Quaternion.Euler(stop.tilt,stop.heading+yawOffset,0);
                        Spin(1/60f);
                        Vector3 travel=Vector3.zero;
                        if(stride)travel=frame/cycle==0 || frame/cycle==1?Vector3.right:Vector3.forward;
                        Walk(travel,1/60f);
                        trace.Moved(frame,frame/cycle,glass.Draws);
                        glass.Render(reflectFront);
                        trace.Reflected(frame,glass);
                        trace.Submitted(frame);
                        yield return null;
                        trace.Finish(frame++);
                    }
                }else{
                    using(var output=File.Create(Path.Combine(dir,stop.frame+".rgb"))){
                        for(int i=0;i<24;i++){
                            float angle=i<12?0:(i-11)*.14f;
                            transform.rotation=Quaternion.Euler(stop.tilt,stop.heading+angle,0);
                            glass.Render(reflectFront);
                            cam.Render();
                            ReadDisplay(rt,rgb);
                            var bytes=rgb.GetRawTextureData();
                            output.Write(bytes,0,bytes.Length);
                            if(i==11 && args.Contains("-iceProbeVectors")){
                                CheckStationaryVelocity(stop.frame);
                            }
                            if(i==11)File.WriteAllBytes(Path.Combine(dir,stop.frame+".png"),rgb.EncodeToPNG());
                            yield return null;
                        }
                    }
                }
            }
            if(timed && !trace.Report(frame)){Application.Quit(81);yield break;}
        }
        if(!timed){
            cam.targetTexture=null;
            Destroy(rt);Destroy(rgb);
        }
        Debug.Log("ICE_MOTION_OK "+frame);
        Application.Quit();
    }
}
