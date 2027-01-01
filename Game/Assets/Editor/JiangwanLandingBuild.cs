using System;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class JiangwanLandingBuild
{
    public static void Build()
    {
        if (!Application.isBatchMode) throw new InvalidOperationException("Run in batch mode");
        const string path="Assets/IceRoom/JiangwanLanding.unity";
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var eye=new GameObject("Jiangwan - stair landing").AddComponent<Camera>();
        eye.tag="MainCamera";
        eye.gameObject.AddComponent<JiangwanLanding>();
        if (!EditorSceneManager.SaveScene(scene,path)) throw new Exception(path);
        bool timing=PlayerSettings.enableFrameTimingStats;
        var mode=PlayerSettings.fullScreenMode;
        var resizable=PlayerSettings.resizableWindow;
        try {
            PlayerSettings.enableFrameTimingStats=true;
            PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
            PlayerSettings.resizableWindow=true;
            var result=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
                scenes=new[]{path},target=BuildTarget.StandaloneWindows64,
                locationPathName="Builds/Jiangwan/Jiangwan.exe"});
            if(result.summary.result!=BuildResult.Succeeded) throw new Exception("Build failed");
        } finally {
            PlayerSettings.enableFrameTimingStats=timing;
            PlayerSettings.fullScreenMode=mode;
            PlayerSettings.resizableWindow=resizable;
        }
    }
}
