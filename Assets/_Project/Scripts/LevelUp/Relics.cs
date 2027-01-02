using System;
using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>한 판 안에서만 가지는 유물. 순서는 GameDatabase.relicIcons의 그림 순서와 같다</summary>
    public enum RelicKind { Ember, Echo, Cairn, Feather, Tide, Dew, Clover, Heart, Lamp, Glass, Star, Fang, Doll, Shell, Horn, Prism }

    /// <summary>유물의 수치 (GameConfig에서 조정)</summary>
    [Serializable]
    public class RelicSettings
    {
        [Tooltip("정예의 보물상자에서 유물을 하나 고른다. 끄면 예전처럼 가진 스킬이 바로 강해진다")]
        public bool fromChest = true;
        [Tooltip("상자 하나에서 보여 주는 유물 수")]
        [Range(1, 3)] public int choices = 3;

        [Header("불씨 항아리: 쓰러진 몬스터가 터진다")]
        [Range(0f, 1f)] public float emberChance = 0.1f;
        public float emberRadius = 1.7f;
        public float emberDamage = 12f;
        [Tooltip("터진 몬스터의 최대 체력 중 피해에 더하는 비율. 뒤로 갈수록 몬스터와 함께 강해진다")]
        public float emberHpRatio = 0.5f;

        [Header("메아리 방울: 원소 반응이 한 번 더 일어난다")]
        [Tooltip("두 번째 반응의 피해 배율")] public float echoDamage = 0.5f;
        public float echoDelay = 0.35f;

        [Header("이끼 돌탑: 서 있으면 단단하고 강해진다")]
        [Tooltip("멈춰 선 뒤 힘이 생기기까지의 시간(초)")] public float cairnDelay = 1f;
        [Range(0f, 0.9f)] public float cairnGuard = 0.5f;
        public float cairnPower = 0.2f;

        [Header("안개 깃털: 맞으면 빨라지고 몬스터에 닿아도 다치지 않는다")]
        public float featherTime = 3f;
        public float featherSpeed = 0.5f;
        public float featherCooldown = 10f;

        [Header("밀물의 달: 구슬을 모두 끌어온다")]
        public float tideInterval = 45f;

        [Header("이슬 병: 구슬이 한 단계 커진다")]
        [Range(0f, 1f)] public float dewChance = 0.1f;

        [Header("네잎클로버: 레벨업 카드가 늘어난다")]
        public int cloverCards = 1;

        [Header("유리 심장: 체력을 내주고 강해진다")]
        [Range(0f, 0.9f)] public float heartHealth = 0.3f;
        public float heartPower = 0.3f;

        // 아래의 '몬스터 체력 기준' 피해는 그 시각에 태어나는 몬스터의 체력 배율을 곱한다. 그래서 끝까지 쓸모가 비슷하다
        [Header("초롱꽃: 반딧불이 주위를 돈다")]
        [Range(1, 6)] public int lampCount = 3;
        public float lampRadius = 2f;
        [Tooltip("1초에 도는 각도")] public float lampTurn = 150f;
        [Tooltip("몬스터 체력 기준 피해")] public float lampDamage = 9f;
        [Tooltip("같은 몬스터가 다시 맞기까지의 시간")] public float lampInterval = 0.6f;

        [Header("멈춘 모래시계: 몬스터가 멈춘다 (보스 제외)")]
        public float glassInterval = 35f;
        public float glassTime = 2.5f;

        [Header("별똥별 조각: 여럿 쓰러뜨리면 별이 떨어진다")]
        public int starKills = 40;
        public float starRadius = 2.4f;
        [Tooltip("몬스터 체력 기준 피해")] public float starDamage = 45f;

        [Header("늑대 송곳니: 약해진 몬스터를 바로 쓰러뜨린다 (정예·보스 제외)")]
        [Range(0f, 0.9f)] public float fangLimit = 0.2f;

        [Header("달팽이 껍데기: 지나간 자리에서 몬스터가 느려진다")]
        public float shellTime = 4f;
        public float shellRadius = 0.95f;
        [Range(0f, 0.9f)] public float shellSlow = 0.4f;

        [Header("뿔나팔: 레벨이 오르면 주변 몬스터를 밀쳐 낸다")]
        public float hornRadius = 4.5f;
        [Tooltip("몬스터 체력 기준 피해")] public float hornDamage = 12f;
        public float hornPush = 12f;

        [Header("세빛 수정: 원소 반응이 강해진다")]
        public float prismPower = 0.6f;

        [Tooltip("초롱꽃·별똥별·뿔나팔이 보스에게 주는 피해의 배율")]
        public float bossShare = 0.35f;
    }

    /// <summary>이번 판에 모은 유물과 그 효과. 판이 끝나면 씬과 함께 사라진다</summary>
    public class RunRelics : MonoBehaviour
    {
        struct Blast { public float at, damage; public Vector2 pos; }
        struct Echo { public float at; public int kind; public Vector2 pos; }
        struct Trail { public float until; public Vector2 pos; }

        const int MaxPending = 16;      // 한꺼번에 밀려도 화면과 성능이 버티는 수
        static readonly Color Moss = new Color(0.34f, 0.6f, 0.28f), Mist = new Color(0.8f, 0.95f, 1f), Moonlight = new Color(1f, 0.9f, 0.55f);

        static readonly Color Firefly = new Color(1f, 0.9f, 0.45f), Frozen = new Color(0.7f, 0.88f, 1f), Slime = new Color(0.07f, 0.5f, 0.4f), Jelly = new Color(0.5f, 0.92f, 0.7f), Ember = new Color(1f, 0.62f, 0.14f), Shine = new Color(0.97f, 1f, 0.97f);

        readonly List<RelicKind> owned = new List<RelicKind>(16);
        readonly bool[] has = new bool[Enum.GetValues(typeof(RelicKind)).Length];
        readonly List<Blast> blasts = new List<Blast>(MaxPending);
        readonly List<Echo> echoes = new List<Echo>(MaxPending);
        readonly List<Trail> trails = new List<Trail>(24);
        readonly List<Enemy> near = new List<Enemy>(64);
        readonly Dictionary<int, float> lit = new Dictionary<int, float>(64);      // 반딧불에 맞은 몬스터가 다시 맞을 수 있는 시각
        SpriteRenderer[] lights, halos;
        TrailRenderer slime, jelly, shine;
        float walked;
        Vector2 slimeAt;
        float lampAngle, lampTimer, glassTimer, haltUntil = -1f, trailTimer, slowTimer, starAt = -1f;
        Vector2 starPos;
        int starCount, seenLevel = 1;

        GameManager gm;
        RelicSettings cfg;
        SpriteRenderer ring, glow;
        float still, ringShown, featherUntil = -1f, nextFeather, nextTrail, tideTimer;

        public IReadOnlyList<RelicKind> Owned => owned;
        public bool Has(RelicKind kind) => has[(int)kind];

        /// <summary>테스트 보고용: 유물이 실제로 일한 횟수</summary>
        public readonly int[] Worked = new int[Enum.GetValues(typeof(RelicKind)).Length];

        public void Init(GameManager manager)
        {
            gm = manager;
            cfg = manager.ConfigAsset.relics;
            GameDatabase db = manager.Database;
            ring = Gfx.NewSprite("RelicRing", transform, db.ring, Gfx.OrderShadow + 1, Color.clear);
            glow = Gfx.NewSprite("RelicMoss", transform, db.softCircle, Gfx.OrderShadow - 2, Color.clear);
        }

        // ------------------------------------------------------------------ 고르기

        /// <summary>아직 없는 유물 중에서 서로 다른 것을 무작위로 뽑는다. 다 모았으면 빈 목록</summary>
        public List<RelicKind> Draw()
        {
            var pool = new List<RelicKind>(has.Length);
            for (int i = 0; i < has.Length; i++)
                if (!has[i] && Useful((RelicKind)i)) pool.Add((RelicKind)i);
            while (pool.Count > cfg.choices) pool.RemoveAt(UnityEngine.Random.Range(0, pool.Count));
            for (int i = pool.Count - 1; i > 0; i--)
            {
                int j = UnityEngine.Random.Range(0, i + 1);
                RelicKind tmp = pool[i]; pool[i] = pool[j]; pool[j] = tmp;
            }
            return pool;
        }

        /// <summary>원소 반응을 키우는 유물은 이번 판에 반응이 한 번이라도 일어났을 때만 나온다 (맵과 같은 원소만 쓰면 반응이 없다)</summary>
        static bool Useful(RelicKind kind) => (kind != RelicKind.Echo && kind != RelicKind.Prism) || DamageSystem.ReactionCount > 0;

        public void Gain(RelicKind kind)
        {
            if (Has(kind)) return;
            has[(int)kind] = true;
            owned.Add(kind);
            if (kind == RelicKind.Heart) gm.Player.Health.CutMaxHp(cfg.heartHealth);
            if (kind == RelicKind.Doll) gm.Player.Health.AddRevive();
            if (kind == RelicKind.Lamp) Light();
            if (kind == RelicKind.Horn) seenLevel = gm.Player.Experience.Level;
            if (kind == RelicKind.Glass) glassTimer = 0f;
            if (kind == RelicKind.Tide) tideTimer = 0f;       // 얻자마자 한 번 끌어와 무슨 유물인지 보여 준다
            Vector2 pos = gm.Player.Position;
            Fx.Glow(pos, 4f, Gfx.WithAlpha(Moonlight, 0.6f), 0.45f);
            Fx.Shockwave(pos, 2f, Gfx.WithAlpha(Moonlight, 0.8f), 0.4f);
            Vfx.Stars(pos, Moonlight, 5, 1f, 0.5f);
        }

        // ------------------------------------------------------------------ 다른 곳에서 읽는 값

        /// <summary>돌탑의 힘이 붙어 있는지 (멈춰 선 지 충분히 지났다)</summary>
        public bool Firm => Has(RelicKind.Cairn) && still >= cfg.cairnDelay;
        /// <summary>깃털이 일하는 동안에는 몬스터에 닿아도 다치지 않는다</summary>
        public bool Drifting => Time.time < featherUntil;

        public float DamageMul => 1f + (Has(RelicKind.Heart) ? cfg.heartPower : 0f) + (Firm ? cfg.cairnPower : 0f);
        public float GuardMul => Firm ? 1f - cfg.cairnGuard : 1f;
        public float SpeedMul => Drifting ? 1f + cfg.featherSpeed : 1f;
        public int ExtraCards => Has(RelicKind.Clover) ? Mathf.Max(0, cfg.cloverCards) : 0;

        /// <summary>몬스터가 멈춰 있는 동안 (보스는 멈추지 않는다)</summary>
        public bool Halting => Time.time < haltUntil;
        /// <summary>원소 반응 피해의 배율</summary>
        public float ReactionMul => Has(RelicKind.Prism) ? 1f + cfg.prismPower : 1f;
        /// <summary>그 시각에 태어나는 몬스터의 체력 배율</summary>
        float Tough => gm.ConfigAsset.EnemyHpAt(gm.Elapsed) * gm.StageHpMul;

        /// <summary>송곳니: 방금 맞고 살아남은 몬스터가 바로 쓰러지는지</summary>
        public bool Finishes(Enemy enemy)
        {
            if (!Has(RelicKind.Fang) || enemy.IsBoss || enemy.IsElite || enemy.Hp > enemy.MaxHp * cfg.fangLimit) return false;
            Worked[(int)RelicKind.Fang]++;
            Vfx.Star(enemy.Position, 0.8f, 0.25f, Color.white);
            return true;
        }

        /// <summary>새로 떨어지는 구슬이 한 단계 커지는지</summary>
        public bool RollDew()
        {
            if (!Has(RelicKind.Dew) || UnityEngine.Random.value >= cfg.dewChance) return false;
            Worked[(int)RelicKind.Dew]++;
            return true;
        }

        // ------------------------------------------------------------------ 일어난 일

        /// <summary>몬스터가 쓰러졌을 때. 처치는 피해 계산 도중에 일어나므로 폭발은 잠깐 뒤로 미룬다</summary>
        public void OnKill(Enemy enemy)
        {
            if (Has(RelicKind.Star) && !enemy.IsBoss && ++starCount >= cfg.starKills && starAt < 0f) CallStar();
            if (!Has(RelicKind.Ember) || enemy.IsBoss || blasts.Count >= MaxPending || UnityEngine.Random.value >= cfg.emberChance) return;
            blasts.Add(new Blast { at = Time.time + 0.14f, pos = enemy.Position, damage = cfg.emberDamage + enemy.MaxHp * cfg.emberHpRatio });
        }

        /// <param name="kind">0 증발, 1 산불, 2 개화</param>
        public void OnReaction(int kind, Vector2 pos)
        {
            if (!Has(RelicKind.Echo) || echoes.Count >= MaxPending) return;
            echoes.Add(new Echo { at = Time.time + cfg.echoDelay, kind = kind, pos = pos });
        }

        /// <summary>플레이어가 실제로 다쳤을 때</summary>
        public void OnHurt()
        {
            if (!Has(RelicKind.Feather) || Time.time < nextFeather) return;
            featherUntil = Time.time + cfg.featherTime;
            nextFeather = Time.time + cfg.featherCooldown;
            Worked[(int)RelicKind.Feather]++;
            Fx.Shockwave(gm.Player.Position, 1.8f, Gfx.WithAlpha(Mist, 0.8f), 0.35f);
        }

        // ------------------------------------------------------------------ 갱신

        void Update()
        {
            if (gm == null || gm.State != GameState.Playing) return;
            float dt = Time.deltaTime, now = Time.time;
            Vector2 pos = gm.Player.Position;

            for (int i = blasts.Count - 1; i >= 0; i--)
            {
                if (now < blasts[i].at) continue;
                Blast b = blasts[i];
                blasts.RemoveAt(i);
                Worked[(int)RelicKind.Ember]++;
                Fx.Explosion(b.pos, cfg.emberRadius, gm.Database.fireColor);
                Sound.Play(Sfx.Fire);
                AreaDamage.Circle(b.pos, cfg.emberRadius, b.damage, Element.Fire);
            }
            for (int i = echoes.Count - 1; i >= 0; i--)
            {
                if (now < echoes[i].at) continue;
                Echo e = echoes[i];
                echoes.RemoveAt(i);
                Worked[(int)RelicKind.Echo]++;
                DamageSystem.Repeat(e.kind, e.pos, gm.ConfigAsset, cfg.echoDamage);
            }

            if (Has(RelicKind.Cairn)) TickCairn(dt, pos);
            if (Has(RelicKind.Lamp)) TickLamp(dt, pos);
            if (Has(RelicKind.Glass)) TickGlass(dt, pos);
            if (starAt > 0f) TickStar();
            if (Has(RelicKind.Shell)) TickShell(dt, pos);
            if (Has(RelicKind.Horn) && gm.Player.Experience.Level > seenLevel) Blow(pos);
            if (Has(RelicKind.Tide))
            {
                tideTimer -= dt;
                if (tideTimer <= 0f)
                {
                    tideTimer = cfg.tideInterval;
                    if (XpOrb.AttractAll() > 0)
                    {
                        Worked[(int)RelicKind.Tide]++;
                        Sound.Play(Sfx.Magnet);
                        Fx.Shockwave(pos, 3f, Gfx.WithAlpha(Moonlight, 0.8f), 0.5f);
                        Fx.Glow(pos, 4f, Gfx.WithAlpha(Moonlight, 0.5f), 0.35f);
                    }
                }
            }
            if (Drifting && now >= nextTrail)
            {
                // 지나간 자리에 안개가 남는다
                nextTrail = now + 0.045f;
                Vfx.Glow(pos + UnityEngine.Random.insideUnitCircle * 0.3f, -gm.Player.MoveDir * 0.8f, UnityEngine.Random.Range(0.3f, 0.55f), 0.45f, Gfx.WithAlpha(Mist, 0.55f));
            }
        }

        /// <summary>멈춰 서 있으면 발밑에 이끼빛 고리가 자라고, 다 자라면 힘이 붙는다. 움직이면 곧바로 풀린다</summary>
        void TickCairn(float dt, Vector2 pos)
        {
            bool was = Firm;
            still = gm.Player.MoveDir == Vector2.zero ? still + dt : 0f;
            if (Firm && !was)
            {
                Worked[(int)RelicKind.Cairn]++;
                Fx.Shockwave(pos, 1.7f, Gfx.WithAlpha(Moss, 0.8f), 0.35f);
                Vfx.Leaves(pos + Vector2.down * 0.3f, new Color(0.5f, 0.74f, 0.36f), 8, 1.5f, 3.5f, 0.26f, 0.6f);
            }
            float grow = Mathf.Clamp01(still / Mathf.Max(0.05f, cfg.cairnDelay));
            ringShown = Mathf.MoveTowards(ringShown, grow > 0.15f ? grow : 0f, dt * 6f);
            Vector2 foot = pos + Vector2.down * 0.35f;
            float breath = Firm ? 1f + 0.04f * Mathf.Sin(Time.time * 4f) : 1f;
            ring.transform.position = foot;
            Gfx.SetDiameter(ring.transform, ring.sprite, 2.1f * ringShown * breath);
            ring.color = Gfx.WithAlpha(Moss, ringShown * (Firm ? 1f : 0.6f));
            glow.transform.position = foot;
            Gfx.SetDiameter(glow.transform, glow.sprite, 2.8f * breath);
            glow.color = Gfx.WithAlpha(Moss, (Firm ? 0.5f : 0.15f) * ringShown);
        }

        void Strike(Enemy e, float damage, bool feedback)
        {
            DamageSystem.Deal(e, damage * Tough * (e.IsBoss ? cfg.bossShare : 1f), Element.None, false);
            if (feedback) Vfx.Star(e.Position, 0.5f, 0.22f, Firefly);
        }

        /// <summary>반딧불을 띄운다</summary>
        void Light()
        {
            if (lights != null) return;
            GameDatabase db = gm.Database;
            lights = new SpriteRenderer[cfg.lampCount];
            halos = new SpriteRenderer[cfg.lampCount];
            for (int i = 0; i < lights.Length; i++)
            {
                halos[i] = Gfx.NewGlow("FireflyGlow", transform, db.softCircle, Gfx.OrderPlayer + 2, Gfx.WithAlpha(Ember, 0.9f));
                lights[i] = Gfx.NewSprite("Firefly", transform, db.firefly[0], Gfx.OrderPlayer + 3, Color.white);
                lights[i].transform.localScale = Vector3.one * Gfx.ScaleForWidth(db.firefly[0], 0.92f);
            }
        }

        void TickLamp(float dt, Vector2 pos)
        {
            lampAngle = Mathf.Repeat(lampAngle + cfg.lampTurn * dt, 360f);
            lampTimer -= dt;
            bool check = lampTimer <= 0f;
            if (check) lampTimer = 0.07f;
            float now = Time.time;
            for (int i = 0; i < lights.Length; i++)
            {
                // 곧은 원이 아니라 살짝 너울거리며 난다
                float a = lampAngle + i * 360f / lights.Length, r = cfg.lampRadius + 0.22f * Mathf.Sin(now * 2.6f + i * 2.1f);
                Vector2 at = pos + Gfx.Dir(a) * r + Vector2.up * (0.12f * Mathf.Sin(now * 5f + i * 1.7f));
                bool left = Gfx.Dir(a + 90f).x < 0f;      // 나아가는 쪽을 본다. 불빛은 꽁무니에 있다
                lights[i].transform.position = at;
                lights[i].flipX = left;
                lights[i].sprite = gm.Database.firefly[(int)(now * 16f + i) % gm.Database.firefly.Length];
                at += new Vector2(left ? 0.2f : -0.2f, 0f);
                halos[i].transform.position = at;
                Gfx.SetDiameter(halos[i].transform, halos[i].sprite, 0.95f + 0.2f * Mathf.Sin(now * 7f + i));
                if (!check) continue;
                Vfx.Glow(at, Vector2.zero, 0.3f, 0.42f, Gfx.WithAlpha(Ember, 0.8f));
                EnemyQuery.Circle(at, 0.45f, near);
                for (int k = 0; k < near.Count; k++)
                {
                    if (lit.TryGetValue(near[k].Uid, out float again) && now < again) continue;
                    lit[near[k].Uid] = now + cfg.lampInterval;
                    Worked[(int)RelicKind.Lamp]++;
                    Strike(near[k], cfg.lampDamage, true);
                }
            }
            if (lit.Count > 400) lit.Clear();      // 쓰러진 몬스터의 번호가 쌓이지 않게
        }

        void TickGlass(float dt, Vector2 pos)
        {
            glassTimer -= dt;
            if (glassTimer > 0f) return;
            glassTimer = cfg.glassInterval;
            haltUntil = Time.time + cfg.glassTime;
            Worked[(int)RelicKind.Glass]++;
            Sound.Play(Sfx.Reaction);
            Fx.Glow(pos, 14f, Gfx.WithAlpha(Frozen, 0.45f), 0.5f);
            Fx.Shockwave(pos, 7f, Gfx.WithAlpha(Frozen, 0.9f), 0.55f);
            Fx.Shockwave(pos, 4f, Gfx.WithAlpha(Frozen, 0.7f), 0.45f);
            Vfx.Stars(pos, Frozen, 10, 3.5f, 0.6f);
        }

        /// <summary>화면 안에서 가장 튼튼한 몬스터 위로 별을 부른다</summary>
        void CallStar()
        {
            Enemy target = Targeting.HighestHp(gm.Player.Position, 7f);
            if (target == null) return;        // 다음에 쓰러뜨릴 때 다시 고른다
            starCount = 0;
            starPos = target.Position;
            starAt = Time.time + 0.5f;
        }

        void TickStar()
        {
            float left = starAt - Time.time;
            if (left > 0f)
            {
                Vector2 from = new Vector2(3.2f, 9f);
                Vector2 at = starPos + from * (left / 0.5f);
                Vfx.Glow(at, Vector2.zero, 0.9f, 0.3f, Gfx.WithAlpha(Moonlight, 0.9f));
                Vfx.Star(at, 1.1f, 0.16f, Color.white);
                Vfx.Streak(at, -from * 1.4f, 0.16f, 0.24f, Moonlight);
                return;
            }
            starAt = -1f;
            Worked[(int)RelicKind.Star]++;
            Fx.Burst(starPos, cfg.starRadius, Moonlight, Element.Water);
            Fx.Shockwave(starPos, cfg.starRadius * 1.2f, Gfx.WithAlpha(Moonlight, 0.9f), 0.4f);
            Fx.Glow(starPos, cfg.starRadius * 3f, Gfx.WithAlpha(Moonlight, 0.7f), 0.35f);
            Vfx.Stars(starPos, Moonlight, 9, cfg.starRadius * 0.8f, 0.7f);
            Juice.Shake(0.3f);
            Sound.Play(Sfx.BossSlam);
            EnemyQuery.Circle(starPos, cfg.starRadius, near);
            for (int i = 0; i < near.Count; i++) Strike(near[i], cfg.starDamage, false);
        }

        /// <summary>끊기지 않는 띠로 그린다: 젖은 가장자리, 점액, 구불거리는 가는 윤기</summary>
        void Smear(Vector2 at)
        {
            if (slime == null)
            {
                slime = Ribbon("SlimeEdge", cfg.shellRadius * 1.5f, Slime, 0.24f, -5);
                jelly = Ribbon("SlimeBody", cfg.shellRadius * 1.22f, Jelly, 0.3f, -4);
                shine = Ribbon("SlimeShine", 0.08f, Shine, 0.6f, -3);
                slimeAt = at;
            }
            bool jumped = (at - slimeAt).sqrMagnitude > 4f;
            walked += (at - slimeAt).magnitude;
            slimeAt = at;
            slime.transform.position = at;
            jelly.transform.position = at + new Vector2(0f, 0.03f);
            shine.transform.position = at + new Vector2(0.14f * Mathf.Sin(walked * 1.9f), 0.2f + 0.1f * Mathf.Sin(walked * 2.7f));
            if (jumped) { slime.Clear(); jelly.Clear(); shine.Clear(); }
        }

        TrailRenderer Ribbon(string layer, float width, Color color, float alpha, int order)
        {
            var go = new GameObject(layer);
            go.transform.SetParent(transform, false);
            go.transform.position = gm.Player.Position;
            var trail = go.AddComponent<TrailRenderer>();
            trail.sharedMaterial = gm.Database.spriteMaterial;
            trail.time = cfg.shellTime;
            trail.minVertexDistance = 0.2f;
            trail.numCapVertices = 6;
            trail.numCornerVertices = 3;
            trail.widthCurve = new AnimationCurve(new Keyframe(0f, width), new Keyframe(0.75f, width), new Keyframe(1f, width * 0.35f));
            var gradient = new Gradient();
            gradient.SetKeys(new[] { new GradientColorKey(color, 0f), new GradientColorKey(color, 1f) }, new[] { new GradientAlphaKey(alpha, 0f), new GradientAlphaKey(alpha, 0.7f), new GradientAlphaKey(0f, 1f) });
            trail.colorGradient = gradient;
            trail.sortingOrder = Gfx.OrderZone + order;
            return trail;
        }

        /// <summary>움직이면 미끈거리는 자국이 남고, 밟은 몬스터가 느려진다</summary>
        void TickShell(float dt, Vector2 pos)
        {
            float now = Time.time;
            Smear(pos + Vector2.down * 0.35f);
            trailTimer -= dt;
            if (trailTimer <= 0f && gm.Player.MoveDir != Vector2.zero)
            {
                trailTimer = 0.24f;
                Vector2 at = pos + Vector2.down * 0.3f;
                trails.Add(new Trail { pos = at, until = now + cfg.shellTime });
                if (UnityEngine.Random.value < 0.4f) Vfx.Star(at + UnityEngine.Random.insideUnitCircle * 0.5f, 0.4f, 0.5f, Color.white);
            }
            slowTimer -= dt;
            if (slowTimer > 0f) return;
            slowTimer = 0.12f;
            for (int i = trails.Count - 1; i >= 0; i--) if (now >= trails[i].until) trails.RemoveAt(i);
            if (trails.Count == 0) return;
            List<Enemy> all = Enemy.Active;
            for (int i = 0; i < all.Count; i++)
                for (int k = 0; k < trails.Count; k++)
                {
                    float reach = cfg.shellRadius + all[i].Radius * 0.5f;
                    if ((all[i].Position - trails[k].pos).sqrMagnitude > reach * reach) continue;
                    all[i].SetSlow(cfg.shellSlow, 0.3f);
                    Worked[(int)RelicKind.Shell]++;
                    break;
                }
        }

        /// <summary>레벨이 올랐다: 카드를 고르고 돌아온 순간 나팔이 울린다</summary>
        void Blow(Vector2 pos)
        {
            seenLevel = gm.Player.Experience.Level;
            Worked[(int)RelicKind.Horn]++;
            Sound.Play(Sfx.Ultimate);
            Fx.Shockwave(pos, cfg.hornRadius, Gfx.WithAlpha(Moonlight, 0.9f), 0.45f);
            Fx.Shockwave(pos, cfg.hornRadius * 0.65f, Gfx.WithAlpha(Moonlight, 0.6f), 0.35f);
            Vfx.SmokePuff(pos, Gfx.WithAlpha(Mist, 0.4f), 6, 1.2f, 1.6f, 0.5f);
            Juice.Shake(0.25f);
            EnemyQuery.Circle(pos, cfg.hornRadius, near);
            for (int i = 0; i < near.Count; i++)
            {
                Vector2 away = near[i].Position - pos;
                near[i].ApplyImpulse((away.sqrMagnitude > 0.01f ? away.normalized : Vector2.up) * cfg.hornPush * (near[i].IsElite ? 0.4f : 1f), 0.3f);
                Strike(near[i], cfg.hornDamage, false);
            }
        }

        // ------------------------------------------------------------------ 이름과 설명

        public static string Name(RelicKind kind)
        {
            switch (kind)
            {
                case RelicKind.Ember: return "불씨 항아리";
                case RelicKind.Echo: return "메아리 방울";
                case RelicKind.Cairn: return "이끼 돌탑";
                case RelicKind.Feather: return "안개 깃털";
                case RelicKind.Tide: return "밀물의 달";
                case RelicKind.Dew: return "이슬 병";
                case RelicKind.Clover: return "네잎클로버";
                case RelicKind.Heart: return "유리 심장";
                case RelicKind.Lamp: return "초롱꽃";
                case RelicKind.Glass: return "멈춘 모래시계";
                case RelicKind.Star: return "별똥별 조각";
                case RelicKind.Fang: return "늑대 송곳니";
                case RelicKind.Doll: return "나무 인형";
                case RelicKind.Shell: return "달팽이 껍데기";
                case RelicKind.Horn: return "뿔나팔";
                default: return "세빛 수정";
            }
        }

        static string Pct(float v) => Mathf.RoundToInt(v * 100f) + "%";

        /// <summary>효과 설명. 숫자는 설정값에서 읽어 늘 실제와 같다</summary>
        public static string Describe(RelicKind kind, RelicSettings s)
        {
            switch (kind)
            {
                case RelicKind.Ember: return "쓰러진 몬스터가 " + Pct(s.emberChance) + " 확률로 터져 주변을 태운다";
                case RelicKind.Echo: return "원소 반응이 " + Pct(s.echoDamage) + " 피해로 한 번 더 일어난다";
                case RelicKind.Cairn: return s.cairnDelay.ToString("0.#") + "초 동안 서 있으면 받는 피해 -" + Pct(s.cairnGuard) + ", 스킬 피해 +" + Pct(s.cairnPower) + ". 움직이면 풀린다";
                case RelicKind.Feather: return "맞으면 " + s.featherTime.ToString("0.#") + "초 동안 빨라지고 몬스터에 닿아도 다치지 않는다 (" + s.featherCooldown.ToString("0.#") + "초마다)";
                case RelicKind.Tide: return s.tideInterval.ToString("0.#") + "초마다 바닥의 구슬이 모두 끌려온다";
                case RelicKind.Dew: return "구슬이 " + Pct(s.dewChance) + " 확률로 한 단계 더 커져서 떨어진다";
                case RelicKind.Clover: return "레벨업 카드가 " + (3 + s.cloverCards) + "장씩 나온다";
                case RelicKind.Heart: return "최대 체력이 " + Pct(s.heartHealth) + " 줄고 스킬 피해가 " + Pct(s.heartPower) + " 오른다";
                case RelicKind.Lamp: return "반딧불 " + s.lampCount + "마리가 주위를 돌며 몬스터를 다치게 한다";
                case RelicKind.Glass: return s.glassInterval.ToString("0.#") + "초마다 보스를 뺀 모든 몬스터가 " + s.glassTime.ToString("0.#") + "초 멈춘다";
                case RelicKind.Star: return "몬스터를 " + s.starKills + "마리 쓰러뜨릴 때마다 별똥별이 떨어진다";
                case RelicKind.Fang: return "체력이 " + Pct(s.fangLimit) + " 아래로 떨어진 몬스터가 바로 쓰러진다 (정예·보스 제외)";
                case RelicKind.Doll: return "쓰러지면 한 번 그 자리에서 다시 일어난다";
                case RelicKind.Shell: return "지나간 자리가 " + s.shellTime.ToString("0.#") + "초 동안 미끈거려 밟은 몬스터가 " + Pct(s.shellSlow) + " 느려진다";
                case RelicKind.Horn: return "레벨이 오를 때마다 나팔이 울려 주변 몬스터를 밀쳐 내고 다치게 한다";
                default: return "원소 반응의 피해가 " + Pct(s.prismPower) + " 커진다";
            }
        }
    }
}
