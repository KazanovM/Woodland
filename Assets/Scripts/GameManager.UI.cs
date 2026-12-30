using UnityEngine;

// Hand-drawn HUD/menu skin: walnut, carved light wood, forged studs and gold.
// The layout is authored at 960x540 virtual pixels and scales from window height.
public partial class GameManager
{
    Texture2D uiPanel, uiPanelSoft, uiButton, uiButtonHover, uiButtonActive;
    Texture2D uiBarBg, uiBarFill, uiCoin, uiLeaf;
    GUIStyle stLabel, stTitle, stHint, stNumber, stToast, stPanel, stSoft, stButton, stMenuTitle, stHudText, stHudValue, stHudButton;
    GUIStyle stGameTitle, stGameTitleShadow, stSubtitle, stMenuButton, stButtonOn, stSection, stDialogTitle;
    GUIStyle stCenterSmall, stCenterTiny, stCenterValue, stDialogText, stHudTiny;
    bool uiBuilt;
    float uiScale = 1f, uiW = 960f, uiH = 540f;

    static readonly Color32 Cream = new Color32(245, 231, 203, 255);
    static readonly Color32 Pale = new Color32(205, 184, 145, 255);
    static readonly Color32 Gold = new Color32(248, 207, 115, 255);
    static readonly Color32 Bright = new Color32(255, 239, 184, 255);
    static readonly Color32 Ink = new Color32(44, 31, 20, 255);
    static readonly Color32 Leaf = new Color32(180, 210, 125, 255);

    void InitUI()
    {
        if (uiBuilt) return;
        uiBuilt = true;
        uiPanel = Resources.Load<Texture2D>("UI/ui_panel");
        uiPanelSoft = Resources.Load<Texture2D>("UI/ui_panel_soft");
        uiButton = Resources.Load<Texture2D>("UI/ui_button");
        uiButtonHover = Resources.Load<Texture2D>("UI/ui_button_hover");
        uiButtonActive = Resources.Load<Texture2D>("UI/ui_button_active");
        uiBarBg = Resources.Load<Texture2D>("UI/ui_bar_bg");
        uiBarFill = Resources.Load<Texture2D>("UI/ui_bar_fill");
        uiCoin = Resources.Load<Texture2D>("UI/ui_coin");
        uiLeaf = Resources.Load<Texture2D>("UI/ui_leaf");

        var body = Font.CreateDynamicFontFromOSFont(new[] { "Segoe UI", "Tahoma", "Arial" }, 18);
        var display = Font.CreateDynamicFontFromOSFont(new[] { "Georgia", "Palatino Linotype", "Times New Roman" }, 22);

        stLabel = NewStyle(body, 17, Cream, TextAnchor.MiddleLeft);
        stLabel.wordWrap = true;
        stTitle = NewStyle(body, 19, Cream, TextAnchor.MiddleLeft);
        stTitle.fontStyle = FontStyle.Bold;
        stHint = NewStyle(body, 14, Pale, TextAnchor.UpperLeft);
        stHint.wordWrap = true;
        stNumber = NewStyle(display, 20, Gold, TextAnchor.MiddleLeft);
        stNumber.fontStyle = FontStyle.Bold;
        stHudText = NewStyle(body, 13, Pale, TextAnchor.MiddleLeft);
        stHudText.fontStyle = FontStyle.Bold;
        stHudValue = NewStyle(body, 14, Cream, TextAnchor.MiddleLeft);
        stHudValue.fontStyle = FontStyle.Bold;
        stHudTiny = NewStyle(body, 12, Pale, TextAnchor.MiddleLeft);
        stMenuTitle = NewStyle(display, 26, Gold, TextAnchor.MiddleLeft);
        stMenuTitle.fontStyle = FontStyle.Bold;

        stPanel = PanelStyle(uiPanel, new RectOffset(12, 12, 12, 12));
        stPanel.padding = new RectOffset(22, 22, 18, 18);
        stPanel.font = body; stPanel.fontSize = 18;
        stSoft = PanelStyle(uiPanelSoft, new RectOffset(10, 10, 10, 10));

        stToast = PanelStyle(uiPanelSoft, new RectOffset(10, 10, 10, 10));
        stToast.alignment = TextAnchor.MiddleCenter;
        stToast.font = body; stToast.fontSize = 16; stToast.fontStyle = FontStyle.Bold;
        stToast.normal.textColor = Gold;
        stToast.padding = new RectOffset(16, 16, 6, 6);
        stToast.wordWrap = false;

        stButton = NewStyle(body, 17, Cream, TextAnchor.MiddleCenter);
        stButton.fontStyle = FontStyle.Bold;
        stButton.normal.background = uiButton;
        stButton.hover.background = uiButtonHover;
        stButton.active.background = uiButtonActive;
        stButton.focused.background = uiButtonHover;
        stButton.onNormal.background = uiButton;
        stButton.onHover.background = uiButtonHover;
        stButton.onActive.background = uiButtonActive;
        stButton.onFocused.background = uiButtonHover;
        stButton.onNormal.textColor = Cream;
        stButton.onHover.textColor = Color.white;
        stButton.onActive.textColor = Gold;
        stButton.onFocused.textColor = Cream;
        stButton.hover.textColor = Color.white;
        stButton.active.textColor = Gold;
        stButton.focused.textColor = Cream;
        stButton.border = new RectOffset(11, 11, 11, 11);
        stButton.padding = new RectOffset(14, 14, 8, 9);
        stButton.margin = new RectOffset(3, 3, 3, 3);
        stButton.fixedHeight = 38f;
        stButton.clipping = TextClipping.Clip;
        stButton.wordWrap = false;

        stHudButton = new GUIStyle(stButton);
        stHudButton.fontSize = 14;
        stHudButton.fixedHeight = 38f;
        stHudButton.padding = new RectOffset(6, 6, 7, 8);

        stGameTitle = NewStyle(display, 68, Gold, TextAnchor.MiddleCenter);
        stGameTitle.fontStyle = FontStyle.Bold;
        stGameTitleShadow = new GUIStyle(stGameTitle);
        stGameTitleShadow.normal.textColor = new Color(0.09f, 0.06f, 0.04f, 0.9f);
        stSubtitle = NewStyle(body, 14, Cream, TextAnchor.MiddleCenter);
        stSubtitle.fontStyle = FontStyle.Bold;
        stSection = NewStyle(display, 18, Gold, TextAnchor.MiddleLeft);
        stSection.fontStyle = FontStyle.Bold;
        stDialogTitle = NewStyle(display, 27, Gold, TextAnchor.MiddleCenter);
        stDialogTitle.fontStyle = FontStyle.Bold;
        stCenterSmall = NewStyle(body, 13, new Color32(249, 234, 198, 255), TextAnchor.MiddleCenter);
        stCenterSmall.fontStyle = FontStyle.Bold;
        stCenterTiny = NewStyle(body, 11, new Color32(180, 164, 132, 210), TextAnchor.MiddleCenter);
        stCenterValue = NewStyle(body, 16, Cream, TextAnchor.MiddleCenter);
        stCenterValue.fontStyle = FontStyle.Bold;
        stDialogText = NewStyle(body, 16, Cream, TextAnchor.UpperCenter);
        stDialogText.wordWrap = true;
        stMenuButton = new GUIStyle(stButton);
        stMenuButton.fontSize = 21;
        stMenuButton.fixedHeight = 48f;
        stButtonOn = new GUIStyle(stButton);
        stButtonOn.normal.background = uiButtonActive;
        stButtonOn.hover.background = uiButtonActive;
        stButtonOn.active.background = uiButtonActive;
        stButtonOn.focused.background = uiButtonActive;
        stButtonOn.normal.textColor = Gold;
        stButtonOn.hover.textColor = Gold;
        stButtonOn.active.textColor = Gold;

        InitCatalogUI();
    }

    GUIStyle NewStyle(Font f, int size, Color c, TextAnchor anchor)
    {
        var s = new GUIStyle();
        s.font = f; s.fontSize = size; s.alignment = anchor;
        s.normal.textColor = c;
        s.hover.textColor = c;
        s.active.textColor = c;
        s.focused.textColor = c;
        s.richText = true;
        s.wordWrap = false;
        return s;
    }

    GUIStyle PanelStyle(Texture2D tex, RectOffset border)
    {
        var s = new GUIStyle();
        s.normal.background = tex;
        s.border = border;
        s.padding = new RectOffset(12, 12, 10, 10);
        s.font = stLabel != null ? stLabel.font : null;
        s.fontSize = 16;
        s.normal.textColor = Cream;
        s.wordWrap = true;
        s.alignment = TextAnchor.UpperLeft;
        return s;
    }

    void OnGUI()
    {
        InitUI();
        uiScale = Mathf.Max(0.5f, Screen.height / 540f);
        uiW = Screen.width / uiScale;
        uiH = Screen.height / uiScale;
        GUI.matrix = Matrix4x4.TRS(Vector3.zero, Quaternion.identity, new Vector3(uiScale, uiScale, 1f));
        GUI.skin.label = stLabel;
        GUI.skin.button = stButton;
        GUI.skin.box = stPanel;

        if (phase == Phase.MainMenu)
        {
            DrawMainMenuBackdrop();
            if (menuPage == MenuPage.Main) DrawMainMenuPanel();
            else if (menuPage == MenuPage.Settings) { DrawDim(); DrawSettings(); }
            else if (menuPage == MenuPage.ConfirmNew) { DrawDim(); DrawConfirmNewGame(); }
            GUI.matrix = Matrix4x4.identity;
            return;
        }

        DrawDayNightOverlay();
        DrawAmbientSpeech();
        DrawHud();
        if (goldenCardVisible)
        {
            DrawDim();
            DrawGoldenCard();
            GUI.matrix = Matrix4x4.identity;
            return;
        }
        if (!string.IsNullOrEmpty(screen))
        {
            DrawDim();
            if (screen == "shop") DrawShop();
            else if (screen == "skills") DrawSkills();
            else if (screen == "help") DrawHelp();
        }
        GUI.matrix = Matrix4x4.identity;
    }

    static string ShortNumber(float value)
    {
        if (value >= 1000000f) return (value / 1000000f).ToString("0.#") + "M";
        if (value >= 1000f) return (value / 1000f).ToString("0.#") + "k";
        return Mathf.RoundToInt(value).ToString();
    }

    static string FormatClock(float seconds)
    {
        seconds = Mathf.Max(0f, seconds);
        int s = Mathf.CeilToInt(seconds);
        return (s / 60) + ":" + (s % 60).ToString("00");
    }

    void DrawHud()
    {
        // ----- walnut status plaque (top-left)
        GUI.Box(new Rect(14, 12, 336, 98), GUIContent.none, stSoft);
        if (uiCoin != null) GUI.DrawTexture(new Rect(25, 22, 24, 24), uiCoin, ScaleMode.ScaleToFit, true);
        GUI.Label(new Rect(54, 17, 130, 30), State.coins.ToString("N0"), stNumber);
        GUI.Label(new Rect(190, 22, 60, 24), "SP " + State.skillPoints, stHudValue);
        GUI.Label(new Rect(256, 22, 80, 24), "УР. " + State.level, stHudValue);
        string shiftLabel = State.day <= GameContent.ShiftCount
            ? "СМЕНА " + State.day + "/" + GameContent.ShiftCount
            : "СМЕНА " + State.day;
        GUI.Label(new Rect(27, 51, 112, 21), shiftLabel, stHudText);
        GUI.Label(new Rect(139, 51, 156, 21),
            "ПЛАН " + ShortNumber(shiftEarned) + "/" + ShortNumber(PlanThreshold), stHudText);
        GUI.Label(new Rect(288, 51, 52, 21), shiftActive ? FormatClock(shiftTimeLeft) : "—", stHudText);
        float xpFrac = State.XpToNext > 0 ? State.xp / (float)State.XpToNext : 1f;
        DrawBar(new Rect(27, 82, 308, 9), xpFrac, Leaf);

        // ----- small instruction plaque (top-right)
        GUI.Box(new Rect(uiW - 318, 12, 304, 98), GUIContent.none, stSoft);
        GUI.Label(new Rect(uiW - 304, 17, 282, 88),
            "B — лавка, N — навыки, H — помощь.\nПробел / Enter — начать смену.\nЛКМ по топору — взять; ЛКМ — удар.\nQ — «Хороший удар», если изучен.", stHint);

        // ----- centre plaque: timer readiness / log HP
        if (CurrentLog != null && CurrentLog.IsPlaced)
        {
            var r = new Rect(uiW * 0.5f - 145, 12, 290, 64);
            GUI.Box(r, GUIContent.none, stSoft);
            GUI.Label(new Rect(r.x + 12, r.y + 7, 270, 24),
                GameContent.Logs[CurrentLog.GradeIndex].Name + "  •  " + CurrentLog.hp + " HP", stHudTiny);
            float frac = CurrentLog.maxHp > 0 ? CurrentLog.hp / (float)CurrentLog.maxHp : 0f;
            DrawBar(new Rect(r.x + 14, r.y + 39, 262, 9), frac, new Color32(231, 157, 72, 255));
        }
        else if (shiftActive)
        {
            var r = new Rect(uiW * 0.5f - 145, 12, 290, 64);
            GUI.Box(r, GUIContent.none, stSoft);
            GUI.Label(new Rect(r.x + 12, r.y + 8, 270, 23), "СМЕНА " + State.day + " ИДЁТ", stHudText);
            GUI.Label(new Rect(r.x + 12, r.y + 29, 270, 22), "Ждём следующее полено...", stHudTiny);
        }
        else
        {
            var r = new Rect(uiW * 0.5f - 145, 12, 290, 64);
            GUI.Box(r, GUIContent.none, stSoft);
            GUI.Label(new Rect(r.x + 12, r.y + 8, 270, 23), "СМЕНА " + State.day + " ГОТОВА", stHudText);
            GUI.Label(new Rect(r.x + 12, r.y + 29, 270, 22),
                "Опыт за смену: +" + (100 * State.day).ToString("N0") + " XP", stHudTiny);
        }

        if (toastTimer > 0f && !string.IsNullOrEmpty(toast))
            GUI.Label(new Rect(uiW * 0.5f - 230, 84, 460, 36), toast, stToast);

        if (shiftActive && goldenVisible && string.IsNullOrEmpty(screen) && !goldenCardVisible)
        {
            if (GUI.Button(new Rect(16, 124, 184, 40), "ЗОЛОТОЕ ПОЛЕНО", stGoldButton)) ClaimGoldenLog();
            GUI.Label(new Rect(210, 132, 170, 24), "нажми, пока видно!", stHudTiny);
        }
        if (shiftActive && inspirationLeft > 0f)
            GUI.Label(new Rect(16, 170, 220, 22),
                "Вдохновение: " + Mathf.CeilToInt(inspirationLeft) + " с", stHudValue);

        if (!goldenCardVisible && string.IsNullOrEmpty(screen) && (axe == null || !axe.IsHeld))
        {
            float by = uiH - 50f;
            const float bw = 104f, gap = 6f;
            if (GUI.Button(new Rect(16, by, bw, 38), "ЛАВКА [B]", stHudButton)) Toggle("shop");
            if (GUI.Button(new Rect(16 + (bw + gap), by, bw, 38), "НАВЫКИ [N]", stHudButton)) Toggle("skills");
            if (GUI.Button(new Rect(16 + (bw + gap) * 2f, by, bw, 38), "ПОМОЩЬ [H]", stHudButton)) Toggle("help");

            float ax = uiW * 0.5f - 90f;
            float ay = uiW >= 840f ? by : by - 46f;
            if (!shiftActive)
            {
                if (GUI.Button(new Rect(ax, ay, 180, 38), "НАЧАТЬ СМЕНУ", stHudButton)) StartShift();
            }
            else if (PlanReached)
            {
                if (GUI.Button(new Rect(ax, ay, 180, 38), "СДАТЬ СМЕНУ", stHudButton)) FinishShift(true);
            }

            if (GUI.Button(new Rect(uiW - 122, by, 114, 38), "МЕНЮ", stHudButton))
            {
                returnToMenuRequested = true;
                return;
            }
        }
    }

    void DrawBar(Rect r, float frac, Color32 fill)
    {
        if (uiBarBg != null) GUI.DrawTexture(r, uiBarBg, ScaleMode.StretchToFill, true);
        frac = Mathf.Clamp01(frac);
        if (frac <= 0.001f || uiBarFill == null) return;
        var old = GUI.color;
        GUI.color = Color.white;
        var fr = new Rect(r.x + 2f, r.y + 2f, (r.width - 4f) * frac, r.height - 4f);
        GUI.DrawTexture(fr, uiBarFill, ScaleMode.StretchToFill, true);
        GUI.color = old;
    }

    void DrawDim()
    {
        var old = GUI.color;
        GUI.color = new Color(0.07f, 0.05f, 0.035f, 0.76f);
        GUI.DrawTexture(new Rect(-2, -2, uiW + 4, uiH + 4), Texture2D.whiteTexture);
        GUI.color = old;
    }

    void DrawHelp()
    {
        var r = new Rect(uiW * 0.5f - 340, 34, 680, 472);
        GUI.Box(r, GUIContent.none, stPanel);
        GUILayout.BeginArea(new Rect(r.x + 26, r.y + 18, r.width - 52, r.height - 36));
        GUILayout.Label("КАК РУБИТЬ ДРОВА", stMenuTitle);
        GUILayout.Space(3);
        GUILayout.Label("Смена длится 4:30. Цель — набрать план по выручке. План и опыт видны в верхней плашке.", stLabel);
        GUILayout.Label("1. Нажми ЛКМ по куче дров — полено появится на курсоре. Веду его на пень и отпускаю. Мимо — упадёт на землю; упавшее можно снова взять.", stLabel);
        GUILayout.Label("2. ЛКМ по топору — взять его. ЛКМ — замах. Полный урон получает удар по центру; краем лезвия — половина. ПКМ или Esc — положить топор.", stLabel);
        GUILayout.Label("3. Купив «Помощника-подносчика», полено само встаёт на пень после раскола. Подмастерья бьют сами, пока идёт активная смена.", stLabel);
        GUILayout.Label("4. Когда план набран, нажми «СДАТЬ СМЕНУ». Если не успеть до 4:30, смена всё равно закроется: опыт и монеты — без штрафа за невыполненный план.", stLabel);
        GUILayout.Label("Опыт: 100 × номер смены. Каждые 100 XP — уровень и +4 SP; значит, SP за смену растут: 4, 8, 12… Навыки и улучшения доступны с 1-й смены.", stLabel);
        GUILayout.Label("B — лавка, N — книга навыков, H — помощь, МЕНЮ — открыть главное меню (смена сохранится). Свернув игру, она продолжает работать.", stHint);
        GUILayout.Space(8);
        if (GUILayout.Button("Всё понятно  [Esc]", GUILayout.Height(38))) screen = "";
        GUILayout.EndArea();
    }
}
