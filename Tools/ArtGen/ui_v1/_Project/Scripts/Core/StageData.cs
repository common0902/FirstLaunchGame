using UnityEngine;

namespace ElementMage
{
    /// <summary>스테이지 한 개. 같은 적·같은 규칙에 배율과 바닥 그림만 다르다 (임시 테스트 값).</summary>
    [CreateAssetMenu(menuName = "ElementMage/Stage Data", fileName = "StageData")]
    public class StageData : ScriptableObject
    {
        public string displayName;
        [TextArea] public string description;
        [Tooltip("바닥 타일에 곱하는 색")]
        public Color groundTint = Color.white;
        [Tooltip("이 스테이지의 바닥 타일. 비어 있으면 공용 바닥을 쓴다")]
        public Sprite ground;
        [Tooltip("로비에 보여 주는 풍경 그림")]
        public Sprite preview;
        [Tooltip("바닥에 흩어 놓는 장식 (충돌 없음)")]
        public Sprite[] props;
        public float enemyHpMultiplier = 1f;
        public float enemyDamageMultiplier = 1f;
        [Tooltip("1보다 크면 적이 더 자주 나온다")]
        public float spawnRateMultiplier = 1f;
    }
}
