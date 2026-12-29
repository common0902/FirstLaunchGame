using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>전투 중 표시: 경험치 바, 체력, 타이머, 처치 수, 보유 스킬, 보스 체력</summary>
    public class HudUI : MonoBehaviour
    {
        GameManager gm;
        GameDatabase db;
        RectTransform root, skillRow;
        Image xpFill, hpFill, bossFill, hitFlash;
        Image vignette;
        Text levelText, timerText, killText, hpText, bossName, banner;
        GameObject bossBar;
        Enemy boss;

        int shownSecond = -1, shownKills = -1, shownLevel = -1, shownHp = -1;
        float bannerTimer, flashTimer;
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

            // 화면 가장자리를 살짝 어둡게 (전투 화면 전용)
            vignette = UIFactory.Image("Vignette", canvas, ui.vignette, new Color(0.03f, 0.03f, 0.1f, 0.75f));
            UIFactory.Stretch(vignette.rectTransform);
            vignette.transform.SetSiblingIndex(0);

            // 피격 시 화면 가장자리가 붉게 번쩍인다
            hitFlash = UIFactory.Image("HitFlash", canvas, ui.vignette, new Color(1f, 0f, 0f, 0f));
            UIFactory.Stretch(hitFlash.rectTransform);
            hitFlash.transform.SetSiblingIndex(root.GetSiblingIndex());

            // 경험치 바 (맨 위, 가로 전체)
            xpFill = UIFactory.Bar("XpBar", root, new Color(0.38f, 0.86f, 0.7f), out RectTransform xpBar);
            xpBar.anchorMin = new Vector2(0f, 1f);
            xpBar.anchorMax = new Vector2(1f, 1f);
            xpBar.pivot = new Vector2(0.5f, 1f);
            xpBar.offsetMin = new Vector2(20f, -76f);
            xpBar.offsetMax = new Vector2(-20f, -20f);
            levelText = UIFactory.Label("Level", xpBar, "Lv.1", 34, Color.white, TextAnchor.MiddleCenter, FontStyle.Bold, true);
            UIFactory.Stretch(levelText.rectTransform, 0f, 0f, 0f, 2f);

            // 타이머
            Image timerBack = UIFactory.Image("Timer", root, ui.plaque, Color.white, true);
            UIFactory.Place(timerBack.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -88f), new Vector2(236f, 88f));
            timerText = UIFactory.Label("Text", timerBack.transform, "00:00", 58, new Color(1f, 0.95f, 0.82f), TextAnchor.MiddleCenter, FontStyle.Bold, true);
            UIFactory.Stretch(timerText.rectTransform, 0f, 0f, 0f, 2f);

            // 체력 바
            hpFill = UIFactory.Bar("HpBar", root, new Color(0.93f, 0.32f, 0.33f), out RectTransform hpBar);
            UIFactory.Place(hpBar, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(50f, -98f), new Vector2(320f, 56f));
            hpText = UIFactory.Label("HpText", hpBar, "100", 32, Color.white, TextAnchor.MiddleCenter, FontStyle.Bold, true);
            UIFactory.Stretch(hpText.rectTransform, 24f, 0f, 0f, 2f);
            Image heart = UIFactory.Image("Heart", hpBar, ui.heart, Color.white);
            heart.preserveAspect = true;
            UIFactory.Place(heart.rectTransform, new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(8f, 0f), new Vector2(78f, 78f));

            // 처치 수
            Image killBack = UIFactory.Image("Kills", root, ui.barBack, Color.white, true);
            UIFactory.Place(killBack.rectTransform, new Vector2(1f, 1f), new Vector2(1f, 1f), new Vector2(-20f, -98f), new Vector2(220f, 56f));
            UIFactory.Stretch(UIFactory.Image("Rim", killBack.transform, ui.barRim, Color.white, true).rectTransform);
            killText = UIFactory.Label("Text", killBack.transform, "0", 34, Color.white, TextAnchor.MiddleCenter, FontStyle.Bold, true);
            UIFactory.Stretch(killText.rectTransform, 44f, 0f, 6f, 2f);
            Image swords = UIFactory.Image("Icon", killBack.transform, db.tabBattleIcon, Color.white);
            swords.preserveAspect = true;
            UIFactory.Place(swords.rectTransform, new Vector2(0f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(18f, 0f), new Vector2(76f, 76f));

            // 보유 스킬 아이콘 줄
            skillRow = UIFactory.Rect("Skills", root);
            UIFactory.Place(skillRow, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -196f), new Vector2(1036f, 84f));
            var layout = skillRow.gameObject.AddComponent<HorizontalLayoutGroup>();
            layout.spacing = 10f;
            layout.childAlignment = TextAnchor.MiddleLeft;
            layout.childControlWidth = false;
            layout.childControlHeight = false;
            layout.childForceExpandWidth = false;
            layout.childForceExpandHeight = false;

            // 보스 체력 바
            RectTransform bossRoot = UIFactory.Rect("BossBar", root);
            UIFactory.Place(bossRoot, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -306f), new Vector2(900f, 108f));
            bossBar = bossRoot.gameObject;
            bossName = UIFactory.Label("Name", bossRoot, "", 36, new Color(1f, 0.75f, 0.75f), TextAnchor.UpperCenter, FontStyle.Bold, true);
            UIFactory.Place(bossName.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), Vector2.zero, new Vector2(900f, 44f));
            bossFill = UIFactory.Bar("Bar", bossRoot, new Color(0.86f, 0.2f, 0.36f), out RectTransform bossBarRect);
            UIFactory.Place(bossBarRect, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), Vector2.zero, new Vector2(900f, 56f));
            bossBar.SetActive(false);

            // 알림 문구
            banner = UIFactory.Label("Banner", root, "", 92, new Color(1f, 0.35f, 0.35f), TextAnchor.MiddleCenter, FontStyle.Bold, true);
            UIFactory.Place(banner.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 420f), new Vector2(1000f, 160f));
            banner.gameObject.SetActive(false);
        }

        public void SetVisible(bool visible)
        {
            root.gameObject.SetActive(visible);
            vignette.gameObject.SetActive(visible);
        }

        public void OnPlayerHit() => flashTimer = 0.25f;

        public void ShowBanner(string message, float seconds)
        {
            banner.text = message;
            banner.gameObject.SetActive(true);
            bannerTimer = seconds;
        }

        public void HideBanner()
        {
            bannerTimer = 0f;
            banner.gameObject.SetActive(false);
        }

        public void ShowBoss(Enemy bossEnemy)
        {
            boss = bossEnemy;
            bossName.text = bossEnemy.Data.displayName;
            bossBar.SetActive(true);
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
                bool max = s.IsFinal;
                AddIcon(s.Evolved && s.Data.evolutionIcon != null ? s.Data.evolutionIcon : s.Data.icon,
                    max ? "MAX" : s.Level.ToString(), max ? new Color(1f, 0.85f, 0.3f) : Color.white);
            }
            for (int i = 0; i < skills.Passives.Count; i++)
            {
                PassiveSlot p = skills.Passives[i];
                bool max = p.level >= p.data.maxLevel;
                AddIcon(p.data.icon, max ? "MAX" : p.level.ToString(), max ? new Color(1f, 0.85f, 0.3f) : new Color(0.8f, 0.85f, 0.95f));
            }
        }

        void AddIcon(Sprite sprite, string label, Color labelColor)
        {
            Image icon = UIFactory.Image("SkillIcon", skillRow, sprite, Color.white);
            icon.rectTransform.sizeDelta = new Vector2(84f, 84f);
            Text text = UIFactory.Label("Lv", icon.transform, label, 26, labelColor, TextAnchor.LowerRight, FontStyle.Bold, true);
            UIFactory.Stretch(text.rectTransform, 0f, 0f, 2f, -4f);
            skillIcons.Add(icon.gameObject);
        }

        void LateUpdate()
        {
            if (gm == null || gm.Player == null) return;
            PlayerExperience xp = gm.Player.Experience;
            PlayerHealth hp = gm.Player.Health;

            xpFill.fillAmount = Mathf.Clamp01(xp.Xp / Mathf.Max(1f, xp.XpToNext));
            hpFill.fillAmount = Mathf.Clamp01(hp.Hp / Mathf.Max(1f, hp.MaxHp));

            // 문자열은 값이 바뀔 때만 다시 만든다 (GC 방지)
            if (xp.Level != shownLevel) { shownLevel = xp.Level; levelText.text = "Lv." + xp.Level; }
            int hpInt = Mathf.CeilToInt(hp.Hp);
            if (hpInt != shownHp) { shownHp = hpInt; hpText.text = hpInt.ToString(); }
            if (gm.Kills != shownKills) { shownKills = gm.Kills; killText.text = gm.Kills.ToString(); }

            if (gm.BossPhase)
            {
                if (shownSecond != -2) { shownSecond = -2; timerText.text = "BOSS"; timerText.color = new Color(1f, 0.4f, 0.4f); }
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

            if (boss != null && bossBar.activeSelf)
                bossFill.fillAmount = boss.IsDead ? 0f : Mathf.Clamp01(boss.Hp / Mathf.Max(1f, boss.MaxHp));

            float dt = Time.unscaledDeltaTime;
            if (bannerTimer > 0f)
            {
                bannerTimer -= dt;
                float pulse = 1f + 0.06f * Mathf.Sin(Time.unscaledTime * 12f);
                banner.rectTransform.localScale = Vector3.one * pulse;
                if (bannerTimer <= 0f) banner.gameObject.SetActive(false);
            }
            if (flashTimer > 0f)
            {
                flashTimer -= dt;
                hitFlash.color = new Color(1f, 0.08f, 0.08f, Mathf.Clamp01(flashTimer * 4f));
            }
        }
    }
}
