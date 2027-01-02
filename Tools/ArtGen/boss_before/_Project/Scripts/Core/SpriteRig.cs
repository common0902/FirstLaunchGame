using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 캐릭터 비주얼 골격. Animator가 움직이는 노드와 코드가 다루는 노드를 분리한다.
    ///   Body   : 코드 담당 (크기, 좌우 반전, 휩쓸림 회전). Animator 컴포넌트가 붙는다. 원점은 발밑
    ///   Motion : 애니메이션 레이어 0 (대기·걷기·이동·사망)
    ///   React  : 애니메이션 레이어 1 (공격·피격). 노드가 달라서 맞아도 걷기가 끊기지 않는다
    ///   Visual : 스프라이트. 그림을 바꿔도 클립은 그대로 쓸 수 있다
    /// Body의 크기가 캐릭터 폭이므로 클립 안의 위치 1 = 캐릭터 폭 1배.
    /// </summary>
    public class SpriteRig
    {
        public static readonly int MoveState = Animator.StringToHash("Move");
        public static readonly int DieState = Animator.StringToHash("Die");
        static readonly int MovingParam = Animator.StringToHash("Moving");
        static readonly int MoveSpeedParam = Animator.StringToHash("MoveSpeed");
        static readonly int HitParam = Animator.StringToHash("Hit");
        static readonly int CastParam = Animator.StringToHash("Cast");
        static readonly int DieParam = Animator.StringToHash("Die");

        /// <summary>그림에서 발(그림자 중심)이 중심보다 아래에 있는 비율</summary>
        const float FootRatio = 0.4f;
        /// <summary>그림자 폭 (캐릭터 폭 대비)</summary>
        const float ShadowRatio = 0.78f;

        public readonly SpriteRenderer Renderer;
        public readonly Animator Animator;
        public bool FacingLeft { get; private set; }

        readonly Transform body, visual;
        readonly SpriteRenderer shadow;
        float width = 1f;
        float moveSpeed = 1f;
        bool hasController;
        Sprite[] frames;
        Sprite held;
        float footY;
        float frameTime = 0.15f, framePhase;
        int shownFrame = -1;

        public SpriteRig(Transform parent, int order)
        {
            // 그림자는 몸과 따로 두어, 뛰거나 기울어도 바닥에 그대로 있다
            shadow = Gfx.NewSprite("Shadow", parent, GameManager.Db != null ? GameManager.Db.shadow : null, Gfx.OrderShadow, Color.white);
            body = new GameObject("Body").transform;
            body.SetParent(parent, false);
            var motion = new GameObject("Motion").transform;
            motion.SetParent(body, false);
            var react = new GameObject("React").transform;
            react.SetParent(motion, false);
            Renderer = Gfx.NewSprite("Visual", react, null, order, Color.white);
            visual = Renderer.transform;
            Animator = body.gameObject.AddComponent<Animator>();
            Animator.applyRootMotion = false;
        }

        public void Setup(Sprite sprite, float worldWidth, RuntimeAnimatorController controller)
        {
            Renderer.sprite = sprite;
            frames = null;
            held = null;
            shownFrame = -1;
            width = Mathf.Max(0.01f, worldWidth);
            float k = Gfx.ScaleForWidth(sprite, 1f);
            visual.localScale = Vector3.one * k;
            float foot = sprite != null ? sprite.bounds.size.y * k * FootRatio : FootRatio;
            visual.localPosition = new Vector3(0f, foot, 0f);
            footY = -foot * width;
            visual.localRotation = Quaternion.identity;
            body.localPosition = new Vector3(0f, footY, 0f);
            body.localRotation = Quaternion.identity;
            shadow.transform.localPosition = new Vector3(0f, -foot * width, 0f);
            SetShadow(1f);
            SetFacing(false);

            hasController = controller != null;
            if (Animator.runtimeAnimatorController != controller) Animator.runtimeAnimatorController = controller;
            Animator.enabled = hasController;
            moveSpeed = -1f;
            SetMoveSpeed(1f);
        }

        /// <summary>번갈아 보여 줄 그림을 정한다. 모두 같은 크기로 그린 그림이어야 한다.</summary>
        /// <param name="phase">시작 시점을 흩뜨리는 값(초). 같은 종류가 한꺼번에 똑같이 움직이지 않게 한다</param>
        public void SetFrames(Sprite[] sprites, float secondsPerFrame, float phase = 0f)
        {
            if (ReferenceEquals(frames, sprites)) return;
            frames = sprites != null && sprites.Length > 0 ? sprites : null;
            frameTime = Mathf.Max(0.02f, secondsPerFrame);
            framePhase = phase;
            shownFrame = -1;
            Animate(Time.time);
        }

        /// <summary>시간에 맞는 그림으로 바꾼다. 그림이 바뀔 때만 렌더러를 건드린다.</summary>
        public void Animate(float time)
        {
            if (frames == null || held != null) return;
            int i = (int)((time + framePhase) / frameTime) % frames.Length;
            if (i == shownFrame) return;
            shownFrame = i;
            Renderer.sprite = frames[i];
        }

        /// <summary>좌우 반전. 몸 전체를 뒤집으므로 기울이는 동작도 바라보는 쪽에 맞춰진다.</summary>
        public void SetFacing(bool left)
        {
            FacingLeft = left;
            body.localScale = new Vector3(left ? -width : width, width, 1f);
        }

        /// <summary>그림자 크기 (1 = 평소, 0 = 없음). 죽어 사라질 때 함께 줄인다.</summary>
        public void SetShadow(float amount)
        {
            shadow.enabled = amount > 0.01f && shadow.sprite != null;
            if (shadow.enabled) shadow.transform.localScale = Vector3.one * (Gfx.ScaleForWidth(shadow.sprite, width * ShadowRatio) * amount);
        }

        public void SetTilt(float degrees) => body.localRotation = Quaternion.Euler(0f, 0f, degrees);

        /// <summary>그림 한 장을 붙들어 둔다 (구르는 동안). null이면 다시 번갈아 보여 준다</summary>
        public void Hold(Sprite sprite)
        {
            held = sprite;
            shownFrame = -1;
            if (held != null) Renderer.sprite = held;
        }

        /// <summary>그림을 제 한가운데를 중심으로 돌린다 (구르기)</summary>
        public void SetSpin(float degrees) => visual.localRotation = Quaternion.Euler(0f, 0f, degrees);

        /// <summary>몸만 땅에서 띄운다. 그림자는 바닥에 남아 작아진다 (도약)</summary>
        public void SetLift(float height)
        {
            body.localPosition = new Vector3(0f, footY + height, 0f);
            SetShadow(1f - Mathf.Clamp01(height * 0.16f));
        }

        public void SetMoving(bool moving)
        {
            if (hasController) Animator.SetBool(MovingParam, moving);
        }

        /// <summary>걷기·이동 클립의 재생 배속</summary>
        public void SetMoveSpeed(float multiplier)
        {
            if (!hasController || Mathf.Abs(multiplier - moveSpeed) < 0.03f) return;
            moveSpeed = multiplier;
            Animator.SetFloat(MoveSpeedParam, multiplier);
        }

        public void Hit() { if (hasController) Animator.SetTrigger(HitParam); }
        public void Cast() { if (hasController) Animator.SetTrigger(CastParam); }
        public void Die() { if (hasController) Animator.SetTrigger(DieParam); }

        /// <summary>레이어 0의 상태를 바로 재생한다 (적의 이동 시작 시점을 흩뜨리거나, 사망 모션 재생용)</summary>
        public void Play(int state, float normalizedTime)
        {
            if (hasController) Animator.Play(state, 0, normalizedTime);
        }
    }
}
