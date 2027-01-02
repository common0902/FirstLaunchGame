using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>장비·원소 그림 한 칸: 등급 색 고리와 등급 이름표를 두른다</summary>
    public static class ItemTile
    {
        public static Image Create(Transform parent, GameDatabase db, ItemStack item, float size, bool owned = true)
        {
            Image tile = UIFactory.Image("Tile", parent, db.ui.disc, owned ? GradeInfo.BackOf(item.grade) : UiColor.Rgb(0xdfe2cd));
            tile.preserveAspect = true;
            tile.rectTransform.sizeDelta = new Vector2(size, size);
            Color color = owned ? GradeInfo.ColorOf(item.grade) : UiColor.Rgb(0xc3ccb9);
            Light(tile.transform, db, size, owned ? 0.75f : 0f);
            // 고리를 두 겹으로 겹쳐 작은 칸에서도 등급 색이 또렷하다
            float edge = size * 0.035f;
            UIFactory.Stretch(UIFactory.Image("Ring", tile.transform, db.ui.discLine, color).rectTransform, -edge, -edge, -edge, -edge);
            UIFactory.Stretch(UIFactory.Image("RingIn", tile.transform, db.ui.discLine, color).rectTransform, 0f, 0f, 0f, 0f);
            // 물건은 고리 위에 얹혀 살짝 넘친다. 없는 물건은 옅은 그림자로만 보인다
            Image art = UIFactory.Image("Item", tile.transform, item.Icon(db), owned ? Color.white : UiColor.Rgb(0x2a3a3c, 0.2f));
            art.preserveAspect = true;
            UIFactory.Center(art.rectTransform, 0f, owned ? size * 0.045f : 0f, size * 0.84f, size * 0.84f);
            if (!owned)
            {
                Image keyhole = UIFactory.Image("Lock", tile.transform, db.lockIcon, Color.white);
                UIFactory.Center(keyhole.rectTransform, 0f, 0f, size * 0.4f, size * 0.4f);
                return tile;
            }
            int font = Mathf.RoundToInt(Mathf.Clamp(size * 0.15f, 22f, 44f));
            UIFactory.Pill("Grade", tile.transform, GradeInfo.Name(item.grade), font, color, UiColor.Paper, out Image back);
            UIFactory.Bottom(back.rectTransform, 0f, 0f, back.rectTransform.sizeDelta.x, back.rectTransform.sizeDelta.y);
            return tile;
        }

        /// <summary>타이틀의 등불처럼 물건 뒤를 은은하게 밝힌다</summary>
        public static Image Light(Transform parent, GameDatabase db, float size, float alpha)
        {
            Image light = UIFactory.Image("Light", parent, db.softCircle, UiColor.Rgb(0xfff8e2, alpha));
            UIFactory.Center(light.rectTransform, 0f, size * 0.03f, size * 0.96f, size * 0.96f);
            return light;
        }

        /// <summary>오른쪽 위의 둥근 배지</summary>
        public static void Badge(Image icon, Sprite glyph, Color color, float turn = 0f)
        {
            float size = Mathf.Max(44f, icon.rectTransform.sizeDelta.x * 0.31f);
            Image badge = UIFactory.Disc("Badge", icon.transform, size, color, Color.clear, glyph, size * 0.66f);
            UIFactory.Place(badge.rectTransform, Vector2.one, new Vector2(0.5f, 0.5f), new Vector2(-size * 0.36f, -size * 0.36f), new Vector2(size, size));
            badge.transform.GetChild(0).localRotation = Quaternion.Euler(0f, 0f, turn);
        }
    }

    /// <summary>장비·원소 한 가지의 자세한 창: 효과, 등급별 개수, 합성, 장착</summary>
    public class ItemUI : PopupUI
    {
        GameManager gm;
        ItemStack kind;
        Image icon;
        Text effect, next, note, mergeLabel, wearLabel;
        Image mergeFace;
        RectTransform mergeButton, wearButton;
        readonly Image[] discs = new Image[GradeInfo.Count];
        readonly Text[] counts = new Text[GradeInfo.Count], names = new Text[GradeInfo.Count];

        public static ItemUI Create(Transform canvas, GameManager manager)
        {
            ItemUI ui = Make<ItemUI>("ItemUI", canvas, manager.Database, "", 880f, 1130f);
            ui.gm = manager;
            return ui;
        }

        protected override void Build()
        {
            AddCloseButton();
            effect = UIFactory.Label("Effect", panel, "", 54, UiColor.Gold).Fit(34);
            UIFactory.Top(effect.rectTransform, 0f, 494f, 780f, 70f);
            next = UIFactory.Label("Next", panel, "", 36, UiColor.InkDim).Fit(26);
            UIFactory.Top(next.rectTransform, 0f, 556f, 780f, 50f);

            Image box = UIFactory.Image("Grades", panel, db.ui.inset, Color.white, true);
            UIFactory.Top(box.rectTransform, 0f, 698f, 780f, 188f);
            for (int i = 0; i < GradeInfo.Count; i++)
            {
                float x = (i - 2) * 148f;
                discs[i] = UIFactory.Disc("Grade" + i, box.transform, 92f, GradeInfo.ColorOf((Grade)i), Color.clear);
                UIFactory.Center(discs[i].rectTransform, x, 22f, 92f, 92f);
                counts[i] = UIFactory.Label("Count", discs[i].transform, "0", 50, UiColor.Paper);
                UIFactory.Stretch(counts[i].rectTransform);
                names[i] = UIFactory.Label("Name", box.transform, GradeInfo.Name((Grade)i), 32, UiColor.Soft);
                UIFactory.Center(names[i].rectTransform, x, -56f, 146f, 42f);
            }
            note = UIFactory.Label("Note", panel, "", 34, UiColor.Dim).Fit(26);
            UIFactory.Top(note.rectTransform, 0f, 836f, 800f, 48f);

            Button merge = UIFactory.BigButton("Merge", panel, "", 54, out mergeFace, out mergeLabel);
            mergeLabel.Fit(34);
            mergeButton = (RectTransform)merge.transform;
            merge.onClick.AddListener(Merge);
            Button wear = UIFactory.BigButton("Wear", panel, "", 54, out _, out wearLabel, ButtonTone.Blue);
            wearButton = (RectTransform)wear.transform;
            wear.onClick.AddListener(Wear);
        }

        public void Show(ItemStack item)
        {
            kind = item;
            Open();
        }

        public void RefreshItems() => Refresh();

        protected override void Refresh()
        {
            GrowthSettings s = db.config.growth;
            string id = kind.Id;
            bool owned = Inventory.Owned(id);
            Grade best = Inventory.Best(id);
            kind.grade = best;
            title.text = kind.Name;

            if (icon != null) Destroy(icon.gameObject);
            icon = ItemTile.Create(panel, db, kind, 250f, owned);
            UIFactory.Top(icon.rectTransform, 0f, 300f, 250f, 250f);

            string now = kind.Effect(s, best);
            effect.text = !owned ? "아직 없어요" : kind.IsElement && s.ElementDamage(best) <= 0f ? "등급 효과 없음" : now;
            effect.color = owned ? UiColor.Gold : UiColor.Dim;
            next.text = !owned ? (kind.IsElement ? "" : "스테이지에서 이기거나 상자에서 나와요")
                : best < Grade.Unique ? GradeInfo.Name(best + 1) + " 등급이 되면  " + kind.Effect(s, best + 1) : "가장 높은 등급이에요";

            for (int i = 0; i < GradeInfo.Count; i++)
            {
                int n = Inventory.Count(id, (Grade)i);
                counts[i].text = n.ToString();
                discs[i].color = UiColor.Alpha(GradeInfo.ColorOf((Grade)i), n > 0 ? 1f : 0.3f);
                names[i].color = n > 0 ? UiColor.Ink : UiColor.Dim;
            }
            note.text = "같은 등급 " + s.mergeCount + "개를 합치면 다음 등급 1개가 돼요";

            bool can = Inventory.TryMergeable(id, out Grade from);
            mergeLabel.text = can ? GradeInfo.Name(from + 1) + "로 합성" : "합성";
            if (can && from + 1 == Grade.Legend) mergeLabel.text = "전설로 합성";
            if (can && from + 1 == Grade.Hero) mergeLabel.text = "영웅으로 합성";
            mergeFace.sprite = can ? db.ui.button : db.ui.buttonOff;
            mergeLabel.color = can ? UiColor.Paper : UiColor.Rgb(0xe9ecdd, 0.8f);
            mergeLabel.Outlined(0f, can ? UiColor.Rgb(0xb04a1c) : UiColor.Rgb(0x73857d), 3.8f);

            bool wearable = owned && !kind.IsElement;
            wearButton.gameObject.SetActive(wearable);
            if (wearable) wearLabel.text = Inventory.Equipped(db, kind.equipment.slot) == kind.equipment ? "해제" : "장착";
            UIFactory.Bottom(wearButton, -240f, 142f, 300f, 142f);
            UIFactory.Bottom(mergeButton, wearable ? 160f : 0f, 142f, wearable ? 460f : 560f, 142f);
        }

        void Merge()
        {
            string id = kind.Id;
            if (!Inventory.TryMergeable(id, out Grade from)) return;
            Grade before = Inventory.Best(id);
            if (!Inventory.Merge(id, from)) return;
            ItemStack made = kind;
            made.grade = from + 1;
            made.count = 1;
            made.isNew = made.grade > before;
            gm.RefreshItems();
            gm.ShowItems("합성 성공!", new List<ItemStack> { made });
        }

        void Wear()
        {
            if (kind.IsElement) return;
            bool worn = Inventory.Equipped(db, kind.equipment.slot) == kind.equipment;
            SaveData.SetEquipped(kind.equipment.slot, worn ? "" : kind.Id);
            gm.RefreshItems();
        }
    }

    /// <summary>얻은 장비·원소를 보여 주는 화면. 상자를 주면 들썩이다 열리면서 나온다. 아무 곳이나 누르면 닫힌다.</summary>
    public class RewardUI : MonoBehaviour
    {
        const float OpenTime = 0.55f, TileDelay = 0.07f, Dim = 1f, BoxY = -230f, BoxHeight = 440f;
        const int Columns = 4;

        GameDatabase db;
        RectTransform root, content, rays, hint;
        Image dim, box, flash;
        Text title;
        Sprite openSprite;
        readonly List<GameObject> made = new List<GameObject>();
        float time, readyTime, startAt;
        bool opened, bright;

        public bool IsOpen => root != null && root.gameObject.activeSelf;

        public static RewardUI Create(Transform canvas, GameDatabase database)
        {
            Image back = UIFactory.Image("RewardUI", canvas, null, UiColor.Alpha(UiColor.Night, Dim), false, true);
            UIFactory.Stretch(back.rectTransform);
            Mist.Add(back, 0.3f);
            var ui = back.gameObject.AddComponent<RewardUI>();
            ui.db = database;
            ui.dim = back;
            ui.root = back.rectTransform;
            var button = back.gameObject.AddComponent<Button>();
            button.transition = Selectable.Transition.None;
            button.onClick.AddListener(() => ui.TryClose());
            ui.content = UIFactory.Rect("Content", ui.root);
            UIFactory.Stretch(ui.content);
            ui.rays = UIFactory.Image("Rays", ui.content, database.ui.rays, Color.white).rectTransform;
            ui.flash = UIFactory.Image("Flash", ui.content, database.softCircle, Color.clear);
            ui.title = UIFactory.Label("Title", ui.content, "", 112, UiColor.MenuOn).Bold();
            UIFactory.Center(ui.title.rectTransform, 0f, 700f, 1040f, 150f);
            ui.box = UIFactory.Image("Box", ui.content, null, Color.white);
            ui.box.preserveAspect = true;
            ui.hint = UIFactory.Label("Hint", ui.content, "눌러서 계속하기", 50, UiColor.Paper).rectTransform;
            ui.root.gameObject.SetActive(false);
            return ui;
        }

        public void Show(string titleText, List<ItemStack> items, Sprite closedBox, Sprite openBox)
        {
            for (int i = 0; i < made.Count; i++) Destroy(made[i].transform.parent.gameObject);
            made.Clear();
            title.text = titleText;
            openSprite = openBox;
            box.enabled = closedBox != null;
            box.sprite = closedBox;
            startAt = closedBox != null ? OpenTime : 0.12f;
            opened = false;
            time = 0f;

            bright = false;
            Grade top = Grade.Normal;
            for (int i = 0; i < items.Count; i++) if (items[i].grade > top) top = items[i].grade;
            bright = top > Grade.Normal;
            Color glow = GradeInfo.ColorOf(top);
            rays.GetComponent<Image>().color = UiColor.Alpha(Color.Lerp(glow, UiColor.Paper, 0.35f), bright ? 0.6f : 0.25f);

            float center = 330f;
            if (items.Count == 1) BuildSingle(items[0], center);
            else BuildGrid(items);
            UIFactory.Center(rays, 0f, items.Count == 1 ? center : 0f, 1500f, 1500f);
            UIFactory.Center(flash.rectTransform, 0f, items.Count == 1 ? center - 120f : 0f, 1000f, 1000f);
            UIFactory.Center(box.rectTransform, 0f, BoxY, 480f, BoxHeight);
            UIFactory.Center(hint, 0f, box.enabled ? -560f : items.Count == 1 ? -200f : -760f, 800f, 60f);
            hint.gameObject.SetActive(false);
            for (int i = 0; i < made.Count; i++) made[i].SetActive(false);
            readyTime = startAt + made.Count * TileDelay + 0.35f;

            root.gameObject.SetActive(true);
            root.SetAsLastSibling();
            PopIn.Play(title, 0f, 0.3f, 0.5f);
            Sound.Play(Sfx.LevelUp);
            Animate();
        }

        void BuildSingle(ItemStack item, float y)
        {
            RectTransform holder = Slot(0f, y, 900f, 560f, 1f);
            Image icon = ItemTile.Create(holder, db, item, 310f);
            UIFactory.Center(icon.rectTransform, 0f, 80f, 310f, 310f);
            Text name = UIFactory.Label("Name", holder, item.Name, 66, UiColor.Paper);
            UIFactory.Center(name.rectTransform, 0f, -146f, 900f, 80f);
            GrowthSettings s = db.config.growth;
            bool plain = item.IsElement && s.ElementDamage(item.grade) <= 0f;
            Text effect = UIFactory.Label("Effect", holder, plain ? "3개를 모으면 등급이 올라요".Replace("3", s.mergeCount.ToString()) : item.Effect(s, item.grade), 44, UiColor.MenuOn);
            UIFactory.Center(effect.rectTransform, 0f, -212f, 900f, 56f);
        }

        /// <summary>크기를 맞추는 틀 안에 물건 자리를 만든다 (튀어나오는 연출은 안쪽 자리만 움직인다)</summary>
        RectTransform Slot(float x, float y, float w, float h, float scale)
        {
            RectTransform frame = UIFactory.Rect("Frame", content);
            UIFactory.Center(frame, x, y, w, h);
            frame.localScale = new Vector3(scale, scale, 1f);
            RectTransform holder = UIFactory.Rect("Item", frame);
            UIFactory.Center(holder, 0f, 0f, w, h);
            made.Add(holder.gameObject);
            return holder;
        }

        void BuildGrid(List<ItemStack> items)
        {
            const float w = 246f, h = 300f;
            int rows = (items.Count + Columns - 1) / Columns;
            float scale = Mathf.Min(1f, 4f / rows);
            for (int i = 0; i < items.Count; i++)
            {
                int row = i / Columns, inRow = Mathf.Min(Columns, items.Count - row * Columns);
                RectTransform holder = Slot((i % Columns - (inRow - 1) * 0.5f) * w * scale, ((rows - 1) * 0.5f - row) * h * scale - 40f, w, h, scale);
                Image icon = ItemTile.Create(holder, db, items[i], 180f);
                UIFactory.Center(icon.rectTransform, 0f, 36f, 180f, 180f);
                string label = items[i].Name + (items[i].count > 1 ? " x" + items[i].count : "");
                Text name = UIFactory.Label("Name", holder, label, 34, UiColor.Paper).Fit(22);
                UIFactory.Center(name.rectTransform, 0f, -96f, w - 10f, 46f);
            }
        }

        /// <summary>물건이 다 나온 뒤에만 닫힌다</summary>
        public bool TryClose()
        {
            if (!IsOpen || time < readyTime) return false;
            root.gameObject.SetActive(false);
            Sound.Play(Sfx.Pick);
            return true;
        }

        void Update()
        {
            time += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            if (!opened && time >= startAt)
            {
                opened = true;
                if (box.enabled && openSprite != null)
                {
                    box.sprite = openSprite;
                    // 열린 그림은 뚜껑이 위로 솟는 만큼 몸통이 아래에 있다. 바닥이 제자리에 있게 올려 준다
                    box.rectTransform.anchoredPosition = new Vector2(0f, BoxY + BoxHeight * ChestUI.OpenLift);
                }
                Sound.Play(bright ? Sfx.Rare : Sfx.Pick);
            }
            if (opened)
                for (int i = 0; i < made.Count; i++)
                    if (!made[i].activeSelf && time >= startAt + 0.05f + i * TileDelay)
                    {
                        made[i].SetActive(true);
                        PopIn.Play((RectTransform)made[i].transform, 0f, 0.3f, 0.4f);
                    }
            if (!hint.gameObject.activeSelf && time >= readyTime) hint.gameObject.SetActive(true);
            Animate();
        }

        void Animate()
        {
            dim.color = UiColor.Alpha(UiColor.Night, Dim * Mathf.Clamp01(time / 0.15f));
            rays.localRotation = Quaternion.Euler(0f, 0f, -Time.unscaledTime * 10f);
            float after = Mathf.Clamp01((time - startAt) / 0.3f);
            float shake = opened ? 0f : Mathf.Sin(time * 46f) * 7f * Mathf.Clamp01(time / startAt);
            float scale = opened ? Mathf.Lerp(1.22f, 1f, 1f - (1f - after) * (1f - after)) : 1f + 0.05f * Mathf.Abs(Mathf.Sin(time * 23f));
            box.rectTransform.localRotation = Quaternion.Euler(0f, 0f, shake);
            box.rectTransform.localScale = new Vector3(scale, scale, 1f);
            float ray = opened ? Mathf.Lerp(0.5f, 1f, after) : 0f;
            rays.localScale = new Vector3(ray, ray, 1f);
            flash.color = UiColor.Rgb(0xfff2c4, opened ? 0.8f * (1f - after) : 0f);
        }
    }
}
