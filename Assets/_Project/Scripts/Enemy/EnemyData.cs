using UnityEngine;

namespace ElementMage
{
    /// <summary>번갈아 보여 주는 그림 묶음 (날갯짓·걸음·눈 깜빡임)</summary>
    [System.Serializable]
    public class SpriteSet
    {
        public Sprite[] frames;
    }

    /// <summary>보스 공격의 종류 (BossController)</summary>
    public enum BossAttack
    {
        [InspectorName("돌진")] Dash,
        [InspectorName("용암 분출")] Eruption,
        [InspectorName("부채꼴 쏟아 내기")] Volley,
        [InspectorName("땅울림")] Quake,
        [InspectorName("도약")] Leap,
        [InspectorName("뿌리")] Roots,
        [InspectorName("뿔 휘두르기")] Sweep,
        [InspectorName("가시 행렬")] March,
        [InspectorName("사방 불덩이")] Nova,
        [InspectorName("급강하")] Swoop,
        [InspectorName("회오리")] Gust,
        [InspectorName("구르기")] Roll,
        [InspectorName("낙석")] Rockfall,
        [InspectorName("혀")] Tongue,
    }

    /// <summary>일반 몬스터의 특기 (EnemyTraits)</summary>
    public enum EnemyTrait
    {
        [InspectorName("없음")] None,
        [InspectorName("구르기")] Roll,
        [InspectorName("덮치기")] Pounce,
        [InspectorName("쏘기")] Shoot,
        [InspectorName("갈라지기")] Split,
        [InspectorName("터지기")] Burst,
        [InspectorName("맴돌기")] Orbit,
        [InspectorName("숨기")] Hide,
    }

    /// <summary>한 속성의 맵에서 보여 줄 모습 한 벌</summary>
    [System.Serializable]
    public class ElementLook
    {
        public Element element;
        public SpriteSet[] looks;
        [Tooltip("특기를 쓰는 동안의 그림 (구르는 밤송이, 부푼 봉숭이, 숨은 달팽이). 없으면 비운다")] public Sprite act;
    }

    [CreateAssetMenu(menuName = "ElementMage/Enemy Data", fileName = "EnemyData")]
    public class EnemyData : ScriptableObject
    {
        public string displayName;
        public Sprite sprite;
        [Tooltip("생김새 묶음. 여러 개면 태어날 때 하나를 골라 쓴다. 비우면 위 그림 한 장만 쓴다")]
        public SpriteSet[] looks;
        [Tooltip("생김새 그림 한 장을 보여 주는 시간(초)")]
        public float frameTime = 0.15f;
        [Tooltip("맵의 속성별 모습. 목록에 없는 속성의 맵에서는 위의 looks를 쓴다")]
        public ElementLook[] elementLooks;
        [Tooltip("이동(Move)·피격(Hit)·사망(Die) 상태를 가진 Animator Controller. 비우면 움직임 없이 그림만 나온다")]
        public RuntimeAnimatorController animator;
        [Tooltip("보스 전용: 부위로 나뉜 몸과 그 동작. 있으면 위의 그림과 Animator 대신 이것을 쓴다")]
        public BossRigData rig;
        public Color tint = Color.white;
        public float maxHp = 10f;
        public float moveSpeed = 1.6f;
        public float contactDamage = 8f;
        [Tooltip("충돌 반지름 (월드 단위)")]
        public float radius = 0.4f;
        [Tooltip("스프라이트 표시 폭 (월드 단위)")]
        public float visualWidth = 1f;
        [Tooltip("처치 즉시 경험치의 기준값 (실제 지급 = xp × GameConfig.killXpRatio)")]
        public int xp = 1;
        [Tooltip("처치 시 경험치 오브가 떨어질 확률")]
        [Range(0f, 1f)] public float orbDropChance = 0.35f;
        [Tooltip("떨어뜨릴 수 있는 가장 큰 보석 (0 = 작은 것만, 1 = 중간까지, 2 = 큰 것까지). 나오기 시작하는 시각은 GameConfig")]
        [Range(0, 2)] public int orbTier;
        public bool isBoss;
        [Tooltip("정예: 발밑에 금빛 고리와 체력 막대가 붙고, 잘 밀리지 않으며, 죽으면 보물상자를 떨어뜨린다")]
        public bool isElite;
        [Tooltip("보스 전용: 쓰는 공격. 처음에는 이 순서대로, 그다음부터는 섞어서 쓴다. 비우면 돌진만 한다 (수치는 GameConfig의 '보스 공격')")]
        public BossAttack[] attacks;
        [Tooltip("보스와 달해파리가 쏘는 것의 그림")]
        public Sprite shot;

        [Header("특기 (일반 몬스터)")]
        public EnemyTrait trait;
        [Tooltip("특기를 쓰는 동안의 그림 (구르는 밤송이)")]
        public Sprite act;
        [Tooltip("플레이어가 이 거리 안에 들어오면 특기를 쓴다")]
        public float traitRange = 5f;
        [Tooltip("쓰기 전에 몸을 떨며 알리는 시간")]
        public float traitWindup = 0.5f;
        [Tooltip("구르는·덮치는·쏘는 속도")]
        public float traitSpeed = 6f;
        [Tooltip("구르거나 덮치는 시간. 맴돌기는 안으로 파고들기까지, 숨기는 껍데기 속에 있는 시간")]
        public float traitDuration = 0.8f;
        [Tooltip("다시 쓰기까지의 시간")]
        public float traitCooldown = 3.5f;
        [Tooltip("쏜 것에 맞거나 터지는 데 휩쓸렸을 때의 피해")]
        public float traitDamage = 6f;
        [Tooltip("터지는 반경")]
        public float traitArea = 1.7f;
        [Tooltip("죽을 때 갈라져 나오는 몬스터")]
        public EnemyData splitInto;
        public int splitCount = 2;
        [Tooltip("한자리에서 함께 나오는 수. 몬스터 총수는 늘지 않는다")]
        public int packSize = 1;

        /// <summary>그 속성의 맵에서 보여 줄 모습</summary>
        public SpriteSet[] LooksOf(Element element)
        {
            if (elementLooks != null)
                for (int i = 0; i < elementLooks.Length; i++)
                    if (elementLooks[i].element == element && elementLooks[i].looks != null && elementLooks[i].looks.Length > 0) return elementLooks[i].looks;
            return looks;
        }

        /// <summary>그 속성의 맵에서 특기를 쓸 때의 그림</summary>
        public Sprite ActSpriteOf(Element element)
        {
            if (elementLooks != null)
                for (int i = 0; i < elementLooks.Length; i++)
                    if (elementLooks[i].element == element && elementLooks[i].act != null) return elementLooks[i].act;
            return act;
        }

        /// <summary>그 속성의 맵에서 쓰는 대표 그림 (보스 체력 막대의 얼굴)</summary>
        public Sprite FaceOf(Element element)
        {
            SpriteSet[] set = LooksOf(element);
            if (set == null || ReferenceEquals(set, looks) || set[0].frames.Length == 0) return sprite;
            return set[0].frames[Mathf.Min(1, set[0].frames.Length - 1)];   // 걷는 그림의 두 번째 장이 바로 선 자세다
        }
    }
}
