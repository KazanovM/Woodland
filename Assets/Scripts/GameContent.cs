using System;

public enum SkillId
{
    TrueHand = 0, ExactSwing, FirmGrip, StubbornHit,
    SecondCharge, KeenEye, Rush, Strongman, SecondBreath, MasterStrike,
    Splitter, MasterCharge, StrongGrip, ForestLegend, GoodStrike,
    ThriftyOwner, SmallProfit, EarlyAdvance, Frugality, MorningRate,
    TradingGrip, GuildBonus, PersonalBuyer, FirmPrice, StandingOrder,
    ExactAccounting, GradeAccounting, GuildOrder,
    SkilledHands, Fitting, Mentor, FriendlyCrew, QuickBeat, EarlySpirit,
    WarmTea, Dexterity, CrewContract, SmoothWork, WorkRhythm,
    CohesiveBrigade, ArtelStyle,
    LuckyChip, SuddenHeat, SecondChance, QuickCatch, GoldFever,
    ForestInspiration, StrongSpirit, LuckyCut, DoubleKush, LuckyDay,
    HeroicSurge, ForestGuardian, BirchJuice, KnotStorm, LuckyOmen
}

public sealed class LogGradeDef
{
    public readonly string Name;
    public readonly int Hp;
    public readonly int Reward;
    public readonly int FirstShift;
    public readonly string Icon;
    public LogGradeDef(string name, int hp, int reward, int firstShift, string icon)
    { Name = name; Hp = hp; Reward = reward; FirstShift = firstShift; Icon = icon; }
}

public sealed class SkillDef
{
    public readonly string Name;
    public readonly string Description;
    public readonly int Cost;
    public readonly int Group;
    public readonly string Icon;
    public SkillDef(string name, string description, int cost, int group, string icon)
    { Name = name; Description = description; Cost = cost; Group = group; Icon = icon; }
}

public sealed class UpgradeDef
{
    public readonly string Name;
    public readonly string Description;
    public readonly int Cost;
    public readonly int Shift;
    public readonly string Icon;
    public UpgradeDef(string name, string description, int cost, int shift, string icon)
    { Name = name; Description = description; Cost = cost; Shift = shift; Icon = icon; }
}

/// <summary>All numeric/content definitions for the v2 "Big Contract" design.</summary>
public static class GameContent
{
    public const int ShiftSeconds = 270;
    public const int ShiftCount = 40;
    public const int StoryShift = 30;
    public const int SkillCount = 56;
    public const int ChainCount = 4;
    public const int RanksPerChain = 13;
    public const int UpgradeCount = 52;

    public static readonly int[] Plans =
    {
        100, 400, 550, 550, 1000, 1000, 1750, 1750, 2400, 2400,
        4000, 4000, 6750, 6750, 8000, 8000, 13500, 13500, 22500, 22500,
        29000, 29000, 52500, 52500, 95000, 95000, 105000, 105000, 200000, 200000,
        270000, 270000, 475000, 475000, 950000, 950000, 1750000, 1750000, 3750000, 3750000
    };

    public static readonly string[] SkillGroupNames = { "Удар", "Организация", "Бригада", "Удача" };
    public static readonly string[] UpgradeChainNames = { "Топор", "Хват", "Бригада", "Контора" };

    public static readonly LogGradeDef[] Logs =
    {
        new LogGradeDef("Осиновое полено", 24, 4, 1, "wood"),
        new LogGradeDef("Ольховое полено", 40, 7, 3, "wood"),
        new LogGradeDef("Сосновое полено", 64, 12, 5, "wood"),
        new LogGradeDef("Клёновое полено", 100, 21, 7, "wood"),
        new LogGradeDef("Берёзовое полено", 160, 36, 11, "wood"),
        new LogGradeDef("Ясеневое полено", 250, 64, 15, "wood"),
        new LogGradeDef("Дубовое полено", 400, 112, 17, "wood"),
        new LogGradeDef("Грабовое полено", 630, 195, 21, "wood"),
        new LogGradeDef("Лиственничное полено", 1000, 340, 23, "wood"),
        new LogGradeDef("Кедровый кряж", 1600, 600, 27, "wood"),
        new LogGradeDef("Морёный дуб", 2500, 1050, 29, "wood"),
        new LogGradeDef("Корабельный дуб", 4000, 1850, 33, "wood"),
        new LogGradeDef("Мачтовое бревно", 6200, 3200, 35, "wood"),
        new LogGradeDef("Мачтовый кедр", 9600, 5500, 37, "wood"),
        new LogGradeDef("Вековой кедр", 15000, 9600, 39, "wood")
    };

    public static readonly SkillDef[] Skills =
    {
        // Удар
        new SkillDef("Верная рука", "Крит-множитель +0,25×. Базовый крит: каждый 5-й удар наносит ×1,25.", 1, 0, "star"),
        new SkillDef("Точный замах", "+5% ко всему урону игрока.", 1, 0, "axe"),
        new SkillDef("Крепкий хват", "+5% ко всему урону игрока.", 1, 0, "axe"),
        new SkillDef("Упорный удар", "Каждый удар подряд по тому же поленю даёт +1% урона (до +10%). Смена цели, промах или начало смены сбрасывают серию.", 1, 0, "hammer"),
        new SkillDef("Второй замах", "«Хороший удар» получает +1 заряд за смену.", 2, 0, "scroll"),
        new SkillDef("Намётанный глаз", "Крит-множитель ещё +0,5×.", 2, 0, "star"),
        new SkillDef("Разгон", "После каждого раскола два следующих удара игрока наносят +20% урона.", 2, 0, "flame"),
        new SkillDef("Силач", "+15% ко всему урону игрока.", 3, 0, "axe"),
        new SkillDef("Второе дыхание", "Каждое 20-е расколотое полено возвращает 1 заряд «Хорошего удара». Работает только при изученном «Хорошем ударе».", 3, 0, "scroll"),
        new SkillDef("Мастерский удар", "Каждый 10-й удар игрока наносит тройной урон. Складывается с критическим ударом.", 25, 0, "star"),
        new SkillDef("Колун", "Критическим становится каждый 4-й удар игрока вместо каждого 5-го.", 4, 0, "axe"),
        new SkillDef("Мастерский замах", "«Хороший удар» получает ещё +1 заряд за смену.", 4, 0, "scroll"),
        new SkillDef("Крепкая хватка", "Каждое расколотое полено даёт +2% урона до конца смены; максимум +20%.", 5, 0, "flame"),
        new SkillDef("Легенда делянки", "Крит-множитель +1,0×; «Хороший удар» получает +1 заряд.", 14, 0, "crown"),
        new SkillDef("Хороший удар", "Клавиша Q: следующее полено любого типа раскалывается с одного удара. 1 заряд за смену; максимум увеличивают другие навыки.", 24, 0, "scroll"),

        // Организация
        new SkillDef("Рачительный хозяин", "+5% монет за полено.", 1, 1, "coin"),
        new SkillDef("Мелкая выгода", "+4% монет за полено.", 1, 1, "coin"),
        new SkillDef("Ранний аванс", "+3% монет за полено.", 1, 1, "coin"),
        new SkillDef("Бережливость", "Каждое 20-е расколотое полено в смене приносит +50% монет.", 1, 1, "coin"),
        new SkillDef("Утренний тариф", "Первые 60 секунд смены приносят +10% монет.", 1, 1, "clock"),
        new SkillDef("Торговая хватка", "+7% монет за полено.", 2, 1, "coin"),
        new SkillDef("Гильдейская премия", "+7% монет за полено.", 2, 1, "coin"),
        new SkillDef("Личный заказчик", "+8% монет за полено.", 2, 1, "contract"),
        new SkillDef("Твёрдая цена", "+5% монет за полено.", 2, 1, "coin"),
        new SkillDef("Постоянный заказ", "+6% монет за полено.", 2, 1, "contract"),
        new SkillDef("Точный расчёт", "Для досрочной сдачи достаточно 95% плана. Опыт за закрытую смену всегда полный.", 3, 1, "plan"),
        new SkillDef("Сортовой учёт", "Дуб и все более крепкие породы стоят ещё +20%.", 3, 1, "wood"),
        new SkillDef("Гильдейский заказ", "Каждое 10-е расколотое полено в смене стоит вдвое дороже.", 3, 1, "contract"),

        // Бригада
        new SkillDef("Умелые руки", "Интервал автоударов помощников −5%.", 1, 2, "helper"),
        new SkillDef("Подгонка", "Задержка подноски полена −0,05 с.", 1, 2, "helper"),
        new SkillDef("Наставник", "Урон помощников +10%.", 1, 2, "helper"),
        new SkillDef("Дружная работа", "Урон помощников +8%.", 1, 2, "helper"),
        new SkillDef("Частая дробь", "Интервал автоударов помощников −4%.", 1, 2, "bolt"),
        new SkillDef("Ранний запал", "Первые 30 секунд смены автоудары помощников на 15% быстрее.", 1, 2, "clock"),
        new SkillDef("Тёплый чай", "Первые 5 ударов игрока в смене наносят +20% урона.", 1, 2, "flame"),
        new SkillDef("Сноровка", "Урон помощников +15%.", 2, 2, "helper"),
        new SkillDef("Бригадный подряд", "Интервал автоударов помощников −8%.", 2, 2, "helper"),
        new SkillDef("Слаженная работа", "Урон помощников +20%.", 2, 2, "helper"),
        new SkillDef("Ритм труда", "Каждые 5 ударов подряд без паузы дольше 1,5 с дают +1% урона (до +10%). Пауза дольше 1,5 с сбрасывает серию.", 2, 2, "bolt"),
        new SkillDef("Слаженная бригада", "Интервал автоударов помощников −15%.", 3, 2, "helper"),
        new SkillDef("Артельный почерк", "Урон помощников +40%; максимум зарядов «Хорошего удара» +1.", 8, 2, "crown"),

        // Удача — 15 навыков со случайными срабатываниями
        new SkillDef("Счастливая щепа", "Шанс 8% при расколе: +50% монет за это полено.", 20, 3, "coin"),
        new SkillDef("Внезапный жар", "Шанс 6% при расколе: на 8 с урон ваших ударов +50%.", 30, 3, "flame"),
        new SkillDef("Второй шанс", "Шанс 5% при вашем ударе: следующий удар наносит тройной урон.", 40, 3, "star"),
        new SkillDef("Быстрый подхват", "Шанс 7% при расколе: на 6 с скорость взмахов и автоударов +25%.", 45, 3, "bolt"),
        new SkillDef("Золотая лихорадка", "Шанс 5% при расколе: на 8 с монеты за полено +50%.", 60, 3, "coin"),
        new SkillDef("Лесное вдохновение", "В начале смены шанс 15% получить «Вдохновение» на 15 с: +25% монет, +15% скорости взмахов и автоударов.", 70, 3, "crown"),
        new SkillDef("Крепкий дух", "Шанс 5% при расколе: на 10 с урон игрока и помощников +35%.", 80, 3, "flame"),
        new SkillDef("Удачный обрез", "Шанс 4% при расколе: мгновенно получить монетами 8% плана смены.", 90, 3, "scroll"),
        new SkillDef("Двойной куш", "Шанс 5% при расколе: монеты за это полено ×2.", 100, 3, "coin"),
        new SkillDef("Удачный день", "В начале смены шанс 10%: до конца смены монеты +25%.", 110, 3, "clock"),
        new SkillDef("Богатырский порыв", "Шанс 5% при расколе: на 8 с урон ваших ударов ×2.", 120, 3, "flame"),
        new SkillDef("Лесной оберег", "Шанс 5% при расколе: на 10 с скорость взмахов и автоударов +30%.", 130, 3, "bolt"),
        new SkillDef("Берёзовый сок", "Шанс 4% при расколе: на 10 с скорость взмахов и автоударов +25%, монеты +25%.", 150, 3, "wood"),
        new SkillDef("Гроза сучков", "Шанс 4% при расколе: следующие 3 ваших удара гарантированно критические.", 180, 3, "star"),
        new SkillDef("Примета удачи", "Шанс 3% при расколе: на 12 с урон ваших ударов ×2 и монеты ×2.", 220, 3, "crown")
    };

    public static readonly UpgradeDef[][] Upgrades =
    {
        new[]
        {
            new UpgradeDef("Лагерный топор", "Урон топора ×1,29.", 45, 1, "axe"),
            new UpgradeDef("Заточенный топор", "Урон топора ×1,29.", 90, 3, "axe"),
            new UpgradeDef("Улучшенный топор", "Урон топора ×1,29.", 180, 6, "axe"),
            new UpgradeDef("Кузнечный топор", "Урон топора ×1,29.", 350, 9, "axe"),
            new UpgradeDef("Воронёный топор", "Урон топора ×1,29.", 700, 12, "axe"),
            new UpgradeDef("Стальной топор", "Урон топора ×1,29.", 1400, 15, "axe"),
            new UpgradeDef("Топор гильдии", "Урон топора ×1,29.", 2800, 18, "axe"),
            new UpgradeDef("Закалённый гильдейский топор", "Урон топора ×1,29.", 5600, 21, "axe"),
            new UpgradeDef("Мастерский топор", "Урон топора ×1,29.", 12000, 24, "axe"),
            new UpgradeDef("Топор «Кряж»", "Урон топора ×1,29.", 28000, 27, "axe"),
            new UpgradeDef("Топор старшего мастера", "Урон топора ×1,29.", 70000, 30, "axe"),
            new UpgradeDef("Топор вековой делянки", "Урон топора ×1,29.", 300000, 33, "axe"),
            new UpgradeDef("Топор лесной легенды", "Урон топора ×1,29.", 2800000, 37, "axe")
        },
        new[]
        {
            new UpgradeDef("Обмотка рукояти", "Интервал взмахов ×0,935.", 30, 1, "bolt"),
            new UpgradeDef("Кожаная обмотка", "Интервал взмахов ×0,935.", 60, 4, "bolt"),
            new UpgradeDef("Ухватистая рукоять", "Интервал взмахов ×0,935.", 120, 7, "bolt"),
            new UpgradeDef("Балансир", "Интервал взмахов ×0,935.", 240, 10, "bolt"),
            new UpgradeDef("Утяжелённый балансир", "Интервал взмахов ×0,935.", 480, 13, "bolt"),
            new UpgradeDef("Турнирный хват", "Интервал взмахов ×0,935.", 900, 16, "bolt"),
            new UpgradeDef("Живые руки", "Интервал взмахов ×0,935.", 1800, 19, "bolt"),
            new UpgradeDef("Пружинистый хват", "Интервал взмахов ×0,935.", 3600, 22, "bolt"),
            new UpgradeDef("Ритм гильдии", "Интервал взмахов ×0,935.", 7000, 25, "bolt"),
            new UpgradeDef("Танец топора", "Интервал взмахов ×0,935.", 14000, 28, "bolt"),
            new UpgradeDef("Двойной обхват", "Интервал взмахов ×0,935.", 32000, 31, "bolt"),
            new UpgradeDef("Мастер темпа", "Интервал взмахов ×0,935.", 140000, 34, "bolt"),
            new UpgradeDef("Хват лесного мастера", "Интервал взмахов ×0,935.", 7500000, 38, "bolt")
        },
        new[]
        {
            new UpgradeDef("Помощник-подносчик", "Нанять подносчика: сам ставит новое полено через 0,70 с после раскола.", 80, 2, "wood"),
            new UpgradeDef("Расторопный подносчик", "Подносчик ставит полено через 0,45 с. Если подносчика ещё нет — нанимает его.", 160, 5, "wood"),
            new UpgradeDef("Подмастерье", "Нанять подмастерье: раз в 1,0 с бьёт на 30% вашего урона.", 320, 8, "helper"),
            new UpgradeDef("Умелый подмастерье", "Доля каждого подмастерья +10 п.п. от базы 30%. Если подмастерьев нет — нанимает одного.", 650, 11, "helper"),
            new UpgradeDef("Второй подмастерье", "В бригаде два подмастерья с общей долей. Если подмастерьев ещё не было — нанимает сразу двоих.", 1300, 14, "helper"),
            new UpgradeDef("Торопливый подмастерье", "Интервал автоударов ×0,90. Если подмастерьев нет — нанимает одного.", 2600, 17, "bolt"),
            new UpgradeDef("Закалённый подмастерье", "Доля каждого подмастерья +15 п.п. от базы 30%. Если подмастерьев нет — нанимает одного.", 5200, 20, "helper"),
            new UpgradeDef("Бригадир", "Интервал автоударов ×0,90. Если подмастерьев нет — нанимает одного.", 10000, 23, "bolt"),
            new UpgradeDef("Старший подмастерье", "Доля каждого подмастерья +15 п.п. от базы 30%. Если подмастерьев нет — нанимает одного.", 20000, 26, "helper"),
            new UpgradeDef("Спаянная бригада", "Интервал автоударов ×0,90. Если подмастерьев нет — нанимает одного.", 40000, 29, "bolt"),
            new UpgradeDef("Артельный подряд", "Подносчик ставит полено через 0,20 с. Если подносчика ещё нет — нанимает его.", 90000, 32, "wood"),
            new UpgradeDef("Поточная линия", "Доля каждого подмастерья +20 п.п. от базы 30%; подносчик ставит полено через 0,10 с. Если подмастерьев нет — нанимает одного.", 350000, 35, "helper"),
            new UpgradeDef("Лесоповальная артель", "Доля каждого подмастерья +10 п.п.; интервал автоударов ×0,80; подносчик ставит полено через 0,05 с. Если подмастерьев нет — нанимает одного.", 7000000, 39, "helper")
        },
        new[]
        {
            new UpgradeDef("Клеймо гильдии", "+12% монет за полено.", 30, 1, "coin"),
            new UpgradeDef("Гильдейская квитанция", "+12% монет за полено.", 60, 2, "contract"),
            new UpgradeDef("Торговая грамота", "+12% монет за полено.", 120, 4, "contract"),
            new UpgradeDef("Постоянный заказчик", "+12% монет за полено.", 240, 7, "contract"),
            new UpgradeDef("Твёрдый тариф", "+12% монет за полено.", 480, 10, "coin"),
            new UpgradeDef("Купчая грамота", "+12% монет за полено.", 900, 13, "contract"),
            new UpgradeDef("Большой подряд", "+12% монет за полено.", 1800, 16, "contract"),
            new UpgradeDef("Именной заказ", "+12% монет за полено.", 3600, 19, "contract"),
            new UpgradeDef("Долгосрочный договор", "+12% монет за полено.", 7000, 22, "contract"),
            new UpgradeDef("Печать гильдии", "+12% монет за полено.", 16000, 25, "crown"),
            new UpgradeDef("Золотая печать", "+12% монет за полено.", 40000, 28, "crown"),
            new UpgradeDef("Королевский поставщик", "+12% монет за полено.", 160000, 36, "crown"),
            new UpgradeDef("Казначейский приказ", "+12% монет за полено.", 3000000, 40, "crown")
        }
    };

    public static int PlanForShift(int shift)
    {
        int idx = Math.Max(0, Math.Min(Plans.Length - 1, shift - 1));
        return Plans[idx];
    }

    public static int GradeForShift(int shift)
    {
        int latest = 0;
        for (int i = 0; i < Logs.Length; i++)
            if (Logs[i].FirstShift <= shift) latest = i;
        return latest;
    }

    public static int PickGradeForShift(int shift)
    {
        int newest = GradeForShift(shift);
        if (newest <= 0) return 0;
        return UnityEngine.Random.value < 0.6f ? newest : newest - 1;
    }

    public static int TotalSkillCost()
    {
        int total = 0;
        for (int i = 0; i < Skills.Length; i++) total += Skills[i].Cost;
        return total;
    }

    public static int TotalUpgradeCost()
    {
        int total = 0;
        for (int c = 0; c < Upgrades.Length; c++)
            for (int r = 0; r < Upgrades[c].Length; r++) total += Upgrades[c][r].Cost;
        return total;
    }
}
