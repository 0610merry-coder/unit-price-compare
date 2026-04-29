using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class CreateTrainSimulatorPrototypeScene
{
    [MenuItem("Tools/Train Simulator/Create PrototypeRoot")]
    public static void CreatePrototypeRoot()
    {
        GameObject root = GameObject.Find("PrototypeRoot");
        if (root == null)
        {
            root = new GameObject("PrototypeRoot");
        }

        root.transform.position = Vector3.zero;
        root.transform.rotation = Quaternion.identity;
        root.transform.localScale = Vector3.one;

        if (root.GetComponent<TrainSimulatorPrototype>() == null)
        {
            root.AddComponent<TrainSimulatorPrototype>();
        }

        Selection.activeGameObject = root;
        EditorSceneManager.MarkSceneDirty(SceneManager.GetActiveScene());
        Debug.Log("Train simulator PrototypeRoot is ready. Press Play to drive.");
    }
}
