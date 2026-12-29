using System;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>승리·패배 결과 화면. 숫자는 0부터 빠르게 올라간다.</summary>
    public class ResultUI : MonoBehaviour
    {
        const float CountDelay = 0.45f, CountTime = 0.7f;

        RectTransform root, rays;
        Image dim, light;
        Text title, stage;
        readonly Text[] values = new Text[3];
        readonly RectTransform[] rows = new RectTransform[3];
        RectTransform panel, homeButton, againButton;
        Text againLabel;
        Image hero;
        bool won;
        float time;
        int seconds, level, kills, shown = -1;

        public static ResultUI Create(Transform canvas, GameDatabase db, Action onHome, Action onAgain)
        {
            UiArt art = db.ui;
            Image back = UIFactory.Image("ResultUI", canvas, null, UiColor.Alpha(UiColor.Scrim, 0.82f), false, true);
            UIFactory.Stretch(back.rectTransform);
            var ui = back.gameObject.AddComponent<ResultUI>();
            ui.root = back.rectTransform;
            ui.dim = back;

            ui.light = UIFactory.Image("Rays", ui.root, art.rays, Color.white);
            ui.rays = ui.light.rectTransform;
            UIFactory.Center(ui.rays, 0f, 400f, 1640f, 1640f);
            ui.title = UIFactory.Label("Title", ui.root, "", 216, Color.white);
            UIFactory.Center(ui.title.rectTransform, 0f, 420f, 1060f, 270f);
            ui.stage = UIFactory.Label("Stage", ui.root, "", 48, Color.white).Outlined(4f, UiColor.Outline, 3f);
            UIFactory.Center(ui.stage.rectTransform, 0f, 256f, 900f, 70f);

            ui.panel = UIFactory.Panel("Panel", ui.root, art.panel, 0.55f);
            UIFactory.Center(ui.panel, 0f, -30f, 820f, 410f);
            Sprite[] icons = { art.clock, art.star, art.skull };
            string[] names = { "생존 시간", "도달 레벨", "처치 수" };
            Color[] tints = { UiColor.Rgb(0x7fd4ff), UiColor.Rgb(0xffcf4a), UiColor.Rgb(0xff8f9c) };
            for (int i = 0; i < 3; i++)
            {
                Image row = UIFactory.Image("Row", ui.panel, art.inset, Color.white, true);
                ui.rows[i] = row.rectTransform;
                UIFactory.Top(row.rectTransform, 0f, 84f + i * 121f, 756f, 106f);
                Vector2 left = new Vector2(0f, 0.5f), right = new Vector2(1f, 0.5f);
                Image icon = UIFactory.Image("Icon", row.transform, icons[i], tints[i]);
                UIFactory.Place(icon.rectTransform, left, new Vector2(0.5f, 0.5f), new Vector2(64f, 0f), new Vector2(68f, 68f));
                Text name = UIFactory.Label("Name", row.transform, names[i], 42, UiColor.Soft, TextAnchor.MiddleLeft);
                UIFactory.Place(name.rectTransform, left, left, new Vector2(122f, 0f), new Vector2(340f, 64f));
                ui.values[i] = UIFactory.Label("Value", row.transform, "0", 60, Color.white, TextAnchor.MiddleRight);
                UIFactory.Place(ui.values[i].rectTransform, right, right, new Vector2(-38f, 0f), new Vector2(340f, 80f));
            }

            // 제목 위에 서 있는 주인공 (이기면 뛰고, 지면 풀이 죽는다)
            ui.hero = UIFactory.Image("Hero", ui.root, art.hero, Color.white);
            UIFactory.Center(ui.hero.rectTransform, 0f, 700f, 400f, 400f);
            ui.hero.rectTransform.SetSiblingIndex(ui.title.rectTransform.GetSiblingIndex());

            Button home = UIFactory.BigButton("Home", ui.root, "로비로", 60, out _, out _, ButtonTone.Blue);
            ui.homeButton = (RectTransform)home.transform;
            UIFactory.Center(ui.homeButton, -238f, -390f, 344f, 156f);
            home.onClick.AddListener(() => onHome());
            Button again = UIFactory.BigButton("Again", ui.root, "", 60, out _, out ui.againLabel);
            ui.againButton = (RectTransform)again.transform;
            UIFactory.Center(ui.againButton, 184f, -390f, 452f, 156f);
            again.onClick.AddListener(() => onAgain());

            ui.root.gameObject.SetActive(false);
            return ui;
        }

        public void Show(bool victory, bool hasNext, string stageName, float survived, int reachedLevel, int killCount)
        {
            title.text = victory ? "승리!" : "패배";
            title.color = UiColor.Rgb(victory ? 0xfff3b8 : 0xe9ebff);
            title.Outlined(13f, UiColor.Rgb(victory ? 0x5a2608 : 0x1f1d47), 10f).Gradient(UiColor.Rgb(victory ? 0xffb52e : 0x9aa0d8));
            light.color = victory ? UiColor.Rgb(0xffd25e, 0.42f) : UiColor.Rgb(0x8fa0ff, 0.13f);
            stage.text = stageName;
            won = victory;
            againLabel.text = hasNext ? "다음 스테이지" : "다시 도전";
            hero.color = victory ? Color.white : UiColor.Rgb(0x8d86b8);
            PopIn.Play(hero, 0f, 0.4f, 0.5f, 60f);
            seconds = Mathf.FloorToInt(survived);
            level = reachedLevel;
            kills = killCount;
            time = 0f;
            shown = -1;
            root.gameObject.SetActive(true);
            root.SetAsLastSibling();

            PopIn.Play(title, 0.05f, 0.42f, victory ? 0.2f : 0.7f);
            PopIn.Play(stage, 0.2f, 0.3f, 0.8f);
            PopIn.Play(panel, 0.22f, 0.32f, 0.88f, 60f);
            for (int i = 0; i < rows.Length; i++) PopIn.Play(rows[i], 0.34f + i * 0.09f, 0.28f, 0.92f);
            PopIn.Play(homeButton, 0.75f, 0.32f, 0.6f);
            PopIn.Play(againButton, 0.83f, 0.32f, 0.6f);
            Tick(0f);
        }

        void Update() => Tick(Time.unscaledDeltaTime);

        void Tick(float dt)
        {
            time += dt;
            dim.color = UiColor.Alpha(UiColor.Scrim, 0.82f * Mathf.Clamp01(time / 0.25f));
            rays.localRotation = Quaternion.Euler(0f, 0f, -Time.unscaledTime * 6f);
            hero.rectTransform.localRotation = Quaternion.Euler(0f, 0f, won ? 5f * Mathf.Sin(time * 5f) : 9f);
            float t = Mathf.Clamp01((time - CountDelay) / CountTime);
            int step = Mathf.RoundToInt(t * 60f);
            if (step == shown) return;
            shown = step;
            float k = 1f - (1f - t) * (1f - t);
            int s = Mathf.RoundToInt(seconds * k);
            values[0].text = (s / 60).ToString("00") + ":" + (s % 60).ToString("00");
            values[1].text = Mathf.RoundToInt(level * k).ToString();
            values[2].text = Mathf.RoundToInt(kills * k).ToString();
        }
    }
}
