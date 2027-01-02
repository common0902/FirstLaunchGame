using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 레벨업 카드 화면. 후보 수(1~5장)에 맞춰 제목과 카드, 지금 가진 스킬 줄을 한 묶음으로 화면 가운데에 놓는다.
    /// 게임이 일시정지(timeScale 0)된 동안 동작하므로 모든 연출은 unscaled time을 쓴다.
    /// </summary>
    public class LevelUpUI : MonoBehaviour
    {
        const float OpenLockTime = 0.3f;     // 조이스틱을 누르던 손가락이 카드를 잘못 누르지 않게 하는 짧은 잠금
        const float HiddenDelay = 0.45f;     // 3장이 먼저 보인 뒤 히든 카드가 나오기까지의 시간
        const float CardWidth = 980f, CardHeight = 272f, CardGap = 24f, HeaderHeight = 262f;
        const float OwnedHeight = 132f, OwnedGap = 30f;      // 카드 아래의 보유 스킬 줄
        const float RerollHeight = 112f, RerollGap = 34f;    // 맨 아래의 다시 뽑기 버튼 (남은 횟수가 있을 때만)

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
            Image back = UIFactory.Image("LevelUpUI", canvas, null, UiColor.Alpha(UiColor.Scrim, 0.9f), false, true);
            UIFactory.Stretch(back.rectTransform);
            Mist.Add(back, 1f);
            var ui = back.gameObject.AddComponent<LevelUpUI>();
            ui.db = database;
            ui.dim = back;
            ui.root = back.rectTransform;
            ui.group = back.gameObject.AddComponent<CanvasGroup>();
            ui.content = UIFactory.Rect("Content", ui.root);
            UIFactory.Stretch(ui.content);

            Image light = UIFactory.Image("Rays", ui.content, database.ui.rays, UiColor.Rgb(0xfff6d8, 0.4f));
            ui.rays = light.rectTransform;
            ui.header = UIFactory.Rect("Header", ui.content);
            ui.title = UIFactory.Label("Title", ui.header, "레벨 업!", 124, UiColor.Ink).Bold();
            UIFactory.Center(ui.title.rectTransform, 0f, 42f, 1040f, 160f);
            ui.subtitle = UIFactory.Pill("Subtitle", ui.header, "", 36, UiColor.Ink, UiColor.MenuOn, out ui.subtitleBack);

            ui.root.gameObject.SetActive(false);
            return ui;
        }

        /// <param name="rerolls">남은 다시 뽑기 횟수. 0이면 버튼이 없다</param>
        public void Show(string titleText, string subtitleText, List<LevelUpOption> list, Action<LevelUpOption> picked, int rerolls = 0, Action reroll = null)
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
            SkillManager skills = GameManager.I.Player.Skills;
            bool owned = skills.Actives.Count + skills.Passives.Count > 0;
            if (owned) block += OwnedGap + OwnedHeight;
            float bottom = block;
            if (rerolls > 0) block += RerollGap + RerollHeight;
            float top = block * 0.5f + 10f;
            // 카드가 다섯 장이면 짧은 화면에서 넘치므로 묶음째 조금 줄인다
            float fit = Mathf.Min(1f, (((RectTransform)root.parent).rect.height - 40f) / block);
            content.localScale = new Vector3(fit, fit, 1f);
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

            if (owned)
            {
                RectTransform row = BuildOwned(skills);
                UIFactory.Center(row, 0f, top - bottom + OwnedHeight * 0.5f, CardWidth, OwnedHeight);
                cards.Add(row.gameObject);
                PopIn.Play(row, 0.1f, 0.24f, 0.9f, -40f);
            }

            if (rerolls > 0)
            {
                Button again = UIFactory.BigButton("Reroll", content, "다시 뽑기  " + rerolls, 46, out _, out _, ButtonTone.Blue);
                var rt = (RectTransform)again.transform;
                UIFactory.Center(rt, 0f, top - block + RerollHeight * 0.5f, 400f, RerollHeight);
                again.onClick.AddListener(() => { if (!InputLocked) reroll?.Invoke(); });
                cards.Add(again.gameObject);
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
            dim.color = UiColor.Alpha(UiColor.Scrim, 0.9f * Mathf.Clamp01(openTime / 0.15f));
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
                case LevelUpOptionType.Evolution: return UiColor.Rgb(0xc4741a);
                case LevelUpOptionType.Heal: return UiColor.Rgb(0x4f8a45);
                case LevelUpOptionType.Passive: return UiColor.Rgb(0x56736f);
            }
            switch (option.skill.element)
            {
                case Element.Water: return UiColor.Rgb(0x2a7d9e);
                case Element.Grass: return UiColor.Rgb(0x4f8a45);
                default: return UiColor.Rgb(0xd9612a);
            }
        }

        /// <summary>지금 가진 스킬 줄: 왼쪽은 공격 스킬, 오른쪽은 패시브. 빈 칸은 몇 개를 더 가질 수 있는지 보여 준다</summary>
        RectTransform BuildOwned(SkillManager skills)
        {
            const float activeSize = 94f, activeStep = 101f, passiveSize = 72f, passiveStep = 80f, side = 28f, middle = 34f;
            GameConfig cfg = db.config;
            Image back = UIFactory.Image("Owned", content, db.ui.pill, UiColor.Alpha(UiColor.Night, 0.93f), true);
            RectTransform row = back.rectTransform;
            float width = side * 2f + middle + cfg.maxActiveSlots * activeStep + cfg.maxPassiveSlots * passiveStep;
            float fit = Mathf.Min(1f, CardWidth / width), x = -width * 0.5f + side;
            for (int i = 0; i < cfg.maxActiveSlots; i++, x += activeStep)
            {
                SkillBase s = i < skills.Actives.Count ? skills.Actives[i] : null;
                if (s == null) AddOwned(row, null, 0, false, x + activeStep * 0.5f, activeSize, fit);
                else AddOwned(row, s.Evolved && s.Data.evolutionIcon != null ? s.Data.evolutionIcon : s.Data.icon, s.Level, s.IsFinal, x + activeStep * 0.5f, activeSize, fit);
            }
            Image line = UIFactory.Image("Line", row, null, UiColor.Alpha(UiColor.Paper, 0.22f));
            UIFactory.Center(line.rectTransform, (x + middle * 0.5f) * fit, 0f, 3f, 84f);
            x += middle;
            for (int i = 0; i < cfg.maxPassiveSlots; i++, x += passiveStep)
            {
                PassiveSlot p = i < skills.Passives.Count ? skills.Passives[i] : null;
                if (p == null) AddOwned(row, null, 0, false, x + passiveStep * 0.5f, passiveSize, fit);
                else AddOwned(row, p.data.icon, p.level, p.level >= p.data.maxLevel, x + passiveStep * 0.5f, passiveSize, fit);
            }
            return row;
        }

        void AddOwned(RectTransform row, Sprite sprite, int level, bool max, float x, float size, float fit)
        {
            if (sprite == null)
            {
                Image slot = UIFactory.Image("Slot", row, db.roundedRect, UiColor.Alpha(UiColor.Paper, 0.1f), true);
                UIFactory.Center(slot.rectTransform, x * fit, 0f, size * 0.8f * fit, size * 0.8f * fit);
                return;
            }
            Image icon = UIFactory.Image("Icon", row, sprite, Color.white);
            icon.preserveAspect = true;
            UIFactory.Center(icon.rectTransform, x * fit, 4f, size * fit, size * fit);
            Text text = UIFactory.Pill("Level", icon.transform, max ? "MAX" : level.ToString(), size > 80f ? 24 : 21, max ? UiColor.GoldDeep : UiColor.Paper, max ? UiColor.OnGold : UiColor.Ink, out Image back);
            Vector2 pill = back.rectTransform.sizeDelta;
            UIFactory.Bottom(back.rectTransform, 0f, 0f, max ? pill.x * 0.86f : Mathf.Max(pill.y, pill.x * 0.8f), pill.y * 0.9f);
        }

        /// <summary>카드 한 장. 바깥 틀은 등장 연출이, 안쪽 몸통은 누르는 연출이 움직인다.</summary>
        RectTransform BuildCard(LevelUpOption option)
        {
            UiArt art = db.ui;
            Color accent = Accent(option);
            RectTransform card = UIFactory.Rect("Card", content);
            RectTransform body = UIFactory.Panel("Body", card, option.isHidden ? art.cardGold : art.card, 0.42f, true);
            UIFactory.Stretch(body);

            // 스킬 그림: 전투에서 보이는 모습 그대로
            Image icon = UIFactory.Image("Icon", body, option.icon, Color.white);
            icon.preserveAspect = true;
            UIFactory.Corner(icon.rectTransform, 134f, CardHeight * 0.5f - 6f, 228f, 228f);

            // 글자
            const float left = 270f;
            Vector2 corner = new Vector2(0f, 1f), pivot = new Vector2(0f, 0.5f);
            Text name = UIFactory.Label("Name", body, option.title, 56, UiColor.Ink, TextAnchor.MiddleLeft);
            UIFactory.Place(name.rectTransform, corner, pivot, new Vector2(left, -56f), new Vector2(500f, 70f));
            // 종류와 단계 점을 한 줄에
            float x = left;
            if (!string.IsNullOrEmpty(option.tag))
            {
                UIFactory.Pill("Tag", body, option.tag, 27, accent, UiColor.Paper, out Image tagBack);
                UIFactory.Place(tagBack.rectTransform, corner, pivot, new Vector2(left, -110f), tagBack.rectTransform.sizeDelta);
                x += tagBack.rectTransform.sizeDelta.x + 26f;
            }
            int max = option.type == LevelUpOptionType.Skill ? option.skill.MaxLevel : option.type == LevelUpOptionType.Passive ? option.passive.maxLevel : 0;
            for (int i = 0; i < max; i++)
            {
                Image dot = UIFactory.Image("Dot", body, art.disc,
                    i < option.nextLevel - 1 ? accent : i == option.nextLevel - 1 ? UiColor.GoldDeep : UiColor.Rgb(0xd3d6bd));
                UIFactory.Corner(dot.rectTransform, x + 9f + i * 26f, 110f, 18f, 18f);
            }
            Text desc = UIFactory.Label("Description", body, UIFactory.Clean(option.description), 35, UiColor.InkDim, TextAnchor.UpperLeft).Fit(24);
            desc.lineSpacing = 1.05f;
            UIFactory.Place(desc.rectTransform, corner, new Vector2(0f, 1f), new Vector2(left, -144f), new Vector2(676f, 108f));

            if (option.isNew || option.isHidden)
            {
                UIFactory.Pill("Badge", body, option.levelText, 31, option.isHidden ? UiColor.Rgb(0x6a4a9c) : UiColor.Badge, UiColor.Paper, out Image badge);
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
