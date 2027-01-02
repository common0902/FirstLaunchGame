using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 정해진 시간마다 정예를 하나씩 내보내고, 정예가 떨어뜨린 보물상자를 관리한다.
    /// 화면 밖에 있는 정예와 상자는 가장자리 화살표로 알려 준다.
    /// </summary>
    public class EliteDirector : MonoBehaviour
    {
        const float LateLimit = 5f;      // 이보다 늦은 등장은 건너뛴다 (테스트 키로 시간을 건너뛰었을 때 한꺼번에 나오지 않게)

        static readonly Color EliteArrow = new Color(0.86f, 0.42f, 0.24f), ChestArrow = new Color(0.95f, 0.68f, 0.2f), BossArrow = new Color(0.86f, 0.3f, 0.2f);

        GameManager gm;
        int next;
        EdgeArrow eliteArrow, chestArrow, bossArrow;

        public void Init(GameManager manager)
        {
            gm = manager;
            eliteArrow = new EdgeArrow(gm, transform, "EliteArrow");
            chestArrow = new EdgeArrow(gm, transform, "ChestArrow");
            bossArrow = new EdgeArrow(gm, transform, "BossArrow");
        }

        void Update()
        {
            if (gm == null || gm.State != GameState.Playing) return;
            if (!gm.BossPhase) UpdateSchedule();
            if (TreasureChest.TickAll(gm.Player)) gm.OpenChest();
        }

        void UpdateSchedule()
        {
            List<EliteEntry> list = gm.Database.elites;
            while (next < list.Count && gm.Elapsed >= list[next].time)
            {
                EliteEntry entry = list[next++];
                if (entry.enemy == null || gm.Elapsed - entry.time > LateLimit) continue;
                gm.Spawner.SpawnElite(entry);
                gm.Hud.ShowBanner("정예 등장!", 1.6f);
                Sound.Play(Sfx.BossWarn);
                Juice.Shake(0.3f);
            }
        }

        /// <summary>보스가 나올 때: 남은 정예는 물러가고, 못 주운 상자는 아레나 안으로 옮긴다</summary>
        public void OnBossPhase(BossArena arena)
        {
            List<Enemy> list = Enemy.Active;
            for (int i = list.Count - 1; i >= 0; i--)
                if (list[i].IsElite) list[i].Kill(false);
            TreasureChest.MoveInside(arena);
        }

        void LateUpdate()
        {
            if (gm == null) return;
            bool playing = gm.State == GameState.Playing;
            Vector2 target = Vector2.zero;
            eliteArrow.Point(playing && NearestElite(gm.Player.Position, out target), target, EliteArrow);
            chestArrow.Point(playing && TreasureChest.TryNearest(gm.Player.Position, out target), target, ChestArrow);
            // 싸움터가 화면보다 넓어서 보스가 화면 밖에 있을 때가 있다
            Enemy boss = gm.BossPhase ? gm.Spawner.Boss : null;
            bool away = playing && boss != null && !boss.IsDead && !boss.Hidden;
            bossArrow.Point(away, away ? boss.Position : target, BossArrow, 1.4f);
        }

        static bool NearestElite(Vector2 from, out Vector2 pos)
        {
            pos = Vector2.zero;
            float best = float.MaxValue;
            List<Enemy> list = Enemy.Active;
            for (int i = 0; i < list.Count; i++)
            {
                if (!list[i].IsElite) continue;
                float d = (list[i].Position - from).sqrMagnitude;
                if (d < best) { best = d; pos = list[i].Position; }
            }
            return best < float.MaxValue;
        }
    }

    /// <summary>화면 밖의 목표를 화면 가장자리에서 가리키는 화살표</summary>
    public class EdgeArrow
    {
        readonly GameManager gm;
        readonly SpriteRenderer sr;

        public EdgeArrow(GameManager manager, Transform parent, string name)
        {
            gm = manager;
            GameDatabase db = gm.Database;
            sr = Gfx.NewSprite(name, parent, db.pickupArrow != null ? db.pickupArrow : db.circle, Gfx.OrderPopup - 1, Color.white);
            sr.gameObject.SetActive(false);
        }

        /// <param name="hasTarget">false면 숨긴다. 목표가 화면 안에 있어도 숨는다</param>
        /// <param name="body">목표의 크기. 이만큼 화면 밖으로 나가야 보인다</param>
        public void Point(bool hasTarget, Vector2 target, Color color, float body = -0.3f)
        {
            bool show = false;
            if (hasTarget)
            {
                Vector2 cam = gm.Cam.transform.position;
                Vector2 half = Gfx.ViewHalfExtents;
                Vector2 rel = target - cam;
                bool onScreen = Mathf.Abs(rel.x) < half.x + body && Mathf.Abs(rel.y) < half.y + body;
                if (!onScreen && rel.sqrMagnitude > 0.01f)
                {
                    show = true;
                    // 화면 가장자리 안쪽에 붙인다 (상단 HUD를 피해 위쪽 여백을 더 둔다)
                    Vector2 inner = new Vector2(half.x - 0.6f, half.y - 1.6f);
                    Vector2 d = rel.normalized;
                    float tx = Mathf.Abs(d.x) > 0.001f ? inner.x / Mathf.Abs(d.x) : float.MaxValue;
                    float ty = Mathf.Abs(d.y) > 0.001f ? inner.y / Mathf.Abs(d.y) : float.MaxValue;
                    float bob = Mathf.Sin(Time.time * 6f) * 0.12f;
                    Transform t = sr.transform;
                    t.position = cam + d * (Mathf.Min(tx, ty) + bob);
                    t.rotation = Quaternion.Euler(0f, 0f, Gfx.Angle(d));
                    Gfx.SetDiameter(t, sr.sprite, 0.75f);
                    sr.color = color;
                }
            }
            if (sr.gameObject.activeSelf != show) sr.gameObject.SetActive(show);
        }
    }

    /// <summary>정예가 떨어뜨리는 보물상자. 다가가면 열리고, 가진 스킬이 바로 강해진다.</summary>
    public class TreasureChest : Pooled
    {
        const float Width = 1.7f, Reach = 0.8f;

        static readonly List<TreasureChest> active = new List<TreasureChest>(4);

        Transform tr, visual;
        SpriteRenderer sr, glow, shade;
        float time;

        public static void ResetStatics() => active.Clear();

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            glow = Gfx.NewGlow("Glow", tr, db.softCircle, Gfx.OrderOrb - 2, new Color(1f, 0.78f, 0.3f, 0.6f));
            shade = Gfx.NewSprite("Shadow", tr, db.shadow, Gfx.OrderShadow, Color.white);
            sr = Gfx.NewSprite("Chest", tr, db.chest, Gfx.OrderEnemy + 5, Color.white);
            visual = sr.transform;
        }

        public static void Drop(Vector2 pos)
        {
            TreasureChest chest = Pool<TreasureChest>.Get();
            chest.tr.position = pos;
            chest.time = 0f;
            active.Add(chest);
            chest.Animate();
            Fx.Shockwave(pos, 2.4f, new Color(1f, 0.82f, 0.35f, 0.9f), 0.5f);
            Vfx.Stars(pos, new Color(1f, 0.93f, 0.6f), 10, 1.6f, 0.6f);
        }

        /// <returns>플레이어가 상자를 주웠으면 true (한 프레임에 하나만)</returns>
        public static bool TickAll(PlayerController player)
        {
            Vector2 p = player.Position;
            for (int i = active.Count - 1; i >= 0; i--)
            {
                TreasureChest chest = active[i];
                chest.time += Time.deltaTime;
                chest.Animate();
                if (chest.time < 0.35f || ((Vector2)chest.tr.position - p).sqrMagnitude > Reach * Reach * 1.6f) continue;
                Vector2 pos = chest.tr.position;
                active.RemoveAt(i);
                chest.Release();
                Fx.Glow(pos, 5f, new Color(1f, 0.8f, 0.3f, 0.6f), 0.4f);
                Vfx.Stars(pos, new Color(1f, 0.93f, 0.6f), 12, 2f, 0.7f);
                return true;
            }
            return false;
        }

        void Animate()
        {
            // 툭 떨어져 한 번 튀고, 그 뒤로는 들썩들썩 빛난다
            float fall = Mathf.Clamp01(time / 0.35f);
            float hop = (1f - fall) * (1f - fall) * 1.6f + Mathf.Abs(Mathf.Sin(Mathf.Clamp01((time - 0.35f) / 0.25f) * Mathf.PI)) * 0.25f;
            float beat = Mathf.Max(0f, Mathf.Sin(time * 3.4f)), squash = 0.05f * beat;
            float k = Gfx.ScaleForWidth(sr.sprite, Width);
            visual.localPosition = new Vector3(0f, 0.25f + hop + beat * 0.06f, 0f);
            visual.localScale = new Vector3(k * (1f - squash), k * (1f + squash), 1f);
            // 캐릭터와 같은 그림자를 바닥에 깔아 땅에 놓인 물건으로 보이게 한다
            float r = Gfx.ScaleForWidth(shade.sprite, Width * (0.98f - 0.14f * Mathf.Clamp01(hop)));
            shade.transform.localScale = new Vector3(r, r, 1f);
            shade.transform.localPosition = new Vector3(0f, -0.27f, 0f);
            Gfx.SetDiameter(glow.transform, glow.sprite, Width * (2.3f + 0.3f * beat));
        }

        public static bool TryNearest(Vector2 from, out Vector2 pos)
        {
            pos = Vector2.zero;
            float best = float.MaxValue;
            for (int i = 0; i < active.Count; i++)
            {
                Vector2 p = active[i].tr.position;
                float d = (p - from).sqrMagnitude;
                if (d < best) { best = d; pos = p; }
            }
            return best < float.MaxValue;
        }

        public static void MoveInside(BossArena arena)
        {
            if (arena == null) return;
            for (int i = 0; i < active.Count; i++)
                active[i].tr.position = arena.Clamp(active[i].tr.position, 1f);
        }
    }

    /// <summary>정예의 표식: 발밑에서 도는 금빛 잎 고리와 머리 위의 작은 체력 막대. 정예가 될 때만 만들어진다.</summary>
    public class EliteMark : MonoBehaviour
    {
        const float BarHeight = 0.19f, Rim = 0.06f, Corner = 0.3f;

        Transform ringPivot, ring;
        SpriteRenderer glow, back, fill;
        float barWidth, barY;

        public static EliteMark Create(Transform parent)
        {
            GameDatabase db = GameManager.Db;
            var go = new GameObject("EliteMark");
            go.transform.SetParent(parent, false);
            var mark = go.AddComponent<EliteMark>();
            mark.glow = Gfx.NewGlow("Glow", go.transform, db.softCircle, Gfx.OrderShadow - 2, new Color(1f, 0.76f, 0.28f, 0.5f));
            // 고리는 바닥에 누운 것처럼 눌러 보이게 하고, 그 안에서 돌린다
            mark.ringPivot = new GameObject("Pivot").transform;
            mark.ringPivot.SetParent(go.transform, false);
            mark.ring = Gfx.NewSprite("Ring", mark.ringPivot, db.eliteRing, Gfx.OrderShadow - 1, Color.white).transform;
            // 화면 위쪽 막대와 같은 둥근 모양 (9-slice라 크기를 줄여 모서리를 작게 만든다)
            mark.back = Bar("BarBack", go.transform, Gfx.OrderPopup - 3, new Color(0.14f, 0.19f, 0.21f, 1f));
            mark.fill = Bar("BarFill", go.transform, Gfx.OrderPopup - 2, new Color(1f, 0.72f, 0.24f, 1f));
            return mark;
        }

        static SpriteRenderer Bar(string name, Transform parent, int order, Color color)
        {
            SpriteRenderer bar = Gfx.NewSprite(name, parent, GameManager.Db.roundedRect, order, color);
            bar.drawMode = SpriteDrawMode.Sliced;
            bar.transform.localScale = new Vector3(Corner, Corner, 1f);
            return bar;
        }

        public void Show(float width, float height)
        {
            gameObject.SetActive(true);
            ringPivot.localPosition = new Vector3(0f, -height * 0.36f, 0f);
            ringPivot.localScale = new Vector3(1f, 0.42f, 1f);
            Gfx.SetDiameter(ring, GameManager.Db.eliteRing, width * 1.05f);
            glow.transform.localPosition = ringPivot.localPosition;
            Gfx.SetDiameter(glow.transform, glow.sprite, width * 1.6f);
            barWidth = Mathf.Clamp(width * 0.55f, 1.2f, 1.9f);
            barY = height * 0.5f;
            back.transform.localPosition = new Vector3(0f, barY, 0f);
            back.size = new Vector2(barWidth + Rim * 2f, BarHeight + Rim * 2f) / Corner;
            Tick(1f);
        }

        public void Tick(float hpRatio)
        {
            ring.localRotation = Quaternion.Euler(0f, 0f, Time.time * 40f);
            float w = Mathf.Max(BarHeight, barWidth * Mathf.Clamp01(hpRatio));
            fill.transform.localPosition = new Vector3((w - barWidth) * 0.5f, barY, 0f);
            fill.size = new Vector2(w, BarHeight) / Corner;
        }

        public void Hide() => gameObject.SetActive(false);
    }
}
