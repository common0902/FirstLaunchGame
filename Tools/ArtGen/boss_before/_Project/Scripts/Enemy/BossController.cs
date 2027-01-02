using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 보스 공격. EnemyData.attacks에 적힌 공격을 차례로 되풀이한다 (비어 있으면 돌진만).
    /// 모든 공격은 붉은 표시로 먼저 알리고 들어간다. 수치는 GameConfig의 '보스'.
    /// 이동 자체는 Enemy가 처리하고, 여기서는 MoveOverride만 바꾼다.
    /// </summary>
    public class BossController : MonoBehaviour
    {
        enum Phase { Chase, Telegraph, Dash, Erupt, Volley, Quake, Leap, Roots }

        const float HopTime = 0.3f, HopHeight = 0.5f;     // 땅울림 직전에 살짝 뛰었다가 내려찍는다
        const float FlightRatio = 0.72f;                  // 도약 예고 시간 가운데 실제로 떠 있는 비율
        const float RootRecover = 0.5f;

        Enemy enemy;
        GameManager gm;
        Phase phase;
        float timer;
        Vector2 dashDir;
        DashWarning warning;
        LaneWarning lanes;
        int nextAttack, step;
        bool resting;                                     // 도약과 도약 사이에 숨을 고르는 중
        Vector2 leapFrom, leapTo;
        readonly List<Vector2> targets = new List<Vector2>(8);

        public void Init(Enemy owner, GameManager manager)
        {
            enemy = owner;
            gm = manager;
            phase = Phase.Chase;
            timer = gm.ConfigAsset.bossDashCooldown;
            nextAttack = 0;
            if (warning == null) warning = DashWarning.Create(gm.Database);
            warning.gameObject.SetActive(false);
            if (lanes != null) lanes.Hide();
            enabled = true;
        }

        void Update()
        {
            if (enemy == null || enemy.IsDead || gm.State != GameState.Playing) return;
            GameConfig cfg = gm.ConfigAsset;
            timer -= Time.deltaTime;

            switch (phase)
            {
                case Phase.Chase:
                    if (timer <= 0f) StartAttack(cfg);
                    break;

                case Phase.Telegraph:
                {
                    // 보스 위치에서 돌진이 끝나는 곳까지 띠를 깔고, 돌진하는 순간에 맞춰 가득 채운다
                    float length = cfg.bossDashSpeed * cfg.bossDashDuration + enemy.Radius;
                    warning.Show(enemy.Position, dashDir, length, enemy.Radius * 2f, 1f - timer / Mathf.Max(0.01f, cfg.bossTelegraphTime));
                    if (timer <= 0f)
                    {
                        phase = Phase.Dash;
                        timer = cfg.bossDashDuration;
                        enemy.MoveOverride = dashDir * cfg.bossDashSpeed;
                        enemy.ContactDamageMultiplier = cfg.bossDashDamageMultiplier;
                        warning.gameObject.SetActive(false);
                    }
                    break;
                }

                case Phase.Dash:
                case Phase.Erupt:
                    if (timer <= 0f) EndAttack(cfg);
                    break;

                case Phase.Volley: UpdateVolley(cfg); break;
                case Phase.Quake: UpdateQuake(cfg); break;
                case Phase.Leap: UpdateLeap(cfg); break;
                case Phase.Roots: UpdateRoots(cfg); break;
            }
        }

        // ------------------------------------------------------------------ 공통

        void StartAttack(GameConfig cfg)
        {
            BossAttack[] list = enemy.Data.attacks;
            BossAttack attack = list == null || list.Length == 0 ? BossAttack.Dash : list[nextAttack++ % list.Length];
            enemy.MoveOverride = Vector2.zero;
            step = 0;
            resting = false;
            dashDir = ToPlayer();
            switch (attack)
            {
                case BossAttack.Dash:
                    phase = Phase.Telegraph;
                    timer = cfg.bossTelegraphTime;
                    break;
                case BossAttack.Eruption:
                    phase = Phase.Erupt;
                    timer = cfg.eruptionCastTime;
                    Erupt(cfg);
                    break;
                case BossAttack.Volley:
                    phase = Phase.Volley;
                    timer = cfg.volleyWindup;
                    Sound.Play(Sfx.BossWarn);
                    break;
                case BossAttack.Quake:
                    phase = Phase.Quake;
                    timer = cfg.quakeDelay;
                    DangerMark.Show(enemy.Position, cfg.quakeRadius, 0f, cfg.quakeDelay, cfg.quakeDamage);
                    Sound.Play(Sfx.BossWarn);
                    break;
                case BossAttack.Leap:
                    phase = Phase.Leap;
                    Sound.Play(Sfx.BossWarn);
                    BeginLeap(cfg);
                    break;
                case BossAttack.Roots:
                    phase = Phase.Roots;
                    timer = 0.25f;
                    Sound.Play(Sfx.BossWarn);
                    break;
            }
        }

        void EndAttack(GameConfig cfg)
        {
            phase = Phase.Chase;
            timer = cfg.bossDashCooldown;
            enemy.MoveOverride = null;
            enemy.ContactDamageMultiplier = 1f;
            enemy.Lift(0f);
        }

        Vector2 ToPlayer()
        {
            Vector2 to = gm.Player.Position - enemy.Position;
            return to.sqrMagnitude > 0.01f ? to.normalized : Vector2.up;
        }

        // ------------------------------------------------------------------ 부채꼴 쏟아 내기 (안개깃·달두꺼비·그믐나무)

        /// <summary>붉은 줄로 첫 발의 길을 보여 준 뒤 부채꼴로 쏜다. 다음 발은 그 사이사이로 나가므로 반 칸씩 비켜 서면 피할 수 있다</summary>
        void UpdateVolley(GameConfig cfg)
        {
            if (step == 0)
            {
                if (lanes == null) lanes = LaneWarning.Create(gm.Database);
                lanes.Show(enemy.Position, dashDir, cfg.volleySpread, cfg.volleyShots, 1f - timer / Mathf.Max(0.01f, cfg.volleyWindup));
            }
            if (timer > 0f) return;
            if (step >= cfg.volleyCount) { EndAttack(cfg); return; }
            if (step == 0) lanes.Hide();

            float gap = cfg.volleySpread / Mathf.Max(1, cfg.volleyShots - 1);
            int count = step % 2 == 0 ? cfg.volleyShots : cfg.volleyShots - 1;
            for (int i = 0; i < count; i++)
            {
                Vector2 dir = Gfx.Rotate(dashDir, (i - (count - 1) * 0.5f) * gap);
                EnemyShot.Fire(enemy.Data.shot, enemy.Position + dir * enemy.Radius * 0.7f, dir * cfg.volleySpeed, 0.95f, 0.26f, cfg.volleyDamage);
            }
            Sound.Play(Sfx.Grass);
            Juice.Shake(0.14f);
            step++;
            timer = cfg.volleyInterval;
        }

        // ------------------------------------------------------------------ 땅울림 (바위등·그믐나무)

        /// <summary>첫 번은 발밑 둥근 자리, 두 번째는 그 바깥 전체를 울린다. 먼저 물러섰다가 곧바로 다가서면 피할 수 있다</summary>
        void UpdateQuake(GameConfig cfg)
        {
            enemy.Lift(timer < HopTime ? Mathf.Sin(Mathf.Clamp01(1f - timer / HopTime) * Mathf.PI) * HopHeight : 0f);
            if (timer > 0f) return;
            enemy.Lift(0f);
            if (step >= 2) { EndAttack(cfg); return; }
            bool inner = step == 0;
            Stomp(enemy.Position, inner ? cfg.quakeRadius : cfg.quakeRadius * 2f, 0.6f);
            if (inner) DangerMark.Show(enemy.Position, cfg.quakeRadius * 2.5f, cfg.quakeRadius * 0.96f, cfg.quakeDelay, cfg.quakeDamage);
            step++;
            timer = inner ? cfg.quakeDelay : 0.35f;
        }

        static void Stomp(Vector2 at, float radius, float shake)
        {
            var dust = new Color(0.95f, 0.9f, 0.78f);
            Fx.Shockwave(at, radius, Gfx.WithAlpha(dust, 0.9f), 0.45f);
            for (int i = 0; i < 12; i++)
                Vfx.SmokePuff(at + Gfx.Dir(i * 30f) * radius * 0.82f, Gfx.SmokeColor(0.4f), 1, 0.3f, 0.9f, 0.6f);
            Vfx.Burst(at, new Color(0.33f, 0.36f, 0.36f), 16, 4f, 9f, 0.1f, 0.2f, 0.3f, 0.6f);
            Juice.Shake(shake);
            Sound.Play(Sfx.Fire);
        }

        // ------------------------------------------------------------------ 도약 (달두꺼비)

        void BeginLeap(GameConfig cfg)
        {
            leapFrom = enemy.Position;
            leapTo = gm.Player.Position;
            if (BossArena.Active != null) leapTo = BossArena.Active.Clamp(leapTo, enemy.Radius);
            resting = false;
            timer = cfg.leapDelay;
            DangerMark.Show(leapTo, cfg.leapRadius, 0f, cfg.leapDelay, cfg.leapDamage);
        }

        /// <summary>플레이어가 서 있던 자리를 찍고 뛰어올라 덮친다. 떠 있는 동안에는 부딪혀도 다치지 않는다</summary>
        void UpdateLeap(GameConfig cfg)
        {
            if (resting)
            {
                if (timer > 0f) return;
                if (++step >= cfg.leapCount) EndAttack(cfg);
                else BeginLeap(cfg);
                return;
            }
            float flight = cfg.leapDelay * FlightRatio;
            if (timer > 0f)
            {
                if (timer > flight) return;
                enemy.ContactDamageMultiplier = 0f;
                // 남은 시간에 맞춰 속도를 정하므로 밀리거나 늦어져도 표시한 자리에 내린다
                enemy.MoveOverride = (leapTo - enemy.Position) / Mathf.Max(0.05f, timer);
                enemy.Lift(Mathf.Sin(Mathf.Clamp01(1f - timer / flight) * Mathf.PI) * cfg.leapHeight);
                return;
            }
            enemy.MoveOverride = Vector2.zero;
            enemy.ContactDamageMultiplier = 1f;
            enemy.Lift(0f);
            Stomp(leapTo, cfg.leapRadius, 0.5f);
            resting = true;
            timer = cfg.leapPause;
        }

        // ------------------------------------------------------------------ 뿌리 (그믐나무)

        /// <summary>플레이어가 지나는 자리마다 뿌리가 차례로 솟는다. 멈추지 않고 돌아 나가야 한다</summary>
        void UpdateRoots(GameConfig cfg)
        {
            if (timer > 0f) return;
            if (step >= cfg.rootCount) { EndAttack(cfg); return; }
            Vector2 at = gm.Player.Position;
            if (BossArena.Active != null) at = BossArena.Active.Clamp(at, cfg.rootRadius * 0.5f);
            RootSpike.Launch(at);
            step++;
            timer = step >= cfg.rootCount ? RootRecover : cfg.rootInterval;
        }

        // ------------------------------------------------------------------ 용암 분출 (화산뿔)

        /// <summary>등에서 용암이 솟고, 첫 덩이는 플레이어 자리로, 나머지는 둘레로 차례차례 떨어진다</summary>
        void Erupt(GameConfig cfg)
        {
            Color fire = gm.Database.fireColor;
            Vector2 crater = enemy.Position + Vector2.up * enemy.LookWidth * 0.34f;
            Fx.Burst(crater, 1.5f, fire, Element.Fire);
            Vfx.SparksCone(crater, Vector2.up, 46f, Color.Lerp(fire, Color.yellow, 0.4f), 18, 8f, 17f);
            Vfx.SmokePuff(crater, Gfx.SmokeColor(0.4f), 5, 0.8f, 1.1f, 0.9f);
            Juice.Shake(0.5f);
            Sound.Play(Sfx.BossWarn);

            targets.Clear();
            float gap = cfg.eruptionRadius * 1.7f;
            for (int i = 0; i < cfg.eruptionCount; i++)
            {
                Vector2 at = gm.Player.Position;
                // 덩이끼리 겹치지 않게 떨어뜨려서 사이에 피할 자리를 남긴다
                for (int tries = 0; i > 0 && tries < 14; tries++)
                {
                    at = gm.Player.Position + Gfx.Dir(Random.Range(0f, 360f)) * Random.Range(gap, gap * 2.3f);
                    if (BossArena.Active != null) at = BossArena.Active.Clamp(at, cfg.eruptionRadius * 0.6f);
                    bool free = true;
                    for (int k = 0; k < targets.Count && free; k++) free = (targets[k] - at).sqrMagnitude >= gap * gap;
                    if (free) break;
                }
                targets.Add(at);
                LavaBomb.Launch(at, 0.35f + i * cfg.eruptionInterval);
            }
        }

        void OnDisable()
        {
            if (warning != null) warning.gameObject.SetActive(false);
            if (lanes != null) lanes.Hide();
        }

        void OnDestroy()
        {
            if (warning != null) Destroy(warning.gameObject);
            if (lanes != null) Destroy(lanes.gameObject);
        }
    }

    /// <summary>
    /// 돌진 예고 띠. 옅은 띠가 돌진 범위를 보여 주고, 진한 띠가 돌진 방향으로 차오르며 남은 시간을 알린다.
    /// </summary>
    public class DashWarning : MonoBehaviour
    {
        const int ArrowCount = 5;
        const float ArrowSize = 1.1f;

        SpriteRenderer area, fill, edge;
        readonly SpriteRenderer[] arrows = new SpriteRenderer[ArrowCount];

        public static DashWarning Create(GameDatabase db)
        {
            var warning = new GameObject("DashWarning").AddComponent<DashWarning>();
            warning.area = warning.Strip("Area", db.roundedRect, 4, new Color(0.9f, 0.25f, 0.14f, 0.24f));
            warning.fill = warning.Strip("Fill", db.roundedRect, 5, new Color(0.9f, 0.25f, 0.14f, 0.38f));
            warning.edge = warning.Strip("Edge", db.roundedOutline, 6, new Color(0.79f, 0.3f, 0.2f, 0.95f));
            for (int i = 0; i < ArrowCount; i++)
            {
                SpriteRenderer arrow = Gfx.NewSprite("Arrow", warning.transform, db.ui.chevron, Gfx.OrderZone + 7, Color.clear);
                arrow.transform.localScale = Vector3.one * Gfx.ScaleForWidth(arrow.sprite, ArrowSize);
                warning.arrows[i] = arrow;
            }
            return warning;
        }

        SpriteRenderer Strip(string layer, Sprite sprite, int order, Color color)
        {
            SpriteRenderer sr = Gfx.NewSprite(layer, transform, sprite, Gfx.OrderZone + order, color);
            sr.drawMode = SpriteDrawMode.Sliced; // 길이가 달라져도 모서리 둥글기는 그대로
            return sr;
        }

        /// <param name="progress">0 = 예고 시작, 1 = 돌진하는 순간</param>
        public void Show(Vector2 origin, Vector2 direction, float length, float width, float progress)
        {
            gameObject.SetActive(true);
            transform.SetPositionAndRotation(origin, Quaternion.Euler(0f, 0f, Gfx.Angle(direction)));
            Resize(area, length, width);
            Resize(edge, length, width);
            Resize(fill, Mathf.Lerp(Mathf.Min(1f, length), length, Mathf.Clamp01(progress)), width);
            for (int i = 0; i < ArrowCount; i++)
            {
                // 화살표가 돌진 방향으로 흐르고, 양 끝에서는 흐려진다
                float t = Mathf.Repeat(i / (float)ArrowCount + Time.time * 0.5f, 1f);
                arrows[i].transform.localPosition = new Vector3(Mathf.Lerp(0.5f, length - 0.5f, t), 0f, 0f);
                arrows[i].color = new Color(1f, 0.97f, 0.88f, Mathf.Clamp01(Mathf.Sin(t * Mathf.PI) * 1.4f) * 0.8f);
            }
        }

        static void Resize(SpriteRenderer sr, float length, float width)
        {
            sr.size = new Vector2(length, width);
            sr.transform.localPosition = new Vector3(length * 0.5f, 0f, 0f);
        }
    }

    /// <summary>
    /// 보스전 원형 아레나. 플레이어와 적 모두 경계 밖으로 나갈 수 없다.
    /// </summary>
    public class BossArena : MonoBehaviour
    {
        public static BossArena Active { get; private set; }

        public Vector2 Center { get; private set; }
        public float Radius { get; private set; }

        LineRenderer ring;
        SpriteRenderer glow;

        public static void ResetStatics() => Active = null;

        public static BossArena Create(Vector2 center, float radius, GameDatabase db)
        {
            var go = new GameObject("BossArena");
            var arena = go.AddComponent<BossArena>();
            arena.Center = center;
            arena.Radius = radius;
            go.transform.position = center;

            // 테두리 원
            arena.ring = go.AddComponent<LineRenderer>();
            const int Segments = 96;
            arena.ring.useWorldSpace = false;
            arena.ring.loop = true;
            arena.ring.positionCount = Segments;
            for (int i = 0; i < Segments; i++)
                arena.ring.SetPosition(i, Gfx.Dir(i * 360f / Segments) * radius);
            arena.ring.widthMultiplier = 0.09f;
            if (db.spriteMaterial != null) arena.ring.sharedMaterial = db.spriteMaterial;
            arena.ring.sortingOrder = Gfx.OrderZone + 6;
            arena.ring.startColor = arena.ring.endColor = new Color(0.79f, 0.32f, 0.22f, 0.95f);

            // 바닥을 살짝 물들여 영역을 더 분명하게 한다
            arena.glow = Gfx.NewSprite("ArenaFloor", go.transform, db.circle, Gfx.OrderGround + 2, new Color(1f, 0.72f, 0.45f, 0.2f));
            Gfx.SetDiameter(arena.glow.transform, db.circle, radius * 2f);
            // 붓으로 그린 고리와 안쪽 빛 번짐 (고리 그림의 선은 반지름의 0.92 지점에 있다)
            SpriteRenderer brush = Gfx.NewSprite("ArenaRing", go.transform, db.ring, Gfx.OrderZone + 5, new Color(0.83f, 0.36f, 0.25f, 0.9f));
            Gfx.SetDiameter(brush.transform, db.ring, radius * 2f / 0.92f);

            Active = arena;
            return arena;
        }

        void Update()
        {
            float pulse = 0.75f + 0.25f * Mathf.Sin(Time.time * 4f);
            ring.startColor = ring.endColor = new Color(0.79f, 0.32f, 0.22f, pulse);
        }

        /// <summary>반지름 bodyRadius인 물체가 아레나 안에 머물도록 위치를 보정한다</summary>
        public Vector2 Clamp(Vector2 pos, float bodyRadius)
        {
            float limit = Mathf.Max(0.1f, Radius - bodyRadius);
            Vector2 rel = pos - Center;
            if (rel.sqrMagnitude <= limit * limit) return pos;
            return Center + rel.normalized * limit;
        }

        public Vector2 RandomEdgePoint(float bodyRadius)
        {
            return Center + Gfx.Dir(Random.Range(0f, 360f)) * Mathf.Max(0.1f, Radius - bodyRadius - 0.1f);
        }

        void OnDestroy()
        {
            if (Active == this) Active = null;
        }
    }
}
