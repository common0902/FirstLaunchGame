using System.IO;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace ElementMage.EditorTools
{
    /// <summary>
    /// 애니메이션 클립(.anim)과 Animator Controller(.controller)를 만든다. 결과는 Art/Animations에 저장된다.
    /// 이미 있는 파일은 건드리지 않으므로 Animation 창에서 직접 고친 내용이 유지된다.
    /// </summary>
    public static class AnimationBuilder
    {
        const string Dir = ProjectBuilder.Root + "/Art/Animations";
        const string MotionPath = "Motion";
        const string ReactPath = "Motion/React";

        /// <summary>키 하나. 위치는 캐릭터 폭 기준 비율, 회전은 도(+ = 뒤로 젖힘, - = 바라보는 쪽으로 숙임)</summary>
        struct K
        {
            public float t, y, sx, sy, rot, x;
            public K(float t, float y, float sx, float sy, float rot = 0f, float x = 0f)
            {
                this.t = t; this.y = y; this.sx = sx; this.sy = sy; this.rot = rot; this.x = x;
            }
        }

        [MenuItem("ElementMage/애니메이션 클립을 기본값으로 초기화")]
        static void ResetClips()
        {
            if (!EditorUtility.DisplayDialog("애니메이션 초기화",
                    "플레이어와 적의 애니메이션 클립을 기본 동작으로 되돌립니다. Animation 창에서 고친 내용이 사라집니다.", "초기화", "취소")) return;
            overwriteClips = true;
            try { Player(); Slime(); Bat(); Golem(); Boss(); Coal(); Jelly(); Wolf(); BossBuilder.ResetClips(); }
            finally { overwriteClips = false; }
            AssetDatabase.SaveAssets();
        }

        static bool overwriteClips;

        // ------------------------------------------------------------------ 캐릭터별 동작

        public static RuntimeAnimatorController Player()
        {
            const string n = "Player";
            AnimationClip idle = Clip(n, "Idle", true, MotionPath,
                new K(0f, 0f, 1f, 1f), new K(0.8f, 0f, 0.98f, 1.045f), new K(1.6f, 0f, 1f, 1f));
            // 두 걸음이 한 바퀴: 왼발·오른발로 번갈아 기울며 통통 튄다
            AnimationClip walk = Clip(n, "Walk", true, MotionPath,
                new K(0f, 0f, 1.07f, 0.93f, 0f), new K(0.13f, 0.085f, 0.96f, 1.05f, 5f),
                new K(0.26f, 0f, 1.07f, 0.93f, 0f), new K(0.39f, 0.085f, 0.96f, 1.05f, -5f), new K(0.52f, 0f, 1.07f, 0.93f, 0f));
            AnimationClip die = Clip(n, "Die", false, MotionPath,
                new K(0f, 0f, 1f, 1f), new K(0.12f, 0.16f, 0.92f, 1.1f, 12f), new K(0.42f, 0.02f, 1f, 1f, 84f), new K(0.52f, 0.06f, 1f, 1f, 80f), new K(0.62f, 0.02f, 1f, 1f, 86f));
            AnimationClip cast = Clip(n, "Cast", false, ReactPath,
                new K(0f, 0f, 1f, 1f), new K(0.05f, 0f, 1.04f, 0.95f, 5f, -0.02f), new K(0.12f, 0f, 0.97f, 1.06f, -11f, 0.05f), new K(0.28f, 0f, 1f, 1f));
            AnimationClip hit = Clip(n, "Hit", false, ReactPath,
                new K(0f, 0f, 1.25f, 0.76f, 10f, -0.05f), new K(0.12f, 0f, 0.93f, 1.08f, -4f), new K(0.24f, 0f, 1f, 1f));
            AnimationClip none = Clip(n, "None", false, ReactPath, new K(0f, 0f, 1f, 1f), new K(0.1f, 0f, 1f, 1f));

            string path = Dir + "/" + n + "/" + n + ".controller";
            var c = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (c != null) return c;
            c = NewController(path, out AnimatorStateMachine move, out AnimatorStateMachine react);
            c.AddParameter("Moving", AnimatorControllerParameterType.Bool);
            c.AddParameter("Cast", AnimatorControllerParameterType.Trigger);
            c.AddParameter("Die", AnimatorControllerParameterType.Trigger);

            AnimatorState sIdle = State(move, "Idle", idle, 0, 0);
            AnimatorState sWalk = State(move, "Walk", walk, 0, 1);
            WithSpeedParam(sWalk);
            AnimatorState sDie = State(move, "Die", die, 1, 0);
            move.defaultState = sIdle;
            Go(sIdle.AddTransition(sWalk), 0.06f).AddCondition(AnimatorConditionMode.If, 0f, "Moving");
            Go(sWalk.AddTransition(sIdle), 0.1f).AddCondition(AnimatorConditionMode.IfNot, 0f, "Moving");
            Any(move, sDie, "Die", false);

            AnimatorState sNone = State(react, "None", none, 0, 0);
            AnimatorState sCast = State(react, "Cast", cast, 1, 0);
            AnimatorState sHit = State(react, "Hit", hit, 1, 1);
            react.defaultState = sNone;
            Any(react, sHit, "Hit", true);
            Any(react, sCast, "Cast", true);
            Back(sCast, sNone);
            Back(sHit, sNone);
            EditorUtility.SetDirty(c);
            return c;
        }

        /// <summary>납작하게 웅크렸다가 길게 뛰어오르는 말랑한 점프</summary>
        public static RuntimeAnimatorController Slime() => Enemy("Slime",
            new[] { new K(0f, 0f, 1.16f, 0.82f), new K(0.16f, 0.02f, 0.9f, 1.14f), new K(0.32f, 0.17f, 0.95f, 1.07f), new K(0.48f, 0.01f, 0.97f, 1.04f), new K(0.56f, 0f, 1.2f, 0.78f), new K(0.7f, 0f, 1.16f, 0.82f) },
            new[] { new K(0f, 0f, 1.1f, 0.9f), new K(0.1f, 0f, 1.45f, 0.45f), new K(0.24f, 0f, 1.65f, 0.12f), new K(0.3f, 0f, 1.2f, 0f) });

        /// <summary>위아래로 떠다니며 좌우 폭을 줄였다 펴서 날갯짓처럼 보이게 한다 (날개를 나눈 그림이 생기면 교체)</summary>
        public static RuntimeAnimatorController Bat() => Enemy("Bat",
            new[] { new K(0f, 0.03f, 1.06f, 0.97f, 3f), new K(0.12f, 0.12f, 0.8f, 1.08f, 0f), new K(0.24f, 0.05f, 1.06f, 0.97f, -3f), new K(0.36f, 0.13f, 0.8f, 1.08f, 0f), new K(0.48f, 0.03f, 1.06f, 0.97f, 3f) },
            new[] { new K(0f, 0.08f, 1f, 1f, 0f), new K(0.1f, 0.2f, 0.8f, 0.9f, 60f), new K(0.3f, -0.05f, 0f, 0f, 220f) });

        /// <summary>쿵쿵 좌우로 체중을 옮기는 무거운 걸음</summary>
        public static RuntimeAnimatorController Golem() => Enemy("Golem",
            new[] { new K(0f, 0f, 1.05f, 0.95f, 0f), new K(0.28f, 0.05f, 0.99f, 1.02f, 6f), new K(0.5f, 0f, 1.05f, 0.95f, 0f), new K(0.78f, 0.05f, 0.99f, 1.02f, -6f), new K(1f, 0f, 1.05f, 0.95f, 0f) },
            new[] { new K(0f, 0f, 1f, 1f, 0f), new K(0.12f, 0.03f, 1.05f, 1.02f, 8f), new K(0.34f, 0f, 1.15f, 0.55f, 14f), new K(0.45f, 0f, 1.2f, 0f, 14f) });

        /// <summary>짧은 다리로 뒤뚱거리는 잰걸음 (숯사람)</summary>
        public static RuntimeAnimatorController Coal() => Enemy("Coal",
            new[] { new K(0f, 0f, 1.04f, 0.96f, 0f), new K(0.14f, 0.06f, 0.98f, 1.03f, 7f), new K(0.28f, 0f, 1.04f, 0.96f, 0f), new K(0.42f, 0.06f, 0.98f, 1.03f, -7f), new K(0.56f, 0f, 1.04f, 0.96f, 0f) },
            new[] { new K(0f, 0f, 1f, 1f, 0f), new K(0.1f, 0.06f, 1.1f, 1f, 14f), new K(0.3f, 0f, 1.25f, 0.5f, 40f), new K(0.42f, 0f, 1.3f, 0f, 60f) });

        /// <summary>갓을 오므렸다 펴며 떠오르는 헤엄 (달해파리)</summary>
        public static RuntimeAnimatorController Jelly() => Enemy("Jelly",
            new[] { new K(0f, 0.1f, 1.08f, 0.93f, 0f), new K(0.3f, 0.22f, 0.88f, 1.12f, 3f), new K(0.62f, 0.16f, 1.02f, 0.98f, 0f), new K(0.92f, 0.12f, 1.06f, 0.95f, -3f), new K(1.2f, 0.1f, 1.08f, 0.93f, 0f) },
            new[] { new K(0f, 0.1f, 1f, 1f, 0f), new K(0.1f, 0.2f, 1.25f, 0.72f, 0f), new K(0.3f, 0.32f, 0.4f, 1.3f, 0f), new K(0.42f, 0.42f, 0f, 0f, 0f) });

        /// <summary>앞뒤로 넘실거리며 달리는 네 발 걸음 (그믐늑대)</summary>
        public static RuntimeAnimatorController Wolf() => Enemy("Wolf",
            new[] { new K(0f, 0f, 1.05f, 0.95f, 5f), new K(0.1f, 0.09f, 0.98f, 1.04f, 0f), new K(0.2f, 0.06f, 1.07f, 0.95f, -6f), new K(0.3f, 0f, 0.97f, 1.03f, -1f), new K(0.4f, 0f, 1.05f, 0.95f, 5f) },
            new[] { new K(0f, 0f, 1f, 1f, 0f), new K(0.1f, 0.1f, 1.05f, 0.95f, 20f), new K(0.28f, 0f, 1.15f, 0.5f, 34f), new K(0.4f, 0f, 1.25f, 0f, 40f) });

        public static RuntimeAnimatorController Boss() => Enemy("Boss",
            new[] { new K(0f, 0f, 1.025f, 0.98f, 0f), new K(0.45f, 0.035f, 0.985f, 1.03f, 2.5f), new K(0.9f, 0f, 1.025f, 0.98f, 0f), new K(1.35f, 0.035f, 0.985f, 1.03f, -2.5f), new K(1.8f, 0f, 1.025f, 0.98f, 0f) },
            new[] { new K(0f, 0f, 1f, 1f, 0f), new K(0.15f, 0f, 1.12f, 0.9f, 6f), new K(0.3f, 0f, 0.95f, 1.08f, -6f), new K(0.45f, 0f, 1.12f, 0.9f, 6f), new K(0.65f, 0.05f, 0.9f, 1.15f, 0f), new K(1.1f, 0f, 1.4f, 0f, 0f) });

        /// <summary>맞는 순간 살짝 눌렸다가 돌아오는 동작 (보스). 부위의 동작 위에 겹쳐 쓴다</summary>
        internal static void HitClips(string n, out AnimationClip hit, out AnimationClip none)
        {
            hit = Clip(n, "Hit", false, ReactPath, new K(0f, 0f, 1.03f, 0.975f), new K(0.12f, 0f, 1f, 1f));
            none = Clip(n, "None", false, ReactPath, new K(0f, 0f, 1f, 1f), new K(0.1f, 0f, 1f, 1f));
        }

        internal static void AddHitLayer(AnimatorController c, AnimationClip hit, AnimationClip none)
        {
            c.AddLayer("React");
            AnimatorControllerLayer[] layers = c.layers;
            layers[1].defaultWeight = 1f;
            c.layers = layers;
            AnimatorStateMachine react = c.layers[1].stateMachine;
            AnimatorState sNone = State(react, "None", none, 0, 0);
            AnimatorState sHit = State(react, "Hit", hit, 1, 0);
            react.defaultState = sNone;
            Any(react, sHit, "Hit", true);
            Back(sHit, sNone);
        }

        static RuntimeAnimatorController Enemy(string n, K[] moveKeys, K[] dieKeys)
        {
            AnimationClip move = Clip(n, "Move", true, MotionPath, moveKeys);
            AnimationClip die = Clip(n, "Die", false, MotionPath, dieKeys);
            // 맞는 순간 옆으로 눌렸다가 돌아오는 탄성 (보스는 계속 맞으므로 약하게)
            bool boss = n == "Boss";
            AnimationClip hit = boss
                ? Clip(n, "Hit", false, ReactPath, new K(0f, 0f, 1.05f, 0.96f), new K(0.12f, 0f, 1f, 1f))
                : Clip(n, "Hit", false, ReactPath, new K(0f, 0f, 1.3f, 0.78f, 7f), new K(0.08f, 0f, 0.95f, 1.06f, -2f), new K(0.16f, 0f, 1f, 1f));
            AnimationClip none = Clip(n, "None", false, ReactPath, new K(0f, 0f, 1f, 1f), new K(0.1f, 0f, 1f, 1f));

            string path = Dir + "/" + n + "/" + n + ".controller";
            var c = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (c != null) return c;
            c = NewController(path, out AnimatorStateMachine layer0, out AnimatorStateMachine react);
            AnimatorState sMove = State(layer0, "Move", move, 0, 0);
            WithSpeedParam(sMove);
            State(layer0, "Die", die, 1, 0); // EnemyCorpse가 직접 재생한다
            layer0.defaultState = sMove;
            AnimatorState sNone = State(react, "None", none, 0, 0);
            AnimatorState sHit = State(react, "Hit", hit, 1, 0);
            react.defaultState = sNone;
            Any(react, sHit, "Hit", true);
            Back(sHit, sNone);
            EditorUtility.SetDirty(c);
            return c;
        }

        // ------------------------------------------------------------------ 공용

        static AnimationClip Clip(string owner, string name, bool loop, string node, params K[] keys)
        {
            Directory.CreateDirectory(Dir + "/" + owner);
            string path = Dir + "/" + owner + "/" + owner + "_" + name + ".anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            bool isNew = clip == null;
            if (!isNew && !overwriteClips) return clip;
            if (isNew) clip = new AnimationClip();
            clip.ClearCurves();
            clip.frameRate = 60f;

            // 레이어마다 노드의 모든 값을 키로 잡아 상태가 바뀌어도 이전 자세가 남지 않게 한다
            Curve(clip, node, "m_LocalPosition.x", keys, k => k.x);
            Curve(clip, node, "m_LocalPosition.y", keys, k => k.y);
            Curve(clip, node, "m_LocalPosition.z", keys, k => 0f);
            Curve(clip, node, "m_LocalScale.x", keys, k => k.sx);
            Curve(clip, node, "m_LocalScale.y", keys, k => k.sy);
            Curve(clip, node, "m_LocalScale.z", keys, k => 1f);
            Curve(clip, node, "localEulerAnglesRaw.x", keys, k => 0f);
            Curve(clip, node, "localEulerAnglesRaw.y", keys, k => 0f);
            Curve(clip, node, "localEulerAnglesRaw.z", keys, k => k.rot);

            AnimationClipSettings settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = loop;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            if (isNew) AssetDatabase.CreateAsset(clip, path);
            else EditorUtility.SetDirty(clip);
            return clip;
        }

        static void Curve(AnimationClip clip, string node, string property, K[] keys, System.Func<K, float> value)
        {
            var curve = new AnimationCurve();
            foreach (K k in keys) curve.AddKey(new Keyframe(k.t, value(k)));
            for (int i = 0; i < curve.length; i++)
            {
                AnimationUtility.SetKeyLeftTangentMode(curve, i, AnimationUtility.TangentMode.ClampedAuto);
                AnimationUtility.SetKeyRightTangentMode(curve, i, AnimationUtility.TangentMode.ClampedAuto);
            }
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(node, typeof(Transform), property), curve);
        }

        static AnimatorController NewController(string path, out AnimatorStateMachine move, out AnimatorStateMachine react)
        {
            AnimatorController c = AnimatorController.CreateAnimatorControllerAtPath(path);
            c.AddParameter(new AnimatorControllerParameter { name = "MoveSpeed", type = AnimatorControllerParameterType.Float, defaultFloat = 1f });
            c.AddParameter("Hit", AnimatorControllerParameterType.Trigger);
            c.AddLayer("React");
            AnimatorControllerLayer[] layers = c.layers;
            layers[0].name = "Motion";
            layers[1].defaultWeight = 1f;
            c.layers = layers;
            move = c.layers[0].stateMachine;
            react = c.layers[1].stateMachine;
            return c;
        }

        static AnimatorState State(AnimatorStateMachine sm, string name, AnimationClip clip, int column, int row)
        {
            AnimatorState s = sm.AddState(name, new Vector3(280f + column * 240f, 120f + row * 80f, 0f));
            s.motion = clip;
            s.writeDefaultValues = false;
            return s;
        }

        static void WithSpeedParam(AnimatorState s)
        {
            s.speedParameterActive = true;
            s.speedParameter = "MoveSpeed";
        }

        static AnimatorStateTransition Go(AnimatorStateTransition t, float duration)
        {
            t.hasExitTime = false;
            t.hasFixedDuration = true;
            t.duration = duration;
            return t;
        }

        static void Any(AnimatorStateMachine sm, AnimatorState to, string trigger, bool restart)
        {
            AnimatorStateTransition t = Go(sm.AddAnyStateTransition(to), 0f);
            t.canTransitionToSelf = restart;
            t.AddCondition(AnimatorConditionMode.If, 0f, trigger);
        }

        static void Back(AnimatorState from, AnimatorState to)
        {
            AnimatorStateTransition t = Go(from.AddTransition(to), 0f);
            t.hasExitTime = true;
            t.exitTime = 1f;
        }
    }
}
