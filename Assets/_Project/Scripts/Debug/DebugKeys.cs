#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>
    /// 시험용 단축키 (에디터와 개발 빌드에서만 동작하고 정식 빌드에는 들어가지 않는다).
    /// 단축키는 모두 아래 Keys 표에 있다. F1을 누르면 화면에 목록이 뜬다.
    /// </summary>
    public class DebugKeys : MonoBehaviour
    {
        enum Where { Lobby, Battle }

        readonly struct Shortcut
        {
            public readonly Key key;
            public readonly Where where;
            public readonly string text;
            public readonly Func<GameManager, bool> run;      // 실제로 한 일이 있으면 true

            public Shortcut(Key key, Where where, string text, Func<GameManager, bool> run)
            {
                this.key = key; this.where = where; this.text = text; this.run = run;
            }
        }

        static readonly Shortcut[] Keys =
        {
            new Shortcut(Key.G, Where.Lobby, "금화 10,000과 보석 1,000 받기, 오늘 본 광고 횟수 되돌리기", Money),
            new Shortcut(Key.H, Where.Lobby, "모든 장비와 원소를 일반 등급으로 3개씩 받기", Items),
            new Shortcut(Key.U, Where.Lobby, "모든 스테이지 열기", Stages),
            new Shortcut(Key.M, Where.Lobby, "오늘의 의뢰를 모두 마친 상태로 만들기", Quests),
            new Shortcut(Key.N, Where.Lobby, "하루 넘기기 (의뢰와 출석). 다시 켜면 오늘로 돌아온다", NextDay),
            new Shortcut(Key.C, Where.Battle, "보물상자를 바로 열기 (유물 고르기)", Chest),
            new Shortcut(Key.B, Where.Battle, "보스가 나오는 시간으로 이동", gm => gm.DebugSkipToBoss())
        };

        GameObject list;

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
            if (kb.f1Key.wasPressedThisFrame) ToggleList(gm);
            Where now = gm.State == GameState.ElementSelect ? Where.Lobby : Where.Battle;
            foreach (Shortcut s in Keys)
                if (s.where == now && kb[s.key].wasPressedThisFrame && s.run(gm))
                    Debug.Log("[디버그] " + s.key + ": " + s.text);
        }

        static bool Money(GameManager gm)
        {
            Inventory.AddGold(10000);
            Inventory.AddGems(1000);
            Inventory.DebugResetAds();
            gm.RefreshItems();
            return true;
        }

        static bool Items(GameManager gm)
        {
            foreach (EquipmentData e in gm.Database.equipment) Inventory.Add(new ItemStack(e, Grade.Normal, 3));
            foreach (Element e in ElementInfo.Playable) Inventory.Add(new ItemStack(e, Grade.Normal, 3));
            gm.RefreshItems();
            return true;
        }

        static bool Quests(GameManager gm)
        {
            Inventory.DebugFinishQuests();
            gm.RefreshItems();
            return true;
        }

        static bool NextDay(GameManager gm)
        {
            Inventory.DebugNextDay();
            gm.RefreshItems();
            return true;
        }

        static bool Stages(GameManager gm)
        {
            SaveData.UnlockedStage = gm.Database.stages.Count - 1;
            gm.Lobby.DebugRefreshStage();
            return true;
        }

        /// <summary>정예를 잡지 않고 상자를 연다. 유물을 다 모은 뒤에는 상자처럼 스킬이 강해진다</summary>
        static bool Chest(GameManager gm)
        {
            if (gm.State != GameState.Playing) return false;
            gm.OpenChest();
            return true;
        }

        /// <summary>단축키 목록을 화면 위쪽에 띄우거나 치운다. 누르기를 막지 않아서 띄워 둔 채로 게임을 할 수 있다</summary>
        void ToggleList(GameManager gm)
        {
            if (list != null)
            {
                Destroy(list);
                list = null;
                return;
            }
            string text = "시험용 단축키 (F1로 닫기)";
            foreach (Where w in new[] { Where.Lobby, Where.Battle })
            {
                text += w == Where.Lobby ? "\n\n로비에서" : "\n\n전투 중에";
                foreach (Shortcut s in Keys) if (s.where == w) text += "\n   " + s.key + "   " + s.text;
            }
            text += "\n\n언제나\n   Esc   뒤로 가기 (휴대폰의 뒤로 버튼과 같다)\n   WASD, 화살표   이동";
            Image back = UIFactory.Image("DebugList", gm.MainCanvas.transform, null, UiColor.Rgb(0x1c2a2e, 0.93f));
            UIFactory.Center(back.rectTransform, 0f, 250f, 1000f, 790f);
            Text label = UIFactory.Label("Text", back.transform, text, 36, UiColor.Paper, TextAnchor.MiddleLeft);
            UIFactory.Stretch(label.rectTransform, 40f, 24f, 24f, 24f);
            list = back.gameObject;
        }
    }
}
#endif
