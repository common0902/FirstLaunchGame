using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 가시 껍질: 플레이어를 감싼 가시 껍질이 맞을 공격을 대신 막는다 (충전 수만큼). 막을 때마다 가시가 터져
    /// 주변 적에게 피해를 주고 밀어낸다. 충전은 쿨타임마다 1개씩 다시 찬다.
    /// Lv.7 가시 요새: 마지막 충전이 깨질 때 큰 가시 폭발이 일어나고 주변 적을 묶는다.
    /// 수치: damage(막을 때 가시 피해), cooldown(충전 1개가 다시 차는 시간), count(최대 충전 수), area(가시 폭발 반지름),
    ///       speed(밀어내는 힘), duration(껍질이 깨질 때 속박 시간), special2(껍질이 깨질 때 폭발 피해 배율, 0=없음)
    /// extras: shellSize(껍질 표시 지름)
    /// </summary>
    public class ThornShieldSkill : SkillBase
    {
        const float BodyScale = 1.42f;      // 주인공이 보이는 크기에 껍질을 맞춘 배율 (판정과 무관)

        public static int Blocks, Breaks;
        static readonly List<Enemy> buffer = new List<Enemy>(32);
        const int MaxPips = 8;

        int charges, maxCharges;
        float rechargeTimer, spin, flash;
        SpriteRenderer shell;
        readonly SpriteRenderer[] pips = new SpriteRenderer[MaxPips];

        protected override void OnAcquired()
        {
            Transform root = player.transform;
            shell = Gfx.NewSprite("ThornShell", root, Data.mainSprite, Gfx.OrderPlayer + 2, Color.white);
            for (int i = 0; i < MaxPips; i++)
                pips[i] = Gfx.NewSprite("ShellPip", root, db.sprout, Gfx.OrderPlayer + 3, Color.white);
            player.Health.BlockHit = TryBlock;
            charges = 0;
            maxCharges = 0;
        }

        protected override void OnLevelChanged()
        {
            int want = Mathf.Max(1, Stats.count);
            // 최대 충전이 늘면 늘어난 만큼 바로 채운다
            if (want > maxCharges) charges += want - maxCharges;
            maxCharges = want;
            charges = Mathf.Min(charges, maxCharges);
        }

        public override void Tick(float dt)
        {
            spin += dt * 25f;
            if (flash > 0f) flash -= dt;
            if (charges < maxCharges)
            {
                rechargeTimer -= dt;
                if (rechargeTimer <= 0f)
                {
                    charges++;
                    rechargeTimer = CooldownTime;
                    Vfx.Burst(player.Position, MainColor, 6, 1f, 2.5f, 0.08f, 0.14f, 0.2f, 0.35f);
                }
            }
            else rechargeTimer = CooldownTime;
            UpdateVisual();
        }

        void UpdateVisual()
        {
            if (shell == null) return;
            float size = Data.Extra("shellSize", 1.7f) * BodyScale * (IsFinal ? 1.15f : 1f);
            float fill = maxCharges > 0 ? charges / (float)maxCharges : 0f;
            bool on = charges > 0;
            shell.gameObject.SetActive(on);
            if (on)
            {
                float pulse = 1f + Mathf.Sin(Time.time * 4f) * 0.03f + Mathf.Max(0f, flash) * 0.6f;
                Gfx.SetDiameter(shell.transform, shell.sprite, size * pulse);
                shell.transform.localRotation = Quaternion.Euler(0f, 0f, spin);
                shell.color = new Color(1f, 1f, 1f, 0.45f + 0.5f * fill);
            }
            // 충전 수만큼 새싹이 껍질 위를 돈다
            for (int i = 0; i < MaxPips; i++)
            {
                SpriteRenderer p = pips[i];
                bool show = i < charges;
                if (p.gameObject.activeSelf != show) p.gameObject.SetActive(show);
                if (!show) continue;
                float a = (spin * 3f + i * 360f / Mathf.Max(1, charges)) * Mathf.Deg2Rad;
                p.transform.localPosition = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f) * size * 0.52f;
                p.transform.localScale = Vector3.one * Gfx.ScaleForWidth(p.sprite, 0.32f);
            }
        }

        /// <summary>PlayerHealth가 피격 직전에 부른다. 막았으면 true</summary>
        bool TryBlock()
        {
            if (charges <= 0 || !isActiveAndEnabled) return false;
            if (charges == maxCharges) rechargeTimer = CooldownTime;
            charges--;
            Blocks++;
            flash = 0.15f;

            SkillLevelStats s = Stats;
            Vector2 pos = player.Position;
            float radius = Area(s.area);
            Color c = MainColor;
            Color bright = Color.Lerp(c, Color.white, 0.45f);
            Burst(pos, radius, Dmg(s.damage), s.speed, 0f);
            Fx.Shockwave(pos, radius, Gfx.WithAlpha(bright, 0.8f), 0.3f);
            Vfx.Sparks(pos, bright, 10, 5f, 10f);
            Vfx.Leaves(pos, c, 8, 3f, 7f, 0.28f);
            Vfx.Stars(pos, new Color(0.97f, 1f, 0.85f), 3, radius * 0.6f, 0.6f);
            DamagePopup.ShowText(pos + Vector2.up * 0.6f, "막음!", bright, 1.1f, 0.1f);
            Juice.Shake(0.15f);

            // Lv.7: 마지막 껍질이 깨지며 크게 터진다
            if (charges == 0 && s.special2 > 0f)
            {
                Breaks++;
                float big = radius * 1.7f;
                Burst(pos, big, Dmg(s.damage) * s.special2, s.speed * 1.5f, s.duration);
                Fx.Shockwave(pos, big, Gfx.WithAlpha(bright, 0.9f), 0.45f);
                Fx.Glow(pos, big * 1.6f, Gfx.WithAlpha(c, 0.5f), 0.35f);
                Fx.Burst(pos, big, c, Element.Grass);
                Vfx.Leaves(pos, c, 18, 4f, 9f, 0.34f);
                DamagePopup.ShowText(pos + Vector2.up * 1f, "가시 폭발!", bright, 1.4f, 0f);
                Juice.Shake(0.35f);
            }
            UpdateVisual();
            return true;
        }

        static void Burst(Vector2 pos, float radius, float damage, float push, float root)
        {
            EnemyQuery.Circle(pos, radius, buffer);
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                Vector2 away = e.Position - pos;
                away = away.sqrMagnitude > 0.0001f ? away.normalized : Random.insideUnitCircle.normalized;
                DamageSystem.Deal(e, damage, Element.Grass);
                if (e.IsDead) continue;
                if (push > 0f) e.ApplyImpulse(away * push, 0.2f);
                if (root > 0f) e.SetRooted(root);
                Vfx.SparksCone(e.Position, away, 50f, new Color(0.95f, 0.9f, 0.7f), 2, 3f, 6f);
            }
        }

        void OnDestroy()
        {
            if (player != null && player.Health != null && player.Health.BlockHit == (System.Func<bool>)TryBlock)
                player.Health.BlockHit = null;
            if (shell != null) Destroy(shell.gameObject);
            for (int i = 0; i < MaxPips; i++) if (pips[i] != null) Destroy(pips[i].gameObject);
        }
    }
}
