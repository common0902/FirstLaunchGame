using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.Rendering.Universal;

namespace ElementMage.EditorTools
{
    /// <summary>
    /// 프로토타입에 필요한 에셋을 한 번에 만든다: 스프라이트 임포트 설정, 머티리얼,
    /// 데이터(ScriptableObject), 게임 씬, 빌드 설정(씬 목록·세로 고정).
    /// 메뉴: ElementMage
    /// </summary>
    public static class ProjectBuilder
    {
        public const string Root = "Assets/_Project";
        public const string ScenePath = Root + "/Scenes/Game.unity";
        public const string DatabasePath = Root + "/Data/GameDatabase.asset";
        internal const string SpriteDir = Root + "/Art/Sprites";
        internal const string IconDir = Root + "/Art/Icons";
        const string DataDir = Root + "/Data";
        /// <summary>데이터 구성이 바뀔 때마다 올린다. 에디터가 이 번호를 보고 빠진 데이터를 자동으로 채운다.</summary>
        public const int DataVersion = 9;

        /// <summary>
        /// 이미 있는 에셋에 새 버전의 기본값을 넣는다 (사용자가 바꾼 다른 수치는 건드리지 않는다).
        /// v3: 골렘 오브 드롭 확률 0.7
        /// v5: 격류 → 파도로 재기획 (격류 스킬 데이터를 파도 데이터로 덮어씀, 색은 유지)
        /// v6: 파도 Lv.5를 같은 방향 연달아 2개로 (설명·waveDelay만)
        /// v7: 풀 원소 추가 (새 스킬 에셋 5개는 Build(false)가 만든다. 기존 에셋은 손대지 않음)
        /// v8: 풀 재기획 (가시밭·식인꽃·세계수 데이터 덮어씀, 잎날 회오리 → 가시 껍질, 산불·개화 수치 상향)
        /// v9: Animator 추가 (Build(false)가 클립·컨트롤러를 만들고 빈 칸에만 연결한다. 기존 수치는 손대지 않음)
        /// </summary>
        public static void Migrate(int fromVersion)
        {
            if (fromVersion < 3)
            {
                var golem = AssetDatabase.LoadAssetAtPath<EnemyData>(DataDir + "/Enemies/Enemy_Golem.asset");
                if (golem != null) { golem.orbDropChance = 0.7f; EditorUtility.SetDirty(golem); }
            }
            if (fromVersion < 5)
            {
                var wave = AssetDatabase.LoadAssetAtPath<SkillData>(DataDir + "/Skills/Skill_Torrent.asset");
                if (wave != null) { FillWave(wave); EditorUtility.SetDirty(wave); }
            }
            else if (fromVersion < 6)
            {
                // 파도 Lv.5: 다른 방향 → 같은 방향 연달아. 설명과 간격 값만 바꾸고 다른 수치는 그대로 둔다
                var wave = AssetDatabase.LoadAssetAtPath<SkillData>(DataDir + "/Skills/Skill_Torrent.asset");
                if (wave != null)
                {
                    if (wave.levels != null && wave.levels.Length >= 5) wave.levels[4].description = WaveLv5Text;
                    var list = new System.Collections.Generic.List<ExtraParam>(wave.extras ?? new ExtraParam[0]);
                    if (!list.Exists(x => x.key == "waveDelay")) list.Add(X("waveDelay", 0.5f));
                    wave.extras = list.ToArray();
                    wave.fieldGuide = WaveFieldGuide;
                    EditorUtility.SetDirty(wave);
                }
            }
            if (fromVersion < 8)
            {
                // 풀 원소 재기획: 가시밭·식인꽃·세계수는 동작이 바뀌어 수치 의미도 달라졌으므로 새 데이터로 덮는다.
                // 잎날 회오리는 가시 껍질로 대체 (가시 껍질 에셋은 Build(false)가 이미 만들었다)
                Refill(DataDir + "/Skills/Skill_Bramble.asset", FillBramble);
                Refill(DataDir + "/Skills/Skill_Flytrap.asset", FillFlytrap);
                Refill(DataDir + "/Skills/Skill_WorldTree.asset", FillWorldTree);
                AssetDatabase.DeleteAsset(DataDir + "/Skills/Skill_LeafBlade.asset");
                // 원소 반응이 눈에 띄도록 올린 값
                var config = AssetDatabase.LoadAssetAtPath<GameConfig>(DataDir + "/GameConfig.asset");
                if (config != null)
                {
                    var d = ScriptableObject.CreateInstance<GameConfig>();
                    config.wildfireDamage = d.wildfireDamage; config.wildfireSpreadRadius = d.wildfireSpreadRadius;
                    config.wildfireSpreadCount = d.wildfireSpreadCount; config.wildfireSpreadDamage = d.wildfireSpreadDamage;
                    config.bloomDamage = d.bloomDamage; config.bloomRadius = d.bloomRadius;
                    config.bloomRootDuration = d.bloomRootDuration; config.bloomHeal = d.bloomHeal;
                    UnityEngine.Object.DestroyImmediate(d);
                    EditorUtility.SetDirty(config);
                }
            }
            AssetDatabase.SaveAssets();
        }

        static readonly Color GrassColor = new Color(0.44f, 0.74f, 0.34f);
        static readonly Color GrassFinalColor = new Color(0.66f, 0.86f, 0.4f);

        /// <summary>가시밭: 덤불 안에서 움직인 거리에 비례한 피해. 수치는 테스트 값.</summary>
        static void FillBramble(SkillData s)
        {
            s.id = SkillId.Bramble; s.displayName = "가시밭"; s.element = Element.Grass; s.kind = SkillKind.Normal;
            s.summary = "지나간 자리에 가시덤불이 돋는다. 덤불 안에서 빨리 움직이는 적일수록 더 많이 찔린다.";
            s.fieldGuide = "damage 틱당 기본 피해(묶인 적도 받음) / cooldown 가만히 있을 때 덤불이 돋는 간격 / count 동시에 남는 덤불 수 / area 덤불 반지름\nduration 덤불 지속 / tickInterval / range 덤불 사이 이동 거리 / special 덤불 안에서 움직인 거리 1칸당 추가 피해 / special2 사라질 때 가시 폭발 피해(0=없음)\nextras: maxMovePerTick 한 틱에 피해로 치는 이동 거리 상한(보스 돌진 피해 상한)";
            s.icon = S("icon_bramble"); s.mainSprite = S("thorn_patch"); s.subSprite = null; s.effectSprite = null;
            s.color = GrassColor; s.finalColor = GrassFinalColor;
            s.levels = new[]
            {
                L("지나간 자리에 가시덤불 (빨리 지나가는 적일수록 더 찔린다)", 1.5f, 1.0f, 6, 0.7f, 0, 3f, 1.3f, 0.4f, 5f, 0),
                L("피해량 증가", 2f, 1.0f, 6, 0.7f, 0, 3f, 1.3f, 0.4f, 7f, 0),
                L("덤불 크기 증가", 2f, 1.0f, 6, 0.9f, 0, 3f, 1.5f, 0.4f, 7f, 0),
                L("덤불이 더 오래, 더 많이 남는다", 2f, 1.0f, 9, 0.9f, 0, 4.5f, 1.5f, 0.4f, 7f, 0),
                L("빠르게 지날수록 더 아프다", 2f, 1.0f, 9, 0.9f, 0, 4.5f, 1.5f, 0.4f, 10f, 0),
                L("피해량 추가 증가", 3f, 1.0f, 9, 0.9f, 0, 4.5f, 1.5f, 0.4f, 12f, 0),
                L("가시 덩굴숲: 덤불이 사라질 때 가시가 솟구친다", 3.5f, 1.0f, 10, 1.0f, 0, 4.5f, 1.6f, 0.4f, 13f, 14f),
            };
            s.extras = new[] { X("maxMovePerTick", 3f) };
        }

        /// <summary>식인꽃: 목을 뻗어 깨물고 약한 적은 삼킨다. 수치는 테스트 값.</summary>
        static void FillFlytrap(SkillData s)
        {
            s.id = SkillId.Flytrap; s.displayName = "식인꽃"; s.element = Element.Grass; s.kind = SkillKind.Normal;
            s.summary = "발밑에 식인꽃을 심는다. 꽃은 가까이 온 적을 목을 뻗어 콱 깨물고, 약한 적은 통째로 삼킨다.";
            s.fieldGuide = "damage 깨물기 피해 / cooldown / count 심는 꽃 수 / area 꽃 크기 / speed 꽃 하나의 머리 수(최대 2) / duration 꽃 수명\nrange 목이 닿는 거리 / tickInterval 다음 깨물기까지 / special 삼킴 배율(남은 체력 ≤ 깨물기 피해 × 이 값이면 삼킴, 보스 제외, 0=안 삼킴) / special2 삼킨 뒤 씹는 시간\nextras: plantOffset 꽃 사이 거리, searchRange 심기 전 적 확인 반경, lungeTime 목을 뻗는 시간";
            s.icon = S("icon_flytrap"); s.mainSprite = S("flytrap_head"); s.subSprite = S("flytrap_closed"); s.effectSprite = S("flytrap_neck");
            s.color = GrassColor; s.finalColor = GrassFinalColor;
            s.levels = new[]
            {
                L("식인꽃 1송이: 가까이 온 적을 깨물고, 약한 적은 삼킨다", 22f, 7f, 1, 1.3f, 1, 6f, 2.5f, 0.6f, 1.5f, 1.2f),
                L("피해량 증가", 30f, 7f, 1, 1.3f, 1, 6f, 2.5f, 0.6f, 1.5f, 1.2f),
                L("꽃이 더 오래 버틴다", 30f, 7f, 1, 1.3f, 1, 8f, 2.5f, 0.6f, 1.5f, 1.2f),
                L("더 빨리 깨물고, 더 빨리 씹는다", 30f, 7f, 1, 1.3f, 1, 8f, 2.5f, 0.5f, 1.5f, 0.8f),
                L("식인꽃 2송이", 30f, 7f, 2, 1.3f, 1, 8f, 2.5f, 0.5f, 1.5f, 0.8f),
                L("더 큰 적도 삼킨다", 30f, 7f, 2, 1.3f, 1, 8f, 2.5f, 0.5f, 2.2f, 0.8f),
                L("거대 식인꽃: 머리 2개, 목이 더 길다", 38f, 7f, 2, 1.6f, 2, 8f, 3.2f, 0.5f, 2.2f, 0.8f),
            };
            s.extras = new[] { X("plantOffset", 1.6f), X("searchRange", 9f), X("lungeTime", 0.1f) };
        }

        /// <summary>가시 껍질 (구 잎날 회오리). 수치는 테스트 값.</summary>
        static void FillThornShield(SkillData s)
        {
            s.id = SkillId.ThornShield; s.displayName = "가시 껍질"; s.element = Element.Grass; s.kind = SkillKind.Normal; s.excludeFromStart = true;
            s.summary = "가시 껍질이 공격을 대신 막는다. 막을 때마다 가시가 터져 주변 적을 찌르고 밀어낸다. 껍질은 시간이 지나면 다시 찬다.";
            s.fieldGuide = "damage 막을 때 가시 피해 / cooldown 껍질 1겹이 다시 차는 시간 / count 최대 껍질 수 / area 가시 폭발 반지름\nspeed 밀어내는 힘 / duration 마지막 껍질이 깨질 때 속박 시간 / special2 마지막 껍질이 깨질 때 폭발 피해 배율(0=없음)\nextras: shellSize 껍질 표시 지름";
            s.icon = S("icon_thorn_shield"); s.mainSprite = S("thorn_shield"); s.subSprite = null; s.effectSprite = null;
            s.color = GrassColor; s.finalColor = GrassFinalColor;
            s.levels = new[]
            {
                L("가시 껍질: 공격 1번을 막고 가시가 터진다", 18f, 8f, 1, 1.8f, 4f, 0, 0, 0, 0, 0),
                L("가시 피해 증가", 27f, 8f, 1, 1.8f, 4f, 0, 0, 0, 0, 0),
                L("껍질 2겹", 27f, 8f, 2, 1.8f, 4f, 0, 0, 0, 0, 0),
                L("껍질이 더 빨리 다시 찬다", 27f, 6f, 2, 1.8f, 4f, 0, 0, 0, 0, 0),
                L("껍질 3겹", 27f, 6f, 3, 1.8f, 4f, 0, 0, 0, 0, 0),
                L("가시 피해·범위 증가", 40f, 6f, 3, 2.2f, 4f, 0, 0, 0, 0, 0),
                L("가시 요새: 마지막 껍질이 깨질 때 큰 가시 폭발, 주변 적을 묶는다", 48f, 5f, 3, 2.2f, 5f, 2f, 0, 0, 0, 3f),
            };
            s.extras = new[] { X("shellSize", 1.7f) };
        }

        /// <summary>세계수: 플레이어 발밑의 거점. 수치는 테스트 값.</summary>
        static void FillWorldTree(SkillData s)
        {
            s.id = SkillId.WorldTree; s.displayName = "세계수"; s.element = Element.Grass; s.kind = SkillKind.Ultimate;
            s.summary = "발밑에 거대한 나무가 솟아 거점이 된다. 거점 안에 있으면 계속 회복하고, 들어온 적은 뿌리에 묶여 체력을 빨린다.";
            s.fieldGuide = "damage 틱당 흡수 피해 / cooldown / area 거점 반지름 / duration / tickInterval / range 발동 전 적 확인 반경\nspecial 플레이어가 거점 안에 있을 때 틱당 회복량\nextras: finalBurstMul Lv.5 씨앗 폭풍 피해 배율(틱 피해 × 이 값)";
            s.icon = S("icon_world_tree"); s.mainSprite = S("world_tree"); s.subSprite = S("grove"); s.effectSprite = null;
            s.color = GrassColor; s.finalColor = GrassFinalColor;
            s.levels = new[]
            {
                L("세계수: 발밑에 거점. 안에 있으면 회복, 들어온 적은 묶고 체력을 빨아들인다", 5f, 18f, 1, 3.0f, 0, 7f, 8f, 0.6f, 1f, 0),
                L("거점 크기 증가", 5f, 18f, 1, 3.8f, 0, 7f, 8f, 0.6f, 1f, 0),
                L("흡수 피해 증가", 8f, 18f, 1, 3.8f, 0, 7f, 8f, 0.6f, 1f, 0),
                L("회복량 증가, 더 오래 선다", 8f, 18f, 1, 3.8f, 0, 8f, 8f, 0.6f, 1.5f, 0),
                L("생명의 나무: 사라질 때 씨앗 폭풍 (범위 안 모든 적에게 큰 피해)", 10f, 18f, 1, 3.8f, 0, 8f, 8f, 0.6f, 1.5f, 0),
            };
            s.extras = new[] { X("finalBurstMul", 4f) };
        }

        /// <summary>파도 (구 격류) 데이터. 수치는 테스트 값.</summary>
        static void FillWave(SkillData s)
        {
            s.id = SkillId.Torrent; s.displayName = "파도"; s.element = Element.Water; s.kind = SkillKind.Normal;
            s.summary = "적이 몰린 쪽으로 파도를 일으킨다. 닿은 적은 휩쓸려 함께 떠내려가고, 끝에서 부서지며 큰 피해를 준다.";
            s.fieldGuide = WaveFieldGuide;
            s.icon = S("icon_torrent"); s.mainSprite = S("torrent"); s.effectSprite = S("wave_crest"); s.subSprite = null;
            s.levels = new[]
            {
                L("적이 몰린 쪽으로 파도 1개", 20f, 8f, 1, 4f, 5.5f, 0f, 7f, 0f, 0f, 2f),
                L("파도 길이 증가", 20f, 8f, 1, 5.5f, 5.5f, 0f, 7f, 0f, 0f, 2f),
                L("부서질 때 피해 증가", 32f, 8f, 1, 5.5f, 5.5f, 0f, 7f, 0f, 0f, 2f),
                L("쿨타임 감소", 32f, 6.5f, 1, 5.5f, 5.5f, 0f, 7f, 0f, 0f, 2f),
                L(WaveLv5Text, 32f, 6.5f, 2, 5.5f, 5.5f, 0f, 7f, 0f, 0f, 2f),
                L("많이 휩쓸수록 크게 부서진다 (휩쓴 적 1마리당 +6%, 최대 15마리)", 32f, 6.5f, 2, 5.5f, 5.5f, 0f, 7f, 0f, 0.06f, 2f),
                L("해일: 더 길고 멀리 밀려가 크게 부서진다", 48f, 6.5f, 2, 7.5f, 6f, 0f, 9f, 0f, 0.06f, 3f),
            };
            s.extras = new[] { X("searchRange", 8f), X("captureThickness", 0.9f), X("crashThickness", 2f), X("crashBonusCap", 15f), X("waveDelay", 0.5f) };
        }

        const string WaveLv5Text = "같은 방향으로 파도 2개가 연달아";
        const string WaveFieldGuide =
            "damage 부서짐 피해 / cooldown / count 파도 수(같은 방향 연달아) / area 파도 길이 / speed 파도 속도(지속형 힘 상한 6 이하)\n" +
            "range 밀려가는 거리 / special 휩쓴 적 1마리당 부서짐 피해 증가율 / special2 닿는 순간 피해\n" +
            "extras: searchRange 방향 탐색 반경, captureThickness 붙잡는 두께, crashThickness 부서짐 두께, crashBonusCap 피해 증가 최대 마리 수, waveDelay 연달아 나가는 파도 간격(초)";

        [MenuItem("ElementMage/프로젝트 구성 다시 만들기 (수정한 수치 유지)")]
        static void BuildKeep()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Build(false);
            EditorSceneManager.OpenScene(ScenePath);
        }

        [MenuItem("ElementMage/모든 데이터를 기본값으로 초기화")]
        static void BuildReset()
        {
            if (!EditorUtility.DisplayDialog("데이터 초기화",
                    "스킬·적·설정 데이터를 모두 기본값으로 되돌립니다. Inspector에서 수정한 수치가 사라집니다.", "초기화", "취소")) return;
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Build(true);
            EditorSceneManager.OpenScene(ScenePath);
        }

        [MenuItem("ElementMage/게임 씬 열기")]
        static void OpenGameScene()
        {
            if (EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) EditorSceneManager.OpenScene(ScenePath);
        }

        /// <summary>명령줄(-executeMethod)용</summary>
        public static void BuildBatch()
        {
            Build(true);
            Debug.Log("ELEMENTMAGE_BUILD_DONE");
        }

        /// <summary>배치 모드용: 에디터를 열 때 자동으로 일어나는 데이터 갱신(Build(false) + Migrate)을 그대로 실행한다 (마이그레이션 검증용)</summary>
        public static void MigrateBatch()
        {
            var db = AssetDatabase.LoadAssetAtPath<GameDatabase>(DatabasePath);
            int before = db != null ? db.dataVersion : 0;
            Build(false);
            Migrate(before);
            Debug.Log("ELEMENTMAGE_MIGRATE_DONE from=" + before + " to=" + DataVersion);
        }

        public static void Build(bool overwriteData)
        {
            foreach (string dir in new[] { "Scripts", "Data", "Data/Skills", "Data/Passives", "Data/Enemies", "Data/Stages", "Data/Equipment", "Prefabs", "Scenes", "Art", "Art/Sprites", "Art/Icons" })
                Directory.CreateDirectory(Root + "/" + dir);
            AssetDatabase.Refresh();

            ConfigureSprites();
            Material material = BuildMaterial();
            GameDatabase db = BuildData(overwriteData, material);
            BuildScene(db, overwriteData);
            ApplyProjectSettings();
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
        }

        // ------------------------------------------------------------------ 스프라이트

        static void ConfigureSprites()
        {
            string[] guids = AssetDatabase.FindAssets("t:Texture2D", new[] { SpriteDir, IconDir });
            foreach (string guid in guids)
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                var importer = AssetImporter.GetAtPath(path) as TextureImporter;
                if (importer == null) continue;
                string name = Path.GetFileNameWithoutExtension(path);
                bool nineSlice = name.StartsWith("ui_");

                importer.textureType = TextureImporterType.Sprite;
                importer.spriteImportMode = SpriteImportMode.Single;
                importer.spritePixelsPerUnit = 100f;
                importer.mipmapEnabled = true;   // 화면에서는 원본보다 작게 보이므로 밉맵으로 외곽선의 계단 현상을 줄인다
                importer.filterMode = FilterMode.Bilinear;
                importer.alphaIsTransparency = true;
                importer.wrapMode = TextureWrapMode.Clamp;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.maxTextureSize = 1024;
                importer.spriteBorder = nineSlice ? new Vector4(32f, 32f, 32f, 32f) : Vector4.zero;

                var settings = new TextureImporterSettings();
                importer.ReadTextureSettings(settings);
                settings.spriteMeshType = SpriteMeshType.FullRect;
                settings.spriteAlignment = (int)SpriteAlignment.Center;
                importer.SetTextureSettings(settings);
                importer.SaveAndReimport();
            }
        }

        static Sprite S(string name)
        {
            Sprite s = AssetDatabase.LoadAssetAtPath<Sprite>(SpriteDir + "/" + name + ".png");
            if (s == null) s = AssetDatabase.LoadAssetAtPath<Sprite>(IconDir + "/" + name + ".png");
            if (s == null) s = AssetDatabase.LoadAssetAtPath<Sprite>(Root + "/Art/UI/" + name + ".png");
            if (s == null) s = AssetDatabase.LoadAssetAtPath<Sprite>(Root + "/Art/Stage/" + name + ".png");
            if (s == null) Debug.LogWarning("스프라이트 없음: " + name);
            return s;
        }

        static Material BuildMaterial()
        {
            const string path = Root + "/Art/SpriteUnlit.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat != null) return mat;
            Shader shader = Shader.Find("Universal Render Pipeline/2D/Sprite-Unlit-Default");
            if (shader == null) shader = Shader.Find("Sprites/Default");
            mat = new Material(shader);
            AssetDatabase.CreateAsset(mat, path);
            return mat;
        }

        // ------------------------------------------------------------------ 데이터

        static T LoadOrCreate<T>(string path, out bool created) where T : ScriptableObject
        {
            var asset = AssetDatabase.LoadAssetAtPath<T>(path);
            created = asset == null;
            if (created)
            {
                asset = ScriptableObject.CreateInstance<T>();
                AssetDatabase.CreateAsset(asset, path);
            }
            return asset;
        }

        static SkillLevelStats L(string description, float damage, float cooldown, int count, float area,
            float speed = 0f, float duration = 0f, float range = 0f, float tick = 0f, float special = 0f, float special2 = 0f)
        {
            return new SkillLevelStats
            {
                description = description, damage = damage, cooldown = cooldown, count = count, area = area,
                speed = speed, duration = duration, range = range, tickInterval = tick, special = special, special2 = special2
            };
        }

        static ExtraParam X(string key, float value) => new ExtraParam { key = key, value = value };

        static GameDatabase BuildData(bool overwrite, Material material)
        {
            GameConfig config = LoadOrCreate<GameConfig>(DataDir + "/GameConfig.asset", out bool configCreated);
            if (overwrite && !configCreated)
            {
                // 기본값으로 되돌리기: 새 인스턴스의 값을 덮어쓴다
                var fresh = ScriptableObject.CreateInstance<GameConfig>();
                EditorUtility.CopySerialized(fresh, config);
                config.name = "GameConfig";
                Object.DestroyImmediate(fresh);
            }
            EditorUtility.SetDirty(config);

            Color fire = new Color(0.94f, 0.48f, 0.2f);
            Color blue = new Color(0.25f, 0.52f, 0.9f);
            Color water = new Color(0.2f, 0.62f, 0.76f);
            Color deepWater = new Color(0.16f, 0.46f, 0.7f);
            Color grass = new Color(0.44f, 0.74f, 0.34f);
            Color grassFinal = new Color(0.66f, 0.86f, 0.4f);

            // ---- 패시브
            PassiveData pArea = Passive("Passive_Area", PassiveType.Area, "광역 강화", "icon_area", 0.08f, "모든 스킬 범위 +{0}%", overwrite);
            PassiveData pDamage = Passive("Passive_Damage", PassiveType.Damage, "마력 증폭", "icon_damage", 0.08f, "모든 스킬 피해 +{0}%", overwrite);
            PassiveData pCooldown = Passive("Passive_Cooldown", PassiveType.Cooldown, "신속 영창", "icon_cooldown", 0.05f, "스킬 쿨타임 -{0}%", overwrite);
            PassiveData pSpeed = Passive("Passive_MoveSpeed", PassiveType.MoveSpeed, "바람 걸음", "icon_speed", 0.06f, "이동속도 +{0}%", overwrite);

            var skills = new List<SkillData>();

            // ---- 불 일반기
            skills.Add(Skill("Skill_Fireball", overwrite, s =>
            {
                s.id = SkillId.Fireball; s.displayName = "화염구"; s.element = Element.Fire; s.kind = SkillKind.Normal;
                s.summary = "가장 가까운 적에게 화염구를 발사한다. 충돌하면 범위 폭발.";
                s.fieldGuide = "damage 폭발 피해 / cooldown / count 발사 수 / area 폭발 반지름 / speed 탄속 / range 사거리\nspecial 두 번째 폭발 피해 배율(0=없음) / special2 두 번째 폭발 반지름 배율\nextras: fanAngle 부채꼴 간격(도), secondExplosionDelay 두 번째 폭발 지연";
                s.icon = S("icon_fireball"); s.mainSprite = S("fireball"); s.color = fire; s.finalColor = blue;
                s.levels = new[]
                {
                    L("화염구 1발. 충돌 시 범위 폭발", 12, 1.4f, 1, 1.0f, 9, 0, 9, 0, 0f),
                    L("피해량 증가", 17, 1.4f, 1, 1.0f, 9, 0, 9, 0, 0f),
                    L("화염구 3발을 부채꼴로 발사", 17, 1.4f, 3, 1.0f, 9, 0, 9, 0, 0f),
                    L("폭발 범위 증가", 17, 1.4f, 3, 1.5f, 9, 0, 9, 0, 0f),
                    L("피해량 추가 증가", 23, 1.4f, 3, 1.5f, 9, 0, 9, 0, 0f),
                    L("발동 주기 감소", 23, 1.0f, 3, 1.5f, 9, 0, 9, 0, 0f),
                    L("폭발 직후 푸른 화염의 두 번째 큰 폭발", 23, 1.0f, 3, 1.5f, 9, 0, 9, 0, 1.1f, 1.8f),
                };
                s.extras = new[] { X("fanAngle", 18f), X("secondExplosionDelay", 0.25f) };
            }));

            skills.Add(Skill("Skill_FlameSword", overwrite, s =>
            {
                s.id = SkillId.FlameSword; s.displayName = "화염검"; s.element = Element.Fire; s.kind = SkillKind.Normal;
                s.summary = "이동 방향 전방을 화염검으로 크게 벤다.";
                s.fieldGuide = "damage 참격 1회 피해 / cooldown / count 연속 베기 횟수 / area 검 사거리(반지름)\nspeed 검기 속도 / range 검기 사거리 / special 검기 피해 배율(0=검기 없음) / special2 참격 각도(360=검무)\nextras: comboInterval 연속 베기 간격, hitReach 칼끝 너머로 더 닿는 거리, hitAngle 더 넓게 맞는 각도, hitNear 각도와 상관없이 맞는 거리, hitTime 늦게 들어온 적도 맞는 시간";
                s.icon = S("icon_flame_sword"); s.mainSprite = S("slash"); s.effectSprite = S("sword_wave"); s.color = fire; s.finalColor = blue;
                s.levels = new[]
                {
                    L("전방 화염검 참격", 18f, 1.6f, 1, 2.5f, 12, 0, 8.5f, 0, 0, 180),
                    L("피해량 증가", 26f, 1.6f, 1, 2.5f, 12, 0, 8.5f, 0, 0, 180),
                    L("화염 검기 발사", 26f, 1.6f, 1, 2.5f, 12, 0, 8.5f, 0, 0.6f, 180),
                    L("검 크기 및 사거리 증가", 26f, 1.6f, 1, 3.4f, 12, 0, 11, 0, 0.6f, 180),
                    // Lv.5: 공격 횟수가 2배가 되므로 공격당 피해 계수를 낮춰 DPS 급등을 막는다
                    L("2연속 베기. 두 참격 모두 검기 발사", 18f, 1.6f, 2, 3.4f, 12, 0, 11, 0, 0.6f, 180),
                    L("피해량 추가 증가", 25f, 1.6f, 2, 3.4f, 12, 0, 11, 0, 0.6f, 180),
                    L("푸른 화염의 360도 검무", 30f, 1.6f, 2, 3.6f, 12, 0, 11, 0, 0.6f, 360),
                };
                s.extras = new[] { X("comboInterval", 0.22f), X("hitReach", 0.7f), X("hitAngle", 50f), X("hitNear", 1.1f), X("hitTime", 0.16f) };
            }));

            skills.Add(Skill("Skill_FlameRing", overwrite, s =>
            {
                s.id = SkillId.FlameRing; s.displayName = "화염 고리"; s.element = Element.Fire; s.kind = SkillKind.Normal;
                s.summary = "화염 고리가 화면 안을 돌아다니며 경계에서 튕긴다. 적을 관통한다.";
                s.fieldGuide = "damage 1회 피해 / count 고리 수 / area 고리 반지름 / speed 이동속도 / tickInterval 적별 재피격 간격\nspecial 반사 팽창 배율(0=없음) / special2 푸른 화염 속도·피해 배율(0=없음) / duration 푸른 화염 지속\nextras: expandDuration 팽창 시간, blueCooldown Lv.7 재발동 대기(0으로 확정), boundsScale 전투 영역 크기(화면 대비)";
                s.icon = S("icon_flame_ring"); s.mainSprite = S("flame_ring"); s.effectSprite = S("flame_ring_blue"); s.color = fire; s.finalColor = blue;
                s.levels = new[]
                {
                    L("반사 이동하는 화염 고리 1개", 10f, 0, 1, 1.25f, 5f, 0, 0, 0.4f),
                    L("피해량 증가", 14f, 0, 1, 1.25f, 5f, 0, 0, 0.4f),
                    L("고리 크기 및 이동속도 증가", 14f, 0, 1, 1.6f, 6.5f, 0, 0, 0.4f),
                    L("화염 고리 2개", 14f, 0, 2, 1.6f, 6.5f, 0, 0, 0.4f),
                    L("피해량 추가 증가", 19f, 0, 2, 1.6f, 6.5f, 0, 0, 0.4f),
                    L("경계에서 반사할 때 순간 팽창", 19f, 0, 2, 1.6f, 6.5f, 0, 0, 0.4f, 1.6f),
                    L("고리가 적을 처치하면 일정 시간 푸른 화염 (속도·피해 증가)", 20f, 0, 2, 1.6f, 6.5f, 4f, 0, 0.4f, 1.6f, 1.5f),
                };
                s.extras = new[] { X("expandDuration", 0.5f), X("blueCooldown", 0f), X("boundsScale", 0.95f) };
            }));

            skills.Add(Skill("Skill_Meteor", overwrite, s =>
            {
                s.id = SkillId.Meteor; s.displayName = "운석"; s.element = Element.Fire; s.kind = SkillKind.Normal;
                s.summary = "적이 몰린 곳에 운석이 떨어져 넓은 범위를 폭격한다.";
                s.fieldGuide = "damage 폭발 피해 / cooldown / count 운석 수 / area 폭발 반지름 / duration 낙하 시간\ntickInterval 운석 사이 간격 / range 대상 탐색 반경";
                s.icon = S("icon_meteor"); s.mainSprite = S("meteor"); s.subSprite = S("meteor_blue"); s.color = fire; s.finalColor = blue;
                s.levels = new[]
                {
                    L("운석 1개 낙하", 30f, 5f, 1, 1.6f, 0, 0.7f, 6.5f, 0.35f),
                    L("피해량 증가", 42f, 5f, 1, 1.6f, 0, 0.7f, 6.5f, 0.35f),
                    L("운석 3개 순차 낙하", 42f, 5f, 3, 1.6f, 0, 0.7f, 6.5f, 0.35f),
                    L("운석 크기 및 폭발 범위 증가", 42f, 5f, 3, 2.2f, 0, 0.7f, 6.5f, 0.35f),
                    L("피해량 추가 증가", 56f, 5f, 3, 2.2f, 0, 0.7f, 6.5f, 0.35f),
                    L("운석 5개 순차 낙하", 56f, 5f, 5, 2.2f, 0, 0.7f, 6.5f, 0.35f),
                    L("푸른 화염 운석. 체급·폭발 화력 강화, 큰 화염 파동", 70f, 5f, 5, 2.8f, 0, 0.7f, 6.5f, 0.35f),
                };
            }));

            // ---- 물 일반기
            skills.Add(Skill("Skill_WaterSwarm", overwrite, s =>
            {
                s.id = SkillId.WaterSwarm; s.displayName = "수류 군집"; s.element = Element.Water; s.kind = SkillKind.Normal;
                s.summary = "물방울 무리가 곡선으로 헤엄치며 적을 차례로 타격한다.";
                s.fieldGuide = "damage 물방울 1개당 피해 / count 물방울 수 / area 군집 반지름 / speed 이동속도\nrange 플레이어로부터의 추적 한계 / tickInterval 적별 재피격 간격 / special 선회 속도(도/초)";
                s.icon = S("icon_water_swarm"); s.mainSprite = S("droplet"); s.subSprite = S("water_blade"); s.color = water; s.finalColor = water;
                s.levels = new[]
                {
                    L("물방울 3개", 3.4f, 0, 3, 0.7f, 7f, 0, 8, 0.35f, 300),
                    L("피해량 증가", 4.8f, 0, 3, 0.7f, 7f, 0, 8, 0.35f, 300),
                    L("물방울 5개", 4.8f, 0, 5, 0.8f, 7f, 0, 8, 0.35f, 300),
                    L("군집 이동속도 증가", 4.8f, 0, 5, 0.8f, 9.5f, 0, 8, 0.35f, 360),
                    L("피해량 추가 증가", 6.2f, 0, 5, 0.8f, 9.5f, 0, 8, 0.35f, 360),
                    L("물방울 7개", 6.2f, 0, 7, 0.9f, 9.5f, 0, 8, 0.35f, 360),
                    L("날카롭고 길쭉한 수류. 이동속도·공격력 강화", 7f, 0, 7, 1.0f, 12.5f, 0, 8, 0.35f, 420),
                };
            }));

            skills.Add(Skill("Skill_WaterJet", overwrite, s =>
            {
                s.id = SkillId.WaterJet; s.displayName = "수압 분출"; s.element = Element.Water; s.kind = SkillKind.Normal;
                s.summary = "무작위 방향으로 물줄기를 분사해 적을 밀어낸다.";
                s.fieldGuide = "damage 틱당 피해 / cooldown / count 줄기 수 / area 분사 폭 / range 사거리 / duration 분사 시간\ntickInterval / speed 밀어내는 힘 / special 파동 피해 배율(0=없음) / special2 파동 간격\nextras: angleJitter 줄기 각도 흔들림, pulseTravelTime 파동이 끝까지 가는 시간";
                s.icon = S("icon_water_jet"); s.mainSprite = S("jet"); s.effectSprite = S("jet_pulse"); s.color = water; s.finalColor = water;
                s.levels = new[]
                {
                    L("무작위 방향 수압 1개", 5f, 4f, 1, 1.0f, 3.5f, 2.5f, 5f, 0.25f),
                    L("피해량 증가", 7f, 4f, 1, 1.0f, 3.5f, 2.5f, 5f, 0.25f),
                    L("분사 폭 및 사거리 증가", 7f, 4f, 1, 1.4f, 3.5f, 2.5f, 6.5f, 0.25f),
                    L("수압 2개 동시 분출", 7f, 4f, 2, 1.4f, 3.5f, 2.5f, 6.5f, 0.25f),
                    L("피해량 추가 증가", 10f, 4f, 2, 1.4f, 3.5f, 2.5f, 6.5f, 0.25f),
                    L("수압 3개 동시 분출", 10f, 4f, 3, 1.4f, 3.5f, 2.5f, 6.5f, 0.25f),
                    L("압축 수압 파동이 물줄기를 따라 진행하는 맥동 분사", 11f, 4f, 3, 1.4f, 3.5f, 2.5f, 6.5f, 0.25f, 2.5f, 0.6f),
                };
                s.extras = new[] { X("angleJitter", 25f), X("pulseTravelTime", 0.35f) };
            }));

            skills.Add(Skill("Skill_Torrent", overwrite, s =>
            {
                FillWave(s);
                s.color = deepWater; s.finalColor = water;
            }));

            skills.Add(Skill("Skill_Rain", overwrite, s =>
            {
                s.id = SkillId.Rain; s.displayName = "소나기"; s.element = Element.Water; s.kind = SkillKind.Normal;
                s.summary = "적이 몰린 곳에 소나기를 내려 범위 안의 적에게 지속 피해를 준다.";
                s.fieldGuide = "damage 틱당 피해 / cooldown / count 소나기 수 / area 반지름 / duration / tickInterval 타격 주기 / range 탐색 반경";
                s.icon = S("icon_rain"); s.mainSprite = S("rain_streak"); s.color = water; s.finalColor = deepWater;
                s.levels = new[]
                {
                    L("소나기 1개", 5f, 7f, 1, 2.0f, 0, 4f, 7f, 0.5f),
                    L("피해량 증가", 7f, 7f, 1, 2.0f, 0, 4f, 7f, 0.5f),
                    L("비가 내리는 범위 확대", 7f, 7f, 1, 2.8f, 0, 4f, 7f, 0.5f),
                    L("서로 다른 밀집 지역에 소나기 2개", 7f, 7f, 2, 2.8f, 0, 4f, 7f, 0.5f),
                    L("타격 주기 감소", 7f, 7f, 2, 2.8f, 0, 4f, 7f, 0.35f),
                    L("쿨타임 감소", 7f, 5.5f, 2, 2.8f, 0, 4f, 7f, 0.35f),
                    L("집중 호우: 굵은 빗줄기. 직접 피해 크게 강화", 12f, 5.5f, 2, 2.8f, 0, 4f, 7f, 0.35f),
                };
            }));

            // ---- 풀 일반기 (수치는 전부 테스트 값)
            skills.Add(Skill("Skill_VineChain", overwrite, s =>
            {
                s.id = SkillId.VineChain; s.displayName = "덩굴 사슬"; s.element = Element.Grass; s.kind = SkillKind.Normal;
                s.summary = "가장 가까운 적을 덩굴로 붙잡고 옆의 적으로 차례로 이어 간다. 맞은 적은 잠깐 묶인다.";
                s.fieldGuide = "damage 마디당 피해 / cooldown / count 사슬 수 / area 다음 적으로 건너뛰는 거리 / range 첫 적 탐색 반경\nduration 속박 시간 / special 사슬 하나가 잇는 적 수 / special2 가시 폭발 반지름(0=없음)\nextras: hopDelay 마디 사이 간격, thornDamageRatio 가시 폭발 피해 비율";
                s.icon = S("icon_vine_chain"); s.mainSprite = S("vine"); s.color = grass; s.finalColor = grassFinal;
                s.levels = new[]
                {
                    L("덩굴 사슬 1줄 (적 4마리)", 13f, 2.2f, 1, 3.0f, 0, 0.6f, 7f, 0, 4f, 0),
                    L("피해량 증가", 18f, 2.2f, 1, 3.0f, 0, 0.6f, 7f, 0, 4f, 0),
                    L("사슬이 잇는 적 5마리", 18f, 2.2f, 1, 3.0f, 0, 0.6f, 7f, 0, 5f, 0),
                    L("속박 시간 증가", 18f, 2.2f, 1, 3.0f, 0, 1.0f, 7f, 0, 5f, 0),
                    L("다른 적에서 시작하는 사슬 2줄", 18f, 2.2f, 2, 3.0f, 0, 1.0f, 7f, 0, 5f, 0),
                    L("피해량 추가 증가", 25f, 2.2f, 2, 3.0f, 0, 1.0f, 7f, 0, 5f, 0),
                    L("가시 덩굴: 더 길게 잇고, 마디마다 가시가 터진다", 30f, 1.8f, 2, 3.4f, 0, 1.0f, 7f, 0, 6f, 1.0f),
                };
                s.extras = new[] { X("hopDelay", 0.07f), X("thornDamageRatio", 0.6f) };
            }));

            skills.Add(Skill("Skill_Bramble", overwrite, FillBramble));
            skills.Add(Skill("Skill_Flytrap", overwrite, FillFlytrap));
            skills.Add(Skill("Skill_ThornShield", overwrite, FillThornShield));

            // ---- 전용 궁극기 (최대 Lv.5)
            skills.Add(Skill("Skill_WorldTree", overwrite, FillWorldTree));

            skills.Add(Skill("Skill_FirePillar", overwrite, s =>
            {
                s.id = SkillId.FirePillar; s.displayName = "화염 기둥"; s.element = Element.Fire; s.kind = SkillKind.Ultimate;
                s.summary = "체력이 높은 적을 쫓아가는 화염 기둥. 같은 적이 안에 오래 있을수록 피해가 오른다.";
                s.fieldGuide = "damage 틱당 피해 / cooldown / area 반지름 / speed 추적 속도 / duration / tickInterval / range 대상 탐색 반경\nspecial 초당 누적 화력 상승량 / special2 누적 화력 최대 보너스(1.5 = +150%)\nextras: evolutionMaxRadius 대화염 기둥 크기 상한, evolutionRampFactor 진화 시 누적 화력 계수(0이면 누적 제거)";
                s.icon = S("icon_fire_pillar"); s.mainSprite = S("pillar"); s.subSprite = S("pillar_blue"); s.color = fire; s.finalColor = blue;
                s.levels = new[]
                {
                    L("추적 화염 기둥 + 약한 누적 화력", 8f, 12f, 1, 1.8f, 2.2f, 8f, 10f, 0.25f, 0.15f, 0.6f),
                    L("피해 증가", 11f, 12f, 1, 1.8f, 2.2f, 8f, 10f, 0.25f, 0.15f, 0.6f),
                    L("추적속도 증가", 11f, 12f, 1, 1.8f, 3.2f, 8f, 10f, 0.25f, 0.15f, 0.6f),
                    L("누적 화력 강화 (상승 속도·최대치 증가)", 11f, 12f, 1, 1.8f, 3.2f, 8f, 10f, 0.25f, 0.3f, 1.5f),
                    L("푸른 화염 기둥: 크기·기본 피해 강화", 14.5f, 12f, 1, 2.3f, 3.2f, 8f, 10f, 0.25f, 0.3f, 1.5f),
                };
                s.extras = new[] { X("evolutionMaxRadius", 4.6f), X("evolutionRampFactor", 0.5f) };
                s.hasEvolution = true;
                s.evolutionName = "대화염 기둥";
                s.evolutionDescription = "범위가 크게 늘어난 거대한 화염 기둥.\n대신 느리게 움직이고 누적 화력이 약해진다.";
                s.evolutionIcon = S("icon_great_pillar");
                s.evolutionRequiredPassive = pArea;
                // 진화 데이터 세트: Lv.5 기준에서 범위↑ 이동속도↓ (누적 화력 약화는 evolutionRampFactor)
                s.evolutionStats = L("대화염 기둥", 14.5f, 12f, 1, 3f, 1.8f, 8f, 10f, 0.25f, 0.3f, 1.5f);
            }));

            skills.Add(Skill("Skill_AbyssVortex", overwrite, s =>
            {
                s.id = SkillId.AbyssVortex; s.displayName = "심해 소용돌이"; s.element = Element.Water; s.kind = SkillKind.Ultimate;
                s.summary = "적을 나선형으로 중심에 끌어당기는 소용돌이. 중심에 가까울수록 자주 타격한다.";
                s.fieldGuide = "damage 타격당 피해 / cooldown / area 반지름 / speed 흡입력 / duration / tickInterval 가장자리 타격 간격 / range 탐색 반경\nspecial 심연의 붕괴 기본 피해(0=없음) / special2 붕괴 시 적 1마리당 피해 증가율\nextras: minTickInterval 타격 주기 하한, coreRadiusRatio 중심부 크기 비율, tangentialSpeed 회전 힘, collapseEnemyCap 붕괴 피해 적 수 상한, scatterSpeed 흩뿌리는 속도";
                s.icon = S("icon_abyss_vortex"); s.mainSprite = S("vortex"); s.color = water; s.finalColor = water;
                s.levels = new[]
                {
                    L("기본 소용돌이 (나선 흡입)", 7f, 14f, 1, 3.0f, 2.5f, 6f, 8f, 0.8f),
                    L("범위 증가", 7f, 14f, 1, 4.0f, 2.5f, 6f, 8f, 0.8f),
                    L("기본 피해 증가", 10f, 14f, 1, 4.0f, 2.5f, 6f, 8f, 0.8f),
                    L("흡입력 증가", 10f, 14f, 1, 4.0f, 4.0f, 6f, 8f, 0.8f),
                    L("심연의 붕괴: 종료 시 중심부 폭발, 끌려온 적이 많을수록 강해지고 적을 흩뿌린다", 10f, 14f, 1, 4.0f, 4.0f, 6f, 8f, 0.8f, 40f, 0.1f),
                };
                s.extras = new[] { X("minTickInterval", 0.2f), X("coreRadiusRatio", 0.3f), X("tangentialSpeed", 3f), X("collapseEnemyCap", 15f), X("scatterSpeed", 9f) };
            }));

            // ---- 적 (모두 같은 스크립트, 수치만 다름)
            EnemyData slime = Enemy("Enemy_Slime", "슬라임", "slime", 10f, 2.1f, 4f, 0.38f, 1.32f, 1, false, overwrite);
            EnemyData bat = Enemy("Enemy_Bat", "그늘나방", "bat", 7f, 3.2f, 3f, 0.32f, 1.5f, 2, false, overwrite);
            EnemyData golem = Enemy("Enemy_Golem", "골렘", "golem", 45f, 1.6f, 8f, 0.55f, 2f, 5, false, overwrite);
            EnemyData boss = Enemy("Enemy_Boss", "이끼뿔", "boss", 26000f, 1.6f, 20f, 1.25f, 4.1f, 0, true, overwrite);
            Attacks(boss, "", BossAttack.Dash, BossAttack.Sweep, BossAttack.March);
            // 화염 맵에만 나오는 몬스터와 보스
            EnemyData coal = Enemy("Enemy_Coal", "숯사람", "coal_0", 16f, 2.1f, 5f, 0.4f, 1.75f, 3, false, overwrite);
            EnemyData volcano = Enemy("Enemy_Volcano", "화산뿔", "volcano_0", 26000f, 1.6f, 20f, 1.25f, 4.4f, 0, true, overwrite);
            Attacks(volcano, "foe_fire", BossAttack.Dash, BossAttack.Eruption, BossAttack.Nova);
            // 2챕터부터 나오는 몬스터와 보스
            EnemyData burr = Enemy("Enemy_Burr", "밤송이", "burr_grass_0", 18f, 1.9f, 6f, 0.42f, 1.7f, 3, false, overwrite);
            Trait(burr, EnemyTrait.Roll, 5f, 0.55f, 6f, 0.85f, 4f, 6f, overwrite);
            EnemyData capling = Enemy("Enemy_Capling", "아기 갓머리", "cap_grass_0", 8f, 2.5f, 4f, 0.28f, 1.05f, 1, false, overwrite);
            EnemyData cap = Enemy("Enemy_Cap", "갓머리", "cap_grass_0", 26f, 1.5f, 7f, 0.48f, 1.95f, 3, false, overwrite);
            Trait(cap, EnemyTrait.Split, 5f, 0.5f, 6f, 0.8f, 3.5f, 6f, overwrite);
            if (cap.splitInto == null) cap.splitInto = capling;
            EnemyData jelly = Enemy("Enemy_Jelly", "달해파리", "jelly_grass_0", 15f, 1.7f, 5f, 0.42f, 1.75f, 4, false, overwrite);
            Trait(jelly, EnemyTrait.Shoot, 5.5f, 0.5f, 4.2f, 0.8f, 4.2f, 7f, overwrite);
            if (jelly.shot == null) jelly.shot = S("foe_shot");
            EnemyData wolf = Enemy("Enemy_Wolf", "그믐늑대", "wolf_grass_0", 14f, 2.7f, 7f, 0.42f, 1.95f, 3, false, overwrite);
            Trait(wolf, EnemyTrait.Pounce, 3.2f, 0.4f, 7.5f, 0.38f, 3f, 6f, overwrite);
            if (overwrite || wolf.packSize <= 1) wolf.packSize = 3;
            EnemyData mouse = Enemy("Enemy_Mouse", "숲쥐", "mouse_grass_0", 5f, 2.7f, 2f, 0.26f, 1.25f, 1, false, overwrite);
            if (overwrite || mouse.packSize <= 1) { mouse.packSize = 4; mouse.orbDropChance = 0.45f; }
            EnemyData pod = Enemy("Enemy_Pod", "봉숭이", "pod_grass_0", 14f, 1.9f, 4f, 0.42f, 1.75f, 3, false, overwrite);
            Trait(pod, EnemyTrait.Burst, 1.6f, 0.8f, 6f, 0.8f, 3.5f, 12f, overwrite);
            EnemyData lantern = Enemy("Enemy_Lantern", "떠돌이 등불", "lantern_grass_0", 13f, 2.5f, 5f, 0.4f, 1.7f, 3, false, overwrite);
            Trait(lantern, EnemyTrait.Orbit, 3.6f, 0.5f, 6f, 5f, 3.5f, 6f, overwrite);
            EnemyData snail = Enemy("Enemy_Snail", "달팽이", "snail_grass_0", 38f, 1.15f, 7f, 0.55f, 2.3f, 5, false, overwrite);
            if (overwrite || snail.trait == EnemyTrait.None) { snail.orbDropChance = 0.6f; snail.orbTier = 1; }
            Trait(snail, EnemyTrait.Hide, 5f, 0.5f, 6f, 2.4f, 3.5f, 6f, overwrite);
            EnemyData owl = Enemy("Enemy_Owl", "안개깃", "owl_grass_0", 26000f, 1.6f, 20f, 1.25f, 4.5f, 0, true, overwrite);
            Attacks(owl, "foe_feather", BossAttack.Volley, BossAttack.Swoop, BossAttack.Gust);
            EnemyData tortoise = Enemy("Enemy_Tortoise", "바위등", "tortoise_grass_0", 26000f, 1.4f, 20f, 1.3f, 4.7f, 0, true, overwrite);
            Attacks(tortoise, "", BossAttack.Quake, BossAttack.Roll, BossAttack.Rockfall);
            EnemyData toad = Enemy("Enemy_Toad", "달두꺼비", "toad_grass_0", 26000f, 1.4f, 20f, 1.3f, 4.6f, 0, true, overwrite);
            Attacks(toad, "foe_shot", BossAttack.Leap, BossAttack.Volley, BossAttack.Tongue);
            EnemyData elder = Enemy("Enemy_Elder", "그믐나무", "elder_grass_0", 26000f, 1.3f, 20f, 1.25f, 4.8f, 0, true, overwrite);
            Attacks(elder, "foe_feather", BossAttack.Roots, BossAttack.Volley, BossAttack.Quake);

            // ---- 정예: 뿔을 물려받은 커다란 몬스터. 죽으면 보물상자를 떨어뜨린다
            EnemyData eliteSlime = Enemy("Enemy_EliteSlime", "뿔 돋은 슬라임", "elite_slime_0", 300f, 2.1f, 10f, 0.75f, 3f, 25, false, overwrite, true);
            EnemyData eliteBat = Enemy("Enemy_EliteBat", "뿔 돋은 그늘나방", "elite_moth_0", 300f, 2.6f, 10f, 0.7f, 2.8f, 25, false, overwrite, true);
            EnemyData eliteGolem = Enemy("Enemy_EliteGolem", "뿔 돋은 골렘", "elite_golem_0", 300f, 1.7f, 15f, 0.95f, 3.6f, 40, false, overwrite, true);

            LinkLooks(slime, 0.3f, "slime slime_01 slime slime_01 slime slime_01 slime slime_01 slime slime_02",
                "slime_10 slime_11 slime_10 slime_11 slime_10 slime_11 slime_10 slime_11 slime_10 slime_12");
            LinkLooks(bat, 0.075f, "bat moth_1 moth_2 moth_1");
            LinkLooks(golem, 0.24f, "golem_1 golem golem_2 golem");
            LinkLooks(boss, 0.24f, "boss_1 boss boss_2 boss");
            LinkLooks(eliteSlime, 0.3f, "elite_slime_0 elite_slime_1 elite_slime_0 elite_slime_1 elite_slime_0 elite_slime_1 elite_slime_0 elite_slime_1 elite_slime_0 elite_slime_2");
            LinkLooks(eliteBat, 0.075f, "elite_moth_0 elite_moth_1 elite_moth_2 elite_moth_1");
            LinkLooks(eliteGolem, 0.24f, "elite_golem_1 elite_golem_0 elite_golem_2 elite_golem_0");
            LinkLooks(coal, 0.14f, "coal_1 coal_0 coal_2 coal_0");
            LinkLooks(volcano, 0.24f, "volcano_1 volcano_0 volcano_2 volcano_0");
            LinkLooks(burr, 0.14f, "burr_grass_1 burr_grass_0 burr_grass_2 burr_grass_0");
            LinkLooks(capling, 0.11f, "cap_grass_1 cap_grass_0 cap_grass_2 cap_grass_0");
            LinkLooks(cap, 0.16f, "cap_grass_1 cap_grass_0 cap_grass_2 cap_grass_0");
            LinkLooks(jelly, 0.3f, "jelly_grass_1 jelly_grass_0 jelly_grass_2 jelly_grass_0");
            LinkLooks(wolf, 0.1f, "wolf_grass_1 wolf_grass_0 wolf_grass_2 wolf_grass_0");
            LinkLooks(mouse, 0.09f, "mouse_grass_1 mouse_grass_0 mouse_grass_2 mouse_grass_0");
            LinkLooks(pod, 0.14f, "pod_grass_1 pod_grass_0 pod_grass_2 pod_grass_0");
            LinkLooks(lantern, 0.2f, "lantern_grass_1 lantern_grass_0 lantern_grass_2 lantern_grass_0");
            LinkLooks(snail, 0.28f, "snail_grass_1 snail_grass_0 snail_grass_2 snail_grass_0");
            LinkLooks(owl, 0.24f, "owl_grass_1 owl_grass_0 owl_grass_2 owl_grass_0");
            LinkLooks(tortoise, 0.26f, "tortoise_grass_1 tortoise_grass_0 tortoise_grass_2 tortoise_grass_0");
            LinkLooks(toad, 0.28f, "toad_grass_1 toad_grass_0 toad_grass_2 toad_grass_0");
            LinkLooks(elder, 0.28f, "elder_grass_1 elder_grass_0 elder_grass_2 elder_grass_0");
            // 맵의 속성을 따르는 모습. 풀 맵에서는 위의 기본 모습을 쓴다
            const string All = "water frost fire";
            LinkElementLooks(slime, All, "slime_#_00 slime_#_01 slime_#_00 slime_#_01 slime_#_00 slime_#_01 slime_#_00 slime_#_01 slime_#_00 slime_#_02",
                "slime_#_10 slime_#_11 slime_#_10 slime_#_11 slime_#_10 slime_#_11 slime_#_10 slime_#_11 slime_#_10 slime_#_12");
            LinkElementLooks(bat, All, "moth_#_0 moth_#_1 moth_#_2 moth_#_1");
            LinkElementLooks(golem, All, "golem_#_1 golem_#_0 golem_#_2 golem_#_0");
            LinkElementLooks(eliteSlime, All, "elite_slime_#_0 elite_slime_#_1 elite_slime_#_0 elite_slime_#_1 elite_slime_#_0 elite_slime_#_1 elite_slime_#_0 elite_slime_#_1 elite_slime_#_0 elite_slime_#_2");
            LinkElementLooks(eliteBat, All, "elite_moth_#_0 elite_moth_#_1 elite_moth_#_2 elite_moth_#_1");
            LinkElementLooks(eliteGolem, All, "elite_golem_#_1 elite_golem_#_0 elite_golem_#_2 elite_golem_#_0");
            LinkElementLooks(boss, "water frost", "boss_#_1 boss_#_0 boss_#_2 boss_#_0");
            LinkElementLooks(burr, All, "burr_#_1 burr_#_0 burr_#_2 burr_#_0");
            LinkElementLooks(capling, All, "cap_#_1 cap_#_0 cap_#_2 cap_#_0");
            LinkElementLooks(cap, All, "cap_#_1 cap_#_0 cap_#_2 cap_#_0");
            LinkElementLooks(jelly, All, "jelly_#_1 jelly_#_0 jelly_#_2 jelly_#_0");
            LinkElementLooks(wolf, All, "wolf_#_1 wolf_#_0 wolf_#_2 wolf_#_0");
            LinkElementLooks(mouse, All, "mouse_#_1 mouse_#_0 mouse_#_2 mouse_#_0");
            LinkElementLooks(pod, All, "pod_#_1 pod_#_0 pod_#_2 pod_#_0");
            LinkElementLooks(lantern, All, "lantern_#_1 lantern_#_0 lantern_#_2 lantern_#_0");
            LinkElementLooks(snail, All, "snail_#_1 snail_#_0 snail_#_2 snail_#_0");
            LinkElementLooks(owl, All, "owl_#_1 owl_#_0 owl_#_2 owl_#_0");
            LinkElementLooks(tortoise, All, "tortoise_#_1 tortoise_#_0 tortoise_#_2 tortoise_#_0");
            LinkElementLooks(toad, All, "toad_#_1 toad_#_0 toad_#_2 toad_#_0");
            LinkElementLooks(elder, All, "elder_#_1 elder_#_0 elder_#_2 elder_#_0");
            LinkAct(burr, "burr_#_roll");
            LinkAct(pod, "pod_#_full");
            LinkAct(snail, "snail_#_hide");

            LinkAnimator(slime, AnimationBuilder.Slime());
            LinkAnimator(bat, AnimationBuilder.Bat());
            LinkAnimator(golem, AnimationBuilder.Golem());
            LinkAnimator(boss, AnimationBuilder.Boss());
            LinkAnimator(eliteSlime, slime.animator);
            LinkAnimator(eliteBat, bat.animator);
            LinkAnimator(eliteGolem, golem.animator);
            LinkAnimator(coal, AnimationBuilder.Coal());
            LinkAnimator(volcano, boss.animator);
            LinkAnimator(burr, AnimationBuilder.Coal());
            LinkAnimator(capling, AnimationBuilder.Coal());
            LinkAnimator(cap, AnimationBuilder.Coal());
            LinkAnimator(jelly, AnimationBuilder.Jelly());
            LinkAnimator(wolf, AnimationBuilder.Wolf());
            LinkAnimator(mouse, AnimationBuilder.Coal());
            LinkAnimator(pod, AnimationBuilder.Coal());
            LinkAnimator(lantern, AnimationBuilder.Jelly());
            LinkAnimator(snail, golem.animator);
            LinkAnimator(owl, boss.animator);
            LinkAnimator(tortoise, boss.animator);
            LinkAnimator(toad, boss.animator);
            LinkAnimator(elder, boss.animator);
            // 보스의 몸: 부위로 나뉜 그림과 동작
            LinkRig(boss, "Stag", "grass water frost", "숲을 깨우는 뿔", BossRigData.Entrance.Drop, "RearReady", "RearAct");
            LinkRig(volcano, "Volcano", "fire", "식지 않는 분화구", BossRigData.Entrance.Drop, "RearReady", "RearAct");
            LinkRig(owl, "Owl", "grass water frost fire", "새벽을 가르는 날개", BossRigData.Entrance.Fly, "SwoopAct", "SwoopEnd");
            LinkRig(tortoise, "Tortoise", "grass water frost fire", "천 년을 잠든 등껍질", BossRigData.Entrance.Drop, "RollAct", "RollEnd");
            LinkRig(toad, "Toad", "grass water frost fire", "달을 삼킨 늪의 왕", BossRigData.Entrance.Drop, "LeapAct", "LeapEnd");
            LinkRig(elder, "Elder", "grass water frost fire", "걸어 다니는 밤", BossRigData.Entrance.Rise, "Rise", "Idle");

            // ---- 데이터베이스
            GameDatabase db = LoadOrCreate<GameDatabase>(DatabasePath, out bool dbCreated);
            db.config = config;
            db.skills = skills;
            db.passives = new List<PassiveData> { pArea, pDamage, pCooldown, pSpeed };
            db.boss = boss;

            // ---- 로비: 스테이지와 장비 (기획이 없는 영역이라 내용·수치 모두 임시 테스트 값)
            db.stages = new List<StageData>
            {
                Stage("Stage_1", "초록 숲", "슬라임이 모여드는 평화로운 숲.\n기본 난이도", "forest", "", "", new Color(1f, 0.95f, 0.6f), 1f, 1f, 1f, 1f, Element.Grass, new GradeOdds(0.9f, 0.1f, 0f, 0f, 0f), overwrite),
                Stage("Stage_2", "황혼 늪", "붉게 물든 늪지대.\n적 체력·피해·수가 늘어난다", "swamp", "", "", new Color(1f, 0.72f, 0.4f), 0.8f, 1f, 1.05f, 1f, Element.Water, new GradeOdds(0.85f, 0.15f, 0f, 0f, 0f), overwrite),
                Stage("Stage_3", "서리 폐허", "얼어붙은 옛 왕국의 폐허.\n적이 훨씬 강하고 많다", "frost", "", "", new Color(0.95f, 0.98f, 1f), -1.6f, 1f, 1.05f, 1f, Element.None, new GradeOdds(0.8f, 0.2f, 0f, 0f, 0f), overwrite),
                Stage("Stage_4", "잿불 협곡", "용암이 식지 않는 협곡.\n숯사람과 화산뿔이 나온다", "ember", "", "", new Color(1f, 0.55f, 0.25f), 1.5f, 1f, 1.05f, 1f, Element.Fire, new GradeOdds(0.75f, 0.25f, 0f, 0f, 0f), overwrite),
            };
            for (int i = 0; i < 3; i++)
            {
                if (db.stages[i].extraSpawns.Count > 0 && !overwrite) continue;
                db.stages[i].extraSpawns = new List<SpawnEntry> { new SpawnEntry { enemy = mouse, startTime = 80f, weight = 0.08f }, new SpawnEntry { enemy = pod, startTime = 215f, weight = 0.25f }, new SpawnEntry { enemy = snail, startTime = 300f, weight = 0.2f } };
                EditorUtility.SetDirty(db.stages[i]);
            }
            StageData ember = db.stages[3];
            if (ember.boss == null)
            {
                ember.boss = volcano;
                ember.extraSpawns = new List<SpawnEntry> { new SpawnEntry { enemy = coal, startTime = 75f, weight = 0.4f }, new SpawnEntry { enemy = mouse, startTime = 80f, weight = 0.08f }, new SpawnEntry { enemy = pod, startTime = 215f, weight = 0.25f } };
                EditorUtility.SetDirty(ember);
            }
            Chapter(db, "dawn", "#4a4f78", "#ffeae2", 0.5f, false, new Color(1f, 0.86f, 0.8f), 0.7f, "안개깃이 내려앉은 새벽.\n밤송이가 굴러온다",
                owl, coal, new[] { new SpawnEntry { enemy = burr, startTime = 50f, weight = 0.45f }, new SpawnEntry { enemy = mouse, startTime = 95f, weight = 0.08f }, new SpawnEntry { enemy = pod, startTime = 195f, weight = 0.25f }, new SpawnEntry { enemy = lantern, startTime = 270f, weight = 0.25f } }, mouse, overwrite,
                ("이슬 숲", 1.05f, 1.05f, 1f, new GradeOdds(0.68f, 0.29f, 0.03f, 0f, 0f)),
                ("물안개 늪", 1.05f, 1.1f, 1f, new GradeOdds(0.63f, 0.32f, 0.05f, 0f, 0f)),
                ("여명 폐허", 1.1f, 1.1f, 1f, new GradeOdds(0.58f, 0.35f, 0.07f, 0f, 0f)),
                ("새벽불 협곡", 1.1f, 1.15f, 1f, new GradeOdds(0.53f, 0.37f, 0.1f, 0f, 0f)));
            Chapter(db, "dusk", "#5b2f3c", "#ffd9a2", 0.56f, false, new Color(1f, 0.72f, 0.36f), 1f, "바위등이 깨어나는 저녁.\n갓머리는 쓰러지면 둘로 갈라진다",
                tortoise, coal, new[] { new SpawnEntry { enemy = cap, startTime = 50f, weight = 0.4f }, new SpawnEntry { enemy = burr, startTime = 200f, weight = 0.25f }, new SpawnEntry { enemy = mouse, startTime = 95f, weight = 0.08f }, new SpawnEntry { enemy = snail, startTime = 255f, weight = 0.2f }, new SpawnEntry { enemy = lantern, startTime = 310f, weight = 0.25f } }, mouse, overwrite,
                ("노을 숲", 1.45f, 1.4f, 1.05f, new GradeOdds(0.46f, 0.38f, 0.14f, 0.02f, 0f)),
                ("붉은 늪", 1.5f, 1.45f, 1.06f, new GradeOdds(0.41f, 0.39f, 0.17f, 0.03f, 0f)),
                ("석양 폐허", 1.5f, 1.5f, 1.07f, new GradeOdds(0.36f, 0.4f, 0.2f, 0.04f, 0f)),
                ("불노을 협곡", 1.55f, 1.55f, 1.08f, new GradeOdds(0.31f, 0.4f, 0.23f, 0.06f, 0f)));
            Chapter(db, "moon", "#1f3157", "#cfe4f8", 0.66f, true, new Color(0.86f, 0.95f, 1f), 0.8f, "달두꺼비가 뛰는 밤.\n달해파리가 빛방울을 쏜다",
                toad, coal, new[] { new SpawnEntry { enemy = jelly, startTime = 50f, weight = 0.35f }, new SpawnEntry { enemy = cap, startTime = 220f, weight = 0.25f }, new SpawnEntry { enemy = pod, startTime = 95f, weight = 0.25f }, new SpawnEntry { enemy = lantern, startTime = 180f, weight = 0.25f }, new SpawnEntry { enemy = snail, startTime = 290f, weight = 0.2f } }, snail, overwrite,
                ("달빛 숲", 1.65f, 1.55f, 1.08f, new GradeOdds(0.26f, 0.38f, 0.28f, 0.08f, 0f)),
                ("은빛 늪", 1.7f, 1.6f, 1.09f, new GradeOdds(0.22f, 0.36f, 0.31f, 0.11f, 0f)),
                ("월광 폐허", 1.8f, 1.65f, 1.1f, new GradeOdds(0.18f, 0.34f, 0.34f, 0.14f, 0f)),
                ("푸른밤 협곡", 1.85f, 1.7f, 1.11f, new GradeOdds(0.14f, 0.32f, 0.37f, 0.17f, 0f)));
            Chapter(db, "dark", "#2c2450", "#e2d0f2", 0.68f, true, new Color(1f, 0.9f, 0.7f), 0.9f, "달이 이지러진 밤, 그믐나무가 걷는다.\n늑대가 떼로 달려든다",
                elder, coal, new[] { new SpawnEntry { enemy = wolf, startTime = 45f, weight = 0.45f }, new SpawnEntry { enemy = jelly, startTime = 150f, weight = 0.2f }, new SpawnEntry { enemy = burr, startTime = 260f, weight = 0.2f }, new SpawnEntry { enemy = pod, startTime = 100f, weight = 0.25f }, new SpawnEntry { enemy = snail, startTime = 205f, weight = 0.2f } }, snail, overwrite,
                ("그믐 숲", 2.05f, 2f, 1.13f, new GradeOdds(0.11f, 0.28f, 0.38f, 0.21f, 0.02f)),
                ("별무리 늪", 2.15f, 2.2f, 1.15f, new GradeOdds(0.09f, 0.25f, 0.38f, 0.25f, 0.03f)),
                ("별빛 폐허", 2.3f, 2.35f, 1.16f, new GradeOdds(0.07f, 0.22f, 0.37f, 0.3f, 0.04f)),
                ("한밤 협곡", 2.4f, 2.5f, 1.18f, new GradeOdds(0.05f, 0.2f, 0.35f, 0.34f, 0.06f)));
            db.equipment = new List<EquipmentData>
            {
                Equip("Equip_Staff", "견습생 지팡이", EquipSlot.Weapon, "eq_staff", EquipStat.Damage, 0.10f, overwrite),
                Equip("Equip_Wand", "불씨 완드", EquipSlot.Weapon, "eq_wand", EquipStat.Cooldown, 0.08f, overwrite),
                Equip("Equip_Necklace", "수정 목걸이", EquipSlot.Necklace, "eq_necklace", EquipStat.Area, 0.08f, overwrite),
                Equip("Equip_Gloves", "가죽 장갑", EquipSlot.Gloves, "eq_gloves", EquipStat.Damage, 0.06f, overwrite),
                Equip("Equip_Robe", "여행자 로브", EquipSlot.Armor, "eq_robe", EquipStat.MaxHp, 0.20f, overwrite),
                Equip("Equip_Cloak", "바람 망토", EquipSlot.Armor, "eq_cloak", EquipStat.MoveSpeed, 0.08f, overwrite),
                Equip("Equip_Belt", "튼튼한 벨트", EquipSlot.Belt, "eq_belt", EquipStat.MaxHp, 0.12f, overwrite),
                Equip("Equip_Boots", "가벼운 장화", EquipSlot.Boots, "eq_boots", EquipStat.MoveSpeed, 0.06f, overwrite),
            };
            db.tabEquipIcon = S("tab_equip");
            db.tabBattleIcon = S("tab_battle");
            db.tabCodexIcon = S("tab_codex");
            db.lockIcon = S("icon_lock");
            db.healIcon = S("icon_heal");
            db.dataVersion = DataVersion;
            if (dbCreated || overwrite || db.spawnTable == null || db.spawnTable.Count == 0)
            {
                db.spawnTable = new List<SpawnEntry>
                {
                    new SpawnEntry { enemy = slime, startTime = 0f, weight = 1f },
                    new SpawnEntry { enemy = bat, startTime = 45f, weight = 0.6f },
                    new SpawnEntry { enemy = golem, startTime = 140f, weight = 0.35f },
                };
                db.elites = Elites(eliteSlime, eliteBat, eliteGolem);
                db.fireColor = fire;
                db.blueFlameColor = blue;
                db.waterColor = water;
                db.grassColor = grass;
            }
            if (db.elites == null || db.elites.Count == 0) db.elites = Elites(eliteSlime, eliteBat, eliteGolem);
            db.spriteMaterial = material;
            db.player = S("player");
            db.heroLooks = new List<HeroLook>
            {
                Look(Element.Fire, "fire", new Color(1f, 0.8f, 0.45f)),
                Look(Element.Water, "water", new Color(0.55f, 0.85f, 0.95f)),
                Look(Element.Grass, "grass", new Color(0.78f, 0.92f, 0.5f)),
            };
            RuntimeAnimatorController playerAnimator = AnimationBuilder.Player();
            if (db.playerAnimator == null) db.playerAnimator = playerAnimator;
            db.shadow = S("shadow");
            db.xpOrb = S("xp_orb");
            db.xpOrbMid = S("xp_orb_mid");
            db.xpOrbLarge = S("xp_orb_large");
            db.magnet = S("magnet");
            db.pickupArrow = S("pickup_arrow");
            db.chest = S("chest");
            db.chestOpen = S("chest_open");
            db.eliteRing = S("elite_ring");
            db.coin = S("coin");
            db.gem = S("gem");
            db.questIcon = S("quest_scroll");
            db.upgradeIcons = new[] { S("up_health"), S("up_power"), S("up_guard"), S("up_speed"), S("up_revive"), S("up_learn"), S("up_reach"), S("up_reroll"), S("up_purse"), S("up_loot") };
            db.relicIcons = new[] { S("relic_ember"), S("relic_bell"), S("relic_cairn"), S("relic_feather"), S("relic_moon"), S("relic_bottle"), S("relic_clover"), S("relic_heart"),
                S("relic_lamp"), S("relic_glass"), S("relic_star"), S("relic_fang"), S("relic_doll"), S("relic_shell"), S("relic_horn"), S("relic_prism") };
            db.firefly = new[] { S("firefly_0"), S("firefly_1") };
            db.equipmentBox = S("box_equip");
            db.equipmentBoxOpen = S("box_equip_open");
            db.elementBox = S("box_element");
            db.elementBoxOpen = S("box_element_open");
            db.equipmentBoxPremium = S("box_equip_premium");
            db.equipmentBoxPremiumOpen = S("box_equip_premium_open");
            db.elementBoxPremium = S("box_element_premium");
            db.elementBoxPremiumOpen = S("box_element_premium_open");
            db.equipmentBoxRoyal = S("box_equip_royal");
            db.equipmentBoxRoyalOpen = S("box_equip_royal_open");
            db.elementBoxRoyal = S("box_element_royal");
            db.elementBoxRoyalOpen = S("box_element_royal_open");
            db.boxAjar = Sheet("box_equip_ajar box_element_ajar box_equip_premium_ajar box_element_premium_ajar box_equip_royal_ajar box_element_royal_ajar");
            db.gemPacks = new[] { S("pack_gems_1"), S("pack_gems_2"), S("pack_gems_3"), S("pack_gems_4"), S("pack_gems_5"), S("pack_gems_6") };
            db.goldPacks = new[] { S("pack_gold_1"), S("pack_gold_2"), S("pack_gold_3") };
            db.groundTile = S("ground");
            db.circle = S("circle");
            db.softCircle = S("soft_circle");
            db.ring = S("ring");
            db.square = S("square");
            db.fx = new FxArt
            {
                burstOuter = Sheet("burst_a0 burst burst_a2 burst_a3 burst_a4"), burstInner = Sheet("burst_b0 burst_b1 burst_b2 burst_b3"), burstCore = S("burst_core"),
                waterOuter = Sheet("burst_water_a0 burst_water_a1 burst_water_a2 burst_water_a3 burst_water_a4"), waterInner = Sheet("burst_water_b0 burst_water_b1 burst_water_b2 burst_water_b3"),
                grassOuter = Sheet("burst_grass_a0 burst_grass_a1 burst_grass_a2 burst_grass_a3 burst_grass_a4"), grassInner = Sheet("burst_grass_b0 burst_grass_b1 burst_grass_b2 burst_grass_b3"),
                slash = Sheet("slash_fire_0 slash slash_fire_2 slash_fire_3 slash_fire_4"), slashBlue = Sheet("slash_blue_0 slash_blue_1 slash_blue_2 slash_blue_3 slash_blue_4"),
                spinBlue = Sheet("spin_blue_0 spin_blue_1 spin_blue_2 spin_blue_3"), tail = Sheet("tail_fire_0 tail_fire_1 tail_fire_2 tail_fire_3"), tailBlue = Sheet("tail_blue_0 tail_blue_1 tail_blue_2 tail_blue_3"),
                splash = Sheet("splash_0 splash_1 splash_2 splash_3"), wave = S("sword_wave"), waveBlue = S("wave_blue"),
                hit = S("hit_star"), ember = S("ember"), puff = S("puff"), star = S("spark_star"), leaf = S("leaf_bit"), drop = S("water_bit"),
                column = Sheet("fire_column_0 fire_column_1 fire_column_2 fire_column_3 fire_column_4 fire_column_5 fire_column_6 fire_column_7"),
                columnBlue = Sheet("fire_column_blue_0 fire_column_blue_1 fire_column_blue_2 fire_column_blue_3 fire_column_blue_4 fire_column_blue_5 fire_column_blue_6 fire_column_blue_7"),
                crater = S("crater"), craterBlue = S("crater_blue"), rock = S("rock_bit"),
            };
            db.roundedRect = S("ui_rounded");
            db.roundedOutline = S("ui_outline");
            db.font = AssetDatabase.LoadAssetAtPath<Font>(Root + "/Fonts/DoHyeon-Regular.ttf");
            db.titleFont = AssetDatabase.LoadAssetAtPath<Font>(Root + "/Fonts/BlackHanSans-Regular.ttf");
            db.fontLicense = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/Fonts/FontLicenses.txt");
            LinkSounds(db);
            db.ui = new UiArt
            {
                logo = S("logo"),
                logoLight = S("logo_light"),
                lobbyBack = S("lobby_back"),
                hero = S("hero"),
                rune = S("ui_rune"),
                panel = S("ui_panel"),
                card = S("ui_card"),
                cardGold = S("ui_card_gold"),
                inset = S("ui_inset"),
                shadow = S("ui_shadow"),
                button = S("ui_button"),
                buttonOff = S("ui_button_off"),
                buttonBlue = S("ui_button_blue"),
                buttonRed = S("ui_button_red"),
                pill = S("ui_pill"),
                roundLine = S("ui_round_line"),
                barBack = S("ui_bar_back"),
                barFill = S("ui_bar_fill"),
                tabBar = S("ui_tabbar"),
                tabOn = S("ui_tab_on"),
                disc = S("ui_disc"),
                discLine = S("ui_disc_line"),
                fade = S("ui_fade"),
                band = S("ui_band"),
                rays = S("ui_rays"),
                vignette = S("ui_vignette"),
                chevron = S("ui_chevron"),
                plus = S("ui_plus"),
                check = S("ui_check"),
                swap = S("ui_swap"),
                skull = S("ui_skull"),
                clock = S("ui_clock"),
                star = S("ui_star"),
                heart = S("ui_heart"),
                pause = S("ui_pause"),
                gear = S("ui_gear"),
                music = S("ui_music"),
                sound = S("ui_sound"),
                shake = S("ui_vibrate"),
                close = S("ui_close"),
                shop = S("ui_shop"),
                ad = S("ui_ad"),
                joyBase = S("ui_joy_base"),
                joyKnob = S("ui_joy_knob"),
                hudBranch = S("hud_branch"),
                hudSign = S("hud_sign"),
                hudLevel = S("hud_level"),
            };
            db.fireEmblem = S("emblem_fire");
            db.waterEmblem = S("emblem_water");
            db.grassEmblem = S("emblem_grass");
            db.fireItem = S("item_fire");
            db.waterItem = S("item_water");
            db.grassItem = S("item_grass");
            db.rootBind = S("root_bind");
            db.sprout = S("sprout");
            db.bloom = S("bloom");
            db.lavaRock = S("lava_rock");
            db.lavaPool = S("lava_pool");
            db.rootSpike = S("foe_root");
            db.bossArt = new BossArt { whirl = Sheet("foe_whirl_0 foe_whirl_1 foe_whirl_2"), rock = S("foe_rock"), tongue = S("foe_tongue"), tongueTip = S("foe_tongue_tip"), sweep = S("foe_sweep") };
            EditorUtility.SetDirty(db);
            return db;
        }

        // ------------------------------------------------------------------ 소리

        /// <summary>소리 목록이 비어 있을 때만 채운다. 이미 있으면 직접 맞춘 크기·간격을 건드리지 않는다.</summary>
        static void LinkSounds(GameDatabase db)
        {
            if (db.lobbyMusic == null) db.lobbyMusic = Clip("music_lobby");
            if (db.battleMusic == null) db.battleMusic = Clip("music_battle");
            if (db.bossMusic == null) db.bossMusic = Clip("music_boss");
            if (db.sounds != null && db.sounds.Count > 0) return;
            db.sounds = new List<SoundEntry>();
            var table = new (Sfx id, string file, float volume, float interval, float jitter)[]
            {
                (Sfx.Tap, "sfx_tap", 0.45f, 0.05f, 0.02f),
                (Sfx.Start, "sfx_start", 0.6f, 0.2f, 0f),
                (Sfx.LevelUp, "sfx_levelup", 0.6f, 0.2f, 0f),
                (Sfx.Pick, "sfx_pick", 0.6f, 0.1f, 0f),
                (Sfx.Rare, "sfx_rare", 0.65f, 0.3f, 0f),
                (Sfx.Xp, "sfx_xp", 0.22f, 0.045f, 0f),
                (Sfx.XpBig, "sfx_xp_big", 0.45f, 0.08f, 0.02f),
                (Sfx.Magnet, "sfx_magnet", 0.5f, 0.2f, 0f),
                (Sfx.Hit, "sfx_hit", 0.2f, 0.07f, 0.12f),
                (Sfx.Pop, "sfx_pop", 0.26f, 0.055f, 0.14f),
                (Sfx.Hurt, "sfx_hurt", 0.6f, 0.15f, 0.05f),
                (Sfx.Heal, "sfx_heal", 0.35f, 0.4f, 0.03f),
                (Sfx.Fire, "sfx_fire", 0.24f, 0.22f, 0.1f),
                (Sfx.Water, "sfx_water", 0.24f, 0.22f, 0.1f),
                (Sfx.Grass, "sfx_grass", 0.28f, 0.22f, 0.1f),
                (Sfx.Ultimate, "sfx_ultimate", 0.5f, 0.5f, 0.04f),
                (Sfx.Reaction, "sfx_reaction", 0.32f, 0.16f, 0.08f),
                (Sfx.Block, "sfx_block", 0.45f, 0.15f, 0.05f),
                (Sfx.BossWarn, "sfx_boss_warn", 0.65f, 1f, 0f),
                (Sfx.BossDie, "sfx_boss_die", 0.75f, 1f, 0f),
                (Sfx.Win, "sfx_win", 0.7f, 1f, 0f),
                (Sfx.Lose, "sfx_lose", 0.6f, 1f, 0f),
                (Sfx.BossSlam, "sfx_boss_slam", 0.5f, 0.12f, 0.06f),
                (Sfx.BossRoar, "sfx_boss_roar", 0.7f, 0.8f, 0f),
            };
            foreach (var t in table)
                db.sounds.Add(new SoundEntry { id = t.id, clip = Clip(t.file), volume = t.volume, interval = t.interval, pitchJitter = t.jitter });
        }

        static AudioClip Clip(string name)
        {
            var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(Root + "/Audio/" + name + ".wav");
            if (clip == null) Debug.LogWarning("소리 없음: " + name);
            return clip;
        }

        static StageData Stage(string file, string name, string desc, string art, string props, string onPath, Color mote, float moteSpeed, float hp, float damage, float spawn, Element element, GradeOdds odds, bool overwrite)
        {
            StageData s = LoadOrCreate<StageData>(DataDir + "/Stages/" + file + ".asset", out bool created);
            if (created || overwrite)
            {
                s.displayName = name; s.description = desc; s.groundTint = Color.white;
                s.grounds = new Sprite[4];
                for (int i = 0; i < s.grounds.Length; i++) s.grounds[i] = S("ground_" + art + "_" + (i + 1));
                s.preview = S("scene_" + art);
                s.moteColor = mote; s.moteSpeed = moteSpeed;
                s.props = props.Length > 0 ? Sheet("prop_" + props.Replace(" ", " prop_")) : new Sprite[0];
                s.path = S("path_" + art);
                s.pathProps = onPath.Length > 0 ? Sheet("prop_" + onPath.Replace(" ", " prop_")) : new Sprite[0];
                s.enemyHpMultiplier = hp; s.enemyDamageMultiplier = damage; s.spawnRateMultiplier = spawn;
                s.element = element; s.equipmentOdds = odds;
                EditorUtility.SetDirty(s);
            }
            if (string.IsNullOrEmpty(s.region))
            {
                s.region = art == "forest" ? "숲" : art == "swamp" ? "늪" : art == "frost" ? "폐허" : "협곡";
                EditorUtility.SetDirty(s);
            }
            return s;
        }

        /// <summary>2챕터부터: 앞의 네 맵을 다른 시간대로 다시 쓴다. 챕터마다 보스와 섞여 나오는 몬스터가 바뀐다</summary>
        static void Chapter(GameDatabase db, string time, string dark, string light, float grade, bool night, Color mote, float moteSpeed, string desc,
            EnemyData boss, EnemyData coal, SpawnEntry[] spawns, EnemyData notInCanyon, bool overwrite, params (string name, float hp, float damage, float spawn, GradeOdds odds)[] maps)
        {
            string[] art = { "forest", "swamp", "frost", "ember" };
            Element[] elements = { Element.Grass, Element.Water, Element.None, Element.Fire };
            for (int i = 0; i < maps.Length; i++)
            {
                StageData s = Stage("Stage_" + (db.stages.Count + 1), maps[i].name, desc, art[i], "", "", mote, art[i] == "frost" ? -1.6f : moteSpeed,
                    maps[i].hp, maps[i].damage, maps[i].spawn, elements[i], maps[i].odds, overwrite);
                db.stages.Add(s);
                if (s.boss != null && !overwrite) continue;
                s.preview = S("scene_" + art[i] + "_" + time);
                ColorUtility.TryParseHtmlString(dark, out s.gradeDark);
                ColorUtility.TryParseHtmlString(light, out s.gradeLight);
                s.grade = grade; s.night = night; s.boss = boss;
                s.extraSpawns = new List<SpawnEntry>();
                foreach (SpawnEntry e in spawns)     // 협곡에는 숯사람이 더 나오므로 한 종류를 뺀다
                    if (art[i] != "ember" || e.enemy != notInCanyon) s.extraSpawns.Add(new SpawnEntry { enemy = e.enemy, startTime = e.startTime, weight = e.weight });
                if (art[i] == "ember") s.extraSpawns.Add(new SpawnEntry { enemy = coal, startTime = 75f, weight = 0.35f });
                EditorUtility.SetDirty(s);
            }
        }

        static void Attacks(EnemyData e, string shot, params BossAttack[] attacks)
        {
            if (e.attacks != null && e.attacks.Length > 0) return;
            e.attacks = attacks;
            e.shot = shot.Length > 0 ? S(shot) : null;
            EditorUtility.SetDirty(e);
        }

        static void Trait(EnemyData e, EnemyTrait trait, float range, float windup, float speed, float duration, float cooldown, float damage, bool overwrite)
        {
            if (e.trait != EnemyTrait.None && !overwrite) return;
            e.trait = trait; e.traitRange = range; e.traitWindup = windup; e.traitSpeed = speed;
            e.traitDuration = duration; e.traitCooldown = cooldown; e.traitDamage = damage;
            EditorUtility.SetDirty(e);
        }

        /// <summary>특기를 쓰는 동안의 그림을 속성마다 잇는다</summary>
        static void LinkAct(EnemyData e, string file)
        {
            if (e.act != null || e.elementLooks == null) return;
            e.act = S(file.Replace("#", "grass"));
            foreach (ElementLook look in e.elementLooks)
                look.act = S(file.Replace("#", look.element == Element.Water ? "water" : look.element == Element.Fire ? "fire" : "frost"));
            EditorUtility.SetDirty(e);
        }

        static EquipmentData Equip(string file, string name, EquipSlot slot, string icon, EquipStat stat, float value, bool overwrite)
        {
            EquipmentData e = LoadOrCreate<EquipmentData>(DataDir + "/Equipment/" + file + ".asset", out bool created);
            if (created || overwrite)
            {
                e.displayName = name; e.slot = slot; e.icon = S(icon); e.stat = stat; e.value = value;
                EditorUtility.SetDirty(e);
            }
            return e;
        }

        static void Refill(string path, System.Action<SkillData> fill)
        {
            var s = AssetDatabase.LoadAssetAtPath<SkillData>(path);
            if (s == null) return;
            fill(s);
            EditorUtility.SetDirty(s);
        }

        static SkillData Skill(string file, bool overwrite, System.Action<SkillData> fill)
        {
            SkillData s = LoadOrCreate<SkillData>(DataDir + "/Skills/" + file + ".asset", out bool created);
            if (created || overwrite)
            {
                fill(s);
                EditorUtility.SetDirty(s);
            }
            return s;
        }

        static PassiveData Passive(string file, PassiveType type, string name, string icon, float perLevel, string format, bool overwrite)
        {
            PassiveData p = LoadOrCreate<PassiveData>(DataDir + "/Passives/" + file + ".asset", out bool created);
            if (created || overwrite)
            {
                p.type = type; p.displayName = name; p.icon = S(icon); p.maxLevel = 5;
                p.valuePerLevel = perLevel; p.descriptionFormat = format;
                EditorUtility.SetDirty(p);
            }
            return p;
        }

        static EnemyData Enemy(string file, string name, string sprite, float hp, float speed, float damage,
            float radius, float width, int xp, bool isBoss, bool overwrite, bool isElite = false)
        {
            EnemyData e = LoadOrCreate<EnemyData>(DataDir + "/Enemies/" + file + ".asset", out bool created);
            if (created || overwrite)
            {
                e.displayName = name; e.sprite = S(sprite); e.tint = Color.white; e.maxHp = hp; e.moveSpeed = speed;
                e.contactDamage = damage; e.radius = radius; e.visualWidth = width; e.xp = xp; e.isBoss = isBoss; e.isElite = isElite;
                // 튼튼한 적일수록 오브가 잘 나온다
                e.orbDropChance = isBoss || isElite ? 0f : xp >= 5 ? 0.7f : 0.35f;
                e.orbTier = isBoss || isElite ? 0 : xp >= 5 ? 2 : xp >= 3 ? 1 : 0;
                EditorUtility.SetDirty(e);
            }
            return e;
        }

        /// <summary>정예 시간표 (1분 30초마다). 체력은 그 시각의 화력으로 십몇 초 싸우도록 맞춘 값</summary>
        static List<EliteEntry> Elites(EnemyData slime, EnemyData bat, EnemyData golem) => new List<EliteEntry>
        {
            new EliteEntry { enemy = slime, time = 90f, hp = 190f },
            new EliteEntry { enemy = bat, time = 180f, hp = 650f },
            new EliteEntry { enemy = golem, time = 270f, hp = 1650f },
            new EliteEntry { enemy = bat, time = 360f, hp = 3100f },
            new EliteEntry { enemy = golem, time = 450f, hp = 5800f },
        };

        /// <summary>생김새(번갈아 보여 줄 그림)가 비어 있을 때만 채운다. looks 하나가 그림 이름을 띄어쓰기로 나열한 묶음이다.</summary>
        static void LinkLooks(EnemyData e, float frameTime, params string[] looks)
        {
            if (e.looks != null && e.looks.Length > 0) return;
            e.frameTime = frameTime;
            e.looks = new SpriteSet[looks.Length];
            for (int i = 0; i < looks.Length; i++) e.looks[i] = new SpriteSet { frames = Sheet(looks[i]) };
            EditorUtility.SetDirty(e);
        }

        /// <summary>맵의 속성별 모습이 비어 있을 때만 채운다. 이름 속의 #은 속성 이름(water·frost·fire)으로 바뀐다. frost는 속성이 없는 맵</summary>
        static void LinkElementLooks(EnemyData e, string keys, params string[] looks)
        {
            if (e.elementLooks != null && e.elementLooks.Length > 0) return;
            string[] k = keys.Split(' ');
            e.elementLooks = new ElementLook[k.Length];
            for (int i = 0; i < k.Length; i++)
            {
                string key = k[i];
                e.elementLooks[i] = new ElementLook
                {
                    element = key == "water" ? Element.Water : key == "fire" ? Element.Fire : Element.None,
                    looks = System.Array.ConvertAll(looks, names => new SpriteSet { frames = Sheet(names.Replace("#", key)) }),
                };
            }
            EditorUtility.SetDirty(e);
        }

        static Sprite[] Sheet(string names) => System.Array.ConvertAll(names.Split(' '), S);

        /// <summary>원소별 주인공 모습. 불의 첫 그림은 기본 그림(player·hero)과 같다.</summary>
        static HeroLook Look(Element element, string key, Color light)
        {
            string first = key == "fire" ? "player" : "player_" + key + "_0", p = "player_" + key + "_";
            return new HeroLook
            {
                element = element, light = light, portrait = S(key == "fire" ? "hero" : "hero_" + key),
                idle = Sheet(first + " " + p + "1"), walk = Sheet(p + "2 " + first + " " + p + "3 " + first),
            };
        }

        /// <summary>비어 있을 때만 연결한다 (직접 바꿔 끼운 컨트롤러는 유지)</summary>
        static void LinkAnimator(EnemyData e, RuntimeAnimatorController controller)
        {
            if (e.animator != null) return;
            e.animator = controller;
            EditorUtility.SetDirty(e);
        }

        static void LinkRig(EnemyData e, string name, string elements, string title, BossRigData.Entrance entrance, string fall, string land)
        {
            BossRigData rig = BossBuilder.Rig(name, elements, title, entrance, fall, land, S);
            if (e.rig != null) return;
            e.rig = rig;
            EditorUtility.SetDirty(e);
        }

        // ------------------------------------------------------------------ 씬

        static void BuildScene(GameDatabase db, bool overwrite)
        {
            if (!overwrite && File.Exists(ScenePath)) return;

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var camGo = new GameObject("Main Camera");
            camGo.tag = "MainCamera";
            var cam = camGo.AddComponent<Camera>();
            cam.orthographic = true;
            cam.orthographicSize = db.config.cameraOrthoSize;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.07f, 0.1f, 0.12f);
            cam.transform.position = new Vector3(0f, 0f, -10f);
            camGo.AddComponent<AudioListener>();
            camGo.AddComponent<UniversalAdditionalCameraData>();

            var lightGo = new GameObject("Global Light 2D");
            var light = lightGo.AddComponent<Light2D>();
            light.lightType = Light2D.LightType.Global;
            light.intensity = 1f;

            var es = new GameObject("EventSystem");
            es.AddComponent<EventSystem>();
            es.AddComponent<InputSystemUIInputModule>();

            var gmGo = new GameObject("GameManager");
            var gm = gmGo.AddComponent<GameManager>();
            var so = new SerializedObject(gm);
            so.FindProperty("database").objectReferenceValue = db;
            so.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.SaveScene(scene, ScenePath);
        }

        // ------------------------------------------------------------------ 프로젝트 설정

        /// <summary>게임 씬을 빌드 목록 맨 앞에 넣고 세로 화면으로 고정한다</summary>
        public static void ApplyProjectSettings()
        {
            var scenes = new List<EditorBuildSettingsScene> { new EditorBuildSettingsScene(ScenePath, true) };
            foreach (EditorBuildSettingsScene s in EditorBuildSettings.scenes)
                if (s.path != ScenePath) scenes.Add(new EditorBuildSettingsScene(s.path, false));
            EditorBuildSettings.scenes = scenes.ToArray();

            PlayerSettings.defaultInterfaceOrientation = UIOrientation.Portrait;
        }

        /// <summary>앱 아이콘이 하나도 정해져 있지 않을 때만 넣는다 (직접 고른 아이콘은 덮어쓰지 않는다)</summary>
        /// <returns>아이콘을 새로 넣었으면 true</returns>
        public static bool ApplyAppIcon()
        {
            foreach (Texture2D set in PlayerSettings.GetIcons(NamedBuildTarget.Unknown, IconKind.Any))
                if (set != null) return false;
            Texture2D full = Icon("app_icon"), back = Icon("app_icon_bg"), front = Icon("app_icon_fg");
            if (full == null || back == null || front == null) return false;
            PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { full }, IconKind.Any);
            foreach (PlatformIconKind kind in PlayerSettings.GetSupportedIconKinds(NamedBuildTarget.Android))
            {
                PlatformIcon[] icons = PlayerSettings.GetPlatformIcons(NamedBuildTarget.Android, kind);
                foreach (PlatformIcon icon in icons)
                {
                    // 적응형 아이콘은 배경과 앞그림을 따로 받는다
                    if (icon.minLayerCount >= 2) icon.SetTextures(back, front);
                    else icon.SetTextures(full);
                }
                PlayerSettings.SetPlatformIcons(NamedBuildTarget.Android, kind, icons);
            }
            return true;
        }

        static Texture2D Icon(string name) => AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "/Art/AppIcon/" + name + ".png");
    }

    /// <summary>
    /// 에디터가 스크립트를 다시 불러올 때 한 번 확인: 게임 씬이 빌드 목록에 없으면 프로젝트 설정을 적용하고,
    /// 데이터가 없으면 새로 만든다. 이미 구성돼 있으면 아무 일도 하지 않는다.
    /// </summary>
    [InitializeOnLoad]
    static class ProjectAutoSetup
    {
        static ProjectAutoSetup()
        {
            if (Application.isBatchMode) return;
            EditorApplication.delayCall += Run;
        }

        static void Run()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;

            bool hasData = File.Exists(ProjectBuilder.DatabasePath) && File.Exists(ProjectBuilder.ScenePath);
            bool inBuildList = false;
            foreach (EditorBuildSettingsScene s in EditorBuildSettings.scenes)
                if (s.path == ProjectBuilder.ScenePath && s.enabled) inBuildList = true;
            // 데이터 구성이 바뀌었으면(스테이지·장비 추가 등) 빠진 에셋만 새로 채운다. 수정한 수치는 유지된다.
            if (hasData)
            {
                var db = AssetDatabase.LoadAssetAtPath<GameDatabase>(ProjectBuilder.DatabasePath);
                // 새 아트가 생성된 뒤에만 갱신한다 (가장 마지막에 추가된 그림으로 확인)
                if (db != null && db.dataVersion < ProjectBuilder.DataVersion && File.Exists(ProjectBuilder.SpriteDir + "/thorn_shield.png"))
                {
                    int before = db.dataVersion;
                    ProjectBuilder.Build(false);
                    ProjectBuilder.Migrate(before);
                    Debug.Log("[ElementMage] 데이터 구성을 갱신했습니다 (애니메이션 추가).");
                }
            }
            if (hasData && ProjectBuilder.ApplyAppIcon())
            {
                AssetDatabase.SaveAssets();
                Debug.Log("[ElementMage] 앱 아이콘을 넣었습니다 (Project Settings > Player > Icon).");
            }
            if (hasData && inBuildList) return;

            // 아트 파일이 아직 없으면(작업 도중) 자동 생성하지 않는다
            if (!hasData && !File.Exists(ProjectBuilder.SpriteDir + "/player.png")) return;
            if (!hasData)
            {
                // 열려 있는 씬에 저장하지 않은 변경이 있으면 건드리지 않는다
                if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().isDirty) return;
                ProjectBuilder.Build(false);
                EditorSceneManager.OpenScene(ProjectBuilder.ScenePath);
                Debug.Log("[ElementMage] 프로토타입 에셋을 생성했습니다. Game 뷰를 세로(1080×1920)로 맞추고 Play를 누르세요.");
                return;
            }

            ProjectBuilder.ApplyProjectSettings();
            if (!UnityEngine.SceneManagement.SceneManager.GetActiveScene().isDirty)
                EditorSceneManager.OpenScene(ProjectBuilder.ScenePath);
            Debug.Log("[ElementMage] 빌드 씬 목록과 세로 화면 설정을 적용했습니다. Game 뷰를 세로(1080×1920)로 맞추고 Play를 누르세요.");
        }
    }

    /// <summary>
    /// 배치 모드 스모크 테스트: 환경 변수 EM_AUTOPLAY가 있으면 게임 씬을 열고 플레이 모드로 들어간다.
    /// 이후 진행과 종료는 런타임의 AutoPlay가 맡는다.
    /// </summary>
    [InitializeOnLoad]
    static class SmokeTestDriver
    {
        const string StartedKey = "ElementMage.SmokeStarted";

        static SmokeTestDriver()
        {
            if (!Application.isBatchMode) return;
            if (string.IsNullOrEmpty(System.Environment.GetEnvironmentVariable("EM_AUTOPLAY"))) return;
            EditorApplication.update += Tick;
        }

        static double readySince = -1;

        static void Tick()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            // 컴파일·임포트가 끝나고 몇 초 동안 조용해진 뒤에 플레이 모드로 들어간다.
            // (컴파일 도중에 들어가면 플레이 중 도메인 리로드가 일어나 게임 상태가 사라진다)
            if (EditorApplication.isCompiling || EditorApplication.isUpdating) { readySince = -1; return; }
            if (readySince < 0) { readySince = EditorApplication.timeSinceStartup; AssetDatabase.Refresh(); return; }
            if (EditorApplication.timeSinceStartup - readySince < 4.0) return;

            if (SessionState.GetBool(StartedKey, false))
            {
                // 플레이 모드가 스스로 끝났다면 AutoPlay가 종료하지 못한 것 → 실패로 종료
                Debug.LogError("SMOKE: play mode ended unexpectedly");
                EditorApplication.Exit(4);
                return;
            }
            SessionState.SetBool(StartedKey, true);
            EditorSceneManager.OpenScene(ProjectBuilder.ScenePath);
            EditorApplication.isPlaying = true;
        }
    }
}
