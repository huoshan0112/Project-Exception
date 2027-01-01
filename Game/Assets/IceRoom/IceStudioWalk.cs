using System.Collections;
using UnityEngine;

public sealed partial class IceRoomWalk
{
    static Crossing[] StudioPath(){
        return new[]{
            new Crossing(ExitX,LandingZ,0),
            new Crossing(9.11f,-14.66f,0,"front",-2,-15),
            new Crossing(2.46f,-14.56f,0),
            new Crossing(-3.32f,-14.56f,0),new Crossing(-3.32f,-4.23f,0),
            new Crossing(3.851f,-4.23f,0,"row",64,-26),
            new Crossing(7.521f,-4.23f,0,"shop",20,-12),
            new Crossing(7.521f,-1.422f,0,"lobby",43,5),
            new Crossing(7.521f,1.376f,0,"inside",5,-5),
            new Crossing(7.521f,3.575f,0,"bellows",9,6),
            new Crossing(9.642f,3.575f,0,"roof",-14,-52),
            new Crossing(9.642f,5.82f,0,"lens",-113,6),
            new Crossing(9.802f,7.851f,0,"set",-102,8),
            new Crossing(9.802f,8.919f,0,"store",0,-9),
            new Crossing(9.802f,9.982f,0),new Crossing(9.802f,10.883f,0,"reverse",180,1),
            new Crossing(9.802f,11.344f,0),new Crossing(8.942f,11.344f,0,"strip",0,33),
            new Crossing(8.21f,11.344f,0,"file",-90,8)
        };
    }

    // Probe the actual moving collider, not just the requested door state.
    bool CheckPanel(string name,Vector3 toward,bool closed){
        var start=transform.position;
        bool Shut()=>Physics.Raycast(transform.position,toward,1.16f);
        bool Toggle(){
            if(!district.UseDoor(transform.position))return false;
            for(int i=0;i<48;i++)Walk(Vector3.zero,1f/60);
            return true;
        }
        if(Shut()!=closed || (!closed && !Toggle()) || !Shut())return false;
        for(int i=0;i<32;i++)Walk(toward,1f/60);
        float moved=Vector3.Dot(transform.position-start,toward);
        if(moved<.20f || moved>.87f || !Toggle() || Shut())return false;
        if(!ApproachLevel(start))return false;
        // Let the door start closing, then approach while it is moving.
        // The moving slab must reverse and clear the entire aperture.
        if(!district.UseDoor(transform.position))return false;
        for(int i=0;i<56;i++)Walk(i<32?toward:Vector3.zero,1f/60);
        if(Vector3.Dot(transform.position-start,toward)<1.17f || !ApproachLevel(start) || Shut())return false;
        Debug.Log($"ICE_DOOR {name} {moved:F3}");
        return true;
    }

    bool ApproachLevel(Vector3 goal){
        for(int step=0;step<120;step++){
            var delta=goal-transform.position;
            if(delta.magnitude<.034f)return true;
            delta.y=0;
            Walk(Vector3.ClampMagnitude(delta*24,1),1f/60);
        }
        return false;
    }

    // Extra holds exercise the ordinary sliding door and its actual collider
    // while frame timing is live. Do not synthesize an open aperture.
    int openStudio,shutStudio,reopenStudio,leaveStudio;
    int lastStudioLeg=-1,studioChanges;
    float[] studioLevels;
    float[] StudioTrip(out Vector4[] path,out int[] frames){
        var route=new System.Collections.Generic.List<Crossing>();
        var walk=StudioPath();
        int Hold(Crossing target){
            int segment=route.Count-1;
            route.Add(target);
            return segment;
        }
        foreach(var node in walk){
            route.Add(node);
            if(node.frame=="store")openStudio=Hold(node);
            if(node.frame=="reverse")shutStudio=Hold(node);
        }
        for(int i=walk.Length-2;i>=0;i--){
            var node=walk[i];
            route.Add(node);
            if(node.frame=="reverse")reopenStudio=Hold(node);
            if(node.frame=="store")leaveStudio=Hold(node);
        }
        studioLevels=PlanWalk(route,out path,out frames);
        frames[openStudio]=frames[shutStudio]=frames[reopenStudio]=frames[leaveStudio]=24;
        lastStudioLeg=-1;
        studioChanges=0;
        return studioLevels;
    }

    bool StudioProgress(int segment,float elapsed){
        if(segment!=openStudio && segment!=shutStudio && segment!=reopenStudio && segment!=leaveStudio)
            return true;
        bool opening=segment==openStudio || segment==reopenStudio;
        Vector3 toward=(segment==openStudio || segment==leaveStudio)?Vector3.forward:Vector3.back;
        if(lastStudioLeg!=segment){
            if(Physics.Raycast(transform.position,toward,1.16f)!=opening ||
               !district.UseDoor(transform.position))return false;
            lastStudioLeg=segment;
        }
        if(elapsed==1){
            if(Physics.Raycast(transform.position,toward,1.16f)==opening)return false;
            studioChanges++;
        }
        return true;
    }

    // Review the frontage from real player positions, before revealing
    // the shop names. Do not mutate shared assets or alter the live route.
    bool StreetPlate(Camera cam,RenderTexture rt,string view,float yaw,float pitch,bool pier=false){
        var rotation=transform.rotation;
        var saved=new System.Collections.Generic.Dictionary<Renderer,Material[]>();
        var text=new System.Collections.Generic.List<Renderer>();
        Material clay=null;
        try{
            SetLook(0);
            transform.rotation=Quaternion.Euler(pitch,yaw,0);
            pavement.Preview(false);
            if(!pier && !Capture(cam,rt,"studio-"+view))return false;
            var sample=GameObject.Find("Lingnan").transform;
            var stone=sample.GetComponentsInChildren<MeshRenderer>();
            foreach(var m in stone)
                if(m.name=="Shell_Paint"){
                    clay=new Material(m.sharedMaterial);
                    break;
                }
            if(!clay)return false;
            clay.SetColor("_BaseColor",new Color(.63f,.63f,.63f));
            clay.SetTexture("_BaseMap",Texture2D.whiteTexture);
            clay.SetFloat("_Smoothness",.12f);
            clay.DisableKeyword("_NORMALMAP");
            foreach(var t in FindObjectsOfType<TextMesh>()){
                var r=t.GetComponent<Renderer>();
                if(r && r.enabled){text.Add(r);r.enabled=false;}
            }
            foreach(var m in stone){
                if(!m.enabled || m.forceRenderingOff)continue;
                var b=m.bounds;
                if(pier){
                    if(b.max.x<10 || b.min.x>44 || b.max.z<11 || b.min.z>53 || b.max.y< -3.32f)continue;
                    if(m.name.StartsWith("Clock_",System.StringComparison.Ordinal)){
                        text.Add(m);m.enabled=false;continue;
                    }
                }else if(b.max.y<.15f || b.min.x>16 || b.max.x< -16 || b.min.z>16)continue;
                if(m.name=="Raised characters"){text.Add(m);m.enabled=false;continue;}
                var materials=m.sharedMaterials;
                bool opaque=false;
                foreach(var item in materials)if(item && item.renderQueue<2501)opaque=true;
                if(!opaque)continue;
                saved.Add(m,(Material[])materials.Clone());
                for(int k=0;k<materials.Length;k++)if(materials[k] && materials[k].renderQueue<2501)
                    materials[k]=clay;
                m.sharedMaterials=materials;
            }
            Debug.Log($"ICE_PLATE {view} {saved.Count} {text.Count}");
            Debug.Log($"ICE_CAMERA {view} {cam.transform.position:F3} {yaw} {pitch} {cam.fieldOfView:F1}");
            return saved.Count>20 && text.Count>0 && Capture(cam,rt,(pier?"ferry-":"studio-")+view+"-clay");
        }finally{
            foreach(var kv in saved)kv.Key.sharedMaterials=kv.Value;
            foreach(var m in text)m.enabled=true;
            if(clay)Destroy(clay);
            transform.rotation=rotation;
        }
    }

    // Offline art pass only. Supply -iceReview -iceFerry -iceStudio -iceAlbum.
    // Photograph this district from playable eye positions, once per edition.
    // Public builds only sample the resulting mipmapped contact sheet.
    void PrintAlbum(Camera cam){
        var shots=new[]{
            new Crossing(0,-14.56f,0,"tea",0,-12),
            new Crossing(22.65f,18.94f,0,"pier",10,-11),
            new Crossing(9.642f,5.82f,0,"camera",-113,7),
            new Crossing(-8.93f,5.60f,0,"court",0,-17),
            new Crossing(24.02f,23.6f,-3.36f,"clock",6,-36),
            new Crossing(24.73f,50.34f,0,"vault",171,3),
            new Crossing(-3.32f,-14.56f,0,"west",-44,-14),
            new Crossing(27.82f,47.46f,-3.36f,"hall",-112,-16)
        };
        float[] angles={47,56,46,64,51,68,45,64};
        const int w=240,h=320;
        var frame=new RenderTexture(2*w,2*h,24,optics.FrameFormat){antiAliasing=optics.Samples};
        var film=new Texture2D(2*w,2*h,TextureFormat.RGB24,false);
        var sheet=new Texture2D(1024,1024,TextureFormat.RGB24,false);
        var random=new System.Random(408);
        var ink=new Color32[256*512];
        body.enabled=false;
        cam.targetTexture=frame;
        cam.aspect=(float)w/h;
        SetLook(0);
        pavement.Preview(false);
        for(int i=0;i<shots.Length;i++){
            var p=shots[i];
            transform.SetPositionAndRotation(p.floor+1.63f*Vector3.up,Quaternion.Euler(p.tilt,p.heading,0));
            cam.fieldOfView=angles[i];
            glass.Render();
            cam.Render();
            ReadDisplay(frame,film);
            var rgb=film.GetPixels32();
            float L(int j)=>rgb[j].r*.29f+rgb[j].g*.6f+rgb[j].b*.11f;
            for(int y=0;y<h;y++)for(int x=0;x<w;x++){
                int j=4*w*y+2*x;
                float lum=(L(j)+L(j+1)+L(j+2*w)+L(j+2*w+1))*.25f;
                float u=x/(float)w-.5f,v=y/(float)h-.5f;
                float value=18+Mathf.Clamp((lum-17)*1.13f,0,205)*(1-.51f*(u*u+v*v))+random.Next(-5,6);
                float tone=(i%3==2?.04f:.14f)*(1-value/300);
                if(value*(1+tone)>255 || value<0)throw new System.InvalidOperationException("Print density");
                ink[(y+96)*256+x+8]=new Color32((byte)(value*(1+tone)),(byte)value,(byte)(value*(1-tone*1.6f)),255);
            }
            // Repeat the image edges in each cell instead of bleeding
            // into another frame in the low mips across the street.
            for(int y=0;y<512;y++)for(int x=0;x<256;x++)
                ink[y*256+x]=ink[Mathf.Clamp(y,96,95+h)*256+Mathf.Clamp(x,8,7+w)];
            sheet.SetPixels32(i%4*256,i/4*512,256,512,ink);
            Debug.Log($"ICE_PRINT {i} {p.frame}");
        }
        sheet.Apply(false);
        System.IO.File.WriteAllBytes(System.IO.Path.Combine(Application.dataPath,"..","JiangwanPrints.png"),sheet.EncodeToPNG());
        cam.targetTexture=null;
        frame.Release();
        Destroy(frame);Destroy(film);Destroy(sheet);
    }

    IEnumerator StudioReview(){
        yield return null;
        Physics.SyncTransforms();
        // The timed loop starts and ends at the stop with the door shut.
        // Run it before the close-range probes, which leave it open.
        if(!CheckFerryTour()){Application.Quit(75);yield break;}
        if(!PassPair("studio",new Vector3(7.53f,0,-3.49f),new Vector3(7.53f,0,-.582f),.681f)){
            Application.Quit(61);yield break;
        }
        var cam=GetComponent<Camera>();
        cam.enabled=false;
        if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-iceAlbum")>=0){
            PrintAlbum(cam);
            Application.Quit();
            yield break;
        }
        var rt=new RenderTexture(1280,720,24,optics.FrameFormat){antiAliasing=optics.Samples};
        cam.targetTexture=rt;
        var route=StudioPath();
        int count=0;
        for(int pass=0;pass<2;pass++){
            if(pass==1)System.Array.Reverse(route);
            foreach(var p in route){
                if(!Approach(body,p.floor.x,p.floor.z) || Mathf.Abs(transform.position.y-1.63f)>.14f){
                    Debug.LogError($"Blocked studio {pass} at {transform.position} toward {p.floor}");
                    Application.Quit(62);yield break;
                }
                if(Mathf.Abs(p.floor.z-9.982f)<.01f && district.UseDoor(transform.position)){
                    Debug.LogError("Door accepted a close request on an occupied threshold");
                    Application.Quit(64);yield break;
                }
                if(pass==0 && p.frame==null){
                    string view=null;
                    float yaw=0,pitch=-14;
                    if(p.floor.z< -14.8f){view="station";yaw=-17;}
                    else if(p.floor.z< -14.4f && p.floor.x<0){view="house";yaw=14;}
                    else if(p.floor.z> -4.4f && p.floor.x<0){view="soffit";yaw=46;pitch=-48;}
                    if(view!=null){
                        if(!StreetPlate(cam,rt,view,yaw,pitch)){Application.Quit(76);yield break;}
                        count+=2;
                        if(view=="station"){
                            transform.rotation=Quaternion.Euler(2,-96,0);
                            if(!Capture(cam,rt,"studio-stop-return")){Application.Quit(63);yield break;}
                            count++;
                        }
                        if(view=="soffit"){
                            if(!StreetPlate(cam,rt,"repair",-175,-1) ||
                               !StreetPlate(cam,rt,"upstairs",-175,-24)){
                                Application.Quit(76);yield break;
                            }
                            count+=4;
                            // Same foot position as the upward view, now
                            // checking the west pit and the arcaded walk.
                            transform.rotation=Quaternion.Euler(23,-119,0);
                            if(!Capture(cam,rt,"studio-roots")){Application.Quit(63);yield break;}
                            count++;
                        }
                        if(view=="house"){
                            if(!StreetPlate(cam,rt,"west",-41,-21)){Application.Quit(76);yield break;}
                            count+=2;
                            transform.rotation=Quaternion.Euler(9,-152,0);
                            if(!Capture(cam,rt,"studio-bench")){Application.Quit(63);yield break;}
                            transform.rotation=Quaternion.Euler(27,-138,0);
                            if(!Capture(cam,rt,"studio-tray")){Application.Quit(63);yield break;}
                            count+=2;
                            // Walk past the bracket and read the opposing dial,
                            // then return to the zebra crossing on foot.
                            if(!Approach(body,-7.414f,-14.56f)){Application.Quit(76);yield break;}
                            transform.rotation=Quaternion.Euler(-23,90,0);
                            if(!Capture(cam,rt,"studio-return-dial")){Application.Quit(76);yield break;}
                            transform.rotation=Quaternion.Euler(14,-153,0);
                            if(!Capture(cam,rt,"studio-bakery") || !Approach(body,-6.68f,-13.234f)){
                                Application.Quit(76);yield break;
                            }
                            transform.rotation=Quaternion.Euler(2,-149,0);
                            if(!Capture(cam,rt,"studio-oven") || !Approach(body,p.floor.x,p.floor.z)){
                                Application.Quit(76);yield break;
                            }
                            count+=3;
                            // Look along both approaches from the zebra crossing.
                            foreach(int sign in new[]{-1,1}){
                                transform.rotation=Quaternion.Euler(-4,sign*81,0);
                                var end=sign<0?"street-west":"street-east";
                                if(!Capture(cam,rt,"studio-"+end)){Application.Quit(63);yield break;}
                                count++;
                            }
                        }
                        yield return null;
                    }
                }
                if(p.frame==null || pass!=0)continue;
                SetLook(0);
                transform.rotation=Quaternion.Euler(p.tilt,p.heading,0);
                pavement.Preview(false);
                if(!Capture(cam,rt,"studio-"+p.frame)){Application.Quit(63);yield break;}
                if(p.frame=="row"){
                    transform.rotation=Quaternion.Euler(26,126,0);
                    if(!Capture(cam,rt,"studio-kerb")){Application.Quit(63);yield break;}
                    count++;
                }
                if(p.frame=="shop" || p.frame=="lobby"){
                    bool street=p.frame=="shop";
                    transform.rotation=street?Quaternion.Euler(2,42,0):Quaternion.Euler(-9,-41,0);
                    if(!Capture(cam,rt,street?"studio-window":"studio-album")){Application.Quit(63);yield break;}
                    count++;
                }
                if((p.frame=="store" && !CheckPanel("outside",Vector3.forward,true)) ||
                   (p.frame=="reverse" && !CheckPanel("inside",Vector3.back,false))){
                    Debug.LogError("Blocked plate store door "+p.frame);
                    Application.Quit(65);yield break;
                }
                count++;
                yield return null;
            }
            Debug.Log($"ICE_STUDIO_PATH {pass} {route.Length} {transform.position}");
        }
        cam.targetTexture=null;
        Destroy(rt);
        Debug.Log($"ICE_STUDIO_OK {count}");
        Application.Quit();
    }
}
