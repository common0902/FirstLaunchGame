using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 몬스터의 특기. 밤송이는 몸을 말고 구르고, 그믐늑대는 움츠렸다 덮치고, 달해파리는 멀찍이서 빛방울을 쏜다.
    /// 수치는 EnemyData의 '특기'. 휩쓸리거나 묶이면 하던 동작이 끊긴다. 갈라지기(갓머리)는 Enemy.Kill에서 처리한다.
    /// </summary>
    public class EnemyTraits
    {
        enum Step { Rest, Windup, Act }

        const int MaxShots = 12;            // 화면에 날아다니는 몬스터의 탄이 이보다 많으면 쏘지 않는다
        const float RollSpin = 620f;

        readonly Enemy enemy;
        readonly SpriteRig rig;
        Step step;
        float timer, spin;
        Vector2 dir;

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
            timer = enemy.Data.traitCooldown * Random.Range(0.3f, 1f);   // 한꺼번에 구르지 않게 시작을 흩뜨린다
            spin = 0f;
        }

        void Rest(float seconds)
        {
            if (step != Step.Rest)
            {
                enemy.MoveOverride = null;
                rig.Hold(null);
                rig.SetSpin(0f);
            }
            step = Step.Rest;
            timer = seconds;
        }

        public void Tick(float dt, PlayerController player)
        {
            EnemyData data = enemy.Data;
            if (data.trait == EnemyTrait.None || data.trait == EnemyTrait.Split || enemy.IsElite || enemy.IsBoss) return;
            if (enemy.IsSwept || enemy.IsRooted)
            {
                if (step != Step.Rest) Rest(data.traitCooldown * 0.5f);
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
                    break;

                case Step.Windup:
                {
                    // 하기 전에 몸을 떨어 알린다. 덮치기는 뒤로 움츠린다
                    float k = 1f - timer / Mathf.Max(0.01f, data.traitWindup);
                    if (data.trait == EnemyTrait.Pounce) rig.SetTilt((rig.FacingLeft ? -14f : 14f) * k);
                    else rig.SetTilt(Mathf.Sin(Time.time * 42f) * 7f * k);
                    if (timer > 0f) return;
                    dir = to.sqrMagnitude > 0.01f ? to.normalized : Vector2.up;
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

        static bool OnScreen(Vector2 offset)
        {
            Vector2 half = Gfx.ViewHalfExtents;
            return Mathf.Abs(offset.x) < half.x && Mathf.Abs(offset.y) < half.y;
        }
    }
}
