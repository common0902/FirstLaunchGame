using System;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>승리·패배 결과 화면</summary>
    public class ResultUI : MonoBehaviour
    {
        RectTransform root;
        Text title, stats;
        Image ribbon;

        public static ResultUI Create(Transform canvas, GameDatabase db, Action onRestart)
        {
            Image back = UIFactory.Image("ResultUI", canvas, null, new Color(0.04f, 0.03f, 0.1f, 0.8f), false, true);
            UIFactory.Stretch(back.rectTransform);
            var ui = back.gameObject.AddComponent<ResultUI>();
            ui.root = back.rectTransform;

            Image panel = UIFactory.Image("Panel", ui.root, db.ui.panel, Color.white, true);
            UIFactory.Place(panel.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 60f), new Vector2(840f, 520f));

            ui.title = UIFactory.Ribbon("Title", ui.root, "", 84, 900f, out ui.ribbon);
            UIFactory.Place(ui.ribbon.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 330f), new Vector2(900f, 164f));
            ui.stats = UIFactory.Label("Stats", panel.transform, "", 46, UIFactory.Ink, TextAnchor.MiddleCenter, FontStyle.Bold);
            ui.stats.lineSpacing = 1.35f;
            UIFactory.Stretch(ui.stats.rectTransform, 40f, 70f, 40f, 30f);

            Button button = UIFactory.Button("Restart", ui.root, db.ui.button, Color.white, out Image bg);
            UIFactory.Place(bg.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, -320f), new Vector2(560f, 160f));
            Text label = UIFactory.Label("Label", bg.transform, "로비로", 60, Color.white, TextAnchor.MiddleCenter, FontStyle.Bold, true);
            UIFactory.Stretch(label.rectTransform, 0f, 0f, 0f, 12f);
            button.onClick.AddListener(() => onRestart());

            ui.root.gameObject.SetActive(false);
            return ui;
        }

        public void Show(bool victory, float seconds, int level, int kills)
        {
            title.text = victory ? "승리!" : "패배";
            title.color = victory ? new Color(1f, 0.88f, 0.4f) : new Color(1f, 0.45f, 0.45f);
            int s = Mathf.FloorToInt(seconds);
            stats.text = "생존 시간  " + (s / 60).ToString("00") + ":" + (s % 60).ToString("00") +
                         "\n도달 레벨  Lv." + level +
                         "\n처치 수  " + kills;
            root.gameObject.SetActive(true);
            root.SetAsLastSibling();
        }
    }
}
