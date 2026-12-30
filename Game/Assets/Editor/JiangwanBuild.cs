using System;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using Jiangwan;

public static class JiangwanBuild
{
    const string Scene="Assets/Jiangwan/Jiangwan.unity";
    public static void Create()
    {
        if(!Application.isBatchMode || System.IO.File.Exists(Scene)) throw new InvalidOperationException("New scene only");
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var cam=new GameObject("Main Camera",typeof(Camera),typeof(AudioListener));
        cam.tag="MainCamera";
        var root=new GameObject("江湾站").AddComponent<Station>();
        root.canopy=AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Jiangwan/Canopy.wav");
        root.rainlight=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Jiangwan/Rainlight.shader");
        root.people=AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/Resources/NanHuiV1.txt");
        if(!EditorSceneManager.SaveScene(scene,Scene)) throw new InvalidOperationException("Save failed");
        Build();
    }
    public static void Build()
    {
        if(!Application.isBatchMode) throw new InvalidOperationException("Batch mode only");
        EditorSceneManager.OpenScene(Scene);
        var s=UnityEngine.Object.FindAnyObjectByType<Station>();
        if(!s || !s.rainlight || !s.people || !s.canopy || !Camera.main || ShaderUtil.ShaderHasError(s.rainlight))
            throw new InvalidOperationException("Station assets missing");
        string previousName=PlayerSettings.productName;
        BuildReport report;
        try
        {
            PlayerSettings.productName="未至之日 · 末班车";
            report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
                scenes=new[]{Scene},target=BuildTarget.StandaloneWindows64,
                locationPathName="Builds/Jiangwan/LastTrain.exe",options=BuildOptions.None});
        }
        finally { PlayerSettings.productName=previousName; }
        if(report.summary.result!=BuildResult.Succeeded) throw new InvalidOperationException(report.summary.result.ToString());
        Debug.Log("JIANGWAN_BUILT "+report.summary.totalSize);
    }
}
