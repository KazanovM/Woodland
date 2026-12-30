using System;
using System.IO;
using UnityEngine;

public static class SaveSystem
{
    static string FilePath => Path.Combine(Application.persistentDataPath, "woodland_save.json");

    public static bool HasSave => File.Exists(FilePath);

    public static void DeleteSave()
    {
        try
        {
            if (File.Exists(FilePath)) File.Delete(FilePath);
        }
        catch (System.Exception e)
        {
            Debug.LogWarning("Delete save failed: " + e.Message);
        }
    }

    public static void Save(PlayerState s)
    {
        try { File.WriteAllText(FilePath, JsonUtility.ToJson(s, true)); }
        catch (System.Exception e) { Debug.LogWarning("Save failed: " + e.Message); }
    }

    public static PlayerState Load()
    {
        try
        {
            if (File.Exists(FilePath))
            {
                string raw = File.ReadAllText(FilePath);
                // JsonUtility keeps field initializers for keys missing from old
                // JSON, so detect the legacy schema by its actual contents.
                bool legacy = raw.IndexOf("\"skills\"", StringComparison.Ordinal) < 0
                    || raw.IndexOf("\"version\"", StringComparison.Ordinal) < 0;
                var s = JsonUtility.FromJson<PlayerState>(raw);
                if (s != null)
                {
                    if (legacy)
                    {
                        s.version = 0;
                        s.skills = null;
                        s.upgradeRanks = null;
                    }
                    int before = s.version;
                    s.EnsureValidAndMigrate();
                    if (legacy || before < 2)
                    {
                        Debug.Log("[Woodland] legacy save migrated: coins=" + s.coins
                            + " logsSplit=" + s.logsSplit + " compensationSP=" + s.skillPoints
                            + " — campaign restarts at shift 1");
                        Save(s);
                    }
                    return s;
                }
            }
        }
        catch (System.Exception e) { Debug.LogWarning("Load failed: " + e.Message); }
        return PlayerState.Default();
    }
}
