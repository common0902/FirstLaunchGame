using System;
using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    // 저장 데이터가 정수 값으로 기억하므로 순서를 바꾸지 않는다
    public enum Grade { Normal, Rare, Hero, Legend, Unique }

    /// <summary>등급의 이름과 색</summary>
    public static class GradeInfo
    {
        public const int Count = 5;
        static readonly string[] Names = { "일반", "희귀", "영웅", "전설", "유니크" };
        static readonly Color[] Colors = { UiColor.Rgb(0x8fa39a), UiColor.Rgb(0x3f8fd0), UiColor.Rgb(0x9560c8), UiColor.Rgb(0xeda63a), UiColor.Rgb(0xd8483a) };

        public static string Name(Grade g) => Names[(int)g];
        public static Color ColorOf(Grade g) => Colors[(int)g];
        /// <summary>물건 뒤 원판의 색: 종이색에 등급 색을 옅게 탄다</summary>
        public static Color BackOf(Grade g) => Color.Lerp(UiColor.Rgb(0xf4efdb), Colors[(int)g], g == Grade.Normal ? 0.34f : 0.46f);
    }

    /// <summary>등급이 나올 확률. 합이 1이 아니어도 비율대로 나온다.</summary>
    [Serializable]
    public struct GradeOdds
    {
        public float normal, rare, hero, legend, unique;

        public GradeOdds(float n, float r, float h, float l, float u)
        {
            normal = n; rare = r; hero = h; legend = l; unique = u;
        }

        public float Weight(int i) => Mathf.Max(0f, i == 0 ? normal : i == 1 ? rare : i == 2 ? hero : i == 3 ? legend : unique);

        /// <summary>실제로 나올 확률 (0~1). 화면에 보여 주는 값과 뽑는 값이 같은 곳에서 나온다</summary>
        public float Chance(int i)
        {
            float total = 0f;
            for (int k = 0; k < GradeInfo.Count; k++) total += Weight(k);
            return total > 0f ? Weight(i) / total : i == 0 ? 1f : 0f;
        }

        /// <summary>나올 수 있는 가장 낮은 등급</summary>
        public Grade Lowest
        {
            get
            {
                for (int i = 0; i < GradeInfo.Count; i++) if (Weight(i) > 0f) return (Grade)i;
                return Grade.Normal;
            }
        }

        public Grade Roll()
        {
            float roll = UnityEngine.Random.value;
            int last = 0;
            for (int i = 0; i < GradeInfo.Count; i++)
            {
                float c = Chance(i);
                if (c <= 0f) continue;
                last = i;
                if (roll < c) return (Grade)i;
                roll -= c;
            }
            return (Grade)last;
        }
    }

    public enum BoxTier { Normal, Premium, Royal }

    /// <summary>상자 값을 치르는 방법</summary>
    public enum BoxPay { Gold, Gems, Ad }

    /// <summary>상자 하나의 값. 적힌 방법 중 하나를 골라 치른다 (0이면 그 방법으로는 살 수 없다)</summary>
    [Serializable]
    public struct BoxCost
    {
        public int gold, gems;
        [Tooltip("광고를 보고 여는 횟수 (하루, 장비·원소 따로)")] public int adsPerDay;
        public BoxCost(int gold, int gems, int adsPerDay) { this.gold = gold; this.gems = gems; this.adsPerDay = adsPerDay; }
        public bool Takes(BoxPay pay) => (pay == BoxPay.Gold ? gold : pay == BoxPay.Gems ? gems : adsPerDay) > 0;
    }

    public static class BoxInfo
    {
        static readonly string[] Names = { "일반 상자", "고급 상자", "왕실 상자" };
        public static string Name(BoxTier tier) => Names[(int)tier];
    }

    /// <summary>보석으로 바꾸는 금화</summary>
    [Serializable]
    public struct GoldPack
    {
        public int gold, gems;
        public GoldPack(int gold, int gems) { this.gold = gold; this.gems = gems; }
    }

    /// <summary>돈으로 사는 보석 (결제는 아직 연결하지 않았다)</summary>
    [Serializable]
    public struct GemPack
    {
        public int gems;
        [Tooltip("화면에 적는 값 (원)")] public int won;
        public GemPack(int gems, int won) { this.gems = gems; this.won = won; }
    }

    /// <summary>돈으로 사는 꾸러미 (결제는 아직 연결하지 않았다)</summary>
    [Serializable]
    public struct StarterPack
    {
        public int gems, gold, royalBoxes;
        [Tooltip("화면에 적는 값 (원)")] public int won;
        public StarterPack(int gems, int gold, int royalBoxes, int won) { this.gems = gems; this.gold = gold; this.royalBoxes = royalBoxes; this.won = won; }
    }

    /// <summary>등급·합성·보상·상점 수치 (GameConfig에 들어 있다)</summary>
    [Serializable]
    public class GrowthSettings
    {
        [Tooltip("등급별 장비 효과 배율 (일반·희귀·영웅·전설·유니크). 1 = 장비 에셋에 적힌 값")]
        public float[] equipmentPower = { 0.6f, 1f, 1.4f, 1.8f, 2.4f };
        [Tooltip("등급별 원소 스킬 피해 증가 (0.1 = +10%)")]
        public float[] elementDamage = { 0f, 0.1f, 0.2f, 0.35f, 0.5f };
        [Tooltip("같은 종류·같은 등급을 이만큼 모으면 한 등급 오른다")]
        public int mergeCount = 3;
        [Tooltip("처음에 가지고 시작하는 장비 (에셋 이름, 일반 등급)")]
        public string startEquipment = "Equip_Staff";

        [Header("한 판의 금화")]
        [Tooltip("이만큼(초) 살아남을 때마다. 보스가 나온 뒤의 시간은 세지 않는다")]
        public float goldInterval = 10f;
        public int goldPerInterval = 3;
        public int goldPerElite = 20;
        public int goldForBoss = 100;

        [Header("이겼을 때 받는 것 (장비 등급 확률은 스테이지마다 다르다)")]
        public int winEquipment = 3;
        public int winElements = 1;
        [Tooltip("스테이지를 처음 이겼을 때 한 번만 받는 보석")]
        public int firstWinGems = 30;
        [Tooltip("그 맵의 원소가 나올 확률. 나머지는 다른 원소가 고르게 나눠 갖는다")]
        [Range(0f, 1f)] public float stageElementChance = 0.8f;
        public GradeOdds elementOdds = new GradeOdds(0.9f, 0.1f, 0f, 0f, 0f);

        [Header("상점 (상자 값은 장비·원소가 같다)")]
        [Tooltip("일반 상자: 광고 또는 금화 조금")]
        public BoxCost normalBoxCost = new BoxCost(300, 0, 3);
        [Tooltip("일반 상자의 등급 확률 (챕터와 상관없이 고정)")]
        public GradeOdds boxOdds = new GradeOdds(0.85f, 0.14f, 0.01f, 0f, 0f);
        [Tooltip("고급 상자: 금화 많이 또는 보석")]
        public BoxCost premiumBoxCost = new BoxCost(1500, 150, 0);
        [Tooltip("고급 상자의 등급 확률 (챕터와 상관없이 고정)")]
        public GradeOdds premiumBoxOdds = new GradeOdds(0f, 0.56f, 0.32f, 0.1f, 0.02f);
        [Tooltip("왕실 상자: 금화 아주 많이 또는 보석 많이")]
        public BoxCost royalBoxCost = new BoxCost(10000, 300, 0);
        [Tooltip("왕실 상자의 등급 확률 (챕터와 상관없이 고정)")]
        public GradeOdds royalBoxOdds = new GradeOdds(0f, 0f, 0.6f, 0.32f, 0.08f);
        [Tooltip("보석으로 바꾸는 금화 (싼 것부터)")]
        public GoldPack[] goldPacks = { new GoldPack(1000, 100), new GoldPack(5500, 500), new GoldPack(12000, 1000) };

        [Header("돈으로 사는 상품 (자리만 있다. 결제는 아직 연결하지 않았다)")]
        public StarterPack starterPack = new StarterPack(500, 3000, 1, 5900);
        public GemPack[] gemPacks =
        {
            new GemPack(100, 1500), new GemPack(330, 4400), new GemPack(900, 11000),
            new GemPack(1900, 22000), new GemPack(5000, 55000), new GemPack(11000, 119000)
        };

        [Header("강화 탭 (금화로 올리고 모든 판에 남는다)")]
        public UpgradeInfo[] upgrades =
        {
            new UpgradeInfo(UpgradeKind.Health, "체력", "최대 체력", 0.03f, 10, 150, 100),
            new UpgradeInfo(UpgradeKind.Power, "공격", "모든 스킬 피해", 0.02f, 10, 200, 150),
            new UpgradeInfo(UpgradeKind.Guard, "방어", "받는 피해 감소", 0.015f, 10, 150, 100),
            new UpgradeInfo(UpgradeKind.Speed, "이동", "이동 속도", 0.02f, 5, 200, 200),
            new UpgradeInfo(UpgradeKind.Revive, "부활", "쓰러져도 다시 일어나기", 1f, 1, 3000, 0),
            new UpgradeInfo(UpgradeKind.Learn, "배움", "얻는 경험치", 0.03f, 5, 250, 250),
            new UpgradeInfo(UpgradeKind.Reach, "손길", "경험치를 줍는 거리", 0.1f, 5, 100, 100),
            new UpgradeInfo(UpgradeKind.Reroll, "다시 뽑기", "한 판에 카드를 새로 뽑기", 1f, 3, 500, 1000),
            new UpgradeInfo(UpgradeKind.Purse, "금화", "판마다 버는 금화", 0.04f, 5, 200, 200),
            new UpgradeInfo(UpgradeKind.Luck, "행운", "이겼을 때 장비 하나 더", 0.06f, 5, 300, 300)
        };
        [Tooltip("부활할 때 채워지는 체력 비율")]
        [Range(0.1f, 1f)] public float reviveHealth = 0.5f;
        [Tooltip("부활한 뒤 맞지 않는 시간(초)")]
        public float reviveSafeTime = 2.5f;

        public BoxCost CostOf(BoxTier tier) => tier == BoxTier.Royal ? royalBoxCost : tier == BoxTier.Premium ? premiumBoxCost : normalBoxCost;
        public GradeOdds BoxOdds(BoxTier tier) => tier == BoxTier.Royal ? royalBoxOdds : tier == BoxTier.Premium ? premiumBoxOdds : boxOdds;

        public float EquipmentPower(Grade g) => At(equipmentPower, g, 1f);
        public float ElementDamage(Grade g) => At(elementDamage, g, 0f);

        static float At(float[] table, Grade g, float fallback)
        {
            if (table == null || table.Length == 0) return fallback;
            return table[Mathf.Min((int)g, table.Length - 1)];
        }
    }

    /// <summary>장비 또는 원소 한 가지와 그 등급</summary>
    public struct ItemStack
    {
        public EquipmentData equipment;     // null이면 원소
        public Element element;
        public Grade grade;
        public int count;
        /// <summary>처음 얻은 종류이거나 가진 것보다 높은 등급</summary>
        public bool isNew;

        public ItemStack(EquipmentData e, Grade g, int n = 1) { equipment = e; element = Element.None; grade = g; count = n; isNew = false; }
        public ItemStack(Element e, Grade g, int n = 1) { equipment = null; element = e; grade = g; count = n; isNew = false; }

        public bool IsElement => equipment == null;
        public string Id => equipment != null ? equipment.Id : Inventory.ElementId(element);
        public string Name => equipment != null ? equipment.displayName : ElementInfo.Name(element) + " 원소";
        public Sprite Icon(GameDatabase db) => equipment != null ? equipment.icon : element == Element.Water ? db.waterItem : element == Element.Grass ? db.grassItem : db.fireItem;

        /// <summary>그 등급일 때의 효과 문장</summary>
        public string Effect(GrowthSettings s, Grade g) => equipment != null
            ? equipment.Describe(s.EquipmentPower(g))
            : ElementInfo.Name(element) + " 스킬 피해 +" + EquipmentData.Percent(s.ElementDamage(g));
    }

    /// <summary>
    /// 가진 금화·보석·강화·장비·원소. 종류마다 등급별 개수를 세고, 효과는 언제나 가진 것 중 가장 높은 등급으로 정해진다.
    /// 한 덩어리(JSON)로 저장해서 나중에 서버 저장으로 옮기기 쉽게 한다.
    /// </summary>
    public static partial class Inventory
    {
        const string Key = "EM_Growth";

        [Serializable]
        class Entry
        {
            public string id;
            public int[] counts = new int[GradeInfo.Count];
        }

        [Serializable]
        class Save
        {
            public int version = 1;
            public int gold;
            public int gems;
            public int[] upgrades = new int[0];      // UpgradeKind 순서의 단계
            public int adDay;                        // 마지막으로 광고 상자를 연 날 (20270102 꼴)
            public int[] adBoxes = new int[2];       // 그날 광고로 연 상자 수 (장비, 원소)
            public List<Entry> items = new List<Entry>();
            // 매일 할 거리 (Daily.cs)
            public int questDay;                     // 지금 걸린 의뢰의 날짜
            public int questSeed;                    // 그날의 의뢰를 고르는 번호
            public int[] questCounts = new int[0];
            public int questTaken;                   // 받은 보상 (자리마다 한 비트, 마지막은 셋을 모두 마친 보상)
            public int giftDay;                      // 마지막으로 출석 선물을 받은 날
            public int giftCount;
            public List<string> firstWins = new List<string>();      // 첫 승리 보석을 받은 스테이지 (에셋 이름)
        }

        static Save data;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => data = null;

        public static string ElementId(Element e) => "Element_" + e;

        static GrowthSettings Settings => GameManager.Config.growth;

        static Save Data
        {
            get
            {
                if (data == null) Load();
                return data;
            }
        }

        static void Load()
        {
            string json = PlayerPrefs.GetString(Key, "");
            if (json != "")
            {
                try { data = JsonUtility.FromJson<Save>(json); }
                catch (Exception e)
                {
                    // 읽지 못한 저장은 지우지 않고 따로 남겨 둔다
                    Debug.LogWarning("성장 저장을 읽지 못해 새로 시작합니다: " + e.Message);
                    PlayerPrefs.SetString(Key + "_Broken", json);
                    data = null;
                }
            }
            if (data != null && data.items != null)
            {
                for (int i = 0; i < data.items.Count; i++)
                    if (data.items[i].counts == null || data.items[i].counts.Length != GradeInfo.Count)
                        Array.Resize(ref data.items[i].counts, GradeInfo.Count);
                return;
            }

            // 새 플레이어: 일반 지팡이 하나와 일반 원소 세 개
            data = new Save();
            EquipmentData start = FindEquipment(GameManager.Db, Settings.startEquipment);
            if (start != null)
            {
                Slot(start.Id).counts[0] = 1;
                if (Count(SaveData.GetEquipped(start.slot), true) == 0) SaveData.SetEquipped(start.slot, start.Id);
            }
            for (int i = 0; i < ElementInfo.Playable.Length; i++) Slot(ElementId(ElementInfo.Playable[i])).counts[0] = 1;
            Store();
        }

        static void Store()
        {
            PlayerPrefs.SetString(Key, JsonUtility.ToJson(data));
            PlayerPrefs.Save();
        }

        static Entry Find(string id)
        {
            List<Entry> items = Data.items;
            for (int i = 0; i < items.Count; i++)
                if (items[i].id == id) return items[i];
            return null;
        }

        static Entry Slot(string id)
        {
            Entry e = Find(id);
            if (e == null)
            {
                e = new Entry { id = id };
                Data.items.Add(e);
            }
            return e;
        }

        static EquipmentData FindEquipment(GameDatabase db, string id)
        {
            if (db == null || db.equipment == null || string.IsNullOrEmpty(id)) return null;
            for (int i = 0; i < db.equipment.Count; i++)
                if (db.equipment[i] != null && db.equipment[i].Id == id) return db.equipment[i];
            return null;
        }

        // ------------------------------------------------------------------ 금화와 보석

        public static int Gold => Data.gold;

        public static void AddGold(int amount)
        {
            if (amount <= 0) return;
            Data.gold += amount;
            Store();
        }

        public static int Gems => Data.gems;

        public static void AddGems(int amount)
        {
            if (amount <= 0) return;
            Data.gems += amount;
            Store();
        }

        /// <summary>그 스테이지에서 아직 받을 수 있는 첫 승리 보석 (이미 받았으면 0)</summary>
        public static int FirstWinGems(StageData stage)
        {
            if (stage == null) return 0;
            List<string> done = Data.firstWins;
            return done != null && done.Contains(stage.name) ? 0 : Mathf.Max(0, Settings.firstWinGems);
        }

        /// <summary>첫 승리 보석을 넣는다. 받은 기록과 보석이 한 번에 저장된다</summary>
        /// <returns>받은 보석</returns>
        public static int TakeFirstWin(StageData stage)
        {
            int amount = FirstWinGems(stage);
            if (amount <= 0) return 0;
            if (Data.firstWins == null) Data.firstWins = new List<string>();
            Data.firstWins.Add(stage.name);
            AddGems(amount);
            return amount;
        }

        // ------------------------------------------------------------------ 강화

        public static int UpgradeLevel(UpgradeKind kind)
        {
            int[] levels = Data.upgrades;
            return levels != null && (int)kind < levels.Length ? levels[(int)kind] : 0;
        }

        /// <returns>이미 최대이거나 금화가 모자라면 false</returns>
        public static bool BuyUpgrade(UpgradeKind kind)
        {
            UpgradeInfo info = Upgrades.Info(kind);
            int level = Upgrades.Level(kind);
            if (info == null || level >= info.maxLevel || Data.gold < info.CostAt(level)) return false;
            Data.gold -= info.CostAt(level);
            SetUpgrade(kind, level + 1);
            return true;
        }

        /// <summary>단계를 바로 정한다 (구매와 테스트용)</summary>
        public static void SetUpgrade(UpgradeKind kind, int level)
        {
            if (Data.upgrades == null) Data.upgrades = new int[0];
            if ((int)kind >= Data.upgrades.Length) Array.Resize(ref Data.upgrades, (int)kind + 1);
            Data.upgrades[(int)kind] = Mathf.Max(0, level);
            Store();
        }

        // ------------------------------------------------------------------ 가진 것

        public static int Count(string id, Grade g)
        {
            Entry e = Find(id);
            return e != null ? e.counts[(int)g] : 0;
        }

        static int Count(string id, bool all)
        {
            Entry e = string.IsNullOrEmpty(id) ? null : Find(id);
            int n = 0;
            if (e != null) for (int i = 0; i < e.counts.Length; i++) n += e.counts[i];
            return n;
        }

        public static bool Owned(string id) => Count(id, true) > 0;

        /// <summary>가진 것 중 가장 높은 등급 (없으면 일반)</summary>
        public static Grade Best(string id)
        {
            Entry e = Find(id);
            if (e != null)
                for (int i = e.counts.Length - 1; i > 0; i--)
                    if (e.counts[i] > 0) return (Grade)i;
            return Grade.Normal;
        }

        /// <summary>그 칸에 낀 장비 (가지고 있지 않으면 null)</summary>
        public static EquipmentData Equipped(GameDatabase db, EquipSlot slot)
        {
            EquipmentData e = FindEquipment(db, SaveData.GetEquipped(slot));
            return e != null && e.slot == slot && Owned(e.Id) ? e : null;
        }

        public static float ElementBonus(Element e) => Settings.ElementDamage(Best(ElementId(e)));

        /// <summary>얻은 것을 넣는다. 비어 있는 칸의 장비면 바로 낀다.</summary>
        public static ItemStack Add(ItemStack item)
        {
            item.isNew = !Owned(item.Id) || item.grade > Best(item.Id);
            Slot(item.Id).counts[(int)item.grade] += item.count;
            if (item.equipment != null && Equipped(GameManager.Db, item.equipment.slot) == null)
                SaveData.SetEquipped(item.equipment.slot, item.Id);
            Store();
            return item;
        }

        // ------------------------------------------------------------------ 합성

        public static bool CanMerge(string id, Grade g) =>
            g < Grade.Unique && Settings.mergeCount > 1 && Count(id, g) >= Settings.mergeCount;

        /// <summary>합성할 수 있는 가장 낮은 등급을 찾는다</summary>
        public static bool TryMergeable(string id, out Grade grade)
        {
            for (int i = 0; i < GradeInfo.Count; i++)
            {
                grade = (Grade)i;
                if (CanMerge(id, grade)) return true;
            }
            grade = Grade.Normal;
            return false;
        }

        /// <summary>같은 등급 여러 개를 다음 등급 하나로 바꾼다</summary>
        public static bool Merge(string id, Grade g)
        {
            if (!CanMerge(id, g)) return false;
            Entry e = Find(id);
            e.counts[(int)g] -= Settings.mergeCount;
            e.counts[(int)g + 1]++;
            Store();
            return true;
        }

        /// <summary>할 수 있는 합성을 낮은 등급부터 모두 하고, 새로 생겨 남아 있는 것만 돌려준다</summary>
        public static List<ItemStack> MergeAll(GameDatabase db)
        {
            var made = new List<ItemStack>();
            for (int i = 0; i < db.equipment.Count; i++)
                if (db.equipment[i] != null) MergeKind(new ItemStack(db.equipment[i], Grade.Normal), made);
            for (int i = 0; i < ElementInfo.Playable.Length; i++)
                MergeKind(new ItemStack(ElementInfo.Playable[i], Grade.Normal), made);
            return made;
        }

        static void MergeKind(ItemStack kind, List<ItemStack> made)
        {
            var created = new int[GradeInfo.Count];
            Grade before = Best(kind.Id);
            for (int g = 0; g < GradeInfo.Count - 1; g++)
                while (Merge(kind.Id, (Grade)g)) created[g + 1]++;
            for (int g = GradeInfo.Count - 1; g > 0; g--)
            {
                int left = Mathf.Min(created[g], Count(kind.Id, (Grade)g));
                if (left <= 0) continue;
                kind.grade = (Grade)g;
                kind.count = left;
                kind.isNew = kind.grade > before;
                made.Add(kind);
            }
        }

        // ------------------------------------------------------------------ 상점

        static int Today
        {
            get
            {
                DateTime now = Now;
                return now.Year * 10000 + now.Month * 100 + now.Day;
            }
        }

        /// <summary>오늘 광고를 보고 더 열 수 있는 일반 상자 수. 날짜가 바뀌면 다시 찬다</summary>
        public static int AdBoxesLeft(bool elementBox)
        {
            int used = Data.adDay == Today && Data.adBoxes != null && Data.adBoxes.Length == 2 ? Data.adBoxes[elementBox ? 1 : 0] : 0;
            return Mathf.Max(0, Settings.normalBoxCost.adsPerDay - used);
        }

        /// <summary>테스트용: 오늘 본 광고 횟수를 지운다</summary>
        public static void DebugResetAds()
        {
            Data.adDay = 0;
            Store();
        }

        public static bool CanPay(bool elementBox, BoxTier tier, BoxPay pay)
        {
            BoxCost cost = Settings.CostOf(tier);
            if (!cost.Takes(pay)) return false;
            return pay == BoxPay.Gold ? Data.gold >= cost.gold : pay == BoxPay.Gems ? Data.gems >= cost.gems : AdBoxesLeft(elementBox) > 0;
        }

        /// <summary>상자를 산다. 값을 치르는 것과 물건을 받는 것이 한 번에 저장된다. 광고는 끝까지 본 뒤에 부른다.</summary>
        /// <returns>값을 치를 수 없으면 false</returns>
        public static bool BuyBox(GameDatabase db, bool elementBox, BoxTier tier, BoxPay pay, out ItemStack item)
        {
            item = default;
            if (!CanPay(elementBox, tier, pay)) return false;
            GrowthSettings s = Settings;
            BoxCost cost = s.CostOf(tier);
            GradeOdds odds = s.BoxOdds(tier);
            item = elementBox ? Rewards.RollElement(Element.None, 0f, odds) : Rewards.RollEquipment(db, odds);
            if (pay == BoxPay.Gold) Data.gold -= cost.gold;
            else if (pay == BoxPay.Gems) Data.gems -= cost.gems;
            else
            {
                if (Data.adDay != Today || Data.adBoxes == null || Data.adBoxes.Length != 2) Data.adBoxes = new int[2];
                Data.adDay = Today;
                Data.adBoxes[elementBox ? 1 : 0]++;
            }
            item = Add(item);
            return true;
        }

        /// <summary>보석을 금화로 바꾼다</summary>
        /// <returns>보석이 모자라면 false</returns>
        public static bool BuyGold(GoldPack pack)
        {
            if (pack.gold <= 0 || Data.gems < pack.gems) return false;
            Data.gems -= pack.gems;
            Data.gold += pack.gold;
            Store();
            return true;
        }
    }

    /// <summary>한 판이 끝나고 받은 것</summary>
    public class RunReward
    {
        public int gold;
        /// <summary>그 스테이지를 처음 이겨서 받은 보석</summary>
        public int gems;
        /// <summary>이 판으로 새로 마친 오늘의 의뢰 수</summary>
        public int quests;
        public readonly List<ItemStack> items = new List<ItemStack>();
    }

    /// <summary>보상 계산과 뽑기</summary>
    public static class Rewards
    {
        public static int GoldFor(GrowthSettings s, float elapsed, float runDuration, int elites, bool bossKilled)
        {
            int ticks = Mathf.FloorToInt(Mathf.Min(elapsed, runDuration) / Mathf.Max(0.1f, s.goldInterval));
            int gold = ticks * s.goldPerInterval + elites * s.goldPerElite + (bossKilled ? s.goldForBoss : 0);
            return Mathf.RoundToInt(gold * (1f + Upgrades.Value(UpgradeKind.Purse)));
        }

        public static ItemStack RollEquipment(GameDatabase db, GradeOdds odds) =>
            new ItemStack(db.equipment[UnityEngine.Random.Range(0, db.equipment.Count)], odds.Roll());

        /// <param name="favored">잘 나오는 원소. None이면 셋이 고르게 나온다</param>
        public static ItemStack RollElement(Element favored, float chance, GradeOdds odds)
        {
            Element[] all = ElementInfo.Playable;
            Element pick = favored;
            if (!ElementInfo.IsPlayable(favored)) pick = all[UnityEngine.Random.Range(0, all.Length)];
            else if (UnityEngine.Random.value >= chance)
                do pick = all[UnityEngine.Random.Range(0, all.Length)]; while (pick == favored);
            return new ItemStack(pick, odds.Roll());
        }

        /// <summary>한 판의 보상을 정해 바로 넣는다 (결과 화면에서 앱을 꺼도 사라지지 않게)</summary>
        public static RunReward Give(GameDatabase db, StageData stage, float elapsed, float runDuration, int elites, bool victory)
        {
            GrowthSettings s = db.config.growth;
            var reward = new RunReward { gold = GoldFor(s, elapsed, runDuration, elites, victory) };
            Inventory.AddGold(reward.gold);
            if (!victory) return reward;
            reward.gems = Inventory.TakeFirstWin(stage);
            GradeOdds odds = stage != null ? stage.equipmentOdds : s.boxOdds;
            int equipment = s.winEquipment + (UnityEngine.Random.value < Upgrades.Value(UpgradeKind.Luck) ? 1 : 0);
            for (int i = 0; i < equipment; i++) reward.items.Add(Inventory.Add(RollEquipment(db, odds)));
            for (int i = 0; i < s.winElements; i++)
                reward.items.Add(Inventory.Add(RollElement(stage != null ? stage.element : Element.None, s.stageElementChance, s.elementOdds)));
            return reward;
        }
    }
}
