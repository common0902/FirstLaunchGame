using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>보스가 땅에서 솟게 하는 것 하나 (뿌리·물기둥·얼음·불기둥): 붉은 표시 → 솟구침 → 잠시 서 있다가 땅속으로 돌아간다. 서 있는 동안 닿으면 다친다.</summary>
    public class RootSpike : Pooled
    {
        const float RiseTime = 0.12f, SinkTime = 0.3f;

        public static readonly List<RootSpike> Active = new List<RootSpike>(16);
        public static void ResetStatics() => Active.Clear();

        public Vector2 Position { get; private set; }
        /// <summary>땅 위로 솟아 있는지 (솟기 전의 표시는 DangerMark가 맡는다)</summary>
        public bool Standing => up && age < life;

        SpriteRenderer sr;
        GameManager gm;
        float age, delay, life, radius, damage;
        Element element;
        bool up;

        protected override void OnCreated()
        {
            sr = Gfx.NewSprite("Root", transform, GameManager.Db.rootSpike, Gfx.OrderEnemy + 4, Color.white);
        }

        /// <param name="delay">붉은 표시가 뜨고 솟기까지의 시간</param>
        /// <param name="life">솟은 채로 남는 시간</param>
        public static void Launch(Vector2 at, float delay, float life, float damage, Sprite sprite, Element element)
        {
            GameConfig cfg = GameManager.Config;
            RootSpike r = Pool<RootSpike>.Get();
            r.gm = GameManager.I;
            r.Position = at;
            r.transform.position = at;
            r.age = 0f;
            r.delay = delay;
            r.life = life;
            r.damage = damage;
            r.element = element;
            r.sr.sprite = sprite;
            r.radius = cfg.rootRadius;
            r.up = false;
            r.sr.enabled = false;
            r.sr.flipX = Random.value < 0.5f;
            DangerMark.Show(at, cfg.rootRadius, 0f, delay, damage);
            Active.Add(r);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f || gm == null || gm.State != GameState.Playing) return;
            age += dt;
            if (!up)
            {
                if (age < delay) return;
                up = true;
                age = 0f;
                sr.enabled = true;
                Vfx.Burst(Position, new Color(0.33f, 0.36f, 0.36f), 9, 3f, 7f, 0.1f, 0.18f, 0.25f, 0.5f);
                if (element == Element.Water) Vfx.Drops(Position, GameManager.Db.waterColor, 8, 3f, 7f, 0.26f);
                else if (element == Element.Fire) Vfx.Sparks(Position, GameManager.Db.fireColor, 9, 4f, 9f);
                Vfx.SmokePuff(Position, Gfx.SmokeColor(0.4f), 3, 0.4f, 0.7f, 0.5f);
                Juice.Shake(0.16f);
                Sound.Play(element == Element.Water ? Sfx.Water : element == Element.Fire ? Sfx.Fire : Sfx.Grass);
            }
            float rise = Mathf.Clamp01(age / RiseTime), sink = Mathf.Clamp01((age - life) / SinkTime);
            float k = (rise < 1f ? rise * 1.15f : 1f + 0.15f * Mathf.Clamp01(1f - (age - RiseTime) / 0.12f)) * (1f - sink);
            float s = Gfx.ScaleForWidth(sr.sprite, radius * 1.7f);
            sr.transform.localScale = new Vector3(s, s * Mathf.Max(0.02f, k), 1f);
            sr.transform.localPosition = new Vector3(0f, sr.sprite.bounds.size.y * s * k * 0.42f - radius * 0.3f, 0f);   // 밑동은 그대로 두고 위로 자란다
            if (Standing)
            {
                float reach = radius * 0.62f + gm.ConfigAsset.playerRadius * 0.5f;
                if ((gm.Player.Position - Position).sqrMagnitude <= reach * reach)
                    gm.Player.Health.TakeDamage(damage * gm.StageDamageMul);
            }
            if (sink >= 1f) Release();
        }

        protected override void OnReleased() => Active.Remove(this);
    }
}
