using System;
using UnityEngine;

namespace ElementMage
{
    // 저장 데이터가 순서로 기억하므로 순서를 바꾸지 않는다 (새 항목은 맨 뒤에)
    public enum UpgradeKind { Health, Power, Guard, Speed, Revive, Learn, Reach, Reroll, Purse, Luck }

    /// <summary>강화 한 줄: 금화로 올리고, 올린 만큼 모든 판에 남는다</summary>
    [Serializable]
    public class UpgradeInfo
    {
        public UpgradeKind kind;
        public string name;
        [Tooltip("무엇이 좋아지는지")] public string text;
        [Tooltip("한 단계마다 늘어나는 양 (0.03 = 3%). 다시 뽑기·부활은 횟수")] public float perLevel;
        public int maxLevel;
        [Tooltip("첫 단계의 값 (금화)")] public int cost;
        [Tooltip("단계가 오를 때마다 더 비싸지는 양")] public int costStep;

        public UpgradeInfo(UpgradeKind kind, string name, string text, float perLevel, int maxLevel, int cost, int costStep)
        {
            this.kind = kind;
            this.name = name;
            this.text = text;
            this.perLevel = perLevel;
            this.maxLevel = maxLevel;
            this.cost = cost;
            this.costStep = costStep;
        }

        bool Counted => kind == UpgradeKind.Reroll || kind == UpgradeKind.Revive;

        /// <summary>level단계에서 다음 단계로 올리는 값</summary>
        public int CostAt(int level) => cost + costStep * level;

        /// <summary>그 단계의 효과를 짧게 적는다 (예: +9%, -3%, 2번)</summary>
        public string Describe(int level) => Counted
            ? Mathf.RoundToInt(perLevel * level) + "번"
            : (level <= 0 ? "" : kind == UpgradeKind.Guard ? "-" : "+") + EquipmentData.Percent(perLevel * level);
    }

    /// <summary>강화의 지금 단계와 효과</summary>
    public static class Upgrades
    {
        public static UpgradeInfo Info(UpgradeKind kind)
        {
            UpgradeInfo[] all = GameManager.Config.growth.upgrades;
            for (int i = 0; i < all.Length; i++)
                if (all[i].kind == kind) return all[i];
            return null;
        }

        public static int Level(UpgradeKind kind)
        {
            UpgradeInfo info = Info(kind);
            return info != null ? Mathf.Min(Inventory.UpgradeLevel(kind), info.maxLevel) : 0;
        }

        /// <summary>지금 단계의 효과 (0.09 = 9%, 횟수는 그대로)</summary>
        public static float Value(UpgradeKind kind)
        {
            UpgradeInfo info = Info(kind);
            return info != null ? info.perLevel * Level(kind) : 0f;
        }

        public static int Count(UpgradeKind kind) => Mathf.RoundToInt(Value(kind));

        /// <summary>지금 금화로 올릴 수 있는 강화가 있는지</summary>
        public static bool AnyReady()
        {
            UpgradeInfo[] all = GameManager.Config.growth.upgrades;
            for (int i = 0; i < all.Length; i++)
            {
                int level = Level(all[i].kind);
                if (level < all[i].maxLevel && Inventory.Gold >= all[i].CostAt(level)) return true;
            }
            return false;
        }
    }
}
