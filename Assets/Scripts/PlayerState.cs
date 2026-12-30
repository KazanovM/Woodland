using System;

[Serializable]
public class PlayerState
{
    // v3 schema: upgrades are owned independently (bool per shop tile).
    // upgradeRanks is kept only for migrating v2 saves.
    public int version = 3;
    public int coins;
    public int xp;
    public int level = 1;
    public int day = 1;
    public int logsSplit;
    public int skillPoints;
    public bool[] skills = new bool[GameContent.SkillCount];
    public bool[] upgrades = new bool[GameContent.UpgradeCount];
    // Legacy v2 field: number of prefix ranks owned. Not used after migration.
    public int[] upgradeRanks = new int[GameContent.ChainCount];
    public bool goldenCardShown;
    public bool shift30Attempted;
    public int shift30XpAwarded;

    public static PlayerState Default()
    {
        var s = new PlayerState();
        s.version = 3;
        s.coins = 0;
        s.xp = 0;
        s.level = 1;
        s.day = 1;
        s.logsSplit = 0;
        s.skillPoints = 0;
        s.skills = new bool[GameContent.SkillCount];
        s.upgrades = new bool[GameContent.UpgradeCount];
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
            upgrades = fresh.upgrades;
            upgradeRanks = fresh.upgradeRanks;
            goldenCardShown = false;
            shift30Attempted = false;
            shift30XpAwarded = 0;
            version = 3;
            return;
        }

        if (version < 3)
        {
            // build31/build32 stored a prefix length: upgradeRanks[c]=N meant
            // ranks 1..N were bought (and marked as owned). Convert exactly
            // those ranks into independent flags once. New purchases no longer
            // cascade to cheaper ranks.
            var owned = new bool[GameContent.UpgradeCount];
            if (upgradeRanks != null)
            {
                for (int c = 0; c < GameContent.ChainCount; c++)
                {
                    int n = c < upgradeRanks.Length ? Math.Max(0, Math.Min(GameContent.RanksPerChain, upgradeRanks[c])) : 0;
                    for (int r = 0; r < n; r++) owned[c * GameContent.RanksPerChain + r] = true;
                }
            }
            upgrades = owned;
            upgradeRanks = new int[GameContent.ChainCount];
            version = 3;
        }

        if (skills.Length != GameContent.SkillCount)
        {
            var fixedSkills = new bool[GameContent.SkillCount];
            Array.Copy(skills, fixedSkills, Math.Min(skills.Length, fixedSkills.Length));
            skills = fixedSkills;
        }
        if (upgrades == null || upgrades.Length != GameContent.UpgradeCount)
        {
            var fixedUpgrades = new bool[GameContent.UpgradeCount];
            if (upgrades != null)
                Array.Copy(upgrades, fixedUpgrades, Math.Min(upgrades.Length, fixedUpgrades.Length));
            upgrades = fixedUpgrades;
        }
        coins = Math.Max(0, coins);
        xp = Math.Max(0, xp);
        level = Math.Max(1, level);
        day = Math.Max(1, day);
        logsSplit = Math.Max(0, logsSplit);
        skillPoints = Math.Max(0, skillPoints);
        upgradeRanks = new int[GameContent.ChainCount];
        shift30XpAwarded = Math.Max(0, Math.Min(100, shift30XpAwarded));
        version = 3;
    }
}
