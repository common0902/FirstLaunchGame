using UnityEngine;

namespace ElementMage
{
    /// <summary>번갈아 보여 주는 그림 묶음 (날갯짓·걸음·눈 깜빡임)</summary>
    [System.Serializable]
    public class SpriteSet
    {
        public Sprite[] frames;
    }

    /// <summary>한 속성의 맵에서 보여 줄 모습 한 벌</summary>
    [System.Serializable]
    public class ElementLook
    {
        public Element element;
        public SpriteSet[] looks;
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
        public bool isBoss;
        [Tooltip("정예: 발밑에 금빛 고리와 체력 막대가 붙고, 잘 밀리지 않으며, 죽으면 보물상자를 떨어뜨린다")]
        public bool isElite;
        [Tooltip("보스 전용: 돌진과 번갈아 용암 덩이를 쏘아 올린다 (수치는 GameConfig의 '용암 분출')")]
        public bool erupts;

        /// <summary>그 속성의 맵에서 보여 줄 모습</summary>
        public SpriteSet[] LooksOf(Element element)
        {
            if (elementLooks != null)
                for (int i = 0; i < elementLooks.Length; i++)
                    if (elementLooks[i].element == element && elementLooks[i].looks != null && elementLooks[i].looks.Length > 0) return elementLooks[i].looks;
            return looks;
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
