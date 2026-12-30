using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class WoodlandBuilder
{
    const int RefW = 480;
    const int RefH = 270;
    const int PPU = 32;

    public static void ConfigureAssets()
    {
        if (AssetDatabase.IsValidFolder("Assets/Resources/Art"))
        {
            foreach (var g in AssetDatabase.FindAssets("t:Texture", new[] { "Assets/Resources/Art" }))
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                if (!p.EndsWith(".png")) continue;
                var ti = AssetImporter.GetAtPath(p) as TextureImporter;
                if (ti == null) continue;
                ti.textureType = TextureImporterType.Sprite;
                ti.spriteImportMode = SpriteImportMode.Single;
                // HD backdrop, ambient actors and the detailed gameplay sprites share
                // a 64 px/world pixel grid. Old 32 ppu art stays untouched for fallback.
                string fileName = Path.GetFileName(p);
                bool detailed = fileName == "background_hd.png"
                    || fileName.StartsWith("amb_")
                    || fileName == "stump.png"
                    || fileName == "axe.png"
                    || fileName == "firewood_pile.png"
                    || fileName == "wood_chip.png"
                    || fileName.StartsWith("log_");
                int assetPpu = detailed ? 64 : PPU;
                ti.spritePixelsPerUnit = assetPpu;
                ti.filterMode = FilterMode.Point;
                ti.textureCompression = TextureImporterCompression.Uncompressed;
                ti.alphaIsTransparency = true;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.mipmapEnabled = false;
                ti.SaveAndReimport();
            }
        }
        if (AssetDatabase.IsValidFolder("Assets/Resources/UI"))
        {
            foreach (var g in AssetDatabase.FindAssets("t:Texture", new[] { "Assets/Resources/UI" }))
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                if (!p.EndsWith(".png")) continue;
                var ti = AssetImporter.GetAtPath(p) as TextureImporter;
                if (ti == null) continue;
                ti.textureType = TextureImporterType.Default;
                ti.filterMode = FilterMode.Point;
                ti.textureCompression = TextureImporterCompression.Uncompressed;
                ti.alphaIsTransparency = true;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.mipmapEnabled = false;
                ti.npotScale = TextureImporterNPOTScale.None;
                ti.SaveAndReimport();
            }
        }
        AssetDatabase.SaveAssets();
        Debug.Log("[Woodland] Assets configured.");
    }

    public static void BuildScene()
    {
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/SampleScene.unity");
        ConfigureCamera(Camera.main);

        var old = GameObject.Find("GameRoot");
        if (old != null) Object.DestroyImmediate(old);
        var root = new GameObject("GameRoot");
        root.AddComponent<AudioManager>();
        root.AddComponent<GameManager>();

        EditorSceneManager.SaveScene(scene, "Assets/Scenes/Woodland.unity");
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene("Assets/Scenes/Woodland.unity", true) };
        Debug.Log("[Woodland] Scene built.");
    }

    static void ConfigureCamera(Camera cam)
    {
        if (cam == null) return;
        cam.orthographic = true;
        Component ppc = null;
        foreach (var c in cam.GetComponents<Component>())
            if (c != null && c.GetType().Name == "PixelPerfectCamera") { ppc = c; break; }
        if (ppc != null)
        {
            var so = new SerializedObject(ppc);
            SetInt(so, "m_AssetsPPU", PPU);
            SetInt(so, "m_RefResolutionX", RefW);
            SetInt(so, "m_RefResolutionY", RefH);
            SetInt(so, "m_CropFrame", 0);
            SetInt(so, "m_UpscaleRT", 0);
            so.ApplyModifiedProperties();
        }
        else
        {
            cam.orthographicSize = RefH / (float)PPU / 2f;
        }
    }

    static void SetInt(SerializedObject so, string name, int v)
    {
        var p = so.FindProperty(name);
        if (p != null) p.intValue = v;
    }

    public static void BuildWindows()
    {
        PlayerSettings.companyName = "Woodland";
        PlayerSettings.productName = "Woodland";
        PlayerSettings.defaultScreenWidth = 1440;
        PlayerSettings.defaultScreenHeight = 810;
        // The game is borderless-fullscreen by default; windowed mode is a player choice
        // stored in woodland_settings.json.
        PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow;
        PlayerSettings.resizableWindow = false;
        // Keep music/playlist alive and unchanged when Woodland is minimized.
        PlayerSettings.runInBackground = true;

        string projectRoot = Directory.GetParent(Application.dataPath).FullName;
        string outDir = Path.Combine(projectRoot, "Build", "Windows");
        Directory.CreateDirectory(outDir);
        // Drop-in music folder: the player creates it at runtime too, but every
        // build should ship with the visible place ready for the user's tracks.
        Directory.CreateDirectory(Path.Combine(outDir, "Music"));
        var opts = new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/Woodland.unity" },
            locationPathName = Path.Combine(outDir, "Woodland.exe"),
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.None
        };
        var report = BuildPipeline.BuildPlayer(opts);
        Debug.Log("[Woodland] Build result: " + report.summary.result + " size=" + report.summary.totalSize + " errors=" + report.summary.totalErrors);
        if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            EditorApplication.Exit(1);
    }

    public static void BuildAll()
    {
        ConfigureAssets();
        BuildScene();
        BuildWindows();
    }
}
