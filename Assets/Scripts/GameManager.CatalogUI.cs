using System.Collections.Generic;
using UnityEngine;

// v2.1 catalog: 56 skills, 52 upgrades, one icon per entry, cost on the tile,
// full hover description in the side panel.
public partial class GameManager
{
    GUIStyle stTile, stTileOwned, stTileLocked;
    GUIStyle stTileName, stTileCost, stTileCostOwned, stTileCostNo;
    GUIStyle stTab, stTabOn, stDetailTitle, stDetailText, stDetailSmall, stRightValue;
    GUIStyle stGoldButton;
    int skillTab, shopTab;

    void InitCatalogUI()
    {
        var body = stLabel.font;
        stTile = new GUIStyle(stButton);
        stTile.fontSize = 11;
        stTile.fixedHeight = 0f;
        stTile.padding = new RectOffset(0, 0, 0, 0);
        stTile.margin = new RectOffset(0, 0, 0, 0);
        stTile.border = new RectOffset(8, 8, 8, 8);
        stTile.alignment = TextAnchor.MiddleCenter;
        stTile.normal.background = uiPanelSoft;
        stTile.hover.background = uiButtonHover;
        stTile.active.background = uiButtonActive;
        stTile.focused.background = uiButtonHover;
        stTile.normal.textColor = Cream;
        stTile.hover.textColor = Color.white;
        stTile.active.textColor = Gold;
        stTile.focused.textColor = Cream;

        stTileOwned = new GUIStyle(stTile);
        stTileOwned.normal.background = uiButtonActive;
        stTileOwned.hover.background = uiButtonActive;
        stTileOwned.active.background = uiButtonActive;
        stTileOwned.focused.background = uiButtonActive;
        stTileOwned.normal.textColor = Gold;
        stTileOwned.hover.textColor = Gold;

        stTileLocked = new GUIStyle(stTile);
        stTileLocked.normal.background = uiPanelSoft;
        stTileLocked.hover.background = uiPanelSoft;
        stTileLocked.active.background = uiPanelSoft;
        stTileLocked.focused.background = uiPanelSoft;
        stTileLocked.normal.textColor = Pale;
        stTileLocked.hover.textColor = Pale;
        stTileLocked.active.textColor = Pale;

        stTileName = NewStyle(body, 10, Cream, TextAnchor.MiddleCenter);
        stTileName.clipping = TextClipping.Clip;
        stTileCost = NewStyle(body, 12, Gold, TextAnchor.MiddleCenter);
        stTileCost.fontStyle = FontStyle.Bold;
        stTileCostOwned = NewStyle(body, 12, Leaf, TextAnchor.MiddleCenter);
        stTileCostOwned.fontStyle = FontStyle.Bold;
        stTileCostNo = NewStyle(body, 12, Pale, TextAnchor.MiddleCenter);
        stTileCostNo.fontStyle = FontStyle.Bold;

        stTab = new GUIStyle(stButton);
        stTab.fontSize = 14;
        stTab.fixedHeight = 32f;
        stTab.padding = new RectOffset(6, 6, 5, 6);
        stTab.margin = new RectOffset(0, 0, 0, 0);
        stTabOn = new GUIStyle(stButtonOn);
        stTabOn.fontSize = 14;
        stTabOn.fixedHeight = 32f;
        stTabOn.padding = new RectOffset(6, 6, 5, 6);
        stTabOn.margin = new RectOffset(0, 0, 0, 0);

        stDetailTitle = NewStyle(body, 19, Gold, TextAnchor.UpperLeft);
        stDetailTitle.fontStyle = FontStyle.Bold;
        stDetailTitle.wordWrap = true;
        stDetailText = NewStyle(body, 14, Cream, TextAnchor.UpperLeft);
        stDetailText.wordWrap = true;
        stDetailSmall = NewStyle(body, 12, Pale, TextAnchor.UpperLeft);
        stDetailSmall.wordWrap = true;
        stRightValue = NewStyle(body, 14, Gold, TextAnchor.MiddleRight);
        stRightValue.fontStyle = FontStyle.Bold;
        stGoldButton = new GUIStyle(stButton);
        stGoldButton.fontSize = 14;
        stGoldButton.normal.textColor = Gold;
        stGoldButton.hover.textColor = Bright;
        stGoldButton.active.textColor = Bright;
        stGoldButton.focused.textColor = Gold;
        stGoldButton.fixedHeight = 40f;
        stGoldButton.padding = new RectOffset(6, 6, 7, 8);
    }

    void DrawSkills()
    {
        DrawCatalog(true);
    }

    void DrawShop()
    {
        DrawCatalog(false);
    }

    static string TrimTileName(string name)
    {
        if (name.Length <= 17) return name;
        return name.Substring(0, 15) + "…";
    }

    static int CountGroup(int group)
    {
        int n = 0;
        for (int i = 0; i < GameContent.Skills.Length; i++)
            if (GameContent.Skills[i].Group == group) n++;
        return n;
    }

    static int SkillInGroup(int group, int position)
    {
        int n = 0;
        for (int i = 0; i < GameContent.Skills.Length; i++)
        {
            if (GameContent.Skills[i].Group != group) continue;
            if (n == position) return i;
            n++;
        }
        return -1;
    }

    void DrawCatalog(bool skills)
    {
        float w = Mathf.Min(900f, uiW - 24f);
        float h = Mathf.Min(500f, uiH - 20f);
        float x = (uiW - w) * 0.5f;
        float y = (uiH - h) * 0.5f;
        GUI.Box(new Rect(x, y, w, h), GUIContent.none, stPanel);

        float left = x + 22f;
        float top = y + 12f;
        GUI.Label(new Rect(left, top, 450, 34), skills ? "КНИГА НАВЫКОВ" : "ЛАВКА УЛУЧШЕНИЙ", stMenuTitle);
        GUI.Label(new Rect(x + w - 350, top + 8, 326, 24),
            "SP " + State.skillPoints + "   •   МОНЕТЫ " + State.coins.ToString("N0"), stRightValue);

        int tabCount = skills ? GameContent.SkillGroupNames.Length : GameContent.UpgradeChainNames.Length;
        int[] counts = new int[tabCount];
        for (int i = 0; i < tabCount; i++)
            counts[i] = skills ? CountGroup(i) : GameContent.Upgrades[i].Length;

        float detailW = Mathf.Min(282f, w * 0.36f);
        float gridW = w - 44f - detailW - 16f;
        float gap = 8f;
        const int cols = 4;
        float cellW = (gridW - gap * (cols - 1)) / cols;
        float tabY = top + 40f;
        float tabW = Mathf.Min(150f, (gridW - gap * (tabCount - 1)) / tabCount);
        int active = skills ? skillTab : shopTab;
        for (int i = 0; i < tabCount; i++)
        {
            string label = (skills ? GameContent.SkillGroupNames[i] : GameContent.UpgradeChainNames[i]) + " " + counts[i];
            if (GUI.Button(new Rect(left + i * (tabW + gap), tabY, tabW, 32), label, i == active ? stTabOn : stTab))
            {
                if (skills) skillTab = i; else shopTab = i;
            }
        }

        float gridTop = top + 82f;
        float cellH = 86f;
        float rowGap = 6f;
        float detailX = x + w - 22f - detailW;
        float detailTop = gridTop;
        float footerY = y + h - 34f;
        float detailBottom = footerY - 6f;

        int hoverPos = -1;
        int hoverIdx = -1;
        int itemCount = counts[active];
        for (int pos = 0; pos < itemCount; pos++)
        {
            int idx = skills ? SkillInGroup(active, pos) : pos;
            if (idx < 0) continue;
            int col = pos % cols;
            int row = pos / cols;
            var cell = new Rect(left + col * (cellW + gap), gridTop + row * (cellH + rowGap), cellW, cellH);
            bool hovered = cell.Contains(Event.current.mousePosition);
            if (hovered) { hoverPos = pos; hoverIdx = idx; }

            string name, icon, costText;
            int cost;
            bool owned, available, locked, canBuy;
            GUIStyle tileStyle;
            if (skills)
            {
                var def = GameContent.Skills[idx];
                name = def.Name; icon = def.Icon; cost = def.Cost;
                owned = State.skills[idx];
                locked = false;
                canBuy = !owned && State.skillPoints >= cost;
                tileStyle = owned ? stTileOwned : stTile;
                costText = owned ? "✓ " + cost + " SP" : cost + " SP";
            }
            else
            {
                var def = GameContent.Upgrades[active][idx];
                name = def.Name; icon = def.Icon; cost = def.Cost;
                int flat = active * GameContent.RanksPerChain + idx;
                owned = State.upgrades != null && flat < State.upgrades.Length && State.upgrades[flat];
                // v2.2: every shop upgrade is unlocked and bought separately.
                // A more expensive rank does NOT buy or include cheaper ranks.
                available = !owned;
                locked = false;
                canBuy = available && State.coins >= cost;
                tileStyle = owned ? stTileOwned : stTile;
                costText = owned ? "✓ " + cost.ToString("N0") : cost.ToString("N0");
            }

            if (GUI.Button(cell, GUIContent.none, tileStyle))
            {
                if (skills) TryBuySkill(idx);
                else TryBuyUpgrade(active, idx);
            }

            var oldColor = GUI.color;
            GUI.color = new Color(1f, 1f, 1f, locked ? 0.42f : 1f);
            GUI.DrawTexture(new Rect(cell.x + (cellW - 42f) * 0.5f, cell.y + 4f, 42f, 42f),
                CatalogIcons.Get(icon), ScaleMode.ScaleToFit, true);
            GUI.color = oldColor;
            if (locked)
                GUI.DrawTexture(new Rect(cell.x + 4f, cell.y + 4f, 17f, 17f),
                    CatalogIcons.Get("lock"), ScaleMode.ScaleToFit, true);

            GUI.Label(new Rect(cell.x + 2f, cell.y + 49f, cellW - 4f, 16f), TrimTileName(name), stTileName);
            GUIStyle costStyle = owned ? stTileCostOwned : (locked || !canBuy ? stTileCostNo : stTileCost);
            GUI.Label(new Rect(cell.x + 2f, cell.y + 66f, cellW - 4f, 18f), costText, costStyle);
        }

        var detailArea = new Rect(detailX, detailTop, detailW, Mathf.Max(120f, detailBottom - detailTop));
        GUI.Box(detailArea, GUIContent.none, stSoft);
        if (hoverPos >= 0 && hoverIdx >= 0)
        {
            if (skills) DrawSkillDetail(detailArea, hoverIdx);
            else DrawUpgradeDetail(detailArea, active, hoverIdx);
        }
        else
        {
            GUILayout.BeginArea(new Rect(detailArea.x + 14f, detailArea.y + 12f, detailArea.width - 28f, detailArea.height - 24f));
            GUILayout.Label(skills ? "ВЫБЕРИ НАВЫК" : "ВЫБЕРИ УЛУЧШЕНИЕ", stDetailTitle);
            GUILayout.Space(4);
            GUILayout.Label(skills
                ? "Все " + GameContent.SkillCount + " навыков доступны с первой смены — без сменных и обязательных блокировок. Наведи курсор на иконку, чтобы прочитать полное описание и цену в SP. Нажми, чтобы изучить."
                : "Все 52 улучшения открыты с самого начала. Каждый ранг покупается отдельно и даёт только свой эффект: дорогой ранг не покупает и не включает дешёвые. Наведи курсор на иконку, чтобы увидеть описание и цену.", stDetailText);
            GUILayout.Space(8);
            GUILayout.Label(skills
                ? "Изучено: " + CountOwnedSkills() + " из " + GameContent.SkillCount + ". Цены разные — от 1 до 220 SP."
                : "Открыто покупок: " + TotalOwnedUpgrades() + " из 52.", stDetailSmall);
            GUILayout.EndArea();
        }

        if (GUI.Button(new Rect(x + w - 116f, y + h - 31f, 94f, 26f), "Закрыть", stTab)) screen = "";
        GUI.Label(new Rect(left, y + h - 31f, 390f, 26f),
            skills ? "B — лавка   •   N — навыки   •   Esc — закрыть" : "B — лавка   •   N — навыки   •   Esc — закрыть", stDetailSmall);
    }

    int CountOwnedSkills()
    {
        int n = 0;
        for (int i = 0; i < State.skills.Length; i++) if (State.skills[i]) n++;
        return n;
    }

    int TotalOwnedUpgrades()
    {
        int n = 0;
        if (State.upgrades != null)
            for (int i = 0; i < State.upgrades.Length; i++) if (State.upgrades[i]) n++;
        return n;
    }

    void DrawSkillDetail(Rect area, int idx)
    {
        var d = GameContent.Skills[idx];
        bool owned = State.skills[idx];
        GUILayout.BeginArea(new Rect(area.x + 14f, area.y + 12f, area.width - 28f, area.height - 24f));
        GUILayout.Label(d.Name, stDetailTitle);
        GUILayout.Label("НАВЫК • " + GameContent.SkillGroupNames[d.Group], stDetailSmall);
        GUILayout.Space(4);
        GUILayout.Label(d.Description, stDetailText);
        GUILayout.FlexibleSpace();
        GUILayout.Label("Цена: " + d.Cost + " SP", stDetailText);
        if (owned) GUILayout.Label("Изучено", stTileCostOwned);
        else if (State.skillPoints < d.Cost) GUILayout.Label("Не хватает " + (d.Cost - State.skillPoints) + " SP", stDetailSmall);
        else GUILayout.Label("Доступно — нажми на иконку", stDetailSmall);
        GUILayout.EndArea();
    }

    void DrawUpgradeDetail(Rect area, int chain, int rank)
    {
        var d = GameContent.Upgrades[chain][rank];
        int flat = chain * GameContent.RanksPerChain + rank;
        bool owned = State.upgrades != null && flat < State.upgrades.Length && State.upgrades[flat];
        GUILayout.BeginArea(new Rect(area.x + 14f, area.y + 12f, area.width - 28f, area.height - 24f));
        GUILayout.Label(d.Name, stDetailTitle);
        GUILayout.Label("УЛУЧШЕНИЕ • " + GameContent.UpgradeChainNames[chain] + " • ранг " + (rank + 1) + "/13", stDetailSmall);
        GUILayout.Space(4);
        GUILayout.Label(d.Description, stDetailText);
        GUILayout.FlexibleSpace();
        GUILayout.Label("Цена: " + d.Cost.ToString("N0") + " монет", stDetailText);
        if (owned) GUILayout.Label("Куплено", stTileCostOwned);
        else if (State.coins < d.Cost) GUILayout.Label("Не хватает " + (d.Cost - State.coins).ToString("N0") + " монет", stDetailSmall);
        else GUILayout.Label("Доступно — нажми на иконку", stDetailSmall);
        GUILayout.EndArea();
    }

    void TryBuySkill(int idx)
    {
        if (idx < 0 || idx >= GameContent.Skills.Length) return;
        var d = GameContent.Skills[idx];
        if (State.skills[idx]) return;
        if (State.skillPoints < d.Cost)
        {
            SetToast("Не хватает " + (d.Cost - State.skillPoints) + " SP");
            return;
        }
        int beforeMax = MaxQCharges();
        State.skillPoints -= d.Cost;
        State.skills[idx] = true;
        int afterMax = MaxQCharges();
        if (shiftActive && afterMax > beforeMax)
            qCharges = Mathf.Min(afterMax, qCharges + (afterMax - beforeMax));
        AudioManager.I.LevelUp();
        SetToast("Изучено: " + d.Name);
        SaveProgress();
        Debug.Log("[Woodland] SKILL BUY " + idx + " " + d.Name + " cost=" + d.Cost
            + " spLeft=" + State.skillPoints + " q=" + qCharges + "/" + afterMax);
    }

    void TryBuyUpgrade(int chain, int rank)
    {
        if (chain < 0 || chain >= GameContent.Upgrades.Length) return;
        var list = GameContent.Upgrades[chain];
        if (rank < 0 || rank >= list.Length) return;
        int flat = chain * GameContent.RanksPerChain + rank;
        if (State.upgrades == null || flat >= State.upgrades.Length || State.upgrades[flat]) return;
        var d = list[rank];
        if (State.coins < d.Cost)
        {
            SetToast("Не хватает " + (d.Cost - State.coins).ToString("N0") + " монет");
            return;
        }
        State.coins -= d.Cost;
        State.upgrades[flat] = true; // only this exact rank is bought
        AudioManager.I.Coin();
        SetToast("Куплено: " + d.Name);
        SaveProgress();
        Debug.Log("[Woodland] UPGRADE BUY chain=" + chain + " rank=" + (rank + 1) + " " + d.Name
            + " cost=" + d.Cost + " coinsLeft=" + State.coins + " owned=" + TotalOwnedUpgrades());
    }

    void DrawGoldenCard()
    {
        float w = Mathf.Min(620f, uiW - 40f);
        float h = 330f;
        float x = (uiW - w) * 0.5f;
        float y = (uiH - h) * 0.5f;
        var old = GUI.color;
        GUI.color = new Color(1f, 0.86f, 0.46f, 0.55f);
        GUI.DrawTexture(new Rect(x - 5f, y - 5f, w + 10f, h + 10f), Texture2D.whiteTexture);
        GUI.color = old;
        GUI.Box(new Rect(x, y, w, h), GUIContent.none, stPanel);
        GUI.Label(new Rect(x + 24f, y + 16f, w - 48f, 36f), "ЗОЛОТАЯ ОТКРЫТКА", stDialogTitle);
        GUI.Label(new Rect(x + 24f, y + 58f, w - 48f, 36f), "ПОСТАВЩИК ПЕРВОЙ СТАТЬИ", stDialogTitle);
        GUI.Label(new Rect(x + 48f, y + 108f, w - 96f, 96f),
            "Испытательный срок закрыт. Большой обоз принят.\n\n"
            + "На краю делянки снова дымит старая лесопилка. Теперь у тебя не смена, а дело.\n"
            + "Игра продолжается: смены 31+ и весь каталог остаются доступны.",
            stDialogText);
        if (GUI.Button(new Rect(x + w * 0.5f - 130f, y + h - 66f, 260f, 42f), "ПРОДОЛЖИТЬ", stMenuButton))
        {
            DismissGoldenCard();
            return;
        }
        GUI.Label(new Rect(x + 20f, y + h - 22f, w - 40f, 18f),
            "Все навыки и улучшения не обязательны для этой открытки.", stCenterTiny);
    }
}
