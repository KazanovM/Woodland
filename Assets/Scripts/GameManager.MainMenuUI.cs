using UnityEngine;

// Title screen, new-game confirmation and the sound/video settings page.
public partial class GameManager
{
    static readonly Vector2Int[] WindowSizes =
    {
        new Vector2Int(960, 540),
        new Vector2Int(1440, 810),
        new Vector2Int(1920, 1080)
    };

    void NormalizeWindowSettings()
    {
        if (Settings.borderless) return;
        int best = 0;
        for (int i = 0; i < WindowSizes.Length; i++)
            if (WindowSizes[i].x <= Display.main.systemWidth && WindowSizes[i].y + 40 <= Display.main.systemHeight) best = i;
        bool known = false;
        for (int i = 0; i < WindowSizes.Length; i++)
            if (WindowSizes[i].x == Settings.width && WindowSizes[i].y == Settings.height) known = true;
        if (!known || Settings.width > Display.main.systemWidth || Settings.height + 40 > Display.main.systemHeight)
        {
            Settings.width = WindowSizes[best].x;
            Settings.height = WindowSizes[best].y;
        }
    }

    void DrawMainMenuBackdrop()
    {
        var old = GUI.color;
        GUI.color = new Color(0.055f, 0.04f, 0.03f, 0.60f);
        GUI.DrawTexture(new Rect(0, 0, uiW, uiH), Texture2D.whiteTexture);
        GUI.color = old;

        float cx = uiW * 0.5f;
        var tr = new Rect(cx - 360, 30, 720, 88);
        GUI.Label(new Rect(tr.x + 3, tr.y + 4, tr.width, tr.height), "WOODLAND", stGameTitleShadow);
        GUI.Label(tr, "WOODLAND", stGameTitle);
        GUI.Label(new Rect(cx - 330, 117, 660, 26), "ЛЕТНЯЯ ДЕРЕВНЯ   •   СИМУЛЯТОР КОЛКИ ДРОВ", stSubtitle);
    }

    void DrawMainMenuPanel()
    {
        float cx = uiW * 0.5f;
        float pw = 368f, ph = 272f;
        var panel = new Rect(cx - pw * 0.5f, 156, pw, ph);
        GUI.Box(panel, GUIContent.none, stPanel);
        float bx = panel.x + 30f, bw = pw - 60f, by = panel.y + 22f;
        const float bh = 48f, gap = 9f;

        bool prev = GUI.enabled;
        GUI.enabled = hasSave;
        bool cont = GUI.Button(new Rect(bx, by, bw, bh), "ПРОДОЛЖИТЬ", stMenuButton);
        GUI.enabled = prev;
        if (cont) { ContinueGame(); return; }

        if (GUI.Button(new Rect(bx, by + bh + gap, bw, bh), "НОВАЯ ИГРА", stMenuButton))
        {
            if (hasSave) menuPage = MenuPage.ConfirmNew;
            else StartNewGame();
            return;
        }
        if (GUI.Button(new Rect(bx, by + (bh + gap) * 2f, bw, bh), "НАСТРОЙКИ", stMenuButton))
        {
            menuPage = MenuPage.Settings;
            return;
        }
        if (GUI.Button(new Rect(bx, by + (bh + gap) * 3f, bw, bh), "ВЫХОД", stMenuButton))
        {
            quitRequested = true;
            return;
        }

        string summary = hasSave
            ? "СОХРАНЕНИЕ:  СМЕНА " + State.day + (State.day <= GameContent.ShiftCount ? " / " + GameContent.ShiftCount : "")
              + "  •  УР. " + State.level + "  •  " + State.coins.ToString("N0") + " МОНЕТ"
            : "СОХРАНЕНИЯ НЕТ — НАЧНИ НОВУЮ ИГРУ";
        GUI.Label(new Rect(cx - 310, 448, 620, 24), summary, stCenterSmall);
        GUI.Label(new Rect(cx - 180, uiH - 27, 360, 22), "V2.2  •  БОЛЬШОЙ КОНТРАКТ", stCenterTiny);
    }

    void DrawConfirmNewGame()
    {
        var r = new Rect(uiW * 0.5f - 300, uiH * 0.5f - 142, 600, 284);
        GUI.Box(r, GUIContent.none, stPanel);
        GUI.Label(new Rect(r.x + 30, r.y + 20, r.width - 60, 40), "НАЧАТЬ НОВУЮ ИГРУ?", stDialogTitle);
        string text = "Весь текущий прогресс будет удалён без возможности восстановления.\n\n"
                    + "Смена " + State.day + "   •   Уровень " + State.level + "   •   " + State.coins.ToString("N0") + " монет";
        GUI.Label(new Rect(r.x + 46, r.y + 76, r.width - 92, 72), text, stDialogText);
        float bw = 250f, bh = 46f, by = r.y + 188f;
        if (GUI.Button(new Rect(r.x + 34, by, bw, bh), "ДА, НАЧАТЬ ЗАНОВО", stMenuButton))
        {
            StartNewGame();
            return;
        }
        if (GUI.Button(new Rect(r.x + r.width - 34 - bw, by, bw, bh), "ОТМЕНА", stMenuButton))
        {
            menuPage = MenuPage.Main;
            return;
        }
        GUI.Label(new Rect(r.x + 40, r.y + 244, r.width - 80, 22), "Esc — вернуться в меню", stCenterTiny);
    }

    // ------------------------------------------------------------------ settings
    void DrawSettings()
    {
        var r = new Rect(uiW * 0.5f - 360, 20, 720, 500);
        GUI.Box(r, GUIContent.none, stPanel);
        float x = r.x + 34f, w = r.width - 68f;

        GUI.Label(new Rect(x, r.y + 12, 420, 38), "НАСТРОЙКИ", stMenuTitle);
        GUI.Label(new Rect(x, r.y + 50, w, 24), "ЗВУК", stSection);
        VolumeRow(x, r.y + 76, w, "Общая громкость", ref Settings.masterVolume);
        VolumeRow(x, r.y + 112, w, "Эмбиент и природа", ref Settings.musicVolume);
        VolumeRow(x, r.y + 148, w, "Фоновая музыка", ref Settings.playerMusicVolume);
        VolumeRow(x, r.y + 184, w, "Эффекты", ref Settings.effectsVolume);
        GUI.Label(new Rect(x, r.y + 218, w, 24),
            "Музыка: закиньте MP3 / OGG / WAV в папку Music рядом с игрой — она звучит в меню и в игре.", stHint);
        Rule(x, r.y + 248, w);

        GUI.Label(new Rect(x, r.y + 256, w, 24), "ИЗОБРАЖЕНИЕ", stSection);

        float yMode = r.y + 284f;
        GUI.Label(new Rect(x, yMode, 250, 36), "Режим окна", stLabel);
        float mw = 160f;
        if (GUI.Button(new Rect(x + w - mw * 2 - 10, yMode, mw, 36), "Оконный", Settings.borderless ? stButton : stButtonOn))
        {
            if (Settings.borderless) { Settings.borderless = false; ApplyVideoSettings(true); }
        }
        if (GUI.Button(new Rect(x + w - mw, yMode, mw, 36), "Безрамочный", Settings.borderless ? stButtonOn : stButton))
        {
            if (!Settings.borderless) { Settings.borderless = true; ApplyVideoSettings(true); }
        }

        float yRes = r.y + 326f;
        GUI.Label(new Rect(x, yRes, 250, 36), "Разрешение", stLabel);
        bool prev = GUI.enabled;
        GUI.enabled = !Settings.borderless;
        if (GUI.Button(new Rect(x + 250, yRes + 2, 40, 32), "‹", stButton)) CycleResolution(-1);
        GUI.enabled = prev;
        string resText = Settings.borderless
            ? Display.main.systemWidth + " × " + Display.main.systemHeight + "  (монитор)"
            : Settings.width + " × " + Settings.height;
        GUI.Label(new Rect(x + 294, yRes, 250, 36), resText, stCenterValue);
        prev = GUI.enabled;
        GUI.enabled = !Settings.borderless;
        if (GUI.Button(new Rect(x + 548, yRes + 2, 40, 32), "›", stButton)) CycleResolution(1);
        GUI.enabled = prev;

        float yVsync = r.y + 368f;
        GUI.Label(new Rect(x, yVsync, 330, 36), "Вертикальная синхронизация", stLabel);
        if (GUI.Button(new Rect(x + w - 190, yVsync, 190, 36), Settings.vsync ? "Включена" : "Выключена",
            Settings.vsync ? stButtonOn : stButton))
        {
            Settings.vsync = !Settings.vsync;
            ApplyVideoSettings(true);
        }

        float yButtons = r.y + 416f;
        if (GUI.Button(new Rect(x, yButtons, 250, 38), "Сбросить настройки", stButton))
        {
            Settings = GameSettings.Defaults();
            ApplyAudioSettings();
            ApplyVideoSettings(true);
        }
        if (GUI.Button(new Rect(x + w - 190, yButtons, 190, 38), "Назад  [Esc]", stButton))
        {
            menuPage = MenuPage.Main;
            return;
        }
        GUI.Label(new Rect(x, r.y + 462, w, 22),
            "Настройки сохраняются автоматически. «Новая игра» их не стирает.", stCenterTiny);
    }

    void VolumeRow(float x, float y, float w, string label, ref float value)
    {
        GUI.Label(new Rect(x, y, 260, 30), label, stLabel);
        float old = value;
        float nv = DrawSlider(new Rect(x + 270, y, 292, 30), old);
        GUI.Label(new Rect(x + 572, y, 70, 30), Mathf.RoundToInt(nv * 100f) + "%", stCenterValue);
        if (Mathf.Abs(nv - old) > 0.0005f)
        {
            value = nv;
            ApplyAudioSettings();
            SettingsSystem.Save(Settings);
        }
    }

    float DrawSlider(Rect hit, float value)
    {
        float v = Mathf.Clamp01(value);
        Event e = Event.current;
        if (e != null && (e.type == EventType.MouseDown || e.type == EventType.MouseDrag) && hit.Contains(e.mousePosition))
        {
            v = Mathf.Clamp01((e.mousePosition.x - hit.x) / hit.width);
            e.Use();
        }
        DrawBar(new Rect(hit.x, hit.y + 10, hit.width, 10), v, Leaf);
        var old = GUI.color;
        GUI.color = Gold;
        GUI.DrawTexture(new Rect(hit.x + hit.width * v - 2, hit.y + 5, 4, 20), Texture2D.whiteTexture);
        GUI.color = old;
        return v;
    }

    void Rule(float x, float y, float w)
    {
        var old = GUI.color;
        GUI.color = new Color(0.86f, 0.69f, 0.41f, 0.32f);
        GUI.DrawTexture(new Rect(x, y, w, 2), Texture2D.whiteTexture);
        GUI.color = old;
    }

    void CycleResolution(int dir)
    {
        int idx = 0;
        for (int i = 0; i < WindowSizes.Length; i++)
            if (WindowSizes[i].x == Settings.width && WindowSizes[i].y == Settings.height) { idx = i; break; }
        // Only integer multiples of 480x270 are offered in windowed mode: that keeps
        // the pixel-perfect camera sharp and avoids letterbox bars at 1280x720/1600x900.
        int count = 1;
        for (int i = 1; i < WindowSizes.Length; i++)
            if (WindowSizes[i].x <= Display.main.systemWidth && WindowSizes[i].y + 40 <= Display.main.systemHeight) count = i + 1;
        idx = idx % count;
        idx = (idx + dir + count) % count;
        Settings.width = WindowSizes[idx].x;
        Settings.height = WindowSizes[idx].y;
        if (!Settings.borderless) ApplyVideoSettings(true);
        else SettingsSystem.Save(Settings);
    }
}
