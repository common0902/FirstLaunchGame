using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 전투 중 표시: 레벨·경험치, 체력, 타이머, 처치 수, 보유 스킬, 보스 체력.
    /// 전투를 가리지 않도록 전부 화면 위쪽에 얇게 모아 둔다.
    /// </summary>
    public class HudUI : MonoBehaviour
    {
        const float IconSize = 76f, IconStep = 88f;

        GameManager gm;
        GameDatabase db;
        RectTransform root, skillRow, levelBadge;
        Gauge xpBar, hpBar, bossGauge;
        Image hitFlash, topFade, vignette;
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

            // 화면 가장자리와 위쪽을 살짝 어둡게 (전투 화면 전용)
            vignette = UIFactory.Image("Vignette", canvas, ui.vignette, UiColor.Alpha(UiColor.Scrim, 0.42f));
            UIFactory.Stretch(vignette.rectTransform);
            vignette.transform.SetSiblingIndex(0);
            topFade = UIFactory.Image("TopFade", canvas, ui.fade, UiColor.Alpha(UiColor.Scrim, 0.55f));
            UIFactory.Top(topFade.rectTransform, 0f, 160f, 4000f, 320f);
            topFade.rectTransform.localScale = new Vector3(1f, -1f, 1f);
            topFade.transform.SetSiblingIndex(1);

            // 피격 시 화면 가장자리가 붉게 번쩍인다
            hitFlash = UIFactory.Image("HitFlash", canvas, ui.vignette, new Color(1f, 0f, 0f, 0f));
            UIFactory.Stretch(hitFlash.rectTransform);
            hitFlash.transform.SetSiblingIndex(root.GetSiblingIndex());

            // 경험치 (맨 위, 가로 전체)와 레벨 배지
            xpBar = Gauge.Create("XpBar", root, UiColor.Rgb(0x5be3a6), false, true);
            var xpRect = (RectTransform)xpBar.transform;
            xpRect.anchorMin = new Vector2(0f, 1f);
            xpRect.anchorMax = new Vector2(1f, 1f);
            xpRect.offsetMin = new Vector2(66f, -64f);
            xpRect.offsetMax = new Vector2(-20f, -22f);
            Image badge = UIFactory.Disc("Level", root, 104f, UiColor.Night, UiColor.Rgb(0x5be3a6));
            levelBadge = badge.rectTransform;
            UIFactory.Corner(levelBadge, 72f, 60f, 104f, 104f);
            levelText = UIFactory.Label("Text", levelBadge, "1", 52, Color.white);
            UIFactory.Stretch(levelText.rectTransform);

            // 체력
            hpBar = Gauge.Create("HpBar", root, UiColor.Rgb(0xff5561), true);
            UIFactory.Corner((RectTransform)hpBar.transform, 282f, 101f, 272f, 42f);
            hpText = UIFactory.Label("HpText", hpBar.transform, "100", 32, Color.white).Outlined(3f, UiColor.Rgb(0x4a0f20), 2f);
            UIFactory.Stretch(hpText.rectTransform, 26f, 0f, 0f, 0f);
            Image heart = UIFactory.Image("Heart", hpBar.transform, ui.heart, Color.white);
            heart.preserveAspect = true;
            UIFactory.Place(heart.rectTransform, new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(8f, 0f), new Vector2(68f, 68f));

            // 타이머
            timerText = UIFactory.Label("Timer", root, "00:00", 76, Color.white).Outlined(6f, UiColor.Night, 4f);
            UIFactory.Top(timerText.rectTransform, 0f, 116f, 300f, 90f);

            // 처치 수
            Image skull = UIFactory.Image("Skull", root, ui.skull, Color.white);
            UIFactory.Place(skull.rectTransform, new Vector2(1f, 1f), new Vector2(0.5f, 0.5f), new Vector2(-306f, -102f), new Vector2(58f, 58f));
            killText = UIFactory.Label("Kills", root, "0", 46, Color.white, TextAnchor.MiddleLeft).Outlined(4f, UiColor.Night, 3f);
            killText.horizontalOverflow = HorizontalWrapMode.Overflow;
            UIFactory.Place(killText.rectTransform, new Vector2(1f, 1f), new Vector2(0f, 0.5f), new Vector2(-270f, -102f), new Vector2(110f, 60f));

            // 일시정지 버튼 (누르기 쉽게 보이는 크기보다 넓은 영역을 받는다)
            Image pauseHit = UIFactory.Image("Pause", root, null, new Color(0f, 0f, 0f, 0f), false, true);
            UIFactory.Place(pauseHit.rectTransform, new Vector2(1f, 1f), new Vector2(0.5f, 0.5f), new Vector2(-70f, -128f), new Vector2(136f, 124f));
            Image pauseFace = UIFactory.Disc("Face", pauseHit.transform, 96f, UiColor.Rgb(0x5a47c2), UiColor.Outline, ui.pause, 58f);
            UIFactory.Center(pauseFace.rectTransform, 0f, 0f, 96f, 96f);
            UIFactory.MakeButton(pauseHit.gameObject, pauseFace).onClick.AddListener(() => gm.PauseRun());

            // 보유 스킬 아이콘 줄
            skillRow = UIFactory.Rect("Skills", root);
            UIFactory.Place(skillRow, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(20f, -142f), new Vector2(1040f, 90f));

            // 보스 체력
            bossBar = UIFactory.Rect("BossBar", root);
            UIFactory.Top(bossBar, 0f, 310f, 900f, 116f);
            bossGauge = Gauge.Create("Bar", bossBar, UiColor.Rgb(0xe8364f), true);
            UIFactory.Center((RectTransform)bossGauge.transform, 40f, 0f, 820f, 56f);
            bossName = UIFactory.Label("Name", bossGauge.transform, "", 38, Color.white).Outlined(4f, UiColor.Rgb(0x3a0d22), 2f);
            UIFactory.Stretch(bossName.rectTransform);
            Image face = UIFactory.Disc("Face", bossBar, 116f, UiColor.Rgb(0x3a0d22), UiColor.Rgb(0xff7a86));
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
            Image band = UIFactory.Image("Band", bannerRoot, ui.band, UiColor.Rgb(0x6a0f24, 0.88f));
            UIFactory.Center(band.rectTransform, 0f, 0f, 1300f, 190f);
            banner = UIFactory.Label("Text", bannerRoot, "", 118, UiColor.Rgb(0xfff2e0)).Outlined(9f, UiColor.Rgb(0x3a0615), 7f).Gradient(UiColor.Rgb(0xff9a8a));
            UIFactory.Stretch(banner.rectTransform);
            bannerRoot.gameObject.SetActive(false);
        }

        public void SetVisible(bool visible)
        {
            root.gameObject.SetActive(visible);
            vignette.gameObject.SetActive(visible);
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

        /// <summary>보유 스킬·패시브 아이콘 줄을 다시 만든다 (스킬을 얻거나 올릴 때만 호출)</summary>
        public void RefreshSkills()
        {
            for (int i = 0; i < skillIcons.Count; i++) Destroy(skillIcons[i]);
            skillIcons.Clear();
            SkillManager skills = gm.Player.Skills;
            for (int i = 0; i < skills.Actives.Count; i++)
            {
                SkillBase s = skills.Actives[i];
                AddIcon(s.Evolved && s.Data.evolutionIcon != null ? s.Data.evolutionIcon : s.Data.icon, s.Level, s.IsFinal);
            }
            for (int i = 0; i < skills.Passives.Count; i++)
            {
                PassiveSlot p = skills.Passives[i];
                AddIcon(p.data.icon, p.level, p.level >= p.data.maxLevel);
            }
        }

        void AddIcon(Sprite sprite, int level, bool max)
        {
            Image icon = UIFactory.Image("SkillIcon", skillRow, sprite, Color.white);
            UIFactory.Place(icon.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(skillIcons.Count * IconStep, 0f), new Vector2(IconSize, IconSize));
            Image back = UIFactory.Image("Level", icon.transform, db.ui.pill, max ? UiColor.GoldDeep : UiColor.Night, true);
            UIFactory.Place(back.rectTransform, new Vector2(1f, 0f), new Vector2(1f, 0.5f), new Vector2(max ? -3f : 3f, 4f), new Vector2(max ? 70f : 38f, 34f));
            Text text = UIFactory.Label("Text", back.transform, max ? "MAX" : level.ToString(), 25, max ? UiColor.OnGold : Color.white);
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
                levelText.text = xp.Level.ToString();
            }
            int hpInt = Mathf.CeilToInt(hp.Hp);
            if (hpInt != shownHp) { shownHp = hpInt; hpText.text = hpInt.ToString(); }
            if (gm.Kills != shownKills)
            {
                if (shownKills >= 0) killPulse = 1f;
                shownKills = gm.Kills;
                killText.text = gm.Kills.ToString();
            }
            Pulse(ref levelPulse, levelBadge, 0.28f, dt);
            Pulse(ref killPulse, killText.rectTransform, 0.14f, dt);

            if (gm.BossPhase)
            {
                if (shownSecond != -2)
                {
                    shownSecond = -2;
                    timerText.text = "BOSS";
                    timerText.color = UiColor.Rgb(0xff7a86);
                }
            }
            else
            {
                int second = Mathf.FloorToInt(gm.Elapsed);
                if (second != shownSecond)
                {
                    shownSecond = second;
                    timerText.text = (second / 60).ToString("00") + ":" + (second % 60).ToString("00");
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
                hitFlash.color = new Color(1f, 0.08f, 0.08f, Mathf.Clamp01(flashTimer * 4f));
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
