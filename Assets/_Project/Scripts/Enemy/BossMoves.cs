using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 보스의 공격 하나하나. 모두 [준비 동작 + 붉은 예고] → [실행 동작] → [마무리 동작] 순서로 흐르고,
    /// 마무리하는 동안은 서 있으므로 그때가 때릴 틈이다.
    /// yield return 뒤의 값은 다음 줄까지 기다리는 시간(초)이고, 0이면 다음 프레임이다.
    /// </summary>
    public partial class BossController
    {
        static int Id(string state) => Animator.StringToHash(state);
        static readonly int DashReady = Id("DashReady"), DashAct = Id("DashAct"), DashEnd = Id("DashEnd"),
            SweepReady = Id("SweepReady"), SweepAct = Id("SweepAct"), SweepEnd = Id("SweepEnd"),
            RearReady = Id("RearReady"), RearAct = Id("RearAct"), RearEnd = Id("RearEnd"),
            EruptReady = Id("EruptReady"), EruptAct = Id("EruptAct"), EruptEnd = Id("EruptEnd"),
            VolleyReady = Id("VolleyReady"), VolleyAct = Id("VolleyAct"), VolleyEnd = Id("VolleyEnd"),
            SwoopReady = Id("SwoopReady"), SwoopAct = Id("SwoopAct"), SwoopEnd = Id("SwoopEnd"),
            GustReady = Id("GustReady"), GustAct = Id("GustAct"), GustEnd = Id("GustEnd"),
            RollReady = Id("RollReady"), RollAct = Id("RollAct"), RollEnd = Id("RollEnd"),
            RockReady = Id("RockReady"), RockAct = Id("RockAct"), RockEnd = Id("RockEnd"),
            LeapReady = Id("LeapReady"), LeapAct = Id("LeapAct"), LeapEnd = Id("LeapEnd"),
            TongueReady = Id("TongueReady"), TongueAct = Id("TongueAct"), TongueEnd = Id("TongueEnd"),
            RootsReady = Id("RootsReady"), RootsAct = Id("RootsAct"), RootsEnd = Id("RootsEnd");

        IEnumerator<float> Make(BossAttack attack)
        {
            switch (attack)
            {
                case BossAttack.Eruption: return Eruption();
                case BossAttack.Volley: return Volley();
                case BossAttack.Quake: return Quake();
                case BossAttack.Leap: return Leap();
                case BossAttack.Roots: return Roots();
                case BossAttack.Sweep: return Sweep();
                case BossAttack.March: return March();
                case BossAttack.Nova: return Nova();
                case BossAttack.Swoop: return Swoop();
                case BossAttack.Gust: return Gust();
                case BossAttack.Roll: return Roll();
                case BossAttack.Rockfall: return Rockfall();
                case BossAttack.Tongue: return TongueLash();
                default: return Dash();
            }
        }

        /// <summary>이 공격을 시작하기 전에 다가갈 거리. 0이면 어디서든 바로 시작한다</summary>
        float Reach(BossAttack attack)
        {
            switch (attack)
            {
                // 스스로 거리를 좁히는 공격
                case BossAttack.Leap:
                case BossAttack.Roll:
                case BossAttack.Swoop: return 0f;
                case BossAttack.Sweep: return cfg.sweepRadius * 0.8f;
                case BossAttack.Quake: return cfg.quakeRadius * 1.8f;
                default: return 5.2f;      // 폭이 좁은 화면에서도 보스가 보이는 거리
            }
        }

        static float Dt => Time.deltaTime;

        // ------------------------------------------------------------------ 돌진 (이끼뿔·화산뿔)

        /// <summary>고개를 숙이고 땅을 긁다가 곧장 내달린다. 끝나면 미끄러지며 숨을 고른다</summary>
        IEnumerator<float> Dash()
        {
            float length = cfg.bossDashSpeed * cfg.bossDashDuration + enemy.Radius;
            Vector2 dir = Aim();
            enemy.Act(DashReady, cfg.bossTelegraphTime);
            Sound.Play(Sfx.BossWarn);
            DangerMark mark = Keep(DangerMark.Lane(enemy.Position, dir, length, enemy.Radius * 2f, cfg.bossTelegraphTime, 0f));
            float scrape = 0.4f;
            for (float t = 0f; t < cfg.bossTelegraphTime; t += Dt)
            {
                mark.MoveTo(enemy.Position);
                if (t > scrape) { scrape += 0.24f; Vfx.SmokePuff(enemy.Foot - dir * 0.8f, Gfx.SmokeColor(0.45f), 2, 0.3f, 0.7f, 0.5f); }
                yield return 0f;
            }
            enemy.Act(DashAct);
            enemy.MoveOverride = dir * cfg.bossDashSpeed;
            enemy.ContactDamageMultiplier = cfg.bossDashDamageMultiplier;
            Juice.Shake(0.25f);
            Sound.Play(Sfx.BossSlam, 1.3f);
            float puff = 0f;
            for (float t = 0f; t < cfg.bossDashDuration; t += Dt)
            {
                if (t >= puff) { puff += 0.045f; Vfx.SmokePuff(enemy.Foot - dir * 0.5f, Gfx.SmokeColor(0.42f), 2, 0.5f, 1f, 0.55f); }
                yield return 0f;
            }
            Stop();
            enemy.ContactDamageMultiplier = 1f;
            enemy.Act(DashEnd);
            for (int i = -2; i <= 2; i++) Vfx.SmokePuff(enemy.Foot + Gfx.Rotate(dir, i * 24f) * 1.5f, Gfx.SmokeColor(0.45f), 2, 0.3f, 1f, 0.6f);
            Juice.Shake(0.2f);
            yield return cfg.bossRecover;
        }

        // ------------------------------------------------------------------ 뿔 휘두르기 (이끼뿔)

        /// <summary>성큼성큼 다가와 앞쪽을 부채꼴로 크게 휩쓴다. 등 뒤나 바깥으로 비켜 서면 된다</summary>
        IEnumerator<float> Sweep()
        {
            for (int n = 0; n < cfg.sweepCount; n++)
            {
                Vector2 dir = Aim();
                float windup = n == 0 ? cfg.sweepWindup : cfg.sweepWindup * 0.8f;
                enemy.Act(SweepReady, windup);
                Sound.Play(Sfx.BossWarn);
                Keep(DangerMark.Cone(enemy.Position, dir, cfg.sweepRadius, cfg.sweepArc, windup, cfg.sweepDamage));
                yield return windup;
                enemy.Act(SweepAct);
                Slash(dir, n % 2 == 0 ? 1f : -1f);
                yield return 0.38f;
            }
            enemy.Act(SweepEnd);
            yield return cfg.bossRecover;
        }

        void Slash(Vector2 dir, float turn)
        {
            Sprite art = gm.Database.bossArt.sweep;
            float angle = Gfx.Angle(dir);
            if (art != null)
            {
                float k = Gfx.ScaleForWidth(art, cfg.sweepRadius * 2.06f);
                var flip = new Vector3(k, k * turn, 1f);
                SpriteFx.Play(art, enemy.Position, angle - turn * 42f, flip * 0.94f, flip, Color.white, new Color(1f, 1f, 1f, 0f), 0.34f, Gfx.OrderFx, turn * 190f);
            }
            for (int i = 0; i < 11; i++)
            {
                Vector2 at = enemy.Position + Gfx.Dir(angle + (i / 10f - 0.5f) * cfg.sweepArc) * cfg.sweepRadius * 0.86f;
                Vfx.SmokePuff(at, Gfx.SmokeColor(0.42f), 1, 0.25f, 0.9f, 0.5f);
                Vfx.Burst(at, new Color(0.36f, 0.45f, 0.36f), 2, 3f, 7f, 0.09f, 0.16f, 0.25f, 0.5f);
            }
            Juice.Shake(0.4f);
            Sound.Play(Sfx.BossSlam, 1.2f);
        }

        // ------------------------------------------------------------------ 줄지어 솟는 가시 (이끼뿔)

        /// <summary>앞발을 들었다가 내리찍으면 세 갈래로 가시가 차례차례 솟으며 뻗어 나간다. 갈래 사이에 서면 안전하다</summary>
        IEnumerator<float> March()
        {
            Vector2 dir = Aim();
            enemy.Act(RearReady, cfg.marchWindup);
            Sound.Play(Sfx.BossWarn);
            Sprite spike = enemy.Spike;
            for (int line = 0; line < cfg.marchLines; line++)
            {
                Vector2 d = Gfx.Rotate(dir, (line - (cfg.marchLines - 1) * 0.5f) * cfg.marchGap);
                for (int i = 0; i < cfg.marchSpikes; i++)
                {
                    Vector2 at = enemy.Position + d * (enemy.Radius + 1f + i * cfg.rootRadius * 1.75f);
                    if (BossArena.Active != null && (at - BossArena.Active.Center).magnitude > BossArena.Active.Radius) break;
                    RootSpike.Launch(at, cfg.marchWindup + i * cfg.marchStep, 0.7f, cfg.marchDamage, spike, enemy.Innate);
                }
            }
            yield return cfg.marchWindup;
            enemy.Act(RearAct);
            Stomp(enemy.Foot, 2.2f, 0.55f);
            yield return 0.24f + cfg.marchSpikes * cfg.marchStep * 0.5f;
            enemy.Act(RearEnd);
            yield return cfg.bossRecover;
        }

        // ------------------------------------------------------------------ 용암 분출 (화산뿔)

        /// <summary>웅크렸다가 등에서 용암을 뿜는다. 첫 덩이는 플레이어 자리로, 나머지는 둘레로 차례차례 떨어진다</summary>
        IEnumerator<float> Eruption()
        {
            Aim();
            enemy.Act(EruptReady);
            Sound.Play(Sfx.BossWarn);
            yield return 0.55f;
            enemy.Act(EruptAct);
            Spew();
            PickTargets(cfg.eruptionCount, cfg.eruptionRadius * 1.7f);
            for (int i = 0; i < targets.Count; i++) LavaBomb.Launch(targets[i], 0.35f + i * cfg.eruptionInterval);
            yield return 0.44f;
            enemy.Act(EruptAct);
            Spew();
            yield return Mathf.Max(0.1f, cfg.eruptionCastTime - 0.44f);
            enemy.Act(EruptEnd);
            yield return cfg.bossRecover;
        }

        void Spew()
        {
            Color fire = gm.Database.fireColor;
            Vector2 crater = enemy.Position + Vector2.up * enemy.LookWidth * 0.42f;
            Fx.Burst(crater, 1.5f, fire, Element.Fire);
            Vfx.SparksCone(crater, Vector2.up, 46f, Color.Lerp(fire, Color.yellow, 0.4f), 18, 8f, 17f);
            Vfx.SmokePuff(crater, Gfx.SmokeColor(0.4f), 5, 0.8f, 1.1f, 0.9f);
            Juice.Shake(0.5f);
            Sound.Play(Sfx.Fire);
        }

        /// <summary>떨어질 자리를 고른다. 첫 자리는 플레이어가 선 곳. 서로 겹치지 않게 떨어뜨려 사이에 피할 자리를 남긴다</summary>
        void PickTargets(int count, float gap)
        {
            targets.Clear();
            for (int i = 0; i < count; i++)
            {
                Vector2 at = gm.Player.Position;
                for (int tries = 0; i > 0 && tries < 14; tries++)
                {
                    at = gm.Player.Position + Gfx.Dir(Random.Range(0f, 360f)) * Random.Range(gap, gap * (2f + count * 0.08f));
                    if (BossArena.Active != null) at = BossArena.Active.Clamp(at, gap * 0.35f);
                    bool free = true;
                    for (int k = 0; k < targets.Count && free; k++) free = (targets[k] - at).sqrMagnitude >= gap * gap;
                    if (free) break;
                }
                targets.Add(at);
            }
        }

        // ------------------------------------------------------------------ 사방 불덩이 (화산뿔)

        /// <summary>발을 구를 때마다 불덩이가 사방으로 퍼진다. 두 번째는 첫 번째의 사이사이로 나간다</summary>
        IEnumerator<float> Nova()
        {
            float turn = Gfx.Angle(Aim()), gap = 360f / cfg.novaShots;
            for (int n = 0; n < cfg.novaCount; n++)
            {
                float windup = n == 0 ? cfg.novaWindup : cfg.novaWindup * 0.75f, aim = turn + (n % 2) * gap * 0.5f;
                enemy.Act(RearReady, windup);
                if (n == 0) Sound.Play(Sfx.BossWarn);
                for (float t = 0f; t < windup; t += Dt)
                {
                    Lanes.Show(enemy.Position, Gfx.Dir(aim), gap * (cfg.novaShots - 1), cfg.novaShots, t / windup);
                    yield return 0f;
                }
                lanes.Hide();
                enemy.Act(RearAct);
                Stomp(enemy.Foot, 2.4f, 0.5f);
                for (int i = 0; i < cfg.novaShots; i++)
                {
                    Vector2 d = Gfx.Dir(aim + (i - (cfg.novaShots - 1) * 0.5f) * gap);
                    EnemyShot.Fire(enemy.Data.shot, enemy.Position + d * enemy.Radius * 0.8f, d * cfg.novaSpeed, 1.15f, 0.3f, cfg.novaDamage);
                }
                yield return 0.3f;
            }
            enemy.Act(RearEnd);
            yield return cfg.bossRecover;
        }

        LaneWarning Lanes => lanes != null ? lanes : lanes = LaneWarning.Create(gm.Database);

        // ------------------------------------------------------------------ 부채꼴 쏟아 내기 (안개깃·달두꺼비·그믐나무)

        /// <summary>붉은 줄로 첫 발의 길을 보여 준 뒤 부채꼴로 쏜다. 다음 발은 그 사이사이로 나가므로 반 칸씩 비켜 서면 피할 수 있다</summary>
        IEnumerator<float> Volley()
        {
            Vector2 dir = Aim();
            enemy.Act(VolleyReady, cfg.volleyWindup);
            Sound.Play(Sfx.BossWarn);
            for (float t = 0f; t < cfg.volleyWindup; t += Dt)
            {
                Lanes.Show(enemy.Position, dir, cfg.volleySpread, cfg.volleyShots, t / cfg.volleyWindup);
                yield return 0f;
            }
            lanes.Hide();
            float gap = cfg.volleySpread / Mathf.Max(1, cfg.volleyShots - 1);
            for (int n = 0; n < cfg.volleyCount; n++)
            {
                enemy.Act(VolleyAct);
                int count = n % 2 == 0 ? cfg.volleyShots : cfg.volleyShots - 1;
                for (int i = 0; i < count; i++)
                {
                    Vector2 d = Gfx.Rotate(dir, (i - (count - 1) * 0.5f) * gap);
                    EnemyShot.Fire(enemy.Data.shot, enemy.Position + d * enemy.Radius * 0.7f, d * cfg.volleySpeed, 0.95f, 0.26f, cfg.volleyDamage);
                }
                Sound.Play(Sfx.Grass);
                Juice.Shake(0.14f);
                yield return cfg.volleyInterval;
            }
            enemy.Act(VolleyEnd);
            yield return cfg.bossRecover;
        }

        // ------------------------------------------------------------------ 급강하 (안개깃)

        /// <summary>하늘로 사라졌다가 붉은 길을 따라 싸움터를 가로지르며 덮친다</summary>
        IEnumerator<float> Swoop()
        {
            Aim();
            enemy.Act(SwoopReady);
            Sound.Play(Sfx.BossWarn);
            yield return 0.5f;
            enemy.ContactDamageMultiplier = 0f;
            Vfx.SmokePuff(enemy.Foot, Gfx.SmokeColor(0.45f), 8, 1f, 1f, 0.6f);
            Vfx.Leaves(enemy.Position, new Color(0.25f, 0.34f, 0.35f), 8, 3f, 6f, 0.32f);
            for (float t = 0f; t < 0.3f; t += Dt) { enemy.Lift(SkyHeight * (t / 0.3f) * (t / 0.3f)); yield return 0f; }
            enemy.Lift(SkyHeight);
            enemy.Hidden = true;
            BossArena arena = BossArena.Active;
            float turn = Random.Range(0f, 360f);
            for (int pass = 0; pass < cfg.swoopPasses; pass++)
            {
                // 플레이어가 선 곳을 지나는 길을 고른다. 지난번 길과 크게 어긋나게 꺾는다
                turn += Random.Range(70f, 130f);
                Vector2 dir = Gfx.Dir(turn), mid = gm.Player.Position;
                float back = arena != null ? arena.DistanceToEdge(mid, -dir, enemy.Radius) : 6f, ahead = arena != null ? arena.DistanceToEdge(mid, dir, enemy.Radius) : 6f;
                Vector2 from = mid - dir * back;
                float length = back + ahead;
                enemy.Teleport(from);
                enemy.Face(dir.x < 0f);
                Keep(DangerMark.Lane(from - dir * enemy.Radius, dir, length + enemy.Radius * 2f, enemy.Radius * 1.8f, cfg.swoopWarn, 0f));
                Sound.Play(Sfx.BossWarn, 1.25f);
                yield return cfg.swoopWarn - 0.16f;
                enemy.Hidden = false;
                enemy.Act(SwoopAct);
                for (float t = 0f; t < 0.16f; t += Dt) { enemy.Lift(Mathf.Lerp(5f, 0.5f, t / 0.16f)); yield return 0f; }
                enemy.ContactDamageMultiplier = cfg.bossDashDamageMultiplier;
                enemy.MoveOverride = dir * cfg.swoopSpeed;
                Juice.Shake(0.3f);
                Sound.Play(Sfx.Grass, 0.7f);
                float time = length / cfg.swoopSpeed, puff = 0f;
                for (float t = 0f; t < time; t += Dt)
                {
                    enemy.Lift(Mathf.Lerp(0.5f, 0.15f, Mathf.Sin(t / time * Mathf.PI)));
                    if (t >= puff)
                    {
                        puff += 0.03f;
                        Vfx.SmokePuff(enemy.Foot - dir, Gfx.SmokeColor(0.4f), 1, 0.5f, 1.1f, 0.5f);
                        Vfx.Leaf(enemy.Position + Random.insideUnitCircle * 1.4f, -dir * 2f, 0.34f, 0.7f, new Color(0.24f, 0.32f, 0.34f));
                    }
                    yield return 0f;
                }
                Stop();
                if (pass == cfg.swoopPasses - 1) break;
                enemy.ContactDamageMultiplier = 0f;
                for (float t = 0f; t < 0.2f; t += Dt) { enemy.Lift(Mathf.Lerp(0.5f, SkyHeight, t / 0.2f)); yield return 0f; }
                enemy.Hidden = true;
            }
            enemy.Lift(0f);
            enemy.ContactDamageMultiplier = 1f;
            enemy.Act(SwoopEnd);
            Stomp(enemy.Foot, 1.8f, 0.35f);
            yield return cfg.bossRecover;
        }

        const float SkyHeight = 16f;

        // ------------------------------------------------------------------ 회오리 (안개깃)

        /// <summary>날갯짓으로 회오리를 일으킨다. 돌면서 퍼지는 회오리 사이를 지나가야 한다</summary>
        IEnumerator<float> Gust()
        {
            Aim();
            enemy.Act(GustReady, cfg.gustWindup);
            Sound.Play(Sfx.BossWarn);
            Keep(DangerMark.Show(enemy.Position, 1.9f, 0f, cfg.gustWindup, cfg.gustDamage));
            yield return cfg.gustWindup;
            enemy.Act(GustAct);
            float turn = Random.Range(0f, 360f), side = Random.value < 0.5f ? 1f : -1f;
            for (int wave = 0; wave < cfg.gustWaves; wave++)
            {
                for (int i = 0; i < cfg.gustCount; i++) Whirl.Launch(enemy.Position, turn + (i + wave * 0.5f) * 360f / cfg.gustCount, side);
                Fx.Shockwave(enemy.Position, 2.4f, new Color(0.9f, 0.95f, 0.9f, 0.8f), 0.4f);
                Juice.Shake(0.25f);
                Sound.Play(Sfx.Water, 0.7f);
                yield return cfg.gustInterval;
            }
            enemy.Act(GustEnd);
            yield return cfg.bossRecover;
        }

        // ------------------------------------------------------------------ 땅울림 (바위등·그믐나무)

        /// <summary>첫 번은 발밑 둥근 자리, 두 번째는 그 바깥을 울린다. 먼저 물러섰다가 곧바로 다가서면 피할 수 있다</summary>
        IEnumerator<float> Quake()
        {
            Aim();
            Sound.Play(Sfx.BossWarn);
            for (int n = 0; n < 2; n++)
            {
                bool inner = n == 0;
                float r = cfg.quakeRadius, windup = cfg.quakeDelay - (inner ? 0f : 0.2f);
                Keep(inner ? DangerMark.Show(enemy.Position, r, 0f, cfg.quakeDelay, cfg.quakeDamage) : DangerMark.Show(enemy.Position, r * 2.5f, r * 0.96f, cfg.quakeDelay, cfg.quakeDamage));
                if (!inner) yield return 0.2f;
                enemy.Act(RearReady, windup);
                yield return windup;
                enemy.Act(RearAct);
                Stomp(enemy.Foot, inner ? r : r * 2f, 0.6f);
            }
            yield return 0.24f;
            enemy.Act(RearEnd);
            yield return cfg.bossRecover;
        }

        // ------------------------------------------------------------------ 껍질 굴리기 (바위등)

        /// <summary>껍질 속으로 들어가 싸움터 끝까지 굴러간다. 벽에 부딪히면 다시 플레이어를 겨눈다</summary>
        IEnumerator<float> Roll()
        {
            for (int n = 0; n < cfg.rollCount; n++)
            {
                Vector2 dir = Aim();
                float windup = n == 0 ? cfg.rollWindup : cfg.rollWindup * 0.75f, length = BossArena.Active != null ? BossArena.Active.DistanceToEdge(enemy.Position, dir, enemy.Radius) : 8f;
                enemy.Act(RollReady, windup, n == 0 ? 0f : 0.55f);
                Sound.Play(Sfx.BossWarn);
                DangerMark mark = Keep(DangerMark.Lane(enemy.Position, dir, length + enemy.Radius, enemy.Radius * 2f, windup, 0f));
                for (float t = 0f; t < windup; t += Dt) { mark.MoveTo(enemy.Position); yield return 0f; }
                enemy.Act(RollAct);
                enemy.MoveOverride = dir * cfg.rollSpeed;
                enemy.ContactDamageMultiplier = cfg.bossDashDamageMultiplier;
                float time = length / cfg.rollSpeed, puff = 0f;
                for (float t = 0f; t < time; t += Dt)
                {
                    if (t >= puff) { puff += 0.05f; Vfx.SmokePuff(enemy.Foot - dir * 0.6f, Gfx.SmokeColor(0.45f), 2, 0.5f, 1f, 0.55f); Juice.Shake(0.05f); }
                    yield return 0f;
                }
                Stop();
                enemy.ContactDamageMultiplier = 1f;
                Stomp(enemy.Position + dir * enemy.Radius, 1.6f, 0.5f);
                Vfx.Rocks(enemy.Position + dir * enemy.Radius, new Color(0.35f, 0.4f, 0.4f), 8, 3f, 7f, 0.24f);
            }
            enemy.Act(RollEnd);
            yield return cfg.bossRecover + 0.25f;
        }

        // ------------------------------------------------------------------ 낙석 (바위등)

        /// <summary>발을 굴러 바위를 떨어뜨린다. 세 개에 하나는 플레이어 자리를 노린다</summary>
        IEnumerator<float> Rockfall()
        {
            Aim();
            enemy.Act(RockReady);
            Sound.Play(Sfx.BossWarn);
            yield return 0.75f;
            enemy.Act(RockAct);
            float gap = cfg.rockRadius * 1.7f;
            targets.Clear();
            for (int i = 0; i < cfg.rockCount; i++)
            {
                Vector2 at = gm.Player.Position;
                for (int tries = 0; i % 3 != 0 && tries < 14; tries++)
                {
                    at = gm.Player.Position + Gfx.Dir(Random.Range(0f, 360f)) * Random.Range(gap, gap * 3f);
                    if (BossArena.Active != null) at = BossArena.Active.Clamp(at, cfg.rockRadius * 0.6f);
                    bool free = true;
                    for (int k = Mathf.Max(0, targets.Count - 5); k < targets.Count && free; k++) free = (targets[k] - at).sqrMagnitude >= gap * gap;
                    if (free) break;
                }
                targets.Add(at);
                LavaBomb.Launch(at, 0f, true);
                Juice.Shake(0.16f);
                if (i % 2 == 0) Vfx.SmokePuff(enemy.Foot + Vector2.right * Random.Range(-1.4f, 1.4f), Gfx.SmokeColor(0.45f), 3, 0.4f, 0.9f, 0.5f);
                yield return cfg.rockInterval;
            }
            enemy.Act(RockEnd);
            yield return cfg.bossRecover;
        }

        // ------------------------------------------------------------------ 도약 (달두꺼비)

        /// <summary>플레이어가 서 있던 자리를 찍고 뛰어올라 덮친다. 떠 있는 동안에는 부딪혀도 다치지 않는다</summary>
        IEnumerator<float> Leap()
        {
            const float FlightRatio = 0.72f;                  // 예고 시간 가운데 실제로 떠 있는 비율
            Sound.Play(Sfx.BossWarn);
            for (int n = 0; n < cfg.leapCount; n++)
            {
                Aim();
                Vector2 to = gm.Player.Position;
                if (BossArena.Active != null) to = BossArena.Active.Clamp(to, enemy.Radius);
                float flight = cfg.leapDelay * FlightRatio, crouch = cfg.leapDelay - flight;
                Keep(DangerMark.Show(to, cfg.leapRadius, 0f, cfg.leapDelay, cfg.leapDamage));
                enemy.Act(LeapReady, crouch);
                yield return crouch;
                enemy.Act(LeapAct, flight);
                enemy.ContactDamageMultiplier = 0f;
                Vfx.SmokePuff(enemy.Foot, Gfx.SmokeColor(0.45f), 6, 0.8f, 0.9f, 0.5f);
                for (float t = 0f; t < flight; t += Dt)
                {
                    // 남은 시간에 맞춰 속도를 정하므로 밀리거나 늦어져도 표시한 자리에 내린다
                    enemy.MoveOverride = (to - enemy.Position) / Mathf.Max(0.05f, flight - t);
                    enemy.Lift(Mathf.Sin(t / flight * Mathf.PI) * cfg.leapHeight);
                    yield return 0f;
                }
                Stop();
                enemy.ContactDamageMultiplier = 1f;
                enemy.Lift(0f);
                enemy.Act(LeapEnd);
                Stomp(to, cfg.leapRadius, 0.5f);
                yield return cfg.leapPause;
            }
            yield return cfg.bossRecover * 0.5f;
        }

        // ------------------------------------------------------------------ 혀 채찍 (달두꺼비)

        /// <summary>눈을 부릅뜨고 겨눈 쪽으로 혀를 길게 내지른다</summary>
        IEnumerator<float> TongueLash()
        {
            if (tongue == null) tongue = BossTongue.Create(gm.Database);
            for (int n = 0; n < cfg.tongueCount; n++)
            {
                Aim();
                float windup = n == 0 ? cfg.tongueWindup : cfg.tongueWindup * 0.78f;
                enemy.Act(TongueReady, windup);
                Sound.Play(Sfx.BossWarn, 1.15f);
                Vector2 from = enemy.Position + Vector2.down * enemy.Radius * 0.5f, to = gm.Player.Position - from, dir = to.sqrMagnitude > 0.01f ? to.normalized : Vector2.down;      // 입에서 곧장
                Keep(DangerMark.Lane(from, dir, cfg.tongueLength, cfg.tongueWidth, windup, cfg.tongueDamage));
                yield return windup;
                enemy.Act(TongueAct);
                tongue.Lash(from, dir, cfg.tongueLength);
                Fx.Puff(from + dir * (cfg.tongueLength - 0.5f), 1.6f, new Color(1f, 0.9f, 0.8f));
                Juice.Shake(0.28f);
                Sound.Play(Sfx.Pop, 0.6f);
                yield return 0.42f;
            }
            enemy.Act(TongueEnd);
            yield return cfg.bossRecover;
        }

        // ------------------------------------------------------------------ 뿌리 (그믐나무)

        /// <summary>두 손을 땅에 박으면 플레이어가 지나는 자리마다 뿌리가 차례로 솟는다. 멈추지 않고 돌아 나가야 한다</summary>
        IEnumerator<float> Roots()
        {
            Aim();
            enemy.Act(RootsReady);
            Sound.Play(Sfx.BossWarn);
            yield return 0.36f;
            Stomp(enemy.Foot, 1.9f, 0.35f);
            yield return 0.14f;
            enemy.Act(RootsAct);
            Sprite spike = enemy.Spike;
            for (int i = 0; i < cfg.rootCount; i++)
            {
                Vector2 at = gm.Player.Position;
                if (BossArena.Active != null) at = BossArena.Active.Clamp(at, cfg.rootRadius * 0.5f);
                RootSpike.Launch(at, cfg.rootDelay, cfg.rootDuration, cfg.rootDamage, spike, enemy.Innate);
                yield return cfg.rootInterval;
            }
            enemy.Act(RootsEnd);
            yield return cfg.bossRecover;
        }
    }
}
