using System;
using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>한 판 안에서만 가지는 유물. 순서는 GameDatabase.relicIcons의 그림 순서와 같다</summary>
    public enum RelicKind { Ember, Echo, Cairn, Feather, Tide, Dew, Clover, Heart }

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
    }

    /// <summary>이번 판에 모은 유물과 그 효과. 판이 끝나면 씬과 함께 사라진다</summary>
    public class RunRelics : MonoBehaviour
    {
        struct Blast { public float at, damage; public Vector2 pos; }
        struct Echo { public float at; public int kind; public Vector2 pos; }

        const int MaxPending = 16;      // 한꺼번에 밀려도 화면과 성능이 버티는 수
        static readonly Color Moss = new Color(0.34f, 0.6f, 0.28f), Mist = new Color(0.8f, 0.95f, 1f), Moonlight = new Color(1f, 0.9f, 0.55f);

        readonly List<RelicKind> owned = new List<RelicKind>(8);
        readonly bool[] has = new bool[Enum.GetValues(typeof(RelicKind)).Length];
        readonly List<Blast> blasts = new List<Blast>(MaxPending);
        readonly List<Echo> echoes = new List<Echo>(MaxPending);

        GameManager gm;
        RelicSettings cfg;
        SpriteRenderer ring, glow;
        float still, ringShown, featherUntil = -1f, nextFeather, nextTrail, tideTimer;

        public IReadOnlyList<RelicKind> Owned => owned;
        public bool Has(RelicKind kind) => has[(int)kind];

        /// <summary>테스트 보고용: 유물이 실제로 일한 횟수</summary>
        public readonly int[] Worked = new int[8];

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
                if (!has[i]) pool.Add((RelicKind)i);
            while (pool.Count > cfg.choices) pool.RemoveAt(UnityEngine.Random.Range(0, pool.Count));
            for (int i = pool.Count - 1; i > 0; i--)
            {
                int j = UnityEngine.Random.Range(0, i + 1);
                RelicKind tmp = pool[i]; pool[i] = pool[j]; pool[j] = tmp;
            }
            return pool;
        }

        public void Gain(RelicKind kind)
        {
            if (Has(kind)) return;
            has[(int)kind] = true;
            owned.Add(kind);
            if (kind == RelicKind.Heart) gm.Player.Health.CutMaxHp(cfg.heartHealth);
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
                default: return "유리 심장";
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
                default: return "최대 체력이 " + Pct(s.heartHealth) + " 줄고 스킬 피해가 " + Pct(s.heartPower) + " 오른다";
            }
        }
    }
}
