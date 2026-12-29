using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 화염검: 플레이어가 바라보는 방향 전방을 크게 베는 참격.
    /// Lv.3 화염 검기 / Lv.5 2연속 베기 / Lv.7 푸른 화염의 360도 검무.
    /// 수치: damage(참격 1회 피해), cooldown, count(연속 베기 횟수), area(검 사거리=반지름),
    ///       speed(검기 속도), range(검기 사거리), special(검기 피해 배율, 0이면 검기 없음), special2(참격 각도)
    /// </summary>
    public class FlameSwordSkill : SkillBase
    {
        static readonly List<Enemy> buffer = new List<Enemy>(48);

        int slashesLeft;
        float slashTimer;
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
            float damage = Dmg(s.damage);

            int hitCount = 0;
            EnemyQuery.Circle(origin, reach, buffer);
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                Vector2 to = e.Position - origin;
                if (!fullCircle)
                {
                    // 플레이어와 겹친 적은 각도와 상관없이 맞는다
                    if (to.sqrMagnitude > 0.25f && Vector2.Angle(dir, to) > arc * 0.5f) continue;
                }
                hitCount++;
                // 베인 방향으로 불꽃이 튄다
                if (hitCount <= 6 && to.sqrMagnitude > 0.01f)
                    Vfx.SparksCone(e.Position, to.normalized, 30f, Color.Lerp(MainColor, Color.white, 0.5f), 3, 5f, 10f);
                DamageSystem.Deal(e, damage, Element.Fire);
            }
            // 여럿을 벨수록 손맛이 묵직하다
            if (hitCount > 0) Juice.Shake(Mathf.Min(0.08f + hitCount * 0.02f, 0.25f));
            if (hitCount >= 6) Juice.HitStop(0.03f);

            // 참격 연출
            Color color = MainColor;
            FxArt art = db.fx;
            Sprite[] slash = IsFinal && art.slashBlue != null && art.slashBlue.Length > 0 ? art.slashBlue : art.slash;
            Sprite sized = slash != null && slash.Length > 0 ? slash[0] : null;
            float k = Gfx.ScaleForWidth(sized, reach * 2.13f);   // 궤적 바깥선이 닿는 거리와 같게
            float angle = Gfx.Angle(dir);
            mirror = !mirror;
            float sweep = mirror ? -1f : 1f;
            Vector3 small = new Vector3(k * 0.94f, k * 0.94f * sweep, 1f), full = new Vector3(k, k * sweep, 1f);
            if (fullCircle)
            {
                for (int i = 0; i < 3; i++)
                    SpriteFx.Play(slash, origin, angle + i * 120f, small, full, Color.white, 0.32f, Gfx.OrderFx, -420f * sweep);
                Fx.Glow(origin, reach * 2.8f, Gfx.WithAlpha(color, 0.8f), 0.32f);
                for (int i = 0; i < 12; i++)
                {
                    Vector2 d = Gfx.Dir(i * 30f + Random.Range(-10f, 10f));
                    Vector2 tangent = new Vector2(d.y, -d.x) * sweep;
                    Vfx.Glow(origin + d * reach * Random.Range(0.8f, 1f), tangent * Random.Range(2f, 5f) + d * 1.5f,
                        Random.Range(0.08f, 0.18f), Random.Range(0.3f, 0.5f), color);
                }
            }
            else
            {
                SpriteFx.Play(slash, origin, angle, small, full, Color.white, 0.24f, Gfx.OrderFx, -40f * sweep);
                Fx.Glow(origin + dir * (reach * 0.55f), reach * 2f, Gfx.WithAlpha(color, 0.8f), 0.24f);
                // 칼끝 궤적을 따라 흩날리는 불티
                float half = Mathf.Min(arc, 200f) * 0.5f;
                for (int i = 0; i < 7; i++)
                {
                    Vector2 d = Gfx.Rotate(dir, Random.Range(-half, half));
                    Vfx.Glow(origin + d * reach * Random.Range(0.8f, 1f), d * Random.Range(1.5f, 4.5f),
                        Random.Range(0.08f, 0.17f), Random.Range(0.22f, 0.42f), color);
                }
            }

            // 화염 검기
            if (s.special > 0f)
            {
                Pool<SwordWave>.Get().Launch(this, origin + dir * (reach * 0.4f), dir,
                    damage * s.special, s.speed, s.range, reach * 0.9f, color);
            }
        }
    }

    /// <summary>화염 검기: 직선으로 날아가며 적을 관통한다. 같은 적은 한 번만 맞는다.</summary>
    public class SwordWave : Pooled
    {
        static readonly List<Enemy> buffer = new List<Enemy>(32);

        readonly HashSet<int> hitIds = new HashSet<int>();
        Transform tr;
        SpriteRenderer sr;
        Vector2 dir;
        float speed, range, traveled, damage, width;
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
            float k = sr.sprite != null ? width / sr.sprite.bounds.size.y : 1f;
            sr.transform.localScale = new Vector3(k, k, 1f);
        }

        void Update()
        {
            float step = speed * Time.deltaTime;
            Vector2 pos = (Vector2)tr.position + dir * step;
            tr.position = pos;
            traveled += step;

            EnemyQuery.Circle(pos, width * 0.5f, buffer);
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                if (!hitIds.Add(e.Uid)) continue;
                DamageSystem.Deal(e, damage, Element.Fire);
            }

            float remain = 1f - traveled / range;
            sr.color = Gfx.WithAlpha(Color.white, Mathf.Clamp01(remain * 6f));
            // 검기가 지나간 자리에 불티가 남는다
            Vector2 side = new Vector2(-dir.y, dir.x);
            if (Random.value < 0.6f)
                Vfx.Glow(pos + side * Random.Range(-0.5f, 0.5f) * width, -dir * Random.Range(0.5f, 2f),
                    Random.Range(0.08f, 0.18f), Random.Range(0.2f, 0.4f), color);
            if (traveled >= range) Release();
        }
    }
}
