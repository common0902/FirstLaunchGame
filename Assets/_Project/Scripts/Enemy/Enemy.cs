using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 적 한 마리. 추적 이동, 체력, 외부 힘 누적(2-3), 상태이상(2-4)을 가진다.
    /// 보스도 이 스크립트를 그대로 쓰고 수치만 다르다.
    /// Update/FixedUpdate는 EnemySpawner가 한꺼번에 호출한다.
    /// </summary>
    public class Enemy : Pooled
    {
        public static readonly List<Enemy> Active = new List<Enemy>(256);
        static readonly Dictionary<Collider2D, Enemy> byCollider = new Dictionary<Collider2D, Enemy>(256);
        static int uidCounter;

        /// <summary>이 적 위에 마지막으로 뜬 피해 숫자 (DamagePopup 전용)</summary>
        internal DamagePopup Popup;

        public static Enemy FromCollider(Collider2D c)
        {
            return byCollider.TryGetValue(c, out Enemy e) ? e : null;
        }

        public static void ResetStatics()
        {
            Active.Clear();
            byCollider.Clear();
        }

        public EnemyData Data { get; private set; }
        /// <summary>스폰될 때마다 새로 받는 번호. 풀 재사용 시 이전 개체와 구분하는 데 쓴다.</summary>
        public int Uid { get; private set; }
        public float Hp { get; private set; }
        public float MaxHp { get; private set; }
        public bool IsBoss { get; private set; }
        /// <summary>정예: 잘 밀리지 않고, 죽으면 보물상자를 떨어뜨린다</summary>
        public bool IsElite { get; private set; }
        public bool IsDead { get; private set; }
        public float Radius { get; private set; }
        public Vector2 Position => rb.position;
        /// <summary>보이는 폭. 같은 종류라도 조금씩 다르다 (판정은 Radius 그대로)</summary>
        public float LookWidth { get; private set; }

        /// <summary>타고난 속성 (맵의 속성). 같은 원소로 맞으면 덜 아프고, 다른 원소로 맞으면 바로 반응이 일어난다</summary>
        public Element Innate { get; private set; }
        float innateReadyTime;
        /// <summary>타고난 속성이 지금 원소 반응에 쓰일 수 있는지</summary>
        public bool InnateReady => Innate != Element.None && Time.time >= innateReadyTime;
        /// <summary>반응에 쓰였거나 휩쓸린 뒤: 잠시 동안 타고난 속성으로는 반응하지 않는다</summary>
        internal void RestInnate(float seconds) => innateReadyTime = Time.time + seconds;

        /// <summary>참이면 플레이어 쪽으로 저절로 몸을 돌리지 않는다 (공격하는 중의 보스)</summary>
        public bool LockFacing;
        bool hidden;
        /// <summary>하늘로 사라진 동안: 보이지 않고 맞지도 않는다</summary>
        public bool Hidden
        {
            get => hidden;
            set
            {
                if (hidden == value) return;
                hidden = value;
                rig.Show(!value);
            }
        }
        /// <summary>발밑의 위치 (보이는 그림 기준)</summary>
        public Vector2 Foot => Position + new Vector2(0f, rig.FootY);
        /// <summary>이 보스가 땅에서 솟게 하는 것</summary>
        public Sprite Spike
        {
            get
            {
                BossRigData.Look look = Data.rig != null ? Data.rig.LookOf(Innate) : null;
                return look != null && look.spike != null ? look.spike : GameManager.Db.rootSpike;
            }
        }

        /// <summary>값이 있으면 자체 추적 이동 대신 이 속도를 쓴다 (보스 돌진용)</summary>
        public Vector2? MoveOverride;
        public float ContactDamageMultiplier = 1f;
        /// <summary>스스로 걷는 빠르기에 곱하는 값 (보스가 멀어진 플레이어를 쫓을 때)</summary>
        public float Hurry = 1f;
        /// <summary>받는 피해에 곱하는 값 (껍데기에 숨은 달팽이)</summary>
        public float Guard = 1f;

        // 상태이상
        public float BurnTimer { get; private set; }
        public float WetTimer { get; private set; }
        public float SeedTimer { get; private set; }
        public float NextReactionTime;
        float burnTickTimer;

        // 속박(풀): 이 시간 동안 스스로 걷지 못한다. 외부 힘(파도·분출 등)으로는 밀린다. 보스는 감속만.
        float rootTimer;
        public bool IsRooted => rootTimer > 0f;
        // 감속(가시밭 등): 남은 시간 동안 자체 이동 속도에 (1 - slowAmount)를 곱한다
        float slowTimer, slowAmount;
        SpriteRenderer rootSr;
        // 씨앗이 심어진 적 머리 위의 새싹 표시
        SpriteRenderer seedSr;
        EliteMark mark;
        EnemyTraits traits;

        Rigidbody2D rb;
        CircleCollider2D col;
        SpriteRenderer sr;
        SpriteRig rig;
        float flashTimer, flashRest;
        Material normalMaterial, currentMaterial;

        // 휩쓸림: 이 시간 동안 자체 이동을 멈추고 외부 힘으로만 움직인다 (파도)
        float sweptTimer;
        public bool IsSwept => sweptTimer > 0f;

        // 외부 힘
        Vector2 continuousForce;
        Vector2 impulse;
        float impulseTimer;

        protected override void OnCreated()
        {
            rb = gameObject.AddComponent<Rigidbody2D>();
            rb.gravityScale = 0f;
            rb.freezeRotation = true;
            rb.linearDamping = 0f;
            rb.interpolation = RigidbodyInterpolation2D.Interpolate;
            col = gameObject.AddComponent<CircleCollider2D>();
            rig = new SpriteRig(transform, Gfx.OrderEnemy);
            // 화면 밖의 적은 애니메이션 계산을 건너뛴다
            rig.Animator.cullingMode = AnimatorCullingMode.CullCompletely;
            sr = rig.Renderer;
            traits = new EnemyTraits(this, rig);
            normalMaterial = currentMaterial = sr.sharedMaterial;
            rootSr = Gfx.NewSprite("Roots", transform, null, Gfx.OrderEnemy + 2, Color.white);
            rootSr.gameObject.SetActive(false);
            seedSr = Gfx.NewSprite("Seed", transform, null, Gfx.OrderEnemy + 3, Color.white);
            seedSr.gameObject.SetActive(false);
            byCollider[col] = this;
        }

        public static Enemy Spawn(EnemyData data, Vector2 pos, float hpMultiplier)
        {
            Enemy e = Pool<Enemy>.Get();
            e.Init(data, pos, hpMultiplier);
            return e;
        }

        void Init(EnemyData data, Vector2 pos, float hpMultiplier)
        {
            Data = data;
            Uid = ++uidCounter;
            IsBoss = data.isBoss;
            IsElite = data.isElite;
            IsDead = false;
            MaxHp = data.maxHp * hpMultiplier;
            Hp = MaxHp;
            Radius = data.radius;
            MoveOverride = null;
            ContactDamageMultiplier = 1f;
            LockFacing = false;
            Hurry = 1f;
            Guard = 1f;
            BurnTimer = 0f;
            WetTimer = 0f;
            SeedTimer = 0f;
            NextReactionTime = 0f;
            Innate = GameManager.I.StageElement;
            innateReadyTime = 0f;
            burnTickTimer = 0f;
            rootTimer = 0f;
            slowTimer = 0f;
            slowAmount = 0f;
            rootSr.gameObject.SetActive(false);
            seedSr.gameObject.SetActive(false);
            continuousForce = Vector2.zero;
            impulse = Vector2.zero;
            impulseTimer = 0f;
            sweptTimer = 0f;
            flashTimer = 0f;
            flashRest = 0f;
            SetMaterial(normalMaterial);

            transform.position = pos;
            rb.position = pos;
            rb.linearVelocity = Vector2.zero;
            rb.mass = IsBoss ? 200f : IsElite ? 12f : 1f;
            col.radius = Radius;

            LookWidth = data.visualWidth * (IsBoss || IsElite ? 1f : Random.Range(0.9f, 1.12f));
            if (data.rig != null) rig.Setup(data.rig, Innate, LookWidth);
            else rig.Setup(data.sprite, LookWidth, data.animator);
            hidden = false;
            rig.Show(true);
            // 보스는 화면 밖에서도 동작이 이어져야 한다 (급강하·등장)
            rig.Animator.cullingMode = IsBoss ? AnimatorCullingMode.AlwaysAnimate : AnimatorCullingMode.CullCompletely;
            // 같은 종류의 적이 한꺼번에 똑같이 움직이지 않도록 시작 시점을 흩뜨린다
            rig.Play(SpriteRig.MoveState, Random.value);
            // 같은 종류라도 생김새가 여러 가지면 번갈아 태어난다
            SpriteSet[] looks = data.rig != null ? null : data.LooksOf(Innate);
            if (looks != null && looks.Length > 0)
                rig.SetFrames(looks[Uid % looks.Length].frames, data.frameTime, Random.value * 4f);
            rig.SetColor(data.tint);
            rig.SetOrder(IsBoss || IsElite ? Gfx.OrderEnemy + 1 : Gfx.OrderEnemy);
            traits.Begin();
            if (IsElite)
            {
                if (mark == null) mark = EliteMark.Create(transform);
                mark.Show(Radius * 2.7f, LookWidth);
            }
            else if (mark != null) mark.Hide();

            if (!byCollider.ContainsKey(col)) byCollider[col] = this;
            Active.Add(this);
        }

        // ---------- 외부 힘 (스킬은 이 두 함수만 호출한다) ----------

        /// <summary>지속형 힘. 스킬의 FixedUpdate에서 매 물리 프레임 호출한다.</summary>
        public void AddContinuousForce(Vector2 force)
        {
            continuousForce += force;
        }

        /// <summary>순간형 힘. duration 동안 이 힘만 적용된다. 보스는 무시한다.</summary>
        public void ApplyImpulse(Vector2 force, float duration)
        {
            if (IsBoss) return;
            impulse = force;
            impulseTimer = duration;
        }

        /// <summary>
        /// 휩쓸림: duration 동안 스스로 걷지 못한다. 무게·속도와 무관하게 외부 힘으로만 움직인다.
        /// 보스는 휩쓸리지 않는다. 스킬은 붙잡고 있는 동안 매 물리 프레임 짧게 갱신한다.
        /// </summary>
        public void SetSwept(float duration)
        {
            if (IsBoss || IsElite) return;
            sweptTimer = Mathf.Max(sweptTimer, duration);
        }

        /// <summary>
        /// 속박: duration 동안 스스로 걷지 못한다 (보스는 cfg.bossRootSlow만큼 감속).
        /// 외부 힘은 그대로 받으므로 묶인 적도 파도·분출에는 밀린다 (2-3 규칙 유지).
        /// </summary>
        public void SetRooted(float duration)
        {
            if (IsElite) duration *= GameManager.Config.eliteRootFactor;
            if (duration <= 0f) return;
            if (rootTimer <= 0f && !IsBoss && GameManager.Db.rootBind != null)
            {
                rootSr.sprite = GameManager.Db.rootBind;
                rootSr.transform.localScale = Vector3.one * Gfx.ScaleForWidth(rootSr.sprite, LookWidth * 1.25f);
                rootSr.transform.localPosition = new Vector3(0f, -LookWidth * 0.22f, 0f);
                rootSr.gameObject.SetActive(true);
            }
            rootTimer = Mathf.Max(rootTimer, duration);
        }

        /// <summary>감속: duration 동안 자체 이동 속도를 amount 비율만큼 줄인다 (더 강한 쪽을 유지)</summary>
        public void SetSlow(float amount, float duration)
        {
            if (amount <= 0f || duration <= 0f) return;
            if (slowTimer <= 0f || amount >= slowAmount) slowAmount = Mathf.Clamp01(amount);
            slowTimer = Mathf.Max(slowTimer, duration);
        }

        /// <summary>몸을 땅에서 띄운다 (보스의 도약). 판정은 바닥의 그림자 자리 그대로다</summary>
        public void Lift(float height)
        {
            rig.SetLift(height);
            rig.SetOrder(height > 0.05f ? Gfx.OrderPlayer + 4 : IsBoss || IsElite ? Gfx.OrderEnemy + 1 : Gfx.OrderEnemy);
        }

        /// <summary>보스의 동작을 재생한다 (부위로 나뉜 몸만)</summary>
        /// <param name="seconds">이 시간에 꼭 맞게 빠르기를 조절한다. 0이면 클립 그대로</param>
        public void Act(int state, float seconds = 0f, float from = 0f) => rig.Act(state, seconds, from);

        /// <summary>다시 걷는 동작으로 부드럽게 돌아간다</summary>
        public void Walk() => rig.Act(SpriteRig.MoveState, 0f, 0f, 0.2f);

        public void Face(bool left) => rig.SetFacing(left);

        static readonly Color HaltTint = new Color(0.62f, 0.76f, 0.95f);
        /// <summary>모래시계가 멈춰 세운 동안: 움직이지도 다치게 하지도 못한다. 보스에게는 통하지 않는다</summary>
        public bool Halted => !IsBoss && GameManager.I.Relics.Halting;

        /// <summary>그 자리에 멈춘다 (연출이 시작될 때 미끄러지지 않게)</summary>
        public void Halt() => rb.linearVelocity = Vector2.zero;

        // ---------- 갱신 ----------

        public void FixedTick(float dt, PlayerController player, GameConfig cfg)
        {
            if (IsDead) return;
            Vector2 pos = rb.position;
            Vector2 toPlayer = player.Position - pos;

            // 1) 자체 추적 이동 (젖음 감속은 여기에만 적용)
            Vector2 self;
            bool halted = Halted, overridden = MoveOverride.HasValue && !halted;
            if (halted)
            {
                self = Vector2.zero;
            }
            else if (overridden)
            {
                self = MoveOverride.Value;
            }
            else if (sweptTimer > 0f)
            {
                sweptTimer -= dt;
                self = Vector2.zero;
            }
            else
            {
                float speed = Data.moveSpeed * Hurry;
                if (WetTimer > 0f) speed *= 1f - cfg.wetSlow * (IsBoss ? cfg.bossWetSlowFactor : 1f);
                if (slowTimer > 0f) speed *= 1f - slowAmount * (IsBoss ? 0.5f : 1f);
                if (rootTimer > 0f) speed = IsBoss ? speed * (1f - cfg.bossRootSlow) : 0f;
                float dist = toPlayer.magnitude;
                if (Data.trait == EnemyTrait.Shoot && dist < Data.traitRange * 0.75f) speed *= 0.2f;   // 쏘는 적은 멀찍이서 맴돈다
                Vector2 dir = dist > 0.05f ? toPlayer / dist : Vector2.zero;
                if (Data.trait == EnemyTrait.Orbit && speed > 0f) dir = traits.Circle(dir, dist, dt);
                self = dir * speed;
            }
            if (rootTimer > 0f)
            {
                rootTimer -= dt;
                if (rootTimer <= 0f) rootSr.gameObject.SetActive(false);
            }
            if (slowTimer > 0f) slowTimer -= dt;
            // 느려지면 동작도 느려지고, 묶이면 제자리에서 꿈틀댄다
            rig.SetMoveSpeed(halted ? 0f : Mathf.Clamp(self.magnitude / Mathf.Max(0.1f, Data.moveSpeed), 0.35f, 1.8f));

            // 2) 외부 힘: 순간형이 걸려 있으면 그 힘만, 아니면 지속형 합계(상한 적용)
            Vector2 ext;
            if (impulseTimer > 0f && !IsBoss)
            {
                impulseTimer -= dt;
                ext = impulse;
            }
            else
            {
                ext = Vector2.ClampMagnitude(continuousForce, cfg.maxContinuousForce);
            }
            if (IsBoss) ext *= cfg.bossForceFactor;
            else if (IsElite) ext *= cfg.eliteForceFactor;
            continuousForce = Vector2.zero;

            // 3) 합산 후 전체 속도 상한 (보스 돌진은 상한 예외)
            Vector2 vel = self + ext;
            if (!overridden) vel = Vector2.ClampMagnitude(vel, cfg.maxEnemySpeed);
            rb.linearVelocity = vel;

            // 보스전 아레나 경계
            if (BossArena.Active != null)
            {
                Vector2 clamped = BossArena.Active.Clamp(pos, Radius);
                if (clamped != pos) rb.position = clamped;
            }

            // 접촉 피해
            float reach = Radius + cfg.playerRadius;
            if (ContactDamageMultiplier > 0f && !halted && !traits.Swelling && !GameManager.I.Relics.Drifting && toPlayer.sqrMagnitude <= reach * reach)
                player.Health.TakeDamage(Data.contactDamage * ContactDamageMultiplier * GameManager.I.StageDamageMul);
        }

        public void Tick(float dt, PlayerController player, GameDatabase db)
        {
            if (IsDead) return;
            GameConfig cfg = db.config;

            if (WetTimer > 0f) WetTimer -= dt;
            if (SeedTimer > 0f)
            {
                SeedTimer -= dt;
                // 새싹이 머리 위에서 살랑거리다 씨앗이 끝나면 사라진다
                if (SeedTimer <= 0f) seedSr.gameObject.SetActive(false);
                else seedSr.transform.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(Time.time * 6f + Uid) * 12f);
            }
            if (BurnTimer > 0f)
            {
                BurnTimer -= dt;
                burnTickTimer -= dt;
                if (burnTickTimer <= 0f)
                {
                    burnTickTimer += cfg.burnTickInterval;
                    // 화상 틱은 상태이상을 다시 걸지 않는다
                    DamageSystem.Deal(this, cfg.burnDps * cfg.burnTickInterval, Element.Fire, false);
                    if (IsDead) return;
                }
            }

            // 상태이상 색조 표시
            // 색을 곱하면 적이 어두워져 바닥에 묻히므로 전용 머티리얼로 색을 입힌다.
            // 겹치면 화상 > 젖음 > 씨앗 순으로 하나만 보여 준다 (씨앗은 머리 위 새싹으로도 알 수 있다)
            Material status = BurnTimer > 0f ? Vfx.Burn : WetTimer > 0f ? Vfx.Wet : SeedTimer > 0f ? Vfx.Seed : null;
            if ((IsBoss || IsElite) && status != null) status = Vfx.Soft(status);
            bool halted = Halted;
            rig.SetColor(halted ? Data.tint * HaltTint : Data.tint);

            if (halted) traits.Interrupt();
            else if (!traits.Acting && !LockFacing) rig.SetFacing(player.Position.x < rb.position.x);
            if (rootTimer <= 0f && !halted && sr.isVisible) rig.Animate(Time.time);
            // 휩쓸린 적은 물살에 뒤집히듯 흔들린다
            rig.SetTilt(sweptTimer > 0f ? Mathf.Sin(Time.time * 18f + Uid) * 22f : 0f);
            if (!halted) traits.Tick(dt, player);
            if (IsElite) mark.Tick(Hp / MaxHp);
            if (flashRest > 0f) flashRest -= dt;
            if (flashTimer > 0f) flashTimer -= dt;
            if (flashTimer <= 0f) SetMaterial(status != null ? status : normalMaterial);
        }

        // ---------- 피해·상태이상 (DamageSystem 전용) ----------

        /// <param name="feedback">피격 연출(흰색 번쩍임·눌림)을 낼지. 화상 틱 같은 잔피해는 false.</param>
        internal void ReceiveDamage(float amount, bool feedback = true)
        {
            Hp -= amount;
            if (!feedback) return;
            rig.Hit();
            // 연달아 맞아도 그림이 하얗게 덮여 있지 않도록, 한 번 번쩍인 뒤에는 잠깐 쉰다.
            // 보스는 몸집이 커서 하얀 덩어리로 보이므로 그림이 비치는 약한 번쩍임을 쓴다
            if (flashRest > 0f) return;
            Material flash = IsBoss || IsElite ? Vfx.SoftFlash : Vfx.Flash;
            if (flash != null)
            {
                flashTimer = 0.075f;
                flashRest = 0.2f;
                SetMaterial(flash);
            }
        }

        void SetMaterial(Material m)
        {
            if (ReferenceEquals(currentMaterial, m)) return;
            currentMaterial = m;
            rig.SetMaterial(m);
        }

        internal void SetBurn(float duration)
        {
            if (BurnTimer <= 0f) burnTickTimer = GameManager.Config.burnTickInterval;
            BurnTimer = duration;
        }

        internal void SetWet(float duration) => WetTimer = duration;

        internal void SetSeed(float duration)
        {
            if (SeedTimer <= 0f && GameManager.Db.sprout != null)
            {
                seedSr.sprite = GameManager.Db.sprout;
                seedSr.transform.localScale = Vector3.one * Gfx.ScaleForWidth(seedSr.sprite, Mathf.Clamp(LookWidth * 0.42f, 0.35f, 0.8f));
                seedSr.transform.localPosition = new Vector3(0f, LookWidth * (IsElite ? 0.14f : 0.55f), 0f);   // 정예는 뿔 사이에 돋는다
                seedSr.gameObject.SetActive(true);
            }
            SeedTimer = duration;
        }

        /// <summary>원소 반응이 일어날 때 재료가 된 상태이상만 지운다</summary>
        internal void ConsumeStatuses(bool burn, bool wet, bool seed)
        {
            if (burn) BurnTimer = 0f;
            if (wet) WetTimer = 0f;
            if (seed)
            {
                SeedTimer = 0f;
                seedSr.gameObject.SetActive(false);
            }
        }

        public void Teleport(Vector2 pos)
        {
            transform.position = pos;
            rb.position = pos;
        }

        /// <summary>처치 처리. dropXp가 false면 보상 없이 제거한다.</summary>
        public void Kill(bool dropXp)
        {
            if (IsDead) return;
            IsDead = true;
            Active.Remove(this);
            MoveOverride = null;
            traits.End();
            rootSr.gameObject.SetActive(false);
            seedSr.gameObject.SetActive(false);
            if (dropXp)
            {
                // 처치 즉시 경험치(아주 적은 기본 수입) + 확률로 보석
                float killXp = Data.xp * GameManager.Config.killXpRatio;
                if (killXp > 0f)
                {
                    XpOrb.XpFromKills += killXp;
                    GameManager.I.Player.Experience.AddXp(killXp);
                }
                if (IsElite)
                {
                    TreasureChest.Drop(Position);
                    XpOrb.DropFromElite(Position);
                }
                else XpOrb.DropFromKill(Position, Data);
                GameManager.I.Relics.OnKill(this);
                // 씨앗이 심어진 채 죽으면 잠시 뒤 새싹이 터진다
                if (SeedTimer > 0f) Sprout.Spawn(Position);
                Fx.Puff(Position, LookWidth * 1.5f, new Color(1f, 0.97f, 0.86f));
                Vfx.Death(Position, LookWidth);
                EnemyCorpse.Spawn(Data, sr.sprite, Innate, Position, LookWidth, rig.FacingLeft);
                if (Data.trait == EnemyTrait.Split && Data.splitInto != null) GameManager.I.Spawner.QueueSplit(this);
                if (Data.trait == EnemyTrait.Burst) GameManager.I.Spawner.QueueBurst(this);
                Juice.Shake(IsBoss ? 0.9f : IsElite ? 0.45f : 0.035f);
                if (IsElite) Juice.HitStop(0.09f);   // 정예를 쓰러뜨리는 손맛
                Sound.Play(IsBoss || IsElite ? Sfx.BossDie : Sfx.Pop);
            }
            gameObject.SetActive(false);
            GameManager.I.Spawner.QueueRelease(this);
            GameManager.I.OnEnemyKilled(this, dropXp);
        }
    }
}
