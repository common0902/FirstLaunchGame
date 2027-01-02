using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 적이 쏘는 것 하나 (보스의 깃털·빛방울, 달해파리의 빛방울). 곧게 날아가 플레이어에게만 맞는다.
    /// 주인공의 마법과 헷갈리지 않게 그림은 모두 붉은 테두리와 크림색 심이다.
    /// </summary>
    public class EnemyShot : Pooled
    {
        const float MaxDistance = 15f, FadeDistance = 1.2f;

        public static readonly List<EnemyShot> Active = new List<EnemyShot>(64);
        public static void ResetStatics() => Active.Clear();

        public Vector2 Position { get; private set; }
        public Vector2 Velocity { get; private set; }
        public float Radius { get; private set; }

        SpriteRenderer sr;
        GameManager gm;
        float damage, travelled, scale, age;

        protected override void OnCreated()
        {
            sr = Gfx.NewSprite("Shot", transform, null, Gfx.OrderProjectile + 6, Color.white);
        }

        /// <param name="width">그림 폭 (월드 단위)</param>
        /// <param name="radius">맞는 판정의 반지름</param>
        /// <param name="damage">스테이지 피해 배율을 곱하기 전 값</param>
        public static EnemyShot Fire(Sprite sprite, Vector2 from, Vector2 velocity, float width, float radius, float damage)
        {
            EnemyShot s = Pool<EnemyShot>.Get();
            s.gm = GameManager.I;
            s.Position = from;
            s.Velocity = velocity;
            s.Radius = radius;
            s.damage = damage;
            s.travelled = s.age = 0f;
            s.sr.sprite = sprite;
            s.scale = sprite != null ? Gfx.ScaleForWidth(sprite, width) : 1f;
            s.sr.color = Color.white;
            s.transform.SetPositionAndRotation(from, Quaternion.Euler(0f, 0f, Gfx.Angle(velocity)));
            s.transform.localScale = Vector3.one * s.scale * 0.5f;
            Active.Add(s);
            return s;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f || gm == null || gm.State != GameState.Playing) return;
            if (gm.Relics.Halting && !gm.BossPhase) return;      // 보스의 공격은 멈추지 않는다
            age += dt;
            Vector2 move = Velocity * dt;
            Position += move;
            travelled += move.magnitude;
            transform.position = Position;
            transform.localScale = Vector3.one * scale * (Mathf.Lerp(0.5f, 1f, age / 0.1f) * (1f + 0.05f * Mathf.Sin(age * 18f)));
            float left = MaxDistance - travelled;
            // 보스전에서는 원 밖으로 나가면 곧 사라진다
            if (BossArena.Active != null) left = Mathf.Min(left, BossArena.Active.Radius + FadeDistance - (Position - BossArena.Active.Center).magnitude);
            sr.color = Gfx.WithAlpha(Color.white, Mathf.Clamp01(left / FadeDistance * 1.6f));
            if (left <= 0f) { Release(); return; }

            float reach = Radius + gm.ConfigAsset.playerRadius * 0.8f;
            if ((gm.Player.Position - Position).sqrMagnitude > reach * reach) return;
            gm.Player.Health.TakeDamage(damage * gm.StageDamageMul);
            Vfx.Sparks(Position, new Color(0.88f, 0.31f, 0.25f), 6, 3f, 6f);
            Release();
        }

        protected override void OnReleased() => Active.Remove(this);
    }
}
