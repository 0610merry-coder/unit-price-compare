using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class TrainFreeMaterialSetup
{
    private const string RootPath = "Assets/ExternalAssets/FreeMaterials";
    private const string MaterialsPath = RootPath + "/Materials";

    [MenuItem("Tools/Train Simulator/Import Cached Free Assets (Starter Pack)")]
    public static void ImportCachedStarterAssets()
    {
        string assetStoreRoot = Path.Combine(
            System.Environment.GetFolderPath(System.Environment.SpecialFolder.ApplicationData),
            "Unity",
            "Asset Store-5.x");

        string[] packagePaths =
        {
            Path.Combine(assetStoreRoot, "Avionx", "Textures MaterialsSkies", "Skybox Series Free.unitypackage"),
            Path.Combine(assetStoreRoot, "MoodWare", "Textures MaterialsSkies", "City Street Skyboxes Vol 1.unitypackage"),
            Path.Combine(assetStoreRoot, "Nobiax Yughues", "Textures MaterialsConcrete", "Yughues Free Concrete Materials.unitypackage")
        };

        int importedCount = 0;
        StringBuilder missingPackages = new StringBuilder();
        foreach (string packagePath in packagePaths)
        {
            if (!File.Exists(packagePath))
            {
                missingPackages.AppendLine(packagePath);
                continue;
            }

            AssetDatabase.ImportPackage(packagePath, false);
            importedCount++;
        }

        AssetDatabase.Refresh();
        SetupFreeMaterials();

        string message = importedCount + " package(s) imported.\n\nNext: assign imported textures/materials to the generated material assets under " + MaterialsPath + ".";
        if (missingPackages.Length > 0)
        {
            message += "\n\nMissing package(s):\n" + missingPackages;
        }

        EditorUtility.DisplayDialog("Train Simulator", message, "OK");
    }

    [MenuItem("Tools/Train Simulator/Setup Free Materials")]
    public static void SetupFreeMaterials()
    {
        CreateFolderStructure();
        WriteReadmeIfMissing();

        Material skybox = FindFirstMaterial(
            "Assets/Assets MOOD WARE/_MW Skybox/MAT/Skybox 20.mat",
            "Assets/Assets MOOD WARE/_MW Skybox/MAT/Skybox 17.mat",
            "Assets/SkySeries Freebie/Cloudymorning.mat",
            "Assets/SkySeries Freebie/CasualDay.mat");
        if (skybox == null)
        {
            skybox = CreateOrUpdateSkybox(MaterialsPath + "/Skybox/Urban_Morning_Procedural_Skybox.mat");
        }

        Material importedConcreteSource = FindFirstMaterial(
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_PrecastD8.mat",
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_Slab1x1.mat",
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_BrushedWorn.mat",
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_PrecastD4.mat");
        Material importedDarkConcreteSource = FindFirstMaterial(
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_BrushedWorn.mat",
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_Spalling.mat",
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_Moldy.mat");
        Material importedBallastSource = FindFirstMaterial(
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_ColoredSand.mat",
            "Assets/YughuesFreeConcreteMaterials/Materials/M_YFCM_Crystallized.mat");

        Material rail = CreateOrUpdateLitMaterial(MaterialsPath + "/Rail/Rail_Metal_Base.mat", new Color(0.24f, 0.26f, 0.28f), 0.78f, 0.58f);
        Material railHighlight = CreateOrUpdateLitMaterial(MaterialsPath + "/Rail/Rail_Polished_Edge.mat", new Color(0.78f, 0.81f, 0.83f), 0.85f, 0.72f);
        Material sleeper = CreateOrUpdateLitMaterialFromSource(MaterialsPath + "/Sleeper/Sleeper_Dark_Concrete.mat", importedDarkConcreteSource, new Color(0.20f, 0.18f, 0.15f), 0.04f, 0.24f);
        Material ballast = CreateOrUpdateLitMaterialFromSource(MaterialsPath + "/Ballast/Ballast_Gravel_Base.mat", importedBallastSource, new Color(0.17f, 0.17f, 0.16f), 0f, 0.18f);
        Material concrete = CreateOrUpdateLitMaterialFromSource(MaterialsPath + "/Platform/Concrete_Warm_Base.mat", importedConcreteSource, new Color(0.48f, 0.49f, 0.47f), 0f, 0.30f);
        Material platform = CreateOrUpdateLitMaterialFromSource(MaterialsPath + "/Platform/Platform_Concrete_Base.mat", importedConcreteSource, new Color(0.52f, 0.52f, 0.50f), 0f, 0.34f);
        Material soundBarrier = CreateOrUpdateLitMaterialFromSource(MaterialsPath + "/SoundBarrier/SoundBarrier_Concrete_Base.mat", importedDarkConcreteSource, new Color(0.36f, 0.40f, 0.42f), 0f, 0.32f);
        Material building = CreateOrUpdateLitMaterialFromSource(MaterialsPath + "/Building/Building_Concrete_Base.mat", importedConcreteSource, new Color(0.24f, 0.27f, 0.30f), 0f, 0.42f);
        Material glass = CreateOrUpdateLitMaterial(MaterialsPath + "/Building/Building_Glass_Base.mat", new Color(0.35f, 0.52f, 0.62f), 0f, 0.78f);

        AssignMaterialsToPrototypeRoot(skybox, rail, railHighlight, sleeper, ballast, concrete, platform, soundBarrier, building, glass);

        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();
        EditorSceneManager.MarkSceneDirty(SceneManager.GetActiveScene());
        Debug.Log("Free material setup is ready. Import downloaded textures into Assets/ExternalAssets/FreeMaterials/Textures, then assign them to these material assets.");
    }

    [MenuItem("Tools/Train Simulator/Fix Pink Materials")]
    public static void FixPinkMaterials()
    {
        SetupFreeMaterials();
        EditorUtility.DisplayDialog("Train Simulator", "Pink material fix applied. Stop Play mode and press Play again to rebuild the generated scene.", "OK");
    }

    [MenuItem("Tools/Train Simulator/Use Imported Railroad Track Asset")]
    public static void UseImportedRailroadTrackAsset()
    {
        GameObject trackAsset = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/ImportedAssets/RailroadTrack/railroad_track.fbx");
        if (trackAsset == null)
        {
            trackAsset = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/ImportedAssets/RailroadTrack/railroad_track.obj");
        }

        if (trackAsset == null)
        {
            EditorUtility.DisplayDialog(
                "Train Simulator",
                "Railroad track asset was not found. Put railroad_track.fbx or railroad_track.obj under Assets/ImportedAssets/RailroadTrack, then try again.",
                "OK");
            return;
        }

        GameObject root = GameObject.Find("PrototypeRoot");
        if (root == null)
        {
            root = new GameObject("PrototypeRoot");
        }

        TrainSimulatorPrototype prototype = root.GetComponent<TrainSimulatorPrototype>();
        if (prototype == null)
        {
            prototype = root.AddComponent<TrainSimulatorPrototype>();
        }

        SerializedObject serializedObject = new SerializedObject(prototype);
        SetObject(serializedObject, "railroadTrackPrefabOverride", trackAsset);
        SetBool(serializedObject, "replaceProceduralTrackWithAsset", true);
        SetFloat(serializedObject, "railroadTrackSegmentLength", 24f);
        SetVector3(serializedObject, "railroadTrackPrefabEuler", new Vector3(0f, 90f, 0f));
        SetVector3(serializedObject, "railroadTrackPrefabScale", Vector3.one);
        SetVector3(serializedObject, "railroadTrackPrefabOffset", Vector3.zero);
        serializedObject.ApplyModifiedProperties();

        Selection.activeGameObject = root;
        EditorUtility.SetDirty(prototype);
        EditorSceneManager.MarkSceneDirty(SceneManager.GetActiveScene());
        EditorUtility.DisplayDialog("Train Simulator", "Railroad track asset assigned. Stop Play mode and press Play again.", "OK");
    }

    private static void CreateFolderStructure()
    {
        string[] paths =
        {
            RootPath,
            RootPath + "/_Docs",
            RootPath + "/HDRI_Skybox",
            RootPath + "/Skybox",
            RootPath + "/Textures",
            RootPath + "/Textures/Metal",
            RootPath + "/Textures/Concrete",
            RootPath + "/Textures/Ballast_Gravel",
            RootPath + "/Textures/Glass_Window",
            MaterialsPath,
            MaterialsPath + "/Skybox",
            MaterialsPath + "/Rail",
            MaterialsPath + "/Sleeper",
            MaterialsPath + "/Ballast",
            MaterialsPath + "/Platform",
            MaterialsPath + "/SoundBarrier",
            MaterialsPath + "/Building"
        };

        foreach (string path in paths)
        {
            EnsureFolder(path);
        }
    }

    private static void EnsureFolder(string folderPath)
    {
        if (AssetDatabase.IsValidFolder(folderPath))
        {
            return;
        }

        string[] parts = folderPath.Split('/');
        string current = parts[0];
        for (int i = 1; i < parts.Length; i++)
        {
            string next = current + "/" + parts[i];
            if (!AssetDatabase.IsValidFolder(next))
            {
                AssetDatabase.CreateFolder(current, parts[i]);
            }

            current = next;
        }
    }

    private static Material CreateOrUpdateLitMaterial(string path, Color color, float metallic, float smoothness)
    {
        Material material = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (material == null)
        {
            material = new Material(FindLitShader());
            AssetDatabase.CreateAsset(material, path);
        }

        material.shader = FindLitShader();
        material.color = color;
        SetColor(material, "_BaseColor", color);
        SetColor(material, "_Color", color);
        SetFloat(material, "_Metallic", metallic);
        SetFloat(material, "_Smoothness", smoothness);
        SetFloat(material, "_Glossiness", smoothness);
        EditorUtility.SetDirty(material);
        return material;
    }

    private static Material FindFirstMaterial(params string[] paths)
    {
        foreach (string path in paths)
        {
            Material material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material != null)
            {
                return material;
            }
        }

        return null;
    }

    private static Material CreateOrUpdateLitMaterialFromSource(string path, Material source, Color fallbackColor, float metallic, float smoothness)
    {
        Material material = CreateOrUpdateLitMaterial(path, fallbackColor, metallic, smoothness);
        if (source == null)
        {
            return material;
        }

        Texture baseTexture = FindTexture(source, "_BaseMap", "_MainTex", "_BaseColorMap", "_Albedo");
        if (baseTexture != null)
        {
            SetTexture(material, "_BaseMap", baseTexture);
            SetTexture(material, "_MainTex", baseTexture);
            CopyTextureScaleAndOffset(source, material, baseTexture);
        }

        Texture normalTexture = FindTexture(source, "_BumpMap", "_NormalMap");
        if (normalTexture != null)
        {
            SetTexture(material, "_BumpMap", normalTexture);
            material.EnableKeyword("_NORMALMAP");
        }

        EditorUtility.SetDirty(material);
        return material;
    }

    private static Texture FindTexture(Material material, params string[] propertyNames)
    {
        foreach (string propertyName in propertyNames)
        {
            if (material.HasProperty(propertyName))
            {
                Texture texture = material.GetTexture(propertyName);
                if (texture != null)
                {
                    return texture;
                }
            }
        }

        return null;
    }

    private static void SetTexture(Material material, string propertyName, Texture texture)
    {
        if (material.HasProperty(propertyName))
        {
            material.SetTexture(propertyName, texture);
        }
    }

    private static void CopyTextureScaleAndOffset(Material source, Material destination, Texture texture)
    {
        string sourceProperty = source.HasProperty("_BaseMap") && source.GetTexture("_BaseMap") == texture ? "_BaseMap" : "_MainTex";
        Vector2 scale = Vector2.one;
        Vector2 offset = Vector2.zero;
        if (source.HasProperty(sourceProperty))
        {
            scale = source.GetTextureScale(sourceProperty);
            offset = source.GetTextureOffset(sourceProperty);
        }

        if (destination.HasProperty("_BaseMap"))
        {
            destination.SetTextureScale("_BaseMap", scale);
            destination.SetTextureOffset("_BaseMap", offset);
        }

        if (destination.HasProperty("_MainTex"))
        {
            destination.SetTextureScale("_MainTex", scale);
            destination.SetTextureOffset("_MainTex", offset);
        }
    }

    private static Material CreateOrUpdateSkybox(string path)
    {
        Material material = AssetDatabase.LoadAssetAtPath<Material>(path);
        Shader shader = Shader.Find("Skybox/Procedural");
        if (shader == null)
        {
            return null;
        }

        if (material == null)
        {
            material = new Material(shader);
            AssetDatabase.CreateAsset(material, path);
        }

        material.shader = shader;
        SetColor(material, "_SkyTint", new Color(0.50f, 0.62f, 0.78f));
        SetColor(material, "_GroundColor", new Color(0.36f, 0.38f, 0.40f));
        SetFloat(material, "_Exposure", 1.05f);
        SetFloat(material, "_AtmosphereThickness", 0.72f);
        EditorUtility.SetDirty(material);
        return material;
    }

    private static Shader FindLitShader()
    {
        Shader shader = Shader.Find("Universal Render Pipeline/Lit");
        if (shader != null)
        {
            return shader;
        }

        shader = Shader.Find("Standard");
        if (shader != null)
        {
            return shader;
        }

        return Shader.Find("Sprites/Default");
    }

    private static void AssignMaterialsToPrototypeRoot(
        Material skybox,
        Material rail,
        Material railHighlight,
        Material sleeper,
        Material ballast,
        Material concrete,
        Material platform,
        Material soundBarrier,
        Material building,
        Material glass)
    {
        GameObject root = GameObject.Find("PrototypeRoot");
        if (root == null)
        {
            root = new GameObject("PrototypeRoot");
        }

        TrainSimulatorPrototype prototype = root.GetComponent<TrainSimulatorPrototype>();
        if (prototype == null)
        {
            prototype = root.AddComponent<TrainSimulatorPrototype>();
        }

        SerializedObject serializedObject = new SerializedObject(prototype);
        SetMaterial(serializedObject, "skyboxMaterialOverride", skybox);
        SetMaterial(serializedObject, "railMaterialOverride", rail);
        SetMaterial(serializedObject, "railHighlightMaterialOverride", railHighlight);
        SetMaterial(serializedObject, "sleeperMaterialOverride", sleeper);
        SetMaterial(serializedObject, "ballastMaterialOverride", ballast);
        SetMaterial(serializedObject, "concreteMaterialOverride", concrete);
        SetMaterial(serializedObject, "platformMaterialOverride", platform);
        SetMaterial(serializedObject, "soundBarrierMaterialOverride", soundBarrier);
        SetMaterial(serializedObject, "buildingMaterialOverride", building);
        SetMaterial(serializedObject, "buildingGlassMaterialOverride", glass);
        serializedObject.ApplyModifiedProperties();

        Selection.activeGameObject = root;
        EditorUtility.SetDirty(prototype);
    }

    private static void SetMaterial(SerializedObject serializedObject, string propertyName, Material material)
    {
        if (material == null)
        {
            return;
        }

        SerializedProperty property = serializedObject.FindProperty(propertyName);
        if (property != null)
        {
            property.objectReferenceValue = material;
        }
    }

    private static void SetObject(SerializedObject serializedObject, string propertyName, Object value)
    {
        SerializedProperty property = serializedObject.FindProperty(propertyName);
        if (property != null)
        {
            property.objectReferenceValue = value;
        }
    }

    private static void SetBool(SerializedObject serializedObject, string propertyName, bool value)
    {
        SerializedProperty property = serializedObject.FindProperty(propertyName);
        if (property != null)
        {
            property.boolValue = value;
        }
    }

    private static void SetFloat(SerializedObject serializedObject, string propertyName, float value)
    {
        SerializedProperty property = serializedObject.FindProperty(propertyName);
        if (property != null)
        {
            property.floatValue = value;
        }
    }

    private static void SetVector3(SerializedObject serializedObject, string propertyName, Vector3 value)
    {
        SerializedProperty property = serializedObject.FindProperty(propertyName);
        if (property != null)
        {
            property.vector3Value = value;
        }
    }

    private static void SetColor(Material material, string propertyName, Color color)
    {
        if (material.HasProperty(propertyName))
        {
            material.SetColor(propertyName, color);
        }
    }

    private static void SetFloat(Material material, string propertyName, float value)
    {
        if (material.HasProperty(propertyName))
        {
            material.SetFloat(propertyName, value);
        }
    }

    private static void WriteReadmeIfMissing()
    {
        string path = RootPath + "/README_FreeAssets.md";
        string fullPath = Path.Combine(Application.dataPath, path.Substring("Assets/".Length));
        if (File.Exists(fullPath))
        {
            return;
        }

        string text = "# Free Materials Import Notes\n\n"
            + "このフォルダは、Unity電車シミュレーターの見た目改善用に、無料のSkybox/HDRIとPBRテクスチャを整理して入れる場所です。\n\n"
            + "## 方針\n\n"
            + "- まずは外部3Dモデルではなく、Skybox/HDRIと軽量なテクスチャを優先する。\n"
            + "- スマホ向けを想定し、基本は1Kテクスチャを使う。遠景や空だけ必要に応じて2Kまでにする。\n"
            + "- 実在鉄道会社のロゴ、実在駅名、商標、広告素材は入れない。\n"
            + "- 既存の加速、ブレーキ、走行処理には触れない。\n\n"
            + "## 候補URL\n\n"
            + "- Poly Haven License: https://polyhaven.com/license\n"
            + "- Poly Haven HDRIs: https://polyhaven.com/hdris\n"
            + "- Poly Haven Textures: https://polyhaven.com/textures\n"
            + "- ambientCG License: https://docs.ambientcg.com/license/\n"
            + "- ambientCG Gravel 010: https://ambientcg.com/a/Gravel010\n"
            + "- ambientCG Concrete 031: https://ambientcg.com/view?id=Concrete031\n"
            + "- ambientCG Metal 028: https://ambientcg.com/view?id=Metal028\n"
            + "- ambientCG Facade 009: https://ambientcg.com/view?id=Facade009\n\n"
            + "## 商用利用時の注意\n\n"
            + "無料素材でも、配布元やアセットごとにライセンスが変わる可能性があります。商用利用前には、必ずリリース時点の公式ライセンスページ、各素材ページ、同梱LICENSEファイルを再確認してください。\n";

        File.WriteAllText(fullPath, text, Encoding.UTF8);
        AssetDatabase.ImportAsset(path);
    }
}
