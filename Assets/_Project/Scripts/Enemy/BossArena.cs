using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 보스전 원형 아레나. 플레이어와 적 모두 경계 밖으로 나갈 수 없다.
    /// 화면보다 넓으므로 경계 바깥을 안개로 덮어 어디까지가 싸움터인지 알려 준다.
    /// </summary>
    public class BossArena : MonoBehaviour
    {
        const int Segments = 128;
        const float GrowTime = 0.55f, MistWidth = 22f, MistSoft = 3.2f, Line = 0.15f, Glow = 1.1f;

        public static BossArena Active { get; private set; }

        public Vector2 Center { get; private set; }
        public float Radius { get; private set; }

        SpriteRenderer floor;
        Transform edge;
        Mesh mist, ring;
        Color mistColor;
        readonly Color[] mistColors = new Color[(Segments + 1) * 3], ringColors = new Color[(Segments + 1) * 6];
        float age;

        public static void ResetStatics() => Active = null;

        public static BossArena Create(Vector2 center, float radius, GameDatabase db, StageData stage)
        {
            var go = new GameObject("BossArena");
            var arena = go.AddComponent<BossArena>();
            arena.Center = center;
            arena.Radius = radius;
            go.transform.position = center;

            // 바닥을 살짝 물들여 영역을 더 분명하게 한다
            arena.floor = Gfx.NewSprite("ArenaFloor", go.transform, db.circle, Gfx.OrderGround + 2, Color.clear);
            // 바닥보다 한 단계만 밝은 안개. 너무 희면 테두리와 표시가 묻힌다
            arena.mistColor = stage == null ? UiColor.Fog : Color.Lerp(UiColor.Fog, Color.Lerp(stage.gradeLight, stage.gradeDark, stage.night ? 0.62f : 0.3f), stage.grade);
            if (stage == null || !stage.night) arena.mistColor = Gfx.WithAlpha(arena.mistColor * 0.86f, 1f);
            arena.MakeRing(radius);
            arena.MakeMist(radius);
            arena.Draw(0f);
            Active = arena;
            return arena;
        }

        /// <summary>붓으로 그은 듯 굵기가 들쭉날쭉한 붉은 고리와 둘레의 빛 번짐. 넓이가 달라져도 굵기는 같다</summary>
        void MakeRing(float radius)
        {
            var verts = new Vector3[ringColors.Length];
            var tris = new int[Segments * 30];
            for (int i = 0; i <= Segments; i++)
            {
                float a = i * 360f / Segments, r = a * Mathf.Deg2Rad;
                float inner = Line * (1f + 0.3f * Mathf.Sin(r * 3f + 0.6f) + 0.22f * Mathf.Sin(r * 17f) + 0.16f * Mathf.Sin(r * 31f + 2f));
                float outer = Line * (1f + 0.3f * Mathf.Sin(r * 2f + 2.4f) + 0.2f * Mathf.Sin(r * 13f + 1f) + 0.18f * Mathf.Sin(r * 37f));
                Vector2 d = Gfx.Dir(a);
                int v = i * 6;
                verts[v] = d * (radius - Glow);
                verts[v + 1] = d * (radius - inner - 0.04f);
                verts[v + 2] = d * (radius - inner);
                verts[v + 3] = d * (radius + outer);
                verts[v + 4] = d * (radius + outer + 0.04f);
                verts[v + 5] = d * (radius + Glow);
                if (i == Segments) break;
                for (int k = 0; k < 5; k++)
                {
                    int q = v + k, t = (i * 5 + k) * 6;
                    tris[t] = q; tris[t + 1] = q + 1; tris[t + 2] = q + 6; tris[t + 3] = q + 6; tris[t + 4] = q + 1; tris[t + 5] = q + 7;
                }
            }
            ring = new Mesh { name = "ArenaRing", vertices = verts, triangles = tris };
            edge = NewMesh("ArenaRing", ring, Gfx.OrderZone + 2);
        }

        Transform NewMesh(string name, Mesh mesh, int order)
        {
            mesh.MarkDynamic();
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = Vfx.MeshMaterial(Texture2D.whiteTexture);
            mr.sortingOrder = order;
            return go.transform;
        }

        /// <summary>경계에서 바깥으로 짙어지는 안개 고리</summary>
        void MakeMist(float radius)
        {
            var verts = new Vector3[mistColors.Length];
            var tris = new int[Segments * 12];
            for (int i = 0; i <= Segments; i++)
            {
                Vector2 d = Gfx.Dir(i * 360f / Segments);
                float soft = MistSoft * (1f + 0.22f * Mathf.Sin(i * 360f / Segments * Mathf.Deg2Rad * 5f) + 0.14f * Mathf.Sin(i * 360f / Segments * Mathf.Deg2Rad * 11f + 1f));
                verts[i * 3] = d * (radius + 0.06f);
                verts[i * 3 + 1] = d * (radius + soft);
                verts[i * 3 + 2] = d * (radius + MistWidth);
                if (i == Segments) break;
                int a = i * 3, b = a + 3, t = i * 12;
                tris[t] = a; tris[t + 1] = a + 1; tris[t + 2] = b; tris[t + 3] = b; tris[t + 4] = a + 1; tris[t + 5] = b + 1;
                tris[t + 6] = a + 1; tris[t + 7] = a + 2; tris[t + 8] = b + 1; tris[t + 9] = b + 1; tris[t + 10] = a + 2; tris[t + 11] = b + 2;
            }
            mist = new Mesh { name = "ArenaMist", vertices = verts, triangles = tris };
            NewMesh("ArenaMist", mist, Gfx.OrderZone + 1);
        }

        void Update()
        {
            age += Time.deltaTime;
            float k = Mathf.Clamp01(age / GrowTime);
            if (age < GrowTime + 0.1f) Draw(k);
            Paint(k * (0.9f + 0.1f * Mathf.Sin(Time.time * 4f)));
        }

        void Paint(float k)
        {
            Color line = new Color(0.83f, 0.33f, 0.23f, 0.94f * k).linear, glow = new Color(0.86f, 0.36f, 0.24f, 0.3f * k).linear, none = new Color(0.86f, 0.36f, 0.24f, 0f).linear;
            for (int i = 0; i < ringColors.Length; i += 6)
            {
                ringColors[i] = ringColors[i + 5] = none;
                ringColors[i + 1] = ringColors[i + 4] = glow;
                ringColors[i + 2] = ringColors[i + 3] = line;
            }
            ring.colors = ringColors;
        }

        /// <summary>고리가 안에서 바깥으로 펼쳐지고 안개가 차오른다</summary>
        void Draw(float k)
        {
            float eased = 1f - (1f - k) * (1f - k) * (1f - k), r = Radius * Mathf.Lerp(0.2f, 1f, eased);
            edge.localScale = new Vector3(r / Radius, r / Radius, 1f);
            Gfx.SetDiameter(floor.transform, floor.sprite, r * 2f);
            floor.color = new Color(1f, 0.72f, 0.45f, 0.16f * k);
            Paint(k);
            Color near = Gfx.WithAlpha(mistColor, 0.18f * k).linear, mid = Gfx.WithAlpha(mistColor, 0.62f * k).linear, far = Gfx.WithAlpha(mistColor, 0.78f * k).linear;
            for (int i = 0; i < mistColors.Length; i += 3) { mistColors[i] = near; mistColors[i + 1] = mid; mistColors[i + 2] = far; }
            mist.colors = mistColors;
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

        /// <summary>from에서 dir 쪽으로 곧장 갔을 때 경계에 닿기까지의 거리</summary>
        public float DistanceToEdge(Vector2 from, Vector2 dir, float bodyRadius)
        {
            float limit = Mathf.Max(0.1f, Radius - bodyRadius);
            Vector2 rel = from - Center;
            float b = Vector2.Dot(rel, dir), c = rel.sqrMagnitude - limit * limit;
            return Mathf.Max(0f, -b + Mathf.Sqrt(Mathf.Max(0f, b * b - c)));
        }

        void OnDestroy()
        {
            if (Active == this) Active = null;
            if (mist != null) Destroy(mist);
            if (ring != null) Destroy(ring);
        }
    }
}
