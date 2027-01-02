using System;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 보상형 광고 창구. 실제 광고는 아직 연결하지 않았다.
    /// 에디터와 개발 빌드에서는 광고가 나올 자리만 잠깐 보여 주고 끝까지 본 것으로 친다. 정식 빌드에서는 광고를 연결할 때까지 아무것도 주지 않는다.
    /// </summary>
    public static class Ads
    {
        public static bool Ready => Application.isEditor || Debug.isDebugBuild;
    }

    /// <summary>광고가 들어올 자리 (시험용 화면)</summary>
    public class AdUI : MonoBehaviour
    {
        const float Length = 2.5f;

        Text count;
        Action watched;
        float left;

        public bool IsOpen => gameObject.activeSelf;

        public static AdUI Create(Transform canvas)
        {
            Image back = UIFactory.Image("AdUI", canvas, null, UiColor.Night, false, true);
            UIFactory.Stretch(back.rectTransform);
            var ui = back.gameObject.AddComponent<AdUI>();
            Image mark = UIFactory.Image("Mark", back.transform, GameManager.Db.ui.ad, UiColor.Alpha(UiColor.Paper, 0.9f));
            UIFactory.Center(mark.rectTransform, 0f, 210f, 210f, 210f);
            UIFactory.Center(UIFactory.Label("Title", back.transform, "광고가 나올 자리", 84, UiColor.MenuOn).Bold().rectTransform, 0f, 10f, 1000f, 120f);
            UIFactory.Center(UIFactory.Label("Text", back.transform, "시험용 화면이에요. 광고는 아직 연결하지 않았어요", 42, UiColor.Paper).rectTransform, 0f, -90f, 1000f, 60f);
            ui.count = UIFactory.Label("Count", back.transform, "", 60, UiColor.Paper);
            UIFactory.Center(ui.count.rectTransform, 0f, -230f, 1000f, 80f);
            back.gameObject.SetActive(false);
            return ui;
        }

        public void Show(Action onWatched)
        {
            watched = onWatched;
            left = Length;
            gameObject.SetActive(true);
            transform.SetAsLastSibling();
            Update();
        }

        void Update()
        {
            left -= Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            count.text = Mathf.CeilToInt(Mathf.Max(0f, left)) + "초 뒤에 상자가 나와요";
            if (left > 0f) return;
            gameObject.SetActive(false);
            Action done = watched;
            watched = null;
            done?.Invoke();
        }
    }
}
