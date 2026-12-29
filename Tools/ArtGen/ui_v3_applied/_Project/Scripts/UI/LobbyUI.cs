using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 로비 화면. 장비 / 전투 / 도감 세 페이지를 좌우로 밀어 넘기고, 하단 탭으로도 이동한다.
    /// 전투 페이지는 고른 스테이지의 그림을 화면 전체에 깔고, 그 위에 이름·원소 조합·시작 버튼만 둔다.
    /// 게임이 멈춘 상태(timeScale 0)에서 동작하므로 연출은 unscaled time을 쓴다.
    /// </summary>
    public class LobbyUI : MonoBehaviour
    {
        const int PageEquip = 0, PageBattle = 1, PageCodex = 2, PageCount = 3;
        const float TabHeight = 190f;
        static readonly string[] TabNames = { "장비", "전투", "도감" };
        static readonly Color PanelColor = new Color(0.11f, 0.13f, 0.21f, 1f);
        static readonly Color TextDim = new Color(0.78f, 0.77f, 0.9f);

        GameManager gm;
        GameDatabase db;
        RectTransform root;
        LobbyPager pager;
        Action<Element, Element, int> onStart;

        // 배경
        Image sceneBack, sceneFront;          // 앞 그림을 서서히 드러내 스테이지를 바꾼다
        CanvasGroup battleLayer, roomLayer;   // 전투 페이지의 풍경 / 장비·도감 페이지의 방
        Motes motes;

        // 탭
        RectTransform tabOn;
        readonly RectTransform[] tabIcons = new RectTransform[PageCount];
        readonly Image[] tabImages = new Image[PageCount];
        readonly Text[] tabLabels = new Text[PageCount];

        // 전투 페이지
        const float HeroFootY = 0.325f, HeroSize = 0.44f;   // 풍경 그림 안에서 발 높이와 폭
        Image sceneHero, sceneShade;
        int stageIndex;
        Element slotA, slotB;
        Text stageNumber, stageName, stageDesc, startLabel;
        Image stageNumberBack, startFace;
        GameObject stageLock;
        Button prevButton, nextButton;
        ButtonPress startPress;
        ButtonShine startShine;
        readonly List<Image> dots = new List<Image>();
        readonly ElementRow battleElements = new ElementRow(), equipElements = new ElementRow();

        // 장비 페이지
        readonly Dictionary<EquipSlot, Image> slotIcons = new Dictionary<EquipSlot, Image>();
        readonly Dictionary<EquipSlot, Image> slotFrames = new Dictionary<EquipSlot, Image>();
        readonly List<GameObject> inventoryTiles = new List<GameObject>();
        readonly Text[] statValues = new Text[5];
        RectTransform inventoryGrid, stand, rune, hero, heroGlow, heroShade;
        readonly List<RectTransform> standSlots = new List<RectTransform>();   // 왼쪽·오른쪽 번갈아, 위에서 아래로
        float standHeight = -1f;
        Text equipInfo, equipCount;

        // 도감 페이지
        Text codexInfo;

        public static LobbyUI Create(Transform canvas, GameManager manager, Action<Element, Element, int> startRun)
        {
            Image back = UIFactory.Image("LobbyUI", canvas, null, UiColor.Scrim, false, true);
            UIFactory.Stretch(back.rectTransform);
            var ui = back.gameObject.AddComponent<LobbyUI>();
            ui.gm = manager;
            ui.db = manager.Database;
            ui.root = back.rectTransform;
            ui.onStart = startRun;
            ui.Build();
            return ui;
        }

        public void Hide() => root.gameObject.SetActive(false);

        /// <summary>자동 플레이 테스트용: 해당 페이지를 즉시 보여 준다</summary>
        public void DebugShowPage(int page) => pager.GoTo(page, true);

        /// <summary>뒤로 가기: 다른 탭에 있으면 전투 탭으로 돌아간다</summary>
        /// <returns>할 일이 있었으면 true</returns>
        public bool Back()
        {
            if (pager.Current == PageBattle) return false;
            pager.GoTo(PageBattle, false);
            return true;
        }

        // ------------------------------------------------------------------ 구성

        void Build()
        {
            BuildBackdrop();
            RectTransform safe = UIFactory.SafeArea(root);

            // 페이지 영역 (가로 스크롤 + 스냅)
            RectTransform view = UIFactory.Rect("Pages", safe);
            UIFactory.Stretch(view, 0f, 0f, 0f, TabHeight);
            view.gameObject.AddComponent<RectMask2D>();
            // 빈 곳을 잡아도 밀 수 있도록 투명한 입력 영역을 둔다
            Image hit = view.gameObject.AddComponent<Image>();
            hit.color = new Color(0f, 0f, 0f, 0f);
            hit.raycastTarget = true;

            RectTransform content = UIFactory.Rect("Content", view);
            content.anchorMin = new Vector2(0f, 0f);
            content.anchorMax = new Vector2(PageCount, 1f);
            content.pivot = new Vector2(0f, 0.5f);
            content.offsetMin = Vector2.zero;
            content.offsetMax = Vector2.zero;

            var scroll = view.gameObject.AddComponent<ScrollRect>();
            scroll.content = content;
            scroll.viewport = view;
            scroll.horizontal = true;
            scroll.vertical = false;
            scroll.inertia = false;
            scroll.movementType = ScrollRect.MovementType.Clamped;
            scroll.scrollSensitivity = 0f;

            pager = view.gameObject.AddComponent<LobbyPager>();
            pager.Init(scroll, PageCount, PageBattle);

            BuildEquipPage(MakePage(content, PageEquip));
            BuildBattlePage(MakePage(content, PageBattle));
            RectTransform codex = UIFactory.Rect("Codex", MakePage(content, PageCodex));
            UIFactory.Stretch(codex, 0f, 60f, 0f, 30f);
            BuildCodexPage(codex);
            BuildTabs(safe);

            stageIndex = Mathf.Clamp(SaveData.SelectedStage, 0, Mathf.Max(0, db.stages.Count - 1));
            slotA = ElementInfo.IsPlayable(SaveData.SlotA) ? SaveData.SlotA : Element.Fire;
            slotB = ElementInfo.IsPlayable(SaveData.SlotB) ? SaveData.SlotB : Element.Water;
            sceneFront.canvasRenderer.SetAlpha(1f);
            RefreshBattle(true);
            RefreshEquipment();
        }

        /// <summary>전투 페이지에는 스테이지 풍경, 나머지 페이지에는 어둡게 가라앉힌 방 그림을 깐다</summary>
        void BuildBackdrop()
        {
            UiArt ui = db.ui;
            battleLayer = MakeLayer("Scene");
            sceneBack = MakeCover("Back", battleLayer.transform, null);
            sceneFront = MakeCover("Front", battleLayer.transform, null);
            // 풍경은 아래쪽을 맞춘다. 화면이 짧으면 하늘만 잘리고 주인공이 선 땅은 항상 보인다
            sceneBack.rectTransform.pivot = sceneFront.rectTransform.pivot = new Vector2(0.5f, 0f);
            BuildSceneHero();
            motes = battleLayer.gameObject.AddComponent<Motes>();
            motes.Init((RectTransform)battleLayer.transform, db.softCircle);
            // 글자가 놓이는 위아래만 어둡게 가라앉힌다
            Image top = UIFactory.Image("TopFade", battleLayer.transform, ui.fade, UiColor.Alpha(UiColor.Scrim, 0.3f));
            UIFactory.Top(top.rectTransform, 0f, 330f, 4000f, 660f);
            top.rectTransform.localScale = new Vector3(1f, -1f, 1f);
            Image bottom = UIFactory.Image("BottomFade", battleLayer.transform, ui.fade, UiColor.Alpha(UiColor.Scrim, 0.55f));
            UIFactory.Bottom(bottom.rectTransform, 0f, 430f, 4000f, 860f);

            roomLayer = MakeLayer("Room");
            MakeCover("Picture", roomLayer.transform, ui.lobbyBack);
            Image dim = UIFactory.Image("Dim", roomLayer.transform, null, UiColor.Alpha(UiColor.Scrim, 0.42f));
            UIFactory.Stretch(dim.rectTransform);
            Image shade = UIFactory.Image("BottomFade", roomLayer.transform, ui.fade, UiColor.Alpha(UiColor.Scrim, 0.9f));
            UIFactory.Stretch(shade.rectTransform);
        }

        /// <summary>풍경 속에 서 있는 주인공. 전투에서 쓰는 그림과 같고, 풍경 그림에 붙어 있어 화면 비율이 달라도 땅 위에 선다.</summary>
        void BuildSceneHero()
        {
            sceneShade = UIFactory.Image("HeroShadow", sceneFront.transform, db.shadow, Color.white);
            Anchor(sceneShade.rectTransform, 0.5f, HeroFootY, 0.27f, 0.034f, 0.5f);
            sceneHero = UIFactory.Image("Hero", sceneFront.transform, db.ui.hero, Color.white);
            Anchor(sceneHero.rectTransform, 0.5f, HeroFootY, HeroSize, HeroSize * 0.5f, 0.1f);
        }

        /// <summary>풍경 그림 안의 비율로 배치한다. pivotY는 그림에서 발이 있는 높이</summary>
        static void Anchor(RectTransform rt, float x, float y, float w, float h, float pivotY)
        {
            rt.pivot = new Vector2(0.5f, pivotY);
            rt.anchorMin = new Vector2(x - w * 0.5f, y - h * pivotY);
            rt.anchorMax = new Vector2(x + w * 0.5f, y + h * (1f - pivotY));
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;
        }

        CanvasGroup MakeLayer(string name)
        {
            RectTransform rt = UIFactory.Rect(name, root);
            UIFactory.Stretch(rt);
            var group = rt.gameObject.AddComponent<CanvasGroup>();
            group.blocksRaycasts = false;
            group.interactable = false;
            return group;
        }

        /// <summary>화면 비율이 달라도 빈틈 없이 덮는 그림 (남는 쪽은 잘린다)</summary>
        static Image MakeCover(string name, Transform parent, Sprite sprite)
        {
            Image img = UIFactory.Image(name, parent, sprite, Color.white);
            var fit = img.gameObject.AddComponent<AspectRatioFitter>();
            fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
            fit.aspectRatio = sprite != null ? sprite.rect.width / sprite.rect.height : UIFactory.RefWidth / UIFactory.RefHeight;
            return img;
        }

        static void SetCover(Image img, Sprite sprite)
        {
            img.sprite = sprite;
            img.enabled = sprite != null;
            if (sprite != null) img.GetComponent<AspectRatioFitter>().aspectRatio = sprite.rect.width / sprite.rect.height;
        }

        static RectTransform MakePage(RectTransform content, int index)
        {
            RectTransform page = UIFactory.Rect("Page" + index, content);
            page.anchorMin = new Vector2(index / (float)PageCount, 0f);
            page.anchorMax = new Vector2((index + 1) / (float)PageCount, 1f);
            page.offsetMin = Vector2.zero;
            page.offsetMax = Vector2.zero;
            return page;
        }

        void BuildTabs(RectTransform parent)
        {
            Image bar = UIFactory.Image("TabBar", parent, null, new Color(0f, 0f, 0f, 0f), false, true);
            bar.rectTransform.anchorMin = new Vector2(0f, 0f);
            bar.rectTransform.anchorMax = new Vector2(1f, 0f);
            bar.rectTransform.pivot = new Vector2(0.5f, 0f);
            bar.rectTransform.offsetMin = Vector2.zero;
            bar.rectTransform.offsetMax = new Vector2(0f, TabHeight);

            // 화면보다 크게 깔아 아래쪽 안전 영역까지 덮는다
            Image board = UIFactory.Image("Board", bar.transform, db.ui.tabBar, Color.white);
            UIFactory.Stretch(board.rectTransform, -400f, 0f, -400f, -160f);

            // 선택한 탭 판은 하나만 두고, 페이지를 미는 만큼 옆으로 미끄러진다
            Image on = UIFactory.Image("On", bar.transform, db.ui.tabOn, Color.white, true);
            tabOn = on.rectTransform;
            tabOn.anchorMin = new Vector2(0f, 0f);
            tabOn.anchorMax = new Vector2(1f / PageCount, 1f);
            tabOn.offsetMin = new Vector2(0f, -160f);
            tabOn.offsetMax = new Vector2(0f, 28f);

            Sprite[] icons = { db.tabEquipIcon, db.tabBattleIcon, db.tabCodexIcon };
            for (int i = 0; i < PageCount; i++)
            {
                Image area = UIFactory.Image("Tab" + i, bar.transform, null, new Color(0f, 0f, 0f, 0f), false, true);
                RectTransform rt = area.rectTransform;
                rt.anchorMin = new Vector2(i / (float)PageCount, 0f);
                rt.anchorMax = new Vector2((i + 1) / (float)PageCount, 1f);
                rt.offsetMin = Vector2.zero;
                rt.offsetMax = Vector2.zero;

                tabImages[i] = UIFactory.Image("Icon", rt, icons[i], Color.white);
                tabImages[i].preserveAspect = true;
                tabIcons[i] = tabImages[i].rectTransform;
                UIFactory.Bottom(tabIcons[i], 0f, 124f, 96f, 96f);
                tabLabels[i] = UIFactory.Label("Label", rt, TabNames[i], 38, Color.white).Outlined(4f, UiColor.Outline, 2f);
                UIFactory.Bottom(tabLabels[i].rectTransform, 0f, 48f, 300f, 56f);

                int page = i;
                UIFactory.MakeButton(area.gameObject, area).onClick.AddListener(() => pager.GoTo(page, false));
            }
        }

        void Update()
        {
            float pos = pager.Position;
            tabOn.anchorMin = new Vector2(pos / PageCount, 0f);
            tabOn.anchorMax = new Vector2((pos + 1f) / PageCount, 1f);
            for (int i = 0; i < PageCount; i++)
            {
                float w = Mathf.Clamp01(1f - Mathf.Abs(pos - i));
                float size = Mathf.Lerp(1f, 1.34f, w);
                tabIcons[i].localScale = new Vector3(size, size, 1f);
                tabIcons[i].anchoredPosition = new Vector2(0f, Mathf.Lerp(120f, 142f, w));
                tabImages[i].color = new Color(1f, 1f, 1f, Mathf.Lerp(0.72f, 1f, w));
                float text = Mathf.Lerp(0.86f, 1.12f, w);
                tabLabels[i].rectTransform.localScale = new Vector3(text, text, 1f);
                tabLabels[i].color = Color.Lerp(UiColor.Dim, Color.white, w);
            }

            // 전투 페이지에서 멀어질수록 풍경이 방 그림으로 바뀐다
            float away = Mathf.Clamp01(Mathf.Abs(pos - PageBattle) * 1.4f);
            roomLayer.alpha = away;
            battleLayer.alpha = away >= 1f ? 0f : 1f;

            if (!Mathf.Approximately(stand.rect.height, standHeight)) LayoutStand(stand.rect.height);
            float t = Time.unscaledTime;
            rune.Rotate(0f, 0f, -5f * Time.unscaledDeltaTime);
            hero.localScale = new Vector3(1f - 0.012f * Mathf.Sin(t * 2.6f), 1f + 0.02f * Mathf.Sin(t * 2.6f), 1f);
            sceneHero.rectTransform.localScale = hero.localScale;
            // 시작할 수 있을 때만 버튼이 천천히 숨 쉬듯 움직인다
            startPress.Rest = StageUnlocked ? 1f + 0.016f * Mathf.Sin(t * 3f) : 1f;
        }

        // ------------------------------------------------------------------ 전투 페이지

        void BuildBattlePage(RectTransform page)
        {
            UiArt ui = db.ui;

            // 밝은 풍경 위에서도 이름과 설명이 읽히도록 글자 뒤만 부드럽게 가라앉힌다
            Image shade = UIFactory.Image("TitleShade", page, db.softCircle, UiColor.Alpha(UiColor.Scrim, 0.16f));
            UIFactory.Top(shade.rectTransform, 0f, 440f, 1240f, 520f);

            Image logo = UIFactory.Image("Logo", page, ui.logo, Color.white);
            logo.preserveAspect = true;
            UIFactory.Top(logo.rectTransform, 0f, 148f, 640f, 268f);

            Image gear = UIFactory.Disc("Settings", page, 104f, UiColor.Rgb(0x5a47c2), UiColor.Outline, ui.gear, 66f);
            gear.raycastTarget = true;
            UIFactory.Place(gear.rectTransform, Vector2.one, new Vector2(0.5f, 0.5f), new Vector2(-78f, -82f), new Vector2(104f, 104f));
            UIFactory.MakeButton(gear.gameObject, gear).onClick.AddListener(() => gm.OpenSettings());

            stageNumber = UIFactory.Pill("Number", page, "스테이지 1", 34, UiColor.GoldDeep, UiColor.OnGold, out stageNumberBack);
            UIFactory.Top(stageNumberBack.rectTransform, 0f, 326f, stageNumberBack.rectTransform.sizeDelta.x, stageNumberBack.rectTransform.sizeDelta.y);
            stageName = UIFactory.Label("Name", page, "", 100, Color.white).Outlined(8f, UiColor.Outline, 6f);
            UIFactory.Top(stageName.rectTransform, 0f, 412f, 1000f, 130f);
            stageDesc = UIFactory.Label("Desc", page, "", 34, UiColor.Rgb(0xf0edff), TextAnchor.UpperCenter).Outlined(2.5f, UiColor.Outline, 2f);
            stageDesc.lineSpacing = 1.12f;
            UIFactory.Top(stageDesc.rectTransform, 0f, 530f, 940f, 110f);

            // 잠금 표시
            RectTransform lockRoot = UIFactory.Rect("Lock", page);
            UIFactory.Center(lockRoot, 0f, 10f, 900f, 420f);
            stageLock = lockRoot.gameObject;
            Image halo = UIFactory.Image("Halo", lockRoot, db.softCircle, UiColor.Alpha(UiColor.Scrim, 0.6f));
            UIFactory.Center(halo.rectTransform, 0f, 0f, 1100f, 620f);
            Image lockIcon = UIFactory.Image("Icon", lockRoot, db.lockIcon, Color.white);
            UIFactory.Center(lockIcon.rectTransform, 0f, 56f, 190f, 190f);
            Text lockText = UIFactory.Label("Text", lockRoot, "이전 스테이지를 클리어하면 열려요", 38, Color.white).Outlined(4f, UiColor.Outline, 3f);
            UIFactory.Center(lockText.rectTransform, 0f, -88f, 900f, 60f);

            // 좌우 화살표
            prevButton = MakeArrow(page, true, () => ChangeStage(-1));
            nextButton = MakeArrow(page, false, () => ChangeStage(1));
            // 몇 번째 스테이지인지 보여 주는 점. 아래쪽에 두면 화면이 짧을 때 그림 속 마법사의 발을 가려서 설명 밑에 둔다
            for (int i = 0; i < db.stages.Count; i++)
            {
                Image dot = UIFactory.Image("Dot", page, ui.disc, Color.white);
                UIFactory.Top(dot.rectTransform, (i - (db.stages.Count - 1) * 0.5f) * 34f, 598f, 18f, 18f);
                dots.Add(dot);
            }

            // 원소는 장비 탭에서 고른다. 여기서는 현재 조합만 보여 주고, 누르면 장비 탭으로 넘어간다.
            RectTransform elements = UIFactory.Panel("Elements", page, ui.panel, 0.45f, true);
            UIFactory.Bottom(elements, 0f, 352f, 700f, 150f);
            battleElements.Build(elements, db, 90f, 112f, 78f, null, null);
            Image swap = UIFactory.Image("Swap", elements, ui.swap, UiColor.Dim);
            UIFactory.Place(swap.rectTransform, new Vector2(1f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(-62f, 0f), new Vector2(54f, 54f));
            UIFactory.MakeButton(elements.gameObject, elements.Find("Face").GetComponent<Image>()).onClick.AddListener(() => pager.GoTo(PageEquip, false));

            // 시작 버튼
            Button start = UIFactory.BigButton("Start", page, "전투 시작", 80, out startFace, out startLabel);
            UIFactory.Bottom((RectTransform)start.transform, 0f, 156f, 620f, 172f);
            startPress = start.GetComponent<ButtonPress>();
            startShine = ButtonShine.Create(startFace, 620f);
            startPress.ClickSound = Sfx.Start;
            start.onClick.AddListener(StartRun);
        }

        Button MakeArrow(Transform parent, bool left, Action onClick)
        {
            Image disc = UIFactory.Disc(left ? "Prev" : "Next", parent, 112f, UiColor.Rgb(0x120f34, 0.62f), new Color(1f, 1f, 1f, 0.5f), db.ui.chevron, 68f);
            disc.raycastTarget = true;
            Vector2 side = new Vector2(left ? 0f : 1f, 0.5f);
            UIFactory.Place(disc.rectTransform, side, new Vector2(0.5f, 0.5f), new Vector2(left ? 82f : -82f, 20f), new Vector2(112f, 112f));
            var glyph = (RectTransform)disc.transform.Find("Glyph");
            glyph.anchoredPosition = new Vector2(left ? -4f : 4f, 0f);
            if (left) glyph.localScale = new Vector3(-1f, 1f, 1f);
            Button button = UIFactory.MakeButton(disc.gameObject, disc);
            button.onClick.AddListener(() => onClick());
            return button;
        }

        /// <summary>장비 탭에서 원소 슬롯을 눌렀을 때: 불 → 물 → 풀 순서로 바꾸고 바로 저장한다</summary>
        void ToggleElementSlot(bool first)
        {
            if (first) slotA = ElementInfo.Next(slotA);
            else slotB = ElementInfo.Next(slotB);
            SaveData.SlotA = slotA;
            SaveData.SlotB = slotB;
            RefreshBattle(false);
        }

        void ChangeStage(int delta)
        {
            if (db.stages.Count == 0) return;
            int next = Mathf.Clamp(stageIndex + delta, 0, db.stages.Count - 1);
            if (next == stageIndex) return;
            stageIndex = next;
            RefreshBattle(false);
            PopIn.Play(stageName, 0f, 0.28f, 0.8f, 20f);
            PopIn.Play(stageDesc, 0.05f, 0.28f, 0.9f, 20f);
        }

        bool StageUnlocked => stageIndex <= SaveData.UnlockedStage;

        void RefreshBattle(bool instant)
        {
            if (db.stages.Count > 0)
            {
                StageData stage = db.stages[stageIndex];
                stageNumber.text = "스테이지 " + (stageIndex + 1);
                UIFactory.FitPill(stageNumber, stageNumberBack);
                stageName.text = stage.displayName;
                stageDesc.text = UIFactory.Clean(stage.description);
                ShowScene(stage, instant);
                gm.PreviewStage(stage);
            }
            stageLock.SetActive(!StageUnlocked);
            prevButton.gameObject.SetActive(stageIndex > 0);
            nextButton.gameObject.SetActive(stageIndex < db.stages.Count - 1);
            for (int i = 0; i < dots.Count; i++)
            {
                bool on = i == stageIndex;
                dots[i].color = on ? Color.white : UiColor.Rgb(0x8b86c4, 0.8f);
                dots[i].rectTransform.sizeDelta = Vector2.one * (on ? 24f : 16f);
            }
            battleElements.Show(db, slotA, slotB);
            equipElements.Show(db, slotA, slotB);

            startFace.sprite = StageUnlocked ? db.ui.button : db.ui.buttonOff;
            startLabel.text = StageUnlocked ? "전투 시작" : "잠겨 있음";
            startLabel.GetComponent<TextOutline>().Set(7f, StageUnlocked ? UiColor.ButtonOutline : UiColor.Rgb(0x35324f), 5f);
            startShine.enabled = StageUnlocked;
        }

        /// <summary>새 풍경이 이전 풍경 위로 서서히 드러난다</summary>
        void ShowScene(StageData stage, bool instant)
        {
            Sprite sprite = stage.preview;
            motes.SetStyle(stage.moteColor, stage.moteSpeed);
            Color tint = StageUnlocked ? Color.white : new Color(0.5f, 0.5f, 0.62f);
            if (sceneFront.sprite == sprite && sceneFront.color == tint) return;
            SetCover(sceneBack, instant ? sprite : sceneFront.sprite);
            sceneBack.color = instant ? tint : sceneFront.color;
            SetCover(sceneFront, sprite);
            sceneFront.color = tint;
            // 잠긴 스테이지에는 주인공 대신 자물쇠를 보여 준다
            sceneHero.enabled = sceneShade.enabled = StageUnlocked;
            sceneFront.canvasRenderer.SetAlpha(instant ? 1f : 0f);
            if (!instant) sceneFront.CrossFadeAlpha(1f, 0.4f, true);
        }

        void StartRun()
        {
            if (!StageUnlocked || ScreenFade.Busy) return;
            SaveData.SelectedStage = stageIndex;
            SaveData.SlotA = slotA;
            SaveData.SlotB = slotB;
            ScreenFade.Run(() => onStart?.Invoke(slotA, slotB, stageIndex));
        }

        // ------------------------------------------------------------------ 장비 페이지

        void BuildEquipPage(RectTransform page)
        {
            UiArt ui = db.ui;

            // 위쪽: 주인공과 장착 칸 6개. 긴 화면에서는 이 영역만 늘어난다.
            stand = UIFactory.Rect("Stand", page);
            UIFactory.Stretch(stand, 0f, 20f, 0f, 1084f);
            heroGlow = UIFactory.Image("Glow", stand, db.softCircle, UiColor.Rgb(0x7a68ff, 0.55f)).rectTransform;
            rune = UIFactory.Image("Rune", stand, ui.rune, UiColor.Rgb(0xffe2a0, 0.5f)).rectTransform;
            heroShade = UIFactory.Image("Ground", stand, db.softCircle, new Color(0.02f, 0.01f, 0.08f, 0.7f)).rectTransform;
            Image heroImage = UIFactory.Image("Hero", stand, ui.hero, Color.white);
            heroImage.preserveAspect = true;
            hero = heroImage.rectTransform;

            EquipSlot[] left = { EquipSlot.Weapon, EquipSlot.Necklace, EquipSlot.Gloves };
            EquipSlot[] right = { EquipSlot.Armor, EquipSlot.Belt, EquipSlot.Boots };
            for (int i = 0; i < 3; i++)
            {
                MakeEquipSlot(stand, left[i]);
                MakeEquipSlot(stand, right[i]);
            }

            // 장비 효과 합계
            RectTransform stats = UIFactory.Panel("Stats", page, ui.panel, 0.4f);
            UIFactory.Bottom(stats, 0f, 1029f, 1000f, 104f);
            string[] names = { "체력", "피해", "쿨타임", "이동 속도", "범위" };
            for (int i = 0; i < statValues.Length; i++)
            {
                float x = -400f + i * 200f;
                Text label = UIFactory.Label("Name", stats, names[i], 25, UiColor.Dim);
                UIFactory.Center(label.rectTransform, x, 25f, 196f, 36f);
                statValues[i] = UIFactory.Label("Value", stats, "", 38, UiColor.Gold);
                UIFactory.Center(statValues[i].rectTransform, x, -16f, 196f, 48f);
            }

            // 원소 두 개 (눌러서 변경)
            RectTransform elements = UIFactory.Panel("Elements", page, ui.panel, 0.4f);
            UIFactory.Bottom(elements, 0f, 887f, 1000f, 154f);
            Text title = UIFactory.Label("Title", elements, "원소", 42, Color.white, TextAnchor.MiddleLeft);
            UIFactory.Place(title.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(46f, 22f), new Vector2(240f, 56f));
            Text hint = UIFactory.Label("Hint", elements, "눌러서 변경", 28, UiColor.Dim, TextAnchor.MiddleLeft);
            UIFactory.Place(hint.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(46f, -26f), new Vector2(240f, 40f));
            equipElements.Build(elements, db, 306f, 122f, 88f, () => ToggleElementSlot(true), () => ToggleElementSlot(false));

            // 보유 장비
            RectTransform bag = UIFactory.Panel("Bag", page, ui.panel, 0.4f);
            UIFactory.Bottom(bag, 0f, 416f, 1000f, 764f);
            Text bagTitle = UIFactory.Label("Title", bag, "보유 장비", 42, Color.white, TextAnchor.MiddleLeft);
            UIFactory.Place(bagTitle.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 0.5f), new Vector2(46f, -52f), new Vector2(400f, 56f));
            equipCount = UIFactory.Label("Count", bag, "", 30, UiColor.Dim, TextAnchor.MiddleRight);
            UIFactory.Place(equipCount.rectTransform, new Vector2(1f, 1f), new Vector2(1f, 0.5f), new Vector2(-46f, -52f), new Vector2(300f, 44f));

            inventoryGrid = UIFactory.Rect("Inventory", bag);
            UIFactory.Top(inventoryGrid, 0f, 368f, 940f, 540f);
            var grid = inventoryGrid.gameObject.AddComponent<GridLayoutGroup>();
            grid.cellSize = new Vector2(226f, 252f);
            grid.spacing = new Vector2(8f, 12f);
            grid.constraint = GridLayoutGroup.Constraint.FixedColumnCount;
            grid.constraintCount = 4;
            grid.childAlignment = TextAnchor.UpperCenter;

            Image info = UIFactory.Image("Info", bag, ui.inset, Color.white, true);
            UIFactory.Bottom(info.rectTransform, 0f, 66f, 940f, 84f);
            equipInfo = UIFactory.Label("Text", info.transform, "장비를 누르면 장착하거나 해제합니다", 32, UiColor.Soft).Fit(22);
            UIFactory.Stretch(equipInfo.rectTransform, 24f, 4f, 24f, 4f);
        }

        /// <summary>남는 높이에 맞춰 주인공과 장착 칸을 키운다 (긴 화면에서 가운데가 비어 보이지 않게)</summary>
        void LayoutStand(float height)
        {
            standHeight = height;
            float k = Mathf.Clamp(height / 640f, 0.85f, 1.32f);
            UIFactory.Center(heroGlow, 0f, 0f, 860f * k, 760f * k);
            UIFactory.Center(rune, 0f, 0f, 560f * k, 560f * k);
            UIFactory.Center(heroShade, 0f, -232f * k, 330f * k, 64f * k);
            UIFactory.Place(hero, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.06f), new Vector2(0f, -250f * k), new Vector2(560f * k, 560f * k));
            float size = 160f * Mathf.Min(k, 1.15f), step = 188f * k;
            for (int i = 0; i < standSlots.Count; i++)
            {
                float x = 498f - size * 0.5f;
                UIFactory.Center(standSlots[i], i % 2 == 0 ? -x : x, step * (1 - i / 2), size, size);
            }
        }

        void MakeEquipSlot(Transform parent, EquipSlot slot)
        {
            Button button = UIFactory.Button("Slot_" + slot, parent, db.ui.inset, Color.white, out Image bg);
            standSlots.Add(bg.rectTransform);
            Text label = UIFactory.Label("Label", bg.transform, EquipmentData.SlotName(slot), 28, UiColor.Dim);
            UIFactory.Stretch(label.rectTransform);
            Image icon = UIFactory.Image("Icon", bg.transform, null, Color.white);
            icon.preserveAspect = true;
            UIFactory.Stretch(icon.rectTransform);
            Image frame = UIFactory.Image("Frame", bg.transform, db.ui.roundLine, UiColor.FrameGold, true);
            UIFactory.Stretch(frame.rectTransform, -2f, -2f, -2f, -2f);
            slotIcons[slot] = icon;
            slotFrames[slot] = frame;
            button.onClick.AddListener(() => Unequip(slot));
        }

        EquipmentData FindEquipped(EquipSlot slot)
        {
            string id = SaveData.GetEquipped(slot);
            if (string.IsNullOrEmpty(id)) return null;
            for (int i = 0; i < db.equipment.Count; i++)
                if (db.equipment[i] != null && db.equipment[i].Id == id) return db.equipment[i];
            return null;
        }

        void Unequip(EquipSlot slot)
        {
            EquipmentData item = FindEquipped(slot);
            if (item == null) return;
            SaveData.SetEquipped(slot, "");
            equipInfo.text = item.displayName + " 해제";
            RefreshEquipment();
        }

        void ToggleEquip(EquipmentData item)
        {
            bool equipped = SaveData.GetEquipped(item.slot) == item.Id;
            SaveData.SetEquipped(item.slot, equipped ? "" : item.Id);
            equipInfo.text = item.displayName + (equipped ? " 해제" : " 장착   " + item.Describe());
            RefreshEquipment();
            if (!equipped) PopIn.Play(slotIcons[item.slot], 0f, 0.26f, 0.5f);
        }

        void RefreshEquipment()
        {
            int worn = 0;
            foreach (KeyValuePair<EquipSlot, Image> pair in slotIcons)
            {
                EquipmentData item = FindEquipped(pair.Key);
                pair.Value.sprite = item != null ? item.icon : null;
                pair.Value.enabled = item != null;
                slotFrames[pair.Key].color = item != null ? UiColor.FrameGold : UiColor.Alpha(UiColor.Frame, 0.6f);
                if (item != null) worn++;
            }
            equipCount.text = "장착 " + worn + " / " + slotIcons.Count;

            for (int i = 0; i < inventoryTiles.Count; i++) Destroy(inventoryTiles[i]);
            inventoryTiles.Clear();
            for (int i = 0; i < db.equipment.Count; i++)
            {
                EquipmentData item = db.equipment[i];
                if (item == null) continue;
                bool equipped = SaveData.GetEquipped(item.slot) == item.Id;

                // 칸 전체가 눌리지만, 보이는 것은 아이콘과 이름뿐이다
                Button button = UIFactory.Button("Item", inventoryGrid, null, new Color(0f, 0f, 0f, 0f), out Image bg);
                Image icon = UIFactory.Image("Icon", bg.transform, item.icon, equipped ? Color.white : new Color(0.86f, 0.86f, 0.94f));
                icon.preserveAspect = true;
                UIFactory.Top(icon.rectTransform, 0f, 100f, 184f, 184f);
                button.targetGraphic = icon;
                Image frame = UIFactory.Image("Frame", icon.transform, db.ui.roundLine, equipped ? UiColor.FrameGold : UiColor.Frame, true);
                UIFactory.Stretch(frame.rectTransform, -2f, -2f, -2f, -2f);
                if (equipped)
                {
                    Image badge = UIFactory.Disc("Worn", icon.transform, 56f, UiColor.GoldDeep, UiColor.Outline, db.ui.check, 44f);
                    UIFactory.Place(badge.rectTransform, Vector2.one, new Vector2(0.5f, 0.5f), new Vector2(-12f, -12f), new Vector2(56f, 56f));
                }
                Text name = UIFactory.Label("Name", bg.transform, item.displayName, 30, equipped ? Color.white : UiColor.Rgb(0xc4bff0)).Fit(20);
                UIFactory.Top(name.rectTransform, 0f, 220f, 222f, 44f);

                EquipmentData captured = item;
                button.onClick.AddListener(() => ToggleEquip(captured));
                inventoryTiles.Add(bg.gameObject);
            }

            EquipmentBonus bonus = EquipmentBonus.Compute(db);
            ShowStat(0, bonus.maxHp, "+");
            ShowStat(1, bonus.damage, "+");
            ShowStat(2, bonus.cooldown, "-");
            ShowStat(3, bonus.moveSpeed, "+");
            ShowStat(4, bonus.area, "+");
        }

        void ShowStat(int index, float value, string sign)
        {
            int percent = Mathf.RoundToInt(value * 100f);
            statValues[index].text = (percent > 0 ? sign : "") + percent + "%";
            statValues[index].color = percent > 0 ? UiColor.Gold : UiColor.Rgb(0x6f6aa8);
        }

        // ------------------------------------------------------------------ 도감 페이지

        void BuildCodexPage(RectTransform page)
        {
            Text title = UIFactory.Label("Title", page, "스킬 도감", 48, Color.white, TextAnchor.MiddleCenter);
            UIFactory.Place(title.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -10f), new Vector2(900f, 70f));

            RectTransform gridRoot = UIFactory.Rect("Grid", page);
            UIFactory.Place(gridRoot, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -95f), new Vector2(980f, 1010f));
            var grid = gridRoot.gameObject.AddComponent<GridLayoutGroup>();
            // 항목이 늘어나면(원소 추가) 칸 높이를 줄여 한 화면에 모두 들어가게 한다
            int entries = 0;
            foreach (SkillData skill in db.skills) if (skill != null) entries++;
            foreach (PassiveData passive in db.passives) if (passive != null) entries++;
            int rows = Mathf.Max(1, (entries + 1) / 2);
            const float spacingY = 12f;
            codexCellHeight = Mathf.Min(130f, (1010f - (rows - 1) * spacingY) / rows);
            grid.cellSize = new Vector2(482f, codexCellHeight);
            grid.spacing = new Vector2(16f, spacingY);
            grid.constraint = GridLayoutGroup.Constraint.FixedColumnCount;
            grid.constraintCount = 2;
            grid.childAlignment = TextAnchor.UpperCenter;

            foreach (SkillData skill in db.skills)
            {
                if (skill == null) continue;
                Color accent = ElementInfo.ColorOf(db, skill.element);
                string tag = ElementInfo.Name(skill.element) + (skill.kind == SkillKind.Ultimate ? " · 궁극기" : " · 일반기");
                string info = skill.displayName + " (" + tag + ")\n" + skill.summary;
                AddCodexCell(gridRoot, skill.icon, skill.displayName, tag, accent, info);
            }
            foreach (PassiveData passive in db.passives)
            {
                if (passive == null) continue;
                string info = passive.displayName + " (패시브, 최대 Lv." + passive.maxLevel + ")\n" + passive.DescribeLevel(passive.maxLevel) + " (최대 레벨 기준)";
                AddCodexCell(gridRoot, passive.icon, passive.displayName, "패시브", new Color(0.75f, 0.8f, 0.9f), info);
            }

            Image infoPanel = UIFactory.Image("Info", page, db.roundedRect, PanelColor, true);
            UIFactory.Place(infoPanel.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 20f), new Vector2(980f, 200f));
            codexInfo = UIFactory.Label("Text", infoPanel.transform, "스킬을 누르면 설명이 표시됩니다", 32, TextDim);
            codexInfo.lineSpacing = 1.15f;
            UIFactory.Stretch(codexInfo.rectTransform, 24f, 10f, 24f, 10f);
        }

        float codexCellHeight = 130f;

        void AddCodexCell(Transform parent, Sprite icon, string name, string tag, Color accent, string info)
        {
            float k = codexCellHeight / 130f;
            Button button = UIFactory.Button("Cell", parent, db.roundedRect, PanelColor, out Image bg);
            Image img = UIFactory.Image("Icon", bg.transform, icon, Color.white);
            img.preserveAspect = true;
            UIFactory.Place(img.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(16f, 0f), new Vector2(100f * k, 100f * k));
            float left = 34f + 100f * k;
            Text title = UIFactory.Label("Name", bg.transform, name, Mathf.RoundToInt(36 * Mathf.Max(0.8f, k)), Color.white, TextAnchor.UpperLeft);
            UIFactory.Stretch(title.rectTransform, left, 22f * k, 10f, 50f * k);
            Text sub = UIFactory.Label("Tag", bg.transform, tag, Mathf.RoundToInt(26 * Mathf.Max(0.85f, k)), Color.Lerp(accent, Color.white, 0.2f), TextAnchor.LowerLeft);
            UIFactory.Stretch(sub.rectTransform, left, 60f * k, 10f, 22f * k);
            button.onClick.AddListener(() => codexInfo.text = info);
        }
    }

    /// <summary>원소 두 개와 조합 이름을 나란히 보여 주는 줄 (전투·장비 페이지 공용)</summary>
    class ElementRow
    {
        Image iconA, iconB;
        Text combo, detail;
        Element shownA, shownB;

        /// <param name="x">첫 원소의 중심 (판 왼쪽 끝에서)</param>
        /// <param name="half">두 원소 사이 간격의 절반</param>
        public void Build(Transform parent, GameDatabase db, float x, float size, float half, Action onA, Action onB)
        {
            iconA = MakeOrb(parent, x, size, onA);
            Image plus = UIFactory.Image("Plus", parent, db.ui.plus, UiColor.Soft);
            Place(plus.rectTransform, x + half, 0f, 40f, 40f);
            iconB = MakeOrb(parent, x + half * 2f, size, onB);
            float textX = x + half * 2f + size * 0.5f + 34f;
            combo = UIFactory.Label("Combo", parent, "", 46, Color.white, TextAnchor.MiddleLeft);
            UIFactory.Place(combo.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(textX, 26f), new Vector2(360f, 60f));
            detail = UIFactory.Label("Detail", parent, "", 32, UiColor.Combo, TextAnchor.MiddleLeft);
            UIFactory.Place(detail.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(textX, -27f), new Vector2(400f, 44f));
            detail.horizontalOverflow = HorizontalWrapMode.Overflow;
        }

        static void Place(RectTransform rt, float x, float y, float w, float h) =>
            UIFactory.Place(rt, new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(x, y), new Vector2(w, h));

        static Image MakeOrb(Transform parent, float x, float size, Action onClick)
        {
            Image orb = UIFactory.Image("Element", parent, null, Color.white, false, onClick != null);
            Place(orb.rectTransform, x, 0f, size, size);
            if (onClick != null) UIFactory.MakeButton(orb.gameObject, orb).onClick.AddListener(() => onClick());
            return orb;
        }

        public void Show(GameDatabase db, Element a, Element b)
        {
            bool first = shownA == Element.None;
            iconA.sprite = ElementInfo.Emblem(db, a);
            iconB.sprite = ElementInfo.Emblem(db, b);
            ElementInfo.Describe(a, b, out string name, out string text);
            combo.text = name;
            detail.text = text;
            if (!first && a != shownA) PopIn.Play(iconA, 0f, 0.26f, 0.6f);
            if (!first && b != shownB) PopIn.Play(iconB, 0f, 0.26f, 0.6f);
            shownA = a;
            shownB = b;
        }
    }

    /// <summary>풍경 위를 떠다니는 빛 알갱이(반딧불·눈). 게임이 멈춘 상태에서도 움직인다.</summary>
    public class Motes : MonoBehaviour
    {
        const int Count = 22;

        RectTransform area;
        Color color = Color.white;
        float speed = 1f, clock;
        readonly Image[] dots = new Image[Count];
        readonly Vector4[] seeds = new Vector4[Count];   // x·y 시작 위치, 속도, 위상

        public void Init(RectTransform parent, Sprite sprite)
        {
            area = parent;
            for (int i = 0; i < Count; i++)
            {
                dots[i] = UIFactory.Image("Mote", parent, sprite, Color.clear);
                float size = UnityEngine.Random.Range(14f, 40f);
                UIFactory.Place(dots[i].rectTransform, Vector2.zero, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(size, size));
                seeds[i] = new Vector4(UnityEngine.Random.value, UnityEngine.Random.value, UnityEngine.Random.Range(0.01f, 0.03f), UnityEngine.Random.Range(0f, 6.28f));
            }
        }

        public void SetStyle(Color moteColor, float moteSpeed)
        {
            color = moteColor;
            speed = moteSpeed;
        }

        void Update()
        {
            clock += Time.unscaledDeltaTime * speed;
            float t = Time.unscaledTime;
            Vector2 size = area.rect.size;
            for (int i = 0; i < Count; i++)
            {
                Vector4 s = seeds[i];
                float x = s.x + 0.03f * Mathf.Sin(t * 0.5f + s.w), y = Mathf.Repeat(s.y + clock * s.z, 1.1f) - 0.05f;
                dots[i].rectTransform.anchoredPosition = new Vector2(x * size.x, y * size.y);
                float glow = 0.45f + 0.35f * Mathf.Sin(t * 1.7f + s.w * 3f);
                dots[i].color = new Color(color.r, color.g, color.b, Mathf.Max(0f, glow) * color.a);
            }
        }
    }

    /// <summary>
    /// 가로 페이지 넘김. ScrollRect의 드래그가 끝나면 가장 알맞은 페이지로 부드럽게 붙인다.
    /// 살짝만 밀어도 다음 페이지로 넘어가도록 이동량 기준을 낮게 잡았다.
    /// </summary>
    public class LobbyPager : MonoBehaviour, IBeginDragHandler, IEndDragHandler
    {
        const float SwipeThreshold = 0.16f;   // 페이지 폭 대비 이만큼 밀면 넘어간다

        ScrollRect scroll;
        int pageCount;
        bool dragging, initialized;
        float target;

        public int Current { get; private set; }
        /// <summary>지금 보이는 위치 (0 = 첫 페이지, 1.5 = 두 번째와 세 번째 사이)</summary>
        public float Position => initialized ? Mathf.Clamp01(scroll.horizontalNormalizedPosition) * (pageCount - 1) : Current;

        public void Init(ScrollRect scrollRect, int pages, int startPage)
        {
            scroll = scrollRect;
            pageCount = Mathf.Max(1, pages);
            Current = Mathf.Clamp(startPage, 0, pageCount - 1);
            target = Normalized(Current);
        }

        float Normalized(int page) => pageCount <= 1 ? 0f : page / (float)(pageCount - 1);

        public void GoTo(int page, bool instant)
        {
            Current = Mathf.Clamp(page, 0, pageCount - 1);
            target = Normalized(Current);
            dragging = false;
            if (instant) scroll.horizontalNormalizedPosition = target;
        }

        public void OnBeginDrag(PointerEventData e) => dragging = true;

        public void OnEndDrag(PointerEventData e)
        {
            dragging = false;
            float pos = scroll.horizontalNormalizedPosition * (pageCount - 1);
            float moved = pos - Current;
            int next = Current;
            if (moved > SwipeThreshold) next = Current + 1;
            else if (moved < -SwipeThreshold) next = Current - 1;
            GoTo(next, false);
        }

        void LateUpdate()
        {
            if (scroll == null) return;
            if (!initialized)
            {
                // 레이아웃이 잡힌 뒤 첫 프레임에 시작 페이지로 맞춘다
                initialized = true;
                scroll.horizontalNormalizedPosition = target;
                return;
            }
            if (dragging) return;
            float pos = scroll.horizontalNormalizedPosition;
            if (Mathf.Abs(pos - target) < 0.0005f)
            {
                if (pos != target) scroll.horizontalNormalizedPosition = target;
                return;
            }
            scroll.horizontalNormalizedPosition = Mathf.Lerp(pos, target, 1f - Mathf.Exp(-16f * Time.unscaledDeltaTime));
        }
    }
}
