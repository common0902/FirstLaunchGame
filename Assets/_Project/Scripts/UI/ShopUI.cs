using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 로비의 상점 탭. 위에는 가진 금화와 보석, 아래로 꾸러미 → 상자(장비·원소) → 보석 → 금화 순서로 늘어놓고 위아래로 민다.
    /// 상자의 확률은 종류마다 고정이고, 사기 전에 그대로 보여 준다. 상자마다 값을 치르는 방법이 둘이고 그중 하나를 고른다.
    /// 돈으로 사는 상품(꾸러미·보석)은 자리만 잡아 둔 것이다. 눌러도 결제가 일어나지 않고 아무것도 주지 않는다.
    /// </summary>
    public class ShopUI : MonoBehaviour
    {
        const float Width = 1000f, Gap = 20f;
        const float CardWidth = 304f, CardStep = 320f;
        const float HeadHeight = 96f, PayHeight = 98f, BoxCardHeight = 642f, PackCardHeight = 336f;
        static readonly BoxTier[] Tiers = { BoxTier.Normal, BoxTier.Premium, BoxTier.Royal };
        static readonly Color[] TierTint = { Color.white, UiColor.Rgb(0xe3d8fa), UiColor.Rgb(0xffdfe2) };

        /// <summary>값을 치르는 버튼. 치를 수 없으면 회색이 된다</summary>
        class Price
        {
            public BoxPay pay;
            public int cost;
            public bool element;
            public Image face;
            public Text label;
            public RectTransform mark;
            public int shown = -1;
        }

        GameManager gm;
        GameDatabase db;
        ShopScroll scroll;
        RectTransform content, gemSection, goldSection;
        Text toastText;
        CanvasGroup toast;
        float cursor, toastTime, dayCheck = 5f;
        readonly List<Price> prices = new List<Price>();

        public static ShopUI Create(RectTransform page, GameManager manager)
        {
            var ui = page.gameObject.AddComponent<ShopUI>();
            ui.gm = manager;
            ui.db = manager.Database;
            ui.Build(page);
            ui.Refresh();
            return ui;
        }

        static string Number(int n) => n.ToString("N0", CultureInfo.InvariantCulture);
        static string Won(int n) => Number(n) + "원";

        // ------------------------------------------------------------------ 구성

        void Build(RectTransform page)
        {
            GrowthSettings s = db.config.growth;
            RectTransform view = UIFactory.Rect("View", page);
            UIFactory.Stretch(view, 0f, LobbyUI.WalletHeight, 0f, 0f);
            var mask = view.gameObject.AddComponent<RectMask2D>();
            mask.softness = new Vector2Int(0, 26);
            Image hit = view.gameObject.AddComponent<Image>();    // 빈 곳을 잡아도 밀린다
            hit.color = new Color(0f, 0f, 0f, 0f);
            content = UIFactory.Rect("Content", view);
            content.anchorMin = new Vector2(0f, 1f);
            content.anchorMax = Vector2.one;
            content.pivot = new Vector2(0.5f, 1f);
            scroll = view.gameObject.AddComponent<ShopScroll>();
            scroll.viewport = view;
            scroll.content = content;
            scroll.horizontal = false;
            scroll.movementType = ScrollRect.MovementType.Elastic;
            scroll.decelerationRate = 0.08f;
            scroll.scrollSensitivity = 40f;

            cursor = 22f;
            AddStarter(s.starterPack);
            AddBoxes(false, "장비 상자", db.equipment.Count + "종이 모두 같은 확률로 나와요");
            AddBoxes(true, "원소 상자", "불, 물, 풀이 모두 같은 확률로 나와요");
            gemSection = AddSection("Gems", "보석", "상자와 금화를 살 수 있어요", PackCardHeight * 2f + 16f);
            for (int i = 0; i < s.gemPacks.Length; i++)
            {
                RectTransform card = AddCard(gemSection, "Gem" + i, i, PackCardHeight, UiColor.Rgb(0xffeef0));
                FillPack(card, db.gem, s.gemPacks[i].gems, db.gemPacks[Mathf.Min(i, db.gemPacks.Length - 1)]);
                AddMoneyButton(card, "BuyGem" + i, s.gemPacks[i].won);
            }
            goldSection = AddSection("Gold", "금화", "보석으로 바꿔요", PackCardHeight);
            for (int i = 0; i < s.goldPacks.Length; i++)
            {
                GoldPack pack = s.goldPacks[i];
                RectTransform card = AddCard(goldSection, "Gold" + i, i, PackCardHeight, UiColor.Rgb(0xfff3d2));
                FillPack(card, db.coin, pack.gold, db.goldPacks[Mathf.Min(i, db.goldPacks.Length - 1)]);
                AddPriceButton(card, "BuyGold" + i, BoxPay.Gems, pack.gems, false, 0).onClick.AddListener(() => BuyGold(pack));
            }
            content.sizeDelta = new Vector2(0f, cursor + 20f);

            Image back = UIFactory.Image("Toast", page, db.ui.pill, UiColor.Alpha(UiColor.Night, 0.94f), true);
            UIFactory.Bottom(back.rectTransform, 0f, 92f, 860f, 92f);
            toastText = UIFactory.Label("Text", back.transform, "", 40, UiColor.Paper).Fit(28);
            UIFactory.Stretch(toastText.rectTransform, 40f, 4f, 40f, 4f);
            toast = back.gameObject.AddComponent<CanvasGroup>();
            toast.alpha = 0f;
            toast.blocksRaycasts = false;
        }

        /// <summary>위쪽의 금화·보석을 눌렀을 때: 그것을 사는 곳으로 내려간다</summary>
        public void ShowSection(bool gems)
        {
            RectTransform section = gems ? gemSection : goldSection;
            scroll.GlideTo(-section.anchoredPosition.y - section.sizeDelta.y * 0.5f - 12f);
        }

        /// <summary>제목이 달린 판. 안쪽 높이만큼 아래로 이어 붙인다</summary>
        RectTransform AddSection(string id, string titleText, string text, float inside)
        {
            float height = HeadHeight + inside + 28f;
            RectTransform panel = UIFactory.Panel("Section" + id, content, db.ui.panel, 0.35f);
            UIFactory.Top(panel, 0f, cursor + height * 0.5f, Width, height);
            cursor += height + Gap;
            Vector2 corner = new Vector2(0f, 1f), pivot = new Vector2(0f, 0.5f);
            Text name = UIFactory.Label("Title", panel, titleText, 52, UiColor.Ink, TextAnchor.MiddleLeft).Bold();
            name.horizontalOverflow = HorizontalWrapMode.Overflow;
            UIFactory.Place(name.rectTransform, corner, pivot, new Vector2(42f, -52f), new Vector2(name.preferredWidth + 4f, 72f));
            Text desc = UIFactory.Label("Text", panel, text, 32, UiColor.InkDim, TextAnchor.MiddleRight).Fit(22);
            UIFactory.Place(desc.rectTransform, Vector2.one, new Vector2(1f, 0.5f), new Vector2(-42f, -54f), new Vector2(Width - 130f - name.preferredWidth, 56f));
            return panel;
        }

        RectTransform AddCard(Transform section, string id, int index, float height, Color tint)
        {
            RectTransform card = UIFactory.Image("Card" + id, section, db.ui.card, tint, true).rectTransform;
            UIFactory.Top(card, (index % 3 - 1) * CardStep, HeadHeight + height * 0.5f + index / 3 * (height + 16f), CardWidth, height);
            return card;
        }

        void AddBoxes(bool element, string titleText, string text)
        {
            GrowthSettings s = db.config.growth;
            string kind = element ? "Element" : "Equipment";
            RectTransform section = AddSection(kind, titleText, text, BoxCardHeight);
            for (int i = 0; i < Tiers.Length; i++)
            {
                BoxTier tier = Tiers[i];
                RectTransform card = AddCard(section, kind + tier, i, BoxCardHeight, TierTint[i]);
                Image picture = UIFactory.Image("Picture", card, db.Box(element, tier, false), Color.white);
                picture.preserveAspect = true;
                UIFactory.Top(picture.rectTransform, 0f, 102f, 206f, 189f);
                Text name = UIFactory.Label("Name", card, BoxInfo.Name(tier), 40, UiColor.Ink).Bold();
                UIFactory.Top(name.rectTransform, 0f, 220f, CardWidth - 20f, 54f);
                AddOdds(card, s.BoxOdds(tier), 250f);
                BoxCost cost = s.CostOf(tier);
                int row = 0;      // 아래 줄부터: 보석, 금화, 광고
                foreach (BoxPay pay in new[] { BoxPay.Gems, BoxPay.Gold, BoxPay.Ad })
                    if (cost.Takes(pay))
                        AddPriceButton(card, "Buy" + kind + tier + pay, pay, pay == BoxPay.Gold ? cost.gold : pay == BoxPay.Gems ? cost.gems : 0, element, row++)
                            .onClick.AddListener(() => BuyBox(element, tier, pay));
            }
        }

        /// <summary>나올 수 있는 등급과 확률을 한 줄에 하나씩. 줄이 적으면 네 줄 자리의 가운데에 놓는다</summary>
        void AddOdds(RectTransform card, GradeOdds odds, float top)
        {
            const float Line = 42f, Room = Line * 4f;
            int count = 0, row = 0;
            for (int i = 0; i < GradeInfo.Count; i++) if (odds.Chance(i) > 0f) count++;
            float y = top + (Room - count * Line) * 0.5f + Line * 0.5f;
            for (int i = 0; i < GradeInfo.Count; i++)
            {
                float chance = odds.Chance(i);
                if (chance <= 0f) continue;
                Image back = UIFactory.Image("Odds", card, db.ui.pill, GradeInfo.ColorOf((Grade)i), true);
                UIFactory.Top(back.rectTransform, 0f, y + row++ * Line, CardWidth - 50f, Line - 4f);
                Text name = UIFactory.Label("Grade", back.transform, GradeInfo.Name((Grade)i), 28, UiColor.Paper, TextAnchor.MiddleLeft);
                UIFactory.Stretch(name.rectTransform, 24f, 0f, 24f, 0f);
                Text value = UIFactory.Label("Chance", back.transform, EquipmentData.Percent(chance), 28, UiColor.Paper, TextAnchor.MiddleRight);
                UIFactory.Stretch(value.rectTransform, 24f, 0f, 24f, 0f);
            }
        }

        void FillPack(RectTransform card, Sprite icon, int amount, Sprite art)
        {
            Text number = UIFactory.Label("Amount", card, Number(amount), 42, UiColor.Ink);
            float w = number.preferredWidth + 52f;
            UIFactory.Top(number.rectTransform, 26f, 42f, w, 56f);
            Image mark = UIFactory.Image("Icon", card, icon, Color.white);
            mark.preserveAspect = true;
            UIFactory.Top(mark.rectTransform, 26f - w * 0.5f, 42f, 48f, 48f);
            Image picture = UIFactory.Image("Picture", card, art, Color.white);
            picture.preserveAspect = true;
            UIFactory.Top(picture.rectTransform, 0f, 142f, 172f, 158f);
        }

        /// <summary>값과 재화 그림을 한 덩어리로 가운데에 놓은 버튼. row는 카드 아래에서부터 몇 번째 줄인지</summary>
        Button AddPriceButton(RectTransform card, string name, BoxPay pay, int cost, bool element, int row)
        {
            var price = new Price { pay = pay, cost = cost, element = element };
            Button button = UIFactory.BigButton(name, card, "", 48, out price.face, out price.label, pay == BoxPay.Ad ? ButtonTone.Blue : ButtonTone.Gold);
            UIFactory.Bottom((RectTransform)button.transform, 0f, PayHeight * 0.5f + 16f + row * (PayHeight + 4f), CardWidth - 32f, PayHeight);
            Image mark = UIFactory.Image("Currency", button.transform, pay == BoxPay.Ad ? db.ui.ad : pay == BoxPay.Gems ? db.gem : db.coin, Color.white);
            mark.preserveAspect = true;
            price.mark = mark.rectTransform;
            price.label.horizontalOverflow = HorizontalWrapMode.Overflow;
            prices.Add(price);
            return button;
        }

        /// <summary>글자를 바꾸고 그림과 함께 다시 가운데로 맞춘다</summary>
        static void Write(Price price, string text)
        {
            if (price.label.text == text) return;
            price.label.text = text;
            UIFactory.Stretch(price.label.rectTransform, 64f, 0f, 0f, 16f);
            UIFactory.Center(price.mark, -price.label.preferredWidth * 0.5f - 4f, 8f, 56f, 56f);
        }

        // ------------------------------------------------------------------ 돈으로 사는 상품 (자리만 있다)

        void AddStarter(StarterPack pack)
        {
            const float Height = 318f;
            RectTransform card = UIFactory.Panel("Starter", content, db.ui.cardGold != null ? db.ui.cardGold : db.ui.card, 0.35f);
            UIFactory.Top(card, 0f, cursor + Height * 0.5f, Width, Height);
            cursor += Height + Gap;
            Image glow = UIFactory.Image("Glow", card, db.softCircle, UiColor.Rgb(0xfff8e2, 0.9f));
            UIFactory.Corner(glow.rectTransform, 236f, 158f, 420f, 300f);
            AddPicture(card, db.Box(false, BoxTier.Royal, false), 236f, 138f, 232f);
            AddPicture(card, db.goldPacks[Mathf.Min(1, db.goldPacks.Length - 1)], 112f, 206f, 150f);
            AddPicture(card, db.gemPacks[Mathf.Min(1, db.gemPacks.Length - 1)], 362f, 224f, 166f);
            Text name = UIFactory.Label("Title", card, "첫 출발 꾸러미", 56, UiColor.Ink, TextAnchor.MiddleLeft).Bold();
            UIFactory.Place(name.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 0.5f), new Vector2(474f, -62f), new Vector2(490f, 76f));
            Text list = UIFactory.Label("List", card, "보석 " + Number(pack.gems) + ", 금화 " + Number(pack.gold) + "\n왕실 장비 상자 " + pack.royalBoxes + "개", 36, UiColor.Soft, TextAnchor.MiddleLeft);
            UIFactory.Place(list.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 0.5f), new Vector2(474f, -140f), new Vector2(490f, 96f));
            Button buy = UIFactory.BigButton("BuyStarter", card, Won(pack.won), 52, out _, out _);
            UIFactory.Corner((RectTransform)buy.transform, 714f, 244f, 480f, 104f);
            buy.onClick.AddListener(NotReady);
        }

        static void AddPicture(Transform parent, Sprite sprite, float x, float y, float size)
        {
            Image picture = UIFactory.Image("Picture", parent, sprite, Color.white);
            picture.preserveAspect = true;
            UIFactory.Corner(picture.rectTransform, x, y, size, size);
        }

        void AddMoneyButton(RectTransform card, string name, int won)
        {
            Button button = UIFactory.BigButton(name, card, Won(won), 44, out _, out _);
            UIFactory.Bottom((RectTransform)button.transform, 0f, 64f, CardWidth - 32f, 96f);
            button.onClick.AddListener(NotReady);
        }

        /// <summary>결제는 아직 연결하지 않았다. 안내만 하고 아무것도 바꾸지 않는다</summary>
        void NotReady() => Toast("결제는 아직 준비 중이에요");

        // ------------------------------------------------------------------ 사기

        void BuyBox(bool element, BoxTier tier, BoxPay pay)
        {
            if (!Inventory.CanPay(element, tier, pay))
            {
                BoxCost cost = db.config.growth.CostOf(tier);
                if (pay == BoxPay.Ad) Toast("오늘 볼 수 있는 광고를 다 봤어요");
                else Short(pay == BoxPay.Gems ? cost.gems : cost.gold, pay == BoxPay.Gems);
                return;
            }
            if (pay != BoxPay.Ad) OpenBox(element, tier, pay);
            else if (Ads.Ready) gm.WatchAd(() => OpenBox(element, tier, pay));
            else Toast("광고는 아직 준비 중이에요");
        }

        void OpenBox(bool element, BoxTier tier, BoxPay pay)
        {
            if (!Inventory.BuyBox(db, element, tier, pay, out ItemStack item)) return;
            gm.RefreshItems();
            gm.OpenBox(element, tier, item);
        }

        void BuyGold(GoldPack pack)
        {
            if (!Inventory.BuyGold(pack))
            {
                Short(pack.gems, true);
                return;
            }
            gm.RefreshItems();
            Toast("금화 " + Number(pack.gold) + "을 받았어요");
        }

        void Short(int cost, bool useGems)
        {
            int have = useGems ? Inventory.Gems : Inventory.Gold;
            Toast((useGems ? "보석이 " : "금화가 ") + Number(cost - have) + " 모자라요");
        }

        void Toast(string text)
        {
            toastText.text = text;
            toastTime = 1.8f;
            toast.alpha = 1f;
            PopIn.Play(toast, 0f, 0.22f, 0.85f);
        }

        /// <summary>금화·보석·광고 횟수가 바뀐 뒤 버튼을 맞춘다</summary>
        public void Refresh()
        {
            for (int i = 0; i < prices.Count; i++)
            {
                Price p = prices[i];
                int left = p.pay == BoxPay.Ad ? Inventory.AdBoxesLeft(p.element) : 0;
                bool can = p.pay == BoxPay.Ad ? left > 0 : (p.pay == BoxPay.Gems ? Inventory.Gems : Inventory.Gold) >= p.cost;
                Write(p, p.pay != BoxPay.Ad ? Number(p.cost) : can ? "무료 " + left + "/" + db.config.growth.normalBoxCost.adsPerDay : "내일 또");
                int look = can ? 1 : 0;
                if (p.shown == look) continue;
                p.shown = look;
                p.face.sprite = !can ? db.ui.buttonOff : p.pay == BoxPay.Ad ? db.ui.buttonBlue : db.ui.button;
                p.label.Outlined(0f, !can ? UiColor.Rgb(0x73857d) : p.pay == BoxPay.Ad ? UiColor.Rgb(0x2c4d49) : UiColor.Rgb(0xb04a1c), 4f);
            }
        }

        void Update()
        {
            dayCheck -= Time.unscaledDeltaTime;
            if (dayCheck <= 0f)      // 켜 둔 채로 날짜가 바뀌면 광고 횟수가 다시 찬다
            {
                dayCheck = 5f;
                Refresh();
            }
            if (toastTime <= 0f) return;
            toastTime -= Time.unscaledDeltaTime;
            if (toastTime < 0.3f) toast.alpha = Mathf.Clamp01(toastTime / 0.3f);
        }
    }

    /// <summary>위아래로 미는 목록. 옆으로 밀면 바깥의 페이지 넘김에 손가락을 넘겨준다.</summary>
    public class ShopScroll : ScrollRect
    {
        bool sideways, gliding;
        float target;

        /// <summary>위에서 y만큼 내려간 곳이 맨 위에 오도록 부드럽게 옮긴다</summary>
        public void GlideTo(float y)
        {
            StopMovement();
            target = Mathf.Clamp(y, 0f, Mathf.Max(0f, content.rect.height - viewport.rect.height));
            gliding = true;
        }

        public override void OnInitializePotentialDrag(PointerEventData e)
        {
            gliding = false;
            base.OnInitializePotentialDrag(e);
        }

        public override void OnBeginDrag(PointerEventData e)
        {
            Vector2 moved = e.position - e.pressPosition;
            sideways = Mathf.Abs(moved.x) > Mathf.Abs(moved.y);
            if (sideways) ExecuteEvents.ExecuteHierarchy(transform.parent.gameObject, e, ExecuteEvents.beginDragHandler);
            else base.OnBeginDrag(e);
        }

        public override void OnDrag(PointerEventData e)
        {
            if (sideways) ExecuteEvents.ExecuteHierarchy(transform.parent.gameObject, e, ExecuteEvents.dragHandler);
            else base.OnDrag(e);
        }

        public override void OnEndDrag(PointerEventData e)
        {
            if (sideways) ExecuteEvents.ExecuteHierarchy(transform.parent.gameObject, e, ExecuteEvents.endDragHandler);
            else base.OnEndDrag(e);
            sideways = false;
        }

        public override void OnScroll(PointerEventData e)
        {
            gliding = false;
            base.OnScroll(e);
        }

        protected override void LateUpdate()
        {
            if (gliding)
            {
                Vector2 p = content.anchoredPosition;
                p.y = Mathf.Lerp(p.y, target, 1f - Mathf.Exp(-12f * Time.unscaledDeltaTime));
                if (Mathf.Abs(p.y - target) < 1f)
                {
                    p.y = target;
                    gliding = false;
                }
                content.anchoredPosition = p;
            }
            base.LateUpdate();
        }
    }
}
