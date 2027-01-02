using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 상점: 장비와 원소, 각각 일반 상자와 고급 상자. 지금은 게임 안 금화로만 산다.
    /// 확률은 상자마다 고정이고, 사기 전에 그대로 보여 준다.
    /// </summary>
    public class ShopUI : PopupUI
    {
        const float SectionHeight = 620f;
        const float Column = 404f;          // 상자 한 칸의 너비

        class Card
        {
            public bool element, premium;
            public Image face;
            public Text price;
            public string Name => (premium ? "고급 " : "") + (element ? "원소 상자" : "장비 상자");
        }

        GameManager gm;
        Text gold, note;
        RectTransform goldRow;
        Image coin;
        readonly List<Card> cards = new List<Card>();

        public static ShopUI Create(Transform canvas, GameManager manager)
        {
            ShopUI ui = Make<ShopUI>("ShopUI", canvas, manager.Database, "상점", 960f, 1608f);
            ui.gm = manager;
            return ui;
        }

        protected override void Build()
        {
            AddCloseButton();
            goldRow = UIFactory.Rect("Gold", panel);
            UIFactory.Top(goldRow, 0f, 190f, 500f, 76f);
            coin = UIFactory.Image("Coin", goldRow, db.coin, Color.white);
            gold = UIFactory.Label("Amount", goldRow, "0", 58, UiColor.Ink, TextAnchor.MiddleLeft);

            AddSection(0, false, "장비", db.equipment.Count + "종 중 하나, 어느 장비든 확률이 같아요");
            AddSection(1, true, "원소", "불, 물, 풀 중 하나, 어느 원소든 확률이 같아요");
            note = UIFactory.Label("Note", panel, "", 36, UiColor.Dim).Fit(26);
            UIFactory.Bottom(note.rectTransform, 0f, 62f, 860f, 56f);
        }

        void AddSection(int index, bool element, string label, string text)
        {
            Image back = UIFactory.Image(element ? "ElementBox" : "EquipmentBox", panel, db.ui.inset, Color.white, true);
            UIFactory.Top(back.rectTransform, 0f, 244f + SectionHeight * 0.5f + index * (SectionHeight + 20f), 880f, SectionHeight);
            Vector2 corner = new Vector2(0f, 1f), pivot = new Vector2(0f, 0.5f);
            Text name = UIFactory.Label("Name", back.transform, label, 56, UiColor.Ink, TextAnchor.MiddleLeft).Bold();
            UIFactory.Place(name.rectTransform, corner, pivot, new Vector2(40f, -52f), new Vector2(130f, 76f));
            Text desc = UIFactory.Label("Text", back.transform, text, 34, UiColor.InkDim, TextAnchor.MiddleLeft).Fit(24);
            UIFactory.Place(desc.rectTransform, corner, pivot, new Vector2(168f, -52f), new Vector2(676f, 60f));
            AddCard(back.transform, element, false, -Column * 0.5f - 8f);
            AddCard(back.transform, element, true, Column * 0.5f + 8f);
        }

        void AddCard(Transform section, bool element, bool premium, float x)
        {
            GrowthSettings s = db.config.growth;
            var card = new Card { element = element, premium = premium };
            string id = (element ? "Element" : "Equipment") + (premium ? "Premium" : "");

            // 고급 상자 칸은 옅은 보라로 구분한다
            RectTransform body = UIFactory.Image("Box" + id, section, db.ui.card, premium ? UiColor.Rgb(0xe3d8fa) : Color.white, true).rectTransform;
            UIFactory.Bottom(body, x, 16f + 255f, Column, 510f);

            Image picture = UIFactory.Image("Picture", body, db.Box(element, premium, false), Color.white);
            picture.preserveAspect = true;
            UIFactory.Top(picture.rectTransform, 0f, 108f, 210f, 192f);
            Text name = UIFactory.Label("Name", body, premium ? "고급 상자" : "일반 상자", 42, UiColor.Ink).Bold();
            UIFactory.Top(name.rectTransform, 0f, 222f, Column - 30f, 56f);
            AddOdds(body, s.BoxOdds(premium), 275f);

            Button buy = UIFactory.BigButton("Buy" + id, body, "", 56, out card.face, out card.price);
            UIFactory.Bottom((RectTransform)buy.transform, 0f, 80f, Column - 40f, 118f);
            card.price.text = s.BoxPrice(element, premium).ToString();
            Image c = UIFactory.Image("Coin", buy.transform, db.coin, Color.white);
            UIFactory.Center(c.rectTransform, -card.price.preferredWidth * 0.5f - 8f, 8f, 66f, 66f);
            card.price.rectTransform.anchoredPosition += new Vector2(36f, 0f);     // 동전과 숫자를 묶어서 가운데에
            buy.onClick.AddListener(() => Buy(card));
            cards.Add(card);
        }

        /// <summary>나올 수 있는 등급과 확률. 한 줄에 둘씩, 한 줄뿐이면 두 줄 자리의 가운데에 놓는다</summary>
        void AddOdds(RectTransform body, GradeOdds odds, float top)
        {
            const float Gap = 8f, Line = 56f;
            var pills = new List<RectTransform>();
            for (int i = 0; i < GradeInfo.Count; i++)
            {
                float chance = odds.Chance(i);
                if (chance <= 0f) continue;
                UIFactory.Pill("Odds", body, GradeInfo.Name((Grade)i) + " " + EquipmentData.Percent(chance), 32, GradeInfo.ColorOf((Grade)i), UiColor.Paper, out Image pill);
                pills.Add(pill.rectTransform);
            }
            int perRow = pills.Count > 4 ? 3 : 2, rows = (pills.Count + perRow - 1) / perRow;
            float y = top + (rows == 1 ? Line * 0.5f : 0f);
            for (int r = 0; r < rows; r++)
            {
                int from = r * perRow, to = Mathf.Min(pills.Count, from + perRow);
                float width = -Gap;
                for (int i = from; i < to; i++) width += pills[i].sizeDelta.x + Gap;
                float x = -width * 0.5f;
                for (int i = from; i < to; i++)
                {
                    Vector2 size = pills[i].sizeDelta;
                    UIFactory.Top(pills[i], x + size.x * 0.5f, y + r * Line, size.x, size.y);
                    x += size.x + Gap;
                }
            }
        }

        public void Show() => Open();
        public void RefreshItems() => Refresh();

        protected override void Refresh()
        {
            GrowthSettings s = db.config.growth;
            int have = Inventory.Gold;
            gold.text = have.ToString("N0", System.Globalization.CultureInfo.InvariantCulture);
            float w = gold.preferredWidth + 84f;
            UIFactory.Center(coin.rectTransform, -w * 0.5f + 34f, 0f, 68f, 68f);
            UIFactory.Center(gold.rectTransform, 42f, 0f, w - 84f + 4f, 76f);
            for (int i = 0; i < cards.Count; i++)
            {
                bool can = have >= s.BoxPrice(cards[i].element, cards[i].premium);
                cards[i].face.sprite = can ? db.ui.button : db.ui.buttonOff;
                cards[i].price.Outlined(0f, can ? UiColor.Rgb(0xb04a1c) : UiColor.Rgb(0x73857d), 4.4f);
            }
            note.text = "금화는 이기든 지든 판이 끝나면 받아요";
            note.color = UiColor.Dim;
        }

        void Buy(Card card)
        {
            if (!Inventory.BuyBox(db, card.element, card.premium, out ItemStack item))
            {
                note.text = "금화가 " + (db.config.growth.BoxPrice(card.element, card.premium) - Inventory.Gold) + " 모자라요";
                note.color = UiColor.Red;
                PopIn.Play(note, 0f, 0.25f, 0.8f);
                return;
            }
            gm.RefreshItems();
            gm.ShowItems(card.Name, new List<ItemStack> { item }, db.Box(card.element, card.premium, false), db.Box(card.element, card.premium, true));
        }
    }
}
