using System;
using UnityEngine;

namespace ElementMage
{
    // 저장과 에셋이 숫자로 기억하므로 새 항목은 항상 끝에 추가한다
    public enum QuestKind { Kill, Survive, Elite, React, Element, Boss, Relic, Level }
    public enum GiftKind { Gold, Gems, EquipmentBox, ElementBox }

    /// <summary>의뢰 한 가지: 무엇을 얼마나</summary>
    [Serializable]
    public struct QuestInfo
    {
        public QuestKind kind;
        [Tooltip("목표. 시간(Survive·Element)은 초, 나머지는 개수. Level은 한 판에서 도달할 레벨")] public int target;

        public QuestInfo(QuestKind kind, int target) { this.kind = kind; this.target = target; }

        public bool IsTime => kind == QuestKind.Survive || kind == QuestKind.Element;
    }

    /// <summary>출석 선물 하나</summary>
    [Serializable]
    public struct DailyGift
    {
        public GiftKind kind;
        [Tooltip("금화나 보석의 양 (상자는 쓰지 않는다)")] public int amount;
        [Tooltip("상자의 등급 (금화·보석은 쓰지 않는다)")] public BoxTier tier;

        public DailyGift(GiftKind kind, int amount, BoxTier tier = BoxTier.Normal) { this.kind = kind; this.amount = amount; this.tier = tier; }

        public bool IsBox => kind == GiftKind.EquipmentBox || kind == GiftKind.ElementBox;
        public bool IsElementBox => kind == GiftKind.ElementBox;
    }

    /// <summary>매일 새로 거는 의뢰 셋과 출석 선물</summary>
    [Serializable]
    public class DailySettings
    {
        [Header("오늘의 의뢰 (줄마다 하나씩, 날짜에 따라 차례로 바뀐다)")]
        [Tooltip("싸우다 보면 저절로 차는 것")]
        public QuestInfo[] fight =
        {
            new QuestInfo(QuestKind.Kill, 4000), new QuestInfo(QuestKind.Elite, 6), new QuestInfo(QuestKind.Survive, 720), new QuestInfo(QuestKind.React, 1500)
        };
        [Tooltip("오늘의 원소로 싸우기. 원소는 불·물·풀이 날마다 차례로 바뀐다")]
        public QuestInfo[] element = { new QuestInfo(QuestKind.Element, 480) };
        [Tooltip("한 번 노려 볼 만한 것")]
        public QuestInfo[] goal = { new QuestInfo(QuestKind.Boss, 1), new QuestInfo(QuestKind.Relic, 5), new QuestInfo(QuestKind.Level, 35) };
        [Tooltip("의뢰 하나를 마칠 때마다 받는 금화")] public int questGold = 150;
        [Tooltip("셋을 모두 마치면 받는 보석")] public int allGems = 20;

        [Header("출석 선물 (한 바퀴를 돌면 처음부터. 빠진 날이 있어도 이어진다)")]
        public DailyGift[] gifts =
        {
            new DailyGift(GiftKind.Gold, 300), new DailyGift(GiftKind.ElementBox, 0), new DailyGift(GiftKind.Gems, 20), new DailyGift(GiftKind.Gold, 500),
            new DailyGift(GiftKind.EquipmentBox, 0), new DailyGift(GiftKind.Gems, 30), new DailyGift(GiftKind.EquipmentBox, 0, BoxTier.Premium)
        };
    }

    /// <summary>한 판에서 한 일 (의뢰를 채우는 데 쓴다)</summary>
    public struct RunTally
    {
        public int kills, elites, reactions, relics, level;
        public float seconds;
        public bool victory;
        public Element a, b;
    }

    /// <summary>
    /// 오늘의 의뢰와 출석 선물. 다른 성장 저장과 한 덩어리로 저장된다.
    /// 날짜는 기기의 시계를 따르고, 시계가 거꾸로 가면 새로 주지 않고 하던 것을 이어 간다.
    /// </summary>
    public static partial class Inventory
    {
        public const int QuestCount = 3;
        const int AllBit = 1 << QuestCount;

        static DailySettings Daily => GameManager.Config.daily;

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        static int debugDays;
        static DateTime Now => DateTime.Now.AddDays(debugDays);

        /// <summary>시험용: 다음 날이 된 것으로 친다. 게임을 다시 켜면 오늘로 돌아온다</summary>
        public static void DebugNextDay()
        {
            debugDays++;
            CheckDay();
        }

        /// <summary>시험용: 오늘의 의뢰를 모두 마친 상태로 만든다</summary>
        public static void DebugFinishQuests()
        {
            CheckDay();
            for (int i = 0; i < QuestCount; i++) Data.questCounts[i] = Quest(i).target;
            Store();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetDebugDays() => debugDays = 0;
#else
        static DateTime Now => DateTime.Now;
#endif

        // ------------------------------------------------------------------ 날짜

        /// <summary>날짜가 바뀌었으면 새 의뢰를 건다. 마치고도 받지 않은 보상은 사라지지 않게 먼저 넣어 준다</summary>
        /// <returns>새 날이 되었으면 true</returns>
        public static bool CheckDay()
        {
            int today = Today;
            bool ready = Data.questCounts != null && Data.questCounts.Length == QuestCount;
            if (ready && Data.questDay == today) return false;
            if (ready && Data.questDay > today)
            {
                // 시계를 되돌렸다: 하던 의뢰를 그대로 두고 날짜만 맞춘다 (내일이 되면 다시 새로 걸린다)
                Data.questDay = today;
                Data.giftDay = Mathf.Min(Data.giftDay, today);
                Store();
                return false;
            }
            if (ready) PayLeft();
            Data.questDay = today;
            Data.questSeed = (Now.Date - new DateTime(2026, 1, 1)).Days;
            Data.questCounts = new int[QuestCount];
            Data.questTaken = 0;
            Store();
            return true;
        }

        static void PayLeft()
        {
            for (int i = 0; i < QuestCount; i++)
                if (QuestDone(i) && !QuestTaken(i)) Data.gold += Daily.questGold;
            if (AllDone && !AllTaken) Data.gems += Daily.allGems;
        }

        // ------------------------------------------------------------------ 의뢰

        /// <summary>오늘의 의뢰 (0 싸움, 1 원소, 2 도전)</summary>
        public static QuestInfo Quest(int slot)
        {
            QuestInfo[] pool = slot == 0 ? Daily.fight : slot == 1 ? Daily.element : Daily.goal;
            if (pool == null || pool.Length == 0) return new QuestInfo(QuestKind.Kill, 1000);
            // 원소는 사흘마다 한 바퀴 도므로, 도전은 그때마다 한 칸씩 밀어 늘 같은 짝으로 나오지 않게 한다
            int day = Mathf.Max(0, Data.questSeed);
            return pool[(slot == 2 ? day + day / ElementInfo.Playable.Length : day) % pool.Length];
        }

        public static Element QuestElement => ElementInfo.Playable[Mathf.Max(0, Data.questSeed) % ElementInfo.Playable.Length];

        public static int QuestProgress(int slot) => Data.questCounts == null || slot >= Data.questCounts.Length ? 0 : Mathf.Min(Data.questCounts[slot], Quest(slot).target);
        public static bool QuestDone(int slot) => QuestProgress(slot) >= Quest(slot).target;
        public static bool QuestTaken(int slot) => (Data.questTaken & (1 << slot)) != 0;

        public static bool AllDone
        {
            get
            {
                for (int i = 0; i < QuestCount; i++) if (!QuestDone(i)) return false;
                return true;
            }
        }

        public static bool AllTaken => (Data.questTaken & AllBit) != 0;

        /// <summary>한 판에서 한 일을 더한다. 자정을 넘겨 끝난 판은 시작한 날의 의뢰로 친다</summary>
        /// <returns>이번 판에 새로 마친 의뢰 수</returns>
        public static int CountRun(RunTally run)
        {
            if (Data.questCounts == null || Data.questCounts.Length != QuestCount) CheckDay();
            int finished = 0;
            for (int i = 0; i < QuestCount; i++)
            {
                bool before = QuestDone(i);
                QuestInfo quest = Quest(i);
                if (quest.kind == QuestKind.Level) Data.questCounts[i] = Mathf.Max(Data.questCounts[i], run.level);
                else Data.questCounts[i] = Mathf.Min(quest.target, Data.questCounts[i] + Gain(quest.kind, run));
                if (!before && QuestDone(i)) finished++;
            }
            Store();
            return finished;
        }

        static int Gain(QuestKind kind, RunTally run)
        {
            switch (kind)
            {
                case QuestKind.Kill: return run.kills;
                case QuestKind.Elite: return run.elites;
                case QuestKind.React: return run.reactions;
                case QuestKind.Relic: return run.relics;
                case QuestKind.Boss: return run.victory ? 1 : 0;
                case QuestKind.Survive: return Mathf.FloorToInt(run.seconds);
                case QuestKind.Element: return run.a == QuestElement || run.b == QuestElement ? Mathf.FloorToInt(run.seconds) : 0;
                default: return 0;
            }
        }

        /// <returns>아직 마치지 않았거나 이미 받았으면 false</returns>
        public static bool TakeQuest(int slot)
        {
            if (!QuestDone(slot) || QuestTaken(slot)) return false;
            Data.questTaken |= 1 << slot;
            Data.gold += Daily.questGold;
            Store();
            return true;
        }

        /// <summary>셋을 모두 마친 보상</summary>
        public static bool TakeAll()
        {
            if (!AllDone || AllTaken) return false;
            Data.questTaken |= AllBit;
            Data.gems += Daily.allGems;
            Store();
            return true;
        }

        // ------------------------------------------------------------------ 출석

        public static bool GiftReady => Daily.gifts.Length > 0 && Data.giftDay < Today;
        /// <summary>지금까지 받은 출석 선물의 수</summary>
        public static int GiftCount => Data.giftCount;

        /// <summary>오늘의 출석 선물을 받는다. 상자면 나온 물건까지 바로 저장된다 (여는 모습은 그다음에 보여 준다)</summary>
        public static bool TakeGift(GameDatabase db, out DailyGift gift, out ItemStack item)
        {
            gift = default;
            item = default;
            if (!GiftReady) return false;
            gift = Daily.gifts[Data.giftCount % Daily.gifts.Length];
            Data.giftDay = Today;
            Data.giftCount++;
            if (gift.IsBox)
            {
                GradeOdds odds = Settings.BoxOdds(gift.tier);
                item = Add(gift.IsElementBox ? Rewards.RollElement(Element.None, 0f, odds) : Rewards.RollEquipment(db, odds));
                return true;
            }
            if (gift.kind == GiftKind.Gems) Data.gems += gift.amount;
            else Data.gold += gift.amount;
            Store();
            return true;
        }

        /// <summary>지금 받을 것이 하나라도 있는지 (로비 버튼의 점)</summary>
        public static bool DailyReady
        {
            get
            {
                if (GiftReady || (AllDone && !AllTaken)) return true;
                for (int i = 0; i < QuestCount; i++) if (QuestDone(i) && !QuestTaken(i)) return true;
                return false;
            }
        }
    }
}
