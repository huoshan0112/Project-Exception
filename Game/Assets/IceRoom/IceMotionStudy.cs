using System.Collections;
using System.IO;
using System.Linq;
using UnityEngine;

public sealed partial class IceRoomWalk
{
    // Compare exactly the same projection with and without solid-wall
    // rejection. Keep casting enabled. The secondary renderer avoids SSAO
    // noise and TAA history. A third draw checks the reference for drift.
    IEnumerator RoomStudy(Camera cam){
        var data=cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        // Extra precision for the diagnostic target only. The running game
        // keeps its packed HDR buffer.
        var frame=new RenderTexture(1280,720,24,RenderTextureFormat.ARGBHalf);
        var rgb=new Texture2D(1280,720,TextureFormat.RGB24,false);
        cam.enabled=false;
        cam.targetTexture=frame;
        data.SetRenderer(1);
        data.renderPostProcessing=false;
        data.antialiasing=UnityEngine.Rendering.Universal.AntialiasingMode.None;
        var stops=new[]{
            new Crossing(ExitX,LandingZ,0,"bus",15,-10),
            new Crossing(-3.32f,-4.23f,0,"gable",29,-19),
            new Crossing(0,-1.47f,0,"entry",5,-18),
            new Crossing(0,2.15f,0,"east",82,-21),
            new Crossing(0,2.15f,0,"west",-80,-18),
            new Crossing(0,2.15f,0,"up",0,-61),
            new Crossing(0,5.34f,0,"aisle",-90,-4),
            new Crossing(-4.42f,5.66f,0,"slit",101,-4),
            new Crossing(-8.93f,8.15f,0,"court",69,-5),
            new Crossing(0,4.16f,4.06f,"upper",100,12),
            new Crossing(-.56f,-1.303f,4.06f,"window",152,12),
            new Crossing(7.521f,-4.23f,0,"photo",20,-12),
            new Crossing(7.521f,-1.422f,0,"counter",43,5),
            new Crossing(7.521f,1.376f,0,"pass",5,-5),
            new Crossing(7.521f,3.575f,0,"camera",9,6),
            new Crossing(9.642f,3.575f,0,"roof",-14,-52),
            new Crossing(9.802f,8.919f,0,"file",0,-9),
            new Crossing(9.802f,10.883f,0,"return",180,1),
            new Crossing(16.47f,11.08f,0,"square",-109,-4),
            new Crossing(0,2.15f,0,"again",82,-21)
        };
        byte[] Draw(){
            cam.Render();
            ReadDisplay(frame,rgb);
            return rgb.GetRawTextureData();
        }
        int faults=0,useful=0,reflected=0;
        foreach(var point in stops){
            transform.SetPositionAndRotation(point.floor+Vector3.up*1.63f,Quaternion.Euler(point.tilt,point.heading,0));
            int before=glass.Draws,prior=district.HiddenRoomCount;
            glass.Render();
            if(glass.Draws>before){
                if(prior>0)reflected++;
                if(district.HiddenRoomCount!=0)faults++;
            }
            var actual=Draw();
            int count=district.HiddenRoomCount,triangles=district.HiddenRoomTris;
            int frustum=district.RoomFrustum(cam);
            if(frustum>0)useful++;
            district.ReferenceRooms=true;
            var full=Draw();
            var control=Draw();
            if(district.HiddenRoomTris!=0)faults++;
            district.ReferenceRooms=false;
            // Leave the main eye selected for the next view. A subsequent
            // planar pass must release that selection before culling.
            var restored=Draw();
            if(district.HiddenRoomCount!=count || district.HiddenRoomTris!=triangles)faults++;
            int changes=0,drift=0,peak=0;
            for(int i=0;i<actual.Length;i++){
                int delta=Mathf.Max(Mathf.Abs(actual[i]-full[i]),Mathf.Abs(restored[i]-full[i]));
                if(delta>peak)peak=delta;
                if(delta>1)changes++;
                if(Mathf.Abs(full[i]-control[i])>1){
                    if(drift==0)Debug.Log($"ICE_CONTROL {point.frame} {i/3%1280} {719-i/(1280*3)} {full[i]} {control[i]}");
                    drift++;
                }
            }
            Debug.Log($"ICE_ROOM_SCREEN {point.frame} {count} {triangles} {frustum} {peak} {changes} {drift}");
            if(changes!=0 || drift!=0){
                faults++;
                File.WriteAllBytes(Path.Combine(Application.dataPath,"..","room-"+point.frame+".png"),rgb.EncodeToPNG());
            }
            yield return null;
        }
        cam.targetTexture=null;
        Destroy(frame);Destroy(rgb);
        if(faults!=0 || useful==0 || reflected==0){
            Debug.LogError($"Room comparison failed {faults} {useful}");Application.Quit(86);yield break;
        }
        Debug.Log($"ICE_ROOMS_OK {stops.Length} {useful} {reflected}");
        Application.Quit();
    }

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
    // Hold the actual camera and all probes fixed. Only the position used
    // for choosing room lights moves by one walking step across an edge.
    IEnumerator LampStudy(Camera cam){
        var data=cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        var frame=new RenderTexture(1280,720,24,RenderTextureFormat.ARGBHalf);
        var rgb=new Texture2D(1280,720,TextureFormat.RGB24,false);
        cam.enabled=false;
        cam.targetTexture=frame;
        data.SetRenderer(1);
        data.renderPostProcessing=false;
        data.antialiasing=UnityEngine.Rendering.Universal.AntialiasingMode.None;
        var edges=new[]{
            new Crossing(5,-4.23f,0,"tea-east",-41,-19),
            new Crossing(2,-6,0,"tea-upper",0,-26),
            new Crossing(-9,18,0,"tea-rear",180,-2),
            new Crossing(4.2f,-4.23f,0,"photo-west",51,-3),
            new Crossing(13,-4.23f,0,"photo-east",-57,-2),
            new Crossing(7.521f,-7.4f,0,"photo-door",2,-3),
            new Crossing(9.81f,14,0,"photo-rear",180,-1)
        };
        var outwards=new[]{Vector3.right,Vector3.back,Vector3.forward,Vector3.left,
            Vector3.right,Vector3.back,Vector3.forward};
        byte[] Read(Vector3 at,bool stepped){
            district.SelectRoomLights(at,stepped);
            cam.Render();
            ReadDisplay(frame,rgb);
            return rgb.GetRawTextureData();
        }
        int Count(byte[] a,byte[] b,out int max){
            max=0;
            int count=0;
            for(int k=0;k<a.Length;k+=3){
                int v=0;
                for(int j=0;j<3;j++)v=Mathf.Max(v,Mathf.Abs(a[k+j]-b[k+j]));
                if(v>max)max=v;
                if(v>8)count++;
            }
            return count;
        }
        int failed=0,baselines=0;
        for(int look=0;look<2;look++){
            SetNight(look==1);
            for(int i=0;i<edges.Length;i++){
                var point=edges[i];
                var at=point.floor+Vector3.up*1.63f;
                var axis=outwards[i];
                transform.SetPositionAndRotation(at,Quaternion.Euler(point.tilt,point.heading,0));
                glass.Render();
                int Compare(float offset,bool stepped,out int max){
                    var a=Read(at+axis*(offset-.02f),stepped);
                    var b=Read(at+axis*(offset+.02f),stepped);
                    return Count(a,b,out max);
                }
                int old=Compare(0,true,out int om);
                int edge=Compare(0,false,out int em);
                int mid=Compare(1.2f,false,out int mm);
                int far=Compare(2.4f,false,out int fm);
                var close=at-axis*.06f;
                var restored=Read(close,false);
                int back=Count(restored,Read(close,false),out int drift);
                Debug.Log($"ICE_LAMP {look} {point.frame} {old} {om} {edge} {em} {mid} {mm} {far} {fm} {back} {drift}");
                if(old>0)baselines++;
                if(edge+mid+far+back>0 || drift>1)failed++;
                yield return null;
            }
        }
        cam.targetTexture=null;
        Destroy(frame);Destroy(rgb);
        if(failed>0 || baselines==0){
            Debug.LogError($"Lamp comparison failed {failed} {baselines}");Application.Quit(87);yield break;
        }
        Debug.Log($"ICE_LAMPS_OK {edges.Length*2} {baselines}");
        Application.Quit();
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
        if(args.Contains("-iceLampStudy")){
            yield return LampStudy(cam);
            yield break;
        }
        if(args.Contains("-iceRoomStudy")){
            yield return RoomStudy(cam);
            yield break;
        }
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
        bool glide=args.Contains("-iceGlide");
        if(glide || args.Contains("-iceSweepStudy"))stops=new[]{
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
                            if(glide){
                                angle=i<7?8*(i+1):i<19?56-8*(i-6):-40;
                                Walk(stop.frame=="cafe" || stop.frame=="hall"?Vector3.forward:Vector3.right,1/60f);
                                Spin(1/60f);
                            }
                            transform.rotation=Quaternion.Euler(stop.tilt,stop.heading+angle,0);
                            glass.Render(reflectFront);
                            cam.Render();
                            ReadDisplay(rt,rgb);
                            if(glide)Debug.Log($"ICE_GLIDE {stop.frame} {i} {glass.PassMask} {glass.Pixels} {Time.frameCount}");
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
            Debug.Log($"ICE_SHELTERED_DRAWS {glass.ShelteredDraws}");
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
