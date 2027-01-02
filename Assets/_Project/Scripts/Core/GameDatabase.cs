using System;
using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    [Serializable]
    public class SpawnEntry
    {
        public EnemyData enemy;
        [Tooltip("이 시간(초)부터 등장")]
        public float startTime;
        [Tooltip("이 시간(초)까지 등장. 0이면 끝까지")]
        public float endTime;
        public float weight = 1f;
    }

    /// <summary>정예가 나오는 시간표의 한 줄</summary>
    [Serializable]
    public class EliteEntry
    {
        public EnemyData enemy;
        [Tooltip("등장 시간(초)")]
        public float time;
        [Tooltip("이 등장 때의 체력 (스테이지 체력 배율이 곱해진다)")]
        public float hp = 100f;
    }

    /// <summary>주인공의 원소별 모습. 첫 번째로 고른 원소에 따라 머리가 불·물·풀로 바뀐다 (보기만 다르고 성능은 같다).</summary>
    [Serializable]
    public class HeroLook
    {
        public Element element;
        [Tooltip("로비·장비·결과 화면의 큰 그림")] public Sprite portrait;
        [Tooltip("전투에서 서 있을 때 번갈아 보여 줄 그림")] public Sprite[] idle;
        [Tooltip("전투에서 걸을 때 번갈아 보여 줄 그림")] public Sprite[] walk;
        [Tooltip("머리에서 나오는 빛")] public Color light = Color.white;
    }

    /// <summary>화면(로비·전투·레벨업·결과)에 쓰는 그림 묶음. Art/UI 폴더의 스프라이트와 이름이 같다.</summary>
    [Serializable]
    public class UiArt
    {
        [Header("그림")]
        [Tooltip("게임 로고")] public Sprite logo;
        [Tooltip("밤 풍경 위에 쓰는 밝은 로고")] public Sprite logoLight;
        [Tooltip("장비·도감 화면의 배경 그림")] public Sprite lobbyBack;
        [Tooltip("장비 화면에 크게 세우는 주인공 그림")] public Sprite hero;
        [Tooltip("주인공 뒤의 마법진 (틴트용)")] public Sprite rune;

        [Header("판 (9-slice)")]
        public Sprite panel;
        [Tooltip("밝은 카드")] public Sprite card;
        [Tooltip("특수 진화 카드")] public Sprite cardGold;
        [Tooltip("판 안쪽의 움푹한 칸")] public Sprite inset;
        [Tooltip("판 바깥 40만큼 번지는 그림자")] public Sprite shadow;
        [Tooltip("주 버튼")] public Sprite button;
        [Tooltip("누를 수 없는 버튼")] public Sprite buttonOff;
        [Tooltip("보조 버튼")] public Sprite buttonBlue;
        [Tooltip("그만두기 버튼")] public Sprite buttonRed;
        [Tooltip("이름표 (틴트용)")] public Sprite pill;
        [Tooltip("둥근 사각 테두리 (틴트용)")] public Sprite roundLine;
        [Tooltip("게이지 바탕")] public Sprite barBack;
        [Tooltip("게이지 채움 (틴트용)")] public Sprite barFill;
        [Tooltip("하단 탭 바탕")] public Sprite tabBar;
        [Tooltip("선택한 탭")] public Sprite tabOn;

        [Header("원·효과 (틴트용)")]
        public Sprite disc;
        public Sprite discLine;
        [Tooltip("위는 투명, 아래로 갈수록 진해지는 막")] public Sprite fade;
        [Tooltip("양끝이 사라지는 가로 띠")] public Sprite band;
        [Tooltip("제목 뒤로 퍼지는 빛살")] public Sprite rays;
        [Tooltip("화면 가장자리 어둡게")] public Sprite vignette;

        [Header("기호")]
        [Tooltip("오른쪽 화살표")] public Sprite chevron;
        public Sprite plus;
        public Sprite check;
        public Sprite swap;
        public Sprite skull;
        public Sprite clock;
        public Sprite star;
        public Sprite heart;
        public Sprite pause;
        public Sprite gear;
        public Sprite music;
        public Sprite sound;
        public Sprite shake;
        public Sprite close;
        [Tooltip("상점")] public Sprite shop;
        [Tooltip("광고 보기")] public Sprite ad;

        [Header("조이스틱")]
        public Sprite joyBase;
        public Sprite joyKnob;

        [Header("전투 화면 위쪽")]
        [Tooltip("경험치 막대를 감싼 나뭇가지")] public Sprite hudBranch;
        [Tooltip("시간을 적는 팻말")] public Sprite hudSign;
        [Tooltip("레벨을 적는 잎 고리")] public Sprite hudLevel;
    }

    /// <summary>전투 이펙트 그림. 흐려지며 사라지는 대신 몇 장이 넘어가며 터지고 부서진다.</summary>
    [Serializable]
    public class FxArt
    {
        [Tooltip("불 폭발 바깥 (틴트용)")] public Sprite[] burstOuter;
        [Tooltip("불 폭발 안쪽 (틴트용)")] public Sprite[] burstInner;
        [Tooltip("물 폭발 바깥 (틴트용)")] public Sprite[] waterOuter;
        [Tooltip("물 폭발 안쪽 (틴트용)")] public Sprite[] waterInner;
        [Tooltip("잎 폭발 바깥 (틴트용)")] public Sprite[] grassOuter;
        [Tooltip("잎 폭발 안쪽 (틴트용)")] public Sprite[] grassInner;
        [Tooltip("폭발 한가운데 (틴트용)")] public Sprite burstCore;
        [Tooltip("화염검 부채꼴 궤적 (180도)")] public Sprite[] slash;
        [Tooltip("푸른 화염검 부채꼴 궤적")] public Sprite[] slashBlue;
        [Tooltip("푸른 화염검 한 바퀴")] public Sprite[] spinBlue;
        [Tooltip("화염 검기")] public Sprite wave;
        [Tooltip("푸른 화염 검기")] public Sprite waveBlue;
        [Tooltip("화염구·운석 뒤에 남는 불꽃 자락")] public Sprite[] tail;
        [Tooltip("푸른 불꽃 자락")] public Sprite[] tailBlue;
        [Tooltip("바닥에 튀는 물 왕관")] public Sprite[] splash;
        [Tooltip("타격 번쩍임 (틴트용)")] public Sprite hit;
        [Tooltip("튀는 조각 (틴트용)")] public Sprite ember;
        [Tooltip("연기 뭉치 (틴트용)")] public Sprite puff;
        [Tooltip("반짝이는 별 (틴트용)")] public Sprite star;
        [Tooltip("흩날리는 잎 (틴트용)")] public Sprite leaf;
        [Tooltip("튀는 물방울 (틴트용)")] public Sprite drop;
        [Tooltip("솟구치는 불기둥. 끝까지 넘기면 처음과 이어진다")] public Sprite[] column;
        [Tooltip("푸른 불기둥")] public Sprite[] columnBlue;
        [Tooltip("운석이 떨어진 자리의 달아오른 금")] public Sprite crater;
        [Tooltip("푸른 금")] public Sprite craterBlue;
        [Tooltip("튀는 돌조각")] public Sprite rock;
    }

    /// <summary>
    /// 게임이 참조하는 모든 데이터·공용 스프라이트를 모아 둔 에셋.
    /// 아트를 교체할 때는 여기와 SkillData/EnemyData의 스프라이트만 바꾸면 된다.
    /// </summary>
    [CreateAssetMenu(menuName = "ElementMage/Game Database", fileName = "GameDatabase")]
    public class GameDatabase : ScriptableObject
    {
        public GameConfig config;
        public List<SkillData> skills = new List<SkillData>();
        public List<PassiveData> passives = new List<PassiveData>();
        public List<SpawnEntry> spawnTable = new List<SpawnEntry>();
        [Tooltip("정예 시간표 (이른 시간부터). 죽으면 보물상자를 떨어뜨린다")]
        public List<EliteEntry> elites = new List<EliteEntry>();
        public EnemyData boss;

        [Header("로비 (스테이지·장비 — 내용과 수치는 임시 테스트 값)")]
        public List<StageData> stages = new List<StageData>();
        /// <summary>"2-3 여명 폐허"처럼 챕터와 순서를 붙인 이름</summary>
        public string StageTitle(int index) => (index / StageData.PerChapter + 1) + "-" + (index % StageData.PerChapter + 1) + "  " + stages[index].displayName;
        public List<EquipmentData> equipment = new List<EquipmentData>();
        public Sprite tabEquipIcon;
        public Sprite tabBattleIcon;
        public Sprite tabCodexIcon;
        public Sprite lockIcon;
        [Tooltip("레벨업 후보가 0개일 때의 체력 회복 카드 아이콘")]
        public Sprite healIcon;
        [Tooltip("에디터의 자동 구성이 데이터를 갱신해야 하는지 판단하는 번호")]
        public int dataVersion;

        [Header("화면 그림과 글꼴")]
        [Tooltip("게임 전체 글꼴. 비어 있으면 OS 글꼴로 대신한다")]
        public Font font;
        [Tooltip("큰 제목과 버튼에 쓰는 굵은 글꼴. 비어 있으면 위 글꼴을 쓴다")]
        public Font titleFont;
        [Tooltip("글꼴 저작권 문구와 라이선스 전문 (설정 창에서 보여 준다)")]
        public TextAsset fontLicense;
        public UiArt ui = new UiArt();

        [Header("공용 스프라이트")]
        public Material spriteMaterial;
        public Sprite player;
        [Tooltip("원소별 주인공 모습")] public List<HeroLook> heroLooks = new List<HeroLook>();
        [Tooltip("플레이어 Animator Controller (Idle·Walk·Cast·Hit·Die)")] public RuntimeAnimatorController playerAnimator;
        [Tooltip("캐릭터 발밑 그림자. 몸이 뛰어도 바닥에 붙어 있다")] public Sprite shadow;
        public Sprite xpOrb;
        [Tooltip("중급 경험치 오브")] public Sprite xpOrbMid;
        [Tooltip("대급 경험치 오브")] public Sprite xpOrbLarge;
        [Tooltip("자석 (화면의 오브를 전부 끌어옴)")] public Sprite magnet;
        [Tooltip("화면 밖 바닥 오브 방향 화살표")] public Sprite pickupArrow;
        [Tooltip("정예가 떨어뜨리는 보물상자")] public Sprite chest;
        [Tooltip("열린 보물상자")] public Sprite chestOpen;
        [Header("상점")]
        [Tooltip("금화")] public Sprite coin;
        [Tooltip("보석")] public Sprite gem;
        [Tooltip("로비의 의뢰 버튼")] public Sprite questIcon;
        [Tooltip("강화 탭의 그림 (UpgradeKind 순서)")] public Sprite[] upgradeIcons;
        [Tooltip("한 판 안에서 얻는 유물의 그림 (RelicKind 순서)")] public Sprite[] relicIcons;
        [Tooltip("초롱꽃 유물의 반딧불이 (날갯짓 두 장)")] public Sprite[] firefly;
        [Tooltip("장비 상자")] public Sprite equipmentBox;
        public Sprite equipmentBoxOpen;
        [Tooltip("원소 상자")] public Sprite elementBox;
        public Sprite elementBoxOpen;
        [Tooltip("고급 장비 상자")] public Sprite equipmentBoxPremium;
        public Sprite equipmentBoxPremiumOpen;
        [Tooltip("고급 원소 상자")] public Sprite elementBoxPremium;
        public Sprite elementBoxPremiumOpen;
        [Tooltip("왕실 장비 상자")] public Sprite equipmentBoxRoyal;
        public Sprite equipmentBoxRoyalOpen;
        [Tooltip("왕실 원소 상자")] public Sprite elementBoxRoyal;
        public Sprite elementBoxRoyalOpen;
        [Tooltip("뚜껑이 살짝 들려 빛이 새는 상자 (일반·고급·왕실 순서로 장비, 원소)")] public Sprite[] boxAjar;
        [Tooltip("보석 상품의 그림 (적은 것부터)")] public Sprite[] gemPacks;
        [Tooltip("금화 상품의 그림 (적은 것부터)")] public Sprite[] goldPacks;
        public Sprite BoxAjar(bool element, BoxTier tier) => boxAjar[(int)tier * 2 + (element ? 1 : 0)];
        public Sprite Box(bool element, BoxTier tier, bool open)
        {
            if (tier == BoxTier.Royal) return element ? open ? elementBoxRoyalOpen : elementBoxRoyal : open ? equipmentBoxRoyalOpen : equipmentBoxRoyal;
            if (tier == BoxTier.Premium) return element ? open ? elementBoxPremiumOpen : elementBoxPremium : open ? equipmentBoxPremiumOpen : equipmentBoxPremium;
            return element ? open ? elementBoxOpen : elementBox : open ? equipmentBoxOpen : equipmentBox;
        }
        [Header("전투 그림")]
        [Tooltip("정예와 보물상자 발밑의 금빛 고리")] public Sprite eliteRing;
        public Sprite groundTile;
        [Tooltip("흰색 원 (틴트용)")] public Sprite circle;
        [Tooltip("가장자리가 부드러운 원 (틴트용)")] public Sprite softCircle;
        [Tooltip("고리 (틴트용)")] public Sprite ring;
        [Tooltip("흰색 사각형 (틴트용)")] public Sprite square;
        [Tooltip("전투 이펙트 그림 묶음")] public FxArt fx = new FxArt();
        [Tooltip("UI용 둥근 사각형 (9-slice)")] public Sprite roundedRect;
        [Tooltip("UI용 둥근 테두리 (9-slice)")] public Sprite roundedOutline;
        public Sprite fireEmblem;
        public Sprite waterEmblem;
        public Sprite grassEmblem;
        [Tooltip("가방·상자에서 보이는 원소 그림 (원판 없이 투명하다)")] public Sprite fireItem;
        public Sprite waterItem;
        public Sprite grassItem;
        [Tooltip("속박된 적 발밑에 감기는 덩굴")] public Sprite rootBind;
        [Tooltip("씨앗이 터질 때 돋는 새싹")] public Sprite sprout;
        [Tooltip("개화 반응 꽃")] public Sprite bloom;
        [Tooltip("보스가 쏘아 올리는 용암 덩이")] public Sprite lavaRock;
        [Tooltip("용암 덩이가 떨어진 자리에 잠시 남는 웅덩이")] public Sprite lavaPool;
        [Tooltip("보스가 땅에서 솟게 하는 뿌리 (보스마다 정한 그림이 없을 때)")] public Sprite rootSpike;
        public BossArt bossArt = new BossArt();

        [Header("색상")]
        public Color fireColor = new Color(0.94f, 0.48f, 0.2f);
        public Color blueFlameColor = new Color(0.25f, 0.52f, 0.9f);
        public Color waterColor = new Color(0.2f, 0.62f, 0.76f);
        public Color grassColor = new Color(0.44f, 0.74f, 0.34f);
        public Color steamColor = new Color(0.97f, 0.98f, 0.95f);
        [Tooltip("불붙은 적의 색. 알파 = 원래 색을 덮는 세기")] public Color burnColor = new Color(1f, 0.5f, 0.14f, 0.95f);
        [Tooltip("젖은 적의 색. 알파 = 원래 색을 덮는 세기")] public Color wetColor = new Color(0.3f, 0.72f, 0.95f, 0.8f);
        [Tooltip("씨앗이 심어진 적의 색. 알파 = 원래 색을 덮는 세기")] public Color seedColor = new Color(0.55f, 0.78f, 0.3f, 0.6f);
        public Color bloomColor = new Color(0.94f, 0.6f, 0.63f);

        [Header("소리")]
        [Tooltip("효과음 목록. 크기·간격은 여기서 귀로 맞춘다")] public List<SoundEntry> sounds = new List<SoundEntry>();
        public AudioClip lobbyMusic;
        public AudioClip battleMusic;
        public AudioClip bossMusic;
        [Range(0f, 1f)] public float musicVolume = 0.4f;

        /// <summary>그 원소의 주인공 모습 (없으면 첫 번째, 그것도 없으면 null)</summary>
        public HeroLook LookOf(Element element)
        {
            for (int i = 0; i < heroLooks.Count; i++)
                if (heroLooks[i] != null && heroLooks[i].element == element) return heroLooks[i];
            return heroLooks.Count > 0 ? heroLooks[0] : null;
        }

        /// <summary>그 원소의 큰 주인공 그림</summary>
        public Sprite PortraitOf(Element element)
        {
            HeroLook look = LookOf(element);
            return look != null && look.portrait != null ? look.portrait : ui.hero;
        }
    }
}
