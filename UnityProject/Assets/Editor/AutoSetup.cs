#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Меню Strike Arena: 1) создать сцену  2) собрать Windows .exe
public static class AutoSetup
{
    const string ScenePath = "Assets/Scenes/Main.unity";

    [MenuItem("Strike Arena/1. Создать сцену")]
    public static void CreateScene()
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        new GameObject("Bootstrap").AddComponent<Bootstrap>();
        System.IO.Directory.CreateDirectory("Assets/Scenes");
        EditorSceneManager.SaveScene(scene, ScenePath);
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
        Debug.Log("STRIKE ARENA 2: сцена создана: " + ScenePath);
    }

    [MenuItem("Strike Arena/2. Собрать Windows .exe")]
    public static void BuildWindows()
    {
        if (!System.IO.File.Exists(ScenePath)) CreateScene();
        System.IO.Directory.CreateDirectory("Builds");
        var report = BuildPipeline.BuildPlayer(new[] { ScenePath }, "Builds/StrikeArena2.exe",
            BuildTarget.StandaloneWindows64, BuildOptions.None);
        Debug.Log("Сборка Windows .exe: " + report.summary.result + " -> Builds/StrikeArena2.exe");
    }
}
#endif
