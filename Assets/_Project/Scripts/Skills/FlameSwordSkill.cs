using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 화염검: 플레이어가 바라보는 방향 전방을 크게 베는 참격.
    /// Lv.3 화염 검기 / Lv.5 2연속 베기 / Lv.7 푸른 화염의 360도 검무.
    /// 수치: damage(참격 1회 피해), cooldown, count(연속 베기 횟수), area(검 사거리=반지름),
    ///       speed(검기 속도), range(검기 사거리), special(검기 피해 배율, 0이면 검기 없음), special2(참격 각도)
    /// 판정은 그림보다 넉넉하다: 칼끝 너머(hitReach)와 옆(hitAngle)까지 닿고, 휘두르는 동안(hitTime) 들어온 적도 맞는다.
    /// </summary>
    public class FlameSwordSkill : SkillBase
    {
        // 궤적 그림의 가로 폭이 칼끝 반지름의 몇 배인지. 이 값으로 키우면 바깥선이 닿는 거리와 같다
        const float SlashWidth = 640f / 300f, SpinWidth = 768f / 360f;
        static readonly Color Spark = new Color(1f, 0.97f, 0.86f);
        static readonly List<Enemy> buffer = new List<Enemy>(48);

        readonly HashSet<int> struck = new HashSet<int>();      // 이번 참격에 이미 맞은 적
        int slashesLeft;
        float slashTimer, swingLeft;
        Vector2 swingDir;
        bool mirror;

        protected override bool TryActivate()
        {
            slashesLeft = Mathf.Max(1, Stats.count);
            slashTimer = 0f;
            return true;
        }

        public override void Tick(float dt)
        {
            base.Tick(dt);
            if (swingLeft > 0f)
            {
                swingLeft -= dt;
                Strike();
            }
            if (slashesLeft <= 0) return;
            slashTimer -= dt;
            if (slashTimer > 0f) return;
            DoSlash();
            slashesLeft--;
            slashTimer = Data.Extra("comboInterval", 0.22f);
        }

        void DoSlash()
        {
            SkillLevelStats s = Stats;
            Vector2 origin = player.Position;
            Vector2 dir = player.Facing;
            float reach = Area(s.area);
            float arc = s.special2;
            bool fullCircle = arc >= 359f;
            struck.Clear();
            swingDir = dir;
            swingLeft = Data.Extra("hitTime", 0.16f);
            int hitCount = Strike();
            // 여럿을 벨수록 손맛이 묵직하다
            if (hitCount > 0) Juice.Shake(Mathf.Min(0.08f + hitCount * 0.02f, 0.25f));
            if (hitCount >= 6) Juice.HitStop(0.03f);

            // 참격 연출
            Color color = MainColor;
            FxArt art = db.fx;
            Sprite[] slash = !IsFinal ? art.slash : fullCircle ? art.spinBlue : art.slashBlue;
            float k = Gfx.ScaleForWidth(slash != null && slash.Length > 0 ? slash[0] : null, reach * (fullCircle ? SpinWidth : SlashWidth));
            float angle = Gfx.Angle(dir);
            mirror = !mirror;
            float sweep = mirror ? -1f : 1f;
            Vector3 small = new Vector3(k * 0.94f, k * 0.94f * sweep, 1f), full = new Vector3(k, k * sweep, 1f);
            SpriteFx.Play(slash, origin, angle, small, full, Color.white, fullCircle ? 0.36f : 0.28f, Gfx.OrderFx, fullCircle ? -330f * sweep : 0f);
            Fx.Glow(fullCircle ? origin : origin + dir * (reach * 0.5f), reach * (fullCircle ? 2.8f : 2.4f), Gfx.WithAlpha(color, 0.8f), 0.3f);
            // 칼끝이 지나간 자리: 휘두른 쪽으로 쓸려 나가는 불티와 반짝임
            float half = fullCircle ? 180f : arc * 0.5f;
            int embers = fullCircle ? 18 : 12;
            for (int i = 0; i < embers; i++)
            {
                Vector2 d = Gfx.Rotate(dir, Mathf.Lerp(-half, half, (i + Random.value) / embers));
                Vector2 tangent = new Vector2(d.y, -d.x) * sweep;
                Vfx.Glow(origin + d * reach * Random.Range(0.7f, 1f), tangent * Random.Range(2f, 5f) + d * Random.Range(0.8f, 2.4f),
                    Random.Range(0.1f, 0.22f), Random.Range(0.28f, 0.52f), i % 3 == 0 ? Color.Lerp(color, Color.white, 0.45f) : color);
                if (i % 4 == 0) Vfx.Star(origin + d * reach * Random.Range(0.75f, 0.98f), Random.Range(0.4f, 0.7f), Random.Range(0.25f, 0.42f), Spark);
            }

            // 화염 검기
            if (s.special > 0f)
            {
                Pool<SwordWave>.Get().Launch(this, origin + dir * (reach * 0.4f), dir,
                    Dmg(s.damage) * s.special, s.speed, s.range, reach * 0.9f, color);
            }
        }

        /// <summary>지금 칼이 닿는 적을 벤다. 한 번의 참격에 같은 적은 한 번만 맞는다.</summary>
        int Strike()
        {
            SkillLevelStats s = Stats;
            Vector2 origin = player.Position;
            float arc = s.special2 >= 359f ? 360f : s.special2 + Data.Extra("hitAngle", 50f), near = Data.Extra("hitNear", 1.1f), damage = Dmg(s.damage);
            int count = 0;
            EnemyQuery.Circle(origin, Area(s.area) + Data.Extra("hitReach", 0.7f), buffer);
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                Vector2 to = e.Position - origin;
                // 몸에 붙은 적은 각도와 상관없이 맞는다
                if (arc < 360f && to.sqrMagnitude > near * near && Vector2.Angle(swingDir, to) > arc * 0.5f) continue;
                if (!struck.Add(e.Uid)) continue;
                count++;
                // 베인 방향으로 불꽃이 튄다
                if (count <= 6 && to.sqrMagnitude > 0.01f)
                {
                    Vfx.SparksCone(e.Position, to.normalized, 30f, Color.Lerp(MainColor, Color.white, 0.5f), 4, 5f, 11f);
                    Vfx.Star(e.Position, 0.7f, 0.24f, Spark);
                }
                DamageSystem.Deal(e, damage, Element.Fire);
            }
            return count;
        }
    }

    /// <summary>화염 검기: 직선으로 날아가며 적을 관통한다. 같은 적은 한 번만 맞는다.</summary>
    public class SwordWave : Pooled
    {
        const float HitMargin = 0.35f;      // 그림보다 이만큼 더 넓게 맞는다
        static readonly List<Enemy> buffer = new List<Enemy>(32);

        readonly HashSet<int> hitIds = new HashSet<int>();
        Transform tr;
        SpriteRenderer sr;
        Vector2 dir;
        float speed, range, traveled, damage, width, size;
        Color color;

        protected override void OnCreated()
        {
            tr = transform;
            sr = Gfx.NewSprite("Visual", tr, null, Gfx.OrderProjectile, Color.white);
        }

        public void Launch(FlameSwordSkill skill, Vector2 pos, Vector2 direction, float waveDamage,
            float waveSpeed, float waveRange, float waveWidth, Color waveColor)
        {
            dir = direction;
            speed = waveSpeed;
            range = waveRange;
            damage = waveDamage;
            width = waveWidth;
            color = waveColor;
            traveled = 0f;
            hitIds.Clear();

            tr.position = pos;
            tr.rotation = Quaternion.Euler(0f, 0f, Gfx.Angle(dir));
            FxArt art = GameManager.Db.fx;
            sr.sprite = skill.IsFinal && art.waveBlue != null ? art.waveBlue : art.wave != null ? art.wave : skill.Data.effectSprite;
            sr.color = Color.white;
            // 검기 스프라이트는 세로로 긴 초승달 모양 → 높이를 폭에 맞춘다
            size = sr.sprite != null ? width / sr.sprite.bounds.size.y : 1f;
            sr.transform.localScale = new Vector3(size, size, 1f);
        }

        void Update()
        {
            float step = speed * Time.deltaTime;
            Vector2 pos = (Vector2)tr.position + dir * step;
            tr.position = pos;
            traveled += step;

            EnemyQuery.Circle(pos, width * 0.5f + HitMargin, buffer);
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                if (!hitIds.Add(e.Uid)) continue;
                DamageSystem.Deal(e, damage, Element.Fire);
            }

            float remain = 1f - traveled / range;
            sr.color = Gfx.WithAlpha(Color.white, Mathf.Clamp01(remain * 6f));
            sr.transform.localScale = new Vector3(size * (1f + 0.09f * Mathf.Sin(traveled * 9f)), size, 1f);   // 뒤로 끌리는 불꽃이 너울거린다
            // 검기가 지나간 자리에 불티가 남는다
            Vector2 side = new Vector2(-dir.y, dir.x);
            if (Random.value < 0.1f) Vfx.Star(pos + side * Random.Range(-0.45f, 0.45f) * width, 0.45f, 0.28f, Color.Lerp(color, Color.white, 0.7f));
            if (Random.value < 0.75f)
                Vfx.Glow(pos + side * Random.Range(-0.5f, 0.5f) * width, -dir * Random.Range(0.5f, 2f),
                    Random.Range(0.08f, 0.18f), Random.Range(0.2f, 0.4f), color);
            if (traveled >= range) Release();
        }
    }
}
