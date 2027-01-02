using UnityEngine;

namespace ElementMage
{
    public class PlayerHealth : MonoBehaviour
    {
        public float MaxHp { get; private set; }
        public float Hp { get; private set; }
        public bool IsDead { get; private set; }

        /// <summary>테스트용 무적</summary>
        public static bool DebugInvincible;

        /// <summary>피격 직전에 불린다. true를 돌려주면 피해 없이 막은 것으로 본다 (가시 껍질)</summary>
        public System.Func<bool> BlockHit;

        GameManager gm;
        SpriteRenderer sr;
        float invincibleTimer;
        float flashTimer;

        public void Init(GameManager manager, SpriteRenderer visual)
        {
            gm = manager;
            sr = visual;
            MaxHp = gm.ConfigAsset.playerMaxHp;
            Hp = MaxHp;
        }

        /// <summary>남은 부활 횟수 (강화와 나무 인형)</summary>
        public int Revives { get; private set; }

        float damageTaken = 1f;     // 받는 피해의 배율

        /// <summary>장비와 강화의 효과를 적용하고 체력을 가득 채운다 (판 시작 시)</summary>
        public void ApplyBonus(EquipmentBonus bonus, int revives)
        {
            MaxHp = gm.ConfigAsset.playerMaxHp * (1f + bonus.maxHp);
            damageTaken = Mathf.Max(0.1f, 1f - bonus.guard);
            Revives = revives;
            Hp = MaxHp;
            HealedTotal = 0f;
        }

        /// <summary>나무 인형: 이번 판에 한 번 더 일어날 수 있다</summary>
        public void AddRevive() => Revives++;

        /// <summary>유리 심장: 최대 체력이 줄어든다. 지금 체력은 줄어든 최대치까지만 남는다</summary>
        public void CutMaxHp(float ratio)
        {
            MaxHp *= 1f - Mathf.Clamp(ratio, 0f, 0.9f);
            Hp = Mathf.Min(Hp, MaxHp);
        }

        /// <summary>이번 판에 회복한 총량 (테스트 보고용)</summary>
        public float HealedTotal { get; private set; }

        /// <param name="bigFx">false면 자주 일어나는 작은 회복(개화·세계수)용 가벼운 연출만 낸다</param>
        public void Heal(float amount, bool bigFx = true)
        {
            if (IsDead || amount <= 0f) return;
            float before = Hp;
            Hp = Mathf.Min(MaxHp, Hp + amount);
            float healed = Hp - before;
            HealedTotal += healed;
            if (healed >= 0.5f) Sound.Play(Sfx.Heal);
            Vector2 pos = transform.position;
            // 실제로 회복된 양을 초록 숫자로 보여 준다 (체력이 가득이면 뜨지 않는다)
            if (healed >= 0.5f)
                DamagePopup.ShowText(pos + Vector2.right * 0.4f, "+" + Mathf.RoundToInt(Mathf.Max(1f, healed)), new Color(0.45f, 1f, 0.5f), 1.1f, 0.05f);
            if (!bigFx)
            {
                for (int i = 0; i < 4; i++)
                    Vfx.Glow(pos + Random.insideUnitCircle * 0.45f, new Vector2(Random.Range(-0.3f, 0.3f), Random.Range(1.2f, 2.2f)),
                        Random.Range(0.1f, 0.18f), Random.Range(0.4f, 0.6f), new Color(0.5f, 1f, 0.6f, 0.85f));
                return;
            }
            Fx.Glow(pos, 2.4f, new Color(0.4f, 1f, 0.5f, 0.55f), 0.4f);
            Fx.Shockwave(pos, 1.6f, new Color(0.5f, 1f, 0.6f, 0.7f), 0.4f);
            for (int i = 0; i < 10; i++)
                Vfx.Glow(pos + Random.insideUnitCircle * 0.6f, new Vector2(Random.Range(-0.4f, 0.4f), Random.Range(1.5f, 3f)),
                    Random.Range(0.12f, 0.22f), Random.Range(0.5f, 0.8f), new Color(0.5f, 1f, 0.6f, 0.9f));
        }

        public void TakeDamage(float amount)
        {
            if (IsDead || invincibleTimer > 0f || amount <= 0f) return;
            if (gm.State != GameState.Playing) return;
            invincibleTimer = gm.ConfigAsset.playerHitInvincibleTime;
            // 가시 껍질 등 피격을 대신 막는 효과 (테스트 무적이어도 발동해 자동 플레이로 확인할 수 있게)
            if (BlockHit != null && BlockHit()) { Sound.Play(Sfx.Block); return; }
            flashTimer = 0.2f;
            gm.Player.PlayHit();
            Sound.Play(Sfx.Hurt);
            if (DebugInvincible) return;

            Hp = Mathf.Max(0f, Hp - amount * damageTaken * gm.Relics.GuardMul);
            gm.Relics.OnHurt();
            gm.Hud.OnPlayerHit();
            // 피격 연출: 붉은 파편 + 화면 흔들림 + 짧은 히트스톱
            Vector2 pos = transform.position;
            Vfx.Sparks(pos, new Color(1f, 0.35f, 0.3f), 8, 4f, 9f);
            Fx.Shockwave(pos, 1.3f, new Color(1f, 0.3f, 0.3f, 0.7f), 0.3f);
            Juice.Shake(0.5f);
            Juice.HitStop(0.07f);
            if (Hp <= 0f && Revives > 0) { Revive(); return; }
            if (Hp <= 0f)
            {
                IsDead = true;
                // 시간이 멈추면 피격 색이 그대로 남으므로 사망 동작은 원래 색으로 보여 준다
                flashTimer = 0f;
                sr.color = Color.white;
                gm.Player.PlayDie();
                gm.OnPlayerDead();
            }
        }

        /// <summary>강화나 나무 인형으로 얻은 부활: 그 자리에서 일어나며 둘레의 적을 밀어낸다</summary>
        void Revive()
        {
            const float PushRange = 5.5f;
            GrowthSettings s = gm.ConfigAsset.growth;
            Revives--;
            Hp = MaxHp * s.reviveHealth;
            invincibleTimer = s.reviveSafeTime;
            Vector2 pos = transform.position;
            for (int i = 0; i < Enemy.Active.Count; i++)
            {
                Enemy e = Enemy.Active[i];
                Vector2 away = e.Position - pos;
                if (!e.IsBoss && away.sqrMagnitude < PushRange * PushRange) e.ApplyImpulse(away.normalized * 13f, 0.35f);
            }
            gm.Hud.ShowBanner("다시 일어났다!", 1.6f);
            Sound.Play(Sfx.Ultimate);
            Color warm = new Color(1f, 0.72f, 0.36f);
            Fx.Glow(pos, 7f, Gfx.WithAlpha(warm, 0.7f), 0.5f);
            Fx.Shockwave(pos, PushRange, Gfx.WithAlpha(warm, 0.85f), 0.5f);
            Vfx.Sparks(pos, warm, 18, 5f, 11f);
            Juice.Shake(0.6f);
        }

        void Update()
        {
            if (invincibleTimer > 0f) invincibleTimer -= Time.deltaTime;
            if (flashTimer > 0f)
            {
                flashTimer -= Time.deltaTime;
                sr.color = flashTimer > 0f ? new Color(1f, 0.45f, 0.45f) : Color.white;
            }
        }
    }
}
