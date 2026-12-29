using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 덩굴 사슬: 가장 가까운 적을 덩굴로 붙잡고 옆의 적으로 차례로 이어 간다. 맞은 적은 잠깐 속박된다.
    /// Lv.5 사슬 2줄(다른 적에서 시작) / Lv.7 가시 덩굴: 사슬 마디마다 가시가 터진다.
    /// 수치: damage(마디당 피해), cooldown, count(사슬 수), area(다음 적으로 건너뛰는 거리), range(첫 적 탐색 반경),
    ///       duration(속박 시간), special(사슬 하나가 잇는 적 수), special2(가시 폭발 반지름, 0=없음)
    /// extras: hopDelay(마디 사이 간격), thornDamageRatio(가시 폭발 피해 = 마디 피해 × 이 값)
    /// </summary>
    public class VineChainSkill : SkillBase
    {
        static readonly List<Enemy> starts = new List<Enemy>(4);
        static readonly HashSet<int> taken = new HashSet<int>();

        protected override bool TryActivate()
        {
            SkillLevelStats s = Stats;
            Enemy first = Targeting.Nearest(player.Position, s.range);
            if (first == null) return false;

            int chains = Mathf.Max(1, s.count);
            int perChain = Mathf.Max(1, Mathf.RoundToInt(s.special));
            float jump = Area(s.area);
            starts.Clear();
            taken.Clear();
            starts.Add(first);
            taken.Add(first.Uid);
            // 두 번째 사슬부터는 아직 잡히지 않은 다른 적에서 시작한다
            for (int c = 1; c < chains; c++)
            {
                Enemy other = null;
                float best = float.MaxValue;
                List<Enemy> list = Enemy.Active;
                float sqr = s.range * s.range;
                for (int i = 0; i < list.Count; i++)
                {
                    Enemy e = list[i];
                    if (taken.Contains(e.Uid)) continue;
                    float d = (e.Position - player.Position).sqrMagnitude;
                    // 첫 사슬과 겹치지 않게 첫 적에게서 어느 정도 떨어진 적을 고른다
                    if (d > sqr || (e.Position - first.Position).sqrMagnitude < jump * jump) continue;
                    if (d < best) { best = d; other = e; }
                }
                if (other == null) break;
                starts.Add(other);
                taken.Add(other.Uid);
            }

            for (int c = 0; c < starts.Count; c++)
                Pool<VineChainFx>.Get().Launch(this, starts[c], perChain, jump, taken);
            return true;
        }
    }

    /// <summary>한 줄의 덩굴 사슬. 마디가 차례로 뻗어 나가며 닿는 순간 피해·속박을 준다.</summary>
    public class VineChainFx : Pooled
    {
        const int MaxNodes = 10;
        static readonly List<Enemy> buffer = new List<Enemy>(32);

        readonly Enemy[] nodes = new Enemy[MaxNodes];
        readonly int[] nodeUid = new int[MaxNodes];
        readonly Vector2[] nodePos = new Vector2[MaxNodes];
        readonly SpriteRenderer[] segs = new SpriteRenderer[MaxNodes];
        Transform tr;
        PlayerController player;
        int count, revealed;
        float timer, hopDelay, fadeTimer, damage, rootTime, thornRadius, thornDamage, thick;
        Color color;
        bool final;

        protected override void OnCreated()
        {
            tr = transform;
            for (int i = 0; i < MaxNodes; i++)
            {
                segs[i] = Gfx.NewSprite("Vine", tr, null, Gfx.OrderProjectile, Color.white);
                segs[i].gameObject.SetActive(false);
            }
        }

        public void Launch(VineChainSkill skill, Enemy start, int perChain, float jump, HashSet<int> taken)
        {
            SkillLevelStats s = skill.Stats;
            SkillData data = skill.Data;
            player = GameManager.I.Player;
            damage = skill.Dmg(s.damage);
            rootTime = s.duration;
            final = skill.IsFinal;
            thornRadius = skill.Area(s.special2);
            thornDamage = damage * data.Extra("thornDamageRatio", 0.6f);
            hopDelay = data.Extra("hopDelay", 0.07f);
            thick = final ? 1.15f : 0.95f;
            color = skill.MainColor;

            // 사슬 경로를 미리 정한다: 시작 적 → 가까운 적 순서 (다른 사슬이 잡은 적은 건너뛴다)
            count = 0;
            Enemy cur = start;
            while (cur != null && count < Mathf.Min(perChain, MaxNodes))
            {
                nodes[count] = cur;
                nodeUid[count] = cur.Uid;
                nodePos[count] = cur.Position;
                count++;
                taken.Add(cur.Uid);
                Enemy next = null;
                float best = jump * jump;
                EnemyQuery.Circle(cur.Position, jump, buffer);
                for (int i = 0; i < buffer.Count; i++)
                {
                    Enemy e = buffer[i];
                    if (taken.Contains(e.Uid)) continue;
                    float d = (e.Position - cur.Position).sqrMagnitude;
                    if (d < best) { best = d; next = e; }
                }
                cur = next;
            }

            for (int i = 0; i < MaxNodes; i++)
            {
                segs[i].gameObject.SetActive(i < count);
                segs[i].sprite = data.mainSprite;
                segs[i].drawMode = SpriteDrawMode.Tiled;   // 길어져도 잎이 늘어나지 않고 무늬가 이어진다
                segs[i].color = Color.white;
            }
            revealed = 0;
            timer = 0f;
            fadeTimer = -1f;
            Vfx.Leaves(player.Position, color, 5, 1.5f, 4f, 0.24f, 0.5f);
        }

        Vector2 NodePos(int i)
        {
            Enemy e = nodes[i];
            if (e != null && !e.IsDead && e.Uid == nodeUid[i]) nodePos[i] = e.Position;
            return nodePos[i];
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            timer += dt;

            // 마디를 차례로 뻗는다
            while (revealed < count && timer >= revealed * hopDelay + hopDelay)
            {
                HitNode(revealed);
                revealed++;
            }
            if (revealed >= count && fadeTimer < 0f) fadeTimer = 0.35f;

            float alpha = 1f;
            if (fadeTimer >= 0f)
            {
                fadeTimer -= dt;
                alpha = Mathf.Clamp01(fadeTimer / 0.35f);
                if (fadeTimer <= 0f) { Release(); return; }
            }

            // 마디 i는 (i==0이면 플레이어, 아니면 이전 적) → 적 i 를 잇는다
            for (int i = 0; i < count; i++)
            {
                SpriteRenderer seg = segs[i];
                float grow = Mathf.Clamp01((timer - i * hopDelay) / hopDelay);
                if (grow <= 0f) { seg.color = new Color(1f, 1f, 1f, 0f); continue; }
                Vector2 a = i == 0 ? player.Position : NodePos(i - 1);
                Vector2 b = NodePos(i);
                Vector2 d = b - a;
                float len = d.magnitude * grow;
                if (len < 0.01f) { seg.color = new Color(1f, 1f, 1f, 0f); continue; }
                Vector2 dir = d.normalized;
                Transform t = seg.transform;
                t.position = a + dir * len * 0.5f;
                t.rotation = Quaternion.Euler(0f, 0f, Gfx.Angle(dir));
                float wob = 1f + 0.12f * Mathf.Sin(Time.time * 20f + i);
                Vector2 size = seg.sprite.bounds.size;
                float k = thick / size.y;
                seg.size = new Vector2(len / k, size.y);
                t.localScale = new Vector3(k, k * wob, 1f);
                seg.color = new Color(1f, 1f, 1f, alpha);
            }
        }

        void HitNode(int i)
        {
            Vector2 p = NodePos(i);
            Enemy e = nodes[i];
            GameDatabase db = GameManager.Db;
            Vfx.Leaves(p, color, 4, 2f, 5f, 0.26f, 0.5f);
            Vfx.Star(p, 0.5f, 0.26f, new Color(0.97f, 1f, 0.85f));
            if (e != null && !e.IsDead && e.Uid == nodeUid[i])
            {
                if (!DamageSystem.Deal(e, damage, Element.Grass)) e.SetRooted(rootTime);
            }
            // Lv.7 가시 덩굴: 마디마다 가시가 터진다
            if (thornRadius > 0f)
            {
                Fx.Shockwave(p, thornRadius, Gfx.WithAlpha(Color.Lerp(db.grassColor, Color.white, 0.4f), 0.7f), 0.25f);
                Vfx.SparksCone(p, Vector2.up, 180f, Color.Lerp(db.grassColor, Color.white, 0.5f), 5, 3f, 7f);
                EnemyQuery.Circle(p, thornRadius, buffer);
                for (int k = 0; k < buffer.Count; k++)
                    if (buffer[k] != e) DamageSystem.Deal(buffer[k], thornDamage, Element.Grass);
            }
        }
    }
}
