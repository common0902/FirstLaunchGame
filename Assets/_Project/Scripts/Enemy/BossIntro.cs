using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 보스가 나오는 몇 초: 경고 띠 → 카메라가 보스 자리로 → 보스가 내려와 땅을 울리고 포효하며 이름이 뜬다 → 카메라가 돌아오면 싸움이 시작된다.
    /// 그동안 플레이어와 스킬은 멈춰 있다. 화면을 누르면 건너뛴다.
    /// </summary>
    public class BossIntro : MonoBehaviour
    {
        const float WarnTime = 1.05f, RoarTime = 1.35f, BackTime = 0.35f, SkipAfter = 0.45f;

        GameManager gm;
        Enemy boss;
        BossRigData rig;
        CameraFollow view;
        BossIntroUI ui;
        IEnumerator<float> show;
        System.Action done;
        Vector2 spot;
        float wait, age;

        public static BossIntro Play(GameManager manager, Enemy boss, CameraFollow view, BossIntroUI ui, System.Action done)
        {
            var intro = new GameObject("BossIntro").AddComponent<BossIntro>();
            intro.gm = manager;
            intro.boss = boss;
            intro.rig = boss.Data.rig;
            intro.view = view;
            intro.ui = ui;
            intro.done = done;
            intro.spot = boss.Position;
            boss.Hidden = true;
            boss.Face(false);
            intro.show = intro.Show();
            return intro;
        }

        /// <summary>남은 연출을 건너뛰고 바로 싸움을 시작한다 (시작하자마자 눌린 손가락은 무시한다)</summary>
        public void Skip()
        {
            if (age >= SkipAfter) End();
        }

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.05f);
            age += dt;
            wait -= dt;
            if (wait > 0f || show == null) return;
            if (show.MoveNext()) wait = show.Current;
            else End();
        }

        void End()
        {
            if (show == null) return;
            show = null;
            boss.Lift(0f);
            boss.Hidden = false;
            view.Release();
            ui.Hide();
            done();
            Destroy(gameObject);
        }

        static float Dt => Mathf.Min(Time.deltaTime, 0.05f);

        IEnumerator<float> Show()
        {
            ui.Warn();
            Sound.Play(Sfx.BossWarn);
            Juice.Shake(0.3f);
            yield return WarnTime;

            view.Focus(spot + Vector2.down * 0.9f);
            yield return 0.18f;
            BossRigData.Entrance entrance = rig != null ? rig.entrance : BossRigData.Entrance.Drop;
            switch (entrance)
            {
                case BossRigData.Entrance.Rise:
                    // 땅이 갈라지며 천천히 자라난다
                    boss.Hidden = false;
                    Act("Rise", 0f);
                    for (int i = 0; i < 7; i++)
                    {
                        Vector2 at = boss.Foot + Gfx.Dir(i * 51f) * 1.3f;
                        Vfx.SmokePuff(at, Gfx.SmokeColor(0.45f), 3, 0.5f, 1f, 0.7f);
                        Vfx.Burst(at, new Color(0.3f, 0.3f, 0.26f), 5, 3f, 7f, 0.1f, 0.2f, 0.3f, 0.6f);
                        Juice.Shake(0.2f);
                        yield return 0.11f;
                    }
                    BossController.Stomp(boss.Foot, 2.8f, 0.5f);
                    yield return 0.15f;
                    break;
                case BossRigData.Entrance.Fly:
                    // 하늘에서 비스듬히 날아 내려온다
                    boss.Hidden = false;
                    Act(rig.fallState, 0f);
                    for (float t = 0f; t < 0.62f; t += Dt)
                    {
                        float k = 1f - t / 0.62f;
                        boss.Teleport(spot + new Vector2(3.4f * k * k, 0f));
                        boss.Lift(9f * k * k);
                        yield return 0f;
                    }
                    Land(0.45f);
                    yield return 0.12f;
                    break;
                default:
                    // 그림자가 커지다가 쿵 떨어진다
                    boss.Hidden = false;
                    Act(rig != null ? rig.fallState : "Move", 0f);
                    for (float t = 0f; t < 0.42f; t += Dt)
                    {
                        float k = t / 0.42f;
                        boss.Lift(15f * (1f - k * k));
                        yield return 0f;
                    }
                    Land(0.9f);
                    yield return 0.24f;
                    break;
            }

            Act("Roar", RoarTime + 0.15f);
            ui.Name(rig != null ? rig.title : "", boss.Data.displayName);
            yield return 0.36f;
            Sound.Play(Sfx.BossRoar);
            for (int i = 0; i < 4; i++)
            {
                Fx.Shockwave(boss.Position, 2.6f + i * 0.9f, new Color(1f, 0.93f, 0.8f, 0.75f), 0.42f);
                Juice.Shake(0.34f);
                yield return 0.14f;
            }
            yield return RoarTime - 0.92f;
            view.Release();
            ui.Hide();
            yield return BackTime;
        }

        void Land(float shake)
        {
            boss.Teleport(spot);
            boss.Lift(0f);
            Act(rig != null ? rig.landState : "Move", 0f);
            BossController.Stomp(boss.Foot, 3.2f, shake);
            Vfx.Rocks(boss.Foot, new Color(0.33f, 0.37f, 0.37f), 10, 4f, 9f, 0.24f);
            Fx.Crater(boss.Foot, 2.1f, false, 1.6f);
        }

        void Act(string state, float seconds) => boss.Act(Animator.StringToHash(state), seconds);
    }
}
