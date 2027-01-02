using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 바닥의 붉은 위험 표시 하나. 원 또는 고리(가운데가 안전) 모양으로 차오르고, 시간이 다 되는 순간 안에 있는 플레이어가 다친다.
    /// 붉은 표시는 언제나 보스의 공격 자리를 뜻한다.
    /// </summary>
    public class DangerMark : Pooled
    {
        const int Segments = 72;
        static readonly Color AreaColor = new Color(0.9f, 0.25f, 0.14f, 0.22f), FillColor = new Color(0.9f, 0.25f, 0.14f, 0.36f), EdgeColor = new Color(0.79f, 0.3f, 0.2f, 0.95f);

        public static readonly List<DangerMark> Active = new List<DangerMark>(16);
        public static void ResetStatics() => Active.Clear();

        public Vector2 Position { get; private set; }
        public float Radius { get; private set; }
        /// <summary>0보다 크면 이 반지름 안쪽은 안전하다</summary>
        public float Inner { get; private set; }
        public float TimeLeft => Mathf.Max(0f, delay - timer);

        SpriteRenderer area, fill, edge;
        LineRenderer innerEdge, outerEdge;
        MeshRenderer band;
        Mesh bandMesh;
        static Material bandMaterial;
        static readonly Vector3[] BandVerts = new Vector3[Segments * 2];
        static readonly Color[] BandColors = new Color[Segments * 2];
        GameManager gm;
        float timer, delay, damage;

        protected override void OnCreated()
        {
            GameDatabase db = GameManager.Db;
            area = Gfx.NewSprite("Area", transform, db.circle, Gfx.OrderZone + 4, AreaColor);
            fill = Gfx.NewSprite("Fill", transform, db.circle, Gfx.OrderZone + 5, FillColor);
            edge = Gfx.NewSprite("Edge", transform, db.ring, Gfx.OrderZone + 6, EdgeColor);
            MakeBand();
            innerEdge = Ring("InnerEdge", db, 6);
            outerEdge = Ring("OuterEdge", db, 6);
        }

        /// <summary>고리의 면. 굵은 선으로 그리면 이음매가 보여서 판으로 만든다</summary>
        void MakeBand()
        {
            var go = new GameObject("Band");
            go.transform.SetParent(transform, false);
            var tris = new int[Segments * 6];
            for (int i = 0; i < Segments; i++)
            {
                int a = i * 2, b = (i + 1) % Segments * 2, t = i * 6;
                tris[t] = a; tris[t + 1] = a + 1; tris[t + 2] = b;
                tris[t + 3] = b; tris[t + 4] = a + 1; tris[t + 5] = b + 1;
            }
            bandMesh = new Mesh { name = "DangerBand" };
            bandMesh.MarkDynamic();
            bandMesh.vertices = new Vector3[Segments * 2];
            bandMesh.triangles = tris;
            go.AddComponent<MeshFilter>().sharedMesh = bandMesh;
            band = go.AddComponent<MeshRenderer>();
            if (bandMaterial == null) bandMaterial = Vfx.MeshMaterial(Texture2D.whiteTexture);
            band.sharedMaterial = bandMaterial;
            band.sortingOrder = Gfx.OrderZone + 4;
        }

        void ShapeBand()
        {
            for (int i = 0; i < Segments; i++)
            {
                Vector2 d = Gfx.Dir(i * 360f / Segments);
                BandVerts[i * 2] = d * Inner;
                BandVerts[i * 2 + 1] = d * Radius;
            }
            bandMesh.vertices = BandVerts;
            bandMesh.RecalculateBounds();
        }

        void TintBand(Color color)
        {
            color = color.linear;   // 메시의 정점 색은 스프라이트 색과 달리 저절로 바뀌지 않는다
            for (int i = 0; i < BandColors.Length; i++) BandColors[i] = color;
            bandMesh.colors = BandColors;
        }

        void OnDestroy()
        {
            if (bandMesh != null) Destroy(bandMesh);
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

        static void Shape(LineRenderer line, float radius, float width, Color color)
        {
            for (int i = 0; i < Segments; i++) line.SetPosition(i, Gfx.Dir(i * 360f / Segments) * radius);
            line.widthMultiplier = width;
            line.startColor = line.endColor = color;
        }

        /// <param name="inner">0이면 꽉 찬 원, 0보다 크면 가운데가 빈 고리</param>
        /// <param name="damage">스테이지 피해 배율을 곱하기 전 값</param>
        public static DangerMark Show(Vector2 at, float radius, float inner, float delay, float damage)
        {
            DangerMark m = Pool<DangerMark>.Get();
            m.gm = GameManager.I;
            m.Position = at;
            m.transform.position = at;
            m.Radius = radius;
            m.Inner = inner;
            m.timer = 0f;
            m.delay = Mathf.Max(0.05f, delay);
            m.damage = damage;
            bool donut = inner > 0f;
            m.area.enabled = m.fill.enabled = m.edge.enabled = !donut;
            m.band.enabled = m.innerEdge.enabled = m.outerEdge.enabled = donut;
            if (donut)
            {
                m.ShapeBand();
                Shape(m.innerEdge, inner, 0.09f, EdgeColor);
                Shape(m.outerEdge, radius, 0.09f, Gfx.WithAlpha(EdgeColor, 0.5f));
            }
            else
            {
                Gfx.SetDiameter(m.area.transform, m.area.sprite, radius * 2f);
                Gfx.SetDiameter(m.edge.transform, m.edge.sprite, radius * 2f / 0.92f);   // 고리 그림의 선은 반지름의 0.92 지점에 있다
            }
            m.Draw(0f);
            Active.Add(m);
            return m;
        }

        void Draw(float k)
        {
            if (Inner > 0f)
            {
                // 고리는 안쪽 경계에서 바깥으로 차오른다
                float reach = Mathf.Lerp(Inner + 0.2f, Radius, k);
                TintBand(Color.Lerp(AreaColor, Gfx.WithAlpha(FillColor, 0.44f), k));
                Shape(outerEdge, reach, 0.09f, Gfx.WithAlpha(EdgeColor, 0.7f));
            }
            else Gfx.SetDiameter(fill.transform, fill.sprite, Radius * 2f * k);
        }

        public bool Contains(Vector2 p, float margin = 0f)
        {
            float d = (p - Position).magnitude;
            return d <= Radius + margin && (Inner <= 0f || d >= Inner - margin);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f || gm == null || gm.State != GameState.Playing) return;
            timer += dt;
            Draw(Mathf.Clamp01(timer / delay));
            if (timer < delay) return;
            if (Contains(gm.Player.Position)) gm.Player.Health.TakeDamage(damage * gm.StageDamageMul);
            Release();
        }

        protected override void OnReleased() => Active.Remove(this);
    }

    /// <summary>부채꼴 공격의 예고: 첫 발이 지나갈 길을 붉은 줄로 보여 준다</summary>
    public class LaneWarning : MonoBehaviour
    {
        const int Max = 9;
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
