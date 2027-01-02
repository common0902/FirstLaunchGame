using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 적 스폰과 모든 적의 갱신을 담당한다.
    /// 적의 이동은 스킬들이 FixedUpdate에서 외부 힘을 더한 뒤에 계산되어야 하므로 실행 순서를 늦춘다.
    /// </summary>
    [DefaultExecutionOrder(100)]
    public class EnemySpawner : MonoBehaviour
    {
        readonly List<Enemy> pendingRelease = new List<Enemy>(32);
        struct Split { public EnemyData data; public Vector2 pos; public float hpMul; public int count; }
        struct Burst { public Element element; public Vector2 pos; public float at, damage, radius; }
        readonly List<Split> splits = new List<Split>(16);
        readonly List<Burst> bursts = new List<Burst>(16);
        float spawnDebt;      // 쌓인 만큼 내보낼 적 수
        GameManager gm;

        public Enemy Boss { get; private set; }

        const int MaxBursts = 16;
        readonly List<Enemy> blasted = new List<Enemy>(32);

        public void Init(GameManager manager)
        {
            gm = manager;
            spawnDebt = 0f;
        }

        /// <summary>죽은 적은 같은 프레임에 재사용되지 않도록 다음 프레임에 풀로 돌려보낸다</summary>
        public void QueueRelease(Enemy e) => pendingRelease.Add(e);

        /// <summary>갈라지는 적이 죽었다: 같은 프레임의 피해에 휩쓸리지 않도록 다음 프레임에 새끼를 내보낸다</summary>
        public void QueueSplit(Enemy parent)
        {
            EnemyData d = parent.Data;
            splits.Add(new Split { data = d.splitInto, pos = parent.Position, hpMul = parent.MaxHp / Mathf.Max(1f, d.maxHp), count = d.splitCount });
        }

        /// <summary>터지는 적이 죽었다: 곁의 몬스터가 휩쓸린다. 여럿이 모여 있으면 잇달아 터진다</summary>
        public void QueueBurst(Enemy pod)
        {
            if (bursts.Count >= MaxBursts) return;
            bursts.Add(new Burst { element = pod.Innate, pos = pod.Position, at = Time.time + 0.09f, damage = pod.MaxHp * gm.ConfigAsset.podBlast, radius = pod.Data.traitArea });
        }

        void RunBursts()
        {
            for (int i = bursts.Count - 1; i >= 0; i--)
            {
                if (Time.time < bursts[i].at) continue;
                Burst b = bursts[i];
                bursts.RemoveAt(i);
                GameDatabase db = gm.Database;
                Color color = b.element == Element.Fire ? db.fireColor : b.element == Element.Water ? db.waterColor : b.element == Element.Grass ? db.grassColor : new Color(0.84f, 0.94f, 1f);
                Fx.Burst(b.pos, b.radius, color, b.element == Element.None ? Element.Water : b.element);
                Fx.Shockwave(b.pos, b.radius * 1.15f, Gfx.WithAlpha(color, 0.85f), 0.32f);
                Fx.Glow(b.pos, b.radius * 2.6f, Gfx.WithAlpha(color, 0.6f), 0.28f);
                Vfx.Stars(b.pos, Color.Lerp(color, Color.white, 0.6f), 4, b.radius * 0.7f, 0.5f);
                Juice.Shake(0.12f);
                Sound.Play(Sfx.Pop);
                EnemyQuery.Circle(b.pos, b.radius, blasted);
                for (int k = 0; k < blasted.Count; k++) DamageSystem.Deal(blasted[k], b.damage, Element.None, false);
            }
        }

        void Update()
        {
            for (int i = 0; i < pendingRelease.Count; i++) pendingRelease[i].Release();
            pendingRelease.Clear();

            if (gm == null || gm.State != GameState.Playing) return;
            float dt = Time.deltaTime;
            GameConfig cfg = gm.ConfigAsset;
            PlayerController player = gm.Player;

            UpdateSpawning(dt, cfg, player);
            for (int i = 0; i < splits.Count; i++)
            {
                Split s = splits[i];
                float turn = Random.Range(0f, 360f);
                for (int k = 0; k < s.count; k++)
                {
                    Vector2 dir = Gfx.Dir(turn + k * 360f / s.count);
                    Enemy.Spawn(s.data, s.pos + dir * 0.3f, s.hpMul).ApplyImpulse(dir * 4.5f, 0.22f);
                }
            }
            splits.Clear();
            RunBursts();

            List<Enemy> list = Enemy.Active;
            float despawnSqr = cfg.despawnDistance * cfg.despawnDistance;
            for (int i = list.Count - 1; i >= 0; i--)
            {
                if (i >= list.Count) continue;
                Enemy e = list[i];
                e.Tick(dt, player, gm.Database);
                // 너무 멀어진 일반 적은 플레이어 주변 화면 밖으로 재배치
                if (!e.IsDead && !e.IsBoss && BossArena.Active == null &&
                    (e.Position - player.Position).sqrMagnitude > despawnSqr)
                    e.Teleport(RandomSpawnPoint(player.Position, cfg));
            }
        }

        void FixedUpdate()
        {
            if (gm == null || gm.State != GameState.Playing) return;
            float dt = Time.fixedDeltaTime;
            GameConfig cfg = gm.ConfigAsset;
            PlayerController player = gm.Player;
            List<Enemy> list = Enemy.Active;
            for (int i = list.Count - 1; i >= 0; i--)
            {
                if (i >= list.Count) continue;
                list[i].FixedTick(dt, player, cfg);
            }
        }

        void UpdateSpawning(float dt, GameConfig cfg, PlayerController player)
        {
            float rate = 1f;
            if (gm.BossPhase)
            {
                rate = cfg.bossSpawnRateMultiplier;
                if (rate <= 0f) return;
            }

            spawnDebt += dt * rate * gm.StageSpawnMul * cfg.SpawnRateAt(gm.Elapsed / Mathf.Max(1f, gm.RunDuration));
            int guard = 0;
            while (spawnDebt >= 1f && guard++ < 8)
            {
                spawnDebt -= 1f;
                if (Enemy.Active.Count >= cfg.maxEnemies) continue;

                EnemyData data = PickEnemy(gm.Elapsed);
                if (data == null) continue;
                float hpMul = cfg.EnemyHpAt(gm.Elapsed) * gm.StageHpMul;
                Vector2 pos = gm.BossPhase && BossArena.Active != null
                    ? BossArena.Active.RandomEdgePoint(data.radius)
                    : RandomSpawnPoint(player.Position, cfg);
                Enemy.Spawn(data, pos, hpMul);
                // 떼로 다니는 적: 곁에 함께 내보내고, 그만큼 다음 차례를 늦춰 총수는 그대로 둔다
                for (int k = 1; k < data.packSize && Enemy.Active.Count < cfg.maxEnemies; k++)
                {
                    spawnDebt -= 1f;
                    Enemy.Spawn(data, pos + Gfx.Dir(Random.Range(0f, 360f)) * data.radius * 2.6f, hpMul);
                }
            }
        }

        EnemyData PickEnemy(float elapsed)
        {
            // 공용 시간표 + 이 맵에만 나오는 몬스터
            List<SpawnEntry> table = gm.Database.spawnTable, extra = gm.Stage != null ? gm.Stage.extraSpawns : null;
            float roll = Random.value * (TotalWeight(table, elapsed) + TotalWeight(extra, elapsed));
            return Pick(table, elapsed, ref roll) ?? Pick(extra, elapsed, ref roll);
        }

        static float TotalWeight(List<SpawnEntry> table, float elapsed)
        {
            float total = 0f;
            if (table != null)
                for (int i = 0; i < table.Count; i++)
                    if (IsAvailable(table[i], elapsed)) total += table[i].weight;
            return total;
        }

        static EnemyData Pick(List<SpawnEntry> table, float elapsed, ref float roll)
        {
            if (table == null) return null;
            for (int i = 0; i < table.Count; i++)
            {
                if (!IsAvailable(table[i], elapsed)) continue;
                roll -= table[i].weight;
                if (roll <= 0f) return table[i].enemy;
            }
            return null;
        }

        static bool IsAvailable(SpawnEntry entry, float elapsed)
        {
            if (entry.enemy == null || entry.weight <= 0f) return false;
            if (elapsed < entry.startTime) return false;
            return entry.endTime <= 0f || elapsed < entry.endTime;
        }

        /// <summary>화면 밖 원 위의 무작위 지점</summary>
        static Vector2 RandomSpawnPoint(Vector2 center, GameConfig cfg)
        {
            Vector2 half = Gfx.ViewHalfExtents;
            float radius = half.magnitude + cfg.spawnMargin;
            return center + Gfx.Dir(Random.Range(0f, 360f)) * radius;
        }

        public Enemy SpawnElite(EliteEntry entry)
        {
            Vector2 pos = RandomSpawnPoint(gm.Player.Position, gm.ConfigAsset);
            return Enemy.Spawn(entry.enemy, pos, entry.hp / Mathf.Max(1f, entry.enemy.maxHp) * gm.StageHpMul);
        }

        public Enemy SpawnBoss(Vector2 pos)
        {
            Boss = Enemy.Spawn(gm.BossData, pos, gm.StageHpMul);
            var brain = Boss.gameObject.GetComponent<BossController>();
            if (brain == null) brain = Boss.gameObject.AddComponent<BossController>();
            brain.Init(Boss, gm);
            return Boss;
        }

        /// <summary>보스가 나오기 직전: 남은 적을 보상 없이 모두 흩어 없앤다</summary>
        public void ClearEnemies()
        {
            List<Enemy> list = Enemy.Active;
            Vector2 half = Gfx.ViewHalfExtents + Vector2.one, cam = gm.Cam.transform.position;
            for (int i = list.Count - 1; i >= 0; i--)
            {
                Enemy e = list[i];
                if (e.IsBoss) continue;
                Vector2 rel = e.Position - cam;
                if (Mathf.Abs(rel.x) < half.x && Mathf.Abs(rel.y) < half.y) Vfx.SmokePuff(e.Position, Gfx.SmokeColor(0.5f), 2, e.Radius * 0.6f, e.LookWidth * 0.6f, 0.5f);
                e.Kill(false);
            }
            splits.Clear();
        }
    }
}
