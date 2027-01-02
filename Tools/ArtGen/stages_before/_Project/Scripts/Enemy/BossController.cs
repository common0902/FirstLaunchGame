using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 보스 공격. 모든 보스: 돌진 예고 띠 표시 → 돌진.
    /// EnemyData.erupts가 켜진 보스는 돌진과 번갈아 멈춰 서서 용암 덩이를 쏘아 올린다.
    /// 이동 자체는 Enemy가 처리하고, 여기서는 MoveOverride만 바꾼다.
    /// </summary>
    public class BossController : MonoBehaviour
    {
        enum Phase { Chase, Telegraph, Dash, Erupt }

        Enemy enemy;
        GameManager gm;
        Phase phase;
        float timer;
        Vector2 dashDir;
        DashWarning warning;
        bool eruptNext;
        readonly System.Collections.Generic.List<Vector2> targets = new System.Collections.Generic.List<Vector2>(8);

        public void Init(Enemy owner, GameManager manager)
        {
            enemy = owner;
            gm = manager;
            phase = Phase.Chase;
            timer = gm.ConfigAsset.bossDashCooldown;
            eruptNext = false;
            if (warning == null) warning = DashWarning.Create(gm.Database);
            warning.gameObject.SetActive(false);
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
                    if (timer <= 0f && eruptNext)
                    {
                        eruptNext = false;
                        phase = Phase.Erupt;
                        timer = cfg.eruptionCastTime;
                        enemy.MoveOverride = Vector2.zero;
                        Erupt(cfg);
                    }
                    else if (timer <= 0f)
                    {
                        eruptNext = enemy.Data.erupts;
                        Vector2 to = gm.Player.Position - enemy.Position;
                        dashDir = to.sqrMagnitude > 0.01f ? to.normalized : Vector2.up;
                        phase = Phase.Telegraph;
                        timer = cfg.bossTelegraphTime;
                        enemy.MoveOverride = Vector2.zero;
                    }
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

                case Phase.Erupt:
                    if (timer <= 0f)
                    {
                        phase = Phase.Chase;
                        timer = cfg.bossDashCooldown;
                        enemy.MoveOverride = null;
                    }
                    break;

                case Phase.Dash:
                    if (timer <= 0f)
                    {
                        phase = Phase.Chase;
                        timer = cfg.bossDashCooldown;
                        enemy.MoveOverride = null;
                        enemy.ContactDamageMultiplier = 1f;
                    }
                    break;
            }
        }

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
        }

        void OnDestroy()
        {
            if (warning != null) Destroy(warning.gameObject);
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
