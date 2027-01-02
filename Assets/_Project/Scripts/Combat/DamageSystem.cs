using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 모든 피해가 지나가는 단일 창구. 피해 적용, 원소 상태이상 부여, 원소 반응 판정을 여기서 일괄 처리한다.
    /// </summary>
    public static class DamageSystem
    {
        static readonly List<Enemy> reactionBuffer = new List<Enemy>(32);

        public static float TotalDamage;
        /// <summary>원소 반응 전체 횟수 (증발·산불·개화 합계)</summary>
        public static int ReactionCount;
        public static int SteamCount, WildfireCount, BloomCount;

        public static void ResetStatics()
        {
            TotalDamage = 0f;
            ReactionCount = 0;
            SteamCount = 0;
            WildfireCount = 0;
            BloomCount = 0;
            GrassReactions.ResetStatics();
            FlytrapSkill.Swallowed = 0;
            ThornShieldSkill.Blocks = 0;
            ThornShieldSkill.Breaks = 0;
            WorldTreeSkill.HealedInside = 0f;
        }

        /// <summary>
        /// 적에게 피해를 준다. applyStatus가 true면 원소에 맞는 상태이상(불=화상, 물=젖음, 풀=씨앗)을 100% 부여한다.
        /// </summary>
        /// <returns>이 피해로 적이 죽었으면 true</returns>
        public static bool Deal(Enemy enemy, float amount, Element element, bool applyStatus = true)
        {
            if (enemy == null || enemy.IsDead || enemy.Hidden || amount <= 0f) return false;

            // 상성: 타고난 속성과 같은 원소로 때리면 덜 들어간다
            bool resisted = element != Element.None && element == enemy.Innate;
            if (resisted) amount *= GameManager.Config.sameElementDamage;
            amount *= enemy.Guard;

            // 화상 틱 같은 잔피해는 연출 없이 숫자만 띄운다
            bool feedback = applyStatus || element == Element.None;
            enemy.ReceiveDamage(amount, feedback);
            if (feedback) Vfx.Hit(enemy.Position, element);
            TotalDamage += amount;
            if (feedback) Sound.Play(Sfx.Hit);
            DamagePopup.Show(enemy, amount, element, resisted);

            if (enemy.Hp <= 0f || GameManager.I.Relics.Finishes(enemy))
            {
                enemy.Kill(true);
                return true;
            }

            if (applyStatus && element != Element.None)
            {
                GameConfig cfg = GameManager.Config;
                if (element == Element.Fire) enemy.SetBurn(cfg.burnDuration);
                else if (element == Element.Water) enemy.SetWet(cfg.wetDuration);
                else if (element == Element.Grass) enemy.SetSeed(cfg.seedDuration);
                TryReaction(enemy, cfg);
            }
            return enemy.IsDead;
        }

        /// <summary>
        /// 원소 반응: 서로 다른 두 원소의 상태이상이 함께 걸린 순간 두 상태를 소모하고 반응이 일어난다.
        /// - 화상 + 젖음 = 증발 폭발(2-5): 그 자리 범위 폭발
        /// - 씨앗 + 화상 = 산불: 불이 주변 적에게 번져 옮겨붙는다
        /// - 씨앗 + 젖음 = 개화: 꽃이 피어 주변 적을 묶고 플레이어를 조금 회복시킨다
        /// 타고난 속성이 있는 적은 그 속성의 상태이상이 늘 걸려 있는 것처럼 친다. 그래서 다른 원소로 한 번만 때려도 반응한다.
        /// 적별 재발동 대기 시간이 있고, 반응에 휩쓸린 적의 타고난 속성은 잠시 쉬므로 무리 전체가 한꺼번에 터지지 않는다.
        /// </summary>
        internal static void TryReaction(Enemy enemy, GameConfig cfg)
        {
            bool burn = enemy.BurnTimer > 0f, wet = enemy.WetTimer > 0f, seed = enemy.SeedTimer > 0f;
            if (Time.time < enemy.NextReactionTime) return;

            // 걸린 상태이상끼리 짝이 맞지 않을 때만 타고난 속성이 나머지 한쪽이 된다
            bool innate = !(burn && wet) && !(seed && burn) && !(seed && wet) && enemy.InnateReady;
            if (innate)
            {
                burn |= enemy.Innate == Element.Fire;
                wet |= enemy.Innate == Element.Water;
                seed |= enemy.Innate == Element.Grass;
            }

            if (burn && wet)
            {
                enemy.ConsumeStatuses(true, true, false);
                MarkReaction(enemy, cfg);
                SteamCount++;
                GameManager.I.Relics.OnReaction(0, enemy.Position);
                Steam(enemy.Position, cfg, innate);
            }
            else if (seed && burn)
            {
                enemy.ConsumeStatuses(true, false, true);
                MarkReaction(enemy, cfg);
                WildfireCount++;
                GameManager.I.Relics.OnReaction(1, enemy.Position);
                GrassReactions.Wildfire(enemy, cfg, innate);
            }
            else if (seed && wet)
            {
                enemy.ConsumeStatuses(false, true, true);
                MarkReaction(enemy, cfg);
                BloomCount++;
                GameManager.I.Relics.OnReaction(2, enemy.Position);
                GrassReactions.Bloom(enemy.Position, cfg, innate);
            }
        }

        /// <summary>반응 이름표 사이의 간격. 타고난 속성으로 일어난 반응은 잦아서 글자가 전장을 덮지 않게 띄엄띄엄 띄운다</summary>
        internal static float LabelGap(bool innate) => innate ? 0.6f : 0.12f;

        static void MarkReaction(Enemy enemy, GameConfig cfg)
        {
            enemy.NextReactionTime = Time.time + cfg.reactionCooldown;
            enemy.RestInnate(cfg.innateRecharge);
            ReactionCount++;
            Sound.Play(Sfx.Reaction);
        }

        /// <summary>메아리 방울: 방금 일어난 반응이 같은 자리에서 약하게 한 번 더 일어난다 (회복은 되풀이하지 않는다)</summary>
        /// <param name="kind">0 증발, 1 산불, 2 개화</param>
        internal static void Repeat(int kind, Vector2 center, GameConfig cfg, float power)
        {
            Sound.Play(Sfx.Reaction);
            if (kind == 0) Steam(center, cfg, true, power);
            else if (kind == 1) GrassReactions.Wildfire(null, center, cfg, true, power);
            else GrassReactions.Bloom(center, cfg, true, power);
        }

        /// <summary>증발 폭발 (2-5)</summary>
        /// <param name="innate">타고난 속성으로 일어난 반응. 자주 일어나므로 화면을 멈추는 연출은 뺀다</param>
        /// <param name="power">피해 배율. 1보다 작으면 되풀이된 반응이라 이름표를 띄우지 않는다</param>
        static void Steam(Vector2 center, GameConfig cfg, bool innate, float power = 1f)
        {
            GameDatabase db = GameManager.Db;
            Fx.Explosion(center, cfg.reactionRadius, db.steamColor, Element.Water);
            Fx.Shockwave(center, cfg.reactionRadius * 1.2f, Gfx.WithAlpha(db.steamColor, 0.8f), 0.35f);
            // 증기: 흰 김이 피어오르고 불티와 물방울이 함께 튄다
            Vfx.SmokePuff(center, new Color(0.95f, 0.97f, 1f, 0.42f), 6, cfg.reactionRadius * 0.7f, cfg.reactionRadius * 1.1f, 0.9f);
            Vfx.Sparks(center, db.fireColor, 5, 5f, 11f);
            Vfx.Burst(center, db.waterColor, 6, 2f, 6f, 0.1f, 0.2f, 0.3f, 0.55f);
            if (!innate) Juice.HitStop(0.035f);
            if (power >= 1f) DamagePopup.ShowText(center, "증발!", db.steamColor, 1.3f, LabelGap(innate));

            // 반응 피해는 원소 없음 → 상태이상을 걸지 않으므로 연쇄 반응이 일어나지 않는다
            EnemyQuery.Circle(center, cfg.reactionRadius, reactionBuffer);
            for (int i = 0; i < reactionBuffer.Count; i++)
            {
                reactionBuffer[i].RestInnate(cfg.innateRecharge);
                Deal(reactionBuffer[i], cfg.reactionDamage * power * GameManager.I.Relics.ReactionMul, Element.None, false);
            }
        }
    }

    /// <summary>원형 범위 피해 공용 함수</summary>
    public static class AreaDamage
    {
        static readonly List<Enemy> buffer = new List<Enemy>(64);

        /// <returns>처치한 적 수</returns>
        public static int Circle(Vector2 center, float radius, float damage, Element element)
        {
            int kills = 0;
            EnemyQuery.Circle(center, radius, buffer);
            for (int i = 0; i < buffer.Count; i++)
                if (DamageSystem.Deal(buffer[i], damage, element)) kills++;
            return kills;
        }
    }
}
