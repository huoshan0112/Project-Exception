#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace NightBridge
{
    static class NightBridgeSetup
    {
        [MenuItem("Project Exception/Open Night Bridge Lab")]
        static void Open()
        {
            if(EditorApplication.isPlayingOrWillChangePlaymode) return;
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects,NewSceneMode.Single);
            new GameObject("Night Bridge").AddComponent<NightBridgeLab>();
            Debug.Log("Night Bridge created in an unsaved scene. Press Play to rehearse.");
        }
    }
}
#endif
