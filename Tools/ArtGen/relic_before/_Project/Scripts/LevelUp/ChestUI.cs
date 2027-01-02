using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>보물상자를 여는 화면: 상자가 들썩이다 열리고, 강해진 스킬이 하나씩 나온다. 아무 곳이나 누르면 닫힌다.</summary>
    public class ChestUI : MonoBehaviour
    {
        /// <summary>열린 상자 그림은 뚜껑이 솟는 만큼 몸통이 아래에 그려져 있다. 바닥을 맞추려고 올리는 양 (그림 높이 대비)</summary>
        public const float OpenLift = 0.128f;

        const float OpenTime = 0.55f;                       // 상자가 들썩이는 시간
        const float RowDelay = 0.16f, RowWidth = 900f, RowHeight = 176f, RowGap = 22f, ChestWidth = 460f;

        GameDatabase db;
        RectTransform root, content, rays, title, chestRect, hint;
        Image dim, chest, flash;
        readonly List<RectTransform> rows = new List<RectTransform>(3);
        Action onClosed;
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
            ui.root.gameObject.SetActive(false);
            return ui;
        }

        public void Show(List<LevelUpOption> rewards, Action closed)
        {
            onClosed = closed;
            for (int i = 0; i < rows.Count; i++) Destroy(rows[i].gameObject);
            rows.Clear();

            float rowsHeight = rewards.Count * (RowHeight + RowGap);
            float top = (190f + 420f + rowsHeight + 90f) * 0.5f;
            UIFactory.Center(title, 0f, top - 50f, 1040f, 160f);
            float chestY = top - 190f - 200f;
            UIFactory.Center(chestRect, 0f, chestY, ChestWidth, ChestWidth * 0.92f);
            UIFactory.Center(rays, 0f, chestY, 1300f, 1300f);
            UIFactory.Center(flash.rectTransform, 0f, chestY, 900f, 900f);
            float y = top - 190f - 420f;
            for (int i = 0; i < rewards.Count; i++)
            {
                RectTransform row = BuildRow(rewards[i]);
                UIFactory.Center(row, 0f, y - i * (RowHeight + RowGap) - RowHeight * 0.5f, RowWidth, RowHeight);
                row.gameObject.SetActive(false);
                rows.Add(row);
            }
            UIFactory.Center(hint, 0f, y - rowsHeight - 50f, 800f, 60f);
            hint.gameObject.SetActive(false);

            chest.sprite = db.chest;
            opened = false;
            time = 0f;
            readyTime = OpenTime + rewards.Count * RowDelay + 0.35f;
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
            if (!IsOpen || time < readyTime) return false;
            Hide();
            Sound.Play(Sfx.Pick);
            onClosed?.Invoke();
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
