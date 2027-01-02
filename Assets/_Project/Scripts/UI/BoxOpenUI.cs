using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 산 상자를 직접 여는 화면. 상자가 떨어져 떠오른 뒤, 누를 때까지 들썩이며 뚜껑 틈으로 빛을 흘린다.
    /// 누르면 빛이 가장 낮은 등급의 색에서 실제로 나온 등급의 색까지 한 단계씩 차오르다 터지고 물건이 튀어나온다.
    /// 물건은 값을 치를 때 이미 정해져 저장되어 있어서, 도중에 앱을 꺼도 사라지지 않고 누르는 시점도 결과를 바꾸지 않는다.
    /// </summary>
    public class BoxOpenUI : MonoBehaviour
    {
        enum Phase { Arrive, Wait, Charge, Open }

        const float BoxWidth = 580f, Ground = -430f, Hover = 74f, ItemY = 330f;
        const float FallTime = 0.34f, ArriveTime = 0.66f;
        const float TeaseEvery = 1.35f, TeaseStart = 0.5f;          // 들썩이는 간격. 세 번째마다 크게 열릴락 말락 한다
        const float ChargeLead = 0.38f, ChargeStep = 0.44f, ChargeTail = 0.42f;
        static readonly Color Warm = UiColor.Rgb(0xffdf9a);

        GameDatabase db;
        RectTransform root, content, box, item, hint;
        Image back, dark, raysA, raysB, glow, shadow, ring, pulse, face, leak, flash;
        Text title, stamp, itemName, effect;
        RectTransform badge;
        UiSparks embers, stars;
        Sprite closed, ajar, open;
        ItemStack prize;
        Phase phase;
        Color light;
        float clock, t, emitTimer, tickTimer, pulseTime, shake, closedMargin;
        int steps, stage, bursts;
        bool landed, leaking, named, ready;
        Grade first;

        public bool IsOpen => root != null && root.gameObject.activeSelf;

        public static BoxOpenUI Create(Transform canvas, GameDatabase database)
        {
            Image cover = UIFactory.Image("BoxOpenUI", canvas, null, UiColor.Night, false, true);
            UIFactory.Stretch(cover.rectTransform);
            Mist.Add(cover, 0.26f);
            var ui = cover.gameObject.AddComponent<BoxOpenUI>();
            ui.db = database;
            ui.back = cover;
            ui.root = cover.rectTransform;
            var button = cover.gameObject.AddComponent<Button>();
            button.transition = Selectable.Transition.None;
            button.onClick.AddListener(ui.Tap);
            ui.Build();
            ui.root.gameObject.SetActive(false);
            return ui;
        }

        void Build()
        {
            dark = UIFactory.Image("Dark", root, db.ui.vignette, Color.clear);
            UIFactory.Stretch(dark.rectTransform);
            content = UIFactory.Rect("Content", root);
            UIFactory.Stretch(content);
            raysA = Picture("RaysA", db.ui.rays, 1700f, 1700f);
            raysB = Picture("RaysB", db.ui.rays, 1300f, 1300f);
            glow = Picture("Glow", db.softCircle, 1100f, 1100f);
            shadow = Picture("Shadow", db.softCircle, 520f, 96f);
            ring = Picture("TapRing", db.ring, 600f, 600f);
            box = UIFactory.Rect("Box", content);
            face = UIFactory.Image("Face", box, null, Color.white);
            leak = UIFactory.Image("Leak", box, db.softCircle, Color.clear);
            UIFactory.Center(leak.rectTransform, 0f, 200f, 640f, 230f);
            pulse = Picture("Pulse", db.ring, 600f, 600f);
            embers = UiSparks.Create("Embers", content, db.fx.ember, true);
            item = UIFactory.Rect("Item", content);
            stars = UiSparks.Create("Stars", content, db.fx.star, false);
            itemName = UIFactory.Label("Name", content, "", 70, UiColor.Paper);
            UIFactory.Center(itemName.rectTransform, 0f, ItemY - 248f, 960f, 84f);
            effect = UIFactory.Label("Effect", content, "", 46, UiColor.MenuOn);
            UIFactory.Center(effect.rectTransform, 0f, ItemY - 322f, 960f, 60f);
            UIFactory.Pill("New", content, "새로 얻었어요", 38, UiColor.Badge, UiColor.Paper, out Image tag);
            badge = tag.rectTransform;
            badge.anchoredPosition = new Vector2(0f, ItemY + 222f);
            flash = UIFactory.Image("Flash", root, null, Color.clear);
            UIFactory.Stretch(flash.rectTransform);
            title = UIFactory.Label("Title", content, "", 108, UiColor.MenuOn).Bold();
            UIFactory.Center(title.rectTransform, 0f, 660f, 1040f, 150f);
            stamp = UIFactory.Label("Grade", content, "", 168, Color.white).Bold();
            UIFactory.Center(stamp.rectTransform, 0f, 720f, 1040f, 210f);
            hint = UIFactory.Label("Hint", content, "", 66, UiColor.Paper).rectTransform;
            UIFactory.Center(hint, 0f, -720f, 900f, 90f);
        }

        Image Picture(string name, Sprite sprite, float w, float h)
        {
            Image image = UIFactory.Image(name, content, sprite, Color.clear);
            UIFactory.Center(image.rectTransform, 0f, 0f, w, h);
            return image;
        }

        /// <param name="lowest">이 상자에서 나올 수 있는 가장 낮은 등급. 빛이 여기서부터 차오른다</param>
        public void Show(string titleText, ItemStack what, bool element, BoxTier tier, Grade lowest)
        {
            prize = what;
            first = lowest;
            steps = Mathf.Max(0, (int)what.grade - (int)lowest);
            closed = db.Box(element, tier, false);
            ajar = db.BoxAjar(element, tier);
            open = db.Box(element, tier, true);
            closedMargin = tier == BoxTier.Royal ? 48f : 57f;
            title.text = titleText;
            clock = emitTimer = tickTimer = shake = 0f;
            pulseTime = -1f;
            stage = bursts = 0;
            landed = leaking = named = ready = false;
            light = Warm;
            BuildItem();
            SetFace(closed, closedMargin);
            embers.Clear();
            stars.Clear();
            title.gameObject.SetActive(true);
            foreach (Graphic g in new Graphic[] { dark, raysA, raysB, glow, ring, pulse, leak, flash }) g.color = Color.clear;
            hint.gameObject.SetActive(false);
            Enter(Phase.Arrive);
            root.gameObject.SetActive(true);
            root.SetAsLastSibling();
            PopIn.Play(title, FallTime, 0.3f, 0.5f);      // 상자가 글자 뒤로 떨어져 보이지 않게, 내려앉은 뒤에 뜬다
            Animate();
        }

        void BuildItem()
        {
            for (int i = item.childCount - 1; i >= 0; i--) Destroy(item.GetChild(i).gameObject);
            UIFactory.Center(item, 0f, 0f, 340f, 340f);
            Image icon = ItemTile.Create(item, db, prize, 340f);
            UIFactory.Center(icon.rectTransform, 0f, 0f, 340f, 340f);
            GrowthSettings s = db.config.growth;
            bool plain = prize.IsElement && s.ElementDamage(prize.grade) <= 0f;
            itemName.text = prize.Name;
            effect.text = plain ? s.mergeCount + "개를 모으면 등급이 올라요" : prize.Effect(s, prize.grade);
            stamp.text = GradeInfo.Name(prize.grade) + "!";
            stamp.color = Color.Lerp(GradeInfo.ColorOf(prize.grade), Color.white, prize.grade == Grade.Normal ? 0.45f : 0.22f);
            item.gameObject.SetActive(false);
            itemName.gameObject.SetActive(false);
            effect.gameObject.SetActive(false);
            stamp.gameObject.SetActive(false);
            badge.gameObject.SetActive(false);
        }

        /// <summary>상자 그림을 바꾼다. 그림마다 아래 여백이 달라서 바닥에 닿는 줄을 회전축으로 삼아 맞춘다</summary>
        void SetFace(Sprite sprite, float margin)
        {
            if (sprite == null || face.sprite == sprite) return;
            face.sprite = sprite;
            RectTransform rt = face.rectTransform;
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
            rt.pivot = new Vector2(0.5f, margin / sprite.rect.height);
            rt.sizeDelta = new Vector2(BoxWidth, BoxWidth * sprite.rect.height / sprite.rect.width);
            rt.anchoredPosition = Vector2.zero;
        }

        void Enter(Phase next)
        {
            phase = next;
            t = 0f;
        }

        /// <summary>화면을 누르거나 뒤로 가기를 눌렀을 때: 기다리는 상자는 열고, 차오르는 중이면 바로 터뜨리고, 다 나왔으면 닫는다</summary>
        public void Tap()
        {
            if (!IsOpen) return;
            if (phase == Phase.Wait) StartCharge();
            else if (phase == Phase.Charge && t > 0.25f) Burst();
            else if (phase == Phase.Open && ready)
            {
                root.gameObject.SetActive(false);
                Sound.Play(Sfx.Pick);
            }
        }

        void StartCharge()
        {
            Enter(Phase.Charge);
            stage = 0;
            tickTimer = 0f;
            light = LightOf(first);
            hint.gameObject.SetActive(false);
            SetFace(ajar, closedMargin);
            Pulse();
            Sound.Play(Sfx.Magnet);
        }

        static Color LightOf(Grade g) => g == Grade.Normal ? UiColor.Rgb(0xfff0cf) : Color.Lerp(GradeInfo.ColorOf(g), Color.white, 0.25f);

        void Burst()
        {
            Enter(Phase.Open);
            light = LightOf(prize.grade);
            SetFace(open, 12f);
            title.gameObject.SetActive(false);
            item.gameObject.SetActive(true);
            shake = 20f + 8f * (int)prize.grade;
            Pulse();
            Scatter(new Vector2(0f, Ground + 260f), 26 + 16 * (int)prize.grade, 900f + 160f * (int)prize.grade);
            Sound.Play(prize.grade >= Grade.Unique ? Sfx.Win : prize.grade > Grade.Normal ? Sfx.Rare : Sfx.Pick);
            if (prize.grade >= Grade.Hero) Sound.Play(Sfx.Ultimate);
        }

        void Pulse()
        {
            pulseTime = 0f;
            pulse.rectTransform.anchoredPosition = new Vector2(0f, Ground + Hover + 190f);
        }

        void Scatter(Vector2 at, int count, float speed)
        {
            Color bright = Color.Lerp(light, Color.white, 0.6f);
            embers.Burst(at, count, speed * 0.35f, speed, 16f, 44f, 1.1f, light, bright, 1.6f, -900f);
            stars.Burst(at, count / 2, speed * 0.3f, speed * 0.85f, 40f, 110f, 0.9f, bright, Color.white, 2.4f, -260f);
        }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            clock += dt;
            t += dt;
            shake = Mathf.MoveTowards(shake, 0f, dt * 90f);
            if (pulseTime >= 0f) pulseTime += dt;
            switch (phase)
            {
                case Phase.Arrive: Arrive(); break;
                case Phase.Wait: Wait(dt); break;
                case Phase.Charge: Charge(dt); break;
                default: Opened(dt); break;
            }
            Animate();
        }

        void Arrive()
        {
            if (!landed && t >= FallTime)
            {
                landed = true;
                shake = 22f;
                Sound.Play(Sfx.Block, 0.75f);
                for (int i = 0; i < 18; i++)
                {
                    float side = i % 2 == 0 ? 1f : -1f;
                    embers.Emit(new Vector2(side * Random.Range(120f, 250f), Ground), new Vector2(side * Random.Range(200f, 620f), Random.Range(60f, 300f)),
                        Random.Range(14f, 34f), Random.Range(0.35f, 0.7f), UiColor.Alpha(UiColor.Paper, 0.7f), 3f, -500f);
                }
            }
            if (t < ArriveTime) return;
            Enter(Phase.Wait);
            hint.GetComponent<Text>().text = "눌러서 열기";
            hint.gameObject.SetActive(true);
            PopIn.Play(hint, 0.15f, 0.3f, 0.6f);
        }

        /// <summary>지금 들썩이는 세기 (0이면 가만히 떠 있다)</summary>
        float Tease(out bool big)
        {
            int n = Mathf.FloorToInt(t / TeaseEvery);
            big = n % 3 == 2;
            float u = (t - n * TeaseEvery - TeaseStart) / (big ? 0.72f : 0.36f);
            return u > 0f && u < 1f ? Mathf.Sin(u * Mathf.PI) : 0f;
        }

        void Wait(float dt)
        {
            float power = Tease(out bool big);
            bool wide = power > (big ? 0.3f : 0.6f);
            if (wide != leaking)
            {
                leaking = wide;
                SetFace(wide ? ajar : closed, closedMargin);
                if (wide)
                {
                    Sound.Play(Sfx.Hit, big ? 0.7f : 0.9f);
                    Vector2 seam = new Vector2(0f, Ground + Hover + 200f);
                    for (int i = 0; i < (big ? 22 : 8); i++)
                        embers.Emit(seam + new Vector2(Random.Range(-230f, 230f), 0f), new Vector2(Random.Range(-320f, 320f), Random.Range(160f, big ? 760f : 460f)),
                            Random.Range(20f, 48f), Random.Range(0.5f, 1f), Warm, 1.2f, -520f);
                    if (big) stars.Burst(seam, 7, 200f, 620f, 46f, 96f, 0.7f, Warm, Color.white, 2f, 0f);
                }
                else
                {
                    shake = big ? 12f : 5f;       // 뚜껑이 도로 닫히는 충격
                    Sound.Play(Sfx.Block, big ? 0.9f : 1.25f);
                }
            }
            // 둘레에서 천천히 떠오르는 불티
            emitTimer -= dt;
            if (emitTimer > 0f) return;
            emitTimer = 0.11f;
            embers.Emit(new Vector2(Random.Range(-420f, 420f), Ground + Random.Range(-60f, 220f)), new Vector2(Random.Range(-20f, 20f), Random.Range(70f, 190f)),
                Random.Range(12f, 30f), Random.Range(1.4f, 2.4f), UiColor.Alpha(Warm, 0.75f));
        }

        float ChargeTime => ChargeLead + steps * ChargeStep + ChargeTail;

        void Charge(float dt)
        {
            float p = t / ChargeTime;
            int now = Mathf.Clamp(Mathf.FloorToInt((t - ChargeLead) / ChargeStep) + 1, 0, steps);
            if (now > stage)
            {
                stage = now;
                light = LightOf((Grade)((int)first + stage));
                shake = 14f + 6f * stage;
                Pulse();
                Vector2 seam = new Vector2(0f, Ground + Hover + 200f);
                embers.Burst(seam, 16 + 6 * stage, 320f, 980f, 14f, 36f, 0.8f, light, Color.Lerp(light, Color.white, 0.6f), 1.8f, -300f);
                Sound.Play(Sfx.XpBig, 0.9f + 0.16f * stage);
            }
            tickTimer -= dt;
            if (tickTimer <= 0f)
            {
                tickTimer = Mathf.Lerp(0.12f, 0.055f, p);
                Sound.Play(Sfx.Xp, 0.8f + 0.9f * p);
            }
            // 빛이 사방에서 상자로 빨려 든다
            Vector2 heart = new Vector2(0f, Ground + Hover + 190f);
            for (emitTimer -= dt; emitTimer <= 0f; emitTimer += 0.011f)
            {
                Vector2 dir = Gfx.Dir(Random.Range(0f, 360f));
                float far = Random.Range(480f, 820f), life = Random.Range(0.32f, 0.5f);
                embers.Emit(heart + dir * far, -dir * far / life, Random.Range(16f, 40f), life, Color.Lerp(light, Color.white, Random.value * 0.6f));
            }
            if (t >= ChargeTime) Burst();
        }

        void Opened(float dt)
        {
            if (!named && t >= 0.4f)
            {
                named = true;
                foreach (Component c in new Component[] { stamp, itemName, effect }) c.gameObject.SetActive(true);
                PopIn.Play(stamp, 0f, 0.34f, 2.1f);
                PopIn.Play(itemName, 0.1f, 0.26f, 0.5f);
                PopIn.Play(effect, 0.18f, 0.26f, 0.5f);
                if (prize.isNew)
                {
                    badge.gameObject.SetActive(true);
                    PopIn.Play(badge, 0.3f, 0.3f, 0.3f);
                }
            }
            // 좋은 등급일수록 폭죽이 더 터진다
            int want = prize.grade >= Grade.Unique ? 3 : prize.grade == Grade.Legend ? 2 : prize.grade == Grade.Hero ? 1 : 0;
            if (bursts < want && t >= 0.5f + bursts * 0.38f)
            {
                float side = bursts % 2 == 0 ? -1f : 1f;
                Scatter(new Vector2(side * 330f, ItemY + 120f - 90f * bursts), 30, 820f);
                Pulse();
                pulse.rectTransform.anchoredPosition = new Vector2(0f, ItemY);
                shake = Mathf.Max(shake, 12f);
                Sound.Play(Sfx.Pop, 1f + 0.15f * bursts);
                bursts++;
            }
            if (prize.grade >= Grade.Hero)
                for (emitTimer -= dt; emitTimer <= 0f; emitTimer += prize.grade == Grade.Hero ? 0.09f : 0.045f)
                    stars.Emit(new Vector2(Random.Range(-560f, 560f), 1000f), new Vector2(Random.Range(-40f, 40f), -Random.Range(220f, 460f)),
                        Random.Range(26f, 64f), Random.Range(2.4f, 3.6f), Color.Lerp(light, Color.white, Random.value * 0.7f), 0f, 0f, Random.Range(-120f, 120f));
            if (!ready && t >= 0.95f + want * 0.25f)
            {
                ready = true;
                hint.GetComponent<Text>().text = "눌러서 계속하기";
                hint.gameObject.SetActive(true);
                PopIn.Play(hint, 0f, 0.25f, 0.7f);
            }
        }

        static float Smooth(float x)
        {
            x = Mathf.Clamp01(x);
            return x * x * (3f - 2f * x);
        }

        void Animate()
        {
            Vector2 jolt = GameSettings.Shake && shake > 0f ? Random.insideUnitCircle * shake : Vector2.zero;
            content.anchoredPosition = jolt;
            float y = 0f, sx = 1f, sy = 1f, turn = 0f, leakNow = 0f, ray = 0f;
            switch (phase)
            {
                case Phase.Arrive:
                    if (t < FallTime)
                    {
                        float k = t / FallTime;
                        y = 1500f * (1f - k * k);
                        sx = 0.93f;
                        sy = 1.1f;
                    }
                    else
                    {
                        float u = t - FallTime, bounce = Mathf.Exp(-u * 11f) * Mathf.Cos(u * 24f);
                        sy = 1f - 0.3f * bounce;
                        sx = 1f + 0.2f * bounce;
                    }
                    break;
                case Phase.Wait:
                {
                    float power = Tease(out bool big);
                    y = Hover * Smooth(t / 0.45f) + Mathf.Sin(t * 2.7f) * 13f + power * (big ? 26f : 12f);
                    turn = Mathf.Sin(clock * 57f) * (big ? 7.5f : 5f) * power;
                    sx = sy = 1f + (big ? 0.07f : 0.035f) * power;
                    leakNow = leaking ? power : 0f;
                    ray = 0.16f + (big ? 0.34f : 0.14f) * power;
                    break;
                }
                case Phase.Charge:
                {
                    float p = Mathf.Clamp01(t / ChargeTime), last = Mathf.Clamp01((t - ChargeTime + 0.13f) / 0.13f);
                    y = Hover + 20f * p;
                    turn = Mathf.Sin(clock * 71f) * (3f + 9f * p) * (1f - last);
                    sx = sy = Mathf.Lerp(1f + 0.15f * p, 0.84f, last);      // 터지기 직전에 한 번 움츠린다
                    leakNow = 0.55f + 0.45f * p;
                    ray = 0.3f + 0.5f * p;
                    break;
                }
                default:
                {
                    float bounce = Mathf.Exp(-t * 7f) * Mathf.Cos(t * 19f), settle = Smooth(t / 0.35f);
                    y = Mathf.Lerp(Hover, -46f, settle);
                    float s = Mathf.Lerp(1.12f, 0.84f, settle);
                    sx = s * (1f - 0.16f * bounce);
                    sy = s * (1f + 0.26f * bounce);
                    ray = Mathf.Lerp(1f, prize.grade == Grade.Normal ? 0.34f : 0.7f, Mathf.Clamp01(t / 0.6f));
                    float rise = PopIn.EaseOutBack(Mathf.Clamp01(t / 0.5f)), size = Mathf.LerpUnclamped(0.15f, 1f, rise);
                    item.anchoredPosition = new Vector2(0f, Mathf.LerpUnclamped(Ground + 300f, ItemY, rise) + (t > 0.5f ? Mathf.Sin((t - 0.5f) * 2.4f) * 9f : 0f));
                    item.localScale = new Vector3(size, size, 1f);
                    item.localRotation = Quaternion.Euler(0f, 0f, -38f * (1f - Mathf.Clamp01(t / 0.5f)));
                    break;
                }
            }
            box.anchoredPosition = new Vector2(0f, Ground + y);
            box.localScale = new Vector3(sx, sy, 1f);
            box.localRotation = Quaternion.Euler(0f, 0f, turn);

            float high = Mathf.Clamp01(y / 1500f), near = 1f - high;
            UIFactory.Center(shadow.rectTransform, 0f, Ground - 6f, Mathf.Lerp(560f, 240f, Mathf.Clamp01(y / 420f)) * (phase == Phase.Open ? 0.95f : 1f), 92f * near);
            shadow.color = new Color(0.03f, 0.06f, 0.07f, 0.55f * near * near);

            Vector2 center = new Vector2(0f, phase == Phase.Open ? Mathf.Lerp(Ground + 260f, ItemY, Smooth(t / 0.4f)) : Ground + Hover + 190f);
            raysA.rectTransform.anchoredPosition = raysB.rectTransform.anchoredPosition = glow.rectTransform.anchoredPosition = center;
            raysA.rectTransform.localRotation = Quaternion.Euler(0f, 0f, -clock * 14f);
            raysB.rectTransform.localRotation = Quaternion.Euler(0f, 0f, clock * 21f);
            float spread = phase == Phase.Open ? 1f + 0.25f * Mathf.Exp(-t * 5f) : 0.62f + 0.4f * ray;
            raysA.rectTransform.localScale = raysB.rectTransform.localScale = new Vector3(spread, spread, 1f);
            raysA.color = UiColor.Alpha(light, ray * 0.75f);
            raysB.color = UiColor.Alpha(Color.Lerp(light, Color.white, 0.4f), ray * 0.55f);
            glow.color = UiColor.Alpha(light, phase == Phase.Arrive ? 0f : Mathf.Clamp01(0.16f + ray * 0.5f));
            leak.color = UiColor.Alpha(Color.Lerp(light, Color.white, 0.35f), 0.8f * leakNow);
            back.color = Color.Lerp(UiColor.Night, UiColor.Alpha(light, 1f), phase == Phase.Open && prize.grade > Grade.Normal ? 0.13f : phase == Phase.Charge ? 0.06f : 0f);

            // 가장자리가 어두워질수록 상자의 빛이 도드라진다
            dark.color = new Color(0.02f, 0.05f, 0.07f, phase == Phase.Arrive ? 0.3f : phase == Phase.Wait ? 0.3f + 0.3f * leakNow : phase == Phase.Charge ? 0.45f + 0.5f * Mathf.Clamp01(t / ChargeTime) : 0.4f);
            // 누르라는 고리: 상자에서 천천히 퍼져 나간다
            float wave = phase == Phase.Wait ? Mathf.Repeat(t, TeaseEvery) / TeaseEvery : 1f;
            ring.rectTransform.anchoredPosition = center;
            ring.rectTransform.localScale = Vector3.one * Mathf.Lerp(0.7f, 1.5f, wave);
            ring.color = UiColor.Alpha(Warm, 0.5f * (1f - wave));
            float q = pulseTime < 0f ? 1f : Mathf.Clamp01(pulseTime / 0.5f), grown = 1f - (1f - q) * (1f - q);
            pulse.rectTransform.localScale = Vector3.one * Mathf.Lerp(0.4f, 2.7f, grown);
            pulse.color = UiColor.Alpha(Color.Lerp(light, Color.white, 0.3f), 0.9f * (1f - q));
            flash.color = UiColor.Rgb(0xfff6df, phase == Phase.Open ? 0.9f * Mathf.Pow(1f - Mathf.Clamp01(t / 0.45f), 2f) : 0f);
            if (phase == Phase.Wait && t > 0.6f) hint.localScale = Vector3.one * (1f + 0.045f * Mathf.Sin(clock * 5f));
        }
    }

    /// <summary>UI 위에서 튀는 불티·별. 알갱이 하나하나를 오브젝트로 만들지 않고 한 장의 메시로 그린다. 게임이 멈춰 있어도 움직인다.</summary>
    [RequireComponent(typeof(CanvasRenderer))]      // 미리 붙여 둬야 한다. 화면이 꺼지는 중에 저절로 붙으면 그려지지 않는다
    public class UiSparks : MaskableGraphic
    {
        struct Bit
        {
            public Vector2 pos, vel;
            public float size, life, age, angle, spin, drag, gravity;
            public Color color;
        }

        const int Max = 260;
        readonly Bit[] bits = new Bit[Max];
        int count;
        float stretch;      // 빠를수록 날아가는 쪽으로 길게 늘어난다 (0이면 그대로)
        Sprite sprite;

        public override Texture mainTexture => sprite != null ? sprite.texture : s_WhiteTexture;

        public static UiSparks Create(string name, Transform parent, Sprite sprite, bool streaks)
        {
            RectTransform rt = UIFactory.Rect(name, parent);
            UIFactory.Stretch(rt);
            var sparks = rt.gameObject.AddComponent<UiSparks>();
            sparks.sprite = sprite;
            sparks.raycastTarget = false;
            sparks.stretch = streaks ? 0.0028f : 0f;
            return sparks;
        }

        public void Clear()
        {
            count = 0;
            SetVerticesDirty();
        }

        /// <param name="pos">화면 가운데를 원점으로 한 자리</param>
        public void Emit(Vector2 pos, Vector2 vel, float size, float life, Color color, float drag = 0f, float gravity = 0f, float spin = 0f)
        {
            if (count >= Max) return;
            bits[count++] = new Bit { pos = pos, vel = vel, size = size, life = life, color = color, drag = drag, gravity = gravity, spin = spin, angle = spin == 0f ? 0f : Random.Range(0f, 360f) };
        }

        public void Burst(Vector2 pos, int number, float speedMin, float speedMax, float sizeMin, float sizeMax, float life, Color a, Color b, float drag, float gravity)
        {
            for (int i = 0; i < number; i++)
            {
                Vector2 dir = Gfx.Dir(Random.Range(0f, 360f));
                Emit(pos + dir * 30f, dir * Random.Range(speedMin, speedMax), Random.Range(sizeMin, sizeMax), life * Random.Range(0.6f, 1.15f), Color.Lerp(a, b, Random.value), drag, gravity);
            }
        }

        void Update()
        {
            if (count == 0) return;
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            for (int i = count - 1; i >= 0; i--)
            {
                bits[i].age += dt;
                if (bits[i].age >= bits[i].life) { bits[i] = bits[--count]; continue; }
                bits[i].vel *= Mathf.Max(0f, 1f - bits[i].drag * dt);
                bits[i].vel.y += bits[i].gravity * dt;
                bits[i].pos += bits[i].vel * dt;
                bits[i].angle += bits[i].spin * dt;
            }
            SetVerticesDirty();
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            for (int i = 0; i < count; i++)
            {
                Bit b = bits[i];
                float u = b.age / b.life, half = b.size * 0.5f * Mathf.Clamp01(u * 8f) * (1f - 0.75f * u * u);
                float speed = b.vel.magnitude, a = stretch > 0f && speed > 1f ? Mathf.Atan2(b.vel.y, b.vel.x) : b.angle * Mathf.Deg2Rad;
                Vector2 along = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * half, across = new Vector2(-along.y, along.x);
                float length = Mathf.Min(1f + speed * stretch, 6f);
                along *= length;
                across /= Mathf.Sqrt(length);      // 길어지는 만큼 가늘어져야 방울이 아니라 빛줄기로 보인다
                Color32 tint = UiColor.Alpha(b.color, b.color.a * color.a * Mathf.Clamp01((1f - u) * 3f));
                int v = vh.currentVertCount;
                vh.AddVert(b.pos - along - across, tint, new Vector2(0f, 0f));
                vh.AddVert(b.pos - along + across, tint, new Vector2(0f, 1f));
                vh.AddVert(b.pos + along + across, tint, new Vector2(1f, 1f));
                vh.AddVert(b.pos + along - across, tint, new Vector2(1f, 0f));
                vh.AddTriangle(v, v + 1, v + 2);
                vh.AddTriangle(v, v + 2, v + 3);
            }
        }
    }
}
