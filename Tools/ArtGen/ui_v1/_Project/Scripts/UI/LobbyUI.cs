using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 로비 화면. 장비 / 전투 / 도감 세 페이지를 좌우로 밀어 넘기고, 하단 탭으로도 이동한다.
    /// 전투 페이지에서 스테이지와 원소 슬롯 2개를 고르고 시작한다.
    /// 게임이 멈춘 상태(timeScale 0)에서 동작하므로 연출은 unscaled time을 쓴다.
    /// </summary>
    public class LobbyUI : MonoBehaviour
    {
        const int PageEquip = 0, PageBattle = 1, PageCodex = 2, PageCount = 3;
        static readonly string[] TabNames = { "장비", "전투", "도감" };
        static readonly Color PanelColor = new Color(0.11f, 0.13f, 0.21f, 1f);
        static readonly Color Gold = new Color(1f, 0.85f, 0.35f);
        static readonly Color TextDim = new Color(0.78f, 0.77f, 0.9f);

        GameManager gm;
        GameDatabase db;
        RectTransform root;
        LobbyPager pager;
        Action<Element, Element, int> onStart;

        // 탭
        readonly RectTransform[] tabRects = new RectTransform[PageCount];
        readonly Image[] tabBacks = new Image[PageCount];
        readonly Text[] tabLabels = new Text[PageCount];

        // 전투 페이지
        int stageIndex;
        Element slotA, slotB;
        Text stageNumber, stageName, stageDesc, comboText, startLabel;
        Image stagePreview, slotAIcon, slotBIcon, startBack;
        Text comboDetail;
        GameObject stageLock;
        Button prevButton, nextButton;
        RectTransform rune;

        // 장비 페이지
        readonly Dictionary<EquipSlot, Image> slotIcons = new Dictionary<EquipSlot, Image>();
        readonly Dictionary<EquipSlot, Image> slotFrames = new Dictionary<EquipSlot, Image>();
        readonly List<GameObject> inventoryTiles = new List<GameObject>();
        RectTransform inventoryGrid;
        Text bonusText, equipInfo, equipComboText;
        Image equipSlotAIcon, equipSlotBIcon;

        // 도감 페이지
        Text codexInfo;

        public static LobbyUI Create(Transform canvas, GameManager manager, Action<Element, Element, int> startRun)
        {
            Image back = UIFactory.Image("LobbyUI", canvas, null, new Color(0.05f, 0.05f, 0.12f, 1f), false, true);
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

        // ------------------------------------------------------------------ 구성

        void Build()
        {
            // 배경 그림: 화면 비율이 달라도 빈틈 없이 덮는다 (남는 쪽은 잘린다)
            // 탭 바에 가리는 아래쪽은 빼고 맞춰, 그림 속 마법사가 버튼 뒤로 숨지 않게 한다
            RectTransform sceneArea = UIFactory.Rect("SceneArea", root);
            UIFactory.Stretch(sceneArea, 0f, 0f, 0f, 190f);
            Image scene = UIFactory.Image("Scene", sceneArea, db.ui.lobbyBack, Color.white);
            var fit = scene.gameObject.AddComponent<AspectRatioFitter>();
            fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
            if (scene.sprite != null) fit.aspectRatio = scene.sprite.rect.width / scene.sprite.rect.height;
            root.gameObject.AddComponent<Fireflies>().Init(root, db.softCircle);

            RectTransform safe = UIFactory.SafeArea(root);

            // 상단 제목
            UIFactory.Ribbon("Title", safe, "원소 마법사", 58, 700f, out Image titleBack);
            UIFactory.Place(titleBack.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -10f), new Vector2(700f, 132f));

            // 페이지 영역 (가로 스크롤 + 스냅)
            RectTransform view = UIFactory.Rect("Pages", safe);
            UIFactory.Stretch(view, 0f, 140f, 0f, 220f);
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
            BuildCodexPage(MakePage(content, PageCodex));
            BuildTabs(safe);

            stageIndex = Mathf.Clamp(SaveData.SelectedStage, 0, Mathf.Max(0, db.stages.Count - 1));
            slotA = ElementInfo.IsPlayable(SaveData.SlotA) ? SaveData.SlotA : Element.Fire;
            slotB = ElementInfo.IsPlayable(SaveData.SlotB) ? SaveData.SlotB : Element.Water;
            RefreshBattle();
            RefreshEquipment();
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
            bar.rectTransform.offsetMax = new Vector2(0f, 200f);

            // 판을 화면보다 크게 깔아 위쪽 테두리만 보이게 한다 (아래 안전 영역까지 덮는다)
            Image board = UIFactory.Image("Board", bar.transform, db.ui.panelDark, Color.white, true);
            UIFactory.Stretch(board.rectTransform, -60f, -4f, -60f, -260f);

            Sprite[] icons = { db.tabEquipIcon, db.tabBattleIcon, db.tabCodexIcon };
            for (int i = 0; i < PageCount; i++)
            {
                Button button = UIFactory.Button("Tab" + i, bar.transform, db.ui.buttonAlt, Color.white, out Image bg);
                RectTransform rt = bg.rectTransform;
                rt.anchorMin = new Vector2(i / (float)PageCount, 0f);
                rt.anchorMax = new Vector2((i + 1) / (float)PageCount, 1f);
                rt.offsetMin = new Vector2(12f, 12f);
                rt.offsetMax = new Vector2(-12f, -22f);
                tabRects[i] = rt;
                tabBacks[i] = bg;

                Image icon = UIFactory.Image("Icon", rt, icons[i], Color.white);
                icon.preserveAspect = true;
                UIFactory.Place(icon.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -6f), new Vector2(96f, 96f));
                tabLabels[i] = UIFactory.Label("Label", rt, TabNames[i], 36, Color.white, TextAnchor.LowerCenter, FontStyle.Bold, true);
                UIFactory.Stretch(tabLabels[i].rectTransform, 0f, 0f, 0f, 18f);

                int page = i;
                button.onClick.AddListener(() => pager.GoTo(page, false));
            }
        }

        void Update()
        {
            // 현재 페이지의 탭을 키우고 밝게 (탕탕특공대식 강조)
            float dt = Time.unscaledDeltaTime;
            for (int i = 0; i < PageCount; i++)
            {
                bool on = i == pager.Current;
                float scale = Mathf.Lerp(tabRects[i].localScale.x, on ? 1.05f : 0.95f, 1f - Mathf.Exp(-16f * dt));
                tabRects[i].localScale = new Vector3(scale, scale, 1f);
                tabBacks[i].sprite = on ? db.ui.button : db.ui.buttonAlt;
                tabLabels[i].color = on ? Color.white : TextDim;
            }
            if (rune != null) rune.Rotate(0f, 0f, -6f * dt);
            // 시작할 수 있을 때만 버튼이 천천히 숨 쉬듯 움직인다
            float breathe = StageUnlocked ? 1f + 0.018f * Mathf.Sin(Time.unscaledTime * 3.2f) : 1f;
            startBack.rectTransform.localScale = new Vector3(breathe, breathe, 1f);
        }

        // ------------------------------------------------------------------ 전투 페이지

        void BuildBattlePage(RectTransform page)
        {
            UiArt ui = db.ui;

            // 스테이지 카드: 풍경 그림 위에 적들, 아래쪽에 이름 리본과 설명
            Image card = UIFactory.Image("StageCard", page, ui.panel, Color.white, true);
            UIFactory.Place(card.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -14f), new Vector2(940f, 730f));

            RectTransform previewRoot = UIFactory.Rect("Preview", card.transform);
            UIFactory.Place(previewRoot, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -15f), new Vector2(910f, 470f));
            previewRoot.gameObject.AddComponent<RectMask2D>();
            stagePreview = UIFactory.Image("Scene", previewRoot, null, Color.white);
            UIFactory.Place(stagePreview.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(910f, 477f));
            if (db.spawnTable.Count > 1) PlaceSprite(previewRoot, db.spawnTable[1].enemy.sprite, new Vector2(-120f, 70f), 130f, false);
            PlaceSprite(previewRoot, db.boss != null ? db.boss.sprite : null, new Vector2(165f, 5f), 300f, true);
            if (db.spawnTable.Count > 2) PlaceSprite(previewRoot, db.spawnTable[2].enemy.sprite, new Vector2(-85f, -85f), 165f, true);
            if (db.spawnTable.Count > 0) PlaceSprite(previewRoot, db.spawnTable[0].enemy.sprite, new Vector2(-255f, -90f), 130f, true);

            // 그림 위에 판의 테두리를 다시 얹어 모서리 금장식이 그림을 덮게 한다
            Image frame = UIFactory.Image("Frame", card.transform, ui.panelFrame, Color.white, true);
            UIFactory.Stretch(frame.rectTransform);

            stageNumber = UIFactory.Pill("Number", card.transform, "스테이지 1", 32, new Color(1f, 0.72f, 0.28f), out Image numberBack);
            UIFactory.Place(numberBack.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 0.5f), new Vector2(0f, -20f), new Vector2(230f, 60f));
            stageName = UIFactory.Ribbon("Name", card.transform, "", 58, 620f, out Image nameBack);
            UIFactory.Place(nameBack.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 0.5f), new Vector2(0f, -492f), new Vector2(620f, 132f));

            stageDesc = UIFactory.Label("Desc", card.transform, "", 34, UIFactory.Ink);
            stageDesc.lineSpacing = 1.15f;
            UIFactory.Place(stageDesc.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 38f), new Vector2(800f, 120f));

            // 잠금 표시
            Image lockDim = UIFactory.Image("Lock", previewRoot, null, new Color(0.02f, 0.03f, 0.07f, 0.78f));
            UIFactory.Stretch(lockDim.rectTransform);
            stageLock = lockDim.gameObject;
            Image lockIcon = UIFactory.Image("Icon", lockDim.transform, db.lockIcon, Color.white);
            UIFactory.Place(lockIcon.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 36f), new Vector2(120f, 120f));
            Text lockText = UIFactory.Label("Text", lockDim.transform, "이전 스테이지를 클리어하면 열립니다", 32, Color.white, TextAnchor.MiddleCenter, FontStyle.Normal, true);
            UIFactory.Place(lockText.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, -70f), new Vector2(640f, 50f));

            // 좌우 화살표
            prevButton = MakeArrow(card.transform, true, new Vector2(0f, 1f), new Vector2(62f, -250f), () => ChangeStage(-1));
            nextButton = MakeArrow(card.transform, false, new Vector2(1f, 1f), new Vector2(-62f, -250f), () => ChangeStage(1));

            // 원소 슬롯
            // 원소는 장비 탭에서 고른다. 여기서는 현재 조합만 보여 주고, 누르면 장비 탭으로 넘어간다.
            Image elements = UIFactory.Image("Elements", page, ui.panelDark, Color.white, true);
            UIFactory.Place(elements.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -762f), new Vector2(940f, 250f));
            Vector2 left = new Vector2(0f, 0.5f);
            slotAIcon = MakeElementSlot(elements.transform, left, new Vector2(46f, 0f), 160f, () => pager.GoTo(PageEquip, false));
            slotBIcon = MakeElementSlot(elements.transform, left, new Vector2(264f, 0f), 160f, () => pager.GoTo(PageEquip, false));
            Text plus = UIFactory.Label("Plus", elements.transform, "+", 60, Gold, TextAnchor.MiddleCenter, FontStyle.Bold, true);
            UIFactory.Place(plus.rectTransform, left, new Vector2(0.5f, 0.5f), new Vector2(235f, 2f), new Vector2(60f, 80f));
            comboText = UIFactory.Label("Combo", elements.transform, "", 46, Gold, TextAnchor.LowerLeft, FontStyle.Bold, true);
            UIFactory.Place(comboText.rectTransform, left, new Vector2(0f, 0f), new Vector2(462f, 32f), new Vector2(440f, 60f));
            comboDetail = UIFactory.Label("Detail", elements.transform, "", 30, Color.white, TextAnchor.UpperLeft, FontStyle.Bold);
            comboDetail.lineSpacing = 1.1f;
            UIFactory.Place(comboDetail.rectTransform, left, new Vector2(0f, 1f), new Vector2(462f, 28f), new Vector2(440f, 80f));
            Text slotTitle = UIFactory.Label("SlotTitle", elements.transform, "장비 탭에서 변경", 26, TextDim, TextAnchor.LowerLeft);
            UIFactory.Place(slotTitle.rectTransform, left, new Vector2(0f, 0f), new Vector2(462f, -92f), new Vector2(440f, 36f));

            // 시작 버튼
            Button start = UIFactory.Button("Start", page, ui.button, Color.white, out startBack);
            UIFactory.Place(startBack.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0.5f), new Vector2(0f, 135f), new Vector2(640f, 180f));
            startLabel = UIFactory.Label("Label", startBack.transform, "전투 시작", 70, Color.white, TextAnchor.MiddleCenter, FontStyle.Bold, true);
            UIFactory.Stretch(startLabel.rectTransform, 0f, 0f, 0f, 12f);
            start.onClick.AddListener(StartRun);
        }

        void PlaceSprite(Transform parent, Sprite sprite, Vector2 pos, float size, bool grounded)
        {
            if (sprite == null) return;
            if (grounded)
            {
                Image shadow = UIFactory.Image("Shadow", parent, db.softCircle, new Color(0f, 0f, 0.05f, 0.6f));
                UIFactory.Place(shadow.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), pos + new Vector2(0f, -size * 0.44f), new Vector2(size * 1.05f, size * 0.3f));
            }
            Image img = UIFactory.Image("Enemy", parent, sprite, Color.white);
            img.preserveAspect = true;
            UIFactory.Place(img.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), pos, new Vector2(size, size));
        }

        Button MakeArrow(Transform parent, bool flip, Vector2 anchor, Vector2 pos, Action onClick)
        {
            Button button = UIFactory.Button("Arrow", parent, db.ui.buttonAlt, Color.white, out Image bg);
            UIFactory.Place(bg.rectTransform, anchor, new Vector2(0.5f, 0.5f), pos, new Vector2(116f, 132f));
            Image glyph = UIFactory.Image("Glyph", bg.transform, db.ui.arrow, Color.white);
            UIFactory.Place(glyph.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 6f), new Vector2(84f, 84f));
            if (flip) glyph.rectTransform.localScale = new Vector3(-1f, 1f, 1f);
            button.onClick.AddListener(() => onClick());
            return button;
        }

        Image MakeElementSlot(Transform parent, Vector2 anchor, Vector2 pos, float size, Action onClick)
        {
            Button button = UIFactory.Button("ElementSlot", parent, db.ui.slot, Color.white, out Image bg);
            UIFactory.Place(bg.rectTransform, anchor, anchor, pos, new Vector2(size, size));
            Image icon = UIFactory.Image("Icon", bg.transform, null, Color.white);
            icon.preserveAspect = true;
            float pad = size * 0.1f;
            UIFactory.Stretch(icon.rectTransform, pad, pad, pad, pad);
            button.onClick.AddListener(() => onClick());
            return icon;
        }

        static Element Toggle(Element e) => ElementInfo.Next(e);

        /// <summary>장비 탭에서 원소 슬롯을 눌렀을 때: 불 → 물 → 풀 순서로 바꾸고 바로 저장한다</summary>
        void ToggleElementSlot(bool first)
        {
            if (first) slotA = Toggle(slotA);
            else slotB = Toggle(slotB);
            SaveData.SlotA = slotA;
            SaveData.SlotB = slotB;
            RefreshBattle();
        }

        void ChangeStage(int delta)
        {
            if (db.stages.Count == 0) return;
            stageIndex = Mathf.Clamp(stageIndex + delta, 0, db.stages.Count - 1);
            RefreshBattle();
        }

        bool StageUnlocked => stageIndex <= SaveData.UnlockedStage;

        void RefreshBattle()
        {
            if (db.stages.Count > 0)
            {
                StageData stage = db.stages[stageIndex];
                stageNumber.text = "스테이지 " + (stageIndex + 1);
                stageName.text = stage.displayName;
                stageDesc.text = stage.description;
                stagePreview.sprite = stage.preview != null ? stage.preview : db.groundTile;
                gm.PreviewStage(stage);
            }
            stageLock.SetActive(!StageUnlocked);
            prevButton.gameObject.SetActive(stageIndex > 0);
            nextButton.gameObject.SetActive(stageIndex < db.stages.Count - 1);

            Sprite spriteA = ElementInfo.Emblem(db, slotA);
            Sprite spriteB = ElementInfo.Emblem(db, slotB);
            slotAIcon.sprite = spriteA;
            slotBIcon.sprite = spriteB;
            ElementInfo.Describe(slotA, slotB, out string combo, out string detail);
            comboText.text = combo;
            comboDetail.text = detail.Replace(" · ", "\n");
            // 장비 탭의 원소 슬롯도 같은 상태를 보여 준다
            if (equipSlotAIcon != null)
            {
                equipSlotAIcon.sprite = spriteA;
                equipSlotBIcon.sprite = spriteB;
                equipComboText.text = combo + "  ·  " + detail;
            }

            startBack.sprite = StageUnlocked ? db.ui.button : db.ui.buttonAlt;
            startLabel.text = StageUnlocked ? "전투 시작" : "잠김";
        }

        void StartRun()
        {
            if (!StageUnlocked) return;
            SaveData.SelectedStage = stageIndex;
            SaveData.SlotA = slotA;
            SaveData.SlotB = slotB;
            onStart?.Invoke(slotA, slotB, stageIndex);
        }

        // ------------------------------------------------------------------ 장비 페이지

        void BuildEquipPage(RectTransform page)
        {
            UiArt ui = db.ui;
            Image panel = UIFactory.Image("Character", page, ui.panelDark, Color.white, true);
            UIFactory.Place(panel.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -14f), new Vector2(1000f, 740f));

            Image glow = UIFactory.Image("Glow", panel.transform, db.softCircle, new Color(0.5f, 0.42f, 1f, 0.55f));
            UIFactory.Place(glow.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 140f), new Vector2(620f, 560f));
            Image circle = UIFactory.Image("Rune", panel.transform, ui.rune, new Color(1f, 0.85f, 0.5f, 0.5f));
            rune = circle.rectTransform;
            UIFactory.Place(rune, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 145f), new Vector2(400f, 400f));
            Image hero = UIFactory.Image("Hero", panel.transform, db.player, Color.white);
            hero.preserveAspect = true;
            UIFactory.Place(hero.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 145f), new Vector2(370f, 370f));

            // 좌우에 슬롯 3개씩
            EquipSlot[] left = { EquipSlot.Weapon, EquipSlot.Necklace, EquipSlot.Gloves };
            EquipSlot[] right = { EquipSlot.Armor, EquipSlot.Belt, EquipSlot.Boots };
            for (int i = 0; i < 3; i++)
            {
                MakeEquipSlot(panel.transform, left[i], new Vector2(-372f, 240f - i * 190f));
                MakeEquipSlot(panel.transform, right[i], new Vector2(372f, 240f - i * 190f));
            }

            // 캐릭터 아래: 원소 슬롯 2개 (눌러서 불/물 전환)
            Vector2 mid = new Vector2(0.5f, 0.5f);
            Text elementTitle = UIFactory.Label("ElementTitle", panel.transform, "원소 (눌러서 변경)", 28, TextDim);
            UIFactory.Place(elementTitle.rectTransform, mid, mid, new Vector2(0f, -62f), new Vector2(420f, 40f));
            equipSlotAIcon = MakeElementSlot(panel.transform, mid, new Vector2(-95f, -160f), 140f, () => ToggleElementSlot(true));
            equipSlotBIcon = MakeElementSlot(panel.transform, mid, new Vector2(95f, -160f), 140f, () => ToggleElementSlot(false));
            Text elementPlus = UIFactory.Label("Plus", panel.transform, "+", 54, Color.white, TextAnchor.MiddleCenter, FontStyle.Bold);
            UIFactory.Place(elementPlus.rectTransform, mid, mid, new Vector2(0f, -160f), new Vector2(50f, 60f));
            equipComboText = UIFactory.Label("Combo", panel.transform, "", 28, Color.white, TextAnchor.MiddleCenter, FontStyle.Bold);
            UIFactory.Place(equipComboText.rectTransform, mid, mid, new Vector2(0f, -268f), new Vector2(880f, 40f));
            equipComboText.resizeTextForBestFit = true;
            equipComboText.resizeTextMinSize = 18;
            equipComboText.resizeTextMaxSize = 28;

            bonusText = UIFactory.Label("Bonus", panel.transform, "", 32, Gold, TextAnchor.MiddleCenter, FontStyle.Bold);
            UIFactory.Place(bonusText.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 24f), new Vector2(880f, 50f));
            bonusText.resizeTextForBestFit = true;
            bonusText.resizeTextMinSize = 20;
            bonusText.resizeTextMaxSize = 32;

            // 보유 장비: 양피지 판 하나에 목록과 설명을 함께 둔다
            Image bag = UIFactory.Image("Bag", page, ui.panel, Color.white, true);
            UIFactory.Place(bag.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -766f), new Vector2(1000f, 778f));
            Text title = UIFactory.Label("InventoryTitle", bag.transform, "보유 장비", 38, UIFactory.Ink, TextAnchor.MiddleCenter, FontStyle.Bold);
            UIFactory.Place(title.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -24f), new Vector2(700f, 54f));

            inventoryGrid = UIFactory.Rect("Inventory", bag.transform);
            UIFactory.Place(inventoryGrid, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -86f), new Vector2(920f, 556f));
            var grid = inventoryGrid.gameObject.AddComponent<GridLayoutGroup>();
            grid.cellSize = new Vector2(218f, 268f);
            grid.spacing = new Vector2(14f, 12f);
            grid.constraint = GridLayoutGroup.Constraint.FixedColumnCount;
            grid.constraintCount = 4;
            grid.childAlignment = TextAnchor.UpperCenter;

            Image info = UIFactory.Image("Info", bag.transform, ui.plaque, Color.white, true);
            UIFactory.Place(info.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 34f), new Vector2(880f, 84f));
            equipInfo = UIFactory.Label("Text", info.transform, "장비를 누르면 장착하거나 해제합니다", 30, new Color(0.95f, 0.92f, 0.86f));
            UIFactory.Stretch(equipInfo.rectTransform, 20f, 4f, 20f, 4f);
        }

        void MakeEquipSlot(Transform parent, EquipSlot slot, Vector2 pos)
        {
            Button button = UIFactory.Button("Slot_" + slot, parent, db.ui.slot, Color.white, out Image bg);
            UIFactory.Place(bg.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), pos, new Vector2(170f, 170f));
            Text label = UIFactory.Label("Label", bg.transform, EquipmentData.SlotName(slot), 28, new Color(0.62f, 0.6f, 0.8f));
            UIFactory.Stretch(label.rectTransform);
            Image icon = UIFactory.Image("Icon", bg.transform, null, Color.white);
            icon.preserveAspect = true;
            UIFactory.Stretch(icon.rectTransform);
            Image frame = UIFactory.Image("Frame", bg.transform, db.ui.ringGold, Color.white);
            UIFactory.Stretch(frame.rectTransform);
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
            equipInfo.text = item.displayName + " (" + EquipmentData.SlotName(item.slot) + ")  " + item.Describe() +
                             (equipped ? "  · 해제" : "  · 장착");
            RefreshEquipment();
        }

        void RefreshEquipment()
        {
            foreach (KeyValuePair<EquipSlot, Image> pair in slotIcons)
            {
                EquipmentData item = FindEquipped(pair.Key);
                pair.Value.sprite = item != null ? item.icon : null;
                pair.Value.enabled = item != null;
                slotFrames[pair.Key].enabled = item != null;
            }

            for (int i = 0; i < inventoryTiles.Count; i++) Destroy(inventoryTiles[i]);
            inventoryTiles.Clear();
            for (int i = 0; i < db.equipment.Count; i++)
            {
                EquipmentData item = db.equipment[i];
                if (item == null) continue;
                bool equipped = SaveData.GetEquipped(item.slot) == item.Id;

                // 칸 전체가 눌리지만, 보이는 것은 아이콘과 이름뿐이다
                Button button = UIFactory.Button("Item", inventoryGrid, null, new Color(0f, 0f, 0f, 0f), out Image bg);
                Vector2 top = new Vector2(0.5f, 1f);
                Image icon = UIFactory.Image("Icon", bg.transform, item.icon, Color.white);
                icon.preserveAspect = true;
                UIFactory.Place(icon.rectTransform, top, top, new Vector2(0f, -2f), new Vector2(184f, 184f));
                button.targetGraphic = icon;
                if (equipped)
                {
                    UIFactory.Stretch(UIFactory.Image("Ring", icon.transform, db.ui.ringGold, Color.white).rectTransform);
                    UIFactory.Pill("Worn", icon.transform, "장착 중", 24, new Color(1f, 0.68f, 0.25f), out Image worn);
                    UIFactory.Place(worn.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0.5f), new Vector2(0f, 12f), new Vector2(136f, 46f));
                }
                Text name = UIFactory.Label("Name", bg.transform, item.displayName, 28, UIFactory.Ink, TextAnchor.UpperCenter, FontStyle.Bold);
                UIFactory.Stretch(name.rectTransform, 2f, 198f, 2f, 30f);
                name.resizeTextForBestFit = true;
                name.resizeTextMinSize = 18;
                name.resizeTextMaxSize = 28;
                Text state = UIFactory.Label("State", bg.transform, EquipmentData.SlotName(item.slot), 24, UIFactory.InkDim, TextAnchor.LowerCenter);
                UIFactory.Stretch(state.rectTransform, 2f, 0f, 2f, 4f);

                EquipmentData captured = item;
                button.onClick.AddListener(() => ToggleEquip(captured));
                inventoryTiles.Add(bg.gameObject);
            }

            bonusText.text = EquipmentBonus.Compute(db).Describe();
        }

        // ------------------------------------------------------------------ 도감 페이지

        void BuildCodexPage(RectTransform page)
        {
            Text title = UIFactory.Label("Title", page, "스킬 도감", 48, Color.white, TextAnchor.MiddleCenter, FontStyle.Bold);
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
            Text title = UIFactory.Label("Name", bg.transform, name, Mathf.RoundToInt(36 * Mathf.Max(0.8f, k)), Color.white, TextAnchor.UpperLeft, FontStyle.Bold);
            UIFactory.Stretch(title.rectTransform, left, 22f * k, 10f, 50f * k);
            Text sub = UIFactory.Label("Tag", bg.transform, tag, Mathf.RoundToInt(26 * Mathf.Max(0.85f, k)), Color.Lerp(accent, Color.white, 0.2f), TextAnchor.LowerLeft);
            UIFactory.Stretch(sub.rectTransform, left, 60f * k, 10f, 22f * k);
            button.onClick.AddListener(() => codexInfo.text = info);
        }
    }

    /// <summary>로비 배경에 떠다니는 반딧불. 게임이 멈춘 상태에서도 움직인다.</summary>
    public class Fireflies : MonoBehaviour
    {
        const int Count = 16;

        RectTransform area;
        readonly Image[] dots = new Image[Count];
        readonly Vector4[] seeds = new Vector4[Count];   // x·y 시작 위치, 속도, 위상

        public void Init(RectTransform parent, Sprite sprite)
        {
            area = parent;
            for (int i = 0; i < Count; i++)
            {
                dots[i] = UIFactory.Image("Firefly", parent, sprite, Color.clear);
                float size = UnityEngine.Random.Range(18f, 46f);
                UIFactory.Place(dots[i].rectTransform, Vector2.zero, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(size, size));
                seeds[i] = new Vector4(UnityEngine.Random.value, UnityEngine.Random.value, UnityEngine.Random.Range(0.008f, 0.022f), UnityEngine.Random.Range(0f, 6.28f));
            }
        }

        void Update()
        {
            float t = Time.unscaledTime;
            Vector2 size = area.rect.size;
            for (int i = 0; i < Count; i++)
            {
                Vector4 s = seeds[i];
                float x = s.x + 0.03f * Mathf.Sin(t * 0.5f + s.w), y = Mathf.Repeat(s.y + t * s.z, 1.1f) - 0.05f;
                dots[i].rectTransform.anchoredPosition = new Vector2(x * size.x, y * size.y);
                float glow = 0.35f + 0.35f * Mathf.Sin(t * 1.7f + s.w * 3f);
                dots[i].color = new Color(1f, 0.93f, 0.55f, Mathf.Max(0f, glow));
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
