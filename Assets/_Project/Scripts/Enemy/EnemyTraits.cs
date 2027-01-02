using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 몬스터의 특기. 밤송이는 몸을 말고 구르고, 그믐늑대는 움츠렸다 덮치고, 달해파리는 멀찍이서 빛방울을 쏜다.
    /// 봉숭이는 다가와 부풀다 터지고, 떠돌이 등불은 둘레를 맴돌다 파고들고, 달팽이는 다치면 한 번 껍데기에 숨는다.
    /// 수치는 EnemyData의 '특기'. 휩쓸리거나 묶이면 하던 동작이 끊긴다. 갈라지기(갓머리)는 Enemy.Kill에서 처리한다.
    /// </summary>
    public class EnemyTraits
    {
        enum Step { Rest, Windup, Act }

        const int MaxShots = 12;            // 화면에 날아다니는 몬스터의 탄이 이보다 많으면 쏘지 않는다
        const float RollSpin = 620f;
        const float HideBelow = 0.6f, HideGuard = 0.3f;     // 체력이 이 아래로 떨어지면 숨는다 / 숨은 동안 받는 피해의 배율

        readonly Enemy enemy;
        readonly SpriteRig rig;
        Step step;
        float timer, spin, circling;
        bool hid;                           // 숨는 것은 한 번뿐이다
        Vector2 dir;
        DangerMark mark;                    // 봉숭이가 터질 자리
        int markSerial;

        /// <summary>구르거나 덮치는 중 (이때는 플레이어를 지나쳐도 몸을 돌리지 않는다)</summary>
        public bool Acting => step == Step.Act;

        public EnemyTraits(Enemy owner, SpriteRig spriteRig)
        {
            enemy = owner;
            rig = spriteRig;
        }

        public void Begin()
        {
            step = Step.Rest;
            // 한꺼번에 구르지 않게 시작을 흩뜨린다. 봉숭이는 기다리지 않는다: 부풀기 전에 몸이 먼저 닿으면 그때 생긴 무적 시간이 터지는 피해를 막아 버린다
            timer = enemy.Data.trait == EnemyTrait.Burst ? 0f : enemy.Data.traitCooldown * Random.Range(0.3f, 1f);
            spin = circling = 0f;
            hid = false;
            mark = null;
        }

        /// <summary>부풀고 있는 봉숭이는 닿아도 다치지 않는다. 터질 때 한꺼번에 준다</summary>
        public bool Swelling => mark != null;

        /// <summary>쓰러졌다: 바닥의 표시를 거둔다</summary>
        public void End()
        {
            if (mark != null && mark.Serial == markSerial) mark.Cancel();
            mark = null;
        }

        /// <summary>하던 동작을 끊는다 (시간이 멈췄을 때)</summary>
        public void Interrupt()
        {
            if (step != Step.Rest) Rest(enemy.Data.trait == EnemyTrait.Burst ? 0.3f : enemy.Data.traitCooldown * 0.5f);
        }

        void Rest(float seconds)
        {
            if (step != Step.Rest)
            {
                enemy.MoveOverride = null;
                enemy.Guard = 1f;
                rig.Hold(null);
                rig.SetSpin(0f);
                End();
            }
            step = Step.Rest;
            timer = seconds;
        }

        public void Tick(float dt, PlayerController player)
        {
            EnemyData data = enemy.Data;
            if (data.trait == EnemyTrait.None || data.trait == EnemyTrait.Split || data.trait == EnemyTrait.Orbit || enemy.IsElite || enemy.IsBoss) return;
            if (data.trait == EnemyTrait.Hide) { TickHide(dt, data); return; }
            if (enemy.IsSwept || enemy.IsRooted)
            {
                Interrupt();
                return;
            }
            timer -= dt;
            Vector2 to = player.Position - enemy.Position;
            switch (step)
            {
                case Step.Rest:
                    if (timer > 0f || to.sqrMagnitude > data.traitRange * data.traitRange || !OnScreen(to)) return;
                    if (data.trait == EnemyTrait.Shoot && EnemyShot.Active.Count >= MaxShots) { timer = 0.5f; return; }
                    step = Step.Windup;
                    timer = data.traitWindup;
                    enemy.MoveOverride = Vector2.zero;
                    if (data.trait == EnemyTrait.Roll) rig.Hold(data.ActSpriteOf(enemy.Innate));
                    if (data.trait == EnemyTrait.Burst)
                    {
                        rig.Hold(data.ActSpriteOf(enemy.Innate));
                        mark = DangerMark.Show(enemy.Position, data.traitArea, 0f, data.traitWindup, 0f);     // 피해는 터질 때 직접 준다
                        markSerial = mark.Serial;
                    }
                    break;

                case Step.Windup:
                {
                    // 하기 전에 몸을 떨어 알린다. 덮치기는 뒤로 움츠린다
                    float k = 1f - timer / Mathf.Max(0.01f, data.traitWindup);
                    if (data.trait == EnemyTrait.Pounce) rig.SetTilt((rig.FacingLeft ? -14f : 14f) * k);
                    else rig.SetTilt(Mathf.Sin(Time.time * 42f) * 7f * k);
                    if (timer > 0f) return;
                    dir = to.sqrMagnitude > 0.01f ? to.normalized : Vector2.up;
                    if (data.trait == EnemyTrait.Burst)
                    {
                        float reach = data.traitArea + GameManager.Config.playerRadius * 0.5f;
                        if (to.sqrMagnitude <= reach * reach) player.Health.TakeDamage(data.traitDamage * GameManager.I.StageDamageMul);
                        if (!enemy.IsDead) enemy.Kill(true);      // 곁의 몬스터는 EnemySpawner가 한꺼번에 처리한다
                        return;
                    }
                    if (data.trait == EnemyTrait.Shoot)
                    {
                        EnemyShot.Fire(data.shot, enemy.Position + dir * enemy.Radius, dir * data.traitSpeed, 0.55f, 0.17f, data.traitDamage);
                        Sound.Play(Sfx.Water);
                        Rest(data.traitCooldown);
                        return;
                    }
                    step = Step.Act;
                    timer = data.traitDuration;
                    enemy.MoveOverride = dir * data.traitSpeed;
                    break;
                }

                case Step.Act:
                    if (data.trait == EnemyTrait.Roll)
                    {
                        spin += RollSpin * dt;
                        rig.SetSpin(-spin);           // 몸이 좌우로 뒤집혀 있으므로 언제나 나아가는 쪽으로 구른다
                    }
                    else rig.SetTilt(rig.FacingLeft ? 10f : -10f);
                    // 벽이 없으므로 끝에서만 조금 느려진다
                    enemy.MoveOverride = dir * data.traitSpeed * Mathf.Clamp01(timer / 0.18f + 0.25f);
                    if (timer <= 0f) Rest(data.traitCooldown);
                    break;
            }
        }

        void TickHide(float dt, EnemyData data)
        {
            if (step == Step.Act)
            {
                timer -= dt;
                if (timer <= 0f) Rest(0f);
                return;
            }
            if (hid || enemy.Hp > enemy.MaxHp * HideBelow) return;
            hid = true;
            step = Step.Act;
            timer = data.traitDuration;
            enemy.MoveOverride = Vector2.zero;
            enemy.Guard = HideGuard;
            rig.Hold(data.ActSpriteOf(enemy.Innate));
        }

        /// <summary>떠돌이 등불이 갈 방향: 둘레를 돌며 원을 좁히다가 안으로 파고든다. 닿고 나면 다시 물러나 맴돈다</summary>
        /// <param name="to">플레이어를 향한 방향</param>
        public Vector2 Circle(Vector2 to, float distance, float dt)
        {
            EnemyData data = enemy.Data;
            if (distance > data.traitRange + 1.5f && circling <= 0f) return to;
            circling += dt;
            float ring = data.traitRange * (1f - circling / Mathf.Max(0.5f, data.traitDuration));
            if (ring <= 0.7f)
            {
                if (circling > data.traitDuration + 1.6f) circling = 0.01f;
                return to;
            }
            float inward = Mathf.Clamp((distance - ring) / 1.1f, -1f, 1f);
            Vector2 side = (enemy.Uid & 1) == 0 ? new Vector2(-to.y, to.x) : new Vector2(to.y, -to.x);
            return to * inward + side * Mathf.Sqrt(Mathf.Max(0f, 1f - inward * inward));
        }

        static bool OnScreen(Vector2 offset)
        {
            Vector2 half = Gfx.ViewHalfExtents;
            return Mathf.Abs(offset.x) < half.x && Mathf.Abs(offset.y) < half.y;
        }
    }
}
