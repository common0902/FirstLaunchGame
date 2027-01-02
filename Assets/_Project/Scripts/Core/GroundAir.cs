using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 전장의 공기: 나뭇가지 그림자와 새어 드는 빛, 흐르는 안개, 떠다니는 빛 알갱이.
    /// 바닥 장식 위·캐릭터 아래에 깔리므로 적과 주인공을 가리지 않는다. 그림일 뿐 규칙에는 영향이 없다.
    /// </summary>
    public class GroundAir : MonoBehaviour
    {
        const int Order = Gfx.OrderGround + 4;
        const int MoteCount = 16;

        static readonly int ShadowId = Shader.PropertyToID("_Shadow"), LightId = Shader.PropertyToID("_Light"),
            FogId = Shader.PropertyToID("_Fog"), EdgeId = Shader.PropertyToID("_Edge"), ViewId = Shader.PropertyToID("_View");

        struct Mote { public SpriteRenderer Glow, Core; public Vector2 Pos; public float Seed, Size; }

        GameManager gm;
        Transform quad;
        Material material;
        Mote[] motes;
        Color moteColor = Color.white;
        float moteSpeed = 1f;

        public void Init(GameManager manager)
        {
            gm = manager;
            Shader shader = Resources.Load<Shader>("Shaders/EMAir");
            Texture2D air = Resources.Load<Texture2D>("Air/air");
            if (shader != null && shader.isSupported && air != null)
            {
                material = new Material(shader) { mainTexture = air };
                var go = new GameObject("Air");
                quad = go.transform;
                quad.SetParent(transform, false);
                go.AddComponent<MeshFilter>().sharedMesh = Quad();
                var view = go.AddComponent<MeshRenderer>();
                view.sharedMaterial = material;
                view.sortingOrder = Order;
            }
            GameDatabase db = gm.Database;
            motes = new Mote[MoteCount];
            for (int i = 0; i < MoteCount; i++)
            {
                motes[i].Glow = Gfx.NewGlow("Mote", transform, db.softCircle, Order + 2, Color.clear);
                motes[i].Core = Gfx.NewGlow("MoteCore", motes[i].Glow.transform, db.softCircle, Order + 3, Color.clear);
                motes[i].Core.transform.localScale = Vector3.one * 0.34f;
                motes[i].Pos = new Vector2(Random.value, Random.value) * 60f;
                motes[i].Seed = Random.value * 100f;
                motes[i].Size = Random.Range(0.42f, 0.8f);
            }
        }

        public void SetStage(StageData stage)
        {
            moteColor = stage.moteColor;
            moteSpeed = stage.moteSpeed;
            if (material == null) return;
            switch (stage.element)
            {
                case Element.Water: Set(stage, 0x9aa48c, 0.68f, 0xfff6d8, 0.95f, 0xf4eed9, 0.42f, 0x86a092, 0.55f); break;
                case Element.Fire: Set(stage, 0xae877c, 0.68f, 0xffe6bb, 1f, 0xf6dfcb, 0.42f, 0x9c6a60, 0.55f); break;
                case Element.Grass: Set(stage, 0x76aa9c, 0.7f, 0xfdf9dd, 1f, 0xeef4e0, 0.42f, 0x68a093, 0.55f); break;
                default: Set(stage, 0x88a8c1, 0.7f, 0xfdfcf2, 1f, 0xf1f7f9, 0.42f, 0x7698b4, 0.55f); break;   // 얼어붙은 폐허
            }
        }

        void Set(StageData s, int shadow, float shadowA, int light, float lightA, int fog, float fogA, int edge, float edgeA)
        {
            material.SetVector(ShadowId, Tone(s, shadow, shadowA));
            material.SetVector(LightId, Tone(s, light, lightA));
            material.SetVector(FogId, Tone(s, fog, fogA));
            // 밤에는 가장자리가 더 깊어져 머리의 불빛이 도드라진다
            material.SetVector(EdgeId, s.night ? Tone(s, Darker(edge), 0.8f) : Tone(s, edge, edgeA));
        }

        static int Darker(int rgb) => ((rgb >> 16 & 255) * 2 / 3 << 16) | ((rgb >> 8 & 255) * 3 / 4 << 8) | ((rgb & 255) * 7 / 8);

        /// <summary>바닥 셰이더(EMGround)와 같은 식으로 시간대 색을 입힌다</summary>
        static Vector4 Tone(StageData s, int rgb, float a)
        {
            var c = new Color(((rgb >> 16) & 255) / 255f, ((rgb >> 8) & 255) / 255f, (rgb & 255) / 255f);
            float light = c.r * 0.30f + c.g * 0.59f + c.b * 0.11f;
            c = Color.Lerp(c, Color.Lerp(s.gradeDark, s.gradeLight, light), s.grade * 0.85f);
            return new Vector4(c.r, c.g, c.b, a);
        }

        void LateUpdate()
        {
            if (gm == null || gm.Cam == null) return;
            Vector3 cam = gm.Cam.transform.position;
            Vector2 half = Gfx.ViewHalfExtents;
            if (quad != null)
            {
                quad.position = new Vector3(cam.x, cam.y, 0f);
                quad.localScale = new Vector3(half.x * 2.1f, half.y * 2.1f, 1f);
                material.SetVector(ViewId, new Vector4(cam.x, cam.y, half.x, half.y));
            }
            // 알갱이는 화면보다 조금 큰 상자 안을 떠돌고, 벗어나면 반대쪽에서 다시 나온다
            float w = half.x * 2f + 2f, h = half.y * 2f + 2f, t = Time.time, dt = Time.deltaTime;
            for (int i = 0; i < motes.Length; i++)
            {
                ref Mote m = ref motes[i];
                m.Pos.y += dt * moteSpeed * (0.16f + 0.14f * Mathf.Repeat(m.Seed, 1f));
                m.Pos.x += dt * 0.22f * Mathf.Sin(t * 0.5f + m.Seed);
                float x = Mathf.Repeat(m.Pos.x - cam.x, w) - w * 0.5f, y = Mathf.Repeat(m.Pos.y - cam.y, h) - h * 0.5f;
                Transform tr = m.Glow.transform;
                tr.position = new Vector3(cam.x + x, cam.y + y, 0f);
                tr.localScale = Vector3.one * Gfx.ScaleForWidth(m.Glow.sprite, m.Size);
                float pulse = 0.55f + 0.45f * Mathf.Sin(t * 1.3f + m.Seed * 3f);
                m.Glow.color = Gfx.WithAlpha(moteColor, 0.85f * pulse);
                m.Core.color = Gfx.WithAlpha(Color.Lerp(moteColor, Color.white, 0.6f), pulse);
            }
        }

        static Mesh Quad()
        {
            var mesh = new Mesh { name = "AirQuad" };
            mesh.vertices = new[] { new Vector3(-0.5f, -0.5f), new Vector3(0.5f, -0.5f), new Vector3(-0.5f, 0.5f), new Vector3(0.5f, 0.5f) };
            mesh.triangles = new[] { 0, 2, 1, 1, 2, 3 };
            return mesh;
        }

        void OnDestroy()
        {
            if (material != null) Destroy(material);
            if (quad != null) Destroy(quad.GetComponent<MeshFilter>().sharedMesh);
        }
    }
}
