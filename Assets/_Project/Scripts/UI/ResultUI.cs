using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>승리·패배 결과 화면. 숫자는 0부터 빠르게 올라간다.</summary>
    public class ResultUI : MonoBehaviour
    {
        const float CountDelay = 0.45f, CountTime = 0.7f;

        GameDatabase db;
        RectTransform root, rays, loot, goldRow, coin, gemPart, gemIcon;
        Text gold, goldName, gems, gemName;
        readonly List<GameObject> tiles = new List<GameObject>();
        int goldAmount, gemAmount;
        Image dim, light;
        Text title, stage;
        readonly Text[] values = new Text[3];
        readonly RectTransform[] rows = new RectTransform[3];
        RectTransform panel, homeButton, againButton;
        Text againLabel, questText;
        Image questTag;
        Image hero;
        bool won;
        float time;
        int seconds, level, kills, shown = -1;

        public static ResultUI Create(Transform canvas, GameDatabase db, Action onHome, Action onAgain)
        {
            UiArt art = db.ui;
            Image back = UIFactory.Image("ResultUI", canvas, null, UiColor.Alpha(UiColor.Scrim, 0.94f), false, true);
            UIFactory.Stretch(back.rectTransform);
            Mist.Add(back, 0.94f);
            var ui = back.gameObject.AddComponent<ResultUI>();
            ui.root = back.rectTransform;
            ui.dim = back;

            ui.light = UIFactory.Image("Rays", ui.root, art.rays, Color.white);
            ui.rays = ui.light.rectTransform;
            UIFactory.Center(ui.rays, 0f, 400f, 1640f, 1640f);
            ui.title = UIFactory.Label("Title", ui.root, "", 200, UiColor.Ink).Bold();
            UIFactory.Center(ui.title.rectTransform, 0f, 420f, 1060f, 270f);
            ui.stage = UIFactory.Label("Stage", ui.root, "", 48, UiColor.Ink);
            UIFactory.Center(ui.stage.rectTransform, 0f, 256f, 900f, 70f);

            ui.db = db;
            ui.panel = UIFactory.Panel("Panel", ui.root, art.panel, 0.42f);
            UIFactory.Center(ui.panel, 0f, 118f, 880f, 216f);
            Sprite[] icons = { art.clock, art.star, art.skull };
            string[] names = { "생존 시간", "도달 레벨", "처치 수" };
            Color[] tints = { UiColor.Teal, UiColor.Flame, UiColor.Ink };
            for (int i = 0; i < 3; i++)
            {
                Image row = UIFactory.Image("Row", ui.panel, art.inset, Color.white, true);
                ui.rows[i] = row.rectTransform;
                UIFactory.Center(row.rectTransform, (i - 1) * 276f, 0f, 262f, 170f);
                Image icon = UIFactory.Image("Icon", row.transform, icons[i], tints[i]);
                UIFactory.Center(icon.rectTransform, -82f, 34f, 58f, 58f);
                ui.values[i] = UIFactory.Label("Value", row.transform, "0", 58, UiColor.Ink);
                UIFactory.Center(ui.values[i].rectTransform, 34f, 34f, 176f, 76f);
                Text name = UIFactory.Label("Name", row.transform, names[i], 36, UiColor.Soft);
                UIFactory.Center(name.rectTransform, 0f, -42f, 250f, 54f);
            }

            // 받은 것: 금화와 첫 승리 보석 한 줄, 이겼을 때는 그 아래에 장비와 원소
            ui.loot = UIFactory.Panel("Loot", ui.root, art.panel, 0.42f);
            ui.goldRow = UIFactory.Rect("Gold", ui.loot);
            ui.coin = UIFactory.Image("Coin", ui.goldRow, db.coin, Color.white).rectTransform;
            ui.gold = UIFactory.Label("Amount", ui.goldRow, "", 68, UiColor.Gold, TextAnchor.MiddleLeft);
            ui.goldName = UIFactory.Label("Name", ui.goldRow, "금화", 40, UiColor.Soft, TextAnchor.MiddleLeft);
            ui.gemPart = UIFactory.Rect("Gems", ui.goldRow);
            Image gem = UIFactory.Image("Gem", ui.gemPart, db.gem, Color.white);
            gem.preserveAspect = true;
            ui.gemIcon = gem.rectTransform;
            ui.gems = UIFactory.Label("Amount", ui.gemPart, "", 68, UiColor.Gem, TextAnchor.MiddleLeft);
            ui.gemName = UIFactory.Label("Name", ui.gemPart, "첫 승리", 40, UiColor.Soft, TextAnchor.MiddleLeft);

            // 제목 위에 서 있는 주인공 (이기면 뛰고, 지면 풀이 죽는다)
            ui.hero = UIFactory.Image("Hero", ui.root, art.hero, Color.white);
            UIFactory.Center(ui.hero.rectTransform, 0f, 700f, 400f, 400f);
            ui.hero.rectTransform.SetSiblingIndex(ui.title.rectTransform.GetSiblingIndex());

            Button home = UIFactory.BigButton("Home", ui.root, "로비로", 60, out _, out _, ButtonTone.Blue);
            ui.homeButton = (RectTransform)home.transform;
            home.onClick.AddListener(() => onHome());
            ui.questText = UIFactory.Pill("Quest", ui.homeButton, "의뢰 완료", 34, UiColor.Flame, UiColor.Paper, out ui.questTag);
            Button again = UIFactory.BigButton("Again", ui.root, "", 60, out _, out ui.againLabel);
            ui.againButton = (RectTransform)again.transform;
            again.onClick.AddListener(() => onAgain());

            ui.root.gameObject.SetActive(false);
            return ui;
        }

        public void Show(bool victory, bool hasNext, string stageName, float survived, int reachedLevel, int killCount, Sprite portrait, RunReward reward)
        {
            title.text = victory ? "승리!" : "패배";
            title.color = victory ? UiColor.Rgb(0xd9561e) : UiColor.Ink;
            title.Outlined(victory ? 8f : 0f, UiColor.Paper);
            light.color = UiColor.Rgb(0xfff6d8, victory ? 0.55f : 0.16f);
            stage.text = stageName;
            won = victory;
            againLabel.text = hasNext ? "다음 스테이지" : "다시 도전";
            hero.sprite = portrait;
            hero.color = victory ? Color.white : UiColor.Rgb(0xb9c4bf);
            PopIn.Play(hero, 0f, 0.4f, 0.5f, 60f);
            seconds = Mathf.FloorToInt(survived);
            level = reachedLevel;
            kills = killCount;
            time = 0f;
            shown = -1;
            ShowReward(reward);
            root.gameObject.SetActive(true);
            root.SetAsLastSibling();

            PopIn.Play(title, 0.05f, 0.42f, victory ? 0.2f : 0.7f);
            PopIn.Play(stage, 0.2f, 0.3f, 0.8f);
            PopIn.Play(panel, 0.22f, 0.32f, 0.88f, 60f);
            for (int i = 0; i < rows.Length; i++) PopIn.Play(rows[i], 0.34f + i * 0.09f, 0.28f, 0.92f);
            PopIn.Play(loot, 0.5f, 0.32f, 0.88f, 60f);
            PopIn.Play(homeButton, 0.75f, 0.32f, 0.6f);
            PopIn.Play(againButton, 0.83f, 0.32f, 0.6f);
            Tick(0f);
        }

        void ShowReward(RunReward reward)
        {
            for (int i = 0; i < tiles.Count; i++) Destroy(tiles[i]);
            tiles.Clear();
            goldAmount = reward != null ? reward.gold : 0;
            gemAmount = reward != null ? reward.gems : 0;
            int count = reward != null ? reward.items.Count : 0;
            float height = count > 0 ? 400f : 150f;
            UIFactory.Center(loot, 0f, -14f - height * 0.5f, 880f, height);
            UIFactory.Top(goldRow, 0f, count > 0 ? 78f : 72f, 800f, 90f);
            LayoutMoney();
            if (gemAmount > 0) PopIn.Play(gemPart, 0.72f, 0.36f, 0.3f);
            // 행운으로 하나 더 받으면 그만큼 좁혀서 판 안에 모두 놓는다
            float step = Mathf.Min(206f, 838f / Mathf.Max(1, count)), tile = Mathf.Min(164f, step - 18f);
            for (int i = 0; i < count; i++)
            {
                RectTransform holder = UIFactory.Rect("Item", loot);
                UIFactory.Top(holder, (i - (count - 1) * 0.5f) * step, 256f, step - 6f, 250f);
                Image icon = ItemTile.Create(holder, db, reward.items[i], tile);
                UIFactory.Center(icon.rectTransform, 0f, 26f, tile, tile);
                if (reward.items[i].isNew) ItemTile.Badge(icon, db.ui.star, UiColor.Flame);
                Text name = UIFactory.Label("Name", holder, reward.items[i].Name, 32, UiColor.Ink).Fit(20);
                UIFactory.Center(name.rectTransform, 0f, -98f, step - 6f, 44f);
                PopIn.Play(holder, 0.8f + i * 0.1f, 0.3f, 0.4f);
                tiles.Add(holder.gameObject);
            }
            float y = -14f - height - 124f;
            UIFactory.Center(homeButton, -252f, y, 376f, 156f);
            int quests = reward != null ? reward.quests : 0;
            questTag.gameObject.SetActive(quests > 0);
            questText.text = quests > 1 ? "의뢰 " + quests + "개 완료" : "의뢰 완료";
            UIFactory.FitPill(questText, questTag);
            UIFactory.Place(questTag.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 0.5f), new Vector2(0f, 2f), questTag.rectTransform.sizeDelta);
            if (quests > 0) PopIn.Play(questTag, 1.15f, 0.34f, 0.3f);
            UIFactory.Center(againButton, 194f, y, 492f, 156f);
        }

        /// <summary>금화와 (있으면) 보석을 나란히 가운데에 놓는다. 숫자가 올라가는 동안 흔들리지 않게 마지막 숫자의 폭으로 잡는다</summary>
        void LayoutMoney()
        {
            const float Gap = 58f;
            gemPart.gameObject.SetActive(gemAmount > 0);
            gold.text = "+" + goldAmount;
            gems.text = "+" + gemAmount;
            float goldWidth = MoneyWidth(goldName, gold), gemWidth = gemAmount > 0 ? MoneyWidth(gemName, gems) : 0f;
            float left = -(goldWidth + (gemAmount > 0 ? Gap + gemWidth : 0f)) * 0.5f;
            PlaceMoney(coin, goldName, gold, left);
            if (gemAmount <= 0) return;
            UIFactory.Center(gemPart, left + goldWidth + Gap + gemWidth * 0.5f, 0f, gemWidth, 90f);
            PlaceMoney(gemIcon, gemName, gems, -gemWidth * 0.5f);
        }

        static float MoneyWidth(Text name, Text number) => 88f + name.preferredWidth + 26f + number.preferredWidth;

        static void PlaceMoney(RectTransform icon, Text name, Text number, float left)
        {
            float n = name.preferredWidth, w = number.preferredWidth;
            UIFactory.Center(icon, left + 37f, 0f, 74f, 74f);
            UIFactory.Center(name.rectTransform, left + 88f + n * 0.5f, 0f, n + 4f, 60f);
            UIFactory.Center(number.rectTransform, left + 114f + n + w * 0.5f, 0f, w + 8f, 90f);
        }

        void Update() => Tick(Time.unscaledDeltaTime);

        void Tick(float dt)
        {
            time += dt;
            dim.color = UiColor.Alpha(won ? UiColor.Scrim : UiColor.Rgb(0x7e9690), 0.94f * Mathf.Clamp01(time / 0.25f));
            rays.localRotation = Quaternion.Euler(0f, 0f, -Time.unscaledTime * 6f);
            hero.rectTransform.localRotation = Quaternion.Euler(0f, 0f, won ? 5f * Mathf.Sin(time * 5f) : 9f);
            float t = Mathf.Clamp01((time - CountDelay) / CountTime);
            int step = Mathf.RoundToInt(t * 60f);
            if (step == shown) return;
            shown = step;
            float k = 1f - (1f - t) * (1f - t);
            int s = Mathf.RoundToInt(seconds * k);
            values[0].text = (s / 60).ToString("00") + ":" + (s % 60).ToString("00");
            values[1].text = Mathf.RoundToInt(level * k).ToString();
            values[2].text = Mathf.RoundToInt(kills * k).ToString();
            gold.text = "+" + Mathf.RoundToInt(goldAmount * k);
            gems.text = "+" + Mathf.RoundToInt(gemAmount * k);
        }
    }
}
