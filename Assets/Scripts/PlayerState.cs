using System;

[Serializable]
public class PlayerState
{
    // v2 schema. Older saves are migrated in EnsureValidAndMigrate().
    public int version = 2;
    public int coins;
    public int xp;
    public int level = 1;
    public int day = 1;
    public int logsSplit;
    public int skillPoints;
    public bool[] skills = new bool[GameContent.SkillCount];
    public int[] upgradeRanks = new int[GameContent.ChainCount];
    public bool goldenCardShown;
    public bool shift30Attempted;
    public int shift30XpAwarded;

    public static PlayerState Default()
    {
        var s = new PlayerState();
        s.version = 2;
        s.coins = 0;
        s.xp = 0;
        s.level = 1;
        s.day = 1;
        s.logsSplit = 0;
        s.skillPoints = 0;
        s.skills = new bool[GameContent.SkillCount];
        s.upgradeRanks = new int[GameContent.ChainCount];
        s.goldenCardShown = false;
        s.shift30Attempted = false;
        s.shift30XpAwarded = 0;
        return s;
    }

    // v2.1: every closed shift gives 100 × shift XP; one level costs a flat
    // 100 XP and awards 4 SP. Thus SP per shift grows: 4, 8, 12, 16 …
    public int XpToNext => 100;

    /// <summary>
    /// Fills missing arrays, clamps values and converts an old prototype save.
    /// Old progression is incompatible with the 40-shift economy: coins and
    /// lifetime log count are kept, old levels grant a small SP compensation,
    /// the campaign itself restarts at shift 1.
    /// </summary>
    public void EnsureValidAndMigrate()
    {
        bool legacy = version < 2 || skills == null || upgradeRanks == null;
        if (legacy)
        {
            int legacyCoins = Math.Max(0, coins);
            int legacyLogs = Math.Max(0, logsSplit);
            int legacyLevel = Math.Max(1, level);
            var fresh = Default();
            fresh.coins = legacyCoins;
            fresh.logsSplit = legacyLogs;
            fresh.skillPoints = Math.Min(30, Math.Max(0, legacyLevel - 1));
            coins = fresh.coins;
            xp = fresh.xp;
            level = fresh.level;
            day = 1;
            logsSplit = fresh.logsSplit;
            skillPoints = fresh.skillPoints;
            skills = fresh.skills;
            upgradeRanks = fresh.upgradeRanks;
            goldenCardShown = false;
            shift30Attempted = false;
            shift30XpAwarded = 0;
            version = 2;
            return;
        }

        if (skills.Length != GameContent.SkillCount)
        {
            var fixedSkills = new bool[GameContent.SkillCount];
            Array.Copy(skills, fixedSkills, Math.Min(skills.Length, fixedSkills.Length));
            skills = fixedSkills;
        }
        if (upgradeRanks.Length != GameContent.ChainCount)
        {
            var fixedRanks = new int[GameContent.ChainCount];
            Array.Copy(upgradeRanks, fixedRanks, Math.Min(upgradeRanks.Length, fixedRanks.Length));
            upgradeRanks = fixedRanks;
        }
        coins = Math.Max(0, coins);
        xp = Math.Max(0, xp);
        level = Math.Max(1, level);
        day = Math.Max(1, day);
        logsSplit = Math.Max(0, logsSplit);
        skillPoints = Math.Max(0, skillPoints);
        for (int c = 0; c < upgradeRanks.Length; c++)
            upgradeRanks[c] = Math.Max(0, Math.Min(GameContent.RanksPerChain, upgradeRanks[c]));
        shift30XpAwarded = Math.Max(0, Math.Min(100, shift30XpAwarded));
        version = 2;
    }
}
