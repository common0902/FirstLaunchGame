using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 전투 중 표시: 레벨·경험치, 시간, 체력, 처치 수, 보스 체력. 모두 화면 위쪽에 모은다.
    /// 나뭇가지에 경험치가 차오르고, 가지에 매단 팻말에 시간, 잎 고리에 레벨을 적는다.
    /// 보유 스킬은 싸우는 동안 보이지 않고 레벨업·일시정지 화면에서 보여 준다.
    /// </summary>
    public class HudUI : MonoBehaviour
    {
        static readonly Color TimeColor = UiColor.Rgb(0xfff6dc), BossColor = UiColor.Rgb(0xf58d68);

        GameManager gm;
        GameDatabase db;
        RectTransform root, levelBadge;
        Gauge xpBar, hpBar, bossGauge;
        Image hitFlash, topFade;
        Text levelText, timerText, killText, hpText, bossName, banner;
        RectTransform bossBar, bannerRoot;
        Image bossFace;
        CanvasGroup bannerGroup;
        Enemy boss;

        int shownSecond = -1, shownKills = -1, shownLevel = -1, shownHp = -1;
        float bannerTimer, bannerTime, flashTimer, levelPulse, killPulse;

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

            // 시간: 가지에 매단 팻말. 가지가 줄을 덮도록 먼저 그린다
            Image sign = UIFactory.Image("Sign", root, ui.hudSign, Color.white);
            UIFactory.Top(sign.rectTransform, 0f, 137f, 290f, 145f);
            timerText = UIFactory.Label("Timer", sign.transform, "0:00", 74, TimeColor).Bold();
            UIFactory.Center(timerText.rectTransform, 0f, -14f, 270f, 96f);

            // 경험치: 이끼 낀 나뭇가지의 홈을 따라 차오른다
            Image branch = UIFactory.Image("Branch", root, ui.hudBranch, Color.white);
            UIFactory.Top(branch.rectTransform, 8f, 66f, 1040f, 120f);
            xpBar = Gauge.Create("XpBar", root, UiColor.Rgb(0x74d3bd), UiColor.Rgb(0x3f5a5c), false, true, 0f, UiColor.Rgb(0xc4f3e6));
            UIFactory.Top((RectTransform)xpBar.transform, 50f, 66f, 884f, 32f);

            // 레벨: 가지 왼쪽 끝의 잎 고리
            Image badge = UIFactory.Image("Level", root, ui.hudLevel, Color.white);
            levelBadge = badge.rectTransform;
            UIFactory.Top(levelBadge, -458f, 88f, 176f, 176f);
            Text caption = UIFactory.Label("Caption", levelBadge, "Lv", 28, UiColor.Rgb(0xa9c077));
            UIFactory.Center(caption.rectTransform, 0f, 29f, 100f, 34f);
            levelText = UIFactory.Label("Number", levelBadge, "1", 62, TimeColor).Bold();
            levelText.horizontalOverflow = HorizontalWrapMode.Overflow;
            UIFactory.Center(levelText.rectTransform, 0f, -10f, 110f, 70f);

            // 왼쪽: 체력
            hpBar = Gauge.Create("HpBar", root, UiColor.Red, UiColor.Ink, true);
            UIFactory.Top((RectTransform)hpBar.transform, -250f, 136f, 196f, 42f);
            hpText = UIFactory.Label("HpText", hpBar.transform, "100", 32, UiColor.Paper).Outlined(2.5f, UiColor.Ink);
            UIFactory.Stretch(hpText.rectTransform, 26f, 0f, 0f, 0f);
            Image heart = UIFactory.Image("Heart", hpBar.transform, ui.heart, Color.white);
            heart.preserveAspect = true;
            UIFactory.Place(heart.rectTransform, new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(4f, 0f), new Vector2(68f, 68f));

            // 오른쪽: 처치 수
            Image killBack = UIFactory.Image("Kills", root, ui.pill, UiColor.Ink, true);
            UIFactory.Top(killBack.rectTransform, 278f, 136f, 172f, 46f);
            Image skull = UIFactory.Image("Skull", killBack.transform, ui.skull, UiColor.Paper);
            UIFactory.Place(skull.rectTransform, new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(34f, 0f), new Vector2(38f, 38f));
            killText = UIFactory.Label("Count", killBack.transform, "0", 36, UiColor.Paper);
            UIFactory.Stretch(killText.rectTransform, 50f, 0f, 10f, 0f);

            // 일시정지 버튼 (누르기 쉽게 보이는 크기보다 넓은 영역을 받는다)
            Image pauseHit = UIFactory.Image("Pause", root, null, new Color(0f, 0f, 0f, 0f), false, true);
            UIFactory.Top(pauseHit.rectTransform, 460f, 142f, 150f, 132f);
            Image pauseFace = UIFactory.Disc("Face", pauseHit.transform, 86f, UiColor.Night, Color.clear, ui.pause, 50f);
            UIFactory.Center(pauseFace.rectTransform, 0f, 0f, 86f, 86f);
            UIFactory.MakeButton(pauseHit.gameObject, pauseFace).onClick.AddListener(() => gm.PauseRun());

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
                Image portrait = bossFace = UIFactory.Image("Portrait", face.transform, db.boss.sprite, Color.white);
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

        /// <summary>화면 위쪽의 옅은 안개를 스테이지의 시간대에 맞춘다</summary>
        public void SetFog(StageData stage) => topFade.color = UiColor.Alpha(Color.Lerp(UiColor.Fog, stage.gradeLight, stage.grade), 0.72f);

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
            if (bossFace != null) bossFace.sprite = bossEnemy.Data.FaceOf(bossEnemy.Innate);
            bossBar.gameObject.SetActive(true);
            bossGauge.Set(1f);
            PopIn.Play(bossBar, 0.1f, 0.35f, 0.7f, -60f);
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
            Pulse(ref levelPulse, levelBadge, 0.32f, dt);
            Pulse(ref killPulse, killText.rectTransform, 0.14f, dt);

            if (gm.BossPhase)
            {
                if (shownSecond != -2)
                {
                    shownSecond = -2;
                    timerText.text = "BOSS";
                    timerText.color = BossColor;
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
