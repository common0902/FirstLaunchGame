using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 레벨업 카드 화면. 후보 수(1~4장)에 맞춰 제목과 카드를 한 묶음으로 화면 가운데에 놓는다.
    /// 게임이 일시정지(timeScale 0)된 동안 동작하므로 모든 연출은 unscaled time을 쓴다.
    /// </summary>
    public class LevelUpUI : MonoBehaviour
    {
        const float OpenLockTime = 0.3f;     // 조이스틱을 누르던 손가락이 카드를 잘못 누르지 않게 하는 짧은 잠금
        const float HiddenDelay = 0.45f;     // 3장이 먼저 보인 뒤 히든 카드가 나오기까지의 시간
        const float CardWidth = 980f, CardHeight = 286f, CardGap = 26f, HeaderHeight = 270f;

        GameDatabase db;
        RectTransform root, content, rays, header;
        CanvasGroup group;
        Image dim, subtitleBack;
        Text title, subtitle;
        readonly List<GameObject> cards = new List<GameObject>(4);
        List<LevelUpOption> options;
        Action<LevelUpOption> onPicked;

        float lockTimer, openTime;
        RectTransform hiddenCard;
        float hiddenDelayTimer, hiddenRevealTimer, hiddenRevealTime;

        public bool IsOpen => root != null && root.gameObject.activeSelf;
        /// <summary>입력이 잠겨 있는 동안은 카드를 고를 수 없다</summary>
        public bool InputLocked => lockTimer > 0f || hiddenDelayTimer > 0f || hiddenRevealTimer > 0f;
        public IReadOnlyList<LevelUpOption> Options => options;

        public static LevelUpUI Create(Transform canvas, GameDatabase database)
        {
            Image back = UIFactory.Image("LevelUpUI", canvas, null, UiColor.Alpha(UiColor.Scrim, 0.8f), false, true);
            UIFactory.Stretch(back.rectTransform);
            var ui = back.gameObject.AddComponent<LevelUpUI>();
            ui.db = database;
            ui.dim = back;
            ui.root = back.rectTransform;
            ui.group = back.gameObject.AddComponent<CanvasGroup>();
            ui.content = UIFactory.Rect("Content", ui.root);
            UIFactory.Stretch(ui.content);

            Image light = UIFactory.Image("Rays", ui.content, database.ui.rays, UiColor.Rgb(0xffd25e, 0.34f));
            ui.rays = light.rectTransform;
            ui.header = UIFactory.Rect("Header", ui.content);
            ui.title = UIFactory.Label("Title", ui.header, "레벨 업!", 124, UiColor.Rgb(0xfff3b8)).Outlined(9f, UiColor.GoldOutline, 7f).Gradient(UiColor.Rgb(0xffb52e));
            UIFactory.Center(ui.title.rectTransform, 0f, 42f, 1040f, 160f);
            ui.subtitle = UIFactory.Pill("Subtitle", ui.header, "", 36, new Color(1f, 1f, 1f, 0.95f), UiColor.Ink, out ui.subtitleBack);

            ui.root.gameObject.SetActive(false);
            return ui;
        }

        public void Show(string titleText, string subtitleText, List<LevelUpOption> list, Action<LevelUpOption> picked)
        {
            options = list;
            onPicked = picked;
            title.text = titleText;
            subtitle.text = subtitleText;
            UIFactory.FitPill(subtitle, subtitleBack);
            Vector2 pill = subtitleBack.rectTransform.sizeDelta;
            UIFactory.Center(subtitleBack.rectTransform, 0f, -72f, pill.x, pill.y);

            for (int i = 0; i < cards.Count; i++) Destroy(cards[i]);
            cards.Clear();
            hiddenCard = null;
            hiddenDelayTimer = 0f;
            hiddenRevealTimer = 0f;

            // 제목 + 카드 묶음을 세로 가운데에. 히든 카드 자리도 미리 비워 두어 등장할 때 다른 카드가 밀리지 않는다.
            float block = HeaderHeight + list.Count * (CardHeight + CardGap) - CardGap;
            float top = block * 0.5f + 10f;
            UIFactory.Center(header, 0f, top - HeaderHeight * 0.5f + 10f, 1080f, HeaderHeight);
            UIFactory.Center(rays, 0f, top - HeaderHeight * 0.5f + 40f, 1240f, 1240f);
            PopIn.Play(title, 0f, 0.34f, 0.4f);
            PopIn.Play(subtitleBack, 0.08f, 0.26f, 0.6f);

            root.gameObject.SetActive(true);
            root.SetAsLastSibling();
            Sound.Play(Sfx.LevelUp);
            for (int i = 0; i < list.Count; i++)
            {
                RectTransform card = BuildCard(list[i]);
                UIFactory.Center(card, 0f, top - HeaderHeight - i * (CardHeight + CardGap) - CardHeight * 0.5f, CardWidth, CardHeight);
                cards.Add(card.gameObject);
                if (list[i].isHidden)
                {
                    // 히든 카드는 숨겨 두었다가 연출과 함께 등장시킨다
                    hiddenCard = card;
                    card.gameObject.SetActive(false);
                    hiddenDelayTimer = HiddenDelay;
                    hiddenRevealTime = Mathf.Max(0.05f, db.config.hiddenCardRevealTime);
                }
                else PopIn.Play(card, 0.04f + i * 0.05f, 0.24f, 0.86f, 46f);
            }

            lockTimer = OpenLockTime;
            openTime = 0f;
            Animate();
            ApplyLock();
        }

        public void Hide()
        {
            root.gameObject.SetActive(false);
        }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            if (lockTimer > 0f) lockTimer -= dt;
            openTime += dt;
            Animate();

            if (hiddenCard != null)
            {
                if (hiddenDelayTimer > 0f)
                {
                    hiddenDelayTimer -= dt;
                    if (hiddenDelayTimer <= 0f)
                    {
                        hiddenCard.gameObject.SetActive(true);
                        hiddenCard.localScale = new Vector3(0f, 0f, 1f);
                        hiddenRevealTimer = hiddenRevealTime;
                        Sound.Play(Sfx.Rare);
                    }
                }
                else if (hiddenRevealTimer > 0f)
                {
                    // 슈르륵: 옆에서 밀려 들어오며 커졌다가 제자리로
                    hiddenRevealTimer -= dt;
                    float t = 1f - Mathf.Clamp01(hiddenRevealTimer / hiddenRevealTime);
                    float back = PopIn.EaseOutBack(t);
                    hiddenCard.localScale = new Vector3(Mathf.Lerp(0.2f, 1f, t) * back, back, 1f);
                    hiddenCard.localRotation = Quaternion.Euler(0f, 0f, (1f - t) * -8f);
                    if (hiddenRevealTimer <= 0f)
                    {
                        hiddenCard.localScale = Vector3.one;
                        hiddenCard.localRotation = Quaternion.identity;
                    }
                }
            }
            ApplyLock();
        }

        void Animate()
        {
            dim.color = UiColor.Alpha(UiColor.Scrim, 0.8f * Mathf.Clamp01(openTime / 0.15f));
            rays.localRotation = Quaternion.Euler(0f, 0f, -Time.unscaledTime * 7f);
        }

        void ApplyLock()
        {
            bool locked = InputLocked;
            group.interactable = !locked;
        }

        void Pick(LevelUpOption option)
        {
            if (InputLocked || !IsOpen) return;
            Hide();
            onPicked?.Invoke(option);
        }

        /// <summary>자동 플레이 테스트용: 입력 잠금 규칙은 그대로 따른다</summary>
        public bool DebugPick(int index)
        {
            if (!IsOpen || InputLocked || options == null || index < 0 || index >= options.Count) return false;
            Pick(options[index]);
            return true;
        }

        /// <summary>밝은 카드 위에서 또렷하게 보이는 진한 강조색</summary>
        static Color Accent(LevelUpOption option)
        {
            switch (option.type)
            {
                case LevelUpOptionType.Evolution: return UiColor.Rgb(0xd97a00);
                case LevelUpOptionType.Heal: return UiColor.Rgb(0x35a866);
                case LevelUpOptionType.Passive: return UiColor.Rgb(0x7468cf);
            }
            switch (option.skill.element)
            {
                case Element.Water: return UiColor.Rgb(0x2b8fd9);
                case Element.Grass: return UiColor.Rgb(0x4a9f35);
                default: return UiColor.Rgb(0xee6424);
            }
        }

        /// <summary>카드 한 장. 바깥 틀은 등장 연출이, 안쪽 몸통은 누르는 연출이 움직인다.</summary>
        RectTransform BuildCard(LevelUpOption option)
        {
            UiArt art = db.ui;
            Color accent = Accent(option);
            RectTransform card = UIFactory.Rect("Card", content);
            RectTransform body = UIFactory.Panel("Body", card, option.isHidden ? art.cardGold : art.card, 0.6f, true);
            UIFactory.Stretch(body);

            // 아이콘과 레벨 점
            Image icon = UIFactory.Image("Icon", body, option.icon, Color.white);
            icon.preserveAspect = true;
            int max = option.type == LevelUpOptionType.Skill ? option.skill.MaxLevel : option.type == LevelUpOptionType.Passive ? option.passive.maxLevel : 0;
            UIFactory.Corner(icon.rectTransform, 126f, max > 0 ? 121f : 138f, 186f, 186f);
            for (int i = 0; i < max; i++)
            {
                Image dot = UIFactory.Image("Dot", body, art.disc,
                    i < option.nextLevel - 1 ? accent : i == option.nextLevel - 1 ? UiColor.GoldDeep : UiColor.Rgb(0xdccfae));
                UIFactory.Corner(dot.rectTransform, 126f + (i - (max - 1) * 0.5f) * 25f, 242f, 18f, 18f);
            }

            // 글자
            const float left = 246f;
            Vector2 corner = new Vector2(0f, 1f), pivot = new Vector2(0f, 0.5f);
            if (!string.IsNullOrEmpty(option.tag))
            {
                UIFactory.Pill("Tag", body, option.tag, 29, accent, Color.white, out Image tagBack);
                UIFactory.Place(tagBack.rectTransform, corner, pivot, new Vector2(left, -56f), tagBack.rectTransform.sizeDelta);
            }
            Text name = UIFactory.Label("Name", body, option.title, 56, UiColor.Ink, TextAnchor.MiddleLeft);
            UIFactory.Place(name.rectTransform, corner, pivot, new Vector2(left, -118f), new Vector2(690f, 70f));
            Text desc = UIFactory.Label("Description", body, UIFactory.Clean(option.description), 32, UiColor.InkDim, TextAnchor.UpperLeft).Fit(24);
            desc.lineSpacing = 1.05f;
            UIFactory.Place(desc.rectTransform, corner, new Vector2(0f, 1f), new Vector2(left, -156f), new Vector2(694f, 112f));

            if (option.isNew || option.isHidden)
            {
                UIFactory.Pill("Badge", body, option.levelText, 31, option.isHidden ? UiColor.Rgb(0x8a4be0) : UiColor.Badge, Color.white, out Image badge);
                UIFactory.Place(badge.rectTransform, Vector2.one, new Vector2(1f, 0.5f), new Vector2(-34f, -56f), badge.rectTransform.sizeDelta);
            }
            else if (!string.IsNullOrEmpty(option.levelText))
            {
                Text level = UIFactory.Label("Level", body, option.levelText, 44, accent, TextAnchor.MiddleRight);
                UIFactory.Place(level.rectTransform, Vector2.one, new Vector2(1f, 0.5f), new Vector2(-40f, -56f), new Vector2(260f, 60f));
            }

            LevelUpOption captured = option;
            UIFactory.MakeButton(body.gameObject, body.Find("Face").GetComponent<Image>()).onClick.AddListener(() => Pick(captured));
            body.GetComponent<ButtonPress>().ClickSound = Sfx.Pick;
            return card;
        }
    }
}
