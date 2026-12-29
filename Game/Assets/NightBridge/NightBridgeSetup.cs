#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.SceneManagement;

namespace NightBridge
{
    static class NightBridgeSetup
    {
        [MenuItem("Project Exception/Open Night Bridge Lab")]
        static void Open()
        {
            if(EditorApplication.isPlayingOrWillChangePlaymode) return;
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene("Assets/NightBridge/Bridge.unity",OpenSceneMode.Single);
        }
    }
}
#endif
