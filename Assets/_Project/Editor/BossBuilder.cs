using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace ElementMage.EditorTools
{
    /// <summary>
    /// 보스의 뼈대(BossRigData)와 동작 클립을 만든다. 부위의 위치와 동작은 Editor/BossMotion.json에,
    /// 부위 그림은 Art/Bosses/종류_속성.png 한 장에 모여 있다 (그림을 만드는 도구: Tools/ArtGen/fog_paint/bossrig.py, bossmotion.py).
    /// 이미 있는 클립은 건드리지 않으므로 Animation 창에서 직접 고친 내용이 유지된다.
    /// </summary>
    public static class BossBuilder
    {
        const string MotionFile = ProjectBuilder.Root + "/Editor/BossMotion.json", ArtDir = ProjectBuilder.Root + "/Art/Bosses/",
            AnimDir = ProjectBuilder.Root + "/Art/Animations/", DataDir = ProjectBuilder.Root + "/Data/Bosses";
        const string RigPath = "Motion/React/Rig/All";
        const int Stride = 6;       // 키 하나: 시각, 회전(도), x, y, 가로 크기, 세로 크기

        [System.Serializable] class File_ { public Species[] bosses = new Species[0]; }
        [System.Serializable] class Species { public string name = ""; public Part[] parts = new Part[0]; public Move[] clips = new Move[0]; }
        [System.Serializable] class Part { public string name = "", parent = ""; public float x = 0f, y = 0f; public int order = 0; public bool closed = false; }
        [System.Serializable] class Move { public string name = ""; public float length = 1f; public bool loop = false, linear = false; public Track[] tracks = new Track[0]; }
        [System.Serializable] class Track { public string part = ""; public float[] keys = new float[0]; }

        static File_ loaded;
        static Species Find(string name)
        {
            if (loaded == null) loaded = JsonUtility.FromJson<File_>(File.ReadAllText(MotionFile));
            foreach (Species s in loaded.bosses) if (s.name == name) return s;
            Debug.LogError("보스 동작 없음: " + name);
            return null;
        }

        /// <summary>뼈대를 만들거나 불러온다. 비어 있는 칸만 채운다</summary>
        /// <param name="elements">그림이 있는 속성 (grass water frost fire). frost는 속성이 없는 맵</param>
        public static BossRigData Rig(string name, string elements, string title, BossRigData.Entrance entrance, string fall, string land, System.Func<string, Sprite> sprite)
        {
            loaded = null;
            string path = DataDir + "/Rig_" + name + ".asset";
            var rig = AssetDatabase.LoadAssetAtPath<BossRigData>(path);
            if (rig == null)
            {
                Directory.CreateDirectory(DataDir);
                rig = ScriptableObject.CreateInstance<BossRigData>();
                rig.title = title; rig.entrance = entrance; rig.fallState = fall; rig.landState = land;
                AssetDatabase.CreateAsset(rig, path);
            }
            Species s = Find(name);
            if (s == null) return rig;
            if (rig.parts.Length == 0)
                rig.parts = System.Array.ConvertAll(s.parts, p => new BossRigData.Part { name = p.name, parent = p.parent, at = new Vector2(p.x, p.y), order = p.order, closed = p.closed });
            if (rig.looks.Length == 0)
                rig.looks = System.Array.ConvertAll(elements.Split(' '), key => Look(name, key, rig.parts, sprite));
            if (rig.controller == null) rig.controller = Controller(s, false);
            EditorUtility.SetDirty(rig);
            return rig;
        }

        static BossRigData.Look Look(string name, string key, BossRigData.Part[] parts, System.Func<string, Sprite> sprite)
        {
            var atlas = new Dictionary<string, Sprite>();
            foreach (Object o in AssetDatabase.LoadAllAssetsAtPath(ArtDir + name + "_" + key + ".png")) if (o is Sprite sp) atlas[sp.name] = sp;
            return new BossRigData.Look
            {
                element = key == "grass" ? Element.Grass : key == "water" ? Element.Water : key == "fire" ? Element.Fire : Element.None,
                parts = System.Array.ConvertAll(parts, p =>
                {
                    if (atlas.TryGetValue(p.name, out Sprite found)) return found;
                    Debug.LogWarning("보스 부위 그림 없음: " + name + "_" + key + "/" + p.name);
                    return null;
                }),
                spike = sprite(key == "grass" ? "foe_root" : "foe_spike_" + key),
            };
        }

        /// <summary>모든 보스의 클립을 기본 동작으로 되돌린다</summary>
        public static void ResetClips()
        {
            loaded = null;
            Find("Stag");
            foreach (Species s in loaded.bosses) Controller(s, true);
        }

        // ------------------------------------------------------------------ 클립

        static RuntimeAnimatorController Controller(Species s, bool overwrite)
        {
            Directory.CreateDirectory(AnimDir + s.name);
            var nodes = new Dictionary<string, string> { ["All"] = RigPath };
            var rest = new Dictionary<string, Part> { ["All"] = new Part { name = "All" } };
            foreach (Part p in s.parts) rest[p.name] = p;
            string Node(string part)
            {
                if (nodes.TryGetValue(part, out string known)) return known;
                string parent = rest[part].parent;
                return nodes[part] = Node(string.IsNullOrEmpty(parent) ? "All" : parent) + "/" + part;
            }
            var clips = new Dictionary<string, AnimationClip>();
            foreach (Move m in s.clips) clips[m.name] = Clip(s, m, rest, Node, overwrite);

            AnimationBuilder.HitClips(s.name, out AnimationClip hit, out AnimationClip none);

            string path = AnimDir + s.name + "/" + s.name + ".controller";
            var c = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (c != null) return c;
            c = AnimatorController.CreateAnimatorControllerAtPath(path);
            c.AddParameter(new AnimatorControllerParameter { name = "MoveSpeed", type = AnimatorControllerParameterType.Float, defaultFloat = 1f });
            c.AddParameter(new AnimatorControllerParameter { name = "ActSpeed", type = AnimatorControllerParameterType.Float, defaultFloat = 1f });
            c.AddParameter("Hit", AnimatorControllerParameterType.Trigger);
            AnimatorControllerLayer[] layers = c.layers;
            layers[0].name = "Motion";
            c.layers = layers;
            AnimatorStateMachine sm = c.layers[0].stateMachine;
            var states = new Dictionary<string, AnimatorState>();
            int i = 0;
            foreach (Move m in s.clips)
            {
                // 준비·실행·마무리가 한 줄에 오도록 놓는다
                AnimatorState st = sm.AddState(m.name, new Vector3(280f + i % 3 * 240f, 120f + i / 3 * 80f, 0f));
                i++;
                st.motion = clips[m.name];
                st.writeDefaultValues = true;       // 클립에 없는 부위는 쉬는 자세로 돌아간다
                st.speedParameterActive = true;
                st.speedParameter = m.name == "Move" ? "MoveSpeed" : "ActSpeed";
                states[m.name] = st;
            }
            sm.defaultState = states["Move"];
            // 마무리 동작은 끝나면 숨 쉬는 자세로 이어진다. 나머지는 BossController가 직접 부른다
            foreach (Move m in s.clips)
            {
                if (!m.name.EndsWith("End") && m.name != "Roar" && m.name != "Rise") continue;
                AnimatorStateTransition t = states[m.name].AddTransition(states["Idle"]);
                t.hasExitTime = true;
                t.exitTime = 1f;
                t.hasFixedDuration = true;
                t.duration = 0.15f;
            }
            AnimationBuilder.AddHitLayer(c, hit, none);
            EditorUtility.SetDirty(c);
            return c;
        }

        static AnimationClip Clip(Species s, Move m, Dictionary<string, Part> rest, System.Func<string, string> node, bool overwrite)
        {
            string path = AnimDir + s.name + "/" + s.name + "_" + m.name + ".anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            bool isNew = clip == null;
            if (!isNew && !overwrite) return clip;
            if (isNew) clip = new AnimationClip();
            clip.ClearCurves();
            clip.frameRate = 60f;
            foreach (Track t in m.tracks)
            {
                Part p = rest[t.part];
                Part parent = string.IsNullOrEmpty(p.parent) || p.parent == "All" ? null : rest[p.parent];
                float x = p.x - (parent != null ? parent.x : 0f), y = p.y - (parent != null ? parent.y : 0f);
                string target = node(t.part);
                bool moves = Uses(t.keys, 2, 0f) || Uses(t.keys, 3, 0f), turns = Uses(t.keys, 1, 0f), scales = Uses(t.keys, 4, 1f) || Uses(t.keys, 5, 1f) || p.closed;
                if (moves)
                {
                    Curve(clip, target, "m_LocalPosition.x", t.keys, 2, x, m.linear);
                    Curve(clip, target, "m_LocalPosition.y", t.keys, 3, y, m.linear);
                    Curve(clip, target, "m_LocalPosition.z", t.keys, -1, 0f, m.linear);
                }
                if (turns)
                {
                    Curve(clip, target, "localEulerAnglesRaw.x", t.keys, -1, 0f, m.linear);
                    Curve(clip, target, "localEulerAnglesRaw.y", t.keys, -1, 0f, m.linear);
                    Curve(clip, target, "localEulerAnglesRaw.z", t.keys, 1, 0f, m.linear);
                }
                if (scales)
                {
                    Curve(clip, target, "m_LocalScale.x", t.keys, 4, 0f, m.linear);
                    Curve(clip, target, "m_LocalScale.y", t.keys, 5, 0f, m.linear);
                    Curve(clip, target, "m_LocalScale.z", t.keys, -1, 1f, m.linear);
                }
            }
            AnimationClipSettings settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = m.loop;
            settings.stopTime = m.length;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            if (isNew) AssetDatabase.CreateAsset(clip, path);
            else EditorUtility.SetDirty(clip);
            return clip;
        }

        static bool Uses(float[] keys, int field, float still)
        {
            for (int i = field; i < keys.Length; i += Stride) if (Mathf.Abs(keys[i] - still) > 0.00001f) return true;
            return false;
        }

        /// <param name="field">키에서 꺼낼 칸. -1이면 늘 offset</param>
        static void Curve(AnimationClip clip, string node, string property, float[] keys, int field, float offset, bool linear)
        {
            int n = keys.Length / Stride;
            var frames = new Keyframe[n];
            float Value(int i) => field < 0 ? offset : keys[i * Stride + field] + offset;
            float Time(int i) => keys[i * Stride];
            float Slope(int i) => (Value(i + 1) - Value(i)) / Mathf.Max(0.0001f, Time(i + 1) - Time(i));
            for (int i = 0; i < n; i++)
            {
                float left = i > 0 ? Slope(i - 1) : 0f, right = i < n - 1 ? Slope(i) : 0f;
                // 꺾이는 곳과 양 끝은 평평하게, 이어지는 곳은 매끄럽게
                float smooth = i == 0 || i == n - 1 || left * right <= 0f ? 0f : 2f * left * right / (left + right);
                frames[i] = new Keyframe(Time(i), Value(i), linear ? left : smooth, linear ? right : smooth);
            }
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(node, typeof(Transform), property), new AnimationCurve(frames));
        }
    }
}
