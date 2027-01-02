using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 일시정지를 풀면 바로 시작하지 않고 3·2·1을 센다. 멈춘 화면이 그대로 보여 주변을 살필 수 있고,
    /// 터치를 막지 않으므로 세는 동안 미리 조이스틱을 잡아 둘 수 있다.
    /// </summary>
    public class CountdownUI : MonoBehaviour
    {
        Image dim, disc;
        Text number, hint;
        RectTransform root;
        float left;
        int shown;
        System.Action done;

        public bool Counting => gameObject.activeSelf;

        public static CountdownUI Create(Transform canvas, GameDatabase db)
        {
            RectTransform rt = UIFactory.Rect("Countdown", canvas);
            UIFactory.Stretch(rt);
            var ui = rt.gameObject.AddComponent<CountdownUI>();
            ui.dim = UIFactory.Image("Dim", rt, null, UiColor.Alpha(UiColor.Ink, 0.3f));
            UIFactory.Stretch(ui.dim.rectTransform);
            ui.root = UIFactory.Rect("Root", rt);
            UIFactory.Center(ui.root, 0f, 330f, 400f, 400f);
            ui.disc = UIFactory.Disc("Disc", ui.root, 270f, UiColor.Alpha(UiColor.Ink, 0.82f), UiColor.GoldDeep);
            UIFactory.Center(ui.disc.rectTransform, 0f, 0f, 270f, 270f);
            ui.number = UIFactory.Label("Number", ui.root, "3", 190, UiColor.MenuOn).Bold();
            ui.number.horizontalOverflow = HorizontalWrapMode.Overflow;
            ui.number.verticalOverflow = VerticalWrapMode.Overflow;
            UIFactory.Center(ui.number.rectTransform, 0f, -4f, 270f, 230f);
            ui.hint = UIFactory.Label("Hint", rt, "곧 다시 시작해요", 46, UiColor.Paper).Outlined(4f, UiColor.Ink);
            UIFactory.Center(ui.hint.rectTransform, 0f, 140f, 800f, 64f);
            rt.gameObject.SetActive(false);
            return ui;
        }

        public void Begin(float seconds, System.Action finished)
        {
            left = seconds;
            shown = 0;
            done = finished;
            gameObject.SetActive(true);
            Draw();
        }

        public void Cancel()
        {
            done = null;
            gameObject.SetActive(false);
        }

        void Update()
        {
            // 화면이 멈칫해도 숫자를 건너뛰지 않는다
            left -= Mathf.Min(Time.unscaledDeltaTime, 0.1f);
            if (left > 0f) { Draw(); return; }
            System.Action finished = done;
            Cancel();
            finished?.Invoke();
        }

        void Draw()
        {
            int n = Mathf.CeilToInt(left);
            if (n != shown)
            {
                shown = n;
                number.text = n.ToString();
                Sound.Play(Sfx.Tap, n == 1 ? 1.35f : 1f);
            }
            float t = Mathf.Clamp01((n - left) / 0.2f), s = Mathf.Lerp(1.7f, 1f, 1f - (1f - t) * (1f - t));
            number.rectTransform.localScale = new Vector3(s, s, 1f);
            number.color = Gfx.WithAlpha(number.color, Mathf.Clamp01(t * 2f));
            dim.color = UiColor.Alpha(UiColor.Ink, 0.3f * Mathf.Clamp01(left / 0.5f));
        }
    }
}
