#if UNITY_EDITOR || DEVELOPMENT_BUILD
using UnityEngine;
using UnityEngine.InputSystem;

namespace ElementMage
{
    /// <summary>
    /// 테스트용 단축키 (에디터와 개발 빌드에서만 동작, 정식 빌드에는 포함되지 않는다).
    ///   B : 보스 등장 시간으로 바로 이동 (전투 중에만)
    ///   G : 금화 3000과 보석 500 받기 (로비에서만)
    ///   H : 모든 장비·원소를 일반 등급으로 3개씩 받기 (로비에서만)
    ///   U : 모든 스테이지 열기 (로비에서만)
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
            GameManager gm = GameManager.I;
            if (kb == null || gm == null) return;
            if (kb.bKey.wasPressedThisFrame && gm.DebugSkipToBoss())
                Debug.Log("[디버그] 보스 등장 시간으로 이동했습니다.");
            if (gm.State != GameState.ElementSelect) return;
            if (kb.gKey.wasPressedThisFrame)
            {
                Inventory.AddGold(3000);
                Inventory.AddGems(500);
                gm.RefreshItems();
                Debug.Log("[디버그] 금화 3000과 보석 500을 받았습니다. 지금 금화 " + Inventory.Gold + ", 보석 " + Inventory.Gems);
            }
            if (kb.uKey.wasPressedThisFrame)
            {
                SaveData.UnlockedStage = gm.Database.stages.Count - 1;
                gm.Lobby.DebugRefreshStage();
                Debug.Log("[디버그] 모든 스테이지를 열었습니다.");
            }
            if (kb.hKey.wasPressedThisFrame)
            {
                foreach (EquipmentData e in gm.Database.equipment) Inventory.Add(new ItemStack(e, Grade.Normal, 3));
                foreach (Element e in ElementInfo.Playable) Inventory.Add(new ItemStack(e, Grade.Normal, 3));
                gm.RefreshItems();
                Debug.Log("[디버그] 모든 장비와 원소를 일반 등급으로 3개씩 받았습니다.");
            }
        }
    }
}
#endif
