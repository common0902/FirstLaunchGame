using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

namespace ElementMage
{
    /// <summary>
    /// 한 판의 흐름을 관리한다: 원소 선택 → 시작 스킬 선택 → 전투 → 8분 뒤 보스 → 승리/패배.
    /// 씬에는 이 컴포넌트와 카메라만 있으면 되고, 나머지(플레이어·UI·스포너)는 여기서 코드로 조립한다.
    /// </summary>
    public class GameManager : MonoBehaviour
    {
        public static GameManager I { get; private set; }
        public static GameDatabase Db => I != null ? I.database : null;
        public static GameConfig Config => I != null && I.database != null ? I.database.config : null;

        /// <summary>테스트용: 0보다 크면 보스 등장 시간을 이 값으로 덮어쓴다 (에셋은 건드리지 않음)</summary>
        public static float DebugRunDuration;

        [SerializeField] GameDatabase database;
        [Tooltip("0보다 크면 GameConfig.runDuration 대신 이 값을 쓴다 (보스 테스트용)")]
        [SerializeField] float runDurationOverride;

        public GameDatabase Database => database;
        public GameConfig ConfigAsset => database.config;
        public float RunDuration => DebugRunDuration > 0f ? DebugRunDuration
            : runDurationOverride > 0f ? runDurationOverride : database.config.runDuration;

        public GameState State { get; private set; }
        public float Elapsed { get; private set; }
        public int Kills { get; private set; }
        public int EliteKills { get; private set; }
        public bool BossPhase { get; private set; }
        public Element SlotA { get; private set; }
        public Element SlotB { get; private set; }

        public Camera Cam { get; private set; }
        public PlayerController Player { get; private set; }
        public EnemySpawner Spawner { get; private set; }
        public VirtualJoystick Joystick { get; private set; }
        public HudUI Hud { get; private set; }
        public LevelUpUI LevelUpScreen { get; private set; }
        public ChestUI ChestScreen { get; private set; }
        /// <summary>이번 판에 모은 유물</summary>
        public RunRelics Relics { get; private set; }
        public Canvas MainCanvas { get; private set; }

        LevelUpManager levelUps;
        EliteDirector elites;
        LobbyUI lobby;
        GroundScroller ground;
        GroundPath path;
        GroundProps props;
        GroundAir air;

        // 스테이지 (로비에서 선택). 배율은 스테이지가 없으면 1
        public StageData Stage { get; private set; }
        public int StageIndex { get; private set; }
        public float StageHpMul => Stage != null ? Stage.enemyHpMultiplier : 1f;
        public float StageDamageMul => Stage != null ? Stage.enemyDamageMultiplier : 1f;
        public float StageSpawnMul => Stage != null ? Stage.spawnRateMultiplier : 1f;
        /// <summary>이 맵의 속성 (몬스터가 모두 타고난다). 속성이 없는 맵은 None</summary>
        public Element StageElement => Stage != null ? Stage.element : Element.None;
        /// <summary>이 맵의 보스</summary>
        public EnemyData BossData => Stage != null && Stage.boss != null ? Stage.boss : database.boss;
        public LobbyUI Lobby => lobby;
        ResultUI result;
        PauseUI pause;
        SettingsUI settings;
        ConfirmUI confirm;
        ItemUI itemInfo;
        RewardUI rewardScreen;
        BoxOpenUI boxScreen;
        AdUI adScreen;
        DailyUI daily;
        BossIntroUI introScreen;
        CountdownUI countdown;
        CameraFollow view;
        BossIntro intro;        // 보스가 나오는 동안만 있다
        bool rewardGiven;       // 한 판의 보상은 한 번만 준다
        static bool runAgain;   // 결과 화면에서 다시 도전을 누르면 로비를 건너뛰고 바로 시작한다

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetRunAgain() => runAgain = false;

        void Awake()
        {
            I = this;
            if (database == null || database.config == null)
            {
                Debug.LogError("GameManager: GameDatabase가 연결되지 않았습니다. 메뉴 ElementMage > 프로젝트 구성 다시 만들기를 실행하세요.");
                enabled = false;
                return;
            }

            // 씬을 다시 불러와도 정적 상태가 남지 않게 초기화
            Enemy.ResetStatics();
            XpOrb.ResetStatics();
            TreasureChest.ResetStatics();
            BossArena.ResetStatics();
            LavaBomb.ResetStatics();
            DangerMark.ResetStatics();
            EnemyShot.ResetStatics();
            RootSpike.ResetStatics();
            Whirl.ResetStatics();
            DamageSystem.ResetStatics();
            DamagePopup.ResetStatics();
            Juice.Reset();
            Application.targetFrameRate = 60;
            Time.timeScale = 1f;

            SetupCamera();
            ground = new GameObject("Ground").AddComponent<GroundScroller>();
            ground.Init(this);
            path = new GameObject("GroundPath").AddComponent<GroundPath>();
            path.Init(this);
            props = new GameObject("GroundProps").AddComponent<GroundProps>();
            props.Init(this);
            air = new GameObject("GroundAir").AddComponent<GroundAir>();
            air.Init(this);

            var playerGo = new GameObject("Player");
            Player = playerGo.AddComponent<PlayerController>();
            Player.Init(this);
            view = Cam.gameObject.AddComponent<CameraFollow>();
            view.Init(Player.transform);

            Spawner = new GameObject("EnemySpawner").AddComponent<EnemySpawner>();
            Spawner.Init(this);
            new GameObject("FloorOrbSpawner").AddComponent<FloorOrbSpawner>().Init(this);
            elites = new GameObject("EliteDirector").AddComponent<EliteDirector>();
            elites.Init(this);
            Relics = new GameObject("Relics").AddComponent<RunRelics>();
            Relics.Init(this);

            levelUps = new LevelUpManager(this);
            BuildUI();
        }

        void SetupCamera()
        {
            Cam = Camera.main;
            if (Cam == null)
            {
                var go = new GameObject("Main Camera");
                go.tag = "MainCamera";
                Cam = go.AddComponent<Camera>();
            }
            Cam.orthographic = true;
            Cam.orthographicSize = ConfigAsset.cameraOrthoSize;
            Cam.transform.position = new Vector3(0f, 0f, -10f);
            // 아래쪽에 있는 적이 앞에 그려지도록 화면 위아래 위치로 순서를 정한다
            Cam.transparencySortMode = TransparencySortMode.CustomAxis;
            Cam.transparencySortAxis = Vector3.up;
            Cam.backgroundColor = UiColor.Outline;
        }

        void BuildUI()
        {
            UIFactory.EnsureEventSystem();
            MainCanvas = UIFactory.CreateCanvas("Canvas", 0);
            Transform canvas = MainCanvas.transform;
            Joystick = VirtualJoystick.Create(canvas, database);
            Hud = HudUI.Create(canvas, this);
            countdown = CountdownUI.Create(canvas, database);
            introScreen = BossIntroUI.Create(canvas, database);
            introScreen.Tapped = SkipIntro;
            LevelUpScreen = LevelUpUI.Create(canvas, database);
            ChestScreen = ChestUI.Create(canvas, database);
            result = ResultUI.Create(canvas, database, () => ScreenFade.Run(Restart), () => ScreenFade.Run(RunAgain));
            lobby = LobbyUI.Create(canvas, this, StartRun);
            pause = PauseUI.Create(canvas, this);
            settings = SettingsUI.Create(canvas, database);
            itemInfo = ItemUI.Create(canvas, this);
            daily = DailyUI.Create(canvas, this);
            rewardScreen = RewardUI.Create(canvas, database);
            boxScreen = BoxOpenUI.Create(canvas, database);
            adScreen = AdUI.Create(canvas);
            confirm = ConfirmUI.Create(canvas, database);
            Hud.SetVisible(false);
        }

        void Start()
        {
            if (!enabled) return;
            State = GameState.ElementSelect;
            Time.timeScale = 0f;
            Sound.Duck(false);
            if (runAgain)
            {
                runAgain = false;
                ChooseElements(SaveData.SlotA, SaveData.SlotB);
            }
            else Sound.Music(database.lobbyMusic);
        }

        public bool HasElement(Element e) => SlotA == e || SlotB == e;

        // ---------- 시작 ----------

        /// <summary>고른 스테이지의 바닥 그림과 장식을 깐다</summary>
        public void PreviewStage(StageData stage)
        {
            if (stage == null) return;
            if (ground != null) ground.SetStage(stage, database.groundTile);
            if (path != null) path.SetStage(stage);
            if (props != null) props.SetStage(stage);
            if (air != null) air.SetStage(stage);
            if (Hud != null) Hud.SetFog(stage);
        }

        /// <summary>저장된 스테이지와 원소로 바로 시작 (다시 도전·테스트용)</summary>
        public void ChooseElements(Element a, Element b)
        {
            StartRun(a, b, Mathf.Min(SaveData.SelectedStage, SaveData.UnlockedStage));
        }

        public void StartRun(Element a, Element b, int stageIndex)
        {
            if (State != GameState.ElementSelect) return;
            Inventory.CheckDay();       // 이 판에서 한 일은 지금 걸린 의뢰에 쌓인다
            SlotA = a;
            SlotB = b;
            Player.SetLook(a);
            if (database.stages != null && database.stages.Count > 0)
            {
                StageIndex = Mathf.Clamp(stageIndex, 0, database.stages.Count - 1);
                Stage = database.stages[StageIndex];
                PreviewStage(Stage);
            }

            // 장착 장비와 강화 효과 적용
            EquipmentBonus bonus = EquipmentBonus.ForRun(database);
            Player.Skills.SetEquipmentBonus(bonus);
            Player.Health.ApplyBonus(bonus, Upgrades.Count(UpgradeKind.Revive));
            Player.Experience.Multiplier = 1f + bonus.xp;
            RerollsLeft = Upgrades.Count(UpgradeKind.Reroll);

            lobby.Hide();
            Hud.SetVisible(true);
            Sound.Music(database.battleMusic);
            MoveHint.ShowIfNeeded(MainCanvas.transform, this);

            // 시작 스킬: 장착한 원소의 일반기 중 3개에서 하나를 골라 Lv.1로 시작
            List<LevelUpOption> options = levelUps.BuildStartOptions();
            if (options.Count == 0) { Resume(); return; }
            State = GameState.LevelUp;
            Time.timeScale = 0f;
            choosingStart = true;
            ShowCards(options);
        }

        /// <summary>이번 판에 남은 카드 다시 뽑기 횟수 (강화)</summary>
        public int RerollsLeft { get; private set; }
        bool choosingStart;

        void ShowCards(List<LevelUpOption> options) => LevelUpScreen.Show(choosingStart ? "시작 스킬" : "레벨 업!",
            choosingStart ? "처음 사용할 스킬을 고르세요" : "Lv." + Player.Experience.Level, options, OnOptionPicked, RerollsLeft, RerollCards);

        /// <summary>후보를 새로 뽑는다. 체력 회복 카드밖에 없을 때는 쓰지 않는다</summary>
        void RerollCards()
        {
            if (RerollsLeft <= 0 || State != GameState.LevelUp) return;
            List<LevelUpOption> options = choosingStart ? levelUps.BuildStartOptions() : levelUps.BuildOptions();
            if (options.Count == 0) return;
            RerollsLeft--;
            ShowCards(options);
        }

        // ---------- 레벨업 ----------

        /// <returns>선택 창을 열었으면 true (후보가 0개여도 체력 회복 카드로 연다)</returns>
        bool OpenLevelUp()
        {
            List<LevelUpOption> options = levelUps.BuildOptions();
            // 후보가 0개면 체력 회복 카드 하나만 보여 준다
            if (options.Count == 0) options.Add(levelUps.MakeHealOption());
            State = GameState.LevelUp;
            Time.timeScale = 0f;
            Joystick.ResetInput();
            choosingStart = false;
            ShowCards(options);
            return true;
        }

        void OnOptionPicked(LevelUpOption option)
        {
            levelUps.Apply(option);
            // 한 번에 여러 레벨이 올랐으면 이어서 연다
            while (Player.Experience.ConsumePendingLevelUp())
                if (OpenLevelUp()) return;
            Resume();
        }

        // ---------- 보물상자 ----------

        /// <summary>상자를 연다: 유물 몇 개 중 하나를 고른다. 유물을 다 모았으면 가진 스킬이 바로 강해진다</summary>
        public void OpenChest()
        {
            if (State != GameState.Playing) return;
            State = GameState.Chest;
            Time.timeScale = 0f;
            Joystick.ResetInput();
            List<RelicKind> relics = ConfigAsset.relics.fromChest ? Relics.Draw() : null;
            if (relics != null && relics.Count > 0) ChestScreen.ShowRelics(relics, OnRelicPicked);
            else ChestScreen.Show(levelUps.OpenChest(), Resume);
        }

        void OnRelicPicked(RelicKind relic)
        {
            Relics.Gain(relic);
            Resume();
        }

        void Resume()
        {
            State = GameState.Playing;
            Time.timeScale = 1f;
        }

        // ---------- 일시정지·설정·뒤로 가기 ----------

        public void PauseRun()
        {
            if ((State != GameState.Playing && State != GameState.Resuming) || ScreenFade.Busy) return;
            countdown.Cancel();
            State = GameState.Paused;
            Time.timeScale = 0f;
            Joystick.ResetInput();
            Sound.Duck(true);
            pause.Show();
        }

        public void ContinueRun()
        {
            if (State != GameState.Paused) return;
            pause.Close();
            Sound.Duck(false);
            if (ConfigAsset.resumeCountdown <= 0f) { Resume(); return; }
            // 바로 움직이면 눈앞의 공격을 피할 틈이 없으므로 3초를 세고 시작한다
            State = GameState.Resuming;
            countdown.Begin(ConfigAsset.resumeCountdown, Resume);
        }

        public void OpenSettings() => settings.Show();

        public void AskQuitRun() =>
            confirm.Ask("포기할까요?", "지금까지 번 금화 " + GoldSoFar(false) + "만 받고\n로비로 돌아가요", "포기하기", "계속하기", QuitRun);

        void QuitRun()
        {
            GiveReward(false);
            ScreenFade.Run(Restart);
        }

        // ---------- 보상·상점 ----------

        int GoldSoFar(bool victory) => Rewards.GoldFor(ConfigAsset.growth, Elapsed, RunDuration, EliteKills, victory);

        /// <summary>한 판의 보상을 정하고 바로 저장한다. 두 번째부터는 null</summary>
        RunReward GiveReward(bool victory)
        {
            if (rewardGiven) return null;
            rewardGiven = true;
            RunReward reward = Rewards.Give(database, Stage, Elapsed, RunDuration, EliteKills, victory);
            reward.quests = Inventory.CountRun(new RunTally
            {
                kills = Kills, elites = EliteKills, reactions = DamageSystem.ReactionCount, relics = Relics.Owned.Count,
                level = Player.Experience.Level, seconds = Elapsed, victory = victory, a = SlotA, b = SlotB
            });
            return reward;
        }

        public void OpenItem(ItemStack kind) => itemInfo.Show(kind);

        /// <summary>오늘의 의뢰와 출석 선물 창</summary>
        public void OpenDaily() => daily.Show();

        /// <summary>얻은 물건을 크게 보여 준다</summary>
        public void ShowItems(string title, List<ItemStack> items) => rewardScreen.Show(title, items);

        /// <summary>산 상자를 띄운다. 플레이어가 눌러서 연다 (물건은 이미 저장되어 있다)</summary>
        public void OpenBox(bool element, BoxTier tier, ItemStack item) =>
            boxScreen.Show((tier == BoxTier.Normal ? "" : tier == BoxTier.Premium ? "고급 " : "왕실 ") + (element ? "원소 상자" : "장비 상자"), item, element, tier, ConfigAsset.growth.BoxOdds(tier).Lowest);

        /// <summary>광고를 보여 주고 끝까지 보면 알려 준다</summary>
        public void WatchAd(System.Action watched) => adScreen.Show(watched);

        /// <summary>금화나 가진 물건이 바뀐 뒤 열려 있는 화면을 맞춘다</summary>
        public void RefreshItems()
        {
            lobby.RefreshItems();
            if (itemInfo.IsOpen) itemInfo.RefreshItems();
            daily.RefreshItems();
        }

        /// <summary>휴대폰의 뒤로 가기 버튼 (PC에서는 Esc). 맨 위에 떠 있는 창부터 닫는다.</summary>
        public void OnBack()
        {
            if (ScreenFade.Busy) return;
            if (confirm.IsOpen) { confirm.Back(); return; }
            if (settings.IsOpen) { settings.Back(); return; }
            if (adScreen.IsOpen) return;
            if (boxScreen.IsOpen) { boxScreen.Tap(); return; }
            if (rewardScreen.IsOpen) { rewardScreen.TryClose(); return; }
            if (itemInfo.IsOpen) { itemInfo.Back(); return; }
            if (daily.IsOpen) { daily.Back(); return; }
            switch (State)
            {
                case GameState.Playing: PauseRun(); break;
                case GameState.Resuming: PauseRun(); break;
                case GameState.Paused: pause.Back(); break;
                case GameState.BossIntro: SkipIntro(); break;
                case GameState.Chest: ChestScreen.TryClose(); break;
                case GameState.ElementSelect:
                    if (!lobby.Back())
                        confirm.Ask("게임을 끝낼까요?", "진행한 내용은 저장되어 있어요", "끝내기", "더 하기", Application.Quit);
                    break;
                case GameState.Victory:
                case GameState.Defeat:
                    if (ResultShown) ScreenFade.Run(Restart);
                    break;
            }
        }

        /// <summary>전화가 오거나 다른 앱으로 넘어가면 자동으로 멈춘다 (에디터에서는 조정 작업을 방해하므로 제외)</summary>
        void OnApplicationPause(bool paused)
        {
            if (paused && !Application.isEditor) PauseRun();
        }

        // ---------- 진행 ----------

        void Update()
        {
            Keyboard kb = Keyboard.current;
            if (kb != null && kb.escapeKey.wasPressedThisFrame) OnBack();
            // 보스가 나오는 동안에도 흩어진 구슬은 마저 모인다
            if (State == GameState.BossIntro) XpOrb.TickAll(Time.deltaTime, Player, ConfigAsset);
            if (State != GameState.Playing) return;
            float dt = Time.deltaTime;
            Elapsed += dt;

            XpOrb.TickAll(dt, Player, ConfigAsset);

            if (!BossPhase && Elapsed >= RunDuration) StartBossPhase();

            while (State == GameState.Playing && Player.Experience.ConsumePendingLevelUp())
                if (OpenLevelUp()) break;
        }

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        /// <summary>테스트용: 경과 시간을 보스 등장 시각으로 넘긴다. 보스는 평소와 같은 경로로 등장한다.</summary>
        /// <returns>이동했으면 true (전투 중이 아니거나 이미 보스전이면 false)</returns>
        public bool DebugSkipToBoss()
        {
            if (State != GameState.Playing || BossPhase) return false;
            Elapsed = Mathf.Max(Elapsed, RunDuration);
            return true;
        }
#endif

        void StartBossPhase()
        {
            BossPhase = true;
            GameConfig cfg = ConfigAsset;
            Vector2 center = Player.Position;
            BossArena.Create(center, cfg.bossArenaRadius, database, Stage);
            Spawner.ClearEnemies();
            elites.OnBossPhase(BossArena.Active);
            XpOrb.AttractAll();

            // 화면 위쪽에 보이는 자리에 나온다
            Enemy boss = Spawner.SpawnBoss(center + Vector2.up * Mathf.Clamp(cfg.bossArenaRadius - BossData.radius - 0.3f, 0.5f, 5.6f));
            view.Zoom = cfg.bossCameraZoom;
            Sound.Music(database.bossMusic);
            if (!cfg.bossIntro) { Sound.Play(Sfx.BossWarn); BeginBossFight(); return; }
            State = GameState.BossIntro;
            Joystick.ResetInput();
            boss.Halt();
            intro = BossIntro.Play(this, boss, view, introScreen, BeginBossFight);
        }

        void SkipIntro()
        {
            if (intro != null) intro.Skip();
        }

        void BeginBossFight()
        {
            intro = null;
            State = GameState.Playing;
            Hud.ShowBoss(Spawner.Boss);
            Spawner.Boss.GetComponent<BossController>().Wake();
        }

        public void OnEnemyKilled(Enemy enemy, bool rewarded)
        {
            if (rewarded) Kills++;
            if (rewarded && enemy.IsElite) EliteKills++;
            if (enemy.IsBoss && rewarded) Finish(true);
        }

        public void OnPlayerDead() => Finish(false);

        void Finish(bool victory)
        {
            if (State == GameState.Victory || State == GameState.Defeat) return;
            State = victory ? GameState.Victory : GameState.Defeat;
            // 승리하면 다음 스테이지가 열린다
            if (victory && StageIndex >= SaveData.UnlockedStage) SaveData.UnlockedStage = StageIndex + 1;
            RunReward reward = GiveReward(victory);
            // 이기면 보스가 무너지는 모습을 끝까지 보여 주고, 지면 그대로 멈춘다
            if (victory) BossController.ClearHazards();
            else Time.timeScale = 0f;
            Joystick.ResetInput();
            LevelUpScreen.Hide();
            Hud.HideBanner();
            Sound.Music(null);
            StartCoroutine(ShowResult(victory, reward));
        }

        /// <summary>결과 화면이 떴는지 (사망 동작이 끝나기를 기다리는 동안은 false)</summary>
        public bool ResultShown { get; private set; }

        /// <summary>쓰러지는 모습을 보여 준 뒤 결과 화면을 띄운다</summary>
        System.Collections.IEnumerator ShowResult(bool victory, RunReward reward)
        {
            if (victory)
            {
                // 마지막 한 방은 잠깐 느리게
                Time.timeScale = 0.25f;
                yield return new WaitForSecondsRealtime(0.45f);
                Time.timeScale = 1f;
                yield return new WaitForSecondsRealtime(Mathf.Max(0f, ConfigAsset.bossDeathTime - 0.45f));
                Time.timeScale = 0f;
            }
            else if (ConfigAsset.resultDelay > 0f) yield return new WaitForSecondsRealtime(ConfigAsset.resultDelay);
            Hud.SetVisible(false);   // 결과 화면 뒤에 체력·스킬 표시가 비치지 않게
            HasNextStage = victory && database.stages != null && StageIndex + 1 < database.stages.Count;
            Sound.Play(victory ? Sfx.Win : Sfx.Lose);
            result.Show(victory, HasNextStage, Stage != null ? database.StageTitle(StageIndex) : "", Elapsed, Player.Experience.Level, Kills, database.PortraitOf(SlotA), reward);
            ResultShown = true;
        }

        /// <summary>이겼고 다음 스테이지가 있으면 true</summary>
        public bool HasNextStage { get; private set; }

        /// <summary>로비를 거치지 않고 바로 한 판 더. 이겼으면 다음 스테이지로 간다.</summary>
        void RunAgain()
        {
            SaveData.SelectedStage = HasNextStage ? StageIndex + 1 : StageIndex;
            runAgain = true;
            Restart();
        }

        public void Restart()
        {
            Time.timeScale = 1f;
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex >= 0
                ? SceneManager.GetActiveScene().buildIndex : 0);
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            Time.timeScale = 1f;
        }
    }

    /// <summary>카메라가 플레이어를 부드럽게 따라간다. 보스가 나올 때는 잠시 그쪽을 비추고, 보스전에서는 조금 멀어진다</summary>
    public class CameraFollow : MonoBehaviour
    {
        Transform target;
        Camera cam;
        Vector3 basePos;
        Vector2? focus;
        float size, calm;

        /// <summary>화면에 담기는 넓이의 배율 (1 = 평소)</summary>
        public float Zoom = 1f;

        public void Init(Transform follow)
        {
            target = follow;
            cam = GetComponent<Camera>();
            size = cam.orthographicSize;
            basePos = transform.position;
        }

        /// <summary>그 자리를 비춘다. Release를 부르면 플레이어에게 돌아온다</summary>
        public void Focus(Vector2 point)
        {
            focus = point;
            calm = 1f;
        }

        public void Release() => focus = null;

        void LateUpdate()
        {
            if (target == null) return;
            // 흔들림은 따라가는 위치 위에 덧씌운다 (흔들림이 추적 계산에 섞이지 않게 기준 위치를 따로 둔다)
            Vector2 at = focus ?? (Vector2)target.position;
            if (!focus.HasValue) calm = Mathf.MoveTowards(calm, 0f, Time.deltaTime * 2f);
            basePos = Vector3.Lerp(basePos, new Vector3(at.x, at.y, basePos.z), 1f - Mathf.Exp(-Mathf.Lerp(14f, 7f, calm) * Time.deltaTime));
            float goal = size * Mathf.Max(0.1f, Zoom);
            if (Mathf.Abs(cam.orthographicSize - goal) > 0.001f) cam.orthographicSize = Mathf.Lerp(cam.orthographicSize, goal, 1f - Mathf.Exp(-4f * Time.deltaTime));
            Vector2 shake = Juice.Tick(Time.unscaledDeltaTime);
            transform.position = basePos + new Vector3(shake.x, shake.y, 0f);
        }
    }

    /// <summary>
    /// 무한 바닥. 타일 몇 장을 카메라 주변에 격자로 깔고, 카메라가 움직이면 타일 크기 단위로 다시 맞춘다.
    /// 칸 좌표로 그림을 고르므로 멀리 갔다 돌아와도 같은 자리에 같은 바닥이 있다.
    /// </summary>
    public class GroundScroller : MonoBehaviour
    {
        const float TileSize = 8f;
        const int Cols = 5, Rows = 5;       // 펼친 폴더블·태블릿처럼 넓은 화면까지 덮는다

        GameManager gm;
        Transform[] tiles;
        SpriteRenderer[] renderers;
        Sprite[] variants;
        Material plain, graded;
        int baseX, baseY;
        bool dirty = true;

        public void SetStage(StageData stage, Sprite fallback)
        {
            if (renderers == null) return;
            variants = stage.grounds != null && stage.grounds.Length > 0 ? stage.grounds : new[] { fallback };
            if (stage.grade > 0f) Vfx.GradeGround(ref graded, stage, true);
            Material material = stage.grade > 0f && graded != null ? graded : plain;
            for (int i = 0; i < renderers.Length; i++)
            {
                renderers[i].color = stage.groundTint;
                renderers[i].sharedMaterial = material;
            }
            dirty = true;
            Reposition();
        }

        public void Init(GameManager manager)
        {
            gm = manager;
            variants = new[] { gm.Database.groundTile };
            tiles = new Transform[Cols * Rows];
            renderers = new SpriteRenderer[Cols * Rows];
            for (int i = 0; i < tiles.Length; i++)
            {
                renderers[i] = Gfx.NewSprite("Tile", transform, variants[0], Gfx.OrderGround, Color.white);
                tiles[i] = renderers[i].transform;
            }
            plain = renderers[0].sharedMaterial;
            Reposition();
        }

        void LateUpdate() => Reposition();

        void Reposition()
        {
            if (gm == null || gm.Cam == null) return;
            Vector3 cam = gm.Cam.transform.position;
            int x0 = Mathf.RoundToInt(cam.x / TileSize), y0 = Mathf.RoundToInt(cam.y / TileSize);
            if (!dirty && x0 == baseX && y0 == baseY) return;
            baseX = x0;
            baseY = y0;
            dirty = false;
            int i = 0;
            for (int y = 0; y < Rows; y++)
            for (int x = 0; x < Cols; x++, i++)
            {
                int tx = x0 + x - Cols / 2, ty = y0 + y - Rows / 2;
                Sprite sprite = variants[Pick(tx, ty, variants.Length)];
                renderers[i].sprite = sprite;
                // 타일 사이에 틈이 보이지 않도록 아주 조금 크게 깐다
                tiles[i].localScale = Gfx.ScaleFor(sprite, TileSize * 1.002f, TileSize * 1.002f);
                tiles[i].position = new Vector3(tx * TileSize, ty * TileSize, 0f);
            }
        }

        static int Pick(int x, int y, int count)
        {
            if (count <= 1) return 0;
            unchecked
            {
                uint h = (uint)x * 73856093u ^ (uint)y * 19349663u;
                h = (h ^ (h >> 13)) * 1274126177u;
                return (int)((h ^ (h >> 16)) % (uint)count);
            }
        }
    }
}
