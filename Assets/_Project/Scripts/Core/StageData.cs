using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>스테이지 한 개. 같은 적·같은 규칙에 배율과 바닥 그림만 다르다 (임시 테스트 값).</summary>
    [CreateAssetMenu(menuName = "ElementMage/Stage Data", fileName = "StageData")]
    public class StageData : ScriptableObject
    {
        /// <summary>한 챕터에 들어가는 스테이지 수. 목록(GameDatabase의 stages)을 앞에서부터 이만큼씩 끊는다</summary>
        public const int PerChapter = 4;

        public string displayName;
        [TextArea] public string description;
        [Tooltip("맵의 종류 (숲·늪·폐허·협곡). 챕터가 달라도 같은 맵이면 같은 이름이다")]
        public string region;
        [Tooltip("바닥 타일에 곱하는 색")]
        public Color groundTint = Color.white;
        [Tooltip("바닥 타일. 가장자리가 서로 맞는 그림 여러 장을 섞어 깔아 반복 무늬가 보이지 않게 한다. 비어 있으면 공용 바닥을 쓴다")]
        public Sprite[] grounds;
        [Header("시간대 (바닥과 길을 물들인다)")]
        [Tooltip("어두운 부분의 색")]
        public Color gradeDark = Color.black;
        [Tooltip("밝은 부분의 색")]
        public Color gradeLight = Color.white;
        [Tooltip("물들이는 세기. 0이면 그림 그대로")]
        [Range(0f, 1f)] public float grade;
        [Tooltip("밤하늘처럼 어두운 풍경: 로비의 제목과 글자를 밝은 색으로 바꾼다")]
        public bool night;
        [Header("로비")]
        [Tooltip("로비 전체에 까는 세로 풍경 그림")]
        public Sprite preview;
        [Tooltip("로비 그림 위에 떠다니는 빛 알갱이의 색")]
        public Color moteColor = new Color(1f, 0.93f, 0.55f);
        [Tooltip("알갱이가 떠오르는 속도. 음수면 눈처럼 내린다")]
        public float moteSpeed = 1f;
        [Tooltip("바닥에 흩어 놓는 장식 (충돌 없음)")]
        public Sprite[] props;
        [Tooltip("굽이치는 길(숲길·물길·돌길) 그림. 위아래가 이어지는 그림이어야 한다. 비우면 길이 없다")]
        public Sprite path;
        [Tooltip("길 위에만 놓는 장식 (연잎 등)")]
        public Sprite[] pathProps;
        [Header("속성과 몬스터")]
        [Tooltip("이 맵의 속성. 몬스터가 모두 이 속성을 타고나고(같은 원소 피해 감소, 다른 원소에 바로 반응), 이기면 이 원소가 잘 나온다. None이면 몬스터에 속성이 없고 세 원소가 고르게 나온다")]
        public Element element = Element.None;
        [Tooltip("이 맵에만 더 나오는 몬스터. 공용 시간표(GameDatabase의 spawnTable)와 함께 뽑는다")]
        public List<SpawnEntry> extraSpawns = new List<SpawnEntry>();
        [Tooltip("이 맵의 보스. 비우면 공용 보스(GameDatabase의 boss)가 나온다")]
        public EnemyData boss;
        [Header("보상")]
        [Tooltip("이겼을 때 받는 장비의 등급 확률")]
        public GradeOdds equipmentOdds = new GradeOdds(0.9f, 0.1f, 0f, 0f, 0f);
        [Header("난이도")]
        public float enemyHpMultiplier = 1f;
        public float enemyDamageMultiplier = 1f;
        [Tooltip("1보다 크면 적이 더 자주 나온다")]
        public float spawnRateMultiplier = 1f;
    }
}
