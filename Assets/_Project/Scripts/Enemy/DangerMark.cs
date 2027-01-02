using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 바닥의 붉은 위험 표시 하나. 원·고리(가운데가 안전)·부채꼴·곧은 길 모양으로 차오르고, 시간이 다 되는 순간 안에 있는 플레이어가 다친다.
    /// 붉은 표시는 언제나 곧 다칠 자리를 뜻한다 (보스의 공격, 부풀어 오른 봉숭이). 피해가 0이면 자리만 알려 준다 (몸으로 부딪히거나 스스로 터지는 공격).
    /// </summary>
    public class DangerMark : Pooled
    {
        enum Shape { Circle, Donut, Cone, Lane }

        const int Segments = 72;
        static readonly Color AreaColor = new Color(0.9f, 0.25f, 0.14f, 0.22f), FillColor = new Color(0.9f, 0.25f, 0.14f, 0.36f), EdgeColor = new Color(0.79f, 0.3f, 0.2f, 0.95f);

        public static readonly List<DangerMark> Active = new List<DangerMark>(16);
        public static void ResetStatics() => Active.Clear();

        public Vector2 Position { get; private set; }
        /// <summary>원·고리·부채꼴의 반지름. 길이면 길이</summary>
        public float Radius { get; private set; }
        /// <summary>0보다 크면 이 반지름 안쪽은 안전하다 (고리)</summary>
        public float Inner { get; private set; }
        /// <summary>꺼낼 때마다 새로 받는 번호. 맡긴 쪽이 아직 자기 표시인지 확인하는 데 쓴다</summary>
        public int Serial { get; private set; }
        static int serials;
        public float TimeLeft => Mathf.Max(0f, delay - timer);

        SpriteRenderer area, fill, edge;
        LineRenderer innerEdge, outerEdge;
        MeshRenderer band, coneFill;
        Mesh bandMesh, coneMesh;
        DashWarning lane;
        static Material bandMaterial;
        static readonly Vector3[] BandVerts = new Vector3[Segments * 2];
        static readonly Color[] BandColors = new Color[Segments * 2];
        GameManager gm;
        Shape shape;
        Vector2 dir;
        float timer, delay, damage, arc, width;

        protected override void OnCreated()
        {
            GameDatabase db = GameManager.Db;
            area = Gfx.NewSprite("Area", transform, db.circle, Gfx.OrderZone + 4, AreaColor);
            fill = Gfx.NewSprite("Fill", transform, db.circle, Gfx.OrderZone + 5, FillColor);
            edge = Gfx.NewSprite("Edge", transform, db.ring, Gfx.OrderZone + 6, EdgeColor);
            bandMesh = Plate("Band", 4, out band);
            innerEdge = Ring("InnerEdge", db, 6);
            outerEdge = Ring("OuterEdge", db, 6);
        }

        /// <summary>고리·부채꼴의 면. 굵은 선으로 그리면 이음매가 보여서 판으로 만든다</summary>
        Mesh Plate(string layer, int order, out MeshRenderer plate)
        {
            var go = new GameObject(layer);
            go.transform.SetParent(transform, false);
            var tris = new int[Segments * 6];
            for (int i = 0; i < Segments; i++)
            {
                int a = i * 2, b = (i + 1) % Segments * 2, t = i * 6;
                tris[t] = a; tris[t + 1] = a + 1; tris[t + 2] = b;
                tris[t + 3] = b; tris[t + 4] = a + 1; tris[t + 5] = b + 1;
            }
            var mesh = new Mesh { name = "Danger" + layer };
            mesh.MarkDynamic();
            mesh.vertices = new Vector3[Segments * 2];
            mesh.triangles = tris;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            plate = go.AddComponent<MeshRenderer>();
            if (bandMaterial == null) bandMaterial = Vfx.MeshMaterial(Texture2D.whiteTexture);
            plate.sharedMaterial = bandMaterial;
            plate.sortingOrder = Gfx.OrderZone + order;
            return mesh;
        }

        static void ShapeBand(Mesh mesh, float inner, float outer)
        {
            for (int i = 0; i < Segments; i++)
            {
                Vector2 d = Gfx.Dir(i * 360f / Segments);
                BandVerts[i * 2] = d * inner;
                BandVerts[i * 2 + 1] = d * outer;
            }
            mesh.vertices = BandVerts;
            mesh.RecalculateBounds();
        }

        /// <summary>부채꼴. 마지막 칸과 첫 칸을 잇는 면은 한 점에 모여 보이지 않는다</summary>
        void ShapeCone(Mesh mesh, float reach)
        {
            float mid = Gfx.Angle(dir);
            for (int i = 0; i < Segments; i++)
            {
                BandVerts[i * 2] = Vector3.zero;
                BandVerts[i * 2 + 1] = i == Segments - 1 ? Vector3.zero : (Vector3)(Gfx.Dir(mid + (i / (Segments - 2f) - 0.5f) * arc) * reach);
            }
            mesh.vertices = BandVerts;
            mesh.RecalculateBounds();
        }

        static void Tint(Mesh mesh, Color color)
        {
            color = color.linear;   // 메시의 정점 색은 스프라이트 색과 달리 저절로 바뀌지 않는다
            for (int i = 0; i < BandColors.Length; i++) BandColors[i] = color;
            mesh.colors = BandColors;
        }

        void OnDestroy()
        {
            if (bandMesh != null) Destroy(bandMesh);
            if (coneMesh != null) Destroy(coneMesh);
        }

        LineRenderer Ring(string layer, GameDatabase db, int order)
        {
            var go = new GameObject(layer);
            go.transform.SetParent(transform, false);
            var line = go.AddComponent<LineRenderer>();
            line.useWorldSpace = false;
            line.loop = true;
            line.positionCount = Segments;
            if (db.spriteMaterial != null) line.sharedMaterial = db.spriteMaterial;
            line.sortingOrder = Gfx.OrderZone + order;
            return line;
        }

        static void Style(LineRenderer line, float thickness, Color color)
        {
            line.widthMultiplier = thickness;
            line.startColor = line.endColor = color;
        }

        static void ShapeRing(LineRenderer line, float radius, float thickness, Color color)
        {
            for (int i = 0; i < Segments; i++) line.SetPosition(i, Gfx.Dir(i * 360f / Segments) * radius);
            Style(line, thickness, color);
        }

        static DangerMark Take(Shape shape, Vector2 at, float radius, float delay, float damage)
        {
            DangerMark m = Pool<DangerMark>.Get();
            m.gm = GameManager.I;
            m.shape = shape;
            m.Position = at;
            m.transform.position = at;
            m.Radius = radius;
            m.Inner = 0f;
            m.timer = 0f;
            m.delay = Mathf.Max(0.05f, delay);
            m.damage = damage;
            m.area.enabled = m.fill.enabled = m.edge.enabled = shape == Shape.Circle;
            m.band.enabled = shape == Shape.Donut || shape == Shape.Cone;
            m.innerEdge.enabled = shape == Shape.Donut;
            m.outerEdge.enabled = shape == Shape.Donut || shape == Shape.Cone;
            if (m.coneFill != null) m.coneFill.enabled = shape == Shape.Cone;
            if (m.lane != null) m.lane.gameObject.SetActive(shape == Shape.Lane);
            m.Serial = ++serials;
            Active.Add(m);
            return m;
        }

        /// <param name="inner">0이면 꽉 찬 원, 0보다 크면 가운데가 빈 고리</param>
        /// <param name="damage">스테이지 피해 배율을 곱하기 전 값</param>
        public static DangerMark Show(Vector2 at, float radius, float inner, float delay, float damage)
        {
            DangerMark m = Take(inner > 0f ? Shape.Donut : Shape.Circle, at, radius, delay, damage);
            m.Inner = inner;
            if (inner > 0f)
            {
                ShapeBand(m.bandMesh, inner, radius);
                ShapeRing(m.innerEdge, inner, 0.09f, EdgeColor);
                ShapeRing(m.outerEdge, radius, 0.09f, Gfx.WithAlpha(EdgeColor, 0.5f));
            }
            else
            {
                Gfx.SetDiameter(m.area.transform, m.area.sprite, radius * 2f);
                Gfx.SetDiameter(m.edge.transform, m.edge.sprite, radius * 2f / 0.92f);   // 고리 그림의 선은 반지름의 0.92 지점에 있다
            }
            m.Draw(0f);
            return m;
        }

        /// <summary>at에서 direction을 바라보는 부채꼴</summary>
        /// <param name="arc">벌어진 각도(도)</param>
        public static DangerMark Cone(Vector2 at, Vector2 direction, float radius, float arc, float delay, float damage)
        {
            DangerMark m = Take(Shape.Cone, at, radius, delay, damage);
            m.dir = direction;
            m.arc = arc;
            if (m.coneMesh == null) m.coneMesh = m.Plate("ConeFill", 5, out m.coneFill);
            m.ShapeCone(m.bandMesh, radius);
            Tint(m.bandMesh, AreaColor);
            Tint(m.coneMesh, FillColor);
            // 테두리: 가운데에서 나가 호를 돌아 돌아온다
            float mid = Gfx.Angle(direction);
            for (int i = 0; i < Segments; i++)
                m.outerEdge.SetPosition(i, i == 0 ? Vector3.zero : (Vector3)(Gfx.Dir(mid + ((i - 1) / (Segments - 2f) - 0.5f) * arc) * radius));
            Style(m.outerEdge, 0.09f, EdgeColor);
            m.Draw(0f);
            return m;
        }

        /// <summary>from에서 direction 쪽으로 곧게 뻗은 길</summary>
        public static DangerMark Lane(Vector2 from, Vector2 direction, float length, float width, float delay, float damage)
        {
            DangerMark m = Take(Shape.Lane, from, length, delay, damage);
            m.dir = direction;
            m.width = width;
            if (m.lane == null)
            {
                m.lane = DashWarning.Create(GameManager.Db);
                m.lane.transform.SetParent(m.transform, false);
            }
            m.Draw(0f);
            return m;
        }

        /// <summary>표시를 옮긴다 (밀려난 보스를 따라갈 때)</summary>
        public void MoveTo(Vector2 at)
        {
            Position = at;
            transform.position = at;
        }

        void Draw(float k)
        {
            switch (shape)
            {
                case Shape.Donut:
                    // 고리는 안쪽 경계에서 바깥으로 차오른다
                    float reach = Mathf.Lerp(Inner + 0.2f, Radius, k);
                    Tint(bandMesh, Color.Lerp(AreaColor, Gfx.WithAlpha(FillColor, 0.44f), k));
                    ShapeRing(outerEdge, reach, 0.09f, Gfx.WithAlpha(EdgeColor, 0.7f));
                    break;
                case Shape.Cone: ShapeCone(coneMesh, Radius * Mathf.Max(0.02f, k)); break;
                case Shape.Lane: lane.Show(Position, dir, Radius, width, k); break;
                default: Gfx.SetDiameter(fill.transform, fill.sprite, Radius * 2f * k); break;
            }
        }

        public bool Contains(Vector2 p, float margin = 0f)
        {
            Vector2 rel = p - Position;
            if (shape == Shape.Lane)
            {
                float along = Vector2.Dot(rel, dir);
                return along >= -margin && along <= Radius + margin && Mathf.Abs(rel.x * dir.y - rel.y * dir.x) <= width * 0.5f + margin;
            }
            float d = rel.magnitude;
            if (d > Radius + margin || (Inner > 0f && d < Inner - margin)) return false;
            if (shape != Shape.Cone || d <= margin) return true;
            // 옆 변까지의 거리만큼 각도를 넓혀 준다
            return Vector2.Angle(dir, rel) <= arc * 0.5f + Mathf.Asin(Mathf.Clamp01(margin / Mathf.Max(0.01f, d))) * Mathf.Rad2Deg;
        }

        /// <summary>안에 있는 점이 가장자리에서 얼마나 깊이 들어와 있는지 (밖이면 0)</summary>
        public float Depth(Vector2 p)
        {
            if (!Contains(p)) return 0f;
            Vector2 rel = p - Position;
            float d = rel.magnitude;
            if (shape == Shape.Lane) return width * 0.5f - Mathf.Abs(rel.x * dir.y - rel.y * dir.x);
            if (shape == Shape.Donut) return d - Inner;
            if (shape == Shape.Circle) return Radius - d;
            float side = (arc * 0.5f - Vector2.Angle(dir, rel)) * Mathf.Deg2Rad * d;
            return Mathf.Min(Radius - d, side);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f || gm == null || gm.State != GameState.Playing) return;
            timer += dt;
            Draw(Mathf.Clamp01(timer / delay));
            if (timer < delay) return;
            if (damage > 0f && Contains(gm.Player.Position)) gm.Player.Health.TakeDamage(damage * gm.StageDamageMul);
            Release();
        }

        /// <summary>다 차기 전에 거둔다 (부풀던 봉숭이가 먼저 쓰러졌다)</summary>
        public void Cancel() => Release();

        protected override void OnReleased() => Active.Remove(this);
    }

    /// <summary>
    /// 곧은 길 예고 띠 (돌진·급강하·구르기·혀). 옅은 띠가 범위를 보여 주고, 진한 띠가 나아가는 방향으로 차오르며 남은 시간을 알린다.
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
                warning.arrows[i] = Gfx.NewSprite("Arrow", warning.transform, db.ui.chevron, Gfx.OrderZone + 7, Color.clear);
            return warning;
        }

        SpriteRenderer Strip(string layer, Sprite sprite, int order, Color color)
        {
            SpriteRenderer sr = Gfx.NewSprite(layer, transform, sprite, Gfx.OrderZone + order, color);
            sr.drawMode = SpriteDrawMode.Sliced; // 길이가 달라져도 모서리 둥글기는 그대로
            return sr;
        }

        /// <param name="progress">0 = 예고 시작, 1 = 덮치는 순간</param>
        public void Show(Vector2 origin, Vector2 direction, float length, float width, float progress)
        {
            gameObject.SetActive(true);
            transform.SetPositionAndRotation(origin, Quaternion.Euler(0f, 0f, Gfx.Angle(direction)));
            Resize(area, length, width);
            Resize(edge, length, width);
            Resize(fill, Mathf.Lerp(Mathf.Min(1f, length), length, Mathf.Clamp01(progress)), width);
            float arrow = Mathf.Min(ArrowSize, width * 0.72f);
            for (int i = 0; i < ArrowCount; i++)
            {
                // 화살표가 나아가는 방향으로 흐르고, 양 끝에서는 흐려진다
                float t = Mathf.Repeat(i / (float)ArrowCount + Time.time * 0.5f, 1f);
                arrows[i].transform.localScale = Vector3.one * Gfx.ScaleForWidth(arrows[i].sprite, arrow);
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

    /// <summary>여러 갈래로 날아가는 공격의 예고: 첫 발이 지나갈 길을 붉은 줄로 보여 준다</summary>
    public class LaneWarning : MonoBehaviour
    {
        const int Max = 16;
        const float Length = 8.5f, Width = 0.55f;
        readonly SpriteRenderer[] strips = new SpriteRenderer[Max];

        public static LaneWarning Create(GameDatabase db)
        {
            var w = new GameObject("LaneWarning").AddComponent<LaneWarning>();
            for (int i = 0; i < Max; i++)
            {
                SpriteRenderer sr = Gfx.NewSprite("Lane", w.transform, db.roundedRect, Gfx.OrderZone + 4, Color.clear);
                sr.drawMode = SpriteDrawMode.Sliced;
                w.strips[i] = sr;
            }
            return w;
        }

        public void Show(Vector2 origin, Vector2 direction, float spread, int count, float progress)
        {
            gameObject.SetActive(true);
            count = Mathf.Min(count, Max);
            float gap = spread / Mathf.Max(1, count - 1), length = Length * Mathf.Clamp01(0.25f + progress * 1.4f);
            for (int i = 0; i < Max; i++)
            {
                strips[i].enabled = i < count;
                if (i >= count) continue;
                Vector2 dir = Gfx.Rotate(direction, (i - (count - 1) * 0.5f) * gap);
                strips[i].size = new Vector2(length, Width);
                strips[i].transform.SetPositionAndRotation(origin + dir * (length * 0.5f + 0.6f), Quaternion.Euler(0f, 0f, Gfx.Angle(dir)));
                strips[i].color = new Color(0.9f, 0.25f, 0.14f, Mathf.Lerp(0.16f, 0.44f, progress));
            }
        }

        public void Hide() => gameObject.SetActive(false);
    }
}
