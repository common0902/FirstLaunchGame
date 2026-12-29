using UnityEngine;

namespace ElementMage
{
    /// <summary>피해 숫자 표시. 동시에 뜨는 개수에 상한을 둬서 모바일 부담을 줄인다.</summary>
    public class DamagePopup : Pooled
    {
        static int activeCount;

        TextMesh text, shadow;
        Transform tr;
        float time;
        Color color;
        float baseScale = 1f;
        float life = 0.55f, rise = 1.6f;
        const float Life = 0.55f;
        static float lastLabelTime = -10f;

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
            DamagePopup p = Pool<DamagePopup>.Get();
            activeCount++;
            p.tr.position = pos + new Vector2(0f, 0.7f);
            p.SetText(label, color);
            p.time = 0f;
            p.life = 0.9f;
            p.rise = 1.1f;
            p.baseScale = scale;
            p.tr.localScale = Vector3.one * (scale * 1.7f);
        }

        protected override void OnCreated()
        {
            tr = transform;
            text = gameObject.AddComponent<TextMesh>();
            Font font = UIFactory.Font;
            text.font = font;
            text.fontSize = 48;
            text.characterSize = 0.1f;
            text.anchor = TextAnchor.MiddleCenter;
            text.alignment = TextAlignment.Center;
            var mr = GetComponent<MeshRenderer>();
            if (font != null) mr.sharedMaterial = font.material;
            mr.sortingOrder = Gfx.OrderPopup;

            // 글자 뒤의 어두운 그림자: 밝은 이펙트 위에서도 읽히게 한다
            var back = new GameObject("Shadow");
            back.transform.SetParent(tr, false);
            back.transform.localPosition = new Vector3(0.035f, -0.045f, 0f);
            shadow = back.AddComponent<TextMesh>();
            shadow.font = font;
            shadow.fontSize = 48;
            shadow.characterSize = 0.1f;
            shadow.fontStyle = text.fontStyle = FontStyle.Bold;
            shadow.anchor = TextAnchor.MiddleCenter;
            shadow.alignment = TextAlignment.Center;
            var shadowRenderer = back.GetComponent<MeshRenderer>();
            if (font != null) shadowRenderer.sharedMaterial = font.material;
            shadowRenderer.sortingOrder = Gfx.OrderPopup - 1;
        }

        public static void Show(Vector2 pos, float amount, Element element)
        {
            GameConfig cfg = GameManager.Config;
            if (cfg == null || !cfg.showDamageNumbers) return;
            if (activeCount >= cfg.maxDamagePopups) return;
            if (amount < 1f) return;

            GameDatabase db = GameManager.Db;
            DamagePopup p = Pool<DamagePopup>.Get();
            activeCount++;
            p.tr.position = pos + new Vector2(Random.Range(-0.25f, 0.25f), 0.4f);
            p.SetText(Mathf.RoundToInt(amount).ToString(), Color.Lerp(ElementInfo.ColorOf(db, element), Color.white, 0.3f));
            p.time = 0f;
            p.life = Life;
            p.rise = 1.6f;
            // 큰 피해일수록 숫자가 크다
            p.baseScale = Mathf.Clamp(0.8f + amount / 70f, 0.8f, 1.7f);
            p.tr.localScale = Vector3.one * (p.baseScale * 1.7f);
        }

        void SetText(string content, Color c)
        {
            text.text = shadow.text = content;
            color = c;
            ApplyAlpha(1f);
        }

        void ApplyAlpha(float a)
        {
            text.color = Gfx.WithAlpha(color, a);
            shadow.color = new Color(0.08f, 0.04f, 0.1f, a * 0.85f);
        }

        void Update()
        {
            time += Time.deltaTime;
            float t = time / life;
            if (t >= 1f) { Release(); return; }
            tr.position += new Vector3(0f, rise * Time.deltaTime, 0f);
            // 튀어나오듯 크게 떴다가 제 크기로 줄어든다
            float pop = Mathf.Clamp01(1f - t * 5f);
            tr.localScale = Vector3.one * (baseScale * (1f + 0.7f * pop * pop));
            ApplyAlpha(1f - t * t);
        }

        protected override void OnReleased()
        {
            activeCount = Mathf.Max(0, activeCount - 1);
        }
    }
}
