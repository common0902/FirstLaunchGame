using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 풀 원소 반응과 씨앗 새싹. 수치는 GameConfig (전부 테스트 값).
    /// - 산불(씨앗+화상): 반응한 적이 피해를 받고, 주변 적 몇 마리에게 불이 옮겨붙는다(피해+화상).
    ///   옮겨붙은 적에게 씨앗이 있으면 잠시 뒤 그 적에서 다시 산불이 일어나 번져 나간다.
    /// - 개화(씨앗+젖음): 꽃이 피어 주변 적을 묶고 피해를 주며, 플레이어를 조금 회복시킨다 (회복 간격 상한).
    /// - 새싹: 씨앗이 심어진 적이 죽으면 잠시 뒤 터져 주변에 작은 피해 (원소 없음).
    /// </summary>
    public static class GrassReactions
    {
        static readonly List<Enemy> buffer = new List<Enemy>(48);
        static readonly List<Enemy> picks = new List<Enemy>(8);
        static float nextBloomHealTime;

        public static int SproutCount;

        public static void ResetStatics()
        {
            nextBloomHealTime = 0f;
            SproutCount = 0;
            Sprout.ResetCount();
        }

        /// <param name="innate">타고난 속성으로 일어난 반응 (이름표를 띄엄띄엄 띄운다)</param>
        public static void Wildfire(Enemy source, GameConfig cfg, bool innate = false) => Wildfire(source, source.Position, cfg, innate, 1f);

        /// <param name="source">반응한 적. 되풀이된 산불은 자리에서 일어나므로 null이다</param>
        /// <param name="power">피해 배율</param>
        internal static void Wildfire(Enemy source, Vector2 center, GameConfig cfg, bool innate, float power)
        {
            GameDatabase db = GameManager.Db;
            Color fire = db.fireColor;
            Color hot = Color.Lerp(fire, Color.white, 0.5f);

            // 반응이 일어난 자리: 불길이 확 솟고 타는 잎사귀가 흩어진다
            Fx.Explosion(center, 1.2f, fire);
            Vfx.SparksCone(center, Vector2.up, 50f, hot, 10, 5f, 11f);
            Vfx.Leaves(center, Color.Lerp(db.grassColor, fire, 0.7f), 10, 2f, 6f, 0.32f, 0.8f);
            for (int i = 0; i < 6; i++)
                Vfx.Glow(center + Random.insideUnitCircle * 0.5f, Vector2.up * Random.Range(2f, 4f), Random.Range(0.3f, 0.5f), 0.5f, fire);
            if (power >= 1f) DamagePopup.ShowText(center, "산불!", hot, 1.3f, DamageSystem.LabelGap(innate));
            float mul = power * GameManager.I.Relics.ReactionMul;
            DamageSystem.Deal(source, cfg.wildfireDamage * mul, Element.None, false);

            // 가까운 적부터 몇 마리에게 옮겨붙는다
            EnemyQuery.Circle(center, cfg.wildfireSpreadRadius, buffer);
            picks.Clear();
            for (int n = 0; n < cfg.wildfireSpreadCount; n++)
            {
                Enemy best = null;
                float bestSqr = float.MaxValue;
                for (int i = 0; i < buffer.Count; i++)
                {
                    Enemy e = buffer[i];
                    if (e == source || e.IsDead || picks.Contains(e)) continue;
                    float d = (e.Position - center).sqrMagnitude;
                    if (d < bestSqr) { bestSqr = d; best = e; }
                }
                if (best == null) break;
                picks.Add(best);
            }

            for (int i = 0; i < picks.Count; i++)
            {
                Enemy e = picks[i];
                Vector2 to = e.Position;
                // 불길이 옮겨 가는 줄기
                Vector2 delta = to - center;
                int steps = Mathf.Clamp(Mathf.RoundToInt(delta.magnitude * 4f), 4, 12);
                for (int s = 1; s <= steps; s++)
                {
                    float t = s / (float)steps;
                    Vector2 p = center + delta * t + Vector2.up * Mathf.Sin(t * Mathf.PI) * 0.7f;
                    Vfx.Glow(p, Vector2.up * Random.Range(0.6f, 1.6f), Random.Range(0.28f, 0.42f), Random.Range(0.35f, 0.5f), fire);
                    Vfx.Glow(p, Vector2.up * Random.Range(0.6f, 1.6f), Random.Range(0.12f, 0.2f), 0.3f, hot);
                }
                // 옮겨붙은 자리에서도 불이 확 붙는다
                Fx.Glow(to, 1.6f, Gfx.WithAlpha(fire, 0.6f), 0.3f);
                Vfx.Sparks(to, hot, 5, 3f, 8f);

                e.RestInnate(cfg.innateRecharge);
                if (DamageSystem.Deal(e, cfg.wildfireSpreadDamage * mul, Element.None, false)) continue;
                // 원래 불타고 있는 불 속성 적에게는 옮겨붙지 않는다. 안 그러면 풀로 한 번 때릴 때마다 산불이 무리 전체로 이어진다
                if (innate && e.Innate == Element.Fire) continue;
                e.SetBurn(cfg.burnDuration);
                // 씨앗이 남아 있으면 잠시 뒤 그 적에서 다시 산불 → 번져 나가는 연쇄
                if (e.SeedTimer > 0f) WildfireChain.Schedule(e, cfg.wildfireChainDelay);
            }
            if (!innate) Juice.Shake(0.08f);
        }

        public static void Bloom(Vector2 center, GameConfig cfg, bool innate = false, float power = 1f)
        {
            GameDatabase db = GameManager.Db;
            BloomFx.Play(center, cfg.bloomRadius);
            Fx.Shockwave(center, cfg.bloomRadius, Gfx.WithAlpha(db.bloomColor, 0.8f), 0.4f);
            Fx.Burst(center, cfg.bloomRadius * 0.85f, db.bloomColor, Element.Grass);
            Vfx.Leaves(center, db.bloomColor, 14, 2f, 6f, 0.32f, 0.9f);
            Vfx.Leaves(center, db.grassColor, 6, 1.5f, 4.5f, 0.26f, 0.7f);
            Vfx.Stars(center, new Color(1f, 0.95f, 0.85f), 4, cfg.bloomRadius * 0.7f, 0.6f);
            if (power >= 1f) DamagePopup.ShowText(center, "개화!", Color.Lerp(db.bloomColor, Color.white, 0.3f), 1.3f, DamageSystem.LabelGap(innate));

            EnemyQuery.Circle(center, cfg.bloomRadius, buffer);
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                e.RestInnate(cfg.innateRecharge);
                if (DamageSystem.Deal(e, cfg.bloomDamage * power * GameManager.I.Relics.ReactionMul, Element.None, false)) continue;
                e.SetRooted(cfg.bloomRootDuration);
            }

            // 회복은 간격 상한이 있어 개화가 연달아 터져도 쏟아지지 않는다. 되풀이된 개화는 회복하지 않는다
            if (power >= 1f && Time.time >= nextBloomHealTime && cfg.bloomHeal > 0f)
            {
                nextBloomHealTime = Time.time + cfg.bloomHealInterval;
                PlayerController player = GameManager.I.Player;
                player.Health.Heal(cfg.bloomHeal, false);
                // 꽃에서 플레이어로 날아가는 생명력
                Vector2 delta = player.Position - center;
                Vfx.Glow(center, delta * 2.2f, 0.28f, 0.45f, new Color(0.6f, 1f, 0.6f, 0.9f));
            }
        }

        /// <summary>씨앗이 심어진 적이 죽은 자리</summary>
        public static void SproutBurst(Vector2 center, GameConfig cfg)
        {
            SproutCount++;
            EnemyQuery.Circle(center, cfg.seedSproutRadius, buffer);
            for (int i = 0; i < buffer.Count; i++)
                DamageSystem.Deal(buffer[i], cfg.seedSproutDamage, Element.None, false);
        }
    }

    /// <summary>씨앗이 터지는 새싹: 잠깐 뒤 돋아나 주변에 작은 피해</summary>
    public class Sprout : Pooled
    {
        const int MaxActive = 40;
        static int active;

        SpriteRenderer sr;
        Transform tr;
        float timer, delay, life;
        bool burst;

        internal static void ResetCount() => active = 0;

        public static void Spawn(Vector2 pos)
        {
            if (active >= MaxActive) return;
            Pool<Sprout>.Get().Begin(pos);
        }

        protected override void OnCreated()
        {
            tr = transform;
            sr = Gfx.NewSprite("Sprout", tr, null, Gfx.OrderEnemy - 1, Color.white);
        }

        void Begin(Vector2 pos)
        {
            active++;
            GameConfig cfg = GameManager.Config;
            tr.position = pos;
            sr.sprite = GameManager.Db.sprout;
            sr.color = new Color(1f, 1f, 1f, 0f);
            delay = cfg.seedSproutDelay;
            life = 0.45f;
            timer = 0f;
            burst = false;
        }

        protected override void OnReleased() => active = Mathf.Max(0, active - 1);

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            timer += dt;
            GameConfig cfg = GameManager.Config;
            if (!burst && timer >= delay)
            {
                burst = true;
                GameDatabase db = GameManager.Db;
                Vector2 p = tr.position;
                Vfx.Leaves(p, db.grassColor, 5, 2f, 5f, 0.24f, 0.5f);
                Fx.Shockwave(p, cfg.seedSproutRadius, Gfx.WithAlpha(Color.Lerp(db.grassColor, Color.white, 0.3f), 0.55f), 0.25f);
                GrassReactions.SproutBurst(p, cfg);
            }
            float t = Mathf.Clamp01((timer - delay) / life);
            if (timer < delay) t = 0f;
            float pop = timer < delay ? 0f : Mathf.Sin(Mathf.Min(1f, t * 2.5f) * Mathf.PI * 0.5f);
            float size = cfg.seedSproutRadius * 0.9f * (0.4f + 0.6f * pop);
            tr.localScale = Vector3.one * Gfx.ScaleForWidth(sr.sprite, size);
            sr.color = new Color(1f, 1f, 1f, timer < delay ? 0f : 1f - t * t);
            if (timer >= delay + life) Release();
        }
    }

    /// <summary>산불 연쇄를 잠시 뒤에 일으키는 타이머 (재귀 호출과 한 프레임 폭주를 막는다)</summary>
    public class WildfireChain : Pooled
    {
        Enemy target;
        int uid;
        float timer;

        public static void Schedule(Enemy e, float delay)
        {
            WildfireChain c = Pool<WildfireChain>.Get();
            c.target = e;
            c.uid = e.Uid;
            c.timer = delay;
        }

        void Update()
        {
            timer -= Time.deltaTime;
            if (timer > 0f) return;
            Enemy e = target;
            target = null;
            if (e != null && !e.IsDead && e.Uid == uid) DamageSystem.TryReaction(e, GameManager.Config);
            Release();
        }
    }

    /// <summary>개화 꽃: 피어났다가 시든다</summary>
    public class BloomFx : Pooled
    {
        SpriteRenderer sr, glow;
        Transform tr;
        float timer, radius;
        const float Life = 0.9f;

        public static void Play(Vector2 pos, float radius)
        {
            BloomFx b = Pool<BloomFx>.Get();
            b.tr.position = pos;
            b.radius = radius;
            b.timer = 0f;
            b.tr.rotation = Quaternion.Euler(0f, 0f, Random.Range(0f, 360f));
            b.Apply(0f);
        }

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            glow = Gfx.NewGlow("Glow", tr, db.softCircle, Gfx.OrderZone + 3, Color.white);
            sr = Gfx.NewSprite("Flower", tr, db.bloom, Gfx.OrderZone + 4, Color.white);
        }

        void Update()
        {
            timer += Time.deltaTime;
            if (timer >= Life) { Release(); return; }
            Apply(timer / Life);
        }

        void Apply(float t)
        {
            float open = 1f - Mathf.Pow(1f - Mathf.Clamp01(t * 3f), 3f);
            float fade = t < 0.6f ? 1f : 1f - (t - 0.6f) / 0.4f;
            Gfx.SetDiameter(sr.transform, sr.sprite, radius * 1.6f * (0.3f + 0.7f * open));
            sr.color = new Color(1f, 1f, 1f, fade);
            Gfx.SetDiameter(glow.transform, glow.sprite, radius * 2.6f * open);
            glow.color = Gfx.WithAlpha(GameManager.Db.bloomColor, 0.35f * fade);
            tr.Rotate(0f, 0f, 40f * Time.deltaTime);
        }
    }
}
