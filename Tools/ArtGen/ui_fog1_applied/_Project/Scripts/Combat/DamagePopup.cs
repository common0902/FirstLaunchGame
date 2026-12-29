using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 피해 숫자와 짧은 문구("산불!", "+2")를 전장에 띄운다.
    /// 글꼴의 글리프로 메시를 직접 만들어 둥근 외곽선과 위아래 색 변화를 넣는다 (문구 하나에 렌더러 하나).
    /// 동시에 뜨는 개수에 상한을 둬서 모바일 부담을 줄인다.
    /// </summary>
    public class DamagePopup : Pooled
    {
        const int GlyphSize = 72;               // 글리프를 굽는 크기(픽셀)
        const float UnitsPerPixel = 0.0084f;    // 크기 1일 때 숫자 높이가 전장에서 약 0.42
        const float CapHeight = 50f;            // 글리프 높이(픽셀). 가운데 맞춤과 색 변화의 기준
        const int OutlineSteps = 12;
        const float MergeTime = 0.22f;          // 이 시간 안에 같은 적이 또 맞으면 새로 띄우지 않고 숫자를 더한다
        const float OutlineWidth = 6f, ShadowDrop = 1.5f;

        static int activeCount;
        static uint serial;
        static float lastLabelTime = -10f;
        static readonly List<Vector3> verts = new List<Vector3>(512);
        static readonly List<Color> colors = new List<Color>(512);
        static readonly List<Vector2> uvs = new List<Vector2>(512);
        static readonly List<int> tris = new List<int>(768);

        Transform tr;
        Mesh mesh;
        MeshRenderer view;
        string content = "";
        Color top, bottom;
        Vector2 velocity;
        float time, life, baseScale;
        bool dirty;
        Enemy owner;
        Element element;
        float total;

        public static void ResetStatics()
        {
            activeCount = 0;
            lastLabelTime = -10f;
        }

        /// <summary>
        /// 글자 표시 ("산불!", "+2" 등). 숫자 상한과 별개로 뜨지만, 한꺼번에 쏟아지지 않게 최소 간격을 둔다.
        /// </summary>
        public static void ShowText(Vector2 pos, string label, Color color, float scale = 1.3f, float minInterval = 0.12f)
        {
            if (GameManager.Config == null) return;
            if (Time.time - lastLabelTime < minInterval) return;
            lastLabelTime = Time.time;
            // 보스처럼 큰 적 위에서는 머리 위로 올려 피해 숫자와 겹치지 않게 한다
            float lift = 1.3f;
            foreach (Enemy e in Enemy.Active)
                if (e.IsBoss && (e.Position - pos).sqrMagnitude < e.Data.visualWidth * e.Data.visualWidth * 0.3f)
                {
                    pos = e.Position;
                    lift = e.Data.visualWidth * 0.68f;
                    break;
                }
            DamagePopup p = Spawn(pos + new Vector2(0f, lift), label, Color.Lerp(color, UiColor.Ink, 0.75f), color.grayscale > 0.8f ? UiColor.Teal : Color.Lerp(color, UiColor.Ink, 0.35f),
                scale, 0.95f, new Vector2(0f, 1.5f));
            p.view.sortingOrder = Gfx.OrderPopup + 64;    // 문구는 숫자보다 늘 위에 그린다
        }

        /// <summary>
        /// 피해 숫자. 여러 스킬이 한 적을 동시에 때려도 숫자가 쌓이지 않도록 짧은 시간 안의 피해는 한 숫자로 합친다.
        /// 몸집이 큰 적(보스)은 몸 전체에 흩어 띄운다.
        /// </summary>
        public static void Show(Enemy enemy, float amount, Element element)
        {
            GameConfig cfg = GameManager.Config;
            if (cfg == null || !cfg.showDamageNumbers || !GameSettings.Numbers) return;
            if (amount < 1f) return;

            DamagePopup last = enemy.Popup;
            if (last != null && last.owner == enemy && last.element == element && last.time < MergeTime)
            {
                last.Add(amount);
                return;
            }
            if (activeCount >= cfg.maxDamagePopups) return;

            Colors(element, out Color light, out Color deep);
            // 큰 피해일수록 숫자가 크다. 양옆으로 번갈아 튀어 올라 서로 덜 겹친다.
            float side = (serial & 1) == 0 ? 1f : -1f, body = enemy.Data.visualWidth;
            Vector2 offset = new Vector2(side * Random.Range(0.08f, 0.34f), Random.Range(0.3f, 0.55f)) * Mathf.Max(1f, body * 0.85f);
            DamagePopup p = Spawn(enemy.Position + offset, Mathf.RoundToInt(amount).ToString(), light, deep,
                SizeOf(amount), 0.62f, new Vector2(side * Random.Range(0.3f, 1f), 2.8f));
            p.owner = enemy;
            p.element = element;
            p.total = amount;
            enemy.Popup = p;
        }

        static float SizeOf(float amount) => Mathf.Clamp(0.74f + amount / 150f, 0.74f, 1.35f);

        void Add(float amount)
        {
            total += amount;
            content = Mathf.RoundToInt(total).ToString();
            baseScale = SizeOf(total);
            life = Mathf.Max(life, time + 0.45f);
            Rebuild();
        }

        static void Colors(Element element, out Color light, out Color deep)
        {
            switch (element)
            {
                case Element.Fire: light = UiColor.Ink; deep = UiColor.Rgb(0xb8431c); break;
                case Element.Water: light = UiColor.Ink; deep = UiColor.Rgb(0x1f6f93); break;
                case Element.Grass: light = UiColor.Ink; deep = UiColor.Rgb(0x3f7a35); break;
                default: light = deep = UiColor.Ink; break;
            }
        }

        static DamagePopup Spawn(Vector2 pos, string label, Color light, Color deep, float scale, float seconds, Vector2 speed)
        {
            DamagePopup p = Pool<DamagePopup>.Get();
            activeCount++;
            p.content = label;
            p.top = light;
            p.bottom = deep;
            p.baseScale = scale;
            p.life = seconds;
            p.velocity = speed;
            p.time = 0f;
            p.owner = null;
            p.view.sortingOrder = Gfx.OrderPopup + (int)(serial++ & 63);   // 나중에 뜬 숫자가 위에 온다
            p.tr.position = pos;
            p.tr.localScale = Vector3.zero;
            p.Rebuild();
            return p;
        }

        protected override void OnCreated()
        {
            tr = transform;
            mesh = new Mesh { name = "Popup" };
            mesh.MarkDynamic();
            gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
            view = gameObject.AddComponent<MeshRenderer>();
            Font font = UIFactory.Font;
            if (font != null) view.sharedMaterial = font.material;
        }

        void OnEnable() => Font.textureRebuilt += OnFontRebuilt;
        void OnDisable() => Font.textureRebuilt -= OnFontRebuilt;
        void OnDestroy() { if (mesh != null) Destroy(mesh); }

        /// <summary>글꼴 텍스처가 다시 짜이면 글자 위치가 바뀌므로 메시를 새로 만든다</summary>
        void OnFontRebuilt(Font changed) { if (changed == UIFactory.Font) dirty = true; }

        void Rebuild()
        {
            Font font = UIFactory.Font;
            if (font == null) return;
            font.RequestCharactersInTexture(content, GlyphSize);
            dirty = false;
            verts.Clear();
            colors.Clear();
            uvs.Clear();
            tris.Clear();

            float width = 0f;
            for (int i = 0; i < content.Length; i++)
                if (font.GetCharacterInfo(content[i], out CharacterInfo g, GlyphSize)) width += g.advance;

            Color edge = Vertex(UiColor.Paper);
            for (int s = 0; s < OutlineSteps; s++)
            {
                float a = s * Mathf.PI * 2f / OutlineSteps, sin = Mathf.Sin(a);
                // 아래쪽 복사본만 더 내려서 외곽선과 그림자를 한 번에 만든다
                Write(font, -width * 0.5f + Mathf.Cos(a) * OutlineWidth, sin * OutlineWidth - (sin < -0.1f ? ShadowDrop : 0f), edge, edge);
            }
            Write(font, -width * 0.5f, 0f, Vertex(top), Vertex(bottom));

            mesh.Clear();
            mesh.SetVertices(verts);
            mesh.SetColors(colors);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(tris, 0);
        }

        void Write(Font font, float x, float y, Color upper, Color lower)
        {
            for (int i = 0; i < content.Length; i++)
            {
                if (!font.GetCharacterInfo(content[i], out CharacterInfo g, GlyphSize)) continue;
                int n = verts.Count;
                Color high = Color.Lerp(lower, upper, g.maxY / CapHeight), low = Color.Lerp(lower, upper, g.minY / CapHeight);
                Corner(x + g.minX, y + g.minY, low, g.uvBottomLeft);
                Corner(x + g.minX, y + g.maxY, high, g.uvTopLeft);
                Corner(x + g.maxX, y + g.maxY, high, g.uvTopRight);
                Corner(x + g.maxX, y + g.minY, low, g.uvBottomRight);
                tris.Add(n);
                tris.Add(n + 1);
                tris.Add(n + 2);
                tris.Add(n);
                tris.Add(n + 2);
                tris.Add(n + 3);
                x += g.advance;
            }
        }

        static void Corner(float x, float y, Color c, Vector2 uv)
        {
            verts.Add(new Vector3(x * UnitsPerPixel, (y - CapHeight * 0.5f) * UnitsPerPixel, 0f));
            colors.Add(c);
            uvs.Add(uv);
        }

        /// <summary>메시 색은 UI와 달리 자동으로 변환되지 않으므로 선형 색 공간에 맞춰 준다</summary>
        static Color Vertex(Color c) => QualitySettings.activeColorSpace == ColorSpace.Linear ? c.linear : c;

        void Update()
        {
            float dt = Time.deltaTime;
            time += dt;
            float t = time / life;
            if (t >= 1f) { Release(); return; }
            if (dirty) Rebuild();
            tr.position += (Vector3)(velocity * dt);
            velocity *= Mathf.Exp(-5f * dt);
            // 튀어나오듯 떴다가 끝에 작아지며 사라진다
            float grow = PopIn.EaseOutBack(Mathf.Clamp01(time / 0.14f)), shrink = Mathf.Clamp01((1f - t) / 0.3f);
            float s = Mathf.Max(0f, baseScale * grow * (1f - (1f - shrink) * (1f - shrink)));
            tr.localScale = new Vector3(s, s, 1f);
        }

        protected override void OnReleased()
        {
            activeCount = Mathf.Max(0, activeCount - 1);
            owner = null;
        }
    }
}
