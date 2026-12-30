using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using NightBridge;

public static class BridgeBuild
{
    const string ScenePath="Assets/NightBridge/Bridge.unity";

    // Validate the checked-in scene without overwriting work in progress.
    public static void Initialize()
    {
        if(!Application.isBatchMode) throw new InvalidOperationException("Run in batch mode.");
        var scene=EditorSceneManager.OpenScene(ScenePath,OpenSceneMode.Single);
        foreach(var root in scene.GetRootGameObjects())
            foreach(var node in root.GetComponentsInChildren<Transform>(true))
                if(GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(node.gameObject)>0)
                    throw new InvalidOperationException("Missing script on "+node.name);
        var lab=UnityEngine.Object.FindAnyObjectByType<NightBridgeLab>();
        if(!lab || !Camera.main || !GraphicsSettings.defaultRenderPipeline)
            throw new InvalidOperationException("Missing bridge, camera or pipeline");
        var pipeline=GraphicsSettings.defaultRenderPipeline as UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset;
        if(!pipeline || pipeline.scriptableRenderer==null)
            throw new InvalidOperationException("Missing URP renderer");
        var renderer=AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.Universal.UniversalRendererData>(
            "Assets/NightBridge/Rendering/PC_Renderer.asset");
        if(!renderer || !renderer.postProcessData || renderer.rendererFeatures.Exists(feature=>!feature))
            throw new InvalidOperationException("Missing renderer feature or post-processing data");
        var volume=UnityEngine.Object.FindAnyObjectByType<Volume>();
        if(!volume || !volume.sharedProfile || volume.sharedProfile.components.Count==0 ||
           volume.sharedProfile.components.Exists(component=>!component))
            throw new InvalidOperationException("Invalid bridge volume profile");
        var mat=new SerializedObject(lab).FindProperty("surface").objectReferenceValue as Material;
        if(!mat || !mat.shader || mat.shader.name!="Universal Render Pipeline/Lit")
            throw new InvalidOperationException("Missing URP material");
        Debug.Log("NIGHTBRIDGE_READY "+Application.unityVersion);
    }

    public static void Windows()
    {
        if(!Application.isBatchMode) throw new InvalidOperationException("Run in batch mode.");
        if(!File.Exists(ScenePath)) throw new FileNotFoundException(ScenePath);
        Initialize();
        var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
            scenes=new[]{ScenePath},target=BuildTarget.StandaloneWindows64,
            locationPathName="Builds/Windows/NightBridge.exe",
            options=BuildOptions.None
        });
        if(report.summary.result!=BuildResult.Succeeded)
            throw new Exception("Player build failed: "+report.summary.result);
        Debug.Log("NIGHTBRIDGE_BUILT "+report.summary.totalSize);
    }
}
