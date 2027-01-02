using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>화면을 안개로 덮고 가운데에 뜨는 창의 기반 클래스 (일시정지·설정·확인·글꼴 정보)</summary>
    public abstract class PopupUI : MonoBehaviour
    {
        protected GameDatabase db;
        protected RectTransform root, panel;
        protected Text title;
        CanvasGroup group;
        float time;

        public bool IsOpen => root != null && root.gameObject.activeSelf;

        protected static T Make<T>(string name, Transform canvas, GameDatabase database, string titleText, float width, float height) where T : PopupUI
        {
            Image back = UIFactory.Image(name, canvas, null, UiColor.Alpha(UiColor.Scrim, 0.94f), false, true);
            UIFactory.Stretch(back.rectTransform);
            Mist.Add(back, 1f);
            T ui = back.gameObject.AddComponent<T>();
            ui.db = database;
            ui.root = back.rectTransform;
            ui.group = back.gameObject.AddComponent<CanvasGroup>();
            ui.panel = UIFactory.Panel("Panel", ui.root, database.ui.panel, 0.45f, true);
            UIFactory.Center(ui.panel, 0f, 0f, width, height);
            ui.title = UIFactory.Label("Title", ui.panel, titleText, 74, UiColor.Ink).Bold();
            UIFactory.Top(ui.title.rectTransform, 0f, 92f, width - 200f, 110f);
            ui.Build();
            ui.root.gameObject.SetActive(false);
            return ui;
        }

        protected abstract void Build();
        /// <summary>열리기 직전에 내용을 최신 상태로 맞춘다</summary>
        protected virtual void Refresh() { }
        /// <summary>뒤로 가기 버튼을 눌렀을 때</summary>
        public virtual void Back() => Close();

        protected void Open()
        {
            Refresh();
            root.gameObject.SetActive(true);
            root.SetAsLastSibling();
            time = 0f;
            group.alpha = 0f;
            PopIn.Play(panel, 0f, 0.26f, 0.82f);
        }

        public virtual void Close() => root.gameObject.SetActive(false);

        void Update()
        {
            time += Time.unscaledDeltaTime;
            group.alpha = Mathf.Clamp01(time / 0.12f);
        }

        /// <summary>오른쪽 위 모서리의 닫기 버튼</summary>
        protected void AddCloseButton()
        {
            Image disc = UIFactory.Disc("Close", panel, 96f, UiColor.Red, Color.clear, db.ui.close, 54f);
            disc.raycastTarget = true;
            UIFactory.Place(disc.rectTransform, Vector2.one, new Vector2(0.5f, 0.5f), new Vector2(-38f, -38f), new Vector2(96f, 96f));
            UIFactory.MakeButton(disc.gameObject, disc).onClick.AddListener(Back);
        }

        protected Button AddButton(string name, string label, float y, ButtonTone tone, Action onClick, float width = 600f, float x = 0f)
        {
            Button b = UIFactory.BigButton(name, panel, label, 58, out _, out _, tone);
            UIFactory.Bottom((RectTransform)b.transform, x, y, width, 142f);
            b.onClick.AddListener(() => onClick());
            return b;
        }
    }

    /// <summary>전투 중 일시정지 창. 지금까지 모은 스킬도 함께 보여 준다.</summary>
    public class PauseUI : PopupUI
    {
        GameManager gm;
        Text empty;
        RectTransform grid;
        readonly List<GameObject> cells = new List<GameObject>();
        bool bottomRow;      // 두 줄이 다 차 있는지. 한 줄뿐이면 상자 가운데에 놓는다
        Text relicText;      // 고른 유물의 설명. 전투 화면에는 띄우지 않으므로 여기서 다시 읽을 수 있다
        int relicAt;
        const float Width = 860f, Height = 1162f, BoxTop = 165f, BoxHeight = 402f, RowStep = 192f, TextHeight = 92f;
        float rowTop = 70f;

        public static PauseUI Create(Transform canvas, GameManager manager)
        {
            PauseUI ui = Make<PauseUI>("PauseUI", canvas, manager.Database, "일시정지", Width, Height);
            ui.gm = manager;
            return ui;
        }

        protected override void Build()
        {
            Image box = UIFactory.Image("Skills", panel, db.ui.inset, Color.white, true);
            grid = box.rectTransform;
            empty = UIFactory.Label("Empty", box.transform, "아직 배운 스킬이 없어요", 36, UiColor.Dim);
            UIFactory.Stretch(empty.rectTransform);
            relicText = UIFactory.Label("RelicText", box.transform, "", 31, UiColor.Ink).Fit(24);
            UIFactory.Bottom(relicText.rectTransform, 0f, TextHeight * 0.5f + 14f, 704f, 84f);
            AddButton("Continue", "계속하기", 478f, ButtonTone.Gold, () => gm.ContinueRun());
            AddButton("Settings", "설정", 312f, ButtonTone.Blue, () => gm.OpenSettings());
            AddButton("Quit", "포기하기", 146f, ButtonTone.Red, () => gm.AskQuitRun());
        }

        public void Show() => Open();

        public override void Back() => gm.ContinueRun();

        protected override void Refresh()
        {
            for (int i = 0; i < cells.Count; i++) Destroy(cells[i]);
            cells.Clear();
            SkillManager skills = gm.Player.Skills;
            IReadOnlyList<RelicKind> relics = gm.Relics.Owned;
            int lines = (skills.Actives.Count > 0 ? 1 : 0) + (skills.Passives.Count > 0 ? 1 : 0) + (relics.Count > 0 ? 1 : 0);
            bottomRow = lines > 1 || relics.Count > 0;
            // 유물이 있으면 그 줄과 설명이 들어갈 만큼 창이 길어진다
            float shift = relics.Count > 0 ? 10f : 0f, box = relics.Count > 0 ? shift * 2f + lines * RowStep + TextHeight : BoxHeight;
            rowTop = 70f + shift;
            UIFactory.Top(grid, 0f, BoxTop + box * 0.5f, 760f, box);
            UIFactory.Center(panel, 0f, 0f, Width, Height + box - BoxHeight);
            for (int i = 0; i < skills.Actives.Count; i++)
            {
                SkillBase s = skills.Actives[i];
                AddCell(0, i, skills.Actives.Count, s.Evolved && s.Data.evolutionIcon != null ? s.Data.evolutionIcon : s.Data.icon,
                    s.Evolved && !string.IsNullOrEmpty(s.Data.evolutionName) ? s.Data.evolutionName : s.Data.displayName, s.Level, s.IsFinal);
            }
            for (int i = 0; i < skills.Passives.Count; i++)
            {
                PassiveSlot p = skills.Passives[i];
                AddCell(1, i, skills.Passives.Count, p.data.icon, p.data.displayName, p.level, p.level >= p.data.maxLevel);
            }
            relicAt = relics.Count - 1;
            for (int i = 0; i < relics.Count; i++) AddRelic(lines - 1, i, relics);
            ShowRelic(relics);
            empty.enabled = cells.Count == 0;
        }

        /// <summary>유물 그림. 누르면 아래에 설명이 나온다</summary>
        void AddRelic(int row, int index, IReadOnlyList<RelicKind> relics)
        {
            Image icon = UIFactory.Image("Relic", grid, db.relicIcons[(int)relics[index]], Color.white, false, true);
            icon.preserveAspect = true;
            int perLine = relics.Count <= 5 ? relics.Count : (relics.Count + 1) / 2, line = index / perLine, here = Mathf.Min(perLine, relics.Count - line * perLine);
            bool small = relics.Count > 5;       // 정예는 다섯이라 보통은 한 줄이다. 시험용 단축키로 더 모으면 작게 두 줄로 놓는다
            float step = small ? Mathf.Min(120f, 716f / perLine) : 146f, size = small ? Mathf.Min(84f, step * 0.94f) : 118f;
            UIFactory.Top(icon.rectTransform, (index % perLine - (here - 1) * 0.5f) * step, rowTop + row * RowStep + (small ? line * 90f - 22f : 0f), size, size);
            Text name = UIFactory.Label("Name", icon.transform, RunRelics.Name(relics[index]), 26, UiColor.InkDim).Fit(17);
            UIFactory.Bottom(name.rectTransform, 0f, -35f, 142f, 32f);
            name.enabled = !small;
            UIFactory.MakeButton(icon.gameObject, icon).onClick.AddListener(() => { relicAt = index; ShowRelic(relics); });
            cells.Add(icon.gameObject);
        }

        void ShowRelic(IReadOnlyList<RelicKind> relics)
        {
            bool any = relicAt >= 0 && relicAt < relics.Count;
            relicText.enabled = any;
            if (!any) return;
            relicText.text = RunRelics.Name(relics[relicAt]) + ": " + RunRelics.Describe(relics[relicAt], db.config.relics);
            // 지금 설명하고 있는 유물의 이름만 진하게
            for (int i = 0; i < relics.Count; i++)
                cells[cells.Count - relics.Count + i].GetComponentInChildren<Text>().color = i == relicAt ? UiColor.Rgb(0xb4521a) : UiColor.InkDim;
        }

        void AddCell(int row, int index, int count, Sprite sprite, string label, int level, bool max)
        {
            Image icon = UIFactory.Image("Skill", grid, sprite, Color.white);
            icon.preserveAspect = true;
            UIFactory.Top(icon.rectTransform, (index - (count - 1) * 0.5f) * 146f, bottomRow ? rowTop + row * RowStep : 166f, 112f, 112f);
            UIFactory.Pill("Level", icon.transform, max ? "MAX" : "Lv." + level, 26, max ? UiColor.GoldDeep : UiColor.Paper, max ? UiColor.OnGold : UiColor.Ink, out Image back);
            UIFactory.Bottom(back.rectTransform, 0f, -2f, back.rectTransform.sizeDelta.x, back.rectTransform.sizeDelta.y);
            Text name = UIFactory.Label("Name", icon.transform, label, 26, UiColor.InkDim).Fit(17);
            UIFactory.Bottom(name.rectTransform, 0f, -38f, 142f, 32f);
            cells.Add(icon.gameObject);
        }
    }

    /// <summary>설정 창: 소리·화면 옵션과 글꼴 정보</summary>
    public class SettingsUI : PopupUI
    {
        readonly List<Action> refreshers = new List<Action>();
        LicenseUI license;

        public static SettingsUI Create(Transform canvas, GameDatabase database) =>
            Make<SettingsUI>("SettingsUI", canvas, database, "설정", 860f, 960f);

        protected override void Build()
        {
            AddCloseButton();
            AddToggle(0, db.ui.music, "배경음악", () => GameSettings.Music, v => GameSettings.Music = v);
            AddToggle(1, db.ui.sound, "효과음", () => GameSettings.Sound, v => GameSettings.Sound = v);
            AddToggle(2, db.ui.shake, "화면 흔들림", () => GameSettings.Shake, v => GameSettings.Shake = v);
            AddToggle(3, db.ui.star, "피해 숫자", () => GameSettings.Numbers, v => GameSettings.Numbers = v);

            Button info = UIFactory.Button("License", panel, null, new Color(0f, 0f, 0f, 0f), out Image hit);
            UIFactory.Bottom(hit.rectTransform, 0f, 150f, 560f, 80f);
            Text link = UIFactory.Label("Text", hit.transform, "글꼴 라이선스 보기", 34, UiColor.Soft);
            UIFactory.Stretch(link.rectTransform);
            Image line = UIFactory.Image("Line", hit.transform, null, UiColor.Alpha(UiColor.Soft, 0.6f));
            UIFactory.Bottom(line.rectTransform, 0f, 14f, link.preferredWidth, 3f);
            info.onClick.AddListener(() => license.Show());
            Text version = UIFactory.Label("Version", panel, "버전 " + Application.version, 28, UiColor.Dim);
            UIFactory.Bottom(version.rectTransform, 0f, 80f, 600f, 40f);

            license = LicenseUI.Create(root.parent, db);
        }

        void AddToggle(int index, Sprite icon, string label, Func<bool> get, Action<bool> set)
        {
            Button row = UIFactory.Button("Toggle" + index, panel, db.ui.inset, Color.white, out Image back);
            UIFactory.Top(back.rectTransform, 0f, 238f + index * 132f, 760f, 116f);
            Vector2 left = new Vector2(0f, 0.5f), right = new Vector2(1f, 0.5f), mid = new Vector2(0.5f, 0.5f);
            Image glyph = UIFactory.Image("Icon", back.transform, icon, UiColor.Soft);
            glyph.preserveAspect = true;
            UIFactory.Place(glyph.rectTransform, left, mid, new Vector2(72f, 0f), new Vector2(64f, 64f));
            Text text = UIFactory.Label("Name", back.transform, label, 44, UiColor.Ink, TextAnchor.MiddleLeft);
            UIFactory.Place(text.rectTransform, left, left, new Vector2(128f, 0f), new Vector2(380f, 64f));

            Image track = UIFactory.Image("Track", back.transform, db.ui.pill, Color.white, true);
            UIFactory.Place(track.rectTransform, right, mid, new Vector2(-104f, 0f), new Vector2(136f, 66f));
            Image knob = UIFactory.Image("Knob", track.transform, db.ui.disc, UiColor.Paper);
            void Show()
            {
                bool on = get();
                track.color = on ? UiColor.Flame : UiColor.Rgb(0xa9b8ac);
                UIFactory.Center(knob.rectTransform, on ? 35f : -35f, 0f, 52f, 52f);
                glyph.color = on ? UiColor.Ink : UiColor.Rgb(0x93a69c);
            }
            refreshers.Add(Show);
            row.onClick.AddListener(() =>
            {
                set(!get());
                Show();
            });
        }

        protected override void Refresh()
        {
            for (int i = 0; i < refreshers.Count; i++) refreshers[i]();
        }

        public void Show() => Open();

        public override void Back()
        {
            if (license.IsOpen) license.Close();
            else Close();
        }
    }

    /// <summary>글꼴 저작권 표시 (SIL OFL은 저작권 문구와 라이선스 전문을 함께 넣도록 요구한다)</summary>
    public class LicenseUI : PopupUI
    {
        ScrollRect scroll;

        public static LicenseUI Create(Transform canvas, GameDatabase database) =>
            Make<LicenseUI>("LicenseUI", canvas, database, "글꼴 라이선스", 980f, 1400f);

        protected override void Build()
        {
            AddCloseButton();
            Image box = UIFactory.Image("Box", panel, db.ui.inset, Color.white, true, true);
            UIFactory.Stretch(box.rectTransform, 46f, 170f, 46f, 60f);
            RectTransform view = UIFactory.Rect("View", box.transform);
            UIFactory.Stretch(view, 30f, 24f, 30f, 24f);
            view.gameObject.AddComponent<RectMask2D>();
            string body = "이 게임의 글꼴: 도현 (Do Hyeon), 검은고딕 (Black Han Sans)\n\n" + (db.fontLicense != null ? db.fontLicense.text : "SIL Open Font License 1.1").Replace("\r", "");
            Text text = UIFactory.Label("Text", view, body, 26, UiColor.Soft, TextAnchor.UpperLeft);
            RectTransform rt = text.rectTransform;
            rt.anchorMin = new Vector2(0f, 1f);
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 1f);
            rt.anchoredPosition = Vector2.zero;
            rt.sizeDelta = Vector2.zero;
            text.gameObject.AddComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            scroll = box.gameObject.AddComponent<ScrollRect>();
            scroll.content = rt;
            scroll.viewport = view;
            scroll.horizontal = false;
            scroll.scrollSensitivity = 30f;
        }

        public void Show()
        {
            Open();
            scroll.verticalNormalizedPosition = 1f;
        }
    }

    /// <summary>"정말 나갈까요?" 같은 예/아니요 창</summary>
    public class ConfirmUI : PopupUI
    {
        Text message, yesLabel, noLabel;
        Action onYes;

        public static ConfirmUI Create(Transform canvas, GameDatabase database) =>
            Make<ConfirmUI>("ConfirmUI", canvas, database, "", 840f, 540f);

        protected override void Build()
        {
            message = UIFactory.Label("Message", panel, "", 40, UiColor.Soft);
            message.lineSpacing = 1.15f;
            UIFactory.Top(message.rectTransform, 0f, 222f, 740f, 130f);
            Button no = AddButton("No", "아니요", 140f, ButtonTone.Blue, Close, 350f, -190f);
            Button yes = AddButton("Yes", "네", 140f, ButtonTone.Red, () => { Close(); onYes?.Invoke(); }, 350f, 190f);
            noLabel = no.GetComponentInChildren<Text>();
            yesLabel = yes.GetComponentInChildren<Text>();
        }

        public void Ask(string titleText, string text, string yes, string no, Action confirmed)
        {
            title.text = titleText;
            message.text = text;
            yesLabel.text = yes;
            noLabel.text = no;
            onYes = confirmed;
            Open();
        }
    }

    /// <summary>
    /// 처음 플레이할 때 한 번만 뜨는 이동 안내. 손가락 모양 스틱이 움직이며 드래그를 보여 주고,
    /// 실제로 움직이기 시작하면 사라진다. 입력을 막지 않는다.
    /// </summary>
    public class MoveHint : MonoBehaviour
    {
        const string SeenKey = "EM_SeenMoveHint";
        const float NeedMove = 1.1f;            // 이만큼(초) 움직이면 배운 것으로 본다

        GameManager gm;
        RectTransform knob;
        CanvasGroup group;
        float moved, time;

        /// <summary>테스트용: 이미 본 적이 있어도 다시 띄운다</summary>
        public static void ShowIfNeeded(Transform canvas, GameManager manager)
        {
            if (PlayerPrefs.GetInt(SeenKey, 0) != 0) return;
            UiArt ui = manager.Database.ui;
            RectTransform rt = UIFactory.Rect("MoveHint", canvas);
            UIFactory.Center(rt, 0f, -470f, 900f, 460f);
            var hint = rt.gameObject.AddComponent<MoveHint>();
            hint.gm = manager;
            hint.group = rt.gameObject.AddComponent<CanvasGroup>();
            hint.group.blocksRaycasts = false;
            Image ring = UIFactory.Image("Base", rt, ui.joyBase, Color.white);
            UIFactory.Center(ring.rectTransform, 0f, 60f, 260f, 260f);
            hint.knob = UIFactory.Image("Knob", ring.transform, ui.joyKnob, Color.white).rectTransform;
            UIFactory.Center(hint.knob, 0f, 0f, 124f, 124f);
            Text text = UIFactory.Label("Text", rt, "화면을 누른 채 움직여 보세요", 50, UiColor.Ink).Outlined(5f, UiColor.Paper);
            UIFactory.Center(text.rectTransform, 0f, -116f, 900f, 70f);
            Text sub = UIFactory.Label("Sub", rt, "공격은 자동으로 나가요", 36, UiColor.Gold).Outlined(4f, UiColor.Paper);
            UIFactory.Center(sub.rectTransform, 0f, -176f, 900f, 54f);
        }

        void Update()
        {
            bool playing = gm != null && gm.State == GameState.Playing;
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            if (playing)
            {
                time += dt;
                if (gm.Player.MoveDir != Vector2.zero) moved += dt;
            }
            bool learned = moved >= NeedMove;
            group.alpha = Mathf.MoveTowards(group.alpha, playing && !learned ? 1f : 0f, dt * 4f);
            knob.anchoredPosition = new Vector2(Mathf.Sin(time * 2.6f), Mathf.Sin(time * 5.2f) * 0.45f) * 62f;
            if (!learned) return;
            if (PlayerPrefs.GetInt(SeenKey, 0) == 0)
            {
                PlayerPrefs.SetInt(SeenKey, 1);
                PlayerPrefs.Save();
            }
            if (group.alpha <= 0f) Destroy(gameObject);
        }
    }
}
