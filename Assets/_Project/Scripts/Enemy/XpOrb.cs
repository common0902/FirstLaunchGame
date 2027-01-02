using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 경험치 오브와 자석. 개별 Update 없이 XpOrb.TickAll에서 한꺼번에 갱신한다.
    /// 오브의 등급(소·중·대)은 떨어뜨린 몬스터의 강함과 지난 시간이 정한다. 작은 오브는 바닥에도 흩어져 있다.
    /// 처치 즉시 경험치는 Enemy.Kill에서 따로 지급한다.
    /// </summary>
    public class XpOrb : Pooled
    {
        const float LookScale = 1.4f;      // 보이는 크기만 키운 값 (줍는 거리와 무관)

        public const int TierSmall = 0, TierMid = 1, TierLarge = 2;
        const int FieldCluster = -1;        // 바닥에 흩어진 작은 오브의 묶음 번호

        /// <summary>지금 바닥에 흩어져 있는 작은 오브 수 (처치로 떨어진 것은 세지 않는다)</summary>
        public static int FieldCount { get; private set; }

        static readonly List<XpOrb> active = new List<XpOrb>(256);

        /// <summary>판 통계 (테스트 리포트용)</summary>
        public static float XpFromKills, XpFromOrbs;
        public static int MagnetsPicked;

        Transform tr, visual;
        SpriteRenderer sr, glow;
        int value, tier;
        bool attracted, isMagnet;
        float speed, phase;

        /// <summary>바닥 오브 묶음 번호 (0 = 처치 드롭)</summary>
        public int Cluster { get; private set; }

        public static void ResetStatics()
        {
            active.Clear();
            FieldCount = 0;
            XpFromKills = 0f;
            XpFromOrbs = 0f;
            MagnetsPicked = 0;
        }

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            glow = Gfx.NewGlow("Glow", tr, db.softCircle, Gfx.OrderOrb - 1, Color.white);
            sr = Gfx.NewSprite("Visual", tr, db.xpOrb, Gfx.OrderOrb, Color.white);
            visual = sr.transform;
        }

        // ------------------------------------------------------------------ 생성

        /// <summary>적 처치 시: 확률로 오브 하나를 떨어뜨린다</summary>
        public static void DropFromKill(Vector2 pos, EnemyData data)
        {
            GameConfig cfg = GameManager.Config;
            if (data == null || data.isBoss || Random.value >= data.orbDropChance) return;
            Drop(pos, TierValue(cfg, Dew(RollTier(cfg, data.orbTier, GameManager.I.Elapsed))), 0);
        }

        /// <summary>초반에는 모두 작은 오브. 시간이 지나면 튼튼한 몬스터가 중간, 가장 강한 몬스터가 큰 오브를 준다</summary>
        static int RollTier(GameConfig cfg, int strength, float time)
        {
            if (strength >= TierLarge && time >= cfg.orbLargeTime && Random.value < cfg.orbLargeChance) return TierLarge;
            if (strength >= TierMid && time >= cfg.orbMidTime && Random.value < cfg.orbMidChance) return TierMid;
            return TierSmall;
        }

        /// <summary>이슬 병이 있으면 가끔 한 단계 커진다</summary>
        static int Dew(int tier) => tier < TierLarge && GameManager.I.Relics.RollDew() ? tier + 1 : tier;

        /// <summary>정예 처치: 그 시각에 나올 수 있는 좋은 오브를 둥글게 흩뿌린다 (큰 오브는 하나)</summary>
        public static void DropFromElite(Vector2 pos)
        {
            GameConfig cfg = GameManager.Config;
            float time = GameManager.I.Elapsed;
            for (int i = 0; i < cfg.eliteOrbCount; i++)
            {
                int tier = i == 0 && time >= cfg.orbLargeTime ? TierLarge : time >= cfg.orbMidTime ? TierMid : TierSmall;
                Drop(pos + Gfx.Dir(i * 360f / cfg.eliteOrbCount) * 1.1f, TierValue(cfg, Dew(tier)), 0);
            }
        }

        /// <summary>바닥에 작은 오브 하나를 놓는다</summary>
        public static void DropField(Vector2 pos)
        {
            if (active.Count >= GameManager.Config.maxXpOrbs) return;
            Drop(pos, TierValue(GameManager.Config, Dew(TierSmall)), FieldCluster);
        }

        /// <summary>멀리 지나쳐 온 바닥 오브를 치운다</summary>
        public static void TrimField(Vector2 center, float distance)
        {
            for (int i = active.Count - 1; i >= 0; i--)
            {
                XpOrb o = active[i];
                if (o.Cluster != FieldCluster || o.attracted || ((Vector2)o.tr.position - center).sqrMagnitude < distance * distance) continue;
                active[i] = active[active.Count - 1];
                active.RemoveAt(active.Count - 1);
                o.Remove();
            }
        }

        void Remove()
        {
            if (Cluster == FieldCluster) FieldCount--;
            Release();
        }

        public static int TierValue(GameConfig cfg, int tier)
        {
            int[] values = cfg.orbTierValues;
            if (values == null || values.Length == 0) return 1;
            return values[Mathf.Clamp(tier, 0, values.Length - 1)];
        }

        /// <summary>경험치 오브를 만든다. 개수 상한이면 가장 가까운 오브에 경험치를 합친다.</summary>
        public static void Drop(Vector2 pos, int value, int cluster)
        {
            if (value <= 0) return;
            GameConfig cfg = GameManager.Config;
            if (active.Count >= cfg.maxXpOrbs)
            {
                XpOrb nearest = Nearest(pos, false);
                if (nearest != null)
                {
                    nearest.value += value;
                    nearest.ApplyLook(cfg);
                    return;
                }
            }
            XpOrb orb = Spawn(pos, cluster);
            orb.value = value;
            orb.isMagnet = false;
            orb.ApplyLook(cfg);
        }

        /// <summary>자석: 주우면 화면의 오브를 전부 끌어온다</summary>
        public static void DropMagnet(Vector2 pos, int cluster)
        {
            XpOrb orb = Spawn(pos, cluster);
            orb.value = 0;
            orb.isMagnet = true;
            orb.ApplyLook(GameManager.Config);
        }

        static XpOrb Spawn(Vector2 pos, int cluster)
        {
            XpOrb orb = Pool<XpOrb>.Get();
            orb.tr.position = pos + Random.insideUnitCircle * 0.2f;
            orb.attracted = false;
            orb.speed = 0f;
            orb.phase = Random.value * 10f;
            orb.Cluster = cluster;
            if (cluster == FieldCluster) FieldCount++;
            active.Add(orb);
            return orb;
        }

        static XpOrb Nearest(Vector2 pos, bool includeMagnet)
        {
            XpOrb best = null;
            float bestSqr = float.MaxValue;
            for (int i = 0; i < active.Count; i++)
            {
                XpOrb o = active[i];
                if (o.isMagnet && !includeMagnet) continue;
                float d = ((Vector2)o.tr.position - pos).sqrMagnitude;
                if (d < bestSqr) { bestSqr = d; best = o; }
            }
            return best;
        }

        /// <summary>경험치량에 맞춰 등급·모양을 정한다 (합쳐져서 커진 오브도 다시 계산)</summary>
        void ApplyLook(GameConfig cfg)
        {
            GameDatabase db = GameManager.Db;
            Sprite sprite;
            float size;
            Color glowColor;
            if (isMagnet)
            {
                tier = TierLarge;
                sprite = db.magnet != null ? db.magnet : db.xpOrb;
                size = 0.85f;
                glowColor = new Color(1f, 0.82f, 0.3f, 0.55f);
            }
            else
            {
                tier = value >= TierValue(cfg, TierLarge) ? TierLarge : value >= TierValue(cfg, TierMid) ? TierMid : TierSmall;
                sprite = tier == TierLarge && db.xpOrbLarge != null ? db.xpOrbLarge
                       : tier == TierMid && db.xpOrbMid != null ? db.xpOrbMid : db.xpOrb;
                float[] sizes = cfg.orbTierSizes;
                size = sizes != null && sizes.Length > tier ? sizes[tier] : 0.38f;
                glowColor = tier == TierLarge ? new Color(0.6f, 0.4f, 0.85f, 0.4f)
                          : tier == TierMid ? new Color(0.3f, 0.55f, 0.9f, 0.3f) : new Color(0f, 0f, 0f, 0f);
            }
            sr.sprite = sprite;
            size *= LookScale;
            Gfx.SetDiameter(visual, sprite, size);
            glow.color = glowColor;
            glow.enabled = tier > TierSmall || isMagnet;
            if (glow.enabled) Gfx.SetDiameter(glow.transform, glow.sprite, size * 2.6f);
        }

        // ------------------------------------------------------------------ 갱신

        public static void TickAll(float dt, PlayerController player, GameConfig cfg)
        {
            Vector2 p = player.Position;
            float pick = cfg.pickupRadius * player.Skills.PickupMul, pickSqr = pick * pick;
            float time = Time.time;
            for (int i = active.Count - 1; i >= 0; i--)
            {
                if (i >= active.Count) continue;   // 자석이 목록을 건드린 경우
                XpOrb orb = active[i];
                Vector2 pos = orb.tr.position;
                Vector2 to = p - pos;
                float sqr = to.sqrMagnitude;
                if (!orb.attracted && sqr <= pickSqr) orb.attracted = true;

                // 중·대 오브와 자석은 둥실거리며 반짝인다
                if (orb.tier > TierSmall || orb.isMagnet)
                {
                    float t = time * 3f + orb.phase;
                    orb.visual.localPosition = new Vector3(0f, Mathf.Sin(t) * 0.07f, 0f);
                    float pulse = 0.75f + 0.25f * Mathf.Sin(t * 2.3f);
                    Color gc = orb.glow.color;
                    gc.a = (orb.tier == TierLarge || orb.isMagnet ? 0.55f : 0.35f) * pulse;
                    orb.glow.color = gc;
                }
                if (!orb.attracted) continue;

                orb.speed = Mathf.MoveTowards(orb.speed, cfg.orbMagnetSpeed, cfg.orbMagnetSpeed * 3f * dt);
                float step = orb.speed * dt;
                if (sqr <= 0.09f || step * step >= sqr)
                {
                    active[i] = active[active.Count - 1];
                    active.RemoveAt(active.Count - 1);
                    orb.Collect(player);
                    continue;
                }
                orb.tr.position = pos + to / Mathf.Sqrt(sqr) * step;
            }
        }

        void Collect(PlayerController player)
        {
            Vector2 pos = player.Position;
            bool magnet = isMagnet;
            int v = value;
            int t = tier;
            Remove();
            if (magnet)
            {
                MagnetsPicked++;
                Sound.Play(Sfx.Magnet);
                AttractAll();
                Fx.Shockwave(pos, 3f, new Color(1f, 0.85f, 0.35f, 0.8f), 0.5f);
                Fx.Glow(pos, 4f, new Color(1f, 0.8f, 0.3f, 0.5f), 0.35f);
                Juice.Shake(0.15f);
                return;
            }
            XpFromOrbs += v;
            if (t == TierLarge) Sound.Play(Sfx.XpBig);
            else Sound.PlayXp();
            player.Experience.AddXp(v);
            if (t == TierLarge)
            {
                Fx.Glow(pos, 2.6f, new Color(0.8f, 0.5f, 1f, 0.6f), 0.3f);
                Vfx.Burst(pos, new Color(0.85f, 0.6f, 1f), 10, 2f, 5f, 0.1f, 0.2f, 0.3f, 0.5f);
                Juice.Shake(0.08f);
            }
            else if (t == TierMid)
            {
                Fx.Glow(pos, 1.6f, new Color(0.4f, 0.65f, 1f, 0.5f), 0.22f);
            }
        }

        /// <summary>남은 오브를 전부 끌어당긴다 (보스 등장·자석). 다른 자석은 끌어오지 않는다.</summary>
        /// <returns>새로 끌려오기 시작한 오브의 수</returns>
        public static int AttractAll()
        {
            int count = 0;
            for (int i = 0; i < active.Count; i++)
            {
                if (active[i].isMagnet || active[i].attracted) continue;
                active[i].attracted = true;
                count++;
            }
            return count;
        }

        /// <summary>해당 묶음에서 아직 끌려오지 않은 오브의 중심. 없으면 false.</summary>
        public static bool ClusterCenter(int cluster, out Vector2 center, out bool hasMagnet)
        {
            center = Vector2.zero;
            hasMagnet = false;
            int n = 0;
            for (int i = 0; i < active.Count; i++)
            {
                XpOrb o = active[i];
                if (o.Cluster != cluster || o.attracted) continue;
                center += (Vector2)o.tr.position;
                hasMagnet |= o.isMagnet;
                n++;
            }
            if (n == 0) return false;
            center /= n;
            return true;
        }

        /// <summary>테스트 봇용: 가장 가까운 오브 위치</summary>
        public static bool TryNearest(Vector2 pos, float maxDist, out Vector2 orbPos)
        {
            XpOrb o = Nearest(pos, true);
            orbPos = o != null ? (Vector2)o.tr.position : Vector2.zero;
            return o != null && (orbPos - pos).sqrMagnitude <= maxDist * maxDist;
        }
    }

    /// <summary>
    /// 바닥 오브: 돌아다니며 줍는 작은 오브를 주변에 흩어 두고, 가끔 화면 바로 밖에 자석을 만든다.
    /// 자석이 화면 밖에 있는 동안은 가장자리에 방향 화살표를 띄운다.
    /// </summary>
    public class FloorOrbSpawner : MonoBehaviour
    {
        const float StartClear = 2.2f;      // 시작할 때 발밑은 비워 둔다
        const float KeepRange = 2.3f;       // 화면 반지름의 몇 배까지 남겨 두는지

        GameManager gm;
        float fieldTimer, magnetTimer;
        int magnet;             // 마지막으로 만든 자석의 묶음 번호
        bool scattered;
        EdgeArrow arrow;

        public void Init(GameManager manager)
        {
            gm = manager;
            magnetTimer = gm.ConfigAsset.magnetFirstTime;
            arrow = new EdgeArrow(gm, transform, "PickupArrow");
        }

        void Update()
        {
            if (gm == null || gm.State != GameState.Playing || gm.BossPhase) return;
            GameConfig cfg = gm.ConfigAsset;
            UpdateField(cfg);
            if (cfg.magnetInterval <= 0f) return;
            magnetTimer -= Time.deltaTime;
            if (magnetTimer > 0f) return;
            magnetTimer += cfg.magnetInterval;
            XpOrb.DropMagnet(OutsideView(Gfx.Dir(Random.Range(0f, 360f)), cfg), ++magnet);
        }

        void UpdateField(GameConfig cfg)
        {
            if (cfg.fieldOrbCount <= 0) return;
            Vector2 half = Gfx.ViewHalfExtents, center = gm.Player.Position;
            if (!scattered)
            {
                scattered = true;
                for (int i = 0; i < cfg.fieldOrbCount; i++)
                {
                    Vector2 p;
                    do p = new Vector2(Random.Range(-half.x, half.x), Random.Range(-half.y, half.y)) * 1.35f;
                    while (p.sqrMagnitude < StartClear * StartClear);
                    XpOrb.DropField(center + p);
                }
            }
            fieldTimer -= Time.deltaTime;
            if (fieldTimer > 0f) return;
            fieldTimer = Mathf.Lerp(cfg.fieldOrbInterval, cfg.fieldOrbLateInterval, Mathf.Clamp01(gm.Elapsed / Mathf.Max(1f, cfg.orbLargeTime)));
            XpOrb.TrimField(center, half.magnitude * KeepRange);
            // 가는 쪽에 조금 더 자주 놓아 움직이면 계속 줍게 한다
            if (XpOrb.FieldCount < cfg.fieldOrbCount)
                XpOrb.DropField(OutsideView((Gfx.Dir(Random.Range(0f, 360f)) + gm.Player.MoveDir * 0.9f).normalized, cfg));
        }

        /// <summary>그 방향으로 화면 사각형을 막 벗어난 곳</summary>
        Vector2 OutsideView(Vector2 dir, GameConfig cfg)
        {
            Vector2 half = Gfx.ViewHalfExtents;
            if (dir.sqrMagnitude < 0.01f) dir = Vector2.up;
            float tx = Mathf.Abs(dir.x) > 0.001f ? half.x / Mathf.Abs(dir.x) : float.MaxValue;
            float ty = Mathf.Abs(dir.y) > 0.001f ? half.y / Mathf.Abs(dir.y) : float.MaxValue;
            return gm.Player.Position + dir * (Mathf.Min(tx, ty) + cfg.floorOrbMargin);
        }

        void LateUpdate()
        {
            Vector2 target = Vector2.zero;
            bool has = magnet != 0 && gm.State == GameState.Playing && XpOrb.ClusterCenter(magnet, out target, out _);
            arrow.Point(has, target, new Color(0.93f, 0.6f, 0.2f));
        }
    }
}
