using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using UnityEngine.Rendering;

public static class IceRoomBuild
{
    const string Dir = "Assets/IceRoom/";
    const string Scene = Dir + "IceRoom.unity";
    const string Scans = "Assets/Riverside/Resources/Surfaces/";
    static Material Finish(string key, Color color)
    {
        string path = Dir + key + ".mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat) return mat; // Preserve adjustments made in the inspector.
        mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
        if(key=="Contact"){
            mat.shader=Shader.Find("Nanhui/IceRoomContact");
            AssetDatabase.CreateAsset(mat,path);
            return mat;
        }
        mat.color = color;
        bool metal = key=="Chrome" || key=="Brass";
        mat.SetFloat("_Metallic",metal?.78f:0);
        mat.SetFloat("_Smoothness",metal?.67f:key=="Porcelain"?.49f:key=="Jade"?.35f:.18f);
        string scan = key=="Stone"?"concrete_pavement_02":key=="Lime"?"rough_plaster_03":
                      key=="Wood"?"wood_table_worn":null;
        if(scan!=null){
            var map=AssetDatabase.LoadAssetAtPath<Texture2D>(Scans+scan+"_Diffuse.jpg");
            if(!map) throw new Exception("Missing surface "+scan);
            mat.SetTexture("_BaseMap",map);
            mat.SetTextureScale("_BaseMap",Vector2.one*(key=="Stone"?.42f:.68f));
            mat.color=key=="Wood"?new Color(.95f,.72f,.51f):Color.white;
        }
        if(key=="Glass"){
            mat.SetFloat("_Surface",1);
            mat.SetFloat("_SrcBlend",(float)BlendMode.SrcAlpha);
            mat.SetFloat("_DstBlend",(float)BlendMode.OneMinusSrcAlpha);
            mat.SetFloat("_ZWrite",0);
            mat.SetFloat("_Smoothness",.88f);
            mat.SetOverrideTag("RenderType","Transparent");
            mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            mat.renderQueue=3000;
            mat.color=new Color(.35f,.64f,.65f,.14f);
        }
        if(key=="Lamp"){
            mat.EnableKeyword("_EMISSION");
            mat.SetColor("_EmissionColor",new Color(3,2.3f,1.45f));
        }
        AssetDatabase.CreateAsset(mat,path);
        return mat;
    }

    static void Block(Transform root,float x,float z,float w,float depth,float height)
    {
        var box=root.gameObject.AddComponent<BoxCollider>();
        box.center=new Vector3(x,height/2,z);
        box.size=new Vector3(w,height,depth);
    }

    public static void Create()
    {
        if(!Application.isBatchMode) throw new Exception("Use a separate batch project");
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var root=new GameObject("Lingnan");
        var source=AssetDatabase.LoadAssetAtPath<GameObject>(Dir+"IceRoom.fbx");
        var model=(GameObject)PrefabUtility.InstantiatePrefab(source);
        model.transform.SetParent(root.transform,false);
        var fascia=model.transform.Find("Fascia_Rose").GetComponent<Renderer>();
        if(fascia.bounds.center.z>0) model.transform.Rotate(Vector3.up,180,Space.World);
        Debug.Log("FASCIA "+fascia.bounds);
        if(Mathf.Abs(fascia.bounds.size.x-7.69f)>.025f || Mathf.Abs(fascia.bounds.center.y-4.16f)>.02f ||
           Mathf.Abs(fascia.bounds.center.z+2.237f)>.02f) throw new Exception("FBX axis or scale");
        foreach(var renderer in model.GetComponentsInChildren<MeshRenderer>()){
            string key=renderer.name.Split('_')[1];
            renderer.sharedMaterial=Finish(key,renderer.sharedMaterial.color);
            if(key=="Glass" || key=="Contact") renderer.shadowCastingMode=ShadowCastingMode.Off;
            if(key=="Frond" || key=="Leaf" || key=="Shoot" || key=="Muslin" || renderer.name.StartsWith("Laundry_")){
                renderer.sharedMaterial.SetFloat("_Cull",0);
                EditorUtility.SetDirty(renderer.sharedMaterial);
            }
            if(key=="WarmPane"){
                var pane=renderer.sharedMaterial;
                pane.globalIlluminationFlags=MaterialGlobalIlluminationFlags.BakedEmissive;
                pane.SetColor("_EmissionColor",new Color(.76f,.372f,.119f));
                pane.EnableKeyword("_EMISSION");
                EditorUtility.SetDirty(pane);
            }
            if(key=="Lamp"){
                var bulb=renderer.sharedMaterial;
                bulb.globalIlluminationFlags=MaterialGlobalIlluminationFlags.BakedEmissive;
                bulb.SetColor("_EmissionColor",new Color(4.2f,3.25f,2.1f));
                bulb.EnableKeyword("_EMISSION");
                EditorUtility.SetDirty(bulb);
            }
            if(key=="Glass"){
                renderer.sharedMaterial.DisableKeyword("_SPECULARHIGHLIGHTS_OFF");
                renderer.sharedMaterial.SetFloat("_SpecularHighlights",1);
                renderer.sharedMaterial.SetFloat("_Smoothness",.81f);
                EditorUtility.SetDirty(renderer.sharedMaterial);
            }
            if((key=="Stone" || key=="Lime" || key=="Wood") && !renderer.name.StartsWith("Fan_"))
                renderer.gameObject.isStatic=true;
        }
        var collision=new GameObject("Collision").transform;
        collision.SetParent(root.transform,false);
        Block(collision,-.65f,7.95f,6.7f,.2f,4);
        Block(collision,0,9.85f,7.5f,.78f,.91f);
        Block(collision,0,10.34f,8,.2f,4);
        for(int side=-1;side<=1;side+=2)
            Block(collision,side*3.9f,9.22f,.24f,2.44f,4);
        // The sill, boiler and hatch project into the aisle.
        Block(collision,.08f,7.7f,4.23f,.32f,2.3f);
        Block(collision,.46f,6.38f,4.88f,.91f,1.1f);
        Block(collision,-2.9f,7.12f,1.24f,1.4f,2.22f);
        for(int s=-1;s<=1;s+=2){
            Block(collision,s*3.9f,4,.24f,8,4);
            Block(collision,s*2.36f,0,3.06f,.37f,2.8f);
            Block(collision,s*3.6f,-1.86f,.69f,.69f,4);
            Block(collision,s*3.91f,-1,.2f,2,4);
            Block(collision,s*6.01f,-1.47f,4.2f,1.92f,4);
            Block(collision,s*8,-8.65f,.15f,13.7f,3);
        }
        foreach(float x in new[]{-6.76f,6.196f})Block(collision,x,-13.78f,.828f,.161f,3.786f);
        Block(collision,0,-15.33f,16,.16f,5);
        Block(collision,2.59f,-2.967f,1.78f,.559f,1.07f);
        Block(collision,-6.049f,-5.813f,1.217f,1.217f,3);
        Block(collision,6.386f,-5.827f,1.217f,1.217f,3);
        Block(collision,-8.48f,-2.693f,3.04f,.703f,1.74f);
        Block(collision,-1.56f,-1.32f,.715f,.46f,1.2f);
        Block(collision,-2.646f,-.889f,1.01f,1.083f,.72f);
        Block(collision,2.607f,-1.4f,1.12f,.68f,.92f);
        foreach(float x in new[]{-5.34f,7.12f})Block(collision,x,-7.311f,.32f,.32f,6);
        foreach(float x in new[]{-7.13f,-4.263f,4.561f,6.289f})Block(collision,x,-7.589f,.16f,.16f,.79f);
        var street=collision.gameObject.AddComponent<BoxCollider>();
        street.center=new Vector3(0,-.215f,-11);
        street.size=new Vector3(16,.2f,6);
        var opposite=collision.gameObject.AddComponent<BoxCollider>();
        opposite.center=new Vector3(0,-.11f,-15);
        opposite.size=new Vector3(16,.2f,2);
        var floor=collision.gameObject.AddComponent<BoxCollider>();
        floor.center=new Vector3(0,-.1f,1.22f);
        floor.size=new Vector3(16,.2f,18.44f);
        for(int i=0;i<4;i++){
            float x=i%2==0?-1.85f:1.85f,z=i<2?1.94f:4.42f;
            for(int j=-1;j<3;j++){
                float a=j*2*Mathf.PI/3+.31f*i;
                var c=collision.gameObject.AddComponent<BoxCollider>();
                float width=j<0?1.04f:.37f;
                c.size=new Vector3(width,j<0?.8f:.46f,width);
                c.center=new Vector3(x+(j<0?0:.78f*Mathf.Cos(a)),j<0?.4f:.23f,z+(j<0?0:.78f*Mathf.Sin(a)));
            }
        }
        foreach(float x in new[]{-1.85f,1.85f})
            foreach(float z in new[]{1.94f,4.42f}){
                var lamp=new GameObject("Pendant").AddComponent<Light>();
                lamp.transform.SetParent(root.transform,false);
                lamp.transform.position=new Vector3(x,2.48f,z);
                lamp.type=LightType.Spot;
                lamp.transform.rotation=Quaternion.Euler(90,0,0);
                lamp.shadows=LightShadows.Soft;
                lamp.shadowStrength=.76f;
                lamp.spotAngle=135; lamp.innerSpotAngle=70;
                lamp.range=4.6f; lamp.intensity=2.1f; lamp.color=new Color(1,.76f,.49f);
            }
        foreach (float x in new[]{-1.18f,1.25f}) {
            var light=new GameObject("Tea pass").AddComponent<Light>();
            light.transform.SetParent(root.transform,false);
            light.transform.position=new Vector3(x,1.92f,7.17f);
            light.color=new Color(1,.89f,.69f);
            light.range=3.55f;
            light.intensity=.77f;
            light.type=LightType.Spot;
            light.spotAngle=123;
            light.innerSpotAngle=72;
            light.transform.rotation=Quaternion.Euler(66,0,0);
            light.shadows=LightShadows.Soft;
        }
        // Soft spill onto the ceiling, counter and circulation area.
        foreach(var pos in new[]{new Vector3(-.8f,2.68f,2.85f),new Vector3(.14f,2.38f,5.82f)}){
            var fill=new GameObject("Ceiling bounce").AddComponent<Light>();
            fill.transform.SetParent(root.transform,false);
            fill.transform.position=pos;
            fill.range=5.3f;
            fill.color=new Color(1,.833f,.659f);
            fill.intensity=1.35f;
        }
        foreach(var pos in new[]{new Vector3(-1.33f,1.694f,6.22f),new Vector3(-1.33f,1.42f,6.22f),
            new Vector3(-2.91f,1.53f,6.79f),new Vector3(-2.91f,.82f,6.79f)}){
            bool cold=pos.x<-2;
            var light=new GameObject(cold?"Cooler strip":"Hot case strip").AddComponent<Light>();
            light.transform.SetParent(root.transform,false);
            light.transform.position=pos;
            light.range=cold?1.38f:.81f;
            light.color=cold?new Color(.58f,.85f,1):new Color(1,.715f,.41f);
            light.intensity=cold?.165f:.086f;
        }
        var washLight=new GameObject("Sink strip").AddComponent<Light>();
        washLight.transform.SetParent(root.transform,false);
        washLight.transform.position=new Vector3(1.934f,1.496f,9.756f);
        washLight.range=1.36f;
        washLight.intensity=.189f;
        washLight.type=LightType.Spot;
        washLight.transform.rotation=Quaternion.Euler(87,0,0);
        washLight.spotAngle=128;
        washLight.innerSpotAngle=88;
        washLight.color=new Color(.97f,.93f,.84f);
        washLight.shadows=LightShadows.Soft;
        var prep=new GameObject("Kitchen task light").AddComponent<Light>();
        prep.transform.SetParent(root.transform,false);
        prep.transform.position=new Vector3(.2f,1.93f,8.86f);
        prep.intensity=.89f;
        prep.range=3.4f;
        prep.color=new Color(.91f,.94f,1);
        PrefabUtility.SaveAsPrefabAssetAndConnect(root,Dir+"Lingnan.prefab",InteractionMode.AutomatedAction);
        RenderSettings.fog=true;
        RenderSettings.fogMode=FogMode.Linear;
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.52f,.57f,.61f);
        var sun=new GameObject("Afternoon").AddComponent<Light>();
        sun.type=LightType.Directional;
        sun.transform.rotation=Quaternion.Euler(46,19,0);
        sun.color=new Color(1,.88f,.72f);
        sun.intensity=1.65f; sun.shadows=LightShadows.Soft;
        RenderSettings.sun=sun;
        var camera=new GameObject("Walk").AddComponent<Camera>();
        camera.transform.position=new Vector3(0,1.62f,-6.94f);
        camera.fieldOfView=59; camera.nearClipPlane=.035f;
        var aa=camera.gameObject.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        aa.renderPostProcessing=true;
        aa.antialiasing=UnityEngine.Rendering.Universal.AntialiasingMode.SubpixelMorphologicalAntiAliasing;
        aa.antialiasingQuality=UnityEngine.Rendering.Universal.AntialiasingQuality.High;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=new Color(.64f,.79f,.84f);
        camera.gameObject.AddComponent<IceRoomWalk>();
        if(!EditorSceneManager.SaveScene(scene,Scene)) throw new Exception("Scene save failed");
        AssetDatabase.SaveAssets();
    }

    public static void Build(){
        if(!Application.isBatchMode) throw new Exception("Batch only");
        bool timing=PlayerSettings.enableFrameTimingStats;
        var oldSize=PlayerSettings.resizableWindow; var oldMode=PlayerSettings.fullScreenMode;
        try {
            PlayerSettings.enableFrameTimingStats=true;
            PlayerSettings.resizableWindow=true;
            PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
                scenes=new[]{Scene},target=BuildTarget.StandaloneWindows64,
                locationPathName="Builds/IceRoom/IceRoom.exe"});
            if(report.summary.result!=BuildResult.Succeeded) throw new Exception("Build failed");
        } finally {
            PlayerSettings.enableFrameTimingStats=timing;
            PlayerSettings.resizableWindow=oldSize;
            PlayerSettings.fullScreenMode=oldMode;
        }
    }

    public static void GenerateAndBuild(){ Create(); IceRoomSurfaces.Bake(); Build(); }
}
