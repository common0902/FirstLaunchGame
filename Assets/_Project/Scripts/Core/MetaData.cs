using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    public enum EquipSlot { Weapon, Necklace, Gloves, Armor, Belt, Boots }

    public enum EquipStat { MaxHp, Damage, Cooldown, MoveSpeed, Area }

    /// <summary>장착한 장비의 효과 합계 (가진 것 중 가장 높은 등급 기준)</summary>
    public struct EquipmentBonus
    {
        public float maxHp, damage, cooldown, moveSpeed, area;
        /// <summary>강화에서만 얻는 것: 받는 피해 감소, 경험치, 줍는 거리</summary>
        public float guard, xp, pickup;

        /// <summary>한 판에 실제로 적용하는 값: 장비 + 강화</summary>
        public static EquipmentBonus ForRun(GameDatabase db)
        {
            EquipmentBonus bonus = Compute(db);
            bonus.maxHp += Upgrades.Value(UpgradeKind.Health);
            bonus.damage += Upgrades.Value(UpgradeKind.Power);
            bonus.moveSpeed += Upgrades.Value(UpgradeKind.Speed);
            bonus.guard = Upgrades.Value(UpgradeKind.Guard);
            bonus.xp = Upgrades.Value(UpgradeKind.Learn);
            bonus.pickup = Upgrades.Value(UpgradeKind.Reach);
            return bonus;
        }

        public static EquipmentBonus Compute(GameDatabase db)
        {
            var bonus = new EquipmentBonus();
            if (db == null || db.equipment == null) return bonus;
            for (int i = 0; i < db.equipment.Count; i++)
            {
                EquipmentData e = db.equipment[i];
                if (e == null || Inventory.Equipped(db, e.slot) != e) continue;
                float value = e.value * db.config.growth.EquipmentPower(Inventory.Best(e.Id));
                switch (e.stat)
                {
                    case EquipStat.MaxHp: bonus.maxHp += value; break;
                    case EquipStat.Damage: bonus.damage += value; break;
                    case EquipStat.Cooldown: bonus.cooldown += value; break;
                    case EquipStat.MoveSpeed: bonus.moveSpeed += value; break;
                    case EquipStat.Area: bonus.area += value; break;
                }
            }
            return bonus;
        }

    }

    /// <summary>판과 판 사이에 유지되는 저장 값 (PlayerPrefs)</summary>
    public static class SaveData
    {
        const string Prefix = "EM_";

        /// <summary>플레이할 수 있는 마지막 스테이지 번호 (0부터)</summary>
        public static int UnlockedStage
        {
            get => PlayerPrefs.GetInt(Prefix + "UnlockedStage", 0);
            set { PlayerPrefs.SetInt(Prefix + "UnlockedStage", value); PlayerPrefs.Save(); }
        }

        public static int SelectedStage
        {
            get => PlayerPrefs.GetInt(Prefix + "SelectedStage", 0);
            set { PlayerPrefs.SetInt(Prefix + "SelectedStage", value); PlayerPrefs.Save(); }
        }

        public static Element SlotA
        {
            get => (Element)PlayerPrefs.GetInt(Prefix + "SlotA", (int)Element.Fire);
            set { PlayerPrefs.SetInt(Prefix + "SlotA", (int)value); PlayerPrefs.Save(); }
        }

        public static Element SlotB
        {
            get => (Element)PlayerPrefs.GetInt(Prefix + "SlotB", (int)Element.Water);
            set { PlayerPrefs.SetInt(Prefix + "SlotB", (int)value); PlayerPrefs.Save(); }
        }

        public static string GetEquipped(EquipSlot slot)
        {
            return PlayerPrefs.GetString(Prefix + "Equip_" + slot, "");
        }

        public static void SetEquipped(EquipSlot slot, string id)
        {
            PlayerPrefs.SetString(Prefix + "Equip_" + slot, id ?? "");
            PlayerPrefs.Save();
        }
    }
}
