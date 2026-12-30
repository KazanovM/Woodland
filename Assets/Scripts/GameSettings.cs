using System;
using System.IO;
using UnityEngine;

/// Player preferences. Kept separately from woodland_save.json so "Новая игра"
/// erases progress without resetting how the player likes sound/window to work.
[Serializable]
public class GameSettings
{
    public float masterVolume = 0.8f;
    public float musicVolume = 0.6f;
    public float effectsVolume = 0.9f;
    // v5: optional player-supplied music from the Music folder next to the exe.
    public float playerMusicVolume = 0.15f;

    public int width = 1440;
    public int height = 810;
    public bool borderless = true;
    public bool vsync = true;
    // v5: separate background-music slider, 15% default.
    public int version = 5;

    public static GameSettings Defaults()
    {
        return new GameSettings();
    }
}

public static class SettingsSystem
{
    static string FilePath => Path.Combine(Application.persistentDataPath, "woodland_settings.json");

    public static GameSettings Load()
    {
        try
        {
            if (File.Exists(FilePath))
            {
                string raw = File.ReadAllText(FilePath);
                var s = JsonUtility.FromJson<GameSettings>(raw);
                if (s != null)
                {
                    // JsonUtility keeps the new C# field initializers when keys are
                    // missing from an old file, so detect the old schema from text.
                    bool lacksVersion = raw.IndexOf("\"version\"", StringComparison.Ordinal) < 0;
                    bool lacksPlayerMusic = raw.IndexOf("\"playerMusicVolume\"", StringComparison.Ordinal) < 0;
                    if (lacksVersion) s.version = 0;
                    bool changed = false;
                    s.masterVolume = Mathf.Clamp01(s.masterVolume);
                    s.musicVolume = Mathf.Clamp01(s.musicVolume);
                    s.effectsVolume = Mathf.Clamp01(s.effectsVolume);
                    if (s.width < 960 || s.height < 540) { s.width = 1440; s.height = 810; }
                    if (s.version < 2)
                    {
                        s.borderless = true;
                        s.version = 2;
                        changed = true;
                    }
                    if (lacksPlayerMusic || s.version < 5)
                    {
                        // Files without the channel, or saved by the previous build
                        // with an older default, adopt the new 15% default.
                        // Other volume/window preferences stay untouched.
                        s.playerMusicVolume = 0.15f;
                        s.version = 5;
                        changed = true;
                    }
                    s.playerMusicVolume = Mathf.Clamp01(s.playerMusicVolume);
                    if (changed) Save(s);
                    return s;
                }
            }
        }
        catch (Exception e)
        {
            Debug.LogWarning("Settings load failed: " + e.Message);
        }
        return GameSettings.Defaults();
    }

    public static void Save(GameSettings s)
    {
        try { File.WriteAllText(FilePath, JsonUtility.ToJson(s, true)); }
        catch (Exception e) { Debug.LogWarning("Settings save failed: " + e.Message); }
    }
}
