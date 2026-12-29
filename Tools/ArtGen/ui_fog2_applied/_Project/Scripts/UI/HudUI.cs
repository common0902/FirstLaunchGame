using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 전투 중 표시: 레벨·경험치, 체력, 타이머, 처치 수, 보유 스킬, 보스 체력.
    /// 위쪽은 경험치 줄·시간·체력·처치 수만 남겨 비워 두고, 보유 스킬은 아래쪽 가운데에 모은다.
    /// </summary>
    public class HudUI : MonoBehaviour
    {
        const float ActiveSize = 104f, ActiveStep = 116f, ActiveY = 172f;      // 공격 스킬 줄 (화면 아래에서부터의 높이)
        const float PassiveSize = 62f, PassiveStep = 78f, PassiveY = 74f;     // 패시브 줄

        GameManager gm;
        GameDatabase db;
        RectTransform root, skillRow;
        Gauge xpBar, hpBar, bossGauge;
        Image hitFlash, topFade;
        Text levelText, timerText, killText, hpText, bossName, banner;
        RectTransform bossBar, bannerRoot;
        CanvasGroup bannerGroup;
        Enemy boss;

        int shownSecond = -1, shownKills = -1, shownLevel = -1, shownHp = -1;
        float bannerTimer, bannerTime, flashTimer, levelPulse, killPulse;
        readonly List<GameObject> skillIcons = new List<GameObject>(10);

        public static HudUI Create(Transform canvas, GameManager manager)
        {
            RectTransform safe = UIFactory.SafeArea(canvas);
            safe.name = "HUD";
            var hud = safe.gameObject.AddComponent<HudUI>();
            hud.gm = manager;
            hud.db = manager.Database;
            hud.root = safe;
            hud.Build(canvas);
            return hud;
        }

        void Build(Transform canvas)
        {
            UiArt ui = db.ui;

            // 글자가 잘 보이도록 위쪽에만 옅은 안개를 깐다. 가장자리 안개는 적의 까만 몸을 뿌옇게 만들어 쓰지 않는다
            topFade = UIFactory.Image("TopFade", canvas, ui.fade, UiColor.Alpha(UiColor.Fog, 0.72f));
            UIFactory.Top(topFade.rectTransform, 0f, 150f, 4000f, 300f);
            topFade.rectTransform.localScale = new Vector3(1f, -1f, 1f);
            topFade.transform.SetSiblingIndex(0);

            // 피격 시 화면 가장자리가 붉게 번쩍인다
            hitFlash = UIFactory.Image("HitFlash", canvas, ui.vignette, new Color(1f, 0f, 0f, 0f));
            UIFactory.Stretch(hitFlash.rectTransform);
            hitFlash.transform.SetSiblingIndex(root.GetSiblingIndex());

            // 경험치: 맨 위의 가는 줄
            xpBar = Gauge.Create("XpBar", root, UiColor.Ink, UiColor.Rgb(0x8fb0a4), false, true, 0f);
            var xpRect = (RectTransform)xpBar.transform;
            xpRect.anchorMin = new Vector2(0f, 1f);
            xpRect.anchorMax = new Vector2(1f, 1f);
            xpRect.offsetMin = new Vector2(36f, -40f);
            xpRect.offsetMax = new Vector2(-36f, -24f);

            // 가운데: 시간과 그 아래 레벨
            timerText = UIFactory.Label("Timer", root, "0:00", 98, UiColor.Ink).Outlined(6f, UiColor.Paper);
            UIFactory.Top(timerText.rectTransform, 0f, 110f, 320f, 104f);
            levelText = UIFactory.Label("Level", root, "Lv. 1", 42, UiColor.Ink).Outlined(4.5f, UiColor.Paper);
            UIFactory.Top(levelText.rectTransform, 0f, 182f, 260f, 52f);

            // 왼쪽: 체력
            hpBar = Gauge.Create("HpBar", root, UiColor.Red, UiColor.Ink, true);
            UIFactory.Corner((RectTransform)hpBar.transform, 222f, 106f, 264f, 40f);
            hpText = UIFactory.Label("HpText", hpBar.transform, "100", 32, UiColor.Paper).Outlined(2.5f, UiColor.Ink);
            UIFactory.Stretch(hpText.rectTransform, 22f, 0f, 0f, 0f);
            Image heart = UIFactory.Image("Heart", hpBar.transform, ui.heart, Color.white);
            heart.preserveAspect = true;
            UIFactory.Place(heart.rectTransform, new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(-6f, 0f), new Vector2(76f, 76f));

            // 오른쪽: 처치 수
            killText = UIFactory.Label("Kills", root, "0", 58, UiColor.Ink, TextAnchor.MiddleRight).Outlined(5f, UiColor.Paper);
            killText.horizontalOverflow = HorizontalWrapMode.Overflow;
            UIFactory.Place(killText.rectTransform, new Vector2(1f, 1f), new Vector2(1f, 0.5f), new Vector2(-214f, -106f), new Vector2(140f, 66f));
            Image skull = UIFactory.Image("Skull", root, ui.skull, UiColor.Ink);
            UIFactory.Place(skull.rectTransform, new Vector2(1f, 1f), new Vector2(0.5f, 0.5f), new Vector2(-176f, -106f), new Vector2(56f, 56f));

            // 일시정지 버튼 (누르기 쉽게 보이는 크기보다 넓은 영역을 받는다)
            Image pauseHit = UIFactory.Image("Pause", root, null, new Color(0f, 0f, 0f, 0f), false, true);
            UIFactory.Place(pauseHit.rectTransform, new Vector2(1f, 1f), new Vector2(0.5f, 0.5f), new Vector2(-80f, -108f), new Vector2(140f, 132f));
            Image pauseFace = UIFactory.Disc("Face", pauseHit.transform, 88f, UiColor.Night, Color.clear, ui.pause, 52f);
            UIFactory.Center(pauseFace.rectTransform, 0f, 0f, 88f, 88f);
            UIFactory.MakeButton(pauseHit.gameObject, pauseFace).onClick.AddListener(() => gm.PauseRun());

            // 보유 스킬: 화면 아래 가운데. 빈 칸은 옅은 자국으로 남겨 몇 개를 더 가질 수 있는지 보인다
            skillRow = UIFactory.Rect("Skills", root);
            UIFactory.Bottom(skillRow, 0f, 0f, 0f, 0f);
            GameConfig cfg = gm.ConfigAsset;
            for (int i = 0; i < cfg.maxActiveSlots; i++) Slot(i, cfg.maxActiveSlots, ActiveStep, ActiveY, 88f, 0.2f);
            for (int i = 0; i < cfg.maxPassiveSlots; i++) Slot(i, cfg.maxPassiveSlots, PassiveStep, PassiveY, 22f, 0.26f);

            // 보스 체력
            bossBar = UIFactory.Rect("BossBar", root);
            UIFactory.Top(bossBar, 0f, 282f, 900f, 116f);
            bossGauge = Gauge.Create("Bar", bossBar, UiColor.Red, UiColor.Ink, true);
            UIFactory.Center((RectTransform)bossGauge.transform, 40f, 0f, 820f, 56f);
            bossName = UIFactory.Label("Name", bossGauge.transform, "", 38, UiColor.Paper).Outlined(3f, UiColor.Ink);
            UIFactory.Stretch(bossName.rectTransform);
            Image face = UIFactory.Disc("Face", bossBar, 120f, UiColor.Fog, UiColor.Ink);
            UIFactory.Place(face.rectTransform, new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(58f, 0f), new Vector2(116f, 116f));
            if (db.boss != null)
            {
                Image portrait = UIFactory.Image("Portrait", face.transform, db.boss.sprite, Color.white);
                portrait.preserveAspect = true;
                UIFactory.Center(portrait.rectTransform, 0f, 2f, 104f, 104f);
            }
            bossBar.gameObject.SetActive(false);

            // 알림 문구: 화면을 가로지르는 띠 위에 큰 글자
            bannerRoot = UIFactory.Rect("Banner", root);
            UIFactory.Center(bannerRoot, 0f, 400f, 1080f, 210f);
            bannerGroup = bannerRoot.gameObject.AddComponent<CanvasGroup>();
            bannerGroup.blocksRaycasts = false;
            Image band = UIFactory.Image("Band", bannerRoot, ui.band, UiColor.Alpha(UiColor.Ink, 0.94f));
            UIFactory.Center(band.rectTransform, 0f, 0f, 1300f, 190f);
            banner = UIFactory.Label("Text", bannerRoot, "", 104, UiColor.MenuOn).Bold();
            UIFactory.Stretch(banner.rectTransform);
            bannerRoot.gameObject.SetActive(false);
        }

        public void SetVisible(bool visible)
        {
            root.gameObject.SetActive(visible);
            topFade.gameObject.SetActive(visible);
            if (!visible) hitFlash.color = Color.clear;
        }

        public void OnPlayerHit() => flashTimer = 0.25f;

        public void ShowBanner(string message, float seconds)
        {
            banner.text = message;
            bannerRoot.gameObject.SetActive(true);
            bannerTimer = seconds;
            bannerTime = 0f;
            AnimateBanner();
        }

        public void HideBanner()
        {
            bannerTimer = 0f;
            bannerRoot.gameObject.SetActive(false);
        }

        public void ShowBoss(Enemy bossEnemy)
        {
            boss = bossEnemy;
            bossName.text = bossEnemy.Data.displayName;
            bossBar.gameObject.SetActive(true);
            bossGauge.Set(1f);
            PopIn.Play(bossBar, 0.1f, 0.35f, 0.7f, -60f);
        }

        /// <summary>빈 칸 자국</summary>
        void Slot(int index, int count, float step, float y, float size, float alpha)
        {
            Image slot = UIFactory.Image("Slot", skillRow, db.ui.disc, UiColor.Alpha(UiColor.Night, alpha));
            UIFactory.Center(slot.rectTransform, SlotX(index, count, step), y, size, size);
        }

        static float SlotX(int index, int count, float step) => (index - (count - 1) * 0.5f) * step;

        /// <summary>보유 스킬·패시브 아이콘을 다시 만든다 (스킬을 얻거나 올릴 때만 호출)</summary>
        public void RefreshSkills()
        {
            for (int i = 0; i < skillIcons.Count; i++) Destroy(skillIcons[i]);
            skillIcons.Clear();
            SkillManager skills = gm.Player.Skills;
            GameConfig cfg = gm.ConfigAsset;
            for (int i = 0; i < skills.Actives.Count; i++)
            {
                SkillBase s = skills.Actives[i];
                AddIcon(s.Evolved && s.Data.evolutionIcon != null ? s.Data.evolutionIcon : s.Data.icon, s.Level, s.IsFinal,
                    SlotX(i, cfg.maxActiveSlots, ActiveStep), ActiveY, ActiveSize);
            }
            for (int i = 0; i < skills.Passives.Count; i++)
            {
                PassiveSlot p = skills.Passives[i];
                AddIcon(p.data.icon, p.level, p.level >= p.data.maxLevel, SlotX(i, cfg.maxPassiveSlots, PassiveStep), PassiveY, PassiveSize);
            }
        }

        void AddIcon(Sprite sprite, int level, bool max, float x, float y, float size)
        {
            Image icon = UIFactory.Image("SkillIcon", skillRow, sprite, Color.white);
            UIFactory.Center(icon.rectTransform, x, y, size, size);
            float h = Mathf.Lerp(28f, 38f, Mathf.InverseLerp(PassiveSize, ActiveSize, size));
            Image back = UIFactory.Image("Level", icon.transform, db.ui.pill, max ? UiColor.GoldDeep : UiColor.Paper, true);
            UIFactory.Place(back.rectTransform, new Vector2(1f, 0f), new Vector2(1f, 0.5f), new Vector2(max ? 2f : 4f, h * 0.36f), new Vector2(max ? h * 2f : h * 1.1f, h));
            Text text = UIFactory.Label("Text", back.transform, max ? "MAX" : level.ToString(), Mathf.RoundToInt(h * 0.76f), max ? UiColor.OnGold : UiColor.Ink);
            text.horizontalOverflow = HorizontalWrapMode.Overflow;
            UIFactory.Stretch(text.rectTransform);
            skillIcons.Add(icon.gameObject);
        }

        void LateUpdate()
        {
            if (gm == null || gm.Player == null) return;
            PlayerExperience xp = gm.Player.Experience;
            PlayerHealth hp = gm.Player.Health;
            float dt = Time.unscaledDeltaTime;

            xpBar.Set(xp.Xp / Mathf.Max(1f, xp.XpToNext));
            hpBar.Set(hp.Hp / Mathf.Max(1f, hp.MaxHp));

            // 문자열은 값이 바뀔 때만 다시 만든다 (GC 방지)
            if (xp.Level != shownLevel)
            {
                if (shownLevel >= 0) levelPulse = 1f;
                shownLevel = xp.Level;
                levelText.text = "Lv. " + xp.Level;
            }
            int hpInt = Mathf.CeilToInt(hp.Hp);
            if (hpInt != shownHp) { shownHp = hpInt; hpText.text = hpInt.ToString(); }
            if (gm.Kills != shownKills)
            {
                if (shownKills >= 0) killPulse = 1f;
                shownKills = gm.Kills;
                killText.text = gm.Kills.ToString();
            }
            Pulse(ref levelPulse, levelText.rectTransform, 0.4f, dt);
            Pulse(ref killPulse, killText.rectTransform, 0.14f, dt);

            if (gm.BossPhase)
            {
                if (shownSecond != -2)
                {
                    shownSecond = -2;
                    timerText.text = "BOSS";
                    timerText.color = UiColor.Red;
                }
            }
            else
            {
                int second = Mathf.FloorToInt(gm.Elapsed);
                if (second != shownSecond)
                {
                    shownSecond = second;
                    timerText.text = (second / 60) + ":" + (second % 60).ToString("00");
                }
            }

            if (boss != null && bossBar.gameObject.activeSelf)
                bossGauge.Set(boss.IsDead ? 0f : boss.Hp / Mathf.Max(1f, boss.MaxHp));

            if (bannerTimer > 0f)
            {
                // 게임 시간으로 흐르고, 레벨업 창이 떠 있는 동안에는 숨었다가 창이 닫히면 이어진다
                bannerTimer -= Time.deltaTime;
                bannerTime += Time.deltaTime;
                AnimateBanner();
                if (bannerTimer <= 0f) bannerRoot.gameObject.SetActive(false);
            }
            if (flashTimer > 0f)
            {
                flashTimer -= dt;
                hitFlash.color = new Color(0.82f, 0.22f, 0.14f, Mathf.Clamp01(flashTimer * 4f));
            }
        }

        /// <summary>글자가 크게 떴다가 제자리에 꽂히고, 끝날 때 옆으로 흐려진다</summary>
        void AnimateBanner()
        {
            float t = Mathf.Clamp01(bannerTime / 0.28f);
            float s = Mathf.Lerp(1.9f, 1f, 1f - (1f - t) * (1f - t)) + 0.02f * Mathf.Sin(bannerTime * 9f) * t;
            banner.rectTransform.localScale = new Vector3(s, s, 1f);
            bannerGroup.alpha = gm.State == GameState.Playing ? Mathf.Min(Mathf.Clamp01(t * 2f), Mathf.Clamp01(bannerTimer / 0.3f)) : 0f;
        }

        static void Pulse(ref float amount, RectTransform target, float strength, float dt)
        {
            if (amount <= 0f) return;
            amount = Mathf.Max(0f, amount - dt * 5f);
            float s = 1f + strength * amount;
            target.localScale = new Vector3(s, s, 1f);
        }
    }
}
