using UnityEngine;

// Main menu, progress save/continue and player settings.
public partial class GameManager
{
    public enum Phase { MainMenu, Playing }
    public enum MenuPage { Main, Settings, ConfirmNew }

    public Phase phase { get; private set; } = Phase.MainMenu;
    public MenuPage menuPage { get; private set; } = MenuPage.Main;
    public GameSettings Settings { get; private set; }
    bool hasSave;
    public bool HasSave => hasSave;
    bool returnToMenuRequested;
    bool quitRequested;

    // ------------------------------------------------------------------ settings
    public void ApplyVideoSettings(bool persist)
    {
        if (Settings == null) return;
        if (Settings.borderless)
        {
            Screen.SetResolution(Display.main.systemWidth, Display.main.systemHeight, FullScreenMode.FullScreenWindow);
        }
        else
        {
            Screen.SetResolution(Mathf.Clamp(Settings.width, 960, Display.main.systemWidth),
                                 Mathf.Clamp(Settings.height, 540, Display.main.systemHeight),
                                 FullScreenMode.Windowed);
        }
        QualitySettings.vSyncCount = Settings.vsync ? 1 : 0;
        if (persist) SettingsSystem.Save(Settings);
    }

    public void ApplyAudioSettings()
    {
        if (Settings == null) return;
        if (AudioManager.I != null)
            AudioManager.I.ApplyVolumes(Settings.masterVolume, Settings.musicVolume, Settings.effectsVolume, Settings.playerMusicVolume);
    }

    // ------------------------------------------------------------------ progress
    /// <summary>
    /// Saves only between shifts. An unfinished shift is intentionally not
    /// committed: quitting in the middle of it forfeits the current attempt.
    /// </summary>
    public void SaveProgress()
    {
        if (phase != Phase.Playing || State == null) return;
        if (shiftActive) return;
        SaveSystem.Save(State);
        hasSave = true;
    }

    void BeginPlayingSession(bool fresh)
    {
        StopAllCoroutines();
        if (axe != null) axe.PutDown();
        screen = "";
        toast = "";
        toastTimer = 0f;
        goldenCardVisible = false;
        suspendedShift = false;
        menuPage = MenuPage.Main;
        shiftActive = false;
        shiftTimeLeft = GameContent.ShiftSeconds;
        shiftElapsed = 0f;
        shiftEarned = 0;
        shiftSplitCount = 0;
        playerHitCount = 0;
        stubbornStreak = 0;
        rhythmStreak = 0;
        rushHitsLeft = 0;
        qCharges = 0;
        helperTimer = 0f;
        respawnPending = false;
        lastHitLog = null;
        lastPlayerHitTime = -999f;
        ClearLogs();
        ResetLuckState();
        phase = Phase.Playing;
        SnapDayToShift();
        SaveProgress();
        Debug.Log("[Woodland] session=" + (fresh ? "new" : "continue") + " day=" + State.day
            + " level=" + State.level + " sp=" + State.skillPoints + " coins=" + State.coins
            + " shiftReady=True hasSave=" + hasSave);
    }

    public void ContinueGame()
    {
        if (suspendedShift)
        {
            suspendedShift = false;
            phase = Phase.Playing;
            menuPage = MenuPage.Main;
            GUIUtility.hotControl = 0;
            GUIUtility.keyboardControl = 0;
            Debug.Log("[Woodland] resumed suspended shift day=" + State.day
                + " shiftTimeLeft=" + shiftTimeLeft.ToString("0.0"));
            return;
        }
        State = SaveSystem.Load();
        hasSave = SaveSystem.HasSave;
        BeginPlayingSession(false);
    }

    public void StartNewGame()
    {
        // Only progress is erased. Window/volume preferences stay in woodland_settings.json.
        SaveSystem.DeleteSave();
        State = PlayerState.Default();
        hasSave = false;
        BeginPlayingSession(true);
    }

    public void ReturnToMainMenu()
    {
        if (phase == Phase.Playing)
        {
            if (shiftActive)
            {
                // v2.1: the main menu can be opened even in the middle of a
                // shift. The active shift stays in memory and Continue resumes
                // it exactly where it was left.
                suspendedShift = true;
                PutAxeDown();
                screen = "";
                toast = "";
                toastTimer = 0f;
                phase = Phase.MainMenu;
                menuPage = MenuPage.Main;
                hasSave = SaveSystem.HasSave;
                GUIUtility.hotControl = 0;
                GUIUtility.keyboardControl = 0;
                Debug.Log("[Woodland] returned to menu; shift suspended day=" + State.day
                    + " shiftTimeLeft=" + shiftTimeLeft.ToString("0.0"));
                return;
            }
            else SaveProgress();
        }
        ShutdownForMenu();
        phase = Phase.MainMenu;
        menuPage = MenuPage.Main;
        hasSave = SaveSystem.HasSave;
        GUIUtility.hotControl = 0;
        GUIUtility.keyboardControl = 0;
        SnapDayToShift();
        Debug.Log("[Woodland] returned to menu hasSave=" + hasSave + " day=" + State.day);
    }

    public void DismissGoldenCard()
    {
        goldenCardVisible = false;
        SaveProgress();
        SetToast("Вольная делянка: можно продолжать");
    }
}
