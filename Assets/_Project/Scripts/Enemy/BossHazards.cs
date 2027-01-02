using System;
using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>보스 공격에만 쓰는 그림. 모두 붉은 테두리와 크림색 심이라 주인공의 마법과 헷갈리지 않는다</summary>
    [Serializable]
    public class BossArt
    {
        [Tooltip("회오리가 도는 그림")] public Sprite[] whirl;
        [Tooltip("떨어지는 바위")] public Sprite rock;
        [Tooltip("혀 (가로로 늘여 쓴다)")] public Sprite tongue;
        public Sprite tongueTip;
        [Tooltip("뿔을 휘두른 자국. 가운데가 축이고 오른쪽을 바라본다")] public Sprite sweep;
    }

    /// <summary>안개깃이 일으키는 회오리. 보스 둘레에서 태어나 돌면서 바깥으로 퍼진다. 닿으면 다친다.</summary>
    public class Whirl : Pooled
    {
        const float FrameTime = 0.07f, FadeTime = 0.35f, Width = 1.7f;

        public static readonly List<Whirl> Active = new List<Whirl>(16);
        public static void ResetStatics() => Active.Clear();

        public Vector2 Position { get; private set; }
        public Vector2 Velocity { get; private set; }
        public float Radius { get; private set; }

        SpriteRenderer sr;
        GameManager gm;
        Vector2 center;
        float angle, reach, turn, age, dust, fade;

        protected override void OnCreated()
        {
            sr = Gfx.NewSprite("Whirl", transform, null, Gfx.OrderPlayer + 2, Color.white);
        }

        /// <param name="angle">태어나는 방향(도)</param>
        /// <param name="turn">1 = 반시계, -1 = 시계 방향으로 돈다</param>
        public static void Launch(Vector2 center, float angle, float turn)
        {
            Whirl w = Pool<Whirl>.Get();
            w.gm = GameManager.I;
            w.center = center;
            w.angle = angle;
            w.turn = turn;
            w.reach = 1.1f;
            w.age = w.dust = 0f;
            w.fade = 1f;
            w.Radius = GameManager.Config.gustRadius;
            w.Position = center + Gfx.Dir(angle) * w.reach;
            w.Velocity = Vector2.zero;
            w.Draw();
            Active.Add(w);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f || gm == null || gm.State != GameState.Playing) return;
            age += dt;
            float speed = gm.ConfigAsset.gustSpeed;
            // 같은 빠르기로 돌면서 퍼지므로, 바깥으로 갈수록 천천히 도는 나선이 된다
            reach += speed * 0.58f * dt;
            angle += turn * speed * 0.82f / reach * Mathf.Rad2Deg * dt;
            Vector2 next = center + Gfx.Dir(angle) * reach;
            Velocity = (next - Position) / dt;
            Position = next;
            BossArena arena = BossArena.Active;
            bool outside = arena == null ? age > 6f : (Position - arena.Center).magnitude > arena.Radius - 0.1f;
            if (outside || fade < 1f) fade -= dt / FadeTime;
            Draw();
            if (fade <= 0f) { Release(); return; }
            dust -= dt;
            if (dust <= 0f) { dust = 0.11f; Vfx.SmokePuff(Position, Gfx.SmokeColor(0.34f), 1, 0.25f, 0.55f, 0.5f); }
            float hit = Radius + gm.ConfigAsset.playerRadius * 0.7f;
            if (fade >= 1f && age > 0.15f && (gm.Player.Position - Position).sqrMagnitude <= hit * hit)
                gm.Player.Health.TakeDamage(gm.ConfigAsset.gustDamage * gm.StageDamageMul);
        }

        void Draw()
        {
            Sprite[] art = gm.Database.bossArt.whirl;
            if (art == null || art.Length == 0) return;
            sr.sprite = art[(int)(age / FrameTime) % art.Length];
            float k = Gfx.ScaleForWidth(sr.sprite, Width) * Mathf.Clamp01(age / 0.2f) * Mathf.Clamp01(fade + 0.2f);
            sr.transform.localScale = new Vector3(k * (1f + 0.06f * Mathf.Sin(age * 15f)), k, 1f);
            sr.transform.localPosition = new Vector3(0f, sr.sprite.bounds.size.y * k * 0.36f, 0f);
            sr.color = Gfx.WithAlpha(Color.white, Mathf.Clamp01(fade));
            transform.position = Position;
        }

        protected override void OnReleased() => Active.Remove(this);
    }

    /// <summary>달두꺼비의 혀. 입에서 곧게 뻗었다가 감겨 들어간다 (맞는 판정은 DangerMark가 맡는다)</summary>
    public class BossTongue : MonoBehaviour
    {
        const float OutTime = 0.08f, HoldTime = 0.1f, BackTime = 0.2f, Thickness = 0.62f;

        SpriteRenderer strip, tip;
        Vector2 from, dir;
        float length, age;

        public static BossTongue Create(GameDatabase db)
        {
            var t = new GameObject("BossTongue").AddComponent<BossTongue>();
            t.strip = Gfx.NewSprite("Strip", t.transform, db.bossArt.tongue, Gfx.OrderPlayer + 6, Color.white);
            t.strip.drawMode = SpriteDrawMode.Sliced;      // 둥근 뿌리는 그대로 두고 길이만 늘인다
            t.tip = Gfx.NewSprite("Tip", t.transform, db.bossArt.tongueTip, Gfx.OrderPlayer + 5, Color.white);
            t.gameObject.SetActive(false);
            return t;
        }

        public void Lash(Vector2 origin, Vector2 direction, float reach)
        {
            from = origin;
            dir = direction;
            length = reach;
            age = 0f;
            transform.SetPositionAndRotation(from, Quaternion.Euler(0f, 0f, Gfx.Angle(dir)));
            gameObject.SetActive(true);
            Draw(0.1f);
        }

        void Update()
        {
            age += Time.deltaTime;
            if (age >= OutTime + HoldTime + BackTime) { Hide(); return; }
            float back = Mathf.Clamp01((age - OutTime - HoldTime) / BackTime);
            Draw(age < OutTime ? age / OutTime : 1f - back * back);
        }

        void Draw(float k)
        {
            float tipWidth = Thickness * 1.9f, l = Mathf.Max(0.2f, length * k - tipWidth * 0.5f), wave = 1f + 0.1f * Mathf.Sin(age * 60f) * Mathf.Clamp01(1f - age * 4f);
            float high = strip.sprite.bounds.size.y, unit = Thickness / high;
            strip.size = new Vector2(Mathf.Max(l / unit, high), high);
            strip.transform.localScale = new Vector3(unit, unit * wave, 1f);
            strip.transform.localPosition = new Vector3(l * 0.5f, 0f, 0f);
            float s = Gfx.ScaleForWidth(tip.sprite, tipWidth);
            tip.transform.localScale = new Vector3(s, s * wave, 1f);
            tip.transform.localPosition = new Vector3(l + tipWidth * 0.26f, 0f, 0f);
        }

        public void Hide() => gameObject.SetActive(false);
    }
}
