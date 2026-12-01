using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 세계수 (풀 궁극기): 적이 몰린 곳에 거대한 나무가 솟는다. 범위 안의 적을 뿌리로 묶고(보스는 감속)
    /// 주기적으로 체력을 빨아들여 피해를 주고, 붙잡은 적 수만큼 플레이어를 회복시킨다 (틱당 상한).
    /// Lv.5 생명의 나무: 사라질 때 씨앗 폭풍 — 범위 안 모든 적에게 큰 피해와 씨앗.
    /// 수치: damage(틱당 피해), cooldown, area(반지름), duration, tickInterval, range(탐색 반경),
    ///       special(붙잡은 적 1마리당 틱 회복량), special2(틱당 회복 상한)
    /// extras: finalBurstMul(씨앗 폭풍 피해 = 틱 피해 × 이 값)
    /// </summary>
    public class WorldTreeSkill : SkillBase
    {
        protected override bool TryActivate()
        {
            SkillLevelStats s = Stats;
            float radius = Area(s.area);
            if (!Targeting.DensePoint(player.Position, s.range, radius * 0.6f, out Vector2 point)) return false;
            Pool<WorldTreeZone>.Get().Launch(this, point, radius);
            return true;
        }
    }

    public class WorldTreeZone : Pooled
    {
        const int RootCount = 10;
        static readonly List<Enemy> buffer = new List<Enemy>(96);

        readonly SpriteRenderer[] roots = new SpriteRenderer[RootCount];
        readonly float[] rootAngle = new float[RootCount];
        SpriteRenderer tree, floor, edge, glow;
        Transform tr;
        WorldTreeSkill skill;
        Vector2 center;
        float radius, duration, time, tickTimer, tickInterval, damage, healPer, healCap, burstMul;
        bool final;
        Color color;

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            floor = Gfx.NewSprite("Floor", tr, db.softCircle, Gfx.OrderZone, Color.white);
            edge = Gfx.NewSprite("Edge", tr, db.ring, Gfx.OrderZone + 1, Color.white);
            glow = Gfx.NewGlow("Glow", tr, db.softCircle, Gfx.OrderZone + 2, Color.white);
            for (int i = 0; i < RootCount; i++)
                roots[i] = Gfx.NewSprite("Root", tr, null, Gfx.OrderZone + 2, Color.white);
            // 나무는 적 바로 아래에 그려 붙잡힌 적과 플레이어가 가려지지 않게 한다
            tree = Gfx.NewSprite("Tree", tr, null, Gfx.OrderEnemy - 2, Color.white);
        }

        public void Launch(WorldTreeSkill owner, Vector2 at, float zoneRadius)
        {
            skill = owner;
            SkillLevelStats s = owner.Stats;
            center = at;
            radius = zoneRadius;
            duration = Mathf.Max(1f, s.duration);
            tickInterval = Mathf.Max(0.1f, s.tickInterval);
            damage = owner.Dmg(s.damage);
            healPer = s.special;
            healCap = s.special2;
            burstMul = owner.Data.Extra("finalBurstMul", 4f);
            final = owner.IsFinal;
            color = owner.MainColor;
            time = 0f;
            tickTimer = 0.4f;

            tr.position = center;
            tree.sprite = owner.Data.mainSprite;
            for (int i = 0; i < RootCount; i++)
            {
                roots[i].sprite = owner.Data.subSprite;
                rootAngle[i] = i * 360f / RootCount + Random.Range(-12f, 12f);
            }
            Gfx.SetDiameter(edge.transform, edge.sprite, radius * 2f);
            Apply();

            Fx.Shockwave(center, radius, Gfx.WithAlpha(Color.Lerp(color, Color.white, 0.3f), 0.8f), 0.5f);
            Vfx.SmokePuff(center, new Color(0.45f, 0.35f, 0.22f, 0.35f), 6, radius * 0.4f, radius * 0.5f, 0.9f);
            Juice.Shake(0.25f);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            time += dt;
            if (time >= duration)
            {
                End();
                return;
            }

            tickTimer -= dt;
            if (tickTimer <= 0f)
            {
                tickTimer += tickInterval;
                Drain();
            }

            // 떨어지는 잎
            if (Random.value < 0.25f)
            {
                Vector2 p = center + Random.insideUnitCircle * radius * 0.8f + Vector2.up * radius * 0.4f;
                Vfx.Glow(p, new Vector2(Random.Range(-0.6f, 0.6f), -Random.Range(0.6f, 1.4f)), Random.Range(0.12f, 0.22f), 1f,
                    Gfx.WithAlpha(Color.Lerp(color, Color.white, 0.25f), 0.8f));
            }
            Apply();
        }

        void Drain()
        {
            EnemyQuery.Circle(center, radius, buffer);
            int grabbed = 0;
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                grabbed++;
                if (DamageSystem.Deal(e, damage, Element.Grass)) continue;
                e.SetRooted(tickInterval + 0.2f);
                // 적에게서 나무로 빨려 드는 생명력
                if (i < 12)
                    Vfx.Glow(e.Position, (center - e.Position) * 1.6f, 0.16f, 0.5f, new Color(0.6f, 1f, 0.55f, 0.8f));
            }
            if (grabbed > 0 && healPer > 0f)
            {
                PlayerController player = GameManager.I.Player;
                float heal = Mathf.Min(healPer * grabbed, healCap > 0f ? healCap : float.MaxValue);
                player.Health.Heal(heal, false);
                Vfx.Glow(center, (player.Position - center) * 2f, 0.3f, 0.5f, new Color(0.6f, 1f, 0.6f, 0.9f));
            }
            Fx.Shockwave(center, radius * 0.9f, Gfx.WithAlpha(color, 0.35f), 0.4f);
        }

        void End()
        {
            if (final)
            {
                // 생명의 나무: 씨앗 폭풍
                GameDatabase db = GameManager.Db;
                Fx.Shockwave(center, radius * 1.15f, Gfx.WithAlpha(Color.white, 0.8f), 0.45f);
                Fx.Glow(center, radius * 2.4f, Gfx.WithAlpha(color, 0.5f), 0.35f);
                Vfx.Burst(center, db.grassColor, 18, radius * 1.5f, radius * 4f, 0.12f, 0.26f, 0.4f, 0.8f);
                Vfx.Burst(center, db.bloomColor, 10, radius * 1f, radius * 3f, 0.1f, 0.2f, 0.4f, 0.7f);
                Juice.Shake(0.35f);
                EnemyQuery.Circle(center, radius * 1.15f, buffer);
                for (int i = 0; i < buffer.Count; i++)
                    DamageSystem.Deal(buffer[i], damage * burstMul, Element.Grass);
            }
            else
            {
                Vfx.Burst(center, color, 8, 1f, 3f, 0.1f, 0.2f, 0.4f, 0.7f);
            }
            skill = null;
            Release();
        }

        void Apply()
        {
            float grow = Mathf.Clamp01(time / 0.5f);
            float fade = Mathf.Clamp01((duration - time) / 0.5f);
            float pop = 1f - Mathf.Pow(1f - grow, 3f);

            float treeW = radius * 1.25f * (0.2f + 0.8f * pop);
            tree.transform.localScale = Vector3.one * Gfx.ScaleForWidth(tree.sprite, treeW);
            tree.transform.localPosition = new Vector3(0f, treeW * 0.3f, 0f);
            tree.transform.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(time * 1.4f) * 2f);
            // 큰 나무가 전장을 가리지 않게 반투명으로
            tree.color = new Color(1f, 1f, 1f, 0.7f * fade);

            Gfx.SetDiameter(floor.transform, floor.sprite, radius * 2.3f);
            floor.color = Gfx.WithAlpha(new Color(0.2f, 0.45f, 0.12f), 0.35f * fade);
            edge.color = Gfx.WithAlpha(color, 0.6f * fade * pop);
            Gfx.SetDiameter(glow.transform, glow.sprite, radius * (1.6f + 0.1f * Mathf.Sin(time * 4f)));
            glow.color = Gfx.WithAlpha(color, (final ? 0.3f : 0.2f) * fade);

            // 뿌리: 중심에서 가장자리로 뻗어 나간다
            for (int i = 0; i < RootCount; i++)
            {
                float len = radius * 0.95f * pop;
                Vector2 dir = Gfx.Dir(rootAngle[i] + Mathf.Sin(time * 2f + i) * 3f);
                Transform t = roots[i].transform;
                t.localPosition = dir * len * 0.5f;
                t.localRotation = Quaternion.Euler(0f, 0f, Gfx.Angle(dir));
                t.localScale = Gfx.ScaleFor(roots[i].sprite, Mathf.Max(0.01f, len), 0.32f);
                roots[i].color = new Color(1f, 1f, 1f, 0.9f * fade);
            }
        }
    }
}
