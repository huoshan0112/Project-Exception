using UnityEngine;
using UnityEngine.Rendering;

// Only the street and two sidewalks receive rain. The shop's terrazzo remains a separate dry surface.
public sealed class IcePavement : MonoBehaviour
{
    const float SurfaceY = -.009f;
    Camera source, reflection;
    internal IceGlass glass;
    RenderTexture target;
    GameObject film;
    Material finish;
    float wet, rain, runoff, seconds;
    bool soak, raining;
    readonly IceShower shower=new IceShower();
    bool manualCapture;
    bool hasReflection;
    float lastUpdate;
    Vector3 lastPosition;
    Quaternion lastHeading;
    Color lastSky;
    float lastAspect,lastFov;
    internal int ReflectionCount { get; private set; }
    readonly Plane[] planes=new Plane[6];
    static readonly Bounds Exposed=new Bounds(new Vector3(0,-.056f,-8.8f),new Vector3(34,.15f,14.4f));

    public void Toggle(){ raining=false; soak=!soak; }
    public void ToggleShower(){ raining=!raining; soak=raining; }

    public void Preview(bool active,float intensity=0,float drips=0,float time=0,bool forceReflection=true){
        manualCapture=true;
        glass.Render();
        soak=active;
        wet=active?1:0;
        rain=intensity;
        runoff=drips;
        seconds=time;
        Refresh(forceReflection);
    }

    void LateUpdate(){
        if(manualCapture)return;
        if(!soak && wet==0 && rain==0 && runoff==0)return;
        Advance(Time.deltaTime);
        Refresh();
    }

    void Advance(float dt){
        rain=Mathf.MoveTowards(rain,raining?1:0,dt/.45f);
        runoff=Mathf.MoveTowards(runoff,raining?1:0,dt/(raining?1.3f:4.5f));
        seconds+=dt;
        wet=Mathf.MoveTowards(wet,soak?1:0,dt/(soak?1.8f:7f));
    }

    internal bool CheckCycle(){
        ToggleShower();
        Advance(2);
        bool full=rain==1 && runoff==1 && wet==1;
        ToggleShower();
        Advance(.6f);
        bool dripping=rain==0 && runoff>0 && wet>0;
        Advance(4);
        bool drying=runoff==0 && wet>0;
        Advance(3);
        return full && dripping && drying && wet==0;
    }

    void Prepare(){
        source=GetComponent<Camera>();
        film=new GameObject("Wet surfaces");
        film.layer=4;
        finish=new Material(Resources.Load<Shader>("IceRain"));
        Strip("Water below the arcade",-4,SurfaceY,8);
        Strip("Water along the street",-11,-.111f,5.78f);
        Strip("Water across the street",-15,SurfaceY,2);
        reflection=new GameObject("IceRoom pavement reflection").AddComponent<Camera>();
        reflection.enabled=false;
        IceOptics.Secondary(reflection);
        target=new RenderTexture(640,360,24){
            useMipMap=true,autoGenerateMips=true,filterMode=FilterMode.Trilinear
        };
        finish.SetTexture("_ReflectedShop",target);
    }

    // Use a single projected reflection at pavement height for all three
    // levels, accepting ~10 cm of parallax on the recessed road.
    void Strip(string name,float z,float height,float depth){
        var strip=GameObject.CreatePrimitive(PrimitiveType.Quad);
        strip.transform.SetParent(film.transform,false);
        strip.name=name;
        strip.layer=4;
        var collider=strip.GetComponent<Collider>();
        collider.enabled=false;
        Destroy(collider);
        strip.transform.position=new Vector3(0,height,z);
        strip.transform.rotation=Quaternion.Euler(90,0,0);
        strip.transform.localScale=new Vector3(34,depth,1);
        var r=strip.GetComponent<Renderer>();
        r.sharedMaterial=finish;
        r.shadowCastingMode=ShadowCastingMode.Off;
    }

    void Refresh(bool forceReflection=false){
        shower.Show(seconds,rain,runoff);
        if(wet<=0){
            hasReflection=false;
            if(film)film.SetActive(false);
            return;
        }
        if(!film)Prepare();
        GeometryUtility.CalculateFrustumPlanes(source,planes);
        if(!GeometryUtility.TestPlanesAABB(planes,Exposed)){
            hasReflection=false;
            film.SetActive(false);
            return;
        }
        film.SetActive(true);
        finish.SetFloat("_Wet",wet);
        finish.SetFloat("_Rain",rain);
        finish.SetFloat("_Seconds",seconds);
        var position=source.transform.position;
        // Animation runs every frame. Reproject the old image for brief
        // sub-steps only, and invalidate immediately on a cut or a look change.
        if(!forceReflection && hasReflection && target.IsCreated() &&
           seconds>=lastUpdate && seconds-lastUpdate<1f/15 &&
           (position-lastPosition).sqrMagnitude<.125f*.125f &&
           Quaternion.Angle(source.transform.rotation,lastHeading)<1.8f &&
           source.backgroundColor==lastSky && source.aspect==lastAspect &&
           source.fieldOfView==lastFov)return;
        lastPosition=position;
        lastHeading=source.transform.rotation;
        lastSky=source.backgroundColor;
        lastAspect=source.aspect;
        lastFov=source.fieldOfView;
        lastUpdate=seconds;
        position.y=2*SurfaceY-position.y;
        var forward=source.transform.forward;
        forward.y=-forward.y;
        reflection.transform.SetPositionAndRotation(position,Quaternion.LookRotation(forward));
        reflection.clearFlags=CameraClearFlags.Skybox;
        reflection.backgroundColor=source.backgroundColor;
        reflection.nearClipPlane=.03f;
        reflection.farClipPlane=55;
        reflection.fieldOfView=source.fieldOfView+8;
        reflection.aspect=source.aspect;
        reflection.cullingMask=source.cullingMask & ~(1<<film.layer);
        reflection.targetTexture=target;
        reflection.ResetProjectionMatrix();
        var view=reflection.worldToCameraMatrix;
        var normal=view.MultiplyVector(Vector3.up);
        var point=view.MultiplyPoint(new Vector3(0,SurfaceY+.012f,0));
        var clip=new Vector4(normal.x,normal.y,normal.z,-Vector3.Dot(point,normal));
        reflection.projectionMatrix=reflection.CalculateObliqueMatrix(clip);
        finish.SetMatrix("_ReflectionVP",reflection.projectionMatrix*view);
        reflection.Render();
        hasReflection=true;
        ReflectionCount++;
    }

    void OnDisable(){hasReflection=false;if(film)film.SetActive(false);shower.Show(0,0,0);}
    void OnDestroy(){
        shower.Dispose();
        if(reflection)Destroy(reflection.gameObject);
        if(film)Destroy(film);
        if(finish)Destroy(finish);
        if(target){target.Release();Destroy(target);}
    }
}
