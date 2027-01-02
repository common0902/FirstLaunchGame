using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 보스가 나올 때 화면을 덮는 것: 위아래로 흐르는 붉은 경고 띠와 '보스 출현', 이어서 보스의 별명과 이름.
    /// 보여 주기만 하고 순서는 BossIntro가 정한다. 화면 어디든 누르면 건너뛴다.
    /// </summary>
    public class BossIntroUI : MonoBehaviour, IPointerDownHandler
    {
        const int Chevrons = 12;
        const float Gap = 124f;
        static readonly Color Red = UiColor.Rgb(0xa8382a), Bright = UiColor.Rgb(0xffd9a0);

        enum Stage { Off, Warn, Name }

        GameDatabase db;
        CanvasGroup group, warnGroup, nameGroup;
        Image glow, flash;
        RectTransform warn, title, upper, lower, nameRoot;
        readonly RectTransform[] chevrons = new RectTransform[Chevrons * 2];
        Text subtitle, bossName, skip;
        Stage stage;
        float time, fade;

        public System.Action Tapped;

        public static BossIntroUI Create(Transform canvas, GameDatabase database)
        {
            Image hit = UIFactory.Image("BossIntro", canvas, null, Color.clear, false, true);
            UIFactory.Stretch(hit.rectTransform);
            var ui = hit.gameObject.AddComponent<BossIntroUI>();
            ui.db = database;
            ui.Build();
            hit.gameObject.SetActive(false);
            return ui;
        }

        void Build()
        {
            group = gameObject.AddComponent<CanvasGroup>();
            glow = UIFactory.Image("Glow", transform, db.ui.vignette, Color.clear);
            UIFactory.Stretch(glow.rectTransform);

            warn = UIFactory.Rect("Warn", transform);
            UIFactory.Center(warn, 0f, 190f, 1080f, 420f);
            warnGroup = warn.gameObject.AddComponent<CanvasGroup>();
            Image back = UIFactory.Image("Back", warn, db.ui.band, UiColor.Alpha(UiColor.Ink, 0.86f));
            UIFactory.Center(back.rectTransform, 0f, 0f, 1700f, 330f);
            upper = Tape("Upper", 0, 150f);
            lower = Tape("Lower", Chevrons, -150f);
            title = UIFactory.Rect("Title", warn);
            UIFactory.Center(title, 0f, 0f, 1080f, 220f);
            Text big = UIFactory.Label("Text", title, "보스 출현", 150, Bright).Bold().Outlined(7f, Red);
            UIFactory.Center(big.rectTransform, 0f, 0f, 760f, 200f);
            for (int side = -1; side <= 1; side += 2)
            {
                Image skull = UIFactory.Image("Skull", title, db.ui.skull, Bright);
                skull.preserveAspect = true;
                UIFactory.Center(skull.rectTransform, side * 430f, 0f, 110f, 110f);
            }

            nameRoot = UIFactory.Rect("Name", transform);
            UIFactory.Center(nameRoot, 0f, -500f, 1080f, 320f);
            nameGroup = nameRoot.gameObject.AddComponent<CanvasGroup>();
            Image band = UIFactory.Image("Band", nameRoot, db.ui.band, UiColor.Alpha(UiColor.Ink, 0.9f));
            UIFactory.Center(band.rectTransform, 0f, -6f, 1500f, 270f);
            subtitle = UIFactory.Label("Title", nameRoot, "", 50, UiColor.GoldDeep);
            UIFactory.Center(subtitle.rectTransform, 0f, 72f, 1000f, 64f);
            bossName = UIFactory.Label("Boss", nameRoot, "", 138, UiColor.Paper).Bold();
            UIFactory.Center(bossName.rectTransform, 0f, -32f, 1060f, 170f);

            flash = UIFactory.Image("Flash", transform, null, Color.clear);
            UIFactory.Stretch(flash.rectTransform);
            skip = UIFactory.Label("Skip", transform, "화면을 누르면 건너뛰어요", 34, UiColor.Paper).Outlined(3f, UiColor.Ink);
            UIFactory.Bottom(skip.rectTransform, 0f, 110f, 800f, 50f);
        }

        /// <summary>화살표가 흐르는 붉은 띠</summary>
        RectTransform Tape(string layer, int first, float y)
        {
            Image tape = UIFactory.Image(layer, warn, null, Red);
            UIFactory.Center(tape.rectTransform, 0f, y, 1700f, 62f);
            for (int i = 0; i < 2; i++)
            {
                Image line = UIFactory.Image("Line", tape.transform, null, UiColor.Alpha(Bright, 0.85f));
                UIFactory.Center(line.rectTransform, 0f, i == 0 ? 34f : -34f, 1700f, 5f);
            }
            for (int i = 0; i < Chevrons; i++)
            {
                Image c = UIFactory.Image("Chevron", tape.transform, db.ui.chevron, UiColor.Alpha(Bright, 0.9f));
                c.preserveAspect = true;
                chevrons[first + i] = c.rectTransform;
                UIFactory.Center(c.rectTransform, 0f, 0f, 46f, 46f);
                if (first > 0) c.rectTransform.localScale = new Vector3(-1f, 1f, 1f);
            }
            return tape.rectTransform;
        }

        public void OnPointerDown(PointerEventData e) => Tapped?.Invoke();

        /// <summary>붉은 경고 띠를 띄운다</summary>
        public void Warn()
        {
            Open(Stage.Warn);
            flash.color = new Color(1f, 0.9f, 0.8f, 0.5f);
        }

        /// <summary>경고 띠를 거두고 보스의 이름을 띄운다</summary>
        public void Name(string nickname, string bossLabel)
        {
            subtitle.text = nickname;
            bossName.text = bossLabel;
            Open(Stage.Name);
        }

        void Open(Stage next)
        {
            stage = next;
            time = 0f;
            fade = 0f;
            gameObject.SetActive(true);
            group.blocksRaycasts = true;
            Draw();
        }

        public void Hide()
        {
            fade = Mathf.Max(fade, 0.001f);
            group.blocksRaycasts = false;
        }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            time += dt;
            if (fade > 0f) fade += dt / 0.22f;
            if (fade >= 1f) { stage = Stage.Off; gameObject.SetActive(false); return; }
            Draw();
        }

        void Draw()
        {
            group.alpha = 1f - Mathf.Clamp01(fade);
            flash.color = Gfx.WithAlpha(flash.color, Mathf.Max(0f, flash.color.a - Time.unscaledDeltaTime * 3f));
            bool warning = stage == Stage.Warn;
            float pulse = 0.5f + 0.5f * Mathf.Sin(time * 11f);
            glow.color = new Color(0.72f, 0.16f, 0.1f, warning ? Mathf.Lerp(0.45f, 0.95f, pulse) : 0.35f * Mathf.Clamp01(1f - time * 0.5f));

            // 경고: 띠가 양옆에서 들어오고, 화살표가 서로 엇갈려 흐르고, 글자가 꽂힌다
            float open = Mathf.Clamp01(time / 0.16f), shut = warning ? Mathf.Clamp01((time - 0.95f) / 0.16f) : 1f;
            warnGroup.alpha = warning ? open * (1f - shut) : 0f;
            warn.localScale = new Vector3(1f, Mathf.Lerp(0.2f, 1f, open) * (1f - 0.8f * shut), 1f);
            upper.anchoredPosition = new Vector2(Mathf.Lerp(-500f, 0f, open), 150f);
            lower.anchoredPosition = new Vector2(Mathf.Lerp(500f, 0f, open), -150f);
            for (int i = 0; i < chevrons.Length; i++)
            {
                bool second = i >= Chevrons;
                float x = Mathf.Repeat((i % Chevrons) * Gap + time * 260f, Chevrons * Gap) - Chevrons * Gap * 0.5f;
                chevrons[i].anchoredPosition = new Vector2(second ? -x : x, 0f);
            }
            float t = Mathf.Clamp01(time / 0.24f), s = Mathf.Lerp(1.7f, 1f, 1f - (1f - t) * (1f - t)) + 0.03f * pulse * t;
            title.localScale = new Vector3(s, s, 1f);

            // 이름: 크게 떴다가 제자리에 꽂힌다
            float n = stage == Stage.Name ? Mathf.Clamp01(time / 0.22f) : 0f, z = Mathf.Lerp(1.6f, 1f, 1f - (1f - n) * (1f - n));
            nameGroup.alpha = n;
            nameRoot.localScale = new Vector3(z, z, 1f);
            subtitle.rectTransform.anchoredPosition = new Vector2(Mathf.Lerp(-120f, 0f, Mathf.Clamp01((time - 0.1f) / 0.25f)), 72f);
            skip.color = Gfx.WithAlpha(skip.color, warning ? Mathf.Clamp01((time - 0.45f) * 4f) * 0.9f : 0.9f);
        }
    }
}
