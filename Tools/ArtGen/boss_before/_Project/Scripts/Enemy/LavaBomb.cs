using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 화염 맵 보스가 쏘아 올린 용암 덩이 하나: 바닥에 붉은 표시 → 덩이가 떨어져 폭발 → 잠시 남는 용암 웅덩이.
    /// 플레이어만 다친다. 수치는 GameConfig의 '용암 분출'.
    /// </summary>
    public class LavaBomb : Pooled
    {
        const float FallTime = 0.4f, FallHeight = 10f, FadeTime = 0.4f, RockWidth = 1.05f;
        static readonly Color AreaColor = new Color(0.9f, 0.25f, 0.14f, 0.22f), FillColor = new Color(0.9f, 0.25f, 0.14f, 0.36f), EdgeColor = new Color(0.79f, 0.3f, 0.2f, 0.95f);

        /// <summary>떨어지는 중이거나 바닥에 남아 있는 것 전부</summary>
        public static readonly List<LavaBomb> Active = new List<LavaBomb>(16);

        public static void ResetStatics() => Active.Clear();

        /// <summary>떨어질 자리(또는 웅덩이)의 중심</summary>
        public Vector2 Position { get; private set; }
        /// <summary>떨어지기까지 남은 시간. 이미 떨어졌으면 0</summary>
        public float TimeToLand => landed ? 0f : wait + delay - timer;

        Transform tr;
        SpriteRenderer area, fill, edge, rock, pool;
        GameManager gm;
        float timer, wait, delay, radius, tailTimer, spin;
        bool landed;

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            // 붉은 고리와 띠는 언제나 '보스의 위험 표시'다 (돌진 예고와 같은 색)
            area = Gfx.NewSprite("Area", tr, db.circle, Gfx.OrderZone + 4, AreaColor);
            fill = Gfx.NewSprite("Fill", tr, db.circle, Gfx.OrderZone + 5, FillColor);
            edge = Gfx.NewSprite("Edge", tr, db.ring, Gfx.OrderZone + 6, EdgeColor);
            pool = Gfx.NewSprite("Pool", tr, db.lavaPool, Gfx.OrderZone + 1, Color.white);
            rock = Gfx.NewSprite("Rock", tr, db.lavaRock, Gfx.OrderFx + 2, Color.white);
        }

        /// <param name="wait">표시가 뜨기 전에 기다리는 시간 (여러 덩이가 차례로 떨어지게)</param>
        public static void Launch(Vector2 target, float wait)
        {
            LavaBomb bomb = Pool<LavaBomb>.Get();
            GameConfig cfg = GameManager.Config;
            bomb.gm = GameManager.I;
            bomb.Position = target;
            bomb.tr.position = target;
            bomb.wait = wait;
            bomb.delay = Mathf.Max(FallTime, cfg.eruptionDelay);
            bomb.radius = cfg.eruptionRadius;
            bomb.timer = 0f;
            bomb.tailTimer = 0f;
            bomb.landed = false;
            bomb.spin = Random.Range(0f, 360f);
            Gfx.SetDiameter(bomb.area.transform, bomb.area.sprite, bomb.radius * 2f);
            Gfx.SetDiameter(bomb.edge.transform, bomb.edge.sprite, bomb.radius * 2f / 0.92f);   // 고리 그림의 선은 반지름의 0.92 지점에 있다
            bomb.pool.transform.localRotation = Quaternion.Euler(0f, 0f, Random.Range(0f, 360f));
            bomb.ShowWarning(false);
            bomb.rock.enabled = false;
            bomb.pool.enabled = false;
            Active.Add(bomb);
        }

        void ShowWarning(bool on) => area.enabled = fill.enabled = edge.enabled = on;

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f || gm == null || gm.State != GameState.Playing) return;
            timer += dt;
            if (timer < wait) return;
            float t = timer - wait;
            if (!landed) Falling(t, dt);
            else Pooling(t - delay, dt);
        }

        void Falling(float t, float dt)
        {
            ShowWarning(true);
            // 표시가 안쪽부터 차오르고, 가득 차는 순간 떨어진다
            Gfx.SetDiameter(fill.transform, fill.sprite, radius * 2f * Mathf.Clamp01(t / delay));
            float left = delay - t;
            if (left < FallTime)
            {
                float k = Mathf.Clamp01(left / FallTime);
                var at = new Vector3(k * 1.6f, k * FallHeight, 0f);
                rock.enabled = true;
                rock.transform.localPosition = at;
                rock.transform.localScale = Vector3.one * Gfx.ScaleForWidth(rock.sprite, RockWidth);
                rock.transform.localRotation = Quaternion.Euler(0f, 0f, spin + t * 420f);
                tailTimer -= dt;
                if (tailTimer <= 0f)
                {
                    tailTimer = 0.035f;
                    Fx.Tail((Vector2)(tr.position + at), new Vector2(-0.16f, -1f).normalized, 1.5f, false, 0.22f, Gfx.OrderFx + 1);
                }
            }
            if (left > 0f) return;
            Land();
        }

        void Land()
        {
            landed = true;
            ShowWarning(false);
            rock.enabled = false;
            pool.enabled = true;
            Fx.Explosion(Position, radius, GameManager.Db.fireColor);
            Juice.Shake(0.22f);
            Sound.Play(Sfx.Fire);
            HurtIfInside(radius, GameManager.Config.eruptionDamage);
        }

        void Pooling(float age, float dt)
        {
            float life = GameManager.Config.lavaDuration;
            float grow = Mathf.Clamp01(age / 0.12f), fade = Mathf.Clamp01((life - age) / FadeTime);
            Gfx.SetDiameter(pool.transform, pool.sprite, radius * 1.9f * (0.7f + 0.3f * grow) * (1f + 0.02f * Mathf.Sin(age * 7f)));
            pool.color = new Color(1f, 1f, 1f, fade);
            tailTimer -= dt;
            if (tailTimer <= 0f && fade >= 1f)
            {
                tailTimer = Random.Range(0.12f, 0.24f);
                Vfx.Glow(Position + Random.insideUnitCircle * radius * 0.6f, Vector2.up * Random.Range(0.8f, 1.8f), Random.Range(0.1f, 0.2f), 0.5f, GameManager.Db.fireColor);
            }
            // 식어 가는 동안에는 밟아도 다치지 않는다
            if (fade >= 1f) HurtIfInside(radius * 0.8f, GameManager.Config.lavaDamage);
            if (age >= life) Release();
        }

        void HurtIfInside(float reach, float damage)
        {
            if ((gm.Player.Position - Position).sqrMagnitude <= reach * reach)
                gm.Player.Health.TakeDamage(damage * gm.StageDamageMul);
        }

        protected override void OnReleased() => Active.Remove(this);
    }
}
