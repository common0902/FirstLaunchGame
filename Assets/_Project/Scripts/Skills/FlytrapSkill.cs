using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 식인꽃: 플레이어 발밑에 꽃 포탑을 심는다. 꽃은 몇 초 동안 사거리 안의 가장 가까운 적에게 씨앗을 쏜다.
    /// 플레이어가 떠나도 그 자리를 지키는 설치형. Lv.5 꽃 2송이 / Lv.7 거대 식인꽃: 씨앗 3갈래.
    /// 수치: damage(씨앗 피해), cooldown, count(심는 꽃 수), area(꽃 크기), speed(씨앗 속도), duration(꽃 수명),
    ///       range(사거리), tickInterval(발사 간격), special(한 번에 쏘는 씨앗 수)
    /// extras: spreadAngle(여러 발일 때 각도 간격), plantOffset(꽃 2송이 이상일 때 벌어지는 거리), searchRange(심기 전 적 확인 반경)
    /// </summary>
    public class FlytrapSkill : SkillBase
    {
        protected override bool TryActivate()
        {
            SkillLevelStats s = Stats;
            if (!Targeting.AnyInRange(player.Position, Data.Extra("searchRange", 9f))) return false;
            int n = Mathf.Max(1, s.count);
            float offset = Data.Extra("plantOffset", 1.4f);
            Vector2 side = new Vector2(-player.Facing.y, player.Facing.x);
            for (int i = 0; i < n; i++)
            {
                float t = n == 1 ? 0f : (i / (float)(n - 1) - 0.5f) * 2f;
                Vector2 pos = player.Position + side * t * offset - player.Facing * 0.3f;
                Pool<FlytrapPlant>.Get().Launch(this, pos);
            }
            return true;
        }
    }

    public class FlytrapPlant : Pooled
    {
        SpriteRenderer sr, shadow;
        Transform tr;
        FlytrapSkill skill;
        Vector2 pos;
        float life, time, fireTimer, fireInterval, range, size, bite;
        int shots;
        float spread;

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            shadow = Gfx.NewSprite("Shadow", tr, db.softCircle, Gfx.OrderZone, new Color(0f, 0f, 0f, 0.3f));
            sr = Gfx.NewSprite("Flower", tr, null, Gfx.OrderEnemy - 1, Color.white);
        }

        public void Launch(FlytrapSkill owner, Vector2 at)
        {
            skill = owner;
            SkillLevelStats s = owner.Stats;
            pos = at;
            life = Mathf.Max(0.5f, s.duration);
            fireInterval = Mathf.Max(0.1f, s.tickInterval);
            range = s.range;
            size = owner.Area(s.area);
            shots = Mathf.Max(1, Mathf.RoundToInt(s.special));
            spread = owner.Data.Extra("spreadAngle", 16f);
            time = 0f;
            fireTimer = 0.35f;
            bite = 0f;
            tr.position = pos;
            sr.sprite = owner.Data.mainSprite;
            sr.flipX = false;
            Gfx.SetDiameter(shadow.transform, shadow.sprite, size * 0.9f);
            shadow.transform.localPosition = new Vector3(0f, -size * 0.38f, 0f);
            Apply();
            Vfx.Burst(pos, owner.MainColor, 6, 1f, 3f, 0.08f, 0.16f, 0.25f, 0.45f);
            Vfx.SmokePuff(pos, new Color(0.45f, 0.34f, 0.22f, 0.3f), 2, 0.3f, 0.6f, 0.5f);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            time += dt;
            if (time >= life || skill == null)
            {
                Vfx.Burst(pos, skill != null ? skill.MainColor : Color.green, 5, 1f, 2.5f, 0.08f, 0.14f, 0.3f, 0.5f);
                Release();
                return;
            }
            if (bite > 0f) bite = Mathf.Max(0f, bite - dt * 5f);

            fireTimer -= dt;
            if (fireTimer <= 0f)
            {
                Enemy target = Targeting.Nearest(pos, range);
                if (target != null)
                {
                    fireTimer = fireInterval;
                    Fire(target);
                }
                else fireTimer = 0.15f;
            }
            Apply();
        }

        void Fire(Enemy target)
        {
            SkillLevelStats s = skill.Stats;
            Vector2 mouth = pos + Vector2.up * size * 0.2f;
            Vector2 dir = (target.Position - mouth).normalized;
            sr.flipX = dir.x < 0f;
            bite = 1f;
            float damage = skill.Dmg(s.damage);
            for (int i = 0; i < shots; i++)
            {
                float a = shots == 1 ? 0f : (i - (shots - 1) * 0.5f) * spread;
                Pool<SeedShot>.Get().Launch(mouth, Gfx.Rotate(dir, a), s.speed, damage, range * 1.25f, skill.MainColor,
                    skill.Data.subSprite, skill.IsFinal ? 0.36f : 0.28f);
            }
            Vfx.SparksCone(mouth, dir, 25f, Color.Lerp(skill.MainColor, Color.white, 0.4f), 2, 3f, 6f);
        }

        void Apply()
        {
            float grow = Mathf.Clamp01(time / 0.25f);
            float fade = Mathf.Clamp01((life - time) / 0.3f);
            float pop = 1f - (1f - grow) * (1f - grow) * (1f - grow);
            float squash = bite * bite;
            float k = Gfx.ScaleForWidth(sr.sprite, size) * pop;
            sr.transform.localScale = new Vector3(k * (1f + squash * 0.2f), k * (1f - squash * 0.12f), 1f);
            sr.transform.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(time * 3f) * 4f);
            sr.color = new Color(1f, 1f, 1f, fade);
            shadow.color = new Color(0f, 0f, 0f, 0.3f * fade);
        }
    }

    /// <summary>식인꽃이 쏘는 씨앗. 처음 닿는 적 하나에게 피해를 주고 사라진다.</summary>
    public class SeedShot : Pooled
    {
        static readonly List<Enemy> buffer = new List<Enemy>(8);
        SpriteRenderer sr;
        Transform tr;
        Vector2 pos, vel;
        float damage, maxDist, traveled, radius;
        Color color;

        protected override void OnCreated()
        {
            tr = transform;
            sr = Gfx.NewSprite("Seed", tr, null, Gfx.OrderProjectile, Color.white);
        }

        public void Launch(Vector2 from, Vector2 dir, float speed, float dmg, float distance, Color c, Sprite sprite, float size)
        {
            pos = from;
            vel = dir * Mathf.Max(1f, speed);
            damage = dmg;
            maxDist = distance;
            traveled = 0f;
            radius = size * 0.6f;
            color = c;
            sr.sprite = sprite;
            tr.position = pos;
            tr.rotation = Quaternion.Euler(0f, 0f, Gfx.Angle(dir));
            tr.localScale = Vector3.one * Gfx.ScaleForWidth(sprite, size);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            Vector2 step = vel * dt;
            pos += step;
            traveled += step.magnitude;
            tr.position = pos;
            if (Random.value < 0.5f)
                Vfx.Glow(pos, -vel * 0.1f, 0.12f, 0.2f, Gfx.WithAlpha(color, 0.6f));

            EnemyQuery.Circle(pos, radius, buffer);
            if (buffer.Count > 0)
            {
                DamageSystem.Deal(buffer[0], damage, Element.Grass);
                Vfx.Burst(pos, color, 4, 1.5f, 3.5f, 0.06f, 0.12f, 0.15f, 0.3f);
                Release();
                return;
            }
            if (traveled >= maxDist) Release();
        }
    }
}
