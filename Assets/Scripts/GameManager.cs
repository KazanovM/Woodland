using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public partial class GameManager : MonoBehaviour
{
    public static GameManager I { get; private set; }

    public PlayerState State;
    public LogController CurrentLog { get; private set; }

    LogController log;
    readonly List<LogController> logs = new List<LogController>();
    AxeController axe;
    AmbientDirector ambient;

    // Between-shift state. The timer does not run until StartShift().
    bool shiftActive;
    float shiftTimeLeft;
    float shiftElapsed;
    int shiftEarned;
    int shiftSplitCount;
    int playerHitCount;
    int qCharges;
    int rushHitsLeft;
    int stubbornStreak;
    int rhythmStreak;
    LogController lastHitLog;
    float lastPlayerHitTime = -999f;
    float helperTimer;
    bool respawnPending;
    float respawnTimer;
    bool respawnAutoPlace;
    public bool goldenCardVisible;
    bool goldenVisible;
    bool goldenSpawned;
    float goldenAt = -1f;
    float goldenShowLeft;
    float inspirationLeft;
    bool suspendedShift;

    // Luck branch temporary procs.
    float fireLeft, speedLuckLeft, goldRushLeft, spiritLeft;
    float powerRushLeft, guardianSpeedLeft, juiceLeft, bigLuckLeft;
    int luckyStrikeHits, guaranteedCritHits;
    bool luckyDay;

    string toast = "";
    float toastTimer;
    string screen = "";
    Vector3 camBase;
    float shakeTimer;
    float shakeMag;

    public bool IsShiftActive => shiftActive;
    public float ShiftTimeLeft => shiftTimeLeft;
    public int ShiftEarned => shiftEarned;
    public float ShiftProgress01 => PlanThreshold > 0f ? Mathf.Clamp01(shiftEarned / PlanThreshold) : 0f;
    public bool PlanReached => shiftActive && PlanThreshold > 0f && shiftEarned + 0.0001f >= PlanThreshold;
    public bool IsModalOpen => !string.IsNullOrEmpty(screen) || goldenCardVisible;
    public bool CanPlay => phase == Phase.Playing && shiftActive && !IsModalOpen;

    public bool HasUpgrade(UpgradeChain chain, int rank)
    {
        if (State == null || State.upgrades == null || rank < 0 || rank >= GameContent.RanksPerChain) return false;
        int i = (int)chain * GameContent.RanksPerChain + rank;
        return i >= 0 && i < State.upgrades.Length && State.upgrades[i];
    }

    // For the multiplicative chains (Axe / Handle / Office) every separately
    // bought rank contributes the same multiplier, so the count of owned ranks
    // is the effective number of steps.
    public int SkillRank(UpgradeChain chain)
    {
        if (State == null || State.upgrades == null) return 0;
        int b = (int)chain * GameContent.RanksPerChain;
        int n = 0;
        for (int r = 0; r < GameContent.RanksPerChain; r++)
            if (b + r < State.upgrades.Length && State.upgrades[b + r]) n++;
        return n;
    }
    public float PlayerSwingSpeed
    {
        get
        {
            float s = Mathf.Pow(1f / 0.935f, SkillRank(UpgradeChain.Handle));
            if (inspirationLeft > 0f) s *= 1.15f;
            if (speedLuckLeft > 0f) s *= 1.25f;
            if (guardianSpeedLeft > 0f) s *= 1.30f;
            if (juiceLeft > 0f) s *= 1.25f;
            return s;
        }
    }

    void Awake()
    {
        I = this;
        Settings = SettingsSystem.Load();
        NormalizeWindowSettings();
        ApplyVideoSettings(false);
        State = SaveSystem.Load();
        hasSave = SaveSystem.HasSave;
        BuildWorld();
        phase = Phase.MainMenu;
        menuPage = MenuPage.Main;
        camBase = Camera.main != null ? Camera.main.transform.position : new Vector3(0, 0, -10);
        InitDayNight();
        LogWorldState();
        Debug.Log("[Woodland] v2.2 MENU hasSave=" + hasSave + " borderless=" + Settings.borderless
            + " screen=" + Screen.width + "x" + Screen.height + " shift=" + State.day
            + " skills=" + State.skills.Length + " upgrades=" + State.upgrades.Length);
    }

    void Start()
    {
        ApplyAudioSettings();
    }

    void BuildWorld()
    {
        var bg = MakeSprite("Background", "background_hd", Vector3.zero, 0);
        if (bg.GetComponent<SpriteRenderer>().sprite == null)
            bg.GetComponent<SpriteRenderer>().sprite = Resources.Load<Sprite>("Art/background");
        var stump = MakeSprite("Stump", "stump", new Vector3(GameConfig.StumpX, GameConfig.StumpCenterY, 0), 1);
        stump.transform.localScale = Vector3.one * GameConfig.StumpScale;
        MakeWoodpile();

        var ax = new GameObject("Axe");
        axe = ax.AddComponent<AxeController>();
        axe.Init(GameConfig.AxeRestPos);

        ambient = new GameObject("AmbientDirector").AddComponent<AmbientDirector>();
    }

    void MakeWoodpile()
    {
        var pile = MakeSprite("FirewoodPile", "firewood_pile", GameConfig.WoodpilePos, 2);
        pile.transform.localScale = Vector3.one * GameConfig.WoodpileScale;
    }

    GameObject MakeSprite(string name, string res, Vector3 pos, int order)
    {
        var go = new GameObject(name);
        go.transform.position = pos;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = Resources.Load<Sprite>("Art/" + res);
        sr.sortingOrder = order;
        return go;
    }

    void LogWorldState()
    {
        Debug.Log("[Woodland] art background=" + (Resources.Load<Sprite>("Art/background") != null)
            + " stump=" + (Resources.Load<Sprite>("Art/stump") != null)
            + " axe=" + (Resources.Load<Sprite>("Art/axe") != null)
            + " firewood_pile=" + (Resources.Load<Sprite>("Art/firewood_pile") != null)
            + " log_stand=" + (Resources.Load<Sprite>("Art/log_stand") != null));
        Debug.Log("[Woodland] content skills=" + GameContent.Skills.Length
            + " upgrades=" + GameContent.UpgradeCount
            + " plans=" + GameContent.Plans.Length
            + " logGrades=" + GameContent.Logs.Length
            + " totalSkillCost=" + GameContent.TotalSkillCost()
            + " totalUpgradeCost=" + GameContent.TotalUpgradeCost());
    }

    void Update()
    {
        UpdateDayNight();
        if (returnToMenuRequested)
        {
            returnToMenuRequested = false;
            if (phase == Phase.Playing) ReturnToMainMenu();
            return;
        }
        if (quitRequested)
        {
            quitRequested = false;
            Debug.Log("[Woodland] exit requested");
            Application.Quit();
            return;
        }
        if (phase != Phase.Playing)
        {
            if (phase == Phase.MainMenu && Input.GetKeyDown(KeyCode.Escape))
                menuPage = MenuPage.Main;
            return;
        }

        if (toastTimer > 0f) toastTimer -= Time.deltaTime;
        if (!goldenCardVisible) HandleMenuKeys();
        if (goldenCardVisible || !string.IsNullOrEmpty(screen)) return;

        if (!shiftActive)
        {
            // No automatic starts: even after a shift closes while the window
            // is minimized/unfocused, the next shift waits for the player.
            if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.Space)) StartShift();
            return;
        }

        shiftTimeLeft -= Time.deltaTime;
        shiftElapsed += Time.deltaTime;
        if (shiftTimeLeft <= 0f)
        {
            shiftTimeLeft = 0f;
            FinishShift(false);
            return;
        }

        if (!goldenSpawned && State.day >= 3 && goldenAt > 0f && shiftElapsed >= goldenAt)
        {
            goldenSpawned = true;
            goldenVisible = true;
            goldenShowLeft = 8f;
        }
        if (goldenVisible)
        {
            goldenShowLeft -= Time.deltaTime;
            if (goldenShowLeft <= 0f) goldenVisible = false;
        }
        UpdateLuckTimers(Time.deltaTime);

        if (Input.GetKeyDown(KeyCode.Q)) TryGoodStrike();
        UpdateRespawn();
        HandleDrag();
        HandleHelper();
        UpdateShake();
    }

    // -------------------------------------------------------------------- shift lifecycle
    public void StartShift()
    {
        if (phase != Phase.Playing || shiftActive || goldenCardVisible || !string.IsNullOrEmpty(screen)) return;
        ClearLogs();
        shiftActive = true;
        shiftTimeLeft = GameContent.ShiftSeconds;
        shiftElapsed = 0f;
        shiftEarned = 0;
        shiftSplitCount = 0;
        playerHitCount = 0;
        stubbornStreak = 0;
        rhythmStreak = 0;
        rushHitsLeft = 0;
        lastHitLog = null;
        lastPlayerHitTime = -999f;
        helperTimer = 0f;
        respawnPending = false;
        qCharges = MaxQCharges();
        goldenSpawned = false;
        goldenVisible = false;
        inspirationLeft = 0f;
        ResetLuckState();
        goldenAt = State.day >= 3 ? UnityEngine.Random.Range(60f, 210f) : -1f;
        if (HasSkill(SkillId.ForestInspiration) && UnityEngine.Random.value < 0.15f)
        {
            inspirationLeft = 15f;
            Debug.Log("[Woodland] LUCK ForestInspiration proc: 15s Inspiration");
        }
        if (HasSkill(SkillId.LuckyDay) && UnityEngine.Random.value < 0.10f)
        {
            luckyDay = true;
            Debug.Log("[Woodland] LUCK LuckyDay proc: +25% coins this shift");
        }
        CreateNewLog(GameContent.PickGradeForShift(State.day), LoaderDelay() >= 0f);
        SnapDayToShift();
        string startMsg = "Смена " + State.day + " началась";
        if (inspirationLeft > 0f) startMsg += " • Лесное вдохновение!";
        if (luckyDay) startMsg += " • Удачный день!";
        SetToast(startMsg);
        Debug.Log("[Woodland] shift START n=" + State.day + " plan=" + PlanThreshold.ToString("0")
            + " seconds=" + GameContent.ShiftSeconds + " timeLeft=" + shiftTimeLeft
            + " playerDps=" + EstimatePlayerDps().ToString("0.0"));
    }

    public void StartShiftDelayed()
    {
        // Kept for UI buttons: state changes after the current OnGUI event.
        StartShift();
    }

    void ClearLogs()
    {
        for (int i = 0; i < logs.Count; i++)
            if (logs[i] != null) Destroy(logs[i].gameObject);
        logs.Clear();
        log = null;
        CurrentLog = null;
        respawnPending = false;
    }

    LogController CreateNewLog(int gradeIndex, bool placeAutomatically)
    {
        var go = new GameObject("Log");
        var created = go.AddComponent<LogController>();
        created.Init(GameConfig.LogHiddenPos, new Vector3(GameConfig.StumpX, GameConfig.LogPlacedY, 0), gradeIndex);
        logs.Add(created);
        CurrentLog = created;
        log = created;
        if (placeAutomatically) created.PlaceOnStump();
        return created;
    }

    LogController TakePileLog()
    {
        return CreateNewLog(GameContent.PickGradeForShift(State.day), false);
    }

    void ScheduleRespawnAfterSplit()
    {
        float loader = LoaderDelay();
        respawnAutoPlace = loader >= 0f;
        respawnTimer = loader >= 0f ? Mathf.Max(0.02f, loader) : 0.9f;
        respawnPending = true;
    }

    void UpdateRespawn()
    {
        if (!respawnPending) return;
        respawnTimer -= Time.deltaTime;
        if (respawnTimer > 0f) return;
        respawnPending = false;
        if (shiftActive && phase == Phase.Playing)
            CreateNewLog(GameContent.PickGradeForShift(State.day), respawnAutoPlace);
    }

    public void OnApplicationQuit()
    {
        if (phase == Phase.Playing && !shiftActive) SaveProgress();
    }

    public void OnApplicationPause(bool paused)
    {
        if (paused && phase == Phase.Playing && !shiftActive) SaveProgress();
    }

    public void OnLogSplit(LogController l)
    {
        if (!shiftActive || l == null || l != CurrentLog) return;
        int gradeIndex = l.GradeIndex;
        shiftSplitCount++;
        long payout = ComputePayout(gradeIndex);
        long luckBonus = 0;
        string luckMsg = "";
        RollSplitLuck(ref payout, ref luckBonus, ref luckMsg);
        long totalPayout = payout + luckBonus;
        long nextCoins = (long)State.coins + totalPayout;
        State.coins = (int)Math.Min(int.MaxValue, nextCoins);
        shiftEarned = (int)Math.Min(int.MaxValue, (long)shiftEarned + totalPayout);
        State.logsSplit++;
        if (HasSkill(SkillId.SecondBreath) && HasSkill(SkillId.GoodStrike) && shiftSplitCount % 20 == 0)
            qCharges = Mathf.Min(MaxQCharges(), qCharges + 1);
        if (HasSkill(SkillId.Rush)) rushHitsLeft = 2;
        stubbornStreak = 0;
        lastHitLog = null;
        CurrentLog = null;
        log = null;
        SetToast("+" + totalPayout.ToString("N0") + " монет"
            + (string.IsNullOrEmpty(luckMsg) ? "" : " • УДАЧА: " + luckMsg));
        AudioManager.I.Coin();
        Shake(0.3f, 0.28f);
        ScheduleRespawnAfterSplit();
        if (PlanReached) SetToast("+" + totalPayout.ToString("N0") + " монет • план выполнен — можно сдать смену");
        Debug.Log("[Woodland] split shift=" + State.day + " grade=" + gradeIndex + " hp=" + GameContent.Logs[gradeIndex].Hp
            + " payout=" + totalPayout + " base=" + payout + " luckBonus=" + luckBonus
            + " luckMsg=[" + luckMsg + "] plan=" + shiftEarned + "/" + PlanThreshold.ToString("0")
            + " splits=" + shiftSplitCount + " q=" + qCharges);
    }

    public bool HasSkill(SkillId id)
    {
        return State != null && State.skills != null && (int)id < State.skills.Length && State.skills[(int)id];
    }

    public float PlanThreshold
    {
        get
        {
            float p = GameContent.PlanForShift(State.day);
            return HasSkill(SkillId.ExactAccounting) ? p * 0.95f : p;
        }
    }

    void FinishShift(bool earlyHandover)
    {
        if (!shiftActive) return;
        int closedDay = State.day;
        bool planMet = PlanReached;
        int finalPlan = shiftEarned;
        float finalThreshold = PlanThreshold;
        // v2.1: no penalty for a missed plan. Every closed shift gives
        // progressively more XP: 100 × shift number. 100 XP = one level,
        // one level = 4 SP, so SP per shift grows: 4, 8, 12, 16 …
        int earnedXp = 100 * closedDay;
        int levelBefore = State.level;
        AwardXp(earnedXp);

        shiftActive = false;
        State.day++;
        if (closedDay == 30 && !State.goldenCardShown)
        {
            State.goldenCardShown = true;
            goldenCardVisible = true;
            screen = "";
        }
        int levelGain = State.level - levelBefore;
        int spGain = levelGain * 4;
        ResetAfterShift();
        SaveProgress();
        string msg = "Смена " + closedDay + (planMet ? " сдана" : " закрыта") + ": +" + earnedXp.ToString("N0") + " XP"
            + (levelGain > 0 ? " • +" + spGain + " SP" : "");
        SetToast(msg);
        Debug.Log("[Woodland] shift END n=" + closedDay + " early=" + earlyHandover + " planMet=" + planMet
            + " plan=" + finalPlan + "/" + finalThreshold.ToString("0") + " xp=" + earnedXp
            + " level=" + State.level + " sp=" + State.skillPoints + " levelGain=" + levelGain
            + " spGain=" + spGain + " nextDay=" + State.day
            + " golden=" + goldenCardVisible);
    }

    void ResetAfterShift()
    {
        shiftTimeLeft = GameContent.ShiftSeconds;
        shiftElapsed = 0f;
        shiftEarned = 0;
        shiftSplitCount = 0;
        playerHitCount = 0;
        stubbornStreak = 0;
        rhythmStreak = 0;
        rushHitsLeft = 0;
        lastHitLog = null;
        lastPlayerHitTime = -999f;
        helperTimer = 0f;
        respawnPending = false;
        qCharges = 0;
        goldenVisible = false;
        goldenSpawned = false;
        goldenAt = -1f;
        inspirationLeft = 0f;
        ResetLuckState();
        ClearLogs();
    }

    void AwardXp(int amount)
    {
        if (amount <= 0) return;
        State.xp += amount;
        bool leveled = false;
        while (true)
        {
            int need = State.XpToNext;
            if (need <= 0 || State.xp < need) break;
            State.xp -= need;
            State.level++;
            State.skillPoints += 4;
            leveled = true;
        }
        if (leveled && AudioManager.I != null) AudioManager.I.LevelUp();
    }

    // -------------------------------------------------------------------- actions
    void HandleDrag()
    {
        if (!shiftActive || respawnPending || IsModalOpen || (axe != null && axe.IsHeld)) return;
        var mw = MouseWorld();
        if (Input.GetMouseButtonDown(0)) HandlePointerDown(mw);
        if (Input.GetMouseButton(0) && CurrentLog != null) CurrentLog.Drag(mw);
        if (Input.GetMouseButtonUp(0) && CurrentLog != null) CurrentLog.EndDrag(mw);
    }

    void HandlePointerDown(Vector3 mw)
    {
        if (CurrentLog != null && CurrentLog.IsPlaced) return;
        if (CurrentLog != null && (CurrentLog.IsFalling || CurrentLog.state == LogController.State.Dragging
            || CurrentLog.state == LogController.State.Split)) return;
        LogController picked = null;
        for (int i = logs.Count - 1; i >= 0; i--)
        {
            var candidate = logs[i];
            if (candidate != null && candidate.CanGrab(mw)) { picked = candidate; break; }
        }
        if (picked != null)
        {
            CurrentLog = picked;
            log = picked;
            picked.BeginDrag(mw);
        }
        else if (GameConfig.WoodpilePickArea.Contains(new Vector2(mw.x, mw.y)))
        {
            var pulled = TakePileLog();
            pulled.BeginPull(mw);
        }
    }

    Vector3 MouseWorld()
    {
        var p = Camera.main.ScreenToWorldPoint(Input.mousePosition);
        p.z = 0;
        return p;
    }

    public float EffectiveAimBonus => 0f;
    public float EffectivePowerMult => Mathf.Pow(1.29f, SkillRank(UpgradeChain.Axe));

    public void ResolveSwing(float power, bool aim)
    {
        if (!shiftActive || CurrentLog == null || !CurrentLog.IsPlaced) return;
        AudioManager.I.Hit();
        float dmg = ComputePlayerHitDamage(aim);
        bool split = CurrentLog.ApplyDamage(dmg);
        RollHitLuck();
        if (!split)
        {
            if (!aim) SetToast("Краем лезвия — половина урона");
            Shake(0.12f, 0.15f);
        }
    }

    public void OnPlayerMiss()
    {
        stubbornStreak = 0;
        rhythmStreak = 0;
        lastPlayerHitTime = -999f;
    }

    void TryGoodStrike()
    {
        if (!shiftActive || IsModalOpen || !HasSkill(SkillId.GoodStrike)) return;
        if (qCharges <= 0 || CurrentLog == null || !CurrentLog.IsPlaced) return;
        qCharges--;
        Debug.Log("[Woodland] GOOD STRIKE shift=" + State.day + " chargesLeft=" + qCharges);
        CurrentLog.ForceSplit();
        Shake(0.22f, 0.22f);
    }

    // -------------------------------------------------------------------- calculations
    float PermanentDamageMult()
    {
        float m = 1f;
        if (HasSkill(SkillId.ExactSwing)) m *= 1.05f;
        if (HasSkill(SkillId.FirmGrip)) m *= 1.05f;
        if (HasSkill(SkillId.Strongman)) m *= 1.15f;
        return m;
    }

    float CritMultiplier()
    {
        float m = 1.25f;
        if (HasSkill(SkillId.TrueHand)) m += 0.25f;
        if (HasSkill(SkillId.KeenEye)) m += 0.5f;
        if (HasSkill(SkillId.ForestLegend)) m += 1.0f;
        return m;
    }

    float BasePlayerDamage()
    {
        float d = 8f * Mathf.Pow(1.29f, SkillRank(UpgradeChain.Axe)) * PermanentDamageMult();
        if (HasSkill(SkillId.StrongGrip)) d *= 1f + 0.02f * Mathf.Min(10, shiftSplitCount);
        if (spiritLeft > 0f) d *= 1.35f; // «Крепкий дух» — и игроку, и помощникам
        return d;
    }

    float ComputePlayerHitDamage(bool accurate)
    {
        playerHitCount++;
        float d = BasePlayerDamage();

        if (HasSkill(SkillId.StubbornHit))
        {
            if (lastHitLog == CurrentLog) stubbornStreak++;
            else stubbornStreak = 0;
            d *= 1f + 0.01f * Mathf.Min(10, stubbornStreak);
        }
        if (HasSkill(SkillId.WorkRhythm))
        {
            if (Time.time - lastPlayerHitTime <= 1.5f) rhythmStreak++;
            else rhythmStreak = 0;
            d *= 1f + 0.01f * Mathf.Min(10, rhythmStreak / 5);
        }
        lastHitLog = CurrentLog;
        lastPlayerHitTime = Time.time;

        if (!accurate) d *= 0.5f;
        if (luckyStrikeHits > 0) { d *= 3f; luckyStrikeHits--; }
        if (fireLeft > 0f) d *= 1.5f;
        if (powerRushLeft > 0f) d *= 2f;
        if (bigLuckLeft > 0f) d *= 2f;
        int critStep = HasSkill(SkillId.Splitter) ? 4 : 5;
        bool isCrit = playerHitCount % critStep == 0;
        if (guaranteedCritHits > 0) { isCrit = true; guaranteedCritHits--; }
        if (isCrit) d *= CritMultiplier();
        if (playerHitCount % 10 == 0 && HasSkill(SkillId.MasterStrike)) d *= 3f;
        if (rushHitsLeft > 0 && HasSkill(SkillId.Rush)) { d *= 1.2f; rushHitsLeft--; }
        if (playerHitCount <= 5 && HasSkill(SkillId.WarmTea)) d *= 1.2f;
        return d;
    }

    void RollHitLuck()
    {
        if (HasSkill(SkillId.SecondChance) && UnityEngine.Random.value < 0.05f)
        {
            luckyStrikeHits = 1;
            SetToast("УДАЧА: следующий удар ×3");
            Debug.Log("[Woodland] LUCK SecondChance proc: next hit x3");
        }
    }

    void RollSplitLuck(ref long payout, ref long extra, ref string msg)
    {
        if (HasSkill(SkillId.LuckyChip) && UnityEngine.Random.value < 0.08f)
        {
            payout = (long)Math.Round(payout * 1.5);
            AppendLuckMsg(ref msg, "+50% монет за полено");
        }
        if (HasSkill(SkillId.DoubleKush) && UnityEngine.Random.value < 0.05f)
        {
            payout *= 2;
            AppendLuckMsg(ref msg, "двойной куш ×2");
        }
        if (HasSkill(SkillId.SuddenHeat) && UnityEngine.Random.value < 0.06f)
        {
            fireLeft = Mathf.Max(fireLeft, 8f);
            AppendLuckMsg(ref msg, "жар: урон +50% на 8 с");
        }
        if (HasSkill(SkillId.QuickCatch) && UnityEngine.Random.value < 0.07f)
        {
            speedLuckLeft = Mathf.Max(speedLuckLeft, 6f);
            AppendLuckMsg(ref msg, "подхват: скорость +25% на 6 с");
        }
        if (HasSkill(SkillId.GoldFever) && UnityEngine.Random.value < 0.05f)
        {
            goldRushLeft = Mathf.Max(goldRushLeft, 8f);
            AppendLuckMsg(ref msg, "лихорадка: монеты +50% на 8 с");
        }
        if (HasSkill(SkillId.StrongSpirit) && UnityEngine.Random.value < 0.05f)
        {
            spiritLeft = Mathf.Max(spiritLeft, 10f);
            AppendLuckMsg(ref msg, "крепкий дух: урон +35% на 10 с");
        }
        if (HasSkill(SkillId.LuckyCut) && UnityEngine.Random.value < 0.04f)
        {
            extra += Mathf.RoundToInt(PlanThreshold * 0.08f);
            AppendLuckMsg(ref msg, "удачный обрез: +8% плана");
        }
        if (HasSkill(SkillId.HeroicSurge) && UnityEngine.Random.value < 0.05f)
        {
            powerRushLeft = Mathf.Max(powerRushLeft, 8f);
            AppendLuckMsg(ref msg, "порыв: урон ×2 на 8 с");
        }
        if (HasSkill(SkillId.ForestGuardian) && UnityEngine.Random.value < 0.05f)
        {
            guardianSpeedLeft = Mathf.Max(guardianSpeedLeft, 10f);
            AppendLuckMsg(ref msg, "оберег: скорость +30% на 10 с");
        }
        if (HasSkill(SkillId.BirchJuice) && UnityEngine.Random.value < 0.04f)
        {
            juiceLeft = Mathf.Max(juiceLeft, 10f);
            AppendLuckMsg(ref msg, "сок: скорость и монеты +25% на 10 с");
        }
        if (HasSkill(SkillId.KnotStorm) && UnityEngine.Random.value < 0.04f)
        {
            guaranteedCritHits = Mathf.Max(guaranteedCritHits, 3);
            AppendLuckMsg(ref msg, "гроза: 3 крита подряд");
        }
        if (HasSkill(SkillId.LuckyOmen) && UnityEngine.Random.value < 0.03f)
        {
            bigLuckLeft = Mathf.Max(bigLuckLeft, 12f);
            AppendLuckMsg(ref msg, "примета: урон и монеты ×2 на 12 с");
        }
        if (!string.IsNullOrEmpty(msg))
            Debug.Log("[Woodland] LUCK split proc: " + msg);
    }

    static void AppendLuckMsg(ref string msg, string add)
    {
        if (string.IsNullOrEmpty(msg)) msg = add;
        else msg += "; " + add;
    }

    void UpdateLuckTimers(float dt)
    {
        if (inspirationLeft > 0f) inspirationLeft -= dt;
        if (fireLeft > 0f) fireLeft -= dt;
        if (speedLuckLeft > 0f) speedLuckLeft -= dt;
        if (goldRushLeft > 0f) goldRushLeft -= dt;
        if (spiritLeft > 0f) spiritLeft -= dt;
        if (powerRushLeft > 0f) powerRushLeft -= dt;
        if (guardianSpeedLeft > 0f) guardianSpeedLeft -= dt;
        if (juiceLeft > 0f) juiceLeft -= dt;
        if (bigLuckLeft > 0f) bigLuckLeft -= dt;
    }

    void ResetLuckState()
    {
        fireLeft = speedLuckLeft = goldRushLeft = spiritLeft = 0f;
        powerRushLeft = guardianSpeedLeft = juiceLeft = bigLuckLeft = 0f;
        luckyStrikeHits = 0;
        guaranteedCritHits = 0;
        luckyDay = false;
    }

    int MaxQCharges()
    {
        if (!HasSkill(SkillId.GoodStrike)) return 0;
        int charges = 1;
        if (HasSkill(SkillId.SecondCharge)) charges++;
        if (HasSkill(SkillId.MasterCharge)) charges++;
        if (HasSkill(SkillId.ForestLegend)) charges++;
        if (HasSkill(SkillId.ArtelStyle)) charges++;
        return charges;
    }

    float CoinSkillMultiplier()
    {
        float m = 1f;
        if (HasSkill(SkillId.ThriftyOwner)) m *= 1.05f;
        if (HasSkill(SkillId.SmallProfit)) m *= 1.04f;
        if (HasSkill(SkillId.EarlyAdvance)) m *= 1.03f;
        if (HasSkill(SkillId.TradingGrip)) m *= 1.07f;
        if (HasSkill(SkillId.GuildBonus)) m *= 1.07f;
        if (HasSkill(SkillId.PersonalBuyer)) m *= 1.08f;
        if (HasSkill(SkillId.FirmPrice)) m *= 1.05f;
        if (HasSkill(SkillId.StandingOrder)) m *= 1.06f;
        return m;
    }

    long ComputePayout(int gradeIndex)
    {
        double p = GameContent.Logs[gradeIndex].Reward;
        p *= Math.Pow(1.12, SkillRank(UpgradeChain.Office));
        p *= CoinSkillMultiplier();
        if (gradeIndex >= 6 && HasSkill(SkillId.GradeAccounting)) p *= 1.20;
        if (shiftSplitCount % 10 == 0 && HasSkill(SkillId.GuildOrder)) p *= 2.0;
        if (shiftSplitCount % 20 == 0 && HasSkill(SkillId.Frugality)) p *= 1.5;
        if (shiftElapsed < 60f && HasSkill(SkillId.MorningRate)) p *= 1.10;
        if (inspirationLeft > 0f) p *= 1.25;
        if (goldRushLeft > 0f) p *= 1.5;
        if (juiceLeft > 0f) p *= 1.25;
        if (bigLuckLeft > 0f) p *= 2.0;
        if (luckyDay) p *= 1.25;
        return (long)Math.Round(p);
    }

    int ApprenticeCount()
    {
        // Apprentice-related ranks hire what they describe without requiring
        // cheaper ranks first. Rank 4 (the second apprentice) makes the crew 2.
        bool any = false;
        for (int i = 2; i <= 12; i++)
        {
            if (i == 10) continue; // loader-only upgrade
            if (HasUpgrade(UpgradeChain.Crew, i)) { any = true; break; }
        }
        if (!any) return 0;
        return HasUpgrade(UpgradeChain.Crew, 4) ? 2 : 1;
    }

    float ApprenticeShare()
    {
        if (ApprenticeCount() <= 0) return 0f;
        float share = 0.30f;
        if (HasUpgrade(UpgradeChain.Crew, 3)) share += 0.10f; // Умелый подмастерье
        if (HasUpgrade(UpgradeChain.Crew, 6)) share += 0.15f; // Закалённый подмастерье
        if (HasUpgrade(UpgradeChain.Crew, 8)) share += 0.15f; // Старший подмастерье
        if (HasUpgrade(UpgradeChain.Crew, 11)) share += 0.20f; // Поточная линия
        if (HasUpgrade(UpgradeChain.Crew, 12)) share += 0.10f; // Лесоповальная артель
        return Mathf.Min(1.0f, share);
    }

    static float BestLoaderDelay(float current, float candidate)
    {
        return current < 0f ? candidate : Mathf.Min(current, candidate);
    }

    float LoaderDelay()
    {
        float d = -1f;
        if (HasUpgrade(UpgradeChain.Crew, 0)) d = BestLoaderDelay(d, 0.70f);
        if (HasUpgrade(UpgradeChain.Crew, 1)) d = BestLoaderDelay(d, 0.45f);
        if (HasUpgrade(UpgradeChain.Crew, 10)) d = BestLoaderDelay(d, 0.20f);
        if (HasUpgrade(UpgradeChain.Crew, 11)) d = BestLoaderDelay(d, 0.10f);
        if (HasUpgrade(UpgradeChain.Crew, 12)) d = BestLoaderDelay(d, 0.05f);
        if (d < 0f) return -1f;
        if (HasSkill(SkillId.Fitting)) d -= 0.05f;
        return Mathf.Max(0f, d);
    }

    float HelperInterval()
    {
        if (ApprenticeCount() <= 0) return 0f;
        float interval = 1.0f;
        if (HasUpgrade(UpgradeChain.Crew, 5)) interval *= 0.90f; // Торопливый подмастерье
        if (HasUpgrade(UpgradeChain.Crew, 7)) interval *= 0.90f; // Бригадир
        if (HasUpgrade(UpgradeChain.Crew, 9)) interval *= 0.90f; // Спаянная бригада
        if (HasUpgrade(UpgradeChain.Crew, 12)) interval *= 0.80f; // Лесоповальная артель
        if (HasSkill(SkillId.SkilledHands)) interval *= 0.95f;
        if (HasSkill(SkillId.QuickBeat)) interval *= 0.96f;
        if (HasSkill(SkillId.CrewContract)) interval *= 0.92f;
        if (HasSkill(SkillId.CohesiveBrigade)) interval *= 0.85f;
        if (shiftElapsed < 30f && HasSkill(SkillId.EarlySpirit)) interval *= 0.85f;
        if (inspirationLeft > 0f) interval /= 1.15f;
        if (speedLuckLeft > 0f) interval /= 1.25f;
        if (guardianSpeedLeft > 0f) interval /= 1.30f;
        if (juiceLeft > 0f) interval /= 1.25f;
        return interval;
    }

    float HelperDamageMult()
    {
        float m = 1f;
        if (HasSkill(SkillId.Mentor)) m *= 1.10f;
        if (HasSkill(SkillId.FriendlyCrew)) m *= 1.08f;
        if (HasSkill(SkillId.Dexterity)) m *= 1.15f;
        if (HasSkill(SkillId.SmoothWork)) m *= 1.20f;
        if (HasSkill(SkillId.ArtelStyle)) m *= 1.40f;
        return m;
    }

    float HelperHitDamage()
    {
        return BasePlayerDamage() * ApprenticeCount() * ApprenticeShare() * HelperDamageMult();
    }

    void HandleHelper()
    {
        int count = ApprenticeCount();
        if (count <= 0 || CurrentLog == null || !CurrentLog.IsPlaced) return;
        float interval = HelperInterval();
        if (interval <= 0f) return;
        helperTimer += Time.deltaTime;
        int guard = 0;
        while (helperTimer >= interval && guard++ < 4)
        {
            helperTimer -= interval;
            if (CurrentLog == null || !CurrentLog.IsPlaced || !shiftActive) break;
            float dmg = HelperHitDamage();
            bool split = CurrentLog.ApplyDamage(dmg);
            if (split) break;
        }
    }

    public float EstimatePlayerDps()
    {
        float speed = PlayerSwingSpeed;
        float baseDmg = BasePlayerDamage();
        float avgCrit = CritMultiplier() / (HasSkill(SkillId.Splitter) ? 4f : 5f);
        avgCrit -= 1f / (HasSkill(SkillId.Splitter) ? 4f : 5f);
        avgCrit += 1f;
        return baseDmg * avgCrit * speed / 0.5f;
    }

    void ClaimGoldenLog()
    {
        if (!shiftActive || !goldenVisible) return;
        goldenVisible = false;
        int grade = GameContent.GradeForShift(State.day);
        long payout = ComputePayout(grade);
        State.coins = (int)Math.Min(int.MaxValue, (long)State.coins + payout);
        shiftEarned = (int)Math.Min(int.MaxValue, (long)shiftEarned + payout);
        inspirationLeft = 10f;
        AudioManager.I.Coin();
        SetToast("Золотое полено: +" + payout.ToString("N0") + " монет • Вдохновение 10 с");
        Debug.Log("[Woodland] GOLDEN LOG claimed shift=" + State.day + " payout=" + payout
            + " plan=" + shiftEarned + "/" + PlanThreshold.ToString("0"));
    }

    // -------------------------------------------------------------------- UI glue
    public void Shake(float mag, float dur)
    {
        shakeMag = Mathf.Max(shakeMag, mag);
        shakeTimer = Mathf.Max(shakeTimer, dur);
    }

    void UpdateShake()
    {
        if (Camera.main == null) return;
        if (shakeTimer > 0f)
        {
            shakeTimer -= Time.deltaTime;
            Camera.main.transform.position = camBase + (Vector3)(UnityEngine.Random.insideUnitCircle * shakeMag);
        }
        else Camera.main.transform.position = camBase;
    }

    void HandleMenuKeys()
    {
        if (Input.GetKeyDown(KeyCode.B)) { PutAxeDown(); Toggle("shop"); }
        if (Input.GetKeyDown(KeyCode.N)) { PutAxeDown(); Toggle("skills"); }
        if (Input.GetKeyDown(KeyCode.H)) { PutAxeDown(); Toggle("help"); }
        if (Input.GetKeyDown(KeyCode.Escape) && !string.IsNullOrEmpty(screen)) screen = "";
    }

    void PutAxeDown()
    {
        if (axe != null && axe.IsHeld) axe.PutDown();
    }

    void Toggle(string s) => screen = (screen == s) ? "" : s;

    public void SetToast(string t) { toast = t; toastTimer = 3.5f; }

    public void ShutdownForMenu()
    {
        if (axe != null) axe.PutDown();
        StopAllCoroutines();
        ClearLogs();
        screen = "";
        toast = "";
        toastTimer = 0f;
        goldenCardVisible = false;
        shiftActive = false;
    }
}

public enum UpgradeChain { Axe = 0, Handle = 1, Crew = 2, Office = 3 }
