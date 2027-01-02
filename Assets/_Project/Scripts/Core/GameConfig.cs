using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 게임 전역 수치. 전부 테스트 값이며 Inspector에서 조정한다.
    /// </summary>
    [CreateAssetMenu(menuName = "ElementMage/Game Config", fileName = "GameConfig")]
    public class GameConfig : ScriptableObject
    {
        [Header("판 진행")]
        [Tooltip("보스가 등장하는 시간(초). 테스트할 때는 줄여서 쓴다.")]
        public float runDuration = 480f;
        public int maxActiveSlots = 5;
        public int maxPassiveSlots = 5;
        [Tooltip("이 플레이어 레벨부터 궁극기가 후보에 등장")]
        public int ultimateUnlockLevel = 5;

        [Header("플레이어")]
        public float playerMaxHp = 100f;
        public float playerMoveSpeed = 4.2f;
        public float playerRadius = 0.35f;
        [Tooltip("피격 후 무적 시간")]
        public float playerHitInvincibleTime = 0.6f;
        public float pickupRadius = 1.8f;
        public float orbMagnetSpeed = 12f;

        [Header("경험치 (다음 레벨 필요량 = base + growth × (레벨-1))")]
        public float xpBase = 10f;
        public float xpGrowthPerLevel = 6f;
        [Tooltip("오브 개수 상한. 넘으면 새 오브를 만들지 않고 가장 가까운 오브에 경험치를 합친다")]
        public int maxXpOrbs = 250;

        [Header("경험치 수입 (목표: 8분에 레벨 45 — 테스트 값)")]
        [Tooltip("처치 즉시 받는 경험치 = 적 경험치 × 이 값 (아주 적은 기본 수입)")]
        public float killXpRatio = 0.2f;
        [Tooltip("이 시각(초)부터 튼튼한 몬스터가 중간 보석을 떨어뜨린다. 그 전에는 모두 작은 보석이다")]
        public float orbMidTime = 120f;
        [Tooltip("이 시각(초)부터 가장 강한 몬스터가 큰 보석을 떨어뜨린다")]
        public float orbLargeTime = 300f;
        [Tooltip("튼튼한 몬스터(EnemyData.orbTier 1 이상)의 보석이 중간 보석일 확률")]
        [Range(0f, 1f)] public float orbMidChance = 0.6f;
        [Tooltip("가장 강한 몬스터(EnemyData.orbTier 2)의 보석이 큰 보석일 확률")]
        [Range(0f, 1f)] public float orbLargeChance = 0.15f;
        [Tooltip("정예가 쓰러지며 떨어뜨리는 보석 수")]
        public int eliteOrbCount = 6;
        [Tooltip("오브 등급별 경험치 (소·중·대). 적 종류와 무관한 고정값")]
        public int[] orbTierValues = { 2, 6, 25 };
        [Tooltip("오브 등급별 표시 크기 (소·중·대, 월드 단위)")]
        public float[] orbTierSizes = { 0.38f, 0.52f, 0.72f };

        [Header("바닥에 흩어진 작은 보석과 자석")]
        [Tooltip("돌아다니며 줍는 작은 보석이 주변에 이만큼 깔려 있게 채운다. 0이면 생기지 않는다")]
        public int fieldOrbCount = 14;
        [Tooltip("작은 보석 하나를 새로 채우는 간격(초): 시작할 때")]
        public float fieldOrbInterval = 1.6f;
        [Tooltip("작은 보석 하나를 새로 채우는 간격(초): 큰 보석이 나오기 시작한 뒤")]
        public float fieldOrbLateInterval = 3.5f;
        [Tooltip("첫 자석(화면의 오브를 전부 끌어옴)이 생기는 시간(초)")]
        public float magnetFirstTime = 120f;
        [Tooltip("자석이 생기는 간격(초). 0이면 생기지 않는다")]
        public float magnetInterval = 150f;
        [Tooltip("화면 가장자리 바깥으로 이만큼 떨어진 곳에 생성")]
        public float floorOrbMargin = 1.2f;

        [Header("결과 화면")]
        [Tooltip("승패가 정해진 뒤 결과 화면이 뜨기까지의 실제 시간(초). 이 동안 화면은 멈추고 사망 동작만 재생된다")]
        public float resultDelay = 1.2f;

        [Header("카메라")]
        [Tooltip("세로 화면 기준 직교 카메라 크기(화면 절반 높이)")]
        public float cameraOrthoSize = 10.5f;

        [Header("스폰")]
        [Tooltip("1초에 나타나는 적 수. 판 시작부터 보스까지를 같은 간격으로 나눈 값이라, 8분에 17칸이면 한 칸이 30초다. 칸 사이는 부드럽게 이어진다")]
        public float[] spawnPerSecond = { 1.4f, 1.9f, 2.6f, 2.6f, 3.6f, 4.8f, 4.4f, 6.2f, 7.6f, 6.6f, 9f, 10.5f, 9f, 12.5f, 14.5f, 12.5f, 16f };
        public int maxEnemies = 220;
        [Tooltip("화면 대각선 바깥으로 이만큼 더 떨어진 곳에 생성")]
        public float spawnMargin = 1.5f;
        [Tooltip("분당 적 체력 증가율 (0.35 = 1분마다 +35%)")]
        public float enemyHpGrowthPerMinute = 0.1f;
        [Tooltip("후반으로 갈수록 체력이 더 가파르게 오르는 정도 (분의 제곱에 곱한다). 배율 = 1 + 분×위 값 + 분×분×이 값")]
        public float enemyHpGrowthCurve = 0.18f;
        [Tooltip("플레이어와 이보다 멀어진 적은 반대편으로 재배치")]
        public float despawnDistance = 20f;

        [Header("정예와 보물상자 (등장 시간·종류·체력은 GameDatabase의 elites)")]
        [Tooltip("정예가 받는 외부 힘 비율 (파도·분출에 덜 밀린다)")]
        [Range(0f, 1f)] public float eliteForceFactor = 0.35f;
        [Tooltip("정예가 받는 속박 시간 비율")]
        [Range(0f, 1f)] public float eliteRootFactor = 0.5f;
        [Tooltip("보물상자가 강화하는 스킬 수의 확률 (1개·2개·3개). 합이 1이 아니어도 비율로 계산한다")]
        public float[] chestCountChances = { 0.6f, 0.3f, 0.1f };

        [Header("봉숭이")]
        [Tooltip("터질 때 곁의 몬스터가 받는 피해. 봉숭이의 최대 체력에 곱한다")]
        public float podBlast = 1.5f;

        [Header("유물 (한 판 안에서만)")]
        public RelicSettings relics = new RelicSettings();

        [Header("이동 제어 (2-3)")]
        [Tooltip("지속형 외부 힘 합계 상한")]
        public float maxContinuousForce = 6f;
        [Tooltip("적 전체 속도 상한")]
        public float maxEnemySpeed = 9f;
        [Tooltip("순간형 힘이 적용되는 시간")]
        public float impulseDuration = 0.25f;
        [Tooltip("보스에게 적용되는 외부 힘 비율")]
        public float bossForceFactor = 0.3f;

        [Header("등급·합성·보상·상점 (시작값)")]
        public GrowthSettings growth = new GrowthSettings();

        [Header("매일 할 거리 (시작값)")]
        public DailySettings daily = new DailySettings();

        [Header("상태이상 (2-4)")]
        public float burnDuration = 3f;
        public float burnDps = 4f;
        public float burnTickInterval = 0.5f;
        public float wetDuration = 3f;
        [Range(0f, 1f)] public float wetSlow = 0.1f;
        [Tooltip("보스가 받는 젖음 감속 비율")]
        public float bossWetSlowFactor = 0.5f;

        [Header("상성 (맵의 몬스터는 모두 그 맵의 속성을 타고난다)")]
        [Tooltip("몬스터의 속성과 같은 원소로 때릴 때의 피해 배율 (0.75 = 25% 덜 들어간다)")]
        [Range(0f, 1f)] public float sameElementDamage = 0.75f;
        [Tooltip("몬스터의 속성이 원소 반응에 한 번 쓰이면 이 시간(초)이 지나야 다시 반응한다. 반응에 휩쓸린 적도 함께 쉰다")]
        public float innateRecharge = 5f;

        [Header("풀 상태이상 (테스트 값)")]
        [Tooltip("씨앗 지속 시간")]
        public float seedDuration = 4f;
        [Tooltip("씨앗이 심어진 적이 죽으면 새싹이 터지며 주는 피해 (원소 없음 → 연쇄는 씨앗 있는 적끼리만)")]
        public float seedSproutDamage = 6f;
        public float seedSproutRadius = 1.1f;
        [Tooltip("죽은 뒤 새싹이 터지기까지의 지연 (연쇄가 눈에 보이게)")]
        public float seedSproutDelay = 0.15f;
        [Tooltip("보스가 속박 대신 받는 감속 비율")]
        [Range(0f, 1f)] public float bossRootSlow = 0.4f;

        [Header("증발 폭발 (2-5)")]
        public float reactionDamage = 18f;
        public float reactionRadius = 1.5f;
        [Tooltip("적별 재발동 대기 시간 (모든 원소 반응 공통)")]
        public float reactionCooldown = 1f;

        [Header("산불 (풀+불, 테스트 값)")]
        [Tooltip("반응이 일어난 적이 받는 피해")]
        public float wildfireDamage = 25f;
        [Tooltip("불이 옮겨붙는 반경")]
        public float wildfireSpreadRadius = 3f;
        [Tooltip("한 번에 옮겨붙는 최대 적 수")]
        public int wildfireSpreadCount = 5;
        [Tooltip("옮겨붙은 적이 받는 피해 (화상도 걸린다)")]
        public float wildfireSpreadDamage = 12f;
        [Tooltip("옮겨붙은 적에게 씨앗이 있으면 다음 산불이 일어나기까지의 지연")]
        public float wildfireChainDelay = 0.25f;

        [Header("개화 (풀+물, 테스트 값)")]
        public float bloomDamage = 15f;
        public float bloomRadius = 1.7f;
        [Tooltip("꽃 주변 적 속박 시간")]
        public float bloomRootDuration = 0.4f;
        [Tooltip("개화 1회당 플레이어 회복량")]
        public float bloomHeal = 1f;
        [Tooltip("개화 회복의 최소 간격(초). 회복이 쏟아지지 않게 하는 상한")]
        public float bloomHealInterval = 6f;

        [Header("레벨업 후보 가중치")]
        [Tooltip("보유 스킬 강화 카드 가중치")]
        public float ownedUpgradeWeight = 2f;
        [Tooltip("신규 스킬 카드 가중치")]
        public float newSkillWeight = 1f;
        [Tooltip("보유 액티브가 fewActivesThreshold 이하일 때의 신규 스킬 가중치")]
        public float newSkillWeightWhenFew = 3f;
        public int fewActivesThreshold = 2;
        public float passiveWeight = 1f;
        public float ultimateWeight = 1.5f;
        [Tooltip("레벨업 후보가 0개일 때 나오는 체력 회복 카드의 회복량 (최대 체력 대비)")]
        [Range(0f, 1f)] public float fallbackHealRatio = 0.3f;
        [Tooltip("히든 4번째 카드 등장 연출 시간. 이 동안 모든 카드 입력 잠금")]
        public float hiddenCardRevealTime = 0.5f;

        [Header("보스 (2-6)")]
        [Tooltip("보스전 원형 아레나 반지름")]
        public float bossArenaRadius = 11f;
        [Tooltip("보스전 중 일반 적 스폰 배율 (0 = 스폰 중단)")]
        public float bossSpawnRateMultiplier = 0f;
        public float bossTelegraphTime = 1f;
        public float bossDashSpeed = 14f;
        public float bossDashDuration = 0.55f;
        public float bossDashCooldown = 3.5f;
        public float bossDashDamageMultiplier = 1.5f;

        [Header("용암 분출 (화염 맵 보스의 두 번째 공격)")]
        [Tooltip("한 번에 떨어지는 용암 덩이 수. 첫 덩이는 플레이어를 노리고 나머지는 둘레에 흩어진다")]
        public int eruptionCount = 5;
        [Tooltip("덩이 하나가 터지는 반지름")]
        public float eruptionRadius = 1.1f;
        [Tooltip("바닥에 붉은 표시가 뜨고 떨어지기까지의 시간")]
        public float eruptionDelay = 1.25f;
        [Tooltip("덩이와 덩이 사이의 간격")]
        public float eruptionInterval = 0.22f;
        [Tooltip("보스가 멈춰 서서 뿜는 시간")]
        public float eruptionCastTime = 0.9f;
        public float eruptionDamage = 14f;
        [Tooltip("떨어진 자리에 용암이 남는 시간")]
        public float lavaDuration = 2.5f;
        [Tooltip("용암을 밟았을 때의 피해 (피격 무적 시간마다 한 번)")]
        public float lavaDamage = 5f;

        [Header("보스 공격: 부채꼴 쏟아 내기 (안개깃·달두꺼비·그믐나무)")]
        [Tooltip("붉은 줄로 길을 보여 주는 시간")]
        public float volleyWindup = 0.9f;
        [Tooltip("몇 번 쏟아 내는지")]
        public int volleyCount = 3;
        [Tooltip("다음 번까지의 간격")]
        public float volleyInterval = 0.6f;
        [Tooltip("한 번에 나가는 수. 짝수 번째는 하나 적게, 사이사이로 나간다")]
        public int volleyShots = 5;
        [Tooltip("부채꼴의 벌어진 각도")]
        public float volleySpread = 76f;
        public float volleySpeed = 7f;
        public float volleyDamage = 11f;

        [Header("보스 공격: 땅울림 (바위등·그믐나무)")]
        [Tooltip("첫 번째로 울리는 발밑 원의 반지름. 두 번째는 이 바깥쪽 고리 (반지름 2.5배까지)")]
        public float quakeRadius = 2.7f;
        [Tooltip("붉은 표시가 뜨고 울리기까지의 시간")]
        public float quakeDelay = 1.1f;
        public float quakeDamage = 15f;

        [Header("보스 공격: 도약 (달두꺼비)")]
        [Tooltip("이어서 뛰는 횟수")]
        public int leapCount = 3;
        [Tooltip("내려올 자리를 보여 주고 떨어지기까지의 시간")]
        public float leapDelay = 1f;
        public float leapRadius = 1.75f;
        public float leapHeight = 3.2f;
        [Tooltip("뛰고 나서 숨을 고르는 시간")]
        public float leapPause = 0.35f;
        public float leapDamage = 15f;

        [Header("보스 공격: 뿌리 (그믐나무)")]
        [Tooltip("차례로 솟는 뿌리 수")]
        public int rootCount = 7;
        public float rootInterval = 0.4f;
        [Tooltip("붉은 표시가 뜨고 솟기까지의 시간")]
        public float rootDelay = 0.95f;
        public float rootRadius = 0.8f;
        [Tooltip("솟은 채로 남는 시간")]
        public float rootDuration = 1.5f;
        public float rootDamage = 11f;

        [Header("보스 등장과 싸움터")]
        [Tooltip("등장 연출을 보여 준다")]
        public bool bossIntro = true;
        [Tooltip("보스전 동안 화면에 담기는 넓이 (1 = 평소)")]
        public float bossCameraZoom = 1.25f;
        [Tooltip("등장한 뒤 첫 공격까지의 시간")]
        public float bossFirstWait = 1.5f;
        [Tooltip("플레이어가 멀어졌을 때 걷는 빠르기 (1 = 평소)")]
        public float bossHurry = 1.8f;
        [Tooltip("공격을 마치고 멈춰 서 있는 시간 (때릴 틈)")]
        public float bossRecover = 0.7f;
        [Tooltip("보스가 쓰러진 뒤 결과 화면까지의 시간")]
        public float bossDeathTime = 2.3f;

        [Header("보스 공격: 뿔 휘두르기 (이끼뿔)")]
        [Tooltip("이어서 휘두르는 횟수")]
        public int sweepCount = 1;
        [Tooltip("붉은 부채꼴이 뜨고 휘두르기까지의 시간")]
        public float sweepWindup = 0.95f;
        public float sweepRadius = 3.9f;
        [Tooltip("부채꼴의 벌어진 각도")]
        public float sweepArc = 140f;
        public float sweepDamage = 15f;

        [Header("보스 공격: 가시 행렬 (이끼뿔)")]
        [Tooltip("앞발을 들고 내리찍기까지의 시간")]
        public float marchWindup = 0.95f;
        [Tooltip("뻗어 나가는 갈래 수")]
        public int marchLines = 3;
        [Tooltip("갈래 사이의 각도")]
        public float marchGap = 40f;
        [Tooltip("한 갈래의 가시 수")]
        public int marchSpikes = 7;
        [Tooltip("가시와 가시 사이의 간격")]
        public float marchStep = 0.17f;
        public float marchDamage = 11f;

        [Header("보스 공격: 사방 불덩이 (화산뿔)")]
        [Tooltip("발을 구르는 횟수. 두 번째는 첫 번째의 사이사이로 나간다")]
        public int novaCount = 2;
        [Tooltip("한 번에 나가는 수")]
        public int novaShots = 10;
        public float novaWindup = 0.95f;
        public float novaSpeed = 5.5f;
        public float novaDamage = 11f;

        [Header("보스 공격: 급강하 (안개깃)")]
        [Tooltip("가로지르는 횟수")]
        public int swoopPasses = 2;
        [Tooltip("붉은 길이 뜨고 덮치기까지의 시간")]
        public float swoopWarn = 0.85f;
        [Tooltip("부딪히면 돌진과 같은 배율로 다친다")]
        public float swoopSpeed = 16f;

        [Header("보스 공격: 회오리 (안개깃)")]
        public float gustWindup = 0.9f;
        [Tooltip("일으키는 횟수")]
        public int gustWaves = 2;
        [Tooltip("한 번에 생기는 수")]
        public int gustCount = 5;
        [Tooltip("다음 번까지의 간격")]
        public float gustInterval = 1f;
        public float gustSpeed = 3.4f;
        [Tooltip("맞는 판정의 반지름")]
        public float gustRadius = 0.55f;
        public float gustDamage = 11f;

        [Header("보스 공격: 구르기 (바위등)")]
        [Tooltip("이어서 구르는 횟수")]
        public int rollCount = 3;
        [Tooltip("붉은 길이 뜨고 구르기까지의 시간")]
        public float rollWindup = 1f;
        [Tooltip("부딪히면 돌진과 같은 배율로 다친다")]
        public float rollSpeed = 11f;

        [Header("보스 공격: 낙석 (바위등)")]
        [Tooltip("떨어지는 바위 수. 세 개에 하나는 플레이어를 노린다")]
        public int rockCount = 10;
        public float rockInterval = 0.3f;
        [Tooltip("붉은 표시가 뜨고 떨어지기까지의 시간")]
        public float rockDelay = 1.15f;
        public float rockRadius = 1.05f;
        public float rockDamage = 14f;

        [Header("보스 공격: 혀 (달두꺼비)")]
        [Tooltip("이어서 내지르는 횟수")]
        public int tongueCount = 3;
        [Tooltip("붉은 길이 뜨고 내지르기까지의 시간")]
        public float tongueWindup = 0.9f;
        public float tongueLength = 7f;
        public float tongueWidth = 1.3f;
        public float tongueDamage = 14f;

        [Header("기타")]
        [Tooltip("일시정지를 풀고 다시 움직이기까지 세는 시간(초). 0이면 바로 시작한다")]
        public float resumeCountdown = 3f;
        public bool showDamageNumbers = true;
        public int maxDamagePopups = 40;

        /// <summary>그 시각(초)에 태어나는 적의 체력 배율. 뒤로 갈수록 가파르게 오른다</summary>
        public float EnemyHpAt(float seconds)
        {
            float min = seconds / 60f;
            return 1f + min * enemyHpGrowthPerMinute + min * min * enemyHpGrowthCurve;
        }

        /// <summary>판 진행도(0~1)에서 1초에 나타나는 적 수</summary>
        public float SpawnRateAt(float progress)
        {
            if (spawnPerSecond == null || spawnPerSecond.Length == 0) return 1f;
            float x = Mathf.Clamp01(progress) * (spawnPerSecond.Length - 1);
            int i = Mathf.Min((int)x, spawnPerSecond.Length - 1);
            return Mathf.Lerp(spawnPerSecond[i], spawnPerSecond[Mathf.Min(i + 1, spawnPerSecond.Length - 1)], x - i);
        }
    }
}
