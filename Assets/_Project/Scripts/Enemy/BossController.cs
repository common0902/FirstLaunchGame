using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 보스의 머리: 쉬다가 공격 하나를 고르고, 끝나면 다시 쉰다.
    /// 공격은 EnemyData.attacks에 적힌 것을 쓴다. 처음 한 바퀴는 적힌 순서대로, 그다음부터는 같은 공격이 잇달아 나오지 않게 섞는다.
    /// 공격 하나하나의 내용(예고 → 실행 → 마무리)은 BossMoves.cs에 있고, 수치는 GameConfig의 '보스'에 있다.
    /// 이동 자체는 Enemy가 처리하고, 여기서는 MoveOverride만 바꾼다.
    /// </summary>
    public partial class BossController : MonoBehaviour
    {
        Enemy enemy;
        GameManager gm;
        GameConfig cfg;
        /// <summary>진행 중인 공격. 내주는 값은 다음 장면까지 기다릴 시간(초), 0이면 다음 프레임</summary>
        IEnumerator<float> routine;
        float wait, rest, chase;
        readonly List<BossAttack> deck = new List<BossAttack>(4);
        BossAttack last;
        LaneWarning lanes;
        BossTongue tongue;
        readonly List<DangerMark> marks = new List<DangerMark>(4);      // 공격이 끊기면 함께 거둘 표시
        readonly List<Vector2> targets = new List<Vector2>(16);

        /// <summary>공격하는 중인지 (예고부터 마무리까지)</summary>
        public bool Attacking => routine != null;
        /// <summary>지금 하고 있거나 마지막으로 한 공격</summary>
        public BossAttack Current => last;
        /// <summary>지금까지 한 공격의 수</summary>
        public int AttackCount { get; private set; }

        public void Init(Enemy owner, GameManager manager)
        {
            enemy = owner;
            gm = manager;
            cfg = gm.ConfigAsset;
            routine = null;
            rest = cfg.bossFirstWait;
            AttackCount = 0;
            deck.Clear();
            BossAttack[] list = Attacks;
            for (int i = list.Length - 1; i >= 0; i--) deck.Add(list[i]);     // 뒤에서부터 꺼낸다
            CleanUp();
            enabled = true;
        }

        /// <summary>등장 연출이 끝났다: 걷기 시작한다</summary>
        public void Wake() => Release();

        static readonly BossAttack[] DashOnly = { BossAttack.Dash };
        BossAttack[] Attacks => enemy.Data.attacks != null && enemy.Data.attacks.Length > 0 ? enemy.Data.attacks : DashOnly;

        void Update()
        {
            if (enemy == null || enemy.IsDead || gm.State != GameState.Playing) return;
            float dt = Time.deltaTime;
            if (routine == null)
            {
                rest -= dt;
                enemy.Hurry = (gm.Player.Position - enemy.Position).sqrMagnitude > FarAway * FarAway ? cfg.bossHurry : 1f;      // 멀어지면 걸음을 재촉한다
                if (rest <= 0f) Begin(NextAttack());
                return;
            }
            wait -= dt;
            if (wait > 0f) return;
            if (routine.MoveNext()) wait = routine.Current > 0f ? routine.Current + Mathf.Min(0f, wait) : 0f;
            else End();
        }

        BossAttack NextAttack()
        {
            if (deck.Count == 0)
            {
                BossAttack[] list = Attacks;
                for (int i = 0; i < list.Length; i++) deck.Insert(Random.Range(0, deck.Count + 1), list[i]);
                if (deck.Count > 1 && deck[deck.Count - 1] == last) { deck.Insert(0, last); deck.RemoveAt(deck.Count - 1); }
            }
            BossAttack next = deck[deck.Count - 1];
            deck.RemoveAt(deck.Count - 1);
            return next;
        }

        void Begin(BossAttack attack)
        {
            marks.Clear();      // 지난 공격의 표시는 이미 스스로 사라졌다
            last = attack;
            AttackCount++;
            Stop();
            enemy.LockFacing = true;
            routine = Near(Make(attack), Reach(attack));
            wait = chase = 0f;
        }

        void End()
        {
            routine = null;
            rest = cfg.bossDashCooldown;
            Release();
        }

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        /// <summary>테스트용: 하던 일을 멈추고 이 공격을 바로 시작한다</summary>
        public void DebugAttack(BossAttack attack)
        {
            CleanUp();
            Release();
            Begin(attack);
        }
#endif

        // ------------------------------------------------------------------ 공격들이 함께 쓰는 것

        const float FarAway = 5.5f, ChaseTime = 1.6f;

        /// <summary>
        /// 닿을 만한 곳까지 먼저 달려간 뒤 공격을 시작한다 (싸움터가 넓어 제자리에서 쓰면 헛손질이 되고, 화면 밖에서 날아오게 된다).
        /// 너무 오래 쫓지는 않는다.
        /// </summary>
        IEnumerator<float> Near(IEnumerator<float> move, float reach)
        {
            while (reach > 0f && chase < ChaseTime && (gm.Player.Position - enemy.Position).sqrMagnitude > reach * reach)
            {
                chase += Time.deltaTime;
                enemy.LockFacing = false;
                enemy.MoveOverride = ToPlayer() * (enemy.Data.moveSpeed * cfg.bossHurry * 1.3f);
                yield return 0f;
            }
            Stop();
            enemy.LockFacing = true;
            while (move.MoveNext()) yield return move.Current;
        }

        /// <summary>그 자리에 선다</summary>
        void Stop() => enemy.MoveOverride = Vector2.zero;

        /// <summary>다시 스스로 걷는다</summary>
        void Release()
        {
            enemy.MoveOverride = null;
            enemy.Hurry = 1f;
            enemy.ContactDamageMultiplier = 1f;
            enemy.LockFacing = false;
            enemy.Hidden = false;
            enemy.Lift(0f);
            enemy.Walk();
        }

        Vector2 ToPlayer()
        {
            Vector2 to = gm.Player.Position - enemy.Position;
            return to.sqrMagnitude > 0.01f ? to.normalized : Vector2.down;
        }

        /// <summary>플레이어 쪽으로 몸을 돌리고 그 방향을 돌려준다</summary>
        Vector2 Aim()
        {
            Vector2 dir = ToPlayer();
            enemy.Face(dir.x < 0f);
            return dir;
        }

        DangerMark Keep(DangerMark mark)
        {
            marks.Add(mark);
            return mark;
        }

        /// <summary>남은 예고 표시를 모두 거둔다</summary>
        void CleanUp()
        {
            for (int i = 0; i < marks.Count; i++) if (marks[i] != null && DangerMark.Active.Contains(marks[i])) marks[i].Release();
            marks.Clear();
            if (lanes != null) lanes.Hide();
            if (tongue != null) tongue.Hide();
        }

        /// <summary>보스가 쓰러지면 날아다니던 것과 바닥의 표시를 모두 치운다</summary>
        public static void ClearHazards()
        {
            for (int i = DangerMark.Active.Count - 1; i >= 0; i--) DangerMark.Active[i].Release();
            for (int i = EnemyShot.Active.Count - 1; i >= 0; i--) EnemyShot.Active[i].Release();
            for (int i = RootSpike.Active.Count - 1; i >= 0; i--) RootSpike.Active[i].Release();
            for (int i = LavaBomb.Active.Count - 1; i >= 0; i--) LavaBomb.Active[i].Release();
            for (int i = Whirl.Active.Count - 1; i >= 0; i--) Whirl.Active[i].Release();
        }

        /// <summary>땅을 세게 밟았을 때의 파동·흙먼지·흔들림</summary>
        public static void Stomp(Vector2 at, float radius, float shake)
        {
            var dust = new Color(0.95f, 0.9f, 0.78f);
            Fx.Shockwave(at, radius, Gfx.WithAlpha(dust, 0.9f), 0.45f);
            for (int i = 0; i < 12; i++)
                Vfx.SmokePuff(at + Gfx.Dir(i * 30f) * radius * 0.82f, Gfx.SmokeColor(0.4f), 1, 0.3f, 0.9f, 0.6f);
            Vfx.Burst(at, new Color(0.33f, 0.36f, 0.36f), 16, 4f, 9f, 0.1f, 0.2f, 0.3f, 0.6f);
            Juice.Shake(shake);
            Sound.Play(Sfx.BossSlam);
        }

        void OnDisable()
        {
            routine = null;
            CleanUp();
        }

        void OnDestroy()
        {
            if (lanes != null) Destroy(lanes.gameObject);
            if (tongue != null) Destroy(tongue.gameObject);
        }
    }
}
