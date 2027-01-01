using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Front glazing and the two display cases have different physical mirror planes.
// Curved vessels and side lites use the interior reflection probes.
sealed class IceGlass
{
    sealed class Surface
    {
        public Renderer pane;
        public RenderTexture texture,full,far,band;
        public Material material;
        public bool frontage, silvered, cooler, valid, reflectsFan;
        public Quaternion rotor,heading;
        public Vector3 origin;
        public Matrix4x4 projection;
        public bool compensated;
        public int captured;
        public double at;
    }

    readonly Camera eye, mirror;
    readonly IceStreetDetail detail;
    public IceDistrict District {get;set;}
    readonly UniversalAdditionalCameraData mirrorData;
    readonly Material curved;
    readonly Material side;
    readonly List<Material> drinks=new List<Material>();
    readonly Transform fan;
    readonly bool original;

    readonly bool streetBelt;
    readonly bool turnBudget,studySweep,glide,stagger,alwaysRefresh,roofAtDawn;
    public int ShelteredDraws {get;private set;}
    bool turning;
    // Readback cost in the motion comparison must not determine virtual
    // capture age. Live budgets use the real unscaled player clock.
    double Now => glide?Time.frameCount/60.0:Time.unscaledTimeAsDouble;
    int previousFrame=-1;
    Quaternion lastRotation;
    float settle;
    // Only change secondary texture density. Keep the eye, aperture,
    // lighting and current world-space projector intact throughout a turn.
    bool Sweeping(){
        if(!turnBudget)return false;
        if(studySweep)return true;
        if(!eye.enabled && !glide)return false;
        int frame=Time.frameCount;
        if(frame==previousFrame)return settle>0;
        var current=eye.transform.rotation;
        float dt=glide?1/60f:Time.unscaledDeltaTime;
        turning=false;
        if(frame!=previousFrame+1 || previousFrame<0 || dt<=0 || dt>.125f)settle=0;
        else{
            float speed=Quaternion.Angle(lastRotation,current)/dt;
            turning=speed>240;
            if(speed>(settle>0?155f:240f))settle=.085f;
            else settle=Mathf.Max(0,settle-dt);
        }
        previousFrame=frame;
        lastRotation=current;
        return settle>0;
    }
    Color lastSky;
    int lastMask;
    float lastFov,lastAspect;
    public int Draws { get; private set; }
    // Bit 0 wall, 1 shopfront, 2 pastry case, 3 refrigerator.
    public int PassMask {get;private set;}
    public int FanMask {get;private set;}
    public int Pixels {get;private set;}
    public int Savings => detail.Saved;
    readonly List<Surface> surfaces=new List<Surface>();
    readonly Plane[] planes=new Plane[6];

    public IceGlass(Transform shop,Camera source){
        eye=source;
        detail=new IceStreetDetail(shop,source);
        mirror=new GameObject("Glazing capture").AddComponent<Camera>();
        mirror.enabled=false;
        mirror.clearFlags=CameraClearFlags.Skybox;
        mirror.nearClipPlane=.02f;
        mirror.farClipPlane=64;
        mirrorData=IceOptics.Secondary(mirror);
        curved=new Material(Resources.Load<Shader>("IceGlass"));
        curved.SetFloat("_Reflectivity",1);
        side=new Material(curved);
        var args=System.Environment.GetCommandLineArgs();
        original=System.Array.IndexOf(args,"-iceReview")>=0 && System.Array.IndexOf(args,"-iceStockMirror")>=0;
        bool review=System.Array.IndexOf(args,"-iceReview")>=0;
        glide=review && System.Array.IndexOf(args,"-iceGlide")>=0;
        alwaysRefresh=glide && System.Array.IndexOf(args,"-iceEveryProjection")>=0;
        stagger=!(review && System.Array.IndexOf(args,"-iceEven")>=0);
        roofAtDawn=JiangwanStudy.Morning && !(review && System.Array.IndexOf(args,"-iceMirrorSun")>=0);
        studySweep=System.Array.IndexOf(args,"-iceReview")>=0 &&
            System.Array.IndexOf(args,"-iceSweepStudy")>=0;
        turnBudget=JiangwanStudy.Active && !original &&
            !(System.Array.IndexOf(args,"-iceReview")>=0 && System.Array.IndexOf(args,"-iceFullTurn")>=0);
        streetBelt=System.Array.IndexOf(args,"-iceLegacyFront")<0 || System.Array.IndexOf(args,"-iceReview")<0;
        bool raw=System.Array.IndexOf(args,"-iceMirror")>=0 &&
                 System.Array.IndexOf(args,"-iceMirrorRaw")>=0;
        // Only RGB is sampled. Use the same HDR target as the main eye on
        // compatible GPUs, with FP16 as a fallback.
        var format=SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.RGB111110Float)
            ?RenderTextureFormat.RGB111110Float:RenderTextureFormat.ARGBHalf;
        if(System.Array.IndexOf(args,"-iceReview")>=0)Debug.Log("ICE_PLANAR "+format);
        foreach(var part in shop.GetComponentsInChildren<MeshRenderer>()){
            if(part.name=="Fan_Wood")fan=part.transform;
            if(!part.name.EndsWith("_Glass"))continue;
            if(part.name.StartsWith("Table")){
                int kind=part.name.EndsWith("Infusion_Glass")?1:part.name.EndsWith("Cubes_Glass")?2:3;
                var drink=new Material(curved);
                drink.SetFloat("_Drink",kind);
                drink.SetVector("_Center",part.bounds.center);
                drink.renderQueue=2999+kind;
                part.sharedMaterial=drink;
                drinks.Add(drink);
                continue;
            }
            bool front=part.name=="Windows_Glass";
            bool wall=part.name=="LookingGlass_Glass";
            bool cold=part.name=="Cooler_Glass";
            if(!wall && !front && !cold && part.name!="Display_Glass"){
                part.sharedMaterial=part.name.StartsWith("Bakery_")?side:curved;
                continue;
            }
            var m=new Material(curved);
            // The cases and wall mirror have independent apertures. Match
            // their texel aspect to the pane instead of the player's monitor.
            int w=wall?1024:front?768:cold?256:384;
            int h=wall?384:front?432:cold?384:208;
            var target=new RenderTexture(w,h,24,format){
                name=part.name+" reflection",useMipMap=true,autoGenerateMips=false,
                filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp
            };
            m.SetTexture("_PaneReflection",target);
            if(wall){
                m.SetFloat("_Silvered",1);
                if(raw)m.SetFloat("_MirrorRaw",1);
                // Original FBX: timber and glass both end at x=-3.7175.
                // Seat the pane 3 mm inside its rebate. Future exports
                // already have this clearance, so do not offset twice.
                float face=part.bounds.max.x;
                float seat=raw?-3.7175f:-3.7205f;
                if(Mathf.Abs(face-seat)<.004f)
                    part.transform.position+=Vector3.right*(seat-face);
                if(System.Array.IndexOf(args,"-iceMirror")>=0)
                    Debug.Log(System.FormattableString.Invariant($"ICE_MIRROR_FACE {face:F5} {part.bounds.max.x:F5}"));
            }
            if(front)m.SetFloat("_Laminated",1);
            if(cold)m.SetFloat("_Cooler",1);
            // Omit glazing and wet film from secondary views to prevent recursion.
            part.gameObject.layer=4;
            part.sharedMaterial=m;
            // Keep the close-up target for near inspection. Outside the
            // shop the wall mirror occupies only a fraction of that area.
            RenderTexture far=null;
            if(wall || front){
                // From the counter the window is a narrow strip across the
                // room. Fit the projector to the glass, not the whole eye.
                far=new RenderTexture(front?576:w/2,front?160:h/2,24,format){
                    name=front?"Window from counter":"Wall mirror distance",useMipMap=true,autoGenerateMips=false,
                    filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp
                };
                far.Create();
                target.Create();
            }
            RenderTexture band=null;
            if(front && !original && System.Array.IndexOf(args,"-iceFerry")>=0){
                // Inside the dining room, fit just the window belt. This
                // texture covers both sides of the open doorway on a turn.
                band=new RenderTexture(896,240,24,format){
                    name="Dining window belt",useMipMap=true,autoGenerateMips=false,
                    filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp
                };
                band.Create();
            }
            surfaces.Add(new Surface{pane=part,texture=target,full=target,far=far,band=band,
                material=m,frontage=front,silvered=wall,cooler=cold});
        }
        if(surfaces.Count!=4)Debug.LogError("Incomplete glazing planes "+surfaces.Count);
        if(drinks.Count!=9)Debug.LogError("Incomplete iced tea layers "+drinks.Count);
    }

    // Forward+ manages its own reflection atlas. Bind these two FP16 cubes
    // explicitly, including for the sides of the service case.
    public void SetRooms(Texture dining,Texture service){
        curved.SetTexture("_Room",dining);
        side.SetTexture("_Room",service);
        foreach(var d in drinks)d.SetTexture("_Room",dining);
        foreach(var s in surfaces)s.material.SetTexture("_Room",s.frontage||s.silvered?dining:service);
    }

    // Only the blades move in this study. Rain lives on an excluded layer.
    // Bound the entire rotating disc, not the blades at their current angle.
    // If the disc could be seen through the pane, track every change in angle.
    static bool CanReflectFan(Vector3 virtualEye,Bounds pane,Vector3 axis,bool frontage){
        var hub=new Vector3(0,3.135f,3.25f);
        float near=Vector3.Dot(pane.center-virtualEye,axis);
        float far=Vector3.Dot(hub-pane.center,axis)*Mathf.Sign(near);
        if(far<-.98f)return false;
        float t=Mathf.Abs(near)/(Mathf.Abs(near)+Mathf.Max(0,far-.98f));
        // All possible intersections lie between these two positions in Y.
        float lo=Mathf.Abs(near)/(Mathf.Abs(near)+far+.98f);
        float a=Mathf.Lerp(virtualEye.y,hub.y-.035f,lo);
        float b=Mathf.Lerp(virtualEye.y,hub.y+.035f,t);
        if(Mathf.Max(a,b)<pane.min.y-.06f || Mathf.Min(a,b)>pane.max.y+.06f)return false;
        float start=axis.x==0?virtualEye.x:virtualEye.z;
        float end=axis.x==0?hub.x:hub.z;
        float u=Mathf.Lerp(start,end,lo),v=Mathf.Lerp(start,end,t);
        float low=axis.x==0?pane.min.x:pane.min.z;
        float high=axis.x==0?pane.max.x:pane.max.z;
        if(frontage && near>.12f){
            // Both windows share one renderer. If the fan disc fits between
            // the two rays to the jambs, even during the allowed .108 m eye
            // motion, a moving fan only projects into the open doorway.
            const float gap=.91f;
            float depth=near-.11f;
            float offset=Mathf.Abs(start)+.11f;
            float margin=gap*(depth+far)-offset*far;
            float reach=Mathf.Sqrt(depth*depth+(gap+offset)*(gap+offset));
            if(margin>.98f*reach)return false;
        }
        float radius=t*.98f+.06f;
        return Mathf.Max(u,v)+radius>=low && Mathf.Min(u,v)-radius<=high;
    }

    // A blade can be reflected by a wall mirror and still be completely
    // outside the part being looked at. Recheck as the player turns, keeping
    // the pose stored at capture until the disc comes back into frame.
    bool FanChanged(Surface s,Bounds pane,Vector3 axis){
        if(!s.reflectsFan || !fan || s.rotor.Equals(fan.rotation))return false;
        var center=new Vector3(0,3.135f,3.25f);
        center-=2*Vector3.Dot(center-pane.center,axis)*axis;
        return GeometryUtility.TestPlanesAABB(planes,new Bounds(center,new Vector3(2.12f,.18f,2.12f)));
    }

    // Off-axis pinhole projection from the virtual eye through a vertical
    // rectangle. Its near plane clips the back of the cabinet. A turn in
    // place can expose a different portion of this image without a redraw.
    void FramePane(Bounds bounds,Vector3 position,Vector3 normal,float distance){
        mirror.transform.SetPositionAndRotation(position,Quaternion.LookRotation(normal,Vector3.up));
        var center=mirror.worldToCameraMatrix.MultiplyPoint(bounds.center);
        float near=distance+.012f;
        float scale=near/distance;
        float w=(normal.x==0?bounds.extents.x:bounds.extents.z)+.016f;
        float h=bounds.extents.y+.016f;
        mirror.projectionMatrix=Matrix4x4.Frustum(
            (center.x-w)*scale,(center.x+w)*scale,
            (center.y-h)*scale,(center.y+h)*scale,near,mirror.farClipPlane);
    }
    // For an eye below the sill of the wall mirror, every reflected
    // ray rises. If it also points away from the entrance, the only
    // receivers are sheltered by the side walls and projecting slab.
    // Check the bottom and near end including the 16 mm capture margin.
    bool UnderRoof(Bounds bounds,Vector3 position,Light sun){
        if(original || !sun || (sun.shadowStrength<1 && (!roofAtDawn || sun.shadowStrength<.9f)) ||
           position.y>bounds.min.y-.02f || position.z>bounds.min.z-.02f)return false;
        var direction=sun.transform.forward;
        // At 29 degrees the full mirror still sees only sheltered
        // receivers if the projected ray meets the slab before its edge.
        return direction.y<-.48f && direction.z>0 &&
               (bounds.min.z+2.0f)*(-direction.y)>(3.91f-bounds.min.y)*direction.z;
    }

    public void Render(bool reflectWindow=true,bool fullWindow=false){
        // Choose once for the eye and all its projections.
        detail.Select();
        PassMask=FanMask=Pixels=0;
        var viewpoint=eye.transform.position;
        bool sweep=Sweeping() && !fullWindow;
        // In the lanes and upstairs an opaque wall or slab separates
        // the eye from the ground-floor shop glazing.
        if(District!=null && District.Select(viewpoint)){
            foreach(var pane in surfaces)pane.valid=false;
            return;
        }
        // Each reflection stores its own projector and reference pose. Compare
        // with the last render, not the previous frame, so slow motion accumulates.
        bool changed=!lastSky.Equals(eye.backgroundColor) || lastMask!=eye.cullingMask ||
            lastFov!=eye.fieldOfView || lastAspect!=eye.aspect;
        lastSky=eye.backgroundColor;
        lastMask=eye.cullingMask;
        lastFov=eye.fieldOfView;
        lastAspect=eye.aspect;
        GeometryUtility.CalculateFrustumPlanes(eye,planes);
        mirror.cullingMask=eye.cullingMask & ~(1<<4);
        mirror.backgroundColor=eye.backgroundColor;
        mirror.fieldOfView=eye.fieldOfView+7;
        mirror.aspect=eye.aspect;
        foreach(var s in surfaces){
            var bounds=s.pane.bounds;
            var position=eye.transform.position;
            var axis=s.silvered?Vector3.right:Vector3.forward;
            float distance=Vector3.Dot(position-bounds.center,axis);
            float weight=Mathf.Clamp01((Mathf.Abs(distance)-.04f)/.12f);
            // The dining mirror is high up, behind the front glazing. From
            // the street its contribution is mostly at a grazing angle.
            // Cross-fade to the existing dining probe before the kerb.
            if(s.silvered && !original)
                weight*=Mathf.SmoothStep(0,1,Mathf.InverseLerp(-3.6f,-.9f,position.z));
            if(!s.frontage && !s.silvered){
                float range=Mathf.Sqrt(bounds.SqrDistance(position));
                weight*=Mathf.SmoothStep(0,1,Mathf.InverseLerp(3.8f,2.35f,range));
                // The back and sides of the fridge are opaque. At grazing
                // angles ease both cases into the existing service probe.
                if(s.cooler && distance>=0)weight=0;
                weight*=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.07f,.29f,
                    Mathf.Abs(distance)/Mathf.Max(.1f,range)));
            }
            if(District!=null && !original && (s.frontage || s.silvered))
                weight*=District.TeaReflection(position,s.silvered);
            bool reflect=reflectWindow || !s.frontage;
            if(s.frontage){
                // Do not count a view through the open doorway as a pane hit.
                var lite=bounds;
                float w=bounds.extents.x-.91f;
                lite.size=new Vector3(w,bounds.size.y,bounds.size.z);
                lite.center=bounds.center+Vector3.left*(.91f+.5f*w);
                if(!GeometryUtility.TestPlanesAABB(planes,lite)){
                    lite.center=bounds.center+Vector3.right*(.91f+.5f*w);
                    if(!GeometryUtility.TestPlanesAABB(planes,lite))weight=0;
                }
            }
            if(!reflect || !GeometryUtility.TestPlanesAABB(planes,bounds))weight=0;
            s.material.SetFloat("_Reflectivity",reflect?1:0);
            s.material.SetFloat("_PlanarWeight",weight);
            if(changed || weight<=0 || alwaysRefresh)s.valid=false;
            if(weight<=0)continue;
            if(s.frontage || s.silvered){
                bool distant,band=false;
                if(s.frontage){
                    // Bound the density at the pane for either viewing side.
                    float ppu=.5f*s.full.height/Mathf.Tan(.5f*mirror.fieldOfView*Mathf.Deg2Rad);
                    float minimum=ppu*Mathf.Max((bounds.size.x+.032f)/s.far.width,(bounds.size.y+.032f)/s.far.height);
                    distant=!fullWindow && distance>Mathf.Max(4.85f,minimum)*(s.texture==s.far?1:1.12f);
                    if(!distant && !fullWindow && s.band){
                        float fit=ppu*Mathf.Max((bounds.size.x+.032f)/s.band.width,(bounds.size.y+.032f)/s.band.height);
                        // Outside the shop, clip the capture to the windows instead
                        // of drawing a full view of the opposite street. Leave
                        // close approaches and the doorway on the full target.
                        float depth=streetBelt?Mathf.Abs(distance):distance;
                        band=depth>fit*(s.texture==s.full?1.07f:1);
                        if(sweep){
                            // Fit the complete physical window. The projector
                            // stays valid through a yaw reversal. At a very
                            // close approach retain the full viewport instead.
                            float range=Mathf.Abs(distance);
                            distant=range>minimum*(s.texture==s.far?.54f:.60f);
                            band=range>fit*(s.texture==s.full?.49f:.44f);
                        }
                    }
                }else{
                    // Vertical focal length times width bounds the projected
                    // detail. Use the nearest point and a hysteresis band.
                    float focal=.5f*eye.pixelHeight/Mathf.Tan(.5f*eye.fieldOfView*Mathf.Deg2Rad);
                    float extent=focal*bounds.size.z;
                    float limit=s.texture==s.far?s.far.width:s.far.width*.88f;
                    distant=bounds.SqrDistance(position)*limit*limit>extent*extent;
                }
                // Both wall projectors and the belt see the entire physical
                // pane. A viewport-relative window still follows every turn.
                var next=distant || (sweep && s.silvered && bounds.SqrDistance(position)>4)?s.far:
                    band?s.band:s.full;
                if(next!=s.texture){
                    s.texture=next;
                    s.material.SetTexture("_PaneReflection",next);
                    s.valid=false;
                }
            }
            // Project the saved texture in world space. Rotation does not
            // change the virtual eye. Leave a margin around the visible frame.
            bool followsEye=s.frontage && s.texture==s.full;
            float tolerance=s.silvered?.014f:Mathf.Min(.108f,Mathf.Abs(distance)*(s.frontage?.035f:.059f));
            int bit=s.silvered?1:s.frontage?2:s.cooler?8:4;
            // During steady walking reuse at most one intervening frame.
            // The wall and counter window use fixed off-axis projectors.
            // A turn alone cannot expose uncaptured glass. Do not delay
            // close-ups, large steps, time changes or a newly visible pane.
            bool distantProjector=s.texture==s.far || s.texture==s.band || (s.silvered && bounds.SqrDistance(position)>9);

            if(sweep && !followsEye && s.valid && s.texture.IsCreated()){
                // Bias competing projections onto different frames only
                // while the view is actually spinning. A new pane, movement
                // outside the budget or the first stationary pose wins.
                int age=Time.frameCount-s.captured;
                bool busy=PassMask!=0;
                bool fast=turning && stagger && (s.frontage || (s.silvered && Mathf.Abs(distance)>2.1f));
                float travel=s.frontage?.09f:.055f;
                int hold=s.frontage?2:1;
                if(fast && (busy || s.silvered)){
                    hold=busy && s.frontage?3:2;
                    travel=hold==3?.125f:.085f;
                }
                double elapsed=Now-s.at;
                if(age<=hold && elapsed>=0 && elapsed<=(hold==1?.034:hold==2?.045:.054) &&
                   (position-s.origin).sqrMagnitude<travel*travel &&
                   (!s.reflectsFan || !fan || Quaternion.Angle(fan.rotation,s.rotor)<(hold==3?7.5f:6))){
                    if(stagger && s.silvered && Mathf.Abs(distance)>2.1f &&
                       Vector3.Dot(s.origin-bounds.center,axis)*distance>0){
                        // Reproject the previous off-axis image from the
                        // current reflected eye. Continue the ray towards
                        // the fittings behind the glass, then project into
                        // the saved view. Rotation alone requires no shift.
                        var virtualEye=position-axis*(2*distance);
                        // The opposite bank of tables lies about 4.4 m from the wall.
                        float ratio=4.4f/Mathf.Abs(distance);
                        var extend=Matrix4x4.Scale(Vector3.one*(1+ratio));
                        extend.SetColumn(3,new Vector4(-virtualEye.x*ratio,-virtualEye.y*ratio,-virtualEye.z*ratio,1));
                        s.material.SetMatrix("_PaneVP",s.projection*extend);
                        s.compensated=(position-s.origin).sqrMagnitude>.000001f;
                    }
                    continue;
                }
            }
            // Outside that budget the saved view would slide backwards
            // on release. Refresh instead of reverting its projection.
            if(s.compensated)s.valid=false;
            if(!original && distantProjector && s.valid && s.texture.IsCreated() &&
               Time.frameCount==s.captured+1 && (glide || Time.unscaledDeltaTime<.025f) &&
               (position-s.origin).sqrMagnitude<.045f*.045f &&
               (!fan || Quaternion.Angle(fan.rotation,s.rotor)<3.5f))continue;
            if(s.valid && s.texture.IsCreated() &&
               (position-s.origin).sqrMagnitude<tolerance*tolerance &&
               (!followsEye || Quaternion.Angle(s.heading,eye.transform.rotation)<2.45f)){
                if(!FanChanged(s,bounds,axis))continue;
                FanMask|=bit;
            }
            PassMask|=bit;
            Pixels+=s.texture.width*s.texture.height;
            s.captured=Time.frameCount;
            s.at=Now;
            s.origin=position;
            s.heading=eye.transform.rotation;
            var normal=axis*Mathf.Sign(distance);
            position-=axis*(2*distance);
            var sun=RenderSettings.sun;
            bool covered=s.silvered && UnderRoof(bounds,position,sun);
            mirrorData.renderShadows=s.silvered && !covered;
            mirror.targetTexture=s.texture;
            mirror.ResetProjectionMatrix();
            if(followsEye){
                // The window spans almost eight metres. Keep full pixel
                // density near the eye instead of fitting the entire facade.
                mirror.transform.SetPositionAndRotation(position,
                    Quaternion.LookRotation(Vector3.Reflect(eye.transform.forward,normal),Vector3.up));
                var view=mirror.worldToCameraMatrix;
                var clipNormal=view.MultiplyVector(normal);
                var clipPoint=view.MultiplyPoint(bounds.center+normal*.012f);
                mirror.projectionMatrix=mirror.CalculateObliqueMatrix(new Vector4(
                    clipNormal.x,clipNormal.y,clipNormal.z,-Vector3.Dot(clipPoint,clipNormal)));
            }else FramePane(bounds,position,normal,Mathf.Abs(distance));
            var matrix=mirror.projectionMatrix*mirror.worldToCameraMatrix;
            s.projection=matrix;
            s.compensated=false;
            s.material.SetMatrix("_PaneVP",matrix);
            if(covered){
                float power=sun.intensity;
                try{
                    // The morning key lets a small fraction through in shade.
                    // Preserve that light for this secondary camera only.
                    sun.intensity=power*(1-sun.shadowStrength);
                    ShelteredDraws++;
                    mirror.Render();
                }finally{sun.intensity=power;}
            }else mirror.Render();
            s.texture.GenerateMips();
            Draws++;
            s.reflectsFan=CanReflectFan(position,bounds,axis,s.frontage);
            if(fan)s.rotor=fan.rotation;
            s.valid=true;
        }
    }

    public bool DiningProjection(bool band){
        var window=surfaces.Find(s=>s.frontage);
        return window!=null && window.valid && window.texture==(band?window.band:window.full);
    }

    public bool CheckFrontage(string path,bool distant=false){
        var window=surfaces.Find(s=>s.frontage);
        if(window==null || window.material.GetFloat("_PlanarWeight")<.99f)return false;
        var rt=window.texture;
        if(!window.valid || rt!=(distant?window.far:window.full))return false;
        var previous=RenderTexture.active;
        var image=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        try{
            RenderTexture.active=rt;
            image.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            image.Apply();
            System.IO.File.WriteAllBytes(path,image.EncodeToPNG());
            float high=0,low=1;
            foreach(Color32 c in image.GetPixels32()){
                high=Mathf.Max(high,c.g/255f);
                low=Mathf.Min(low,c.g/255f);
            }
            Debug.Log($"ICE_PANE {window.pane.bounds} {low} {high} {rt.width}x{rt.height} {rt.graphicsFormat}");
            return high-low>.12f;
        }finally{
            RenderTexture.active=previous;
            Object.Destroy(image);
        }
    }

    public void Dispose(){
        if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-iceReview")>=0)
            Debug.Log($"ICE_DETAIL_RANGE {detail.MinSaved} {detail.MaxSaved} {detail.Changes}");
        detail.Restore();
        if(mirror)Object.Destroy(mirror.gameObject);
        Object.Destroy(curved);
        Object.Destroy(side);
        foreach(var d in drinks)Object.Destroy(d);
        foreach(var s in surfaces){
            if(s.full){s.full.Release();Object.Destroy(s.full);}
            if(s.far){s.far.Release();Object.Destroy(s.far);}
            if(s.band){s.band.Release();Object.Destroy(s.band);}

            Object.Destroy(s.material);
        }
    }
}
