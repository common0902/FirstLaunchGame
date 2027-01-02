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
        [Tooltip("그 맵의 원소가 나올 확률. 나머지는 다른 원소가 고르게 나눠 갖는다")]
        [Range(0f, 1f)] public float stageElementChance = 0.8f;
        public GradeOdds elementOdds = new GradeOdds(0.9f, 0.1f, 0f, 0f, 0f);

        [Header("상점")]
        public int equipmentBoxPrice = 300;
        public int elementBoxPrice = 300;
        [Tooltip("일반 상자의 등급 확률 (챕터와 상관없이 고정)")]
        public GradeOdds boxOdds = new GradeOdds(0.9f, 0.1f, 0f, 0f, 0f);
        [Tooltip("고급 상자의 값 (장비·원소 공통)")]
        public int premiumBoxPrice = 900;
        [Tooltip("고급 상자의 등급 확률 (챕터와 상관없이 고정)")]
        public GradeOdds premiumBoxOdds = new GradeOdds(0f, 0.6f, 0.3f, 0.09f, 0.01f);

        public int BoxPrice(bool element, bool premium) => premium ? premiumBoxPrice : element ? elementBoxPrice : equipmentBoxPrice;
        public GradeOdds BoxOdds(bool premium) => premium ? premiumBoxOdds : boxOdds;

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
    /// 가진 금화·장비·원소. 종류마다 등급별 개수를 세고, 효과는 언제나 가진 것 중 가장 높은 등급으로 정해진다.
    /// 한 덩어리(JSON)로 저장해서 나중에 서버 저장으로 옮기기 쉽게 한다.
    /// </summary>
    public static class Inventory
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
            public List<Entry> items = new List<Entry>();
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

        // ------------------------------------------------------------------ 금화

        public static int Gold => Data.gold;

        public static void AddGold(int amount)
        {
            if (amount <= 0) return;
            Data.gold += amount;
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

        /// <summary>상자를 산다. 값을 치르는 것과 물건을 받는 것이 한 번에 저장된다.</summary>
        /// <returns>금화가 모자라면 false</returns>
        public static bool BuyBox(GameDatabase db, bool elementBox, bool premium, out ItemStack item)
        {
            GrowthSettings s = Settings;
            int price = s.BoxPrice(elementBox, premium);
            GradeOdds odds = s.BoxOdds(premium);
            item = default;
            if (Data.gold < price) return false;
            item = elementBox ? Rewards.RollElement(Element.None, 0f, odds) : Rewards.RollEquipment(db, odds);
            Data.gold -= price;
            item = Add(item);
            return true;
        }
    }

    /// <summary>한 판이 끝나고 받은 것</summary>
    public class RunReward
    {
        public int gold;
        public readonly List<ItemStack> items = new List<ItemStack>();
    }

    /// <summary>보상 계산과 뽑기</summary>
    public static class Rewards
    {
        public static int GoldFor(GrowthSettings s, float elapsed, float runDuration, int elites, bool bossKilled)
        {
            int ticks = Mathf.FloorToInt(Mathf.Min(elapsed, runDuration) / Mathf.Max(0.1f, s.goldInterval));
            return ticks * s.goldPerInterval + elites * s.goldPerElite + (bossKilled ? s.goldForBoss : 0);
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
            GradeOdds odds = stage != null ? stage.equipmentOdds : s.boxOdds;
            for (int i = 0; i < s.winEquipment; i++) reward.items.Add(Inventory.Add(RollEquipment(db, odds)));
            for (int i = 0; i < s.winElements; i++)
                reward.items.Add(Inventory.Add(RollElement(stage != null ? stage.element : Element.None, s.stageElementChance, s.elementOdds)));
            return reward;
        }
    }
}
