using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 보물상자를 여는 화면: 상자가 들썩이다 열리고 유물이 하나씩 나온다. 하나를 고르면 닫힌다.
    /// 유물을 다 모았으면 대신 강해진 스킬을 보여 주고, 아무 곳이나 누르면 닫힌다.
    /// </summary>
    public class ChestUI : MonoBehaviour
    {
        /// <summary>열린 상자 그림은 뚜껑이 솟는 만큼 몸통이 아래에 그려져 있다. 바닥을 맞추려고 올리는 양 (그림 높이 대비)</summary>
        public const float OpenLift = 0.128f;

        const float OpenTime = 0.55f;                       // 상자가 들썩이는 시간
        const float RowDelay = 0.16f, RowWidth = 900f, RowHeight = 176f, RowGap = 22f, ChestWidth = 460f;
        const float RelicWidth = 980f, RelicHeight = 236f;  // 유물 카드

        GameDatabase db;
        RectTransform root, content, rays, title, chestRect, hint;
        Image dim, chest, flash;
        readonly List<RectTransform> rows = new List<RectTransform>(3);
        Action onClosed;
        Action<RelicKind> onPicked;                         // 있으면 유물을 고르는 중이다
        List<RelicKind> relics;
        Text hintText;
        float time, readyTime;
        bool opened;

        public bool IsOpen => root != null && root.gameObject.activeSelf;

        public static ChestUI Create(Transform canvas, GameDatabase database)
        {
            Image back = UIFactory.Image("ChestUI", canvas, null, UiColor.Alpha(UiColor.Night, 0.94f), false, true);
            UIFactory.Stretch(back.rectTransform);
            Mist.Add(back, 0.3f);
            var ui = back.gameObject.AddComponent<ChestUI>();
            ui.db = database;
            ui.dim = back;
            ui.root = back.rectTransform;
            var button = back.gameObject.AddComponent<Button>();
            button.transition = Selectable.Transition.None;
            button.onClick.AddListener(() => ui.TryClose());

            ui.content = UIFactory.Rect("Content", ui.root);
            UIFactory.Stretch(ui.content);
            Image light = UIFactory.Image("Rays", ui.content, database.ui.rays, UiColor.Rgb(0xffd980, 0.55f));
            ui.rays = light.rectTransform;
            ui.flash = UIFactory.Image("Flash", ui.content, database.softCircle, UiColor.Rgb(0xfff2c4, 0f));
            Text caption = UIFactory.Label("Title", ui.content, "보물상자!", 124, UiColor.MenuOn).Bold();
            ui.title = caption.rectTransform;
            ui.chest = UIFactory.Image("Chest", ui.content, database.chest, Color.white);
            ui.chest.preserveAspect = true;
            ui.chestRect = ui.chest.rectTransform;
            Text tap = UIFactory.Label("Hint", ui.content, "눌러서 계속하기", 50, UiColor.Paper);
            ui.hint = tap.rectTransform;
            ui.hintText = tap;
            ui.root.gameObject.SetActive(false);
            return ui;
        }

        public void Show(List<LevelUpOption> rewards, Action closed)
        {
            onClosed = closed;
            onPicked = null;
            relics = null;
            Begin(rewards.Count, i => BuildRow(rewards[i]), RowWidth, RowHeight, "눌러서 계속하기");
        }

        /// <summary>유물 중 하나를 고르게 한다. 고르기 전에는 닫히지 않는다</summary>
        public void ShowRelics(List<RelicKind> choices, Action<RelicKind> picked)
        {
            onClosed = null;
            onPicked = picked;
            relics = choices;
            Begin(choices.Count, i => BuildRelic(choices[i]), RelicWidth, RelicHeight, "하나를 골라 보세요");
        }

        void Begin(int count, Func<int, RectTransform> build, float rowWidth, float rowHeight, string hintLabel)
        {
            for (int i = 0; i < rows.Count; i++) Destroy(rows[i].gameObject);
            rows.Clear();
            hintText.text = hintLabel;

            float rowsHeight = count * (rowHeight + RowGap), below = onPicked != null ? 26f : 0f;     // 카드가 상자에 닿지 않게
            float top = (190f + 420f + below + rowsHeight + 90f) * 0.5f;
            UIFactory.Center(title, 0f, top - 50f, 1040f, 160f);
            float chestY = top - 190f - 200f;
            UIFactory.Center(chestRect, 0f, chestY, ChestWidth, ChestWidth * 0.92f);
            UIFactory.Center(rays, 0f, chestY, 1300f, 1300f);
            UIFactory.Center(flash.rectTransform, 0f, chestY, 900f, 900f);
            float y = top - 190f - 420f - below;
            for (int i = 0; i < count; i++)
            {
                RectTransform row = build(i);
                UIFactory.Center(row, 0f, y - i * (rowHeight + RowGap) - rowHeight * 0.5f, rowWidth, rowHeight);
                row.gameObject.SetActive(false);
                rows.Add(row);
            }
            UIFactory.Center(hint, 0f, y - rowsHeight - 50f, 800f, 60f);
            hint.gameObject.SetActive(false);

            chest.sprite = db.chest;
            opened = false;
            time = 0f;
            readyTime = OpenTime + count * RowDelay + 0.35f;
            root.gameObject.SetActive(true);
            root.SetAsLastSibling();
            PopIn.Play(title, 0f, 0.3f, 0.4f);
            Sound.Play(Sfx.LevelUp);
            Animate();
        }

        public void Hide() => root.gameObject.SetActive(false);

        /// <summary>결과가 모두 나온 뒤에만 닫힌다 (조이스틱을 누르던 손가락에 바로 닫히지 않게)</summary>
        public bool TryClose()
        {
            if (!IsOpen || onPicked != null || time < readyTime) return false;
            Hide();
            Sound.Play(Sfx.Pick);
            onClosed?.Invoke();
            return true;
        }

        /// <summary>지금 고를 수 있는 유물 (고르는 중이 아니면 null)</summary>
        public IReadOnlyList<RelicKind> Relics => IsOpen && onPicked != null ? relics : null;

        /// <summary>유물을 고른다. 카드가 다 나오기 전에는 받지 않는다</summary>
        public bool Pick(int index)
        {
            if (!IsOpen || onPicked == null || time < readyTime || index < 0 || index >= relics.Count) return false;
            Action<RelicKind> done = onPicked;
            onPicked = null;
            Hide();
            done(relics[index]);
            return true;
        }

        void Update()
        {
            time += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            if (!opened && time >= OpenTime)
            {
                opened = true;
                chest.sprite = db.chestOpen;
                chestRect.anchoredPosition += new Vector2(0f, ChestWidth * 0.917f * OpenLift);
                Sound.Play(Sfx.Rare);
            }
            if (opened)
                for (int i = 0; i < rows.Count; i++)
                    if (!rows[i].gameObject.activeSelf && time >= OpenTime + 0.1f + i * RowDelay)
                    {
                        rows[i].gameObject.SetActive(true);
                        PopIn.Play(rows[i], 0f, 0.28f, 0.6f, 60f);
                    }
            if (!hint.gameObject.activeSelf && time >= readyTime) hint.gameObject.SetActive(true);
            Animate();
        }

        void Animate()
        {
            dim.color = UiColor.Alpha(UiColor.Night, 0.94f * Mathf.Clamp01(time / 0.15f));
            rays.localRotation = Quaternion.Euler(0f, 0f, -Time.unscaledTime * 10f);
            float shake = opened ? 0f : Mathf.Sin(time * 46f) * 7f * Mathf.Clamp01(time / OpenTime);
            float after = Mathf.Clamp01((time - OpenTime) / 0.3f);
            float scale = opened ? Mathf.Lerp(1.28f, 1f, 1f - (1f - after) * (1f - after)) : 1f + 0.05f * Mathf.Abs(Mathf.Sin(time * 23f));
            chestRect.localRotation = Quaternion.Euler(0f, 0f, shake);
            chestRect.localScale = new Vector3(scale, scale, 1f);
            float ray = opened ? Mathf.Lerp(0.5f, 1f, after) : 0f;
            rays.localScale = new Vector3(ray, ray, 1f);
            flash.color = UiColor.Rgb(0xfff2c4, opened ? 0.85f * (1f - after) : 0f);
        }

        /// <summary>유물 카드 한 장. 레벨업 카드와 같은 모양이라 누를 수 있다는 것이 바로 보인다</summary>
        RectTransform BuildRelic(RelicKind kind)
        {
            RectTransform card = UIFactory.Rect("Relic", content);
            RectTransform body = UIFactory.Panel("Body", card, db.ui.card, 0.42f, true);
            UIFactory.Stretch(body);
            Image icon = UIFactory.Image("Icon", body, db.relicIcons[(int)kind], Color.white);
            icon.preserveAspect = true;
            UIFactory.Corner(icon.rectTransform, 132f, RelicHeight * 0.5f - 4f, 190f, 190f);
            Vector2 corner = new Vector2(0f, 1f);
            Text name = UIFactory.Label("Name", body, RunRelics.Name(kind), 58, UiColor.Ink, TextAnchor.MiddleLeft);
            Text desc = UIFactory.Label("Description", body, RunRelics.Describe(kind, db.config.relics), 38, UiColor.InkDim, TextAnchor.UpperLeft).Fit(28);
            desc.lineSpacing = 1.05f;
            float down = desc.preferredWidth > 670f ? 0f : 22f;      // 한 줄이면 글자 묶음을 카드 가운데로 내린다
            UIFactory.Place(name.rectTransform, corner, new Vector2(0f, 0.5f), new Vector2(262f, -62f - down), new Vector2(660f, 70f));
            UIFactory.Place(desc.rectTransform, corner, new Vector2(0f, 1f), new Vector2(262f, -102f - down), new Vector2(676f, 104f));
            UIFactory.MakeButton(body.gameObject, body.Find("Face").GetComponent<Image>()).onClick.AddListener(() => Pick(relics.IndexOf(kind)));
            body.GetComponent<ButtonPress>().ClickSound = Sfx.Pick;
            return card;
        }

        RectTransform BuildRow(LevelUpOption option)
        {
            RectTransform row = UIFactory.Rect("Reward", content);
            RectTransform body = UIFactory.Panel("Body", row, option.type == LevelUpOptionType.Evolution ? db.ui.cardGold : db.ui.card, 0.4f);
            UIFactory.Stretch(body);
            Image icon = UIFactory.Image("Icon", body, option.icon, Color.white);
            icon.preserveAspect = true;
            UIFactory.Corner(icon.rectTransform, 98f, RowHeight * 0.5f, 146f, 146f);

            Vector2 corner = new Vector2(0f, 1f), pivot = new Vector2(0f, 0.5f);
            Text name = UIFactory.Label("Name", body, option.title, 56, UiColor.Ink, TextAnchor.MiddleLeft);
            UIFactory.Place(name.rectTransform, corner, pivot, new Vector2(196f, -54f), new Vector2(420f, 62f));
            Text desc = UIFactory.Label("Description", body, UIFactory.Clean(option.description), 38, UiColor.InkDim, TextAnchor.UpperLeft).Fit(26);
            UIFactory.Place(desc.rectTransform, corner, new Vector2(0f, 1f), new Vector2(196f, -88f), new Vector2(672f, 82f));

            string level = option.type == LevelUpOptionType.Evolution ? "진화!"
                : option.type == LevelUpOptionType.Heal ? "" : option.IsMaxLevel ? "MAX" : "Lv." + (option.nextLevel - 1) + " > " + option.nextLevel;
            if (level != "")
            {
                UIFactory.Pill("Level", body, level, 40, UiColor.GoldDeep, UiColor.OnGold, out Image pill);
                UIFactory.Place(pill.rectTransform, Vector2.one, new Vector2(1f, 0.5f), new Vector2(-34f, -54f), pill.rectTransform.sizeDelta);
            }
            return row;
        }
    }
}
