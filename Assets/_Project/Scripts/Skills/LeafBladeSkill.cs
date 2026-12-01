using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 잎날 회오리: 잎날이 플레이어 주위를 돌며 가까이 온 적을 벤다 (상시 발동, 쿨타임 없음).
    /// 붙어 오는 적을 막는 근접 방어형. Lv.7 잎날 폭풍: 회전 반경이 주기적으로 크게 넓어졌다 돌아온다.
    /// 수치: damage(1회 피해), count(잎날 수), area(회전 반경), speed(회전 속도, 도/초), tickInterval(적별 재피격 간격),
    ///       special(잎날 판정 반지름), special2(폭풍 확장 배율, 0=없음)
    /// extras: stormPeriod(폭풍 한 주기 시간), leafSize(잎날 표시 길이)
    /// </summary>
    public class LeafBladeSkill : SkillBase
    {
        static readonly List<Enemy> buffer = new List<Enemy>(16);
        readonly List<SpriteRenderer> leaves = new List<SpriteRenderer>(8);
        readonly Dictionary<int, float> nextHit = new Dictionary<int, float>(64);
        float angle, trailTimer;

        protected override void OnLevelChanged()
        {
            int want = Mathf.Max(1, Stats.count);
            while (leaves.Count < want)
                leaves.Add(Gfx.NewSprite("Leaf", null, Data.mainSprite, Gfx.OrderProjectile, Color.white));
        }

        public override void Tick(float dt)
        {
            SkillLevelStats s = Stats;
            int n = Mathf.Max(1, s.count);
            angle += s.speed * dt;

            float radius = Area(s.area);
            if (s.special2 > 0f)
            {
                // 잎날 폭풍: 0 → 1 → 0으로 부드럽게 넓어졌다 돌아온다
                float period = Mathf.Max(0.5f, Data.Extra("stormPeriod", 3f));
                float phase = Mathf.Repeat(Time.time, period) / period;
                float wave = Mathf.Max(0f, Mathf.Sin(phase * Mathf.PI * 2f));
                radius *= 1f + (s.special2 - 1f) * wave * wave;
            }
            float hitRadius = Area(s.special);
            float leafSize = Data.Extra("leafSize", 0.75f) * (IsFinal ? 1.2f : 1f);
            float damage = Dmg(s.damage);
            float now = Time.time;
            if (nextHit.Count > 300) nextHit.Clear();
            Color tint = MainColor;
            trailTimer -= dt;
            bool trail = trailTimer <= 0f;
            if (trail) trailTimer = 0.03f;

            for (int i = 0; i < leaves.Count; i++)
            {
                SpriteRenderer leaf = leaves[i];
                bool on = i < n;
                if (leaf.gameObject.activeSelf != on) leaf.gameObject.SetActive(on);
                if (!on) continue;

                float a = angle + i * 360f / n;
                Vector2 dir = Gfx.Dir(a);
                Vector2 pos = player.Position + dir * radius;
                Transform t = leaf.transform;
                t.position = pos;
                // 잎 끝이 진행 방향(접선)을 향하게
                t.rotation = Quaternion.Euler(0f, 0f, a + (s.speed >= 0f ? 90f : -90f));
                t.localScale = Vector3.one * Gfx.ScaleForWidth(leaf.sprite, leafSize);
                leaf.color = Color.white;

                if (trail)
                {
                    Vector2 tangent = new Vector2(-dir.y, dir.x) * Mathf.Sign(s.speed);
                    Vfx.Glow(pos, -tangent * 1.5f + dir * 0.3f, Random.Range(0.1f, 0.18f), 0.28f, Gfx.WithAlpha(tint, 0.55f));
                }

                EnemyQuery.Circle(pos, hitRadius, buffer);
                for (int k = 0; k < buffer.Count; k++)
                {
                    Enemy e = buffer[k];
                    if (nextHit.TryGetValue(e.Uid, out float next) && now < next) continue;
                    nextHit[e.Uid] = now + s.tickInterval;
                    DamageSystem.Deal(e, damage, Element.Grass);
                }
            }
        }

        void OnDestroy()
        {
            for (int i = 0; i < leaves.Count; i++)
                if (leaves[i] != null) Destroy(leaves[i].gameObject);
        }
    }
}
