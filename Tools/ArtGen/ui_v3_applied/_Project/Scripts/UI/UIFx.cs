using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 글자에 둥근 외곽선·아래 그림자·세로 그라데이션을 입힌다.
    /// 유니티 기본 Outline은 네 방향으로만 복사해서 굵게 하면 모서리가 갈라지므로, 원을 따라 여러 번 복사한다.
    /// </summary>
    public class TextOutline : BaseMeshEffect
    {
        float width, drop;
        Color32 outline;
        bool gradient;
        Color32 bottom;

        static readonly List<UIVertex> source = new List<UIVertex>(512);
        static readonly List<UIVertex> result = new List<UIVertex>(8192);

        public void Set(float outlineWidth, Color color, float shadowDrop)
        {
            width = outlineWidth;
            outline = color;
            drop = shadowDrop;
            if (graphic != null) graphic.SetVerticesDirty();
        }

        public void SetGradient(Color bottomColor)
        {
            gradient = true;
            bottom = bottomColor;
            if (graphic != null) graphic.SetVerticesDirty();
        }

        public override void ModifyMesh(VertexHelper vh)
        {
            if (!IsActive() || vh.currentVertCount == 0) return;
            source.Clear();
            result.Clear();
            vh.GetUIVertexStream(source);

            int steps = width >= 6f ? 16 : 10;
            if (drop > 0f) AddRing(steps, -drop);
            if (width > 0f) AddRing(steps, 0f);

            float min = float.MaxValue, max = float.MinValue;
            if (gradient)
                for (int i = 0; i < source.Count; i++)
                {
                    float y = source[i].position.y;
                    if (y < min) min = y;
                    if (y > max) max = y;
                }
            for (int i = 0; i < source.Count; i++)
            {
                UIVertex v = source[i];
                if (gradient) v.color = Color32.Lerp(bottom, v.color, Mathf.InverseLerp(min, max, v.position.y));
                result.Add(v);
            }
            vh.Clear();
            vh.AddUIVertexTriangleStream(result);
        }

        void AddRing(int steps, float dy)
        {
            if (width <= 0f) steps = 1;
            for (int s = 0; s < steps; s++)
            {
                float a = s * Mathf.PI * 2f / steps;
                float ox = Mathf.Cos(a) * width, oy = Mathf.Sin(a) * width + dy;
                for (int i = 0; i < source.Count; i++)
                {
                    UIVertex v = source[i];
                    v.position.x += ox;
                    v.position.y += oy;
                    Color32 c = outline;
                    c.a = (byte)(outline.a * v.color.a / 255);
                    v.color = c;
                    result.Add(v);
                }
            }
        }
    }

    /// <summary>누르면 살짝 작아졌다가 용수철처럼 되튀는 버튼</summary>
    public class ButtonPress : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        /// <summary>평소 크기. 숨 쉬는 연출처럼 바깥에서 바꿀 수 있다.</summary>
        public float Rest = 1f;
        /// <summary>눌렀을 때 나는 소리</summary>
        public Sfx ClickSound = Sfx.Tap;

        float scale = 1f, velocity, applied = 1f;
        bool down;

        public void OnPointerDown(PointerEventData e) => down = true;
        public void OnPointerUp(PointerEventData e) => down = false;
        public void OnPointerExit(PointerEventData e) => down = false;

        void OnDisable()
        {
            down = false;
            scale = 1f;
            velocity = 0f;
        }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 1f / 30f);
            float target = down ? 0.93f : 1f;
            velocity += ((target - scale) * 900f - velocity * 32f) * dt;
            scale += velocity * dt;
            if (!down && Mathf.Abs(scale - 1f) < 0.0005f && Mathf.Abs(velocity) < 0.01f) { scale = 1f; velocity = 0f; }
            float now = scale * Rest;
            if (Mathf.Approximately(now, applied)) return;   // 멈춰 있을 때는 다른 연출(등장 등)을 건드리지 않는다
            applied = now;
            transform.localScale = new Vector3(now, now, 1f);
        }
    }

    /// <summary>등장 연출: 잠깐 기다렸다가 작은 크기에서 튀어나오며 또렷해진다. 게임이 멈춰 있어도 움직인다.</summary>
    public class PopIn : MonoBehaviour
    {
        RectTransform rt;
        CanvasGroup group;
        Vector2 home;
        float delay, duration, from, rise, time;

        /// <param name="rise">이만큼 아래에서 올라온다 (음수면 위에서 내려온다)</param>
        public static void Play(Component target, float delay = 0f, float duration = 0.3f, float fromScale = 0.6f, float rise = 0f)
        {
            var pop = target.GetComponent<PopIn>();
            if (pop == null)
            {
                pop = target.gameObject.AddComponent<PopIn>();
                pop.rt = (RectTransform)target.transform;
                pop.group = target.GetComponent<CanvasGroup>();
                if (pop.group == null) pop.group = target.gameObject.AddComponent<CanvasGroup>();
                pop.home = pop.rt.anchoredPosition;
            }
            pop.delay = delay;
            pop.duration = Mathf.Max(0.01f, duration);
            pop.from = fromScale;
            pop.rise = rise;
            pop.time = 0f;
            pop.enabled = true;
            pop.Apply(0f);
        }

        void Update()
        {
            time += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            float t = Mathf.Clamp01((time - delay) / duration);
            Apply(t);
            if (t >= 1f) enabled = false;
        }

        void Apply(float t)
        {
            float s = Mathf.LerpUnclamped(from, 1f, EaseOutBack(t));
            rt.localScale = new Vector3(s, s, 1f);
            rt.anchoredPosition = home + new Vector2(0f, -rise * (1f - t) * (1f - t));
            group.alpha = Mathf.Clamp01(t * 2.5f);
        }

        public static float EaseOutBack(float t)
        {
            float u = t - 1f;
            return 1f + 2.7f * u * u * u + 1.7f * u * u;
        }
    }

    /// <summary>둥근 게이지. 값이 줄면 밝은 잔상이 뒤따라 줄어든다.</summary>
    public class Gauge : MonoBehaviour
    {
        RectTransform fill, trail;
        float value = 1f, shown = -1f, trailValue = 1f, hold;
        bool snapDown;

        /// <param name="snapWhenDropping">값이 확 떨어질 때 바로 맞춘다 (경험치 막대가 레벨업 때 거꾸로 흐르지 않게)</param>
        public static Gauge Create(string name, Transform parent, Color color, bool withTrail, bool snapWhenDropping = false)
        {
            UiArt ui = GameManager.Db.ui;
            Image back = UIFactory.Image(name, parent, ui.barBack, Color.white, true);
            var gauge = back.gameObject.AddComponent<Gauge>();
            gauge.snapDown = snapWhenDropping;
            RectTransform inner = UIFactory.Rect("Inner", back.transform);
            UIFactory.Stretch(inner, 5f, 5f, 5f, 5f);
            if (withTrail) gauge.trail = MakeFill("Trail", inner, new Color(1f, 0.93f, 0.8f, 0.85f));
            gauge.fill = MakeFill("Fill", inner, color);
            return gauge;
        }

        static RectTransform MakeFill(string name, Transform parent, Color color)
        {
            RectTransform rt = UIFactory.Image(name, parent, GameManager.Db.ui.barFill, color, true).rectTransform;
            UIFactory.Stretch(rt);
            return rt;
        }

        public void Set(float normalized)
        {
            float v = Mathf.Clamp01(normalized);
            if (v < value - 0.0001f) hold = 0.22f;
            if (shown < 0f || (snapDown && v < value - 0.02f)) shown = trailValue = v;
            value = v;
        }

        void LateUpdate()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            shown = Mathf.Lerp(shown, value, 1f - Mathf.Exp(-20f * dt));
            Apply(fill, shown);
            if (trail == null) return;
            hold -= dt;
            if (trailValue < shown) trailValue = shown;
            else if (hold <= 0f) trailValue = Mathf.MoveTowards(trailValue, shown, dt * 0.8f);
            Apply(trail, trailValue);
        }

        static void Apply(RectTransform rt, float v)
        {
            bool on = v > 0.004f;
            if (rt.gameObject.activeSelf != on) rt.gameObject.SetActive(on);
            if (!Mathf.Approximately(rt.anchorMax.x, v)) rt.anchorMax = new Vector2(v, 1f);
        }
    }

    /// <summary>주 버튼 위를 가끔 훑고 지나가는 빛줄기</summary>
    public class ButtonShine : MonoBehaviour
    {
        const float Period = 3.8f, Sweep = 0.75f;

        RectTransform streak;
        float half;

        /// <param name="face">버튼 판. 이 모양 밖으로는 빛이 새지 않는다.</param>
        public static ButtonShine Create(Image face, float width)
        {
            face.gameObject.AddComponent<Mask>().showMaskGraphic = true;
            Image light = UIFactory.Image("Shine", face.transform, GameManager.Db.softCircle, new Color(1f, 1f, 1f, 0.6f));
            UIFactory.Center(light.rectTransform, 0f, 0f, 150f, 640f);
            light.rectTransform.localRotation = Quaternion.Euler(0f, 0f, -24f);
            var shine = face.gameObject.AddComponent<ButtonShine>();
            shine.streak = light.rectTransform;
            shine.half = width * 0.5f + 160f;
            return shine;
        }

        void OnDisable() { if (streak != null) streak.anchoredPosition = new Vector2(-half * 2f, 0f); }

        void Update()
        {
            float t = Mathf.Repeat(Time.unscaledTime, Period) / Sweep;
            streak.anchoredPosition = new Vector2(t > 1f ? -half * 2f : Mathf.Lerp(-half, half, t), 0f);
        }
    }

    /// <summary>
    /// 화면 전환: 어두워진 순간에 할 일을 실행하고 다시 밝아진다.
    /// 씬을 다시 불러와도 남아 있어야 하므로 캔버스를 따로 둔다.
    /// </summary>
    public class ScreenFade : MonoBehaviour
    {
        const float FadeIn = 0.2f, FadeOut = 0.35f;

        static ScreenFade instance;

        CanvasGroup group;
        Action atDark;
        float time;
        bool opening;

        public static bool Busy => instance != null && instance.gameObject.activeSelf;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => instance = null;

        /// <summary>이미 전환 중이면 무시한다 (버튼을 두 번 눌러도 한 번만 실행)</summary>
        public static void Run(Action whenDark)
        {
            if (Busy) return;
            if (instance == null)
            {
                Canvas canvas = UIFactory.CreateCanvas("ScreenFade", 100);
                DontDestroyOnLoad(canvas.gameObject);
                instance = canvas.gameObject.AddComponent<ScreenFade>();
                instance.group = canvas.gameObject.AddComponent<CanvasGroup>();
                UIFactory.Stretch(UIFactory.Image("Cover", canvas.transform, null, UiColor.Rgb(0x0d0a2c), false, true).rectTransform);
            }
            instance.atDark = whenDark;
            instance.time = 0f;
            instance.opening = false;
            instance.group.alpha = 0f;
            instance.gameObject.SetActive(true);
        }

        void Update()
        {
            time += Mathf.Min(Time.unscaledDeltaTime, 0.04f);   // 씬을 불러온 직후의 긴 한 프레임에 밝아지기가 끝나 버리지 않게
            if (!opening)
            {
                group.alpha = Mathf.Clamp01(time / FadeIn);
                if (time < FadeIn + 0.03f) return;
                opening = true;
                time = 0f;
                Action action = atDark;
                atDark = null;
                action?.Invoke();
                return;
            }
            group.alpha = 1f - Mathf.Clamp01((time - 0.05f) / FadeOut);
            if (time >= FadeOut + 0.05f) gameObject.SetActive(false);
        }
    }
}
