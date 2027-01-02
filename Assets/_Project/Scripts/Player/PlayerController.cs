using UnityEngine;
using UnityEngine.InputSystem;

namespace ElementMage
{
    /// <summary>
    /// 플레이어 이동. 가상 조이스틱 입력을 쓰고, 에디터·PC에서는 키보드 WASD/방향키도 받는다.
    /// 플레이어는 콜라이더가 없으며 적과의 접촉은 거리 계산으로 판정한다.
    /// </summary>
    public class PlayerController : MonoBehaviour
    {
        public PlayerHealth Health { get; private set; }
        public PlayerExperience Experience { get; private set; }
        public SkillManager Skills { get; private set; }

        public Vector2 Position { get; private set; }
        /// <summary>마지막으로 이동한 방향 (정지해도 유지)</summary>
        public Vector2 Facing { get; private set; } = Vector2.up;
        /// <summary>이번 프레임의 이동 입력 방향. 정지 중이면 (0,0)</summary>
        public Vector2 MoveDir { get; private set; }

        /// <summary>자동 플레이 테스트용 입력. 값이 있으면 조이스틱 대신 사용한다.</summary>
        public Vector2? DebugMoveInput;

        GameManager gm;
        Transform tr;
        float speedBoost = 1f;
        SpriteRig rig;
        float nextCastAnim;
        HeroLook look;
        SpriteRenderer lamp, halo;

        public void Init(GameManager manager)
        {
            gm = manager;
            tr = transform;
            GameDatabase db = gm.Database;
            rig = new SpriteRig(tr, Gfx.OrderPlayer);
            // 보이는 크기만 키운 값. 맞는 판정은 GameConfig.playerRadius를 따른다
            rig.Setup(db.player, 1.95f, db.playerAnimator);

            // 머리의 불빛이 발밑 땅을 은은하게 비춘다
            lamp = Gfx.NewSprite("Lamp", tr, db.softCircle, Gfx.OrderLight, Color.clear);
            lamp.transform.localPosition = new Vector3(0f, -0.35f, 0f);
            Gfx.SetDiameter(lamp.transform, db.softCircle, 7.4f);
            // 머리 둘레에 번지는 빛
            halo = Gfx.NewGlow("Halo", tr, db.softCircle, Gfx.OrderPlayer - 1, Color.clear);
            halo.transform.localPosition = new Vector3(0f, 0.42f, 0f);
            SetLook(gm.SlotA);

            Health = gameObject.AddComponent<PlayerHealth>();
            Health.Init(gm, rig.Renderer);
            PlayerBar.Create(tr, gm);
            Experience = gameObject.AddComponent<PlayerExperience>();
            Experience.Init(gm);
            Skills = gameObject.AddComponent<SkillManager>();
            Skills.Init(gm, this);
            Position = tr.position;
        }

        /// <summary>첫 번째로 고른 원소에 맞춰 머리 모양과 불빛을 바꾼다 (보기만 바뀐다)</summary>
        public void SetLook(Element element)
        {
            look = gm.Database.LookOf(element);
            if (look == null) return;
            rig.SetFrames(look.idle, IdleFrame);
            lamp.color = Gfx.WithAlpha(look.light, 0.5f);
            Flicker();
        }

        /// <summary>등불처럼 머리의 빛이 천천히 일렁인다</summary>
        void Flicker()
        {
            if (look == null) return;
            float k = 1f + 0.05f * Mathf.Sin(Time.time * 3.1f) + 0.03f * Mathf.Sin(Time.time * 7.7f);
            Gfx.SetDiameter(halo.transform, gm.Database.softCircle, 2.7f * k);
            halo.color = Gfx.WithAlpha(look.light, 0.5f * k);
        }

        const float IdleFrame = 0.34f, WalkFrame = 0.15f;

        /// <summary>
        /// 이동속도 배율 요청 (현재 사용처 없음: 격류 가속은 파도로 재기획하며 제거). 같은 프레임에 여러 번 들어오면 가장 큰 값만 쓴다.
        /// </summary>
        public void RequestSpeedBoost(float multiplier)
        {
            if (multiplier > speedBoost) speedBoost = multiplier;
        }

        void Update()
        {
            if (gm == null || gm.State != GameState.Playing) { MoveDir = Vector2.zero; return; }

            Vector2 input = ReadInput();
            if (input.sqrMagnitude > 1f) input.Normalize();
            MoveDir = input.sqrMagnitude > 0.0004f ? input.normalized : Vector2.zero;
            if (MoveDir != Vector2.zero) Facing = MoveDir;

            float speed = gm.ConfigAsset.playerMoveSpeed * Skills.MoveSpeedMul * speedBoost * gm.Relics.SpeedMul;
            speedBoost = 1f;
            Flicker();

            Vector2 pos = Position + input * (speed * Time.deltaTime);
            if (BossArena.Active != null) pos = BossArena.Active.Clamp(pos, gm.ConfigAsset.playerRadius);
            Position = pos;
            tr.position = pos;

            // 비주얼: 좌우 반전과 Animator 상태만 넘긴다. 실제 움직임은 애니메이션 클립에 있다
            if (Mathf.Abs(input.x) > 0.05f) rig.SetFacing(input.x < 0f);
            rig.SetMoving(MoveDir != Vector2.zero);
            if (look != null)
            {
                if (MoveDir != Vector2.zero) rig.SetFrames(look.walk, WalkFrame);
                else rig.SetFrames(look.idle, IdleFrame);
                rig.Animate(Time.time);
            }
            if (MoveDir != Vector2.zero)
                rig.SetMoveSpeed(Mathf.Clamp(input.magnitude * speed / Mathf.Max(0.1f, gm.ConfigAsset.playerMoveSpeed), 0.5f, 1.8f));
        }

        /// <summary>스킬을 쓸 때의 몸짓. 스킬이 여러 개라 너무 잦아지지 않게 간격을 둔다.</summary>
        public void PlayCast()
        {
            if (Time.time < nextCastAnim) return;
            nextCastAnim = Time.time + 0.35f;
            rig.Cast();
        }

        public void PlayHit() => rig.Hit();

        public void PlayDie()
        {
            // 죽으면 곧바로 결과 화면이 떠 시간이 멈추므로 실제 시간으로 재생한다
            rig.Animator.updateMode = AnimatorUpdateMode.UnscaledTime;
            // 멈춘 스킬 이펙트에 가려지지 않게 앞으로 꺼낸다
            rig.Renderer.sortingOrder = Gfx.OrderFx + 5;
            rig.Die();
        }

        Vector2 ReadInput()
        {
            if (DebugMoveInput.HasValue) return DebugMoveInput.Value;

            Vector2 input = gm.Joystick != null ? gm.Joystick.Direction : Vector2.zero;
            Keyboard kb = Keyboard.current;
            if (kb != null && input.sqrMagnitude < 0.0004f)
            {
                float x = 0f, y = 0f;
                if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) x -= 1f;
                if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) x += 1f;
                if (kb.sKey.isPressed || kb.downArrowKey.isPressed) y -= 1f;
                if (kb.wKey.isPressed || kb.upArrowKey.isPressed) y += 1f;
                input = new Vector2(x, y);
            }
            return input;
        }
    }
}
