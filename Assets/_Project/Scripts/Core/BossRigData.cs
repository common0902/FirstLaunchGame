using System;
using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 보스의 몸을 이루는 부위들 (머리·뿔·다리·날개·팔·입·눈). SpriteRig가 이 뼈대를 세우고,
    /// 부위의 움직임은 모두 controller의 애니메이션 클립에 있다 (Motion/React/Rig 아래의 노드).
    /// 위치 1 = 캐릭터 폭 1배, 원점은 발밑.
    /// </summary>
    [CreateAssetMenu(menuName = "ElementMage/Boss Rig", fileName = "BossRig")]
    public class BossRigData : ScriptableObject
    {
        /// <summary>등장하는 방법</summary>
        public enum Entrance
        {
            [InspectorName("하늘에서 떨어진다")] Drop,
            [InspectorName("날아 내려온다")] Fly,
            [InspectorName("땅에서 자라난다")] Rise,
        }

        [Serializable]
        public class Part
        {
            public string name;
            [Tooltip("매달린 부위. 비우면 온몸(All)")] public string parent;
            [Tooltip("쉬는 자세에서 축의 위치 (발밑 기준)")] public Vector2 at;
            [Tooltip("몸 안에서 그리는 순서")] public int order;
            [Tooltip("쉴 때는 닫혀 보이지 않는 부위 (벌리는 입)")] public bool closed;
        }

        /// <summary>한 속성의 맵에서 쓰는 그림 한 벌</summary>
        [Serializable]
        public class Look
        {
            public Element element;
            [Tooltip("위 부위 목록과 같은 순서")] public Sprite[] parts;
            [Tooltip("땅에서 솟게 하는 것 (뿌리·물기둥·얼음·불기둥)")] public Sprite spike;
        }

        public RuntimeAnimatorController controller;
        public Part[] parts = new Part[0];
        [Tooltip("첫 벌이 기본. 맵의 속성과 같은 벌이 있으면 그것을 쓴다")] public Look[] looks = new Look[0];

        [Header("등장")]
        [Tooltip("이름 위에 작게 뜨는 별명")] public string title = "";
        public Entrance entrance;
        [Tooltip("내려오는 동안의 동작")] public string fallState = "Move";
        [Tooltip("땅에 닿는 순간의 동작")] public string landState = "Idle";

        [NonSerialized] Dictionary<int, float> lengths;

        public Look LookOf(Element element)
        {
            for (int i = 0; i < looks.Length; i++) if (looks[i].element == element) return looks[i];
            return looks.Length > 0 ? looks[0] : null;
        }

        /// <summary>동작 하나의 길이(초). 클립 이름은 '보스_동작'이고 상태 이름은 '동작'이다</summary>
        public float LengthOf(int state)
        {
            if (lengths == null)
            {
                lengths = new Dictionary<int, float>();
                foreach (AnimationClip clip in controller.animationClips)
                    lengths[Animator.StringToHash(clip.name.Substring(clip.name.IndexOf('_') + 1))] = clip.length;
            }
            return lengths.TryGetValue(state, out float seconds) ? seconds : 0f;
        }
    }
}
