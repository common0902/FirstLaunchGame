using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 캐릭터 발밑의 작은 체력 막대. 다쳤을 때만 나타난다.
    /// 싸우는 동안에는 눈이 캐릭터에 가 있으므로 화면 위쪽을 보지 않아도 위험을 알 수 있게 한다.
    /// </summary>
    public class PlayerBar : MonoBehaviour
    {
        const float Width = 1.15f, Height = 0.2f, Border = 0.045f, Below = 0.78f, SpriteScale = 0.28f;

        GameManager gm;
        SpriteRenderer back, fill;
        float shown = 1f, alpha;

        public static void Create(Transform player, GameManager manager)
        {
            var bar = new GameObject("HpBar").AddComponent<PlayerBar>();
            bar.transform.SetParent(player, false);
            bar.transform.localPosition = new Vector3(0f, -Below, 0f);
            bar.gm = manager;
            Sprite sprite = manager.Database.ui.barFill;
            bar.back = Make("Back", bar.transform, sprite, Gfx.OrderPlayer + 1);
            bar.fill = Make("Fill", bar.transform, sprite, Gfx.OrderPlayer + 2);
            bar.Apply();
        }

        static SpriteRenderer Make(string name, Transform parent, Sprite sprite, int order)
        {
            SpriteRenderer sr = Gfx.NewSprite(name, parent, sprite, order, Color.clear);
            sr.drawMode = SpriteDrawMode.Sliced;   // 길이가 줄어도 양 끝은 둥글게
            sr.transform.localScale = Vector3.one * SpriteScale;
            return sr;
        }

        void LateUpdate()
        {
            PlayerHealth hp = gm.Player.Health;
            float value = Mathf.Clamp01(hp.Hp / Mathf.Max(1f, hp.MaxHp));
            float dt = Mathf.Min(Time.deltaTime, 0.05f);
            shown = Mathf.Lerp(shown, value, 1f - Mathf.Exp(-18f * dt));
            bool on = value < 0.995f && !hp.IsDead && gm.State != GameState.ElementSelect;
            alpha = hp.IsDead ? 0f : Mathf.MoveTowards(alpha, on ? 1f : 0f, dt * 5f);
            Apply();
        }

        void Apply()
        {
            bool visible = alpha > 0.01f;
            back.enabled = visible;
            fill.enabled = visible && shown > 0.02f;
            if (!visible) return;
            back.color = UiColor.Alpha(UiColor.Outline, alpha);
            fill.color = UiColor.Alpha(shown > 0.35f ? UiColor.Rgb(0x6be06a) : UiColor.Rgb(0xff5561), alpha);
            back.size = new Vector2(Width, Height) / SpriteScale;
            float inner = Width - Border * 2f, w = Mathf.Max(Height - Border * 2f, inner * shown);
            fill.size = new Vector2(w, Height - Border * 2f) / SpriteScale;
            fill.transform.localPosition = new Vector3((w - inner) * 0.5f, 0f, 0f);
        }
    }
}
