using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 숲을 가로질러 위아래로 굽이치는 길(숲길·물길·돌길). 충돌이 없는 그림일 뿐이다.
    /// 월드 좌표로 모양이 정해지므로 멀리 갔다 돌아와도 같은 자리에 같은 길이 있다.
    /// 화면 주변만 메시로 만들고, 카메라가 한 칸 넘게 움직였을 때만 다시 만든다.
    /// </summary>
    public class GroundPath : MonoBehaviour
    {
        const float Spacing = 15f;          // 나란한 길 사이의 거리
        const float Width = 3.3f;           // 그림 한 장의 가로 폭 (풀이 걸친 가장자리 포함)
        const float TileLength = 6.6f;      // 그림 한 장의 세로 길이
        const float Step = 0.22f;           // 띠를 나누는 간격
        const int Paths = 3;

        /// <summary>길 한가운데에서 가장자리까지의 거리</summary>
        public const float HalfRoad = 1.1f;

        GameManager gm;
        Mesh mesh;
        MeshRenderer view;
        Material material, graded;
        Vector3[] verts;
        Vector2[] uvs;
        int rows, baseRow = int.MinValue, basePath = int.MinValue;

        public bool Active => view != null && view.enabled;

        public void Init(GameManager manager)
        {
            gm = manager;
            mesh = new Mesh { name = "Path" };
            mesh.MarkDynamic();
            gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
            view = gameObject.AddComponent<MeshRenderer>();
            view.sortingOrder = Gfx.OrderGround + 1;
            view.enabled = false;
        }

        public void SetStage(StageData stage)
        {
            view.enabled = stage.path != null;
            if (!view.enabled) return;
            if (material == null) material = Vfx.MeshMaterial(stage.path.texture);
            else material.mainTexture = stage.path.texture;
            view.sharedMaterial = material;
            if (stage.grade <= 0f) return;
            Vfx.GradeGround(ref graded, stage, false);
            if (graded == null) return;
            graded.mainTexture = stage.path.texture;
            view.sharedMaterial = graded;
        }

        /// <summary>index번째 길의 높이 y에서의 가운데 x</summary>
        static float CenterX(int index, float y)
        {
            float p = index * 2.4f;
            return index * Spacing + 1.5f * Mathf.Sin(y * 0.27f + 0.6f + p) + 0.7f * Mathf.Sin(y * 0.63f + 2f + p * 1.7f);
        }

        /// <summary>가장 가까운 길의 가운데 x</summary>
        public static float NearestX(Vector2 pos)
        {
            int n = Mathf.RoundToInt(pos.x / Spacing);
            float best = CenterX(n, pos.y);
            for (int i = n - 1; i <= n + 1; i += 2)
            {
                float x = CenterX(i, pos.y);
                if (Mathf.Abs(x - pos.x) < Mathf.Abs(best - pos.x)) best = x;
            }
            return best;
        }

        void LateUpdate()
        {
            if (!Active || gm == null || gm.Cam == null) return;
            Vector3 cam = gm.Cam.transform.position;
            float half = Gfx.ViewHalfExtents.y + 1.5f;
            int need = Mathf.CeilToInt(half * 2f / Step) + 2;
            int row = Mathf.FloorToInt((cam.y - half) / Step), path = Mathf.RoundToInt(cam.x / Spacing) - Paths / 2;
            if (need == rows && row == baseRow && path == basePath) return;
            if (need != rows) Resize(need);
            baseRow = row;
            basePath = path;
            Build();
        }

        void Resize(int count)
        {
            rows = count;
            verts = new Vector3[rows * 2 * Paths];
            uvs = new Vector2[verts.Length];
            var colors = new Color[verts.Length];
            for (int i = 0; i < colors.Length; i++) colors[i] = Color.white;
            var tris = new int[(rows - 1) * 6 * Paths];
            int t = 0;
            for (int p = 0; p < Paths; p++)
            for (int r = 0; r < rows - 1; r++)
            {
                int v = (p * rows + r) * 2;
                tris[t++] = v; tris[t++] = v + 2; tris[t++] = v + 1;
                tris[t++] = v + 1; tris[t++] = v + 2; tris[t++] = v + 3;
            }
            mesh.Clear();
            mesh.vertices = verts;
            mesh.colors = colors;
            mesh.triangles = tris;
        }

        void Build()
        {
            float y0 = baseRow * Step;
            float v0 = Mathf.Floor(y0 / TileLength);   // 그림 좌표가 커지지 않게 정수만큼 뺀다
            int i = 0;
            for (int p = 0; p < Paths; p++)
            for (int r = 0; r < rows; r++)
            {
                float y = y0 + r * Step, x = CenterX(basePath + p, y), v = y / TileLength - v0;
                verts[i] = new Vector3(x - Width * 0.5f, y, 0f);
                uvs[i++] = new Vector2(0f, v);
                verts[i] = new Vector3(x + Width * 0.5f, y, 0f);
                uvs[i++] = new Vector2(1f, v);
            }
            mesh.vertices = verts;
            mesh.uv = uvs;
            mesh.RecalculateBounds();
        }

        void OnDestroy()
        {
            if (mesh != null) Destroy(mesh);
            if (material != null) Destroy(material);
            if (graded != null) Destroy(graded);
        }
    }
}
