using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>상점: 장비 상자와 원소 상자. 지금은 게임 안 금화로만 산다. 확률은 사기 전에 그대로 보여 준다.</summary>
    public class ShopUI : PopupUI
    {
        class Card
        {
            public bool element;
            public Image face;
            public Text price;
        }

        GameManager gm;
        Text gold, note;
        RectTransform goldRow;
        Image coin;
        readonly List<Card> cards = new List<Card>();

        public static ShopUI Create(Transform canvas, GameManager manager)
        {
            ShopUI ui = Make<ShopUI>("ShopUI", canvas, manager.Database, "상점", 960f, 1500f);
            ui.gm = manager;
            return ui;
        }

        protected override void Build()
        {
            AddCloseButton();
            goldRow = UIFactory.Rect("Gold", panel);
            UIFactory.Top(goldRow, 0f, 194f, 500f, 76f);
            coin = UIFactory.Image("Coin", goldRow, db.coin, Color.white);
            gold = UIFactory.Label("Amount", goldRow, "0", 58, UiColor.Ink, TextAnchor.MiddleLeft);

            GrowthSettings s = db.config.growth;
            int kinds = db.equipment.Count;
            AddCard(0, false, "장비 상자", "장비 " + kinds + "종 중 하나가 나와요\n어느 장비든 확률이 같아요", db.equipmentBox, s);
            AddCard(1, true, "원소 상자", "불, 물, 풀 중 하나가 나와요\n어느 원소든 확률이 같아요", db.elementBox, s);
            note = UIFactory.Label("Note", panel, "", 36, UiColor.Dim).Fit(26);
            UIFactory.Bottom(note.rectTransform, 0f, 70f, 860f, 56f);
        }

        void AddCard(int index, bool element, string label, string text, Sprite box, GrowthSettings s)
        {
            Image back = UIFactory.Image(element ? "ElementBox" : "EquipmentBox", panel, db.ui.inset, Color.white, true);
            UIFactory.Top(back.rectTransform, 0f, 526f + index * 582f, 864f, 556f);
            Vector2 corner = new Vector2(0f, 1f), pivot = new Vector2(0f, 0.5f);
            Image picture = UIFactory.Image("Picture", back.transform, box, Color.white);
            picture.preserveAspect = true;
            UIFactory.Corner(picture.rectTransform, 188f, 196f, 326f, 300f);
            Text name = UIFactory.Label("Name", back.transform, label, 64, UiColor.Ink, TextAnchor.MiddleLeft).Bold();
            UIFactory.Place(name.rectTransform, corner, pivot, new Vector2(380f, -76f), new Vector2(460f, 84f));
            Text desc = UIFactory.Label("Text", back.transform, text, 36, UiColor.InkDim, TextAnchor.UpperLeft);
            desc.lineSpacing = 1.1f;
            UIFactory.Place(desc.rectTransform, corner, corner, new Vector2(380f, -132f), new Vector2(470f, 100f));

            // 나올 수 있는 등급과 확률
            float x = 380f, y = -266f;
            for (int i = 0; i < GradeInfo.Count; i++)
            {
                float chance = s.boxOdds.Chance(i);
                if (chance <= 0f) continue;
                UIFactory.Pill("Odds", back.transform, GradeInfo.Name((Grade)i) + " " + EquipmentData.Percent(chance), 34, GradeInfo.ColorOf((Grade)i), UiColor.Paper, out Image pill);
                float w = pill.rectTransform.sizeDelta.x;
                if (x + w > 846f && x > 380f) { x = 380f; y -= 66f; }
                UIFactory.Place(pill.rectTransform, corner, pivot, new Vector2(x, y), pill.rectTransform.sizeDelta);
                x += w + 12f;
            }

            var card = new Card { element = element };
            Button buy = UIFactory.BigButton(element ? "BuyElement" : "BuyEquipment", back.transform, "", 64, out card.face, out card.price);
            UIFactory.Bottom((RectTransform)buy.transform, 0f, 98f, 780f, 142f);
            card.price.text = (element ? s.elementBoxPrice : s.equipmentBoxPrice).ToString();
            Image c = UIFactory.Image("Coin", buy.transform, db.coin, Color.white);
            UIFactory.Center(c.rectTransform, -card.price.preferredWidth * 0.5f - 50f, 8f, 76f, 76f);
            buy.onClick.AddListener(() => Buy(card));
            cards.Add(card);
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
                bool can = have >= (cards[i].element ? s.elementBoxPrice : s.equipmentBoxPrice);
                cards[i].face.sprite = can ? db.ui.button : db.ui.buttonOff;
                cards[i].price.Outlined(0f, can ? UiColor.Rgb(0xb04a1c) : UiColor.Rgb(0x73857d), 4.4f);
            }
            note.text = "금화는 이기든 지든 판이 끝나면 받아요";
            note.color = UiColor.Dim;
        }

        void Buy(Card card)
        {
            GrowthSettings s = db.config.growth;
            if (!Inventory.BuyBox(db, card.element, out ItemStack item))
            {
                note.text = "금화가 " + ((card.element ? s.elementBoxPrice : s.equipmentBoxPrice) - Inventory.Gold) + " 모자라요";
                note.color = UiColor.Red;
                PopIn.Play(note, 0f, 0.25f, 0.8f);
                return;
            }
            gm.RefreshItems();
            gm.ShowItems(card.element ? "원소 상자" : "장비 상자", new List<ItemStack> { item },
                card.element ? db.elementBox : db.equipmentBox, card.element ? db.elementBoxOpen : db.equipmentBoxOpen);
        }
    }
}
