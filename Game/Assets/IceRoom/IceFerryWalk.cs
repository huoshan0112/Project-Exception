using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public sealed partial class IceRoomWalk
{
    struct Crossing
    {
        public Vector3 floor;
        public string frame;
        public float heading, tilt;
        public Crossing(float x,float z,float y,string view=null,float yaw=0,float pitch=0){
            floor=new Vector3(x,y,z);frame=view;heading=yaw;tilt=pitch;
        }
    }

    static List<Crossing> FerryPath(){
        const float low=-3.36f;
        var path=new List<Crossing>{
            new Crossing(ExitX,LandingZ,0),
            new Crossing(-3.32f,-14.56f,0),new Crossing(-3.32f,-4.23f,0),
            new Crossing(16.44f,-4.23f,0),new Crossing(16.44f,7.95f,0,"approach",12,-7),
            new Crossing(16.47f,11.08f,0,"fork",46,1),
            new Crossing(16.47f,16.62f,0),
            new Crossing(22.65f,18.94f,0,"terrace",8,-6),
            new Crossing(16.47f,16.62f,0),
            new Crossing(16.47f,22.5f,0,"crown",36,-10),
            new Crossing(16.47f,34.96f,0),
            new Crossing(17.95f,39.52f,0,"threshold",90),
            new Crossing(21.8f,39.52f,0,"gallery",34,16),
            new Crossing(20.82f,50.34f,0,"estuary",20,9),
            new Crossing(24.73f,50.34f,0,"vault",171,3),
            new Crossing(20.82f,50.34f,0),new Crossing(20.82f,35.67f,0),
            new Crossing(24.57f,35.67f,0,"bow",181,-6),
            new Crossing(27.82f,35.67f,0,"flight",0,22),
            new Crossing(27.82f,41.22f,low/2),
            new Crossing(27.82f,47.46f,low,"hall",-112,-18),
            new Crossing(25.71f,45.9f,low,"chairs",211,-17),new Crossing(22.84f,45.9f,low),
            new Crossing(22.84f,40.65f,low),
            new Crossing(22.84f,37.61f,low,"ticket",153,4),
            new Crossing(22.84f,47.46f,low),new Crossing(32.77f,47.46f,low,"wharf",263,-9),
            new Crossing(32.77f,54,low,"bank",0,4),
            new Crossing(32.77f,35.11f,low),new Crossing(30.71f,35.11f,low)
        };
        // Arc-length sampling exercises every tread in both directions.
        int drop=24;
        for(int i=48;i>=0;i--){
            float a=-Mathf.PI/2+i*Mathf.PI/48;
            path.Add(new Crossing(24.6f+6.11f*Mathf.Sin(a),34-6.11f*Mathf.Cos(a),
                low*drop/24,i==24?"landing":null,-90,-3));
            if(i>0 && (i-1)>=6 && (i-1)<42 && (i-1-6)%10<6)drop--;
        }
        path.AddRange(new[]{
            new Crossing(18.49f,35.11f,0),new Crossing(16.47f,35.11f,0),
            new Crossing(16.47f,11.08f,0),new Crossing(18.6f,11.08f,0),
            new Crossing(28.6f,11.08f,low/4,"market",90,5),
            new Crossing(40.6f,11.08f,low/2),new Crossing(40.6f,23.32f,low*.75f),
            new Crossing(40.6f,35.11f,low),new Crossing(32.85f,35.11f,low),
            new Crossing(32.85f,23.6f,low),new Crossing(24.02f,23.6f,low,"clock",6,-32)
        });
        return path;
    }

    // Record one continuous lap in the same camera loop as J3. The short
    // walk tests both directions separately, without timing image encoding.
    float[] FerryTour(out Vector4[] path,out int[] frames,bool tea=false,bool quay=false,bool canvas=false){
        var args=System.Environment.GetCommandLineArgs();
        bool studio=System.Array.IndexOf(args,"-iceStudio")>=0;
        if(System.Array.IndexOf(args,"-iceNorthShops")>=0){
            if(studio || tea || quay || canvas || System.Array.IndexOf(args,"-iceCrossing")>=0 ||
                System.Array.IndexOf(args,"-iceCanvas")>=0 || System.Array.IndexOf(args,"-iceQuay")>=0)
                throw new System.InvalidOperationException("Choose one timed route");
            return PlanWalk(NorthShopTrip(),out path,out frames);
        }
        if(System.Array.IndexOf(args,"-iceCrossing")>=0)
            return PlanWalk(FerryPath().GetRange(0,5),out path,out frames);
        quay|=System.Array.IndexOf(args,"-iceQuay")>=0;
        canvas|=System.Array.IndexOf(args,"-iceCanvas")>=0;
        if(canvas){
            if(studio || tea || quay)throw new System.InvalidOperationException("Choose one timed route");
            return PlanWalk(CanvasTrip(),out path,out frames);
        }
        if(quay){
            if(studio || tea)throw new System.InvalidOperationException("Choose one timed route");
            return PlanWalk(QuayTrip(),out path,out frames);
        }
        if(studio){
            if(tea)throw new System.InvalidOperationException("Choose one timed route");
            return StudioTrip(out path,out frames);
        }
        var route=tea?TeaTour():RoundTrip();
        return PlanWalk(route,out path,out frames);
    }

    // A separate out-and-back look at the boarding side. A named stop
    // requests a gaze independent of the direction of movement. PlanWalk
    // keeps yaw continuous across +/-180. No manual camera cuts or warps.
    static List<Crossing> NorthShopTrip(){
        var path=new List<Crossing>{new Crossing(ExitX,LandingZ,0)};
        path.Add(new Crossing(3.91f,-14.794f,0,"street-dial",-96,2));
        path.Add(new Crossing(1.214f,-14.56f,0,"grocer",-144,4));
        path.Add(new Crossing(-1.65f,-14.55f,0,"clock",-92,-12));
        int bench=path.Count-1;
        path.Add(new Crossing(-3.32f,-14.56f,0,"bench",-152,9));
        path.Add(new Crossing(-3.321f,-14.56f,0,"regulator",-184,-6));
        path.Add(new Crossing(-3.84f,-14.56f,0,"felt",-151,26));
        path.Add(new Crossing(-3.443f,-14.478f,0,"strap",-114,23));
        path.Add(new Crossing(-4.565f,-14.53f,0,"counter",-177,-5));
        path.Add(new Crossing(-5.834f,-14.31f,0,"west",-99,0));
        int bakery=path.Count-1;
        path.Add(new Crossing(-7.414f,-14.56f,0,"back-dial",90,-23));
        path.Add(new Crossing(-7.205f,-14.53f,0,"case",-177,17));
        path.Add(new Crossing(-7.414f,-14.56f,0,"tray",-153,14));
        path.Add(new Crossing(-6.68f,-13.234f,0,"oven",-149,2));
        int cross=path.Count-1;
        path.Add(new Crossing(-3.32f,-14.56f,0,"zebra",-27,-5));
        path.Add(new Crossing(-3.32f,-4.23f,0,"tea",14,-14));
        int homes=path.Count-1;
        path.Add(new Crossing(-3.32f,-4.23f,0,"repair",-175,-1));
        path.Add(new Crossing(-3.948f,-4.31f,0,"brick",-157,-24));
        path.Add(new Crossing(-3.32f,-4.23f,0,"homes",-175,-24));
        path.Add(new Crossing(-1.874f,-4.23f,0,"balcony",-146,-22));
        path.Add(new Crossing(-3.32f,-4.23f,0,"shopfront",-176,-2));
        int back=path.Count-1;
        path.Add(new Crossing(-3.32f,-14.56f,0,"return",178,1));
        path.Add(new Crossing(1.16f,-14.783f,0,"east",87,-3));
        path.Add(new Crossing(ExitX,LandingZ,0,"station",StartYaw,StartTilt));
        Debug.Log($"ICE_SHOPS_RANGE {bench} {bakery} {cross} {homes} {back} {path.Count-1}");
        return path;
    }

    static List<Crossing> RoundTrip(){
        var route=FerryPath();
        // Come back via the pushcart incline and cross the road to the stop.
        int market=route.FindIndex(c=>c.frame=="market");
        int fork=route.FindIndex(c=>c.frame=="fork");
        for(int i=route.Count-2;i>=market-2;i--)route.Add(route[i]);
        for(int i=fork-1;i>=0;i--)route.Add(route[i]);
        return route;
    }

    static float[] PlanWalk(List<Crossing> route,out Vector4[] path,out int[] frames){
        path=new Vector4[route.Count-1];
        frames=new int[path.Length];
        var floor=new float[route.Count];
        float yaw=StartYaw;
        for(int j=1;j<route.Count;j++){
            var node=route[j];
            var delta=node.floor-route[j-1].floor;
            var turn=node.frame==null?Mathf.Atan2(delta.x,delta.z)*Mathf.Rad2Deg:node.heading;
            float change=Mathf.DeltaAngle(yaw,turn);
            yaw+=change;
            float duration=Mathf.Max(delta.magnitude/2.19f,Mathf.Abs(change)/112);
            frames[j-1]=Mathf.Max(5,Mathf.CeilToInt(24*duration));
            path[j-1]=new Vector4(node.floor.x,node.floor.z,yaw,node.tilt);
            floor[j]=node.floor.y;
        }
        return floor;
    }

    bool CheckFerryTour(bool tea=false,bool quay=false,bool canvas=false){
        var levels=FerryTour(out var path,out var frames,tea,quay,canvas);
        int total=0,elapsed=0;
        Vector2 last=new Vector2(ExitX,LandingZ);
        for(int i=0;i<path.Length;i++){
            elapsed+=frames[i];
            int count=(elapsed*5+1)/2-total;
            Vector2 next=new Vector2(path[i].x,path[i].y);
            for(int j=1;j<=count;j++){
                var pos=transform.position;
                var goal=Vector2.Lerp(last,next,(float)j/count);
                var delta=new Vector3(goal.x-pos.x,0,goal.y-pos.z);
                Walk(Vector3.ClampMagnitude(delta*25,1),1f/60);
                if(delta.magnitude>.19f || !FerryHeight(levels,i,(float)j/count)){
                    Debug.LogError($"Blocked paced leg {i}/{j} pos {pos} goal {goal} offset {delta}");
                    return false;
                }
            }
            last=next;
            total+=count;
        }
        string kind=canvas?"CANVAS":quay?"QUAY":levels==studioLevels?"STUDIO":tea?"TEA":"FERRY";
        Debug.Log($"ICE_{kind}_TIMELINE {path.Length} {total} {transform.position}");
        return true;
    }

    bool FerryHeight(float[] levels,int s,float t){
        if(levels==studioLevels){
            if(!StudioProgress(s,t))return false;
            if(s==levels.Length-2 && t==1 && studioChanges!=4)return false;
        }
        float expected=Mathf.Lerp(levels[s],levels[s+1],t);
        // Waypoints bracket the slope and the level landings. Check the
        // intermediate height and tighten at the surveyed endpoints.
        return Mathf.Abs(transform.position.y-1.62f-expected)<(t==1?.145f:.56f);
    }

    // Two independent controllers pass in opposite directions. The normal
    // player remains at the stop. No test rig is created outside review.
    static bool PassPair(string label,Vector3 start,Vector3 end,float spacing){
        Vector3 d=end-start;
        Vector3 shift=Vector3.Cross(Vector3.up,d).normalized*(spacing*.5f);
        var p=new GameObject("Clearance A");
        var q=new GameObject("Clearance B");
        p.transform.position=start+shift+Vector3.up*1.642f;
        q.transform.position=end-shift+Vector3.up*1.642f;
        var a=Rider(p);
        var b=Rider(q);
        Physics.SyncTransforms();
        try{
            int frames=Mathf.CeilToInt(d.magnitude/.035f);
            for(int i=1;i<=frames;i++){
                float t=(float)i/frames;
                bool Advance(CharacterController rider,Vector3 target){
                    var delta=target-rider.transform.position;
                    delta.y=0;
                    rider.Move(Vector3.ClampMagnitude(delta,.04f)-Vector3.up*.05f);
                    var error=rider.transform.position-target;
                    return Mathf.Abs(error.y-1.62f)<.106f && error.x*error.x+error.z*error.z<.0036f;
                }
                if(!Advance(a,Vector3.Lerp(start,end,t)+shift) ||
                   !Advance(b,Vector3.Lerp(end,start,t)-shift) ||
                   (p.transform.position-q.transform.position).sqrMagnitude<.36f){
                    Debug.LogError($"Blocked pair {label} {i} {p.transform.position} {q.transform.position}");
                    return false;
                }
            }
            Debug.Log($"ICE_PAIR {label} {frames}");
            return true;
        }finally{
            a.enabled=b.enabled=false;
            Destroy(p);Destroy(q);
        }
    }

    // Free volume above a 13 cm wheel hub, including the 90-degree
    // pivot turns. Follow the ground under all four wheel positions.
    static bool Handcart(bool west){
        // Same four wheel checks and 0.78 x 1.26 m envelope on both levels.
        var route=west?new[]{
            new Vector3(16.47f,0,32.92f),new Vector3(16.47f,0,34.96f),
            new Vector3(18.285f,0,34.96f),new Vector3(18.285f,0,39.52f),
            new Vector3(21.292f,0,39.52f)
        }:new[]{
            new Vector3(16.46f,0,11.08f),new Vector3(18.6f,0,11.08f),
            new Vector3(38.6f,-1.68f,11.08f),new Vector3(40.6f,-1.68f,11.08f),
            new Vector3(40.6f,-1.68f,13.32f),new Vector3(40.6f,-3.36f,33.32f),
            new Vector3(40.6f,-3.36f,35.11f),new Vector3(32.77f,-3.36f,35.11f),
            new Vector3(32.77f,-3.36f,47.46f),new Vector3(27.82f,-3.36f,47.46f)
        };
        int total=0;
        Quaternion heading=Quaternion.LookRotation(west?Vector3.forward:Vector3.right);
        for(int i=1;i<route.Length;i++){
            var delta=route[i]-route[i-1];
            delta.y=0;
            var facing=Quaternion.LookRotation(delta);
            int rotation=Mathf.CeilToInt(Quaternion.Angle(heading,facing)/5);
            int travel=Mathf.CeilToInt(delta.magnitude/.10f);
            for(int j=-rotation;j<=travel;j++){
                var p=Vector3.Lerp(route[i-1],route[i],Mathf.Max(0,j)/(float)travel);
                var q=j>=0?facing:Quaternion.Slerp(heading,facing,1+j/(float)rotation);
                if(Physics.CheckBox(p+Vector3.up*.665f,new Vector3(.39f,.535f,.63f),q)){
                    Debug.LogError($"Blocked cart {i} at {p}");
                    return false;
                }
                for(int wheel=0;wheel<4;wheel++){
                    Vector3 axle=p+q*new Vector3((wheel%2-.5f)*.66f,.13f,(wheel/2-.5f)*1.03f);
                    if(!Physics.Raycast(axle,Vector3.down,out var hit,.202f) || hit.distance<.06f){
                        Debug.LogError($"Missing cart support {i} at {axle}");
                        return false;
                    }
                }
                total++;
            }
            heading=facing;
        }
        Debug.Log((west?"ICE_CART west ":"ICE_CART ")+total);
        return true;
    }

    static readonly Vector3[] Directions={Vector3.right,Vector3.left,Vector3.forward,Vector3.back};

    bool CanStand(ref Vector3 next,out bool unsupported){
        unsupported=false;
        var up=Vector3.up;
        float radius=body.radius-body.skinWidth;
        if(Physics.CheckCapsule(next+up*(radius+.17f),next+up*(body.height-radius),radius,
                                ~0,QueryTriggerInteraction.Ignore))return false;
        if(!Physics.Raycast(next+up*.28f,Vector3.down,out var hit,.56f,~0,QueryTriggerInteraction.Ignore)){
            unsupported=true;
            return false;
        }
        if(hit.point.y-next.y>body.stepOffset+.006f)return false;
        next.y=hit.point.y;
        return true;
    }

    // Track the layer as well as the plan cell. Several public places share
    // exactly the same x,z between the gallery and the waiting room.
    bool FerrySupport(){
        bool enabled=body.enabled;
        body.enabled=false;
        try{
            Physics.SyncTransforms();
            const float tile=.2f;
            var seen=new HashSet<Vector3Int>();
            var queue=new Queue<Vector3>();
            queue.Enqueue(new Vector3(16.4f,0,8.4f));
            int mask=0;
            while(queue.Count>0){
                var here=queue.Dequeue();
                foreach(var direction in Directions){
                    Vector3 next=here+direction*tile;
                    if(next.z<8.15f)continue; // seam with the tested J3 arcade
                    if(!CanStand(ref next,out bool unsupported)){
                        if(!unsupported)continue;
                        Debug.LogError($"Ferry unsupported {next} from {here}");
                        return false;
                    }
                    if(next.z>55.9f || next.x>43.1f || next.x<15.2f || next.y< -3.47f || next.y>.14f){
                        Debug.LogError($"Ferry boundary {next} from {here}");
                        return false;
                    }
                    var key=new Vector3Int(Mathf.RoundToInt(next.x/tile),Mathf.RoundToInt(next.y/.62f),
                                           Mathf.RoundToInt(next.z/tile));
                    if(!seen.Add(key))continue;
                    if(next.x>20 && next.x<21.4f && next.z>45 && next.z<46.8f)
                        mask|=next.y< -3?1:2;
                    if(next.z>53)mask|=4;
                    if(next.x>40 && next.z>20 && next.z<24)mask|=8;
                    if(next.x>24 && next.x<25 && next.z>27 && next.z<28.5f && next.y< -1)mask|=16;
                    if(next.x>24 && next.x<25 && next.z>33 && next.z<34 && next.y>-.1f)mask|=32;
                    queue.Enqueue(next);
                }
            }
            Debug.Log($"ICE_FERRY_SUPPORT {seen.Count} {mask}");
            return mask==63;
        }finally{
            body.enabled=enabled;
            Physics.SyncTransforms();
        }
    }

    bool SquareWalk(Camera cam,RenderTexture rt,ref int pictures){
        // Start at the foot of the old clock. Climb the new flight and
        // turn onto the original arc, all the way to the west verandah.
        var level=transform.position;
        int count=0;
        bool Visit(Vector3 floor){
            for(int step=0;step<140;step++){
                var delta=floor-transform.position;
                delta.y=0;
                if(delta.magnitude<.03f){
                    if(Mathf.Abs(transform.position.y-floor.y-1.62f)<.138f){
                        count++;
                        return true;
                    }
                    break;
                }
                Walk(Vector3.ClampMagnitude(delta*24,1),1f/60);
            }
            Debug.LogError($"Blocked square at {transform.position} toward {floor}");
            return false;
        }
        var route=new List<Vector3>{new Vector3(24.6f,-3.36f,23.64f)};
        for(int step=0;step<=12;step++)
            route.Add(new Vector3(24.6f,-3.36f+.14f*step,24.091f+.24f*step));
        var arc=FerryPath();
        int junction=arc.FindIndex(p=>p.frame=="landing");
        if(junction<0)return false;
        for(int j=junction;j<=junction+25;j++)route.Add(arc[j].floor);
        route.Add(new Vector3(17.64f,0,37.94f));
        route.Add(new Vector3(16.36f,0,39.52f));
        foreach(var point in route)if(!Visit(point))return false;
        transform.rotation=Quaternion.Euler(-13,90,0);
        pavement.Preview(false);
        if(!CheckPierView(cam,rt,"verandah") || !Capture(cam,rt,"ferry-verandah"))return false;
        pictures++;
        route.Reverse();
        foreach(var point in route)if(!Visit(point))return false;
        if(!Visit(level-Vector3.up*1.62f))return false;
        Debug.Log($"ICE_SQUARE_PATH {count}");
        return true;
    }

    // Run the two renders in one frame with the same projection and
    // exposure. Moving water and clocks may advance between frames.
    bool CheckPierView(Camera cam,RenderTexture rt,string name){
        var here=cam.transform.position;
        int triangles=district.SelectPier(here);
        if(triangles==0 && name!="verandah")return true;
        var pixels=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        // Comparing two unmodified frames with the normal SSAO pipeline
        // also produces differences. Use the project's noise-free forward+
        // renderer to isolate the entire pier, retaining its own shadows
        // and materials. Restore the street for the actual review images.
        var data=cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        bool post=data.renderPostProcessing;
        int mask=cam.cullingMask;
        try{
            district.PierReviewLayer(true);
            cam.cullingMask=1<<31;
            data.SetRenderer(1);
            data.renderPostProcessing=false;
            byte[] Draw(){
                cam.Render();
                ReadDisplay(rt,pixels);
                return pixels.GetRawTextureData();
            }
            var sample=Draw();
            district.SelectPier(here,true);
            var reference=Draw();
            var control=Draw();
            // Check that the comparison would catch real missing geometry.
            cam.cullingMask=0;
            var empty=Draw();
            int peak=0,different=0,drift=0,signal=0;
            for(int i=0;i<reference.Length;i++){
                int d=Mathf.Abs(sample[i]-reference[i]);
                if(d>peak)peak=d;
                if(d>1)different++;
                if(Mathf.Abs(control[i]-reference[i])>1)drift++;
                if(Mathf.Abs(empty[i]-reference[i])>16)signal++;
            }
            Debug.Log($"ICE_PIER_COMPARE {name} {triangles} {peak} {different} {drift} {signal}");
            return different==0 && drift==0 && signal>1000;
        }finally{
            district.PierReviewLayer(false);
            cam.cullingMask=mask;
            data.SetRenderer(0);
            data.renderPostProcessing=post;
            district.SelectPier(here);
            Destroy(pixels);
        }
    }

    // The lower street widens towards the river. Follow the four
    // setbacks in both directions, staying on the player's collision floor.
    // The counter, bench and roller shutter are three separate heights
    // on the incline. Approach on foot and return to the original route.
    bool VisitFreight(Camera cam,RenderTexture rt,ref int pics){
        Vector3 a=transform.position;
        Vector3 Floor(float x,float z)=>new Vector3(x,-.084f*Mathf.Min(20,x-18.6f),z);
        bool Reach(float x,float z){
            Vector3 p=Floor(x,z);
            for(int j=0;j<155;j++){
                var delta=p-transform.position;
                if(Mathf.Abs(delta.y+1.62f)>.62f)return false;
                delta.y=0;
                if(delta.magnitude<.033f)
                    return Mathf.Abs(transform.position.y-p.y-1.62f)<.11f;
                Walk(Vector3.ClampMagnitude(delta*24,1),1f/60);
            }
            return false;
        }
        for(int i=0;i<3;i++){
            float x=30.358f+3.296f*i;
            if(!Reach(x,10.04f))return false;
            transform.rotation=Quaternion.Euler(i==1?3:i==0?-9:3,0,0);
            pavement.Preview(false);
            var frame=i==0?"clerk":i==1?"packing":"delivery";
            if(!Capture(cam,rt,"ferry-"+frame))return false;
            pics++;
            if(!Reach(x,12.41f) || !Reach(x,10.04f))return false;
        }
        if(!Reach(39.26f,10.267f))return false;
        transform.rotation=Quaternion.Euler(-16,-56,0);
        pavement.Preview(false);
        if(!Capture(cam,rt,"ferry-depot"))return false;
        pics++;
        if(!Reach(36.95f,11.08f) || !Reach(33.654f,11.08f) ||
           !Reach(30.358f,11.08f) || !Reach(a.x,a.z))return false;
        return PassPair("freight",Floor(28.74f,11.08f),Floor(38.54f,11.08f),1.24f);
    }

    static Crossing[] RiversideStops(){
        return new[]{
            new Crossing(32.77f,38.57f,-3.36f,"bend",37,-16),
            new Crossing(35.08f,38.57f,-3.36f),new Crossing(35.08f,41.81f,-3.36f),
            new Crossing(36.22f,41.81f,-3.36f),new Crossing(36.22f,45.02f,-3.36f),
            new Crossing(37.34f,45.02f,-3.36f),new Crossing(37.34f,48.95f,-3.36f),
            new Crossing(38.44f,48.95f,-3.36f),new Crossing(38.44f,52.98f,-3.36f),
            new Crossing(35.17f,54.08f,-3.36f,"returns",153,-17),
            new Crossing(32.77f,47.46f,-3.36f,"homes",92,-20)
        };
    }

    // Exercise the optional loading lane and the four household thresholds
    // without changing the reference 102-leg ferry run. No camera teleports.
    static List<Crossing> QuayTrip(){
        var path=FerryPath().GetRange(0,6);
        path.Add(new Crossing(18.6f,11.08f,0));
        path.Add(new Crossing(28.6f,11.08f,-.84f,"market",90,5));
        int freight=path.Count-1;
        for(int i=0;i<3;i++){
            float x=30.358f+3.296f*i;
            float h=-.084f*(x-18.6f);
            path.Add(new Crossing(x,10.04f,h,"look",0,i==1?3:i==0?-9:3));
            path.Add(new Crossing(x,12.41f,h,"near",0,i==0?10:17));
            path.Add(new Crossing(x,10.04f,h,"step back",i==2?90:47,-4));
        }
        path.Add(new Crossing(38.6f,10.267f,-1.68f));
        path.Add(new Crossing(39.26f,10.267f,-1.68f,"depot",-56,-16));
        int ramp=path.Count-1;
        path.Add(new Crossing(40.6f,11.08f,-1.68f));
        path.Add(new Crossing(40.6f,13.32f,-1.68f));
        path.Add(new Crossing(40.6f,33.32f,-3.36f));
        path.Add(new Crossing(40.6f,35.11f,-3.36f));
        path.Add(new Crossing(32.77f,35.11f,-3.36f));
        int homes=path.Count-1;
        var shore=RiversideStops();
        path.AddRange(shore);
        for(int j=shore.Length-2;j>=0;j--)path.Add(shore[j]);
        path.Add(new Crossing(32.77f,47.46f,-3.36f,"wharf",263,-9));
        Debug.Log($"ICE_QUAY_RANGE {freight} {ramp} {homes} {path.Count-1}");
        return path;
    }

    bool WalkQuayHomes(Camera cam,RenderTexture rt,ref int pics){
        var start=transform.position;
        var path=RiversideStops();
        bool Visit(Vector3 target){
            var from=transform.position;
            target.y=start.y;
            int spans=Mathf.Max(1,Mathf.CeilToInt(Vector3.Distance(from,target)/2.85f));
            for(int i=1;i<=spans;i++){
                var p=Vector3.Lerp(from,target,(float)i/spans);
                if(ApproachLevel(p) && Mathf.Abs(transform.position.y-start.y)<.09f)continue;
                Debug.LogError($"Blocked east quay at {transform.position} toward {p}");
                return false;
            }
            return true;
        }
        foreach(var stop in path){
            if(!Visit(stop.floor))return false;
            if(stop.frame==null)continue;
            transform.rotation=Quaternion.Euler(stop.tilt,stop.heading,0);
            pavement.Preview(false);
            if(!Capture(cam,rt,"ferry-"+stop.frame))return false;
            pics++;
        }
        for(int i=path.Length-2;i>=0;i--)if(!Visit(path[i].floor))return false;
        if(!Visit(start))return false;
        Debug.Log($"ICE_QUAY_WALK {path.Length} 2");
        return PassPair("quay",new Vector3(35.02f,-3.36f,38.52f),
                        new Vector3(35.02f,-3.36f,52.66f),.76f);
    }

    bool WalkCounters(Camera cam,RenderTexture rt,ref int pics){
        var start=transform.position;
        var corner=new Vector3(start.x,start.y,43.702f);
        if(!ApproachLevel(corner))return false;
        var names=new[]{"breakfast","fruit","watch"};
        for(int j=0;j<3;j++){
            var goal=new Vector3(j==2?32.239f:33.409f,start.y,43.702f-3.876f*j);
            if(!ApproachLevel(goal))return false;
            transform.rotation=Quaternion.Euler(6,-90,0);
            pavement.Preview(false);
            if(!Capture(cam,rt,"ferry-"+names[j]))return false;
            pics++;
        }
        if(!ApproachLevel(new Vector3(start.x,start.y,35.95f)) ||
           !ApproachLevel(new Vector3(start.x,start.y,39.826f)) ||
           !ApproachLevel(corner) || !ApproachLevel(start))return false;
        // Walk behind the two food counters instead of inferring staff
        // clearance from the pavement. Keep the same player capsule.
        var staff=new[]{
            new Vector3(30.434f,start.y,46.241f),
            new Vector3(30.434f,start.y,43.694f),
            new Vector3(30.434f,start.y,39.818f),
            new Vector3(30.434f,start.y,37.514f)
        };
        foreach(var p in staff)if(!ApproachLevel(p))return false;
        transform.rotation=Quaternion.Euler(5,11,0);
        pavement.Preview(false);
        if(!Capture(cam,rt,"ferry-service"))return false;
        pics++;
        for(int i=staff.Length-2;i>=0;i--)if(!ApproachLevel(staff[i]))return false;
        if(!ApproachLevel(start))return false;
        Debug.Log("ICE_STALL_WALK 3 8");
        return true;
    }

    // The two reviews share the public route, including the look back
    // over the low street. Do not extend the existing ferry timing lap.
    static Crossing[] CanvasWay(){
        return new[]{
            new Crossing(22.236f,14.78f,0,"loft",76,-14),
            new Crossing(26.36f,14.78f,0),
            new Crossing(27.8f,14.78f,0,"door",90,-2),
            new Crossing(27.8f,16.479f,0,"eyelet",101,19),
            new Crossing(27.86f,17.952f,0,"balcony",-16,1)
        };
    }

    static List<Crossing> CanvasTrip(){
        var path=FerryPath();
        int i=path.FindIndex(c=>c.frame=="terrace");
        path.RemoveRange(i+1,path.Count-i-1);
        path.AddRange(CanvasWay());
        for(int j=path.Count-2;j>=0;j--){
            var p=path[j].floor;
            path.Add(new Crossing(p.x,p.z,p.y));
        }
        return path;
    }

    bool VisitCanvasShop(Camera cam,RenderTexture rt,ref int pics){
        var start=transform.position;
        var facing=transform.rotation;
        var path=CanvasWay();
        foreach(var node in path){
            if(!ApproachLevel(node.floor+Vector3.up*start.y) || Mathf.Abs(transform.position.y-start.y)>.09f)return false;
            if(node.frame==null || node.frame=="door")continue;
            transform.rotation=Quaternion.Euler(node.tilt,node.heading,0);
            pavement.Preview(false);
            if(!CheckPierView(cam,rt,node.frame) || !Capture(cam,rt,"ferry-"+node.frame))return false;
            pics++;
            if(node.frame=="loft"){
                if(!StreetPlate(cam,rt,node.frame,node.heading,node.tilt,true))return false;
                pics++;
            }
        }
        for(int i=path.Length-2;i>=0;i--)if(!ApproachLevel(path[i].floor+Vector3.up*start.y))return false;
        if(!ApproachLevel(start))return false;
        transform.rotation=facing;
        Debug.Log("ICE_CANVAS_WALK 5 5");
        return true;
    }

    bool ReviewStreetGlass(Camera cam,RenderTexture rt){
        // Follow timed positions and turns across the street. Record the
        // two sides of the facade and the moment the last pane exits.
        var levels=PlanWalk(FerryPath().GetRange(0,5),out var path,out var frames);
        int frame=0,elapsed=0,pics=0;
        var from=new Vector2(ExitX,LandingZ);
        float heading=StartYaw,tilt=StartTilt;
        SetLook(0);
        for(int s=0;s<path.Length;s++){
            elapsed+=frames[s];
            int count=(elapsed*5+1)/2-frame;
            var point=path[s];
            var to=new Vector2(point.x,point.y);
            for(int k=1;k<=count;k++,frame++){
                float t=k/(float)count;
                var goal=Vector2.Lerp(from,to,t);
                var pos=transform.position;
                var delta=new Vector3(goal.x-pos.x,0,goal.y-pos.z);
                Walk(Vector3.ClampMagnitude(delta*25,1),1f/60);
                if(delta.magnitude>.19f || !FerryHeight(levels,s,t))return false;
                transform.rotation=Quaternion.Euler(Mathf.SmoothStep(tilt,point.w,t),Mathf.SmoothStep(heading,point.z,t),0);
                if((frame>=300 && frame<=785 && frame%18==0) || frame==510 || frame==628){
                    pavement.Preview(false);
                    if(!Capture(cam,rt,"street-"+frame))return false;
                    Debug.Log($"ICE_STREET_GLASS {frame} {glass.PassMask} {glass.Pixels}");
                    pics++;
                }
            }
            from=to;
            heading=point.z;
            tilt=point.w;
        }
        Debug.Log($"ICE_STREET_PANES {pics} {frame}");
        return true;
    }

    IEnumerator FerryReview(){
        yield return null;
        var cam=GetComponent<Camera>();
        cam.enabled=false;
        var rt=new RenderTexture(1280,720,24,optics.FrameFormat){antiAliasing=optics.Samples};
        cam.targetTexture=rt;
        Physics.SyncTransforms();
        var path=FerryPath();
        if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-iceStreetGlass")>=0){
            bool ok=ReviewStreetGlass(cam,rt);
            cam.targetTexture=null;
            Destroy(rt);
            Application.Quit(ok?0:82);yield break;
        }
        int steps=0,pics=0;
        for(int trip=0;trip<2;trip++){
            for(int i=0;i<path.Count;i++){
                var node=path[i];
                int limit=0;
                while(true){
                    var pos=transform.position;
                    var delta=node.floor-pos;
                    delta.y=0;
                    if(delta.magnitude<.033f)break;
                    if(++limit>750 || pos.y< -1.98f || pos.y>1.92f){
                        Debug.LogError($"Blocked ferry {trip} index {i} at {pos} toward {node.floor}");
                        Application.Quit(49);yield break;
                    }
                    Walk(Vector3.ClampMagnitude(delta*24,1),1f/60);
                    steps++;
                }
                if(Mathf.Abs(transform.position.y-node.floor.y-1.62f)>.145f){
                    Debug.LogError($"Ferry level mismatch {trip} index {i} at {transform.position} toward {node.floor}");
                    Application.Quit(50);yield break;
                }
                if(node.frame=="gallery" || node.frame=="chairs"){
                    Vector3 other=node.frame=="gallery"?new Vector3(25.71f,-1.74f,45.9f):new Vector3(21.8f,1.62f,39.52f);
                    // A line to the observer's feet may be obscured by the
                    // slab even though their face is visible.
                    bool visible=!Physics.Linecast(transform.position,other);
                    Debug.Log($"ICE_FERRY_SIGHT {trip} {node.frame} {visible}");
                    if(!visible){Application.Quit(51);yield break;}
                }
                if(trip==0 && i<4){
                    transform.rotation=Quaternion.LookRotation(new Vector3(24.6f,3.17f,28.72f)-transform.position);
                    SetLook(0);
                    pavement.Preview(false);
                    if(!CheckPierView(cam,rt,"approach"+i)){Application.Quit(71);yield break;}
                }
                if(node.frame==null || trip!=0)continue;
                transform.rotation=Quaternion.Euler(node.tilt,node.heading,0);
                SetLook(0);
                pavement.Preview(false);
                if(!CheckPierView(cam,rt,node.frame) || !Capture(cam,rt,"ferry-"+node.frame)){Application.Quit(52);yield break;}
                if(node.frame=="terrace"){
                    var previous=transform.rotation;
                    transform.rotation=Quaternion.Euler(22,-69,0);
                    if(!Capture(cam,rt,"ferry-soil")){Application.Quit(52);yield break;}
                    transform.rotation=previous;
                    pics++;
                }
                if(node.frame=="terrace" && !VisitCanvasShop(cam,rt,ref pics)){
                    Debug.LogError($"Blocked workshop at {transform.position}");
                    Application.Quit(80);yield break;
                }
                if(node.frame=="market" && !VisitFreight(cam,rt,ref pics)){
                    Debug.LogError($"Blocked freight inspection at {transform.position}");
                    Application.Quit(79);yield break;
                }
                if(node.frame=="terrace" || node.frame=="crown" || node.frame=="fork"){
                    if(!StreetPlate(cam,rt,node.frame,node.heading,node.tilt,true)){Application.Quit(77);yield break;}
                    pics++;
                }
                if(node.frame=="wharf" && (!WalkQuayHomes(cam,rt,ref pics) || !WalkCounters(cam,rt,ref pics))){
                    Debug.LogError("Blocked counter pass");Application.Quit(73);yield break;
                }
                if(node.frame=="clock"){
                    var p=transform.position;
                    if(!ApproachLevel(new Vector3(27.412f,p.y,21.587f))){
                        Debug.LogError("Blocked low lookout");Application.Quit(67);yield break;
                    }
                    transform.rotation=Quaternion.Euler(-22.75f,-4.35f,0);
                    pavement.Preview(false);
                    if(!CheckPierView(cam,rt,"street") || !Capture(cam,rt,"ferry-street")){Application.Quit(68);yield break;}
                    transform.rotation=Quaternion.Euler(19,-115,0);
                    if(!Capture(cam,rt,"ferry-stone")){Application.Quit(68);yield break;}
                    pics++;
                    var lip=transform.position;
                    if(!ApproachLevel(new Vector3(27.277f,p.y,17.142f))){
                        Debug.LogError("Blocked quayside pocket");Application.Quit(69);yield break;
                    }
                    transform.rotation=Quaternion.Euler(-13.4f,-18.56f,0);
                    pavement.Preview(false);
                    if(!CheckPierView(cam,rt,"square") || !Capture(cam,rt,"ferry-square") ||
                       !StreetPlate(cam,rt,"square",-18.56f,-13.4f,true) ||
                       !ApproachLevel(lip) || !ApproachLevel(p)){
                        Application.Quit(70);yield break;
                    }
                    pics+=3;
                    if(!SquareWalk(cam,rt,ref pics)){Application.Quit(72);yield break;}
                }
                pics++;
                yield return null;
            }
            Debug.Log($"ICE_FERRY_PATH {trip} {path.Count} {steps} {transform.position}");
            path.Reverse();
        }
        cam.targetTexture=null;
        Destroy(rt);
        if(!FerrySupport()){Application.Quit(54);yield break;}
        if(!PassPair("upper",new Vector3(17.9f,0,39.52f),new Vector3(21.55f,0,39.52f),.86f) ||
           !PassPair("canopy",new Vector3(18.284f,0,34.86f),new Vector3(18.284f,0,42.32f),.749f) ||
           !PassPair("lower",new Vector3(27.63f,-3.36f,47.46f),new Vector3(31.43f,-3.36f,47.46f),.86f) ||
           !PassPair("flight",new Vector3(27.82f,0,37),new Vector3(27.82f,-1.68f,40.6f),.86f) ||
           !PassPair("square",new Vector3(24.6f,-3.36f,24.091f),new Vector3(24.6f,-1.68f,26.971f),.728f) ||
           !Handcart(false) || !Handcart(true)){Application.Quit(60);yield break;}
        if(!CheckFerryTour() || !CheckFerryTour(canvas:true) || !CheckFerryTour(quay:true)){Application.Quit(53);yield break;}
        Debug.Log($"ICE_FERRY_OK {pics} {steps}");
        Application.Quit();
    }
}
