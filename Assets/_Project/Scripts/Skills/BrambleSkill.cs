using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 가시밭: 플레이어가 지나간 자리에 가시덤불이 돋는다. 덤불 안에서 빨리 움직이는 적일수록 더 많이 찔린다
    /// (틱 사이 실제로 움직인 거리에 비례). 박쥐처럼 빠른 적과, 덤불을 가로질러 돌진하는 보스에게 특히 아프다.
    /// 묶여서 못 움직이는 적도 기본 피해는 받는다. 감속은 없다 (느려지면 피해가 줄어 스스로를 약하게 만들기 때문).
    /// Lv.7 가시 덩굴숲: 덤불이 사라질 때 가시가 솟구쳐 범위 피해.
    /// 수치: damage(틱당 기본 피해), cooldown(가만히 있을 때 덤불이 돋는 간격), count(동시에 유지되는 덤불 수),
    ///       area(덤불 반지름), duration(덤불 지속), tickInterval, range(덤불 사이 이동 거리),
    ///       special(움직인 거리 1칸당 추가 피해), special2(사라질 때 가시 폭발 피해, 0=없음)
    /// extras: maxMovePerTick(한 틱에 피해로 치는 이동 거리 상한 — 보스 돌진 피해 상한)
    /// </summary>
    public class BrambleSkill : SkillBase
    {
        readonly List<BramblePatch> patches = new List<BramblePatch>(16);
        Vector2 lastDrop;
        float idleTimer;
        bool hasDropped;

        public override void Tick(float dt)
        {
            SkillLevelStats s = Stats;
            Vector2 pos = player.Position;
            float spacing = Mathf.Max(0.3f, s.range);

            // 끝났거나 풀로 돌아간 덤불은 목록에서 뺀다
            for (int i = patches.Count - 1; i >= 0; i--)
                if (!patches[i].isActiveAndEnabled || patches[i].Owner != this) patches.RemoveAt(i);

            idleTimer -= dt;
            bool moved = !hasDropped || (pos - lastDrop).sqrMagnitude >= spacing * spacing;
            if (moved || idleTimer <= 0f)
            {
                // 가만히 있을 때 같은 자리에 겹쳐 쌓지 않는다
                if (!moved && NearestPatchSqr(pos) < spacing * spacing * 0.25f)
                {
                    idleTimer = Mathf.Max(0.2f, CooldownTime);
                    return;
                }
                Drop(pos, s);
            }
        }

        float NearestPatchSqr(Vector2 p)
        {
            float best = float.MaxValue;
            for (int i = 0; i < patches.Count; i++)
                best = Mathf.Min(best, (patches[i].Center - p).sqrMagnitude);
            return best;
        }

        void Drop(Vector2 pos, SkillLevelStats s)
        {
            hasDropped = true;
            lastDrop = pos;
            idleTimer = Mathf.Max(0.2f, CooldownTime);
            int max = Mathf.Max(1, s.count);
            // 최대 수를 넘으면 가장 오래된 덤불부터 시든다
            while (patches.Count >= max)
            {
                patches[0].Wither();
                patches.RemoveAt(0);
            }
            BramblePatch patch = Pool<BramblePatch>.Get();
            patch.Launch(this, pos, s);
            patches.Add(patch);
        }

        void OnDestroy()
        {
            for (int i = 0; i < patches.Count; i++)
                if (patches[i] != null) patches[i].Wither();
        }
    }

    public class BramblePatch : Pooled
    {
        static readonly List<Enemy> buffer = new List<Enemy>(48);

        SpriteRenderer sr, shade;
        Transform tr;
        public BrambleSkill Owner { get; private set; }
        public Vector2 Center { get; private set; }
        // 덤불 안 적의 지난 틱 위치 (움직인 거리 계산용)
        readonly Dictionary<int, Vector2> lastPos = new Dictionary<int, Vector2>(32);
        readonly HashSet<int> seen = new HashSet<int>();
        readonly List<int> stale = new List<int>(16);
        float radius, life, time, tickTimer, tickInterval, damage, perUnit, maxMove, burstDamage;
        bool withering;
        Color color;

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            shade = Gfx.NewSprite("Shade", tr, db.softCircle, Gfx.OrderZone - 1, Color.white);
            sr = Gfx.NewSprite("Thorns", tr, null, Gfx.OrderZone, Color.white);
        }

        public void Launch(BrambleSkill skill, Vector2 pos, SkillLevelStats s)
        {
            Owner = skill;
            Center = pos;
            radius = skill.Area(s.area);
            life = Mathf.Max(0.3f, s.duration);
            tickInterval = Mathf.Max(0.05f, s.tickInterval);
            damage = skill.Dmg(s.damage);
            perUnit = skill.Dmg(s.special);
            maxMove = skill.Data.Extra("maxMovePerTick", 3f);
            burstDamage = skill.Dmg(s.special2);
            lastPos.Clear();
            color = skill.MainColor;
            time = 0f;
            tickTimer = tickInterval * 0.5f;
            withering = false;

            tr.position = pos;
            tr.rotation = Quaternion.Euler(0f, 0f, Random.Range(0f, 360f));
            sr.sprite = skill.Data.mainSprite;
            Gfx.SetDiameter(shade.transform, shade.sprite, radius * 2.4f);
            Apply();
            // 돋아나는 순간 잎이 튄다
            Vfx.Leaves(pos, color, 3, 0.8f, 2.4f, 0.2f, 0.4f);
        }

        /// <summary>최대 수를 넘어 먼저 시드는 덤불: 남은 시간을 짧게 줄인다 (사라질 때 효과는 그대로)</summary>
        public void Wither()
        {
            if (withering || !isActiveAndEnabled) return;
            withering = true;
            time = Mathf.Max(time, life - 0.25f);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            time += dt;
            if (time >= life)
            {
                Expire();
                return;
            }

            tickTimer -= dt;
            if (tickTimer <= 0f)
            {
                tickTimer += tickInterval;
                EnemyQuery.Circle(Center, radius, buffer);
                seen.Clear();
                Color bright = Color.Lerp(color, Color.white, 0.45f);
                for (int i = 0; i < buffer.Count; i++)
                {
                    Enemy e = buffer[i];
                    Vector2 p = e.Position;
                    seen.Add(e.Uid);
                    // 처음 들어온 적은 덤불 가장자리에서 들어왔다고 보고 거리를 잰다
                    float moved = lastPos.TryGetValue(e.Uid, out Vector2 prev)
                        ? (p - prev).magnitude
                        : Mathf.Max(0f, radius - (p - Center).magnitude);
                    lastPos[e.Uid] = p;
                    moved = Mathf.Min(moved, maxMove);
                    float dmg = damage + perUnit * moved;
                    // 빠르게 가로지른 적: 가시가 크게 박힌다
                    if (moved >= 1.2f) Vfx.SparksCone(p, Vector2.up, 80f, bright, 4, 3f, 7f);
                    DamageSystem.Deal(e, dmg, Element.Grass);
                }
                // 덤불을 벗어난 적은 기록에서 지운다
                stale.Clear();
                foreach (var kv in lastPos) if (!seen.Contains(kv.Key)) stale.Add(kv.Key);
                for (int i = 0; i < stale.Count; i++) lastPos.Remove(stale[i]);
                if (buffer.Count > 0)
                    Vfx.SparksCone(Center, Vector2.up, 70f, bright, 2, 2f, 4.5f);
            }
            Apply();
        }

        void Apply()
        {
            float grow = Mathf.Clamp01(time / 0.2f);
            float fade = Mathf.Clamp01((life - time) / 0.4f);
            float pop = 1f - (1f - grow) * (1f - grow);
            Gfx.SetDiameter(sr.transform, sr.sprite, radius * 2.1f * (0.4f + 0.6f * pop));
            sr.color = new Color(1f, 1f, 1f, 0.95f * fade);
            shade.color = new Color(0.62f, 0.86f, 0.4f, 0.3f * fade);
            // 잎 소용돌이가 천천히 돈다
            sr.transform.localRotation = Quaternion.Euler(0f, 0f, time * 70f);
        }

        void Expire()
        {
            // Lv.7: 사라질 때 가시가 솟구친다
            if (burstDamage > 0f)
            {
                float r = radius * 1.3f;
                Color bright = Color.Lerp(color, Color.white, 0.45f);
                Fx.Shockwave(Center, r, Gfx.WithAlpha(bright, 0.7f), 0.3f);
                Vfx.Sparks(Center, bright, 7, 4f, 9f);
                Fx.Burst(Center, r, color, Element.Grass);
                Vfx.Leaves(Center, color, 7, 3f, 7f, 0.3f);
                EnemyQuery.Circle(Center, r, buffer);
                for (int i = 0; i < buffer.Count; i++)
                    DamageSystem.Deal(buffer[i], burstDamage, Element.Grass);
            }
            Owner = null;
            Release();
        }
    }
}
