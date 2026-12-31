#if UNITY_EDITOR || DEVELOPMENT_BUILD
using UnityEngine;
using UnityEngine.InputSystem;

namespace ElementMage
{
    /// <summary>
    /// 테스트용 단축키 (에디터와 개발 빌드에서만 동작, 정식 빌드에는 포함되지 않는다).
    ///   B : 보스 등장 시간으로 바로 이동 (전투 중에만)
    /// </summary>
    public class DebugKeys : MonoBehaviour
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            var go = new GameObject("DebugKeys");
            DontDestroyOnLoad(go);
            go.AddComponent<DebugKeys>();
        }

        void Update()
        {
            Keyboard kb = Keyboard.current;
            if (kb == null || !kb.bKey.wasPressedThisFrame) return;
            if (GameManager.I != null && GameManager.I.DebugSkipToBoss())
                Debug.Log("[디버그] 보스 등장 시간으로 이동했습니다.");
        }
    }
}
#endif
