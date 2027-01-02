using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 로비 화면. 장비 / 숲 / 도감 세 페이지를 좌우로 밀어 넘기고, 아래 낱말로도 이동한다.
    /// 가운데 페이지는 고른 스테이지의 그림이 화면을 채우고, 아래 짙은 땅에 장비 · 떠난다 · 도감 세 낱말만 둔다.
    /// '떠난다'를 누르면 전투가 시작된다. 원소는 장비 페이지에서 고르고, 고른 원소는 주인공의 머리로 알 수 있다.
    /// 게임이 멈춘 상태(timeScale 0)에서 동작하므로 연출은 unscaled time을 쓴다.
    /// </summary>
    public class LobbyUI : MonoBehaviour
    {
        const int PageEquip = 0, PageBattle = 1, PageCodex = 2, PageCount = 3;
        const float TabHeight = 230f;
        static readonly string[] TabNames = { "장비", "떠난다", "도감" };
        static readonly Color PanelColor = UiColor.Rgb(0x2c3b41);
        static readonly Color TextDim = UiColor.Rgb(0xdfe6d2);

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
        readonly Text[] tabLabels = new Text[PageCount];

        // 전투 페이지
        const float HeroFootY = 0.185f, HeroSize = 0.43f;   // 풍경 그림 안에서 발 높이와 폭
        Image sceneHero, sceneGlow, heroImage, topFade;
        int stageIndex;
        Element slotA, slotB;
        Text stageName;
        Image logo;
        readonly List<Graphic> inked = new List<Graphic>();   // 풍경 위에 바로 놓이는 글자와 기호. 밤에는 밝은 색이 된다
        RectTransform elementMark;
        Image elementIcon;
        Text elementText;
        GameObject stageLock;
        Button prevButton, nextButton;
        ButtonPress startPress;
        readonly List<Image> dots = new List<Image>();
        readonly ElementRow equipElements = new ElementRow();

        // 장비 페이지
        readonly Dictionary<EquipSlot, Image> slotIcons = new Dictionary<EquipSlot, Image>();
        readonly Dictionary<EquipSlot, Image> slotBacks = new Dictionary<EquipSlot, Image>();
        readonly Dictionary<EquipSlot, Text> slotLabels = new Dictionary<EquipSlot, Text>();
        readonly Dictionary<EquipSlot, Image> slotFrames = new Dictionary<EquipSlot, Image>();
        readonly List<GameObject> inventoryTiles = new List<GameObject>();
        readonly Text[] statValues = new Text[5];
        RectTransform inventoryGrid, stand, rune, hero, heroGlow, heroShade;
        readonly List<RectTransform> standSlots = new List<RectTransform>();   // 왼쪽·오른쪽 번갈아, 위에서 아래로
        float standHeight = -1f;
        Text equipInfo, equipCount, elementNote;
        RectTransform bagLine, mergeAll;
        readonly Text[] bagWords = new Text[2];
        readonly Image[] bagDots = new Image[2];     // 합성할 것이 있다는 표시
        int bagTab;                                 // 0 = 장비, 1 = 원소

        // 도감 페이지
        Text codexInfo;

        public static LobbyUI Create(Transform canvas, GameManager manager, Action<Element, Element, int> startRun)
        {
            Image back = UIFactory.Image("LobbyUI", canvas, null, UiColor.Ink, false, true);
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
        /// <summary>테스트용: 스테이지가 새로 열렸을 때 자물쇠를 바로 치운다</summary>
        public void DebugRefreshStage() => RefreshBattle(true);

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

        /// <summary>가운데 페이지에는 스테이지 풍경, 나머지 페이지에는 안개 낀 숲 그림을 깐다</summary>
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
            // 제목이 놓이는 위쪽만 안개로 조금 더 밝힌다
            topFade = UIFactory.Image("TopFade", battleLayer.transform, ui.fade, UiColor.Alpha(UiColor.Fog, 0.45f));
            UIFactory.Top(topFade.rectTransform, 0f, 330f, 4000f, 660f);
            topFade.rectTransform.localScale = new Vector3(1f, -1f, 1f);

            roomLayer = MakeLayer("Room");
            MakeCover("Picture", roomLayer.transform, ui.lobbyBack);
            Image veil = UIFactory.Image("Veil", roomLayer.transform, null, UiColor.Alpha(UiColor.Fog, 0.35f));
            UIFactory.Stretch(veil.rectTransform);
        }

        /// <summary>풍경 속에 서 있는 주인공. 풍경 그림에 붙어 있어 화면 비율이 달라도 땅 위에 선다.</summary>
        void BuildSceneHero()
        {
            sceneGlow = UIFactory.Image("HeroGlow", sceneFront.transform, db.softCircle, Color.clear);
            Anchor(sceneGlow.rectTransform, 0.5f, HeroFootY + 0.13f, 0.62f, 0.31f, 0.5f);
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

            // 고른 낱말 밑의 줄. 페이지를 미는 만큼 옆으로 미끄러진다
            tabOn = UIFactory.Image("On", bar.transform, db.ui.tabOn, UiColor.Flame).rectTransform;

            for (int i = 0; i < PageCount; i++)
            {
                Image area = UIFactory.Image(i == PageBattle ? "Start" : "Tab" + i, bar.transform, null, new Color(0f, 0f, 0f, 0f), false, true);
                RectTransform rt = area.rectTransform;
                rt.anchorMin = new Vector2(i / (float)PageCount, 0f);
                rt.anchorMax = new Vector2((i + 1) / (float)PageCount, 1f);
                rt.offsetMin = Vector2.zero;
                rt.offsetMax = Vector2.zero;
                tabLabels[i] = UIFactory.Label("Label", rt, TabNames[i], 96, UiColor.MenuOff);
                tabLabels[i].horizontalOverflow = HorizontalWrapMode.Overflow;
                UIFactory.Bottom(tabLabels[i].rectTransform, 0f, 142f, 350f, 120f);

                int page = i;
                Button button = UIFactory.MakeButton(area.gameObject, area);
                if (page == PageBattle)
                {
                    startPress = button.GetComponent<ButtonPress>();
                    button.onClick.AddListener(OnCenterWord);
                }
                else button.onClick.AddListener(() => pager.GoTo(page, false));
            }
        }

        /// <summary>가운데 낱말: 숲에 있을 때는 전투를 시작하고, 다른 페이지에서는 숲으로 돌아온다</summary>
        void OnCenterWord()
        {
            if (pager.Current == PageBattle) StartRun();
            else pager.GoTo(PageBattle, false);
        }

        void Update()
        {
            float pos = pager.Position;
            UIFactory.Place(tabOn, new Vector2((pos + 0.5f) / PageCount, 0f), new Vector2(0.5f, 0.5f), new Vector2(0f, 72f), new Vector2(Mathf.Lerp(270f, 200f, Mathf.Abs(pos - PageBattle)), 20f));
            bool home = pager.Current == PageBattle, ready = home && StageUnlocked;
            tabLabels[PageBattle].text = ready ? TabNames[PageBattle] : home ? "잠겨 있음" : "돌아가기";
            for (int i = 0; i < PageCount; i++)
            {
                float w = Mathf.Clamp01(1f - Mathf.Abs(pos - i)), size = Mathf.Lerp(0.6f, i == PageBattle ? 1f : 0.86f, w);
                if (i == PageBattle && home && !ready) size *= 0.8f;
                tabLabels[i].rectTransform.localScale = new Vector3(size, size, 1f);
                tabLabels[i].color = Color.Lerp(UiColor.MenuOff, UiColor.MenuOn, i == PageBattle && !ready ? 0f : w);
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
            // 떠날 수 있을 때만 가운데 낱말이 천천히 숨 쉬듯 움직인다
            startPress.Rest = ready ? 1f + 0.02f * Mathf.Sin(t * 3f) : 1f;
            startPress.ClickSound = ready ? Sfx.Start : Sfx.Tap;
        }

        // ------------------------------------------------------------------ 전투 페이지

        void BuildBattlePage(RectTransform page)
        {
            UiArt ui = db.ui;

            logo = UIFactory.Image("Logo", page, ui.logo, Color.white);
            logo.preserveAspect = true;
            UIFactory.Top(logo.rectTransform, 0f, 190f, 880f, 368f);

            // 보이는 기호보다 넓은 영역이 눌린다
            Image gearHit = UIFactory.Image("Settings", page, null, new Color(0f, 0f, 0f, 0f), false, true);
            UIFactory.Place(gearHit.rectTransform, Vector2.one, new Vector2(0.5f, 0.5f), new Vector2(-72f, -70f), new Vector2(130f, 124f));
            Image gear = UIFactory.Image("Glyph", gearHit.transform, ui.gear, UiColor.Ink);
            UIFactory.Center(gear.rectTransform, 0f, 0f, 70f, 70f);
            UIFactory.MakeButton(gearHit.gameObject, gear).onClick.AddListener(() => gm.OpenSettings());

            // 왼쪽 위의 상점
            Image shopHit = UIFactory.Image("Shop", page, null, new Color(0f, 0f, 0f, 0f), false, true);
            UIFactory.Place(shopHit.rectTransform, new Vector2(0f, 1f), new Vector2(0.5f, 0.5f), new Vector2(82f, -80f), new Vector2(150f, 150f));
            Image stall = UIFactory.Image("Glyph", shopHit.transform, ui.shop, UiColor.Ink);
            UIFactory.Center(stall.rectTransform, 0f, 14f, 78f, 78f);
            Text shopName = UIFactory.Label("Name", shopHit.transform, "상점", 34, UiColor.Ink);
            UIFactory.Center(shopName.rectTransform, 0f, -44f, 150f, 44f);
            UIFactory.MakeButton(shopHit.gameObject, stall).onClick.AddListener(() => gm.OpenShop());

            stageName = UIFactory.Label("Name", page, "", 54, UiColor.Ink);
            UIFactory.Top(stageName.rectTransform, 0f, 380f, 420f, 70f);

            // 이 맵의 속성: 몬스터가 모두 이 속성이라, 같은 원소로 가면 약해진다는 것을 미리 알려 준다
            elementMark = UIFactory.Rect("Element", page);
            UIFactory.Top(elementMark, 0f, 486f, 760f, 56f);
            elementIcon = UIFactory.Image("Icon", elementMark, null, Color.white);
            elementText = UIFactory.Label("Text", elementMark, "", 34, UiColor.Soft, TextAnchor.MiddleLeft).Outlined(3f, UiColor.Alpha(UiColor.Paper, 0.75f));

            // 잠금 표시
            RectTransform lockRoot = UIFactory.Rect("Lock", page);
            UIFactory.Bottom(lockRoot, 0f, 330f, 900f, 420f);
            stageLock = lockRoot.gameObject;
            Image halo = UIFactory.Image("Halo", lockRoot, db.softCircle, UiColor.Alpha(UiColor.Fog, 0.8f));
            UIFactory.Center(halo.rectTransform, 0f, 50f, 640f, 440f);
            Image lockIcon = UIFactory.Image("Icon", lockRoot, db.lockIcon, Color.white);
            UIFactory.Center(lockIcon.rectTransform, 0f, 56f, 190f, 190f);
            Text lockText = UIFactory.Label("Text", lockRoot, "이전 스테이지를 클리어하면 열려요", 42, UiColor.Ink).Outlined(4f, UiColor.Paper);
            UIFactory.Center(lockText.rectTransform, 0f, -88f, 900f, 60f);

            inked.AddRange(new Graphic[] { gear, stall, shopName, stageName });

            // 좌우 화살표
            prevButton = MakeArrow(page, true, () => ChangeStage(-1));
            nextButton = MakeArrow(page, false, () => ChangeStage(1));
            // 챕터 안에서 몇 번째 스테이지인지 보여 주는 점
            for (int i = 0; i < StageData.PerChapter; i++)
            {
                Image dot = UIFactory.Image("Dot", page, ui.disc, Color.white);
                UIFactory.Top(dot.rectTransform, (i - (StageData.PerChapter - 1) * 0.5f) * 32f, 434f, 16f, 16f);
                dots.Add(dot);
            }

        }

        Button MakeArrow(Transform parent, bool left, Action onClick)
        {
            Image hit = UIFactory.Image(left ? "Prev" : "Next", parent, null, new Color(0f, 0f, 0f, 0f), false, true);
            UIFactory.Top(hit.rectTransform, left ? -250f : 250f, 380f, 150f, 130f);
            Image glyph = UIFactory.Image("Glyph", hit.transform, db.ui.chevron, UiColor.Ink);
            UIFactory.Center(glyph.rectTransform, 0f, 0f, 58f, 58f);
            inked.Add(glyph);
            if (left) glyph.rectTransform.localScale = new Vector3(-1f, 1f, 1f);
            Button button = UIFactory.MakeButton(hit.gameObject, glyph);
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
        }

        bool StageUnlocked => stageIndex <= SaveData.UnlockedStage;

        void RefreshBattle(bool instant)
        {
            bool night = db.stages.Count > 0 && db.stages[stageIndex].night;
            Color ink = night ? UiColor.Paper : UiColor.Ink;
            if (db.stages.Count > 0)
            {
                StageData stage = db.stages[stageIndex];
                stageName.text = db.StageTitle(stageIndex);
                ShowScene(stage, instant);
                gm.PreviewStage(stage);
            }
            stageLock.SetActive(!StageUnlocked);
            prevButton.gameObject.SetActive(stageIndex > 0);
            nextButton.gameObject.SetActive(stageIndex < db.stages.Count - 1);
            for (int i = 0; i < inked.Count; i++) inked[i].color = ink;
            logo.sprite = night && db.ui.logoLight != null ? db.ui.logoLight : db.ui.logo;
            topFade.color = UiColor.Alpha(db.stages.Count > 0 ? Color.Lerp(UiColor.Fog, db.stages[stageIndex].gradeLight, db.stages[stageIndex].grade) : UiColor.Fog, night ? 0f : 0.45f);
            int chapter = stageIndex / StageData.PerChapter * StageData.PerChapter;
            for (int i = 0; i < dots.Count; i++)
            {
                bool on = chapter + i == stageIndex;
                dots[i].enabled = chapter + i < db.stages.Count;
                dots[i].color = UiColor.Alpha(ink, on ? 1f : night ? 0.45f : 0.3f);
                dots[i].rectTransform.sizeDelta = Vector2.one * (on ? 18f : 13f);
            }
            equipElements.Show(db, slotA, slotB);
            RefreshElementMark();

            // 주인공의 머리와 불빛은 첫 번째 원소를 따른다
            HeroLook look = db.LookOf(slotA);
            sceneHero.sprite = heroImage.sprite = db.PortraitOf(slotA);
            sceneGlow.color = UiColor.Alpha(look != null ? look.light : Color.white, 0.6f);
            heroGlow.GetComponent<Image>().color = UiColor.Alpha(look != null ? look.light : Color.white, 0.75f);
        }

        void RefreshElementMark()
        {
            Element e = db.stages.Count > 0 ? db.stages[stageIndex].element : Element.None;
            bool show = ElementInfo.IsPlayable(e);
            elementMark.gameObject.SetActive(show);
            if (!show) return;
            string name = ElementInfo.Name(e);
            bool weak = slotA == e || slotB == e;
            elementIcon.sprite = ElementInfo.Emblem(db, e);
            elementText.text = weak ? name + " 속성 맵, 내 " + name + " 공격 -" + Mathf.RoundToInt((1f - db.config.sameElementDamage) * 100f) + "%" : name + " 속성 맵";
            elementText.color = weak ? UiColor.Combo : UiColor.Soft;
            // 그림과 글자를 한 덩어리로 가운데에 둔다
            const float Icon = 50f, Gap = 10f;
            float width = elementText.preferredWidth, left = -(Icon + Gap + width) * 0.5f;
            UIFactory.Center(elementIcon.rectTransform, left + Icon * 0.5f, 0f, Icon, Icon);
            UIFactory.Center(elementText.rectTransform, left + Icon + Gap + width * 0.5f, 0f, width + 4f, 50f);
        }

        /// <summary>새 풍경이 이전 풍경 위로 서서히 드러난다</summary>
        void ShowScene(StageData stage, bool instant)
        {
            Sprite sprite = stage.preview;
            motes.SetStyle(stage.moteColor, stage.moteSpeed);
            Color tint = StageUnlocked ? Color.white : new Color(0.8f, 0.86f, 0.86f);
            if (sceneFront.sprite == sprite && sceneFront.color == tint) return;
            SetCover(sceneBack, instant ? sprite : sceneFront.sprite);
            sceneBack.color = instant ? tint : sceneFront.color;
            SetCover(sceneFront, sprite);
            sceneFront.color = tint;
            // 잠긴 스테이지에는 주인공 대신 자물쇠를 보여 준다
            sceneHero.enabled = sceneGlow.enabled = StageUnlocked;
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
            heroGlow = UIFactory.Image("Glow", stand, db.softCircle, Color.clear).rectTransform;
            rune = UIFactory.Image("Rune", stand, ui.rune, UiColor.Rgb(0x6f968a, 0.75f)).rectTransform;
            heroShade = UIFactory.Image("Ground", stand, db.softCircle, UiColor.Alpha(UiColor.Ink, 0.35f)).rectTransform;
            heroImage = UIFactory.Image("Hero", stand, ui.hero, Color.white);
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
            RectTransform stats = UIFactory.Panel("Stats", page, ui.panel, 0.35f);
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
            RectTransform elements = UIFactory.Panel("Elements", page, ui.panel, 0.35f);
            UIFactory.Bottom(elements, 0f, 887f, 1000f, 154f);
            Text title = UIFactory.Label("Title", elements, "원소", 42, UiColor.Ink, TextAnchor.MiddleLeft);
            UIFactory.Place(title.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(46f, 22f), new Vector2(240f, 56f));
            Text hint = UIFactory.Label("Hint", elements, "눌러서 변경", 28, UiColor.Dim, TextAnchor.MiddleLeft);
            UIFactory.Place(hint.rectTransform, new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(46f, -26f), new Vector2(240f, 40f));
            equipElements.Build(elements, db, 306f, 122f, 88f, () => ToggleElementSlot(true), () => ToggleElementSlot(false));

            // 보유 장비
            RectTransform bag = UIFactory.Panel("Bag", page, ui.panel, 0.35f);
            UIFactory.Bottom(bag, 0f, 416f, 1000f, 764f);
            // 장비·원소를 바꿔 보는 낱말. 줄은 고른 쪽 아래에 놓인다
            bagLine = UIFactory.Image("On", bag, ui.tabOn, UiColor.Flame).rectTransform;
            bagWords[0] = MakeBagWord(bag, 0, "장비", 46f);
            bagWords[1] = MakeBagWord(bag, 1, "원소", 196f);
            equipCount = UIFactory.Label("Count", bag, "", 30, UiColor.Dim, TextAnchor.MiddleRight);
            UIFactory.Place(equipCount.rectTransform, new Vector2(1f, 1f), new Vector2(1f, 0.5f), new Vector2(-46f, -52f), new Vector2(420f, 44f));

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
            equipInfo = UIFactory.Label("Text", info.transform, "", 32, UiColor.Soft).Fit(22);
            UIFactory.Stretch(equipInfo.rectTransform, 24f, 4f, 24f, 4f);
            Button merge = UIFactory.BigButton("MergeAll", bag, "모두 합성", 50, out _, out _);
            mergeAll = (RectTransform)merge.transform;
            UIFactory.Bottom(mergeAll, 0f, 70f, 620f, 116f);
            merge.onClick.AddListener(MergeAll);

            // 어느 맵에서 어떤 원소가 잘 나오는지
            elementNote = UIFactory.Label("ElementNote", bag, ElementSources(), 36, UiColor.Soft);
            elementNote.lineSpacing = 1.25f;
            UIFactory.Top(elementNote.rectTransform, 0f, 494f, 900f, 260f);
        }

        Text MakeBagWord(Transform bag, int index, string word, float x)
        {
            Button button = UIFactory.Button(index == 0 ? "BagEquipment" : "BagElements", bag, null, new Color(0f, 0f, 0f, 0f), out Image hit);
            UIFactory.Place(hit.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 0.5f), new Vector2(x - 16f, -54f), new Vector2(136f, 92f));
            Text label = UIFactory.Label("Label", hit.transform, word, 46, UiColor.Ink);
            UIFactory.Stretch(label.rectTransform);
            bagDots[index] = UIFactory.Image("Dot", hit.transform, db.ui.disc, UiColor.Leaf);
            UIFactory.Center(bagDots[index].rectTransform, 58f, 24f, 24f, 24f);
            button.onClick.AddListener(() =>
            {
                bagTab = index;
                RefreshEquipment();
            });
            return label;
        }

        string ElementSources()
        {
            string text = "스테이지에서 이기면 원소를 얻어요";
            for (int i = 0; i < Mathf.Min(StageData.PerChapter, db.stages.Count); i++)   // 챕터가 달라도 맵의 속성은 같다
                text += "\n" + db.stages[i].region + ":  " + (ElementInfo.IsPlayable(db.stages[i].element) ? ElementInfo.Name(db.stages[i].element) + " 원소가 잘 나와요" : "세 원소가 고르게 나와요");
            return text;
        }

        /// <summary>남는 높이에 맞춰 주인공과 장착 칸을 키운다 (긴 화면에서 가운데가 비어 보이지 않게)</summary>
        void LayoutStand(float height)
        {
            standHeight = height;
            float k = Mathf.Clamp(height / 640f, 0.85f, 1.32f);
            UIFactory.Center(heroGlow, 0f, 0f, 860f * k, 760f * k);
            UIFactory.Center(rune, 0f, 0f, 560f * k, 560f * k);
            UIFactory.Center(heroShade, 0f, -232f * k, 330f * k, 64f * k);
            UIFactory.Place(hero, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.1f), new Vector2(0f, -236f * k), new Vector2(560f * k, 560f * k));
            float size = 160f * Mathf.Min(k, 1.15f), step = 188f * k;
            for (int i = 0; i < standSlots.Count; i++)
            {
                float x = 498f - size * 0.5f;
                UIFactory.Center(standSlots[i], i % 2 == 0 ? -x : x, step * (1 - i / 2), size, size);
            }
        }

        void MakeEquipSlot(Transform parent, EquipSlot slot)
        {
            Button button = UIFactory.Button("Slot_" + slot, parent, db.ui.disc, UiColor.Rgb(0xf1efdc, 0.92f), out Image bg);
            bg.type = Image.Type.Simple;
            standSlots.Add(bg.rectTransform);
            Text label = UIFactory.Label("Label", bg.transform, EquipmentData.SlotName(slot), 28, UiColor.Dim);
            UIFactory.Stretch(label.rectTransform);
            Image frame = UIFactory.Image("Frame", bg.transform, db.ui.discLine, UiColor.FrameGold);
            UIFactory.Stretch(frame.rectTransform, -5f, -5f, -5f, -5f);
            Image icon = UIFactory.Image("Icon", bg.transform, null, Color.white);
            icon.preserveAspect = true;
            icon.rectTransform.anchorMin = new Vector2(0.09f, 0.10f);
            icon.rectTransform.anchorMax = new Vector2(0.91f, 0.92f);
            icon.rectTransform.offsetMin = icon.rectTransform.offsetMax = Vector2.zero;
            slotLabels[slot] = label;
            slotBacks[slot] = bg;
            slotIcons[slot] = icon;
            slotFrames[slot] = frame;
            button.onClick.AddListener(() =>
            {
                EquipmentData item = Inventory.Equipped(db, slot);
                if (item != null) gm.OpenItem(new ItemStack(item, Grade.Normal));
            });
        }

        /// <summary>합성·구매·장착으로 가진 것이 바뀌었을 때</summary>
        public void RefreshItems() => RefreshEquipment();

        void MergeAll()
        {
            List<ItemStack> made = Inventory.MergeAll(db);
            if (made.Count == 0) return;
            gm.RefreshItems();
            gm.ShowItems("합성 성공!", made);
        }

        void RefreshEquipment()
        {
            int worn = 0;
            foreach (KeyValuePair<EquipSlot, Image> pair in slotIcons)
            {
                EquipmentData item = Inventory.Equipped(db, pair.Key);
                pair.Value.sprite = item != null ? item.icon : null;
                pair.Value.enabled = item != null;
                slotLabels[pair.Key].enabled = item == null;
                slotBacks[pair.Key].color = item != null ? GradeInfo.BackOf(Inventory.Best(item.Id)) : UiColor.Rgb(0xf1efdc, 0.92f);
                slotFrames[pair.Key].color = item != null ? GradeInfo.ColorOf(Inventory.Best(item.Id)) : UiColor.Frame;
                if (item != null) worn++;
            }

            for (int i = 0; i < inventoryTiles.Count; i++) Destroy(inventoryTiles[i]);
            inventoryTiles.Clear();
            bool elements = bagTab == 1, equipMerge = false, elementMerge = false;
            for (int i = 0; i < db.equipment.Count; i++)
            {
                if (db.equipment[i] == null) continue;
                var kind = new ItemStack(db.equipment[i], Grade.Normal);
                equipMerge |= Inventory.TryMergeable(kind.Id, out _);
                if (!elements) AddTile(kind);
            }
            for (int i = 0; i < ElementInfo.Playable.Length; i++)
            {
                var kind = new ItemStack(ElementInfo.Playable[i], Grade.Normal);
                elementMerge |= Inventory.TryMergeable(kind.Id, out _);
                if (elements) AddTile(kind);
            }

            bagDots[0].enabled = equipMerge;
            bagDots[1].enabled = elementMerge;
            for (int i = 0; i < bagWords.Length; i++) bagWords[i].color = i == bagTab ? UiColor.Ink : UiColor.Rgb(0x9aa99c);
            UIFactory.Place(bagLine, new Vector2(0f, 1f), new Vector2(0.5f, 0.5f), new Vector2(98f + bagTab * 150f, -92f), new Vector2(108f, 14f));
            equipCount.text = elements ? "같은 원소 스킬이 강해져요" : "장착 " + worn + " / " + slotIcons.Count;
            elementNote.enabled = elements;
            bool any = equipMerge || elementMerge;
            mergeAll.gameObject.SetActive(any);
            equipInfo.transform.parent.gameObject.SetActive(!any);
            equipInfo.text = elements ? "같은 등급 " + db.config.growth.mergeCount + "개를 모으면 합성할 수 있어요" : "장비를 누르면 효과와 등급을 볼 수 있어요";

            EquipmentBonus bonus = EquipmentBonus.Compute(db);
            ShowStat(0, bonus.maxHp, "+");
            ShowStat(1, bonus.damage, "+");
            ShowStat(2, bonus.cooldown, "-");
            ShowStat(3, bonus.moveSpeed, "+");
            ShowStat(4, bonus.area, "+");
        }

        /// <summary>칸 전체가 눌리지만, 보이는 것은 아이콘과 이름뿐이다</summary>
        void AddTile(ItemStack kind)
        {
            bool owned = Inventory.Owned(kind.Id);
            kind.grade = Inventory.Best(kind.Id);
            bool equipped = !kind.IsElement && Inventory.Equipped(db, kind.equipment.slot) == kind.equipment;
            Button button = UIFactory.Button("Item", inventoryGrid, null, new Color(0f, 0f, 0f, 0f), out Image bg);
            Image icon = ItemTile.Create(bg.transform, db, kind, 176f, owned);
            UIFactory.Top(icon.rectTransform, 0f, 102f, 176f, 176f);
            button.targetGraphic = icon;
            if (Inventory.TryMergeable(kind.Id, out _)) ItemTile.Badge(icon, db.ui.chevron, UiColor.Leaf, 90f);
            else if (equipped) ItemTile.Badge(icon, db.ui.check, UiColor.Flame);
            Text name = UIFactory.Label("Name", bg.transform, kind.Name, 30, equipped || kind.IsElement ? UiColor.Ink : UiColor.Dim).Fit(20);
            UIFactory.Top(name.rectTransform, 0f, 232f, 222f, 44f);
            button.onClick.AddListener(() => gm.OpenItem(kind));
            inventoryTiles.Add(bg.gameObject);
        }

        void ShowStat(int index, float value, string sign)
        {
            statValues[index].text = (value > 0f ? sign : "") + EquipmentData.Percent(value);
            statValues[index].color = value > 0f ? UiColor.Gold : UiColor.Rgb(0x9aa99c);
        }

        // ------------------------------------------------------------------ 도감 페이지

        void BuildCodexPage(RectTransform page)
        {
            Text title = UIFactory.Label("Title", page, "스킬 도감", 48, UiColor.Ink, TextAnchor.MiddleCenter);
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
                string tag = ElementInfo.Name(skill.element) + (skill.kind == SkillKind.Ultimate ? ", 궁극기" : ", 일반기");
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

    /// <summary>원소 두 개와 조합 이름을 나란히 보여 주는 줄 </summary>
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
            Image plus = UIFactory.Image("Plus", parent, db.ui.plus, UiColor.Dim);
            Place(plus.rectTransform, x + half, 0f, 40f, 40f);
            iconB = MakeOrb(parent, x + half * 2f, size, onB);
            float textX = x + half * 2f + size * 0.5f + 34f;
            combo = UIFactory.Label("Combo", parent, "", 46, UiColor.Ink, TextAnchor.MiddleLeft);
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
