using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>큰 버튼의 색 (금색 = 주 버튼, 파랑 = 보조, 빨강 = 그만두기)</summary>
    public enum ButtonTone { Gold, Blue, Red }

    /// <summary>화면 전체가 함께 쓰는 색. 여기만 바꾸면 모든 화면이 같이 바뀐다.</summary>
    public static class UiColor
    {
        public static readonly Color Scrim = Rgb(0x140c2e);        // 화면을 어둡게 덮는 색
        public static readonly Color Outline = Rgb(0x2b1a3f);      // 글자 외곽선
        public static readonly Color Dim = Rgb(0xa9a3dc);          // 보조 글자
        public static readonly Color Soft = Rgb(0xd2cdf7);         // 안내 글자
        public static readonly Color Gold = Rgb(0xffe08a);         // 강조 숫자·제목
        public static readonly Color GoldDeep = Rgb(0xffb02e);     // 금색 이름표·배지
        public static readonly Color Combo = Rgb(0xffc45c);        // 조합 설명
        public static readonly Color OnGold = Rgb(0x3a1c06);       // 금색 위에 쓰는 글자
        public static readonly Color GoldOutline = Rgb(0x6a2c0a);  // 금색 글자의 외곽선
        public static readonly Color ButtonOutline = Rgb(0x9a4a0c);
        public static readonly Color Frame = Rgb(0x7a74cf);        // 평범한 칸 테두리
        public static readonly Color FrameGold = Rgb(0xffcf4a);    // 장착한 칸 테두리
        public static readonly Color Ink = Rgb(0x33235c);          // 밝은 카드 위 글자
        public static readonly Color InkDim = Rgb(0x75657f);
        public static readonly Color Badge = Rgb(0xff4f6d);        // '신규' 이름표
        public static readonly Color Night = Rgb(0x2b1a3f);        // 어두운 배지 바탕

        public static Color Rgb(int hex, float alpha = 1f)
        {
            return new Color(((hex >> 16) & 255) / 255f, ((hex >> 8) & 255) / 255f, (hex & 255) / 255f, alpha);
        }

        public static Color Alpha(Color c, float a) => new Color(c.r, c.g, c.b, a);
    }

    /// <summary>
    /// UI를 코드로 조립하는 공용 함수. 위치는 1080x1920 기준 화면 단위로 준다.
    /// 글꼴은 GameDatabase.font(주아체)를 쓰고, 없을 때만 OS 글꼴로 대신한다.
    /// </summary>
    public static class UIFactory
    {
        public const float RefWidth = 1080f;
        public const float RefHeight = 1920f;

        static readonly Vector2 Middle = new Vector2(0.5f, 0.5f);
        static Font fallback;

        public static Font Font
        {
            get
            {
                GameDatabase db = GameManager.Db;
                if (db != null && db.font != null) return db.font;
                if (fallback != null) return fallback;
                try
                {
                    fallback = Font.CreateDynamicFontFromOSFont(
                        new[] { "Malgun Gothic", "Noto Sans CJK KR", "NotoSansCJK-Regular", "Apple SD Gothic Neo", "NanumGothic", "Roboto", "Arial" }, 32);
                }
                catch (System.Exception) { fallback = null; }
                if (fallback == null) fallback = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
                return fallback;
            }
        }

        public static Canvas CreateCanvas(string name, int sortingOrder)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var canvas = go.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = sortingOrder;
            var scaler = go.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(RefWidth, RefHeight);
            // 화면이 더 길거나 넓어도 1080x1920은 항상 다 들어간다 (긴 폰에서 패널 양옆이 잘리지 않게)
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;
            go.AddComponent<GraphicRaycaster>();
            return canvas;
        }

        public static void EnsureEventSystem()
        {
            if (EventSystem.current != null) return;
            var go = new GameObject("EventSystem");
            go.AddComponent<EventSystem>();
            go.AddComponent<InputSystemUIInputModule>();
        }

        // ------------------------------------------------------------------ 배치

        public static RectTransform Rect(string name, Transform parent)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            return rt;
        }

        /// <summary>부모를 가득 채운다 (여백 지정, 음수면 밖으로 넓어진다)</summary>
        public static void Stretch(RectTransform rt, float left = 0f, float top = 0f, float right = 0f, float bottom = 0f)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = new Vector2(left, bottom);
            rt.offsetMax = new Vector2(-right, -top);
        }

        /// <summary>한 점 앵커에 고정 크기로 배치</summary>
        public static void Place(RectTransform rt, Vector2 anchor, Vector2 pivot, Vector2 position, Vector2 size)
        {
            rt.anchorMin = anchor;
            rt.anchorMax = anchor;
            rt.pivot = pivot;
            rt.anchoredPosition = position;
            rt.sizeDelta = size;
        }

        /// <summary>위쪽 가장자리 기준. x는 가운데에서, y는 위에서부터 잰 중심 위치</summary>
        public static void Top(RectTransform rt, float x, float y, float width, float height) =>
            Place(rt, new Vector2(0.5f, 1f), Middle, new Vector2(x, -y), new Vector2(width, height));

        /// <summary>아래쪽 가장자리 기준. x는 가운데에서, y는 아래에서부터 잰 중심 위치</summary>
        public static void Bottom(RectTransform rt, float x, float y, float width, float height) =>
            Place(rt, new Vector2(0.5f, 0f), Middle, new Vector2(x, y), new Vector2(width, height));

        public static void Center(RectTransform rt, float x, float y, float width, float height) =>
            Place(rt, Middle, Middle, new Vector2(x, y), new Vector2(width, height));

        /// <summary>왼쪽 위 모서리에서 잰 중심 위치 (판 안쪽 배치용)</summary>
        public static void Corner(RectTransform rt, float x, float y, float width, float height) =>
            Place(rt, new Vector2(0f, 1f), Middle, new Vector2(x, -y), new Vector2(width, height));

        // ------------------------------------------------------------------ 그림

        public static Image Image(string name, Transform parent, Sprite sprite, Color color, bool sliced = false, bool raycast = false)
        {
            RectTransform rt = Rect(name, parent);
            var img = rt.gameObject.AddComponent<Image>();
            img.sprite = sprite;
            img.color = color;
            img.raycastTarget = raycast;
            if (sliced && sprite != null) img.type = UnityEngine.UI.Image.Type.Sliced;
            return img;
        }

        /// <summary>그림자가 깔린 판. 내용은 돌려준 RectTransform 아래에 넣는다.</summary>
        public static RectTransform Panel(string name, Transform parent, Sprite sprite, float shadow = 0.5f, bool raycast = false)
        {
            RectTransform root = Rect(name, parent);
            if (shadow > 0f)
            {
                Image shade = Image("Shadow", root, GameManager.Db.ui.shadow, UiColor.Alpha(Color.white, shadow), true);
                Stretch(shade.rectTransform, -40f, -32f, -40f, -48f);
            }
            Image face = Image("Face", root, sprite, Color.white, true, raycast);
            Stretch(face.rectTransform);
            return root;
        }

        /// <summary>둥근 바탕에 기호를 얹은 배지</summary>
        public static Image Disc(string name, Transform parent, float size, Color fill, Color line, Sprite glyph = null, float glyphSize = 0f)
        {
            UiArt ui = GameManager.Db.ui;
            Image back = Image(name, parent, ui.disc, fill);
            back.rectTransform.sizeDelta = new Vector2(size, size);
            if (line.a > 0f) Stretch(Image("Line", back.transform, ui.discLine, line).rectTransform);
            if (glyph != null) Center(Image("Glyph", back.transform, glyph, Color.white).rectTransform, 0f, 0f, glyphSize, glyphSize);
            return back;
        }

        // ------------------------------------------------------------------ 글자

        public static Text Label(string name, Transform parent, string content, int size, Color color, TextAnchor anchor = TextAnchor.MiddleCenter)
        {
            RectTransform rt = Rect(name, parent);
            var text = rt.gameObject.AddComponent<Text>();
            text.font = Font;
            text.text = content;
            text.fontSize = size;
            text.color = color;
            text.alignment = anchor;
            text.raycastTarget = false;
            text.horizontalOverflow = HorizontalWrapMode.Wrap;
            text.verticalOverflow = VerticalWrapMode.Overflow;
            return text;
        }

        /// <summary>게임 글꼴에 없는 기호를 있는 글자로 바꾼다 (데이터에 적힌 설명용)</summary>
        public static string Clean(string s) => string.IsNullOrEmpty(s) ? s : s.Replace("·", ", ").Replace("→", ">");

        /// <summary>둥근 외곽선과 아래 그림자를 두른다 (그림 위에 놓이는 글자용)</summary>
        public static Text Outlined(this Text text, float width, Color color, float drop = 0f)
        {
            Effect(text).Set(width, color, drop);
            return text;
        }

        /// <summary>위는 글자색, 아래는 이 색이 되는 세로 그라데이션 (한 줄 제목용)</summary>
        public static Text Gradient(this Text text, Color bottom)
        {
            Effect(text).SetGradient(bottom);
            return text;
        }

        static TextOutline Effect(Text text)
        {
            var fx = text.GetComponent<TextOutline>();
            return fx != null ? fx : text.gameObject.AddComponent<TextOutline>();
        }

        /// <summary>상자보다 길면 글자를 줄여 넣는다</summary>
        public static Text Fit(this Text text, int minSize)
        {
            text.resizeTextForBestFit = true;
            text.resizeTextMinSize = minSize;
            text.resizeTextMaxSize = text.fontSize;
            return text;
        }

        /// <summary>색을 입힌 작은 이름표. 글자 길이에 맞춰 폭이 정해진다.</summary>
        public static Text Pill(string name, Transform parent, string content, int size, Color tint, Color textColor, out Image back)
        {
            back = Image(name, parent, GameManager.Db.ui.pill, tint, true);
            Text text = Label("Text", back.transform, content, size, textColor);
            text.horizontalOverflow = HorizontalWrapMode.Overflow;
            Stretch(text.rectTransform);
            FitPill(text, back);
            return text;
        }

        /// <summary>이름표의 글자를 바꾼 뒤 폭을 다시 맞춘다</summary>
        public static void FitPill(Text text, Image back)
        {
            back.rectTransform.sizeDelta = new Vector2(Mathf.Ceil(text.preferredWidth + text.fontSize * 1.5f), Mathf.Ceil(text.fontSize * 1.66f));
        }

        // ------------------------------------------------------------------ 버튼

        public static Button Button(string name, Transform parent, Sprite sprite, Color color, out Image background)
        {
            background = Image(name, parent, sprite, color, true, true);
            return MakeButton(background.gameObject, background);
        }

        /// <summary>이미 만든 판을 누를 수 있게 한다. 누르면 살짝 눌렸다가 되튄다.</summary>
        public static Button MakeButton(GameObject go, Graphic target)
        {
            var button = go.AddComponent<Button>();
            button.targetGraphic = target;
            ColorBlock colors = button.colors;
            colors.normalColor = Color.white;
            colors.highlightedColor = Color.white;
            colors.pressedColor = new Color(0.86f, 0.86f, 0.9f, 1f);
            colors.selectedColor = Color.white;
            colors.disabledColor = Color.white;
            colors.fadeDuration = 0.05f;
            button.colors = colors;
            var nav = button.navigation;
            nav.mode = Navigation.Mode.None;
            button.navigation = nav;
            var press = go.AddComponent<ButtonPress>();
            button.onClick.AddListener(() => Sound.Play(press.ClickSound));
            return button;
        }

        /// <summary>화면의 주 버튼: 그림자 + 두꺼운 판 + 큰 글자</summary>
        public static Button BigButton(string name, Transform parent, string content, int size, out Image face, out Text label, ButtonTone tone = ButtonTone.Gold)
        {
            UiArt ui = GameManager.Db.ui;
            RectTransform root = Panel(name, parent, tone == ButtonTone.Blue ? ui.buttonBlue : tone == ButtonTone.Red ? ui.buttonRed : ui.button, 0.5f, true);
            Color edge = tone == ButtonTone.Blue ? UiColor.Rgb(0x1a4a9c) : tone == ButtonTone.Red ? UiColor.Rgb(0x8c2038) : UiColor.ButtonOutline;
            face = root.Find("Face").GetComponent<Image>();
            label = Label("Label", root, content, size, Color.white).Outlined(size * 0.09f, edge, size * 0.06f);
            Stretch(label.rectTransform, 0f, 0f, 0f, size * 0.1f);
            return MakeButton(root.gameObject, face);
        }

        /// <summary>노치·홈 인디케이터를 피하도록 Screen.safeArea에 맞춘 영역</summary>
        public static RectTransform SafeArea(Transform parent)
        {
            RectTransform rt = Rect("SafeArea", parent);
            Rect safe = Screen.safeArea;
            float w = Mathf.Max(1, Screen.width), h = Mathf.Max(1, Screen.height);
            rt.anchorMin = new Vector2(safe.xMin / w, safe.yMin / h);
            rt.anchorMax = new Vector2(safe.xMax / w, safe.yMax / h);
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;
            return rt;
        }
    }
}
