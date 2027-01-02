using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 로비의 강화 탭. 금화로 올리면 모든 판에 계속 적용된다. 왼쪽 줄은 싸움에, 오른쪽 줄은 성장과 보상에 도움이 되는 것이다.
    /// 수치와 값은 GameConfig의 성장 설정(upgrades)에 있다.
    /// </summary>
    public class UpgradeUI : MonoBehaviour
    {
        const float Width = 1000f, CardWidth = 492f, CardStep = 508f, Gap = 16f;
        const float HeadY = 150f, CardsTop = 186f, CardMin = 246f, CardMax = 300f;
        static readonly UpgradeKind[] Left = { UpgradeKind.Health, UpgradeKind.Power, UpgradeKind.Guard, UpgradeKind.Speed, UpgradeKind.Revive };
        static readonly UpgradeKind[] Right = { UpgradeKind.Learn, UpgradeKind.Reach, UpgradeKind.Reroll, UpgradeKind.Purse, UpgradeKind.Luck };
        static readonly Color PipOff = UiColor.Rgb(0xd3d6bd);

        class Card
        {
            public UpgradeInfo info;
            public RectTransform root;
            public Image icon, face, coin;
            public Text now, label;
            public Button button;
            public readonly List<Image> pips = new List<Image>();
        }

        GameManager gm;
        GameDatabase db;
        RectTransform page;
        float pageHeight = -1f;
        readonly List<Card> cards = new List<Card>();

        public static UpgradeUI Create(RectTransform page, GameManager manager)
        {
            var ui = page.gameObject.AddComponent<UpgradeUI>();
            ui.gm = manager;
            ui.db = manager.Database;
            ui.page = page;
            ui.Build();
            ui.Refresh();
            return ui;
        }

        static string Number(int n) => n.ToString("N0", CultureInfo.InvariantCulture);

        void Build()
        {
            // 위쪽 왼편은 로비가 보여 주는 금화와 보석의 자리
            Text note = UIFactory.Label("Note", page, "모든 판에 계속 적용돼요", 34, UiColor.Soft, TextAnchor.MiddleRight).Fit(24);
            UIFactory.Top(note.rectTransform, 280f, 58f, 420f, 60f);

            for (int side = 0; side < 2; side++)
            {
                Text head = UIFactory.Label("Head" + side, page, side == 0 ? "전투" : "모험", 42, UiColor.Ink, TextAnchor.MiddleLeft).Bold();
                UIFactory.Top(head.rectTransform, (side - 0.5f) * CardStep + 16f, HeadY, CardWidth, 56f);
                UpgradeKind[] kinds = side == 0 ? Left : Right;
                for (int i = 0; i < kinds.Length; i++) AddCard(kinds[i]);
            }
        }

        void AddCard(UpgradeKind kind)
        {
            UpgradeInfo info = Upgrades.Info(kind);
            if (info == null) return;
            var card = new Card { info = info, root = UIFactory.Panel("Up" + kind, page, db.ui.card, 0.3f) };
            Transform body = card.root;
            Vector2 corner = new Vector2(0f, 1f), pivot = new Vector2(0f, 0.5f);
            int art = (int)kind;
            card.icon = UIFactory.Image("Icon", body, art < db.upgradeIcons.Length ? db.upgradeIcons[art] : null, Color.white);
            UIFactory.Corner(card.icon.rectTransform, 84f, 86f, 124f, 124f);
            Text name = UIFactory.Label("Name", body, info.name, 42, UiColor.Ink, TextAnchor.MiddleLeft);
            UIFactory.Place(name.rectTransform, corner, pivot, new Vector2(162f, -46f), new Vector2(310f, 54f));
            Text text = UIFactory.Label("Text", body, info.text, 28, UiColor.InkDim, TextAnchor.MiddleLeft).Fit(20);
            UIFactory.Place(text.rectTransform, corner, pivot, new Vector2(162f, -88f), new Vector2(312f, 38f));
            for (int i = 0; i < info.maxLevel; i++)
            {
                Image pip = UIFactory.Image("Pip", body, db.ui.disc, PipOff);
                UIFactory.Corner(pip.rectTransform, 173f + i * 27f, 126f, 19f, 19f);
                card.pips.Add(pip);
            }
            card.now = UIFactory.Label("Now", body, "", 36, UiColor.Gold, TextAnchor.MiddleLeft).Fit(24);
            UIFactory.Place(card.now.rectTransform, Vector2.zero, pivot, new Vector2(30f, 58f), new Vector2(222f, 60f));
            card.button = UIFactory.BigButton("Buy" + kind, body, "", 42, out card.face, out card.label);
            UIFactory.Place((RectTransform)card.button.transform, new Vector2(1f, 0f), new Vector2(1f, 0.5f), new Vector2(-18f, 58f), new Vector2(214f, 88f));
            card.coin = UIFactory.Image("Coin", card.button.transform, db.coin, Color.white);
            card.coin.preserveAspect = true;
            card.button.onClick.AddListener(() => Buy(card));
            cards.Add(card);
        }

        /// <summary>긴 화면에서는 카드가 조금 커지고, 남는 자리는 위아래로 나눈다</summary>
        void Layout(float height)
        {
            pageHeight = height;
            int rows = Mathf.Max(Left.Length, Right.Length);
            float room = height - CardsTop - 24f, h = Mathf.Clamp((room - Gap * (rows - 1)) / rows, CardMin, CardMax);
            for (int i = 0; i < cards.Count; i++)
            {
                bool right = System.Array.IndexOf(Right, cards[i].info.kind) >= 0;
                int row = System.Array.IndexOf(right ? Right : Left, cards[i].info.kind);
                UIFactory.Top(cards[i].root, (right ? 0.5f : -0.5f) * CardStep, CardsTop + row * (h + Gap) + h * 0.5f, CardWidth, h);
            }
        }

        void Buy(Card card)
        {
            if (!Inventory.BuyUpgrade(card.info.kind)) return;
            gm.RefreshItems();
            PopIn.Play(card.icon, 0f, 0.3f, 0.7f);
            PopIn.Play(card.now, 0f, 0.26f, 0.7f);
            Sound.Play(Sfx.Heal);
        }

        /// <summary>금화나 단계가 바뀐 뒤 숫자와 버튼을 맞춘다</summary>
        public void Refresh()
        {
            for (int i = 0; i < cards.Count; i++)
            {
                Card c = cards[i];
                int level = Upgrades.Level(c.info.kind);
                bool max = level >= c.info.maxLevel, can = !max && Inventory.Gold >= c.info.CostAt(level);
                for (int k = 0; k < c.pips.Count; k++) c.pips[k].color = k < level ? UiColor.Flame : PipOff;
                c.now.text = max ? c.info.Describe(level) : c.info.Describe(level) + " > " + c.info.Describe(level + 1);
                c.label.text = max ? "최대" : Number(c.info.CostAt(level));
                c.face.sprite = can ? db.ui.button : db.ui.buttonOff;
                c.label.Outlined(0f, can ? UiColor.Rgb(0xb04a1c) : UiColor.Rgb(0x73857d), 3f);
                c.button.interactable = !max;
                c.coin.enabled = !max;
                float w = c.label.preferredWidth;
                UIFactory.Center(c.coin.rectTransform, -w * 0.5f - 6f, 8f, 50f, 50f);
                c.label.rectTransform.anchoredPosition = new Vector2(max ? 0f : 26f, 8f);
            }
        }

        void Update()
        {
            if (!Mathf.Approximately(page.rect.height, pageHeight)) Layout(page.rect.height);
        }
    }
}
