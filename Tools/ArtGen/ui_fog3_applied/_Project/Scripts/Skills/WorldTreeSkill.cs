using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 세계수 (풀 궁극기): 플레이어 발밑에 거대한 나무가 솟아 "거점"이 된다. 나무는 움직이지 않는다.
    /// 플레이어가 거점 안에 있는 동안 계속 회복한다 → 거점 안에서 버틸지, 나가서 싸울지 고르게 된다.
    /// 거점에 들어온 적은 뿌리에 묶이고(보스는 감속) 체력을 빨린다.
    /// Lv.5 생명의 나무: 사라질 때 씨앗 폭풍 — 범위 안 모든 적에게 큰 피해와 씨앗.
    /// 수치: damage(틱당 흡수 피해), cooldown, area(거점 반지름), duration, tickInterval, range(발동 전 적 확인 반경),
    ///       special(플레이어가 안에 있을 때 틱당 회복량)
    /// extras: finalBurstMul(씨앗 폭풍 피해 = 틱 피해 × 이 값)
    /// </summary>
    public class WorldTreeSkill : SkillBase
    {
        public static float HealedInside;

        protected override bool TryActivate()
        {
            SkillLevelStats s = Stats;
            if (!Targeting.AnyInRange(player.Position, s.range)) return false;
            Pool<WorldTreeZone>.Get().Launch(this, player.Position, Area(s.area));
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
        float radius, duration, time, tickTimer, tickInterval, damage, healPer, burstMul;
        bool final, playerInside;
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
            playerInside = true;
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
                Vfx.Leaf(p, new Vector2(Random.Range(-0.9f, 0.9f), -Random.Range(0.5f, 1.2f)), Random.Range(0.26f, 0.4f), 1.1f,
                    Color.Lerp(color, new Color(0.93f, 0.97f, 0.62f), Random.Range(0f, 0.5f)));
            }
            Apply();
        }

        void Drain()
        {
            EnemyQuery.Circle(center, radius, buffer);
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                if (DamageSystem.Deal(e, damage, Element.Grass)) continue;
                e.SetRooted(tickInterval + 0.2f);
                // 적에게서 나무로 빨려 드는 생명력
                if (i < 12)
                    Vfx.Glow(e.Position, (center - e.Position) * 1.6f, 0.16f, 0.5f, new Color(0.6f, 1f, 0.55f, 0.8f));
            }
            // 거점 안의 플레이어는 계속 회복한다
            PlayerController player = GameManager.I.Player;
            playerInside = (player.Position - center).sqrMagnitude <= radius * radius;
            if (playerInside && healPer > 0f)
            {
                float before = player.Health.HealedTotal;
                player.Health.Heal(healPer, false);
                WorldTreeSkill.HealedInside += player.Health.HealedTotal - before;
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
                Fx.Burst(center, radius * 1.1f, color, Element.Grass);
                Vfx.Leaves(center, db.grassColor, 22, radius * 1.5f, radius * 4f, 0.36f, 0.9f);
                Vfx.Leaves(center, db.bloomColor, 12, radius * 1f, radius * 3f, 0.3f, 0.8f);
                Vfx.Stars(center, new Color(0.97f, 1f, 0.85f), 8, radius, 0.7f);
                Juice.Shake(0.35f);
                EnemyQuery.Circle(center, radius * 1.15f, buffer);
                for (int i = 0; i < buffer.Count; i++)
                    DamageSystem.Deal(buffer[i], damage * burstMul, Element.Grass);
            }
            else
            {
                Vfx.Leaves(center, color, 12, 1.5f, 5f, 0.32f);
            }
            skill = null;
            Release();
        }

        void Apply()
        {
            float grow = Mathf.Clamp01(time / 0.5f);
            float fade = Mathf.Clamp01((duration - time) / 0.5f);
            float pop = 1f - Mathf.Pow(1f - grow, 3f);

            // 플레이어가 나무 밑동에 서 있으므로 나무는 작게, 반투명으로 (플레이어는 나무 위에 그려진다)
            float treeW = radius * 0.9f * (0.2f + 0.8f * pop);
            tree.transform.localScale = Vector3.one * Gfx.ScaleForWidth(tree.sprite, treeW);
            tree.transform.localPosition = new Vector3(0f, treeW * 0.32f, 0f);
            tree.transform.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(time * 1.4f) * 2f);
            tree.color = new Color(1f, 1f, 1f, 0.6f * fade);

            // 거점 경계: 플레이어가 안에 있으면 밝게, 밖이면 흐리게 깜빡여 "돌아오라"를 알린다
            float edgeA = playerInside ? 0.75f : 0.3f + 0.25f * Mathf.Abs(Mathf.Sin(time * 5f));
            Gfx.SetDiameter(floor.transform, floor.sprite, radius * 2.3f);
            floor.color = Gfx.WithAlpha(new Color(0.2f, 0.45f, 0.12f), (playerInside ? 0.42f : 0.3f) * fade);
            edge.color = Gfx.WithAlpha(color, edgeA * fade * pop);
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
