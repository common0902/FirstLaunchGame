using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 로비의 의뢰 창. 위에는 오늘의 의뢰 셋과 모두 마친 보상, 아래에는 이레가 한 바퀴인 출석 선물이 있다.
    /// 목표와 보상은 GameConfig의 daily에 있다.
    /// </summary>
    public class DailyUI : PopupUI
    {
        const float Width = 1000f, Height = 1386f, Inner = 916f;
        const float RowTop = 196f, RowHeight = 124f, RowStep = 136f;
        const float GiftHead = 800f, GiftTop = 842f, CellWidth = 217f, CellHeight = 226f, CellGap = 16f;
        static readonly Color Edge = UiColor.Rgb(0xb04a1c), EdgeOff = UiColor.Rgb(0x73857d);

        class Row
        {
            public Image back, icon, money, check, face;
            public Text text, count, label;
            public Gauge gauge;
            public Button button;
            public ButtonPress press;
        }

        class Cell
        {
            public RectTransform root;
            public Image face, line, picture, check, tag;
            public Text day, amount;
            public ButtonPress press;
        }

        GameManager gm;
        readonly Row[] rows = new Row[Inventory.QuestCount + 1];      // 마지막은 셋을 모두 마친 보상
        readonly List<Cell> cells = new List<Cell>();
        Text dayCount;

        public static DailyUI Create(Transform canvas, GameManager manager)
        {
            DailyUI ui = Make<DailyUI>("DailyUI", canvas, manager.Database, "오늘의 의뢰", Width, Height);
            ui.gm = manager;
            return ui;
        }

        static string Number(int n) => n.ToString("N0", CultureInfo.InvariantCulture);
        static string Clock(int seconds) => seconds / 60 + ":" + (seconds % 60).ToString("00");

        /// <summary>의뢰에 적는 글</summary>
        public static string Describe(QuestInfo q)
        {
            switch (q.kind)
            {
                case QuestKind.Kill: return "몬스터 " + Number(q.target) + "마리 쓰러뜨리기";
                case QuestKind.Elite: return "정예 몬스터 " + q.target + "마리 쓰러뜨리기";
                case QuestKind.Survive: return "전투에서 " + q.target / 60 + "분 버티기";
                case QuestKind.React: return "원소 반응 " + Number(q.target) + "번 일으키기";
                case QuestKind.Element: return ElementInfo.Name(Inventory.QuestElement) + " 원소를 데리고 " + q.target / 60 + "분 싸우기";
                case QuestKind.Boss: return q.target > 1 ? "보스 " + q.target + "마리 쓰러뜨리기" : "보스 쓰러뜨리기";
                case QuestKind.Relic: return "보물상자에서 유물 " + q.target + "개 얻기";
                default: return "한 판에서 레벨 " + q.target + " 달성하기";
            }
        }

        Sprite IconOf(QuestKind kind)
        {
            switch (kind)
            {
                case QuestKind.Kill: return db.ui.skull;
                case QuestKind.Elite: return db.eliteRing != null ? db.chest : db.ui.skull;
                case QuestKind.Survive: return db.ui.clock;
                case QuestKind.React: return db.relicIcons[(int)RelicKind.Prism];
                case QuestKind.Element: return ElementInfo.Emblem(db, Inventory.QuestElement);
                case QuestKind.Relic: return db.relicIcons[(int)RelicKind.Clover];
                case QuestKind.Level: return db.ui.star;
                default: return db.ui.skull;
            }
        }

        /// <summary>흰 그림에만 색을 입힌다 (그려진 그림은 그대로)</summary>
        static Color TintOf(QuestKind kind) => kind == QuestKind.Kill ? UiColor.Ink : kind == QuestKind.Boss ? UiColor.Red
            : kind == QuestKind.Survive ? UiColor.Teal : kind == QuestKind.Level ? UiColor.Flame : Color.white;

        // ------------------------------------------------------------------ 구성

        protected override void Build()
        {
            AddCloseButton();
            Text note = UIFactory.Label("Note", panel, "자정마다 새 의뢰로 바뀌어요", 32, UiColor.Soft);
            UIFactory.Top(note.rectTransform, 0f, 158f, 700f, 44f);
            for (int i = 0; i < rows.Length; i++) BuildRow(i);

            Text head = UIFactory.Label("GiftHead", panel, "출석 선물", 46, UiColor.Ink, TextAnchor.MiddleLeft).Bold();
            UIFactory.Top(head.rectTransform, 0f, GiftHead, Inner - 16f, 60f);
            dayCount = UIFactory.Label("GiftNote", panel, "", 32, UiColor.Soft, TextAnchor.MiddleRight);
            UIFactory.Top(dayCount.rectTransform, 0f, GiftHead + 2f, Inner - 16f, 50f);
            int count = db.config.daily.gifts.Length;
            for (int i = 0; i < count; i++) BuildCell(i, count);
        }

        void BuildRow(int index)
        {
            bool all = index == Inventory.QuestCount;
            var row = new Row();
            rows[index] = row;
            row.back = UIFactory.Image("Quest" + index, panel, all ? db.ui.cardGold : db.ui.inset, Color.white, true);
            UIFactory.Top(row.back.rectTransform, 0f, RowTop + RowStep * index + RowHeight * 0.5f, Inner, RowHeight);
            Transform body = row.back.transform;
            float up = all ? 5f : 0f;      // 금빛 카드는 아래쪽 테가 두껍다
            Vector2 left = new Vector2(0f, 0.5f), mid = new Vector2(0.5f, 0.5f), right = new Vector2(1f, 0.5f);
            row.icon = UIFactory.Image("Icon", body, all ? db.questIcon : null, Color.white);
            row.icon.preserveAspect = true;
            UIFactory.Place(row.icon.rectTransform, left, mid, new Vector2(74f, up), new Vector2(82f, 82f));
            row.text = UIFactory.Label("Text", body, all ? "세 의뢰를 모두 마치면" : "", 38, UiColor.Ink, TextAnchor.MiddleLeft).Fit(26);
            UIFactory.Place(row.text.rectTransform, left, left, new Vector2(132f, 23f + up), new Vector2(528f, 52f));
            row.gauge = Gauge.Create("Gauge", body, UiColor.Flame, UiColor.Rgb(0xb9c6ae), false, true, 4f);
            UIFactory.Place((RectTransform)row.gauge.transform, left, left, new Vector2(132f, -28f + up), new Vector2(330f, 28f));
            row.count = UIFactory.Label("Count", body, "", 30, UiColor.Soft, TextAnchor.MiddleLeft).Fit(22);
            UIFactory.Place(row.count.rectTransform, left, left, new Vector2(476f, -28f + up), new Vector2(190f, 40f));

            row.button = UIFactory.BigButton("Take" + index, body, "", 46, out row.face, out row.label);
            row.press = row.button.GetComponent<ButtonPress>();
            UIFactory.Place((RectTransform)row.button.transform, right, right, new Vector2(-18f, up), new Vector2(214f, 92f));
            row.money = UIFactory.Image("Money", row.button.transform, all ? db.gem : db.coin, Color.white);
            row.money.preserveAspect = true;
            row.check = UIFactory.Image("Check", body, db.ui.check, UiColor.Leaf);
            UIFactory.Place(row.check.rectTransform, right, mid, new Vector2(-125f, up), new Vector2(74f, 74f));
            row.button.onClick.AddListener(() => Take(index));
        }

        void BuildCell(int index, int count)
        {
            // 네 칸씩 두 줄. 마지막 칸은 남는 자리를 모두 써서 크게 보인다
            const int PerLine = 4;
            int line = index / PerLine, at = index % PerLine;
            bool last = index == count - 1;
            float width = last ? Inner - at * (CellWidth + CellGap) : CellWidth;
            var cell = new Cell { root = UIFactory.Panel("Gift" + index, panel, last ? db.ui.cardGold : db.ui.card, 0.25f, true) };
            cells.Add(cell);
            UIFactory.Top(cell.root, -Inner * 0.5f + at * (CellWidth + CellGap) + width * 0.5f, GiftTop + line * (CellHeight + CellGap + 4f) + CellHeight * 0.5f, width, CellHeight);
            cell.face = cell.root.Find("Face").GetComponent<Image>();
            cell.line = UIFactory.Image("Line", cell.root, db.ui.roundLine, UiColor.Flame, true);
            UIFactory.Stretch(cell.line.rectTransform, -4f, -4f, -4f, -4f);
            cell.day = UIFactory.Label("Day", cell.root, index + 1 + "일", 32, UiColor.Soft);
            UIFactory.Top(cell.day.rectTransform, 0f, 32f, width - 20f, 42f);
            DailyGift gift = db.config.daily.gifts[index];
            cell.picture = UIFactory.Image("Picture", cell.root, PictureOf(gift), Color.white);
            cell.picture.preserveAspect = true;
            UIFactory.Center(cell.picture.rectTransform, 0f, gift.IsBox ? 2f : 4f, last ? 190f : 128f, gift.IsBox ? last ? 128f : 112f : 96f);
            cell.amount = UIFactory.Label("Amount", cell.root, Name(gift), 34, gift.kind == GiftKind.Gems ? UiColor.Gem : gift.kind == GiftKind.Gold ? UiColor.Gold : UiColor.Ink).Fit(24);
            UIFactory.Bottom(cell.amount.rectTransform, 0f, 36f, width - 22f, 46f);
            cell.check = UIFactory.Disc("Check", cell.root, 84f, UiColor.Leaf, Color.clear, db.ui.check, 56f);
            UIFactory.Center(cell.check.rectTransform, 0f, 4f, 84f, 84f);
            UIFactory.Pill("Tag", cell.root, "받기", 32, UiColor.Flame, UiColor.Paper, out cell.tag);
            UIFactory.Top(cell.tag.rectTransform, 0f, 32f, cell.tag.rectTransform.sizeDelta.x + 26f, cell.tag.rectTransform.sizeDelta.y);
            Button button = UIFactory.MakeButton(cell.root.gameObject, cell.face);
            cell.press = button.GetComponent<ButtonPress>();
            button.onClick.AddListener(() => TakeGift(index));
        }

        Sprite PictureOf(DailyGift gift)
        {
            if (gift.IsBox) return db.Box(gift.IsElementBox, gift.tier, false);
            return gift.kind == GiftKind.Gems ? db.gem : db.coin;
        }

        static string Name(DailyGift gift) => !gift.IsBox ? Number(gift.amount)
            : (gift.tier == BoxTier.Premium ? "고급 " : gift.tier == BoxTier.Royal ? "왕실 " : "") + (gift.IsElementBox ? "원소 상자" : "장비 상자");

        // ------------------------------------------------------------------ 내용

        public void Show() => Open();

        /// <summary>받은 뒤나 날짜가 바뀐 뒤 열려 있는 창을 맞춘다</summary>
        public void RefreshItems()
        {
            if (IsOpen) Refresh();
        }

        protected override void Refresh()
        {
            Inventory.CheckDay();
            DailySettings s = db.config.daily;
            int done = 0;
            for (int i = 0; i < Inventory.QuestCount; i++)
            {
                QuestInfo q = Inventory.Quest(i);
                Row row = rows[i];
                int now = Inventory.QuestProgress(i);
                row.icon.sprite = IconOf(q.kind);
                row.icon.color = TintOf(q.kind);
                row.text.text = Describe(q);
                row.gauge.Set(now / (float)Mathf.Max(1, q.target));
                row.count.text = q.IsTime ? Clock(now) + " / " + Clock(q.target) : Number(now) + " / " + Number(q.target);
                if (Inventory.QuestDone(i)) done++;
                ShowState(row, s.questGold, Inventory.QuestDone(i), Inventory.QuestTaken(i));
            }
            Row all = rows[Inventory.QuestCount];
            all.gauge.Set(done / (float)Inventory.QuestCount);
            all.count.text = done + " / " + Inventory.QuestCount;
            ShowState(all, s.allGems, Inventory.AllDone, Inventory.AllTaken);

            // 오늘 이미 받았으면 그 칸까지 받은 것으로, 아직이면 그 칸이 오늘이다
            bool ready = Inventory.GiftReady;
            int today = ready ? Inventory.GiftCount : Inventory.GiftCount - 1, here = today % Mathf.Max(1, cells.Count);
            dayCount.text = "빠진 날이 있어도 이어져요";
            for (int i = 0; i < cells.Count; i++)
            {
                Cell c = cells[i];
                bool open = ready && i == here, taken = i < here || (!ready && i == here);
                c.line.enabled = open;
                c.tag.gameObject.SetActive(open);
                c.day.enabled = !open;
                c.check.gameObject.SetActive(taken);
                Color dim = taken ? UiColor.Rgb(0xc9d0bf) : Color.white;
                c.face.color = taken ? UiColor.Rgb(0xdfe3d2) : Color.white;
                c.picture.color = taken ? UiColor.Alpha(dim, 0.55f) : Color.white;
            }
        }

        void ShowState(Row row, int amount, bool done, bool taken)
        {
            bool open = done && !taken;
            row.button.gameObject.SetActive(!taken);
            row.check.enabled = taken;
            row.face.sprite = open ? db.ui.button : db.ui.buttonOff;
            row.label.text = Number(amount);
            row.label.Outlined(0f, open ? Edge : EdgeOff, 3f);
            row.button.interactable = open;
            float w = row.label.preferredWidth;
            UIFactory.Center(row.money.rectTransform, -w * 0.5f - 8f, 8f, 52f, 52f);
            row.label.rectTransform.anchoredPosition = new Vector2(28f, 8f);
            Color c = row.text.color;
            row.text.color = UiColor.Alpha(c, taken ? 0.55f : 1f);
            row.back.color = taken ? UiColor.Rgb(0xe9ece0) : Color.white;
        }

        void Take(int index)
        {
            bool all = index == Inventory.QuestCount;
            if (all ? !Inventory.TakeAll() : !Inventory.TakeQuest(index)) return;
            Row row = rows[index];
            DailySettings s = db.config.daily;
            Float((RectTransform)row.button.transform, all ? s.allGems : s.questGold, all);
            gm.RefreshItems();
            PopIn.Play(row.check, 0f, 0.3f, 0.4f);
        }

        void TakeGift(int index)
        {
            // 오늘 칸이 아니면 아무 일도 없다
            if (!Inventory.GiftReady || index != Inventory.GiftCount % cells.Count) return;
            if (!Inventory.TakeGift(db, out DailyGift gift, out ItemStack item)) return;
            if (gift.IsBox) gm.OpenBox(gift.IsElementBox, gift.tier, item);
            else Float(cells[index].root, gift.amount, gift.kind == GiftKind.Gems);
            gm.RefreshItems();
            PopIn.Play(cells[index].check, 0f, 0.3f, 0.4f);
        }

        /// <summary>받은 만큼 숫자가 떠오른다</summary>
        void Float(RectTransform from, int amount, bool gems)
        {
            Sound.Play(gems ? Sfx.Rare : Sfx.Pick);
            RectTransform rt = UIFactory.Rect("Gain", panel);
            rt.position = from.TransformPoint(from.rect.center);
            rt.sizeDelta = new Vector2(260f, 80f);
            Text text = UIFactory.Label("Text", rt, "+" + Number(amount), 60, gems ? UiColor.Gem : UiColor.Gold).Outlined(5f, UiColor.Paper);
            float width = text.preferredWidth;
            UIFactory.Center(text.rectTransform, 38f, 0f, width + 10f, 80f);
            Image icon = UIFactory.Image("Icon", rt, gems ? db.gem : db.coin, Color.white);
            icon.preserveAspect = true;
            UIFactory.Center(icon.rectTransform, -width * 0.5f - 5f, 0f, 66f, 66f);
            rt.gameObject.AddComponent<FloatUp>();
        }

        void LateUpdate()
        {
            // 받을 수 있는 것만 천천히 숨 쉬듯 움직인다
            float k = 1f + 0.025f * Mathf.Sin(Time.unscaledTime * 5f);
            for (int i = 0; i < rows.Length; i++) rows[i].press.Rest = rows[i].button.interactable ? k : 1f;
            bool ready = Inventory.GiftReady;
            for (int i = 0; i < cells.Count; i++) cells[i].press.Rest = ready && i == Inventory.GiftCount % cells.Count ? k : 1f;
        }
    }

    /// <summary>위로 떠오르며 사라지는 표시. 게임이 멈춰 있어도 움직인다</summary>
    public class FloatUp : MonoBehaviour
    {
        const float Life = 0.95f, Rise = 120f;
        CanvasGroup group;
        Vector2 home;
        float time;

        void Awake()
        {
            group = gameObject.AddComponent<CanvasGroup>();
            group.blocksRaycasts = false;
            home = ((RectTransform)transform).anchoredPosition;
        }

        void Update()
        {
            time += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            float t = Mathf.Clamp01(time / Life);
            ((RectTransform)transform).anchoredPosition = home + new Vector2(0f, Rise * (1f - (1f - t) * (1f - t)));
            float s = Mathf.LerpUnclamped(0.5f, 1f, PopIn.EaseOutBack(Mathf.Clamp01(t * 4f)));
            transform.localScale = new Vector3(s, s, 1f);
            group.alpha = Mathf.Clamp01((1f - t) * 3f);
            if (t >= 1f) Destroy(gameObject);
        }
    }
}
