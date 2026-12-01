using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 가시밭: 플레이어가 지나간 자리에 가시덤불이 돋는다. 밟은 적은 주기적으로 피해를 받고 느려진다.
    /// 쫓아오는 적이 플레이어 경로를 밟게 되므로 도망치며 싸우는 스킬. 가만히 있으면 발밑에만 돋는다.
    /// Lv.7 가시 덩굴숲: 덤불이 사라질 때 가시가 솟구쳐 범위 피해.
    /// 수치: damage(틱당 피해), cooldown(가만히 있을 때 덤불이 돋는 간격), count(동시에 유지되는 덤불 수),
    ///       area(덤불 반지름), duration(덤불 지속), tickInterval, range(덤불 사이 이동 거리),
    ///       special(감속 비율), special2(사라질 때 가시 폭발 피해, 0=없음)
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
        float radius, life, time, tickTimer, tickInterval, damage, slow, burstDamage;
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
            slow = s.special;
            burstDamage = skill.Dmg(s.special2);
            color = skill.MainColor;
            time = 0f;
            tickTimer = tickInterval * 0.5f;
            withering = false;

            tr.position = pos;
            tr.rotation = Quaternion.Euler(0f, 0f, Random.Range(0f, 360f));
            sr.sprite = skill.Data.mainSprite;
            Gfx.SetDiameter(shade.transform, shade.sprite, radius * 2.4f);
            Apply();
            // 돋아나는 순간 흙과 잎이 튄다
            Vfx.Burst(pos, Color.Lerp(color, new Color(0.45f, 0.32f, 0.2f), 0.4f), 4, 0.8f, 2.2f, 0.06f, 0.12f, 0.2f, 0.35f);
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
                for (int i = 0; i < buffer.Count; i++)
                {
                    Enemy e = buffer[i];
                    if (DamageSystem.Deal(e, damage, Element.Grass)) continue;
                    e.SetSlow(slow, tickInterval + 0.15f);
                }
                if (buffer.Count > 0)
                    Vfx.SparksCone(Center, Vector2.up, 70f, Color.Lerp(color, Color.white, 0.4f), 2, 2f, 4.5f);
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
            shade.color = new Color(0.1f, 0.2f, 0.06f, 0.35f * fade);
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
                EnemyQuery.Circle(Center, r, buffer);
                for (int i = 0; i < buffer.Count; i++)
                    DamageSystem.Deal(buffer[i], burstDamage, Element.Grass);
            }
            Owner = null;
            Release();
        }
    }
}
