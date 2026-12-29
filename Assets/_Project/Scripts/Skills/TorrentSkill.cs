using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 파도 (구 격류, SkillId.Torrent 유지): 플레이어 앞에서 일어난 파도가 적이 몰린 쪽으로 밀려간다.
    /// 파도에 닿은 일반 적은 무게·속도와 상관없이 휩쓸려 함께 떠내려가고(자체 이동 정지),
    /// 파도가 끝까지 가면 부서지며 실려 온 적과 그 자리의 적에게 큰 피해를 준다. 보스와 정예는 휩쓸리지 않고, 파도가 닿을 때 부서짐 피해를 한 번 받으며 조금 밀린다.
    /// Lv.5 파도 2개 / Lv.6 많이 휩쓸수록 크게 부서짐 / Lv.7 해일.
    /// 수치: damage(부서짐 피해), cooldown, count(파도 수), area(파도 길이), speed(파도 속도, 지속형 힘 상한 이하),
    ///       range(밀려가는 거리), special(휩쓴 적 1마리당 부서짐 피해 증가율), special2(닿는 순간 피해)
    /// 파도가 여러 개면 첫 파도와 같은 방향으로 waveDelay초 간격을 두고 연달아 나간다 (스프라이트가 겹치지 않게).
    /// extras: searchRange, captureThickness, crashThickness, crashBonusCap, waveDelay(기본 0.5)
    /// </summary>
    public class TorrentSkill : SkillBase
    {
        // 뒤따라 나갈 파도 (같은 방향, waveDelay 간격)
        int pendingWaves;
        float pendingTimer;
        Vector2 pendingDir;

        protected override bool TryActivate()
        {
            float search = Data.Extra("searchRange", 8f);
            if (!Targeting.AnyInRange(player.Position, search)) return false;

            Vector2 dir = player.Facing;
            if (Targeting.DensePoint(player.Position, search, 2f, out Vector2 point) &&
                (point - player.Position).sqrMagnitude > 0.25f)
                dir = (point - player.Position).normalized;

            Pool<WaveFront>.Get().Launch(this, player.Position, dir);
            pendingWaves = Mathf.Max(1, Stats.count) - 1;
            pendingTimer = Data.Extra("waveDelay", 0.5f);
            pendingDir = dir;
            return true;
        }

        public override void Tick(float dt)
        {
            base.Tick(dt);
            if (pendingWaves <= 0) return;
            pendingTimer -= dt;
            if (pendingTimer > 0f) return;
            pendingWaves--;
            pendingTimer = Data.Extra("waveDelay", 0.5f);
            Pool<WaveFront>.Get().Launch(this, player.Position, pendingDir);
        }
    }

    public class WaveFront : Pooled
    {
        static readonly List<Enemy> buffer = new List<Enemy>(96);
        static readonly HashSet<int> crashHit = new HashSet<int>();

        readonly List<Enemy> carried = new List<Enemy>(48);
        readonly List<int> carriedUid = new List<int>(48);
        readonly HashSet<int> captured = new HashSet<int>();

        Transform tr;
        SpriteRenderer crest, body, glow;
        TorrentSkill owner;
        Vector2 start, dir, perp;
        float traveled, range, speed, length, damage, touchDamage, bonusPerEnemy, captureThick, crashThick;
        int bonusCap;
        bool final;
        Color color;

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            body = Gfx.NewSprite("Body", tr, null, Gfx.OrderZone + 2, Color.white);
            glow = Gfx.NewGlow("Glow", tr, db.softCircle, Gfx.OrderZone + 3, Color.white);
            crest = Gfx.NewSprite("Crest", tr, null, Gfx.OrderOrb + 4, Color.white);
        }

        public void Launch(TorrentSkill skill, Vector2 origin, Vector2 direction)
        {
            owner = skill;
            SkillLevelStats s = skill.Stats;
            SkillData data = skill.Data;
            dir = direction;
            perp = new Vector2(-dir.y, dir.x);
            start = origin + dir * 0.4f;
            traveled = 0f;
            range = s.range;
            speed = s.speed;
            length = skill.Area(s.area);
            damage = skill.Dmg(s.damage);
            touchDamage = skill.Dmg(s.special2);
            bonusPerEnemy = s.special;
            bonusCap = Mathf.RoundToInt(data.Extra("crashBonusCap", 15f));
            captureThick = data.Extra("captureThickness", 0.9f);
            crashThick = data.Extra("crashThickness", 2f);
            final = skill.IsFinal;
            color = skill.MainColor;
            carried.Clear();
            carriedUid.Clear();
            captured.Clear();

            tr.rotation = Quaternion.Euler(0f, 0f, Gfx.Angle(dir));
            crest.sprite = data.effectSprite != null ? data.effectSprite : data.mainSprite;
            body.sprite = data.mainSprite;
            UpdateVisuals();

            // 파도가 일어나는 순간
            Vector2 p = start;
            Fx.Shockwave(p, length * 0.45f, Gfx.WithAlpha(color, 0.6f), 0.35f);
            for (int i = 0; i < 4; i++)
                Vfx.Splash(p + perp * ((i - 1.5f) / 1.5f) * length * 0.45f, color, 1.2f);
        }

        Vector2 Front => start + dir * traveled;

        static bool IsBig(Enemy e) => e.IsBoss || e.IsElite;

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            traveled += speed * dt;

            // 파도 앞면에 닿은 적을 붙잡는다
            Vector2 front = Front;
            EnemyQuery.Box(front, new Vector2(captureThick, length), Gfx.Angle(dir), buffer);
            for (int i = 0; i < buffer.Count; i++)
            {
                Enemy e = buffer[i];
                if (!captured.Add(e.Uid)) continue;
                // 보스와 정예는 휩쓸리지 않는 대신, 파도가 몸에 부딪혀 그 자리에서 부서지는 피해를 받는다
                if (IsBig(e))
                {
                    Vfx.Splash(e.Position, color, 1.8f);
                    DamageSystem.Deal(e, damage, Element.Water);
                    continue;
                }
                carried.Add(e);
                carriedUid.Add(e.Uid);
                e.SetSwept(0.25f);
                DamageSystem.Deal(e, touchDamage, Element.Water);
                if (carried.Count <= 12) Vfx.Splash(e.Position, color, 0.8f);
            }

            UpdateVisuals();
            EmitFoam(dt);

            if (traveled >= range) Crash();
        }

        void FixedUpdate()
        {
            GameManager gm = GameManager.I;
            if (gm == null || gm.State != GameState.Playing) return;
            float frontAlong = traveled;

            // 실려 가는 적: 휩쓸림 유지 + 파도 앞면에 붙어 가도록 힘을 준다 (2-3 지속형 힘)
            for (int i = carried.Count - 1; i >= 0; i--)
            {
                Enemy e = carried[i];
                if (e == null || e.IsDead || e.Uid != carriedUid[i])
                {
                    carried.RemoveAt(i);
                    carriedUid.RemoveAt(i);
                    continue;
                }
                e.SetSwept(0.25f);
                float along = Vector2.Dot(e.Position - start, dir);
                float catchUp = Mathf.Clamp((frontAlong - along) * 4f, -2f, 3f);
                e.AddContinuousForce(dir * (speed + catchUp));
            }

            // 보스: 휩쓸리지 않고 앞면에서 밀리기만 한다 (보스 저항은 적 쪽에서 처리)
            EnemyQuery.Box(Front, new Vector2(captureThick * 1.5f, length), Gfx.Angle(dir), buffer);
            for (int i = 0; i < buffer.Count; i++)
                if (IsBig(buffer[i])) buffer[i].AddContinuousForce(dir * speed);
        }

        void Crash()
        {
            Vector2 front = Front;
            int n = Mathf.Min(carried.Count, bonusCap);
            float dmg = damage * (1f + bonusPerEnemy * n);

            // 부서지는 자리의 적 + 실려 온 적에게 한 번씩
            crashHit.Clear();
            EnemyQuery.Box(front, new Vector2(crashThick, length * 1.1f), Gfx.Angle(dir), buffer);
            for (int i = 0; i < buffer.Count; i++)
                if (!(IsBig(buffer[i]) && captured.Contains(buffer[i].Uid)) && crashHit.Add(buffer[i].Uid)) DamageSystem.Deal(buffer[i], dmg, Element.Water);
            float impulseTime = GameManager.Config.impulseDuration;
            for (int i = 0; i < carried.Count; i++)
            {
                Enemy e = carried[i];
                if (e == null || e.IsDead || e.Uid != carriedUid[i]) continue;
                if (crashHit.Add(e.Uid) && DamageSystem.Deal(e, dmg, Element.Water)) continue;
                // 살아남은 적은 부서지는 물살에 앞으로 튕겨 나간다
                e.ApplyImpulse((dir + perp * Random.Range(-0.6f, 0.6f)).normalized * 4f, impulseTime);
            }

            // 연출: 앞면을 따라 물보라가 터지고 충격파가 퍼진다
            int splashes = final ? 7 : 5;
            for (int i = 0; i < splashes; i++)
            {
                float t = splashes == 1 ? 0f : (i / (float)(splashes - 1) - 0.5f);
                Vector2 p = front + perp * t * length;
                Vfx.Splash(p, color, final ? 2.2f : 1.6f);
                Vfx.SparksCone(p, dir, 60f, Color.Lerp(color, Color.white, 0.6f), 3, 5f, 11f);
                Vfx.DropsCone(p, dir, 70f, color, 4, 4f, 10f, 0.3f);
                Vfx.Stars(p, Color.white, 1, 0.5f, 0.6f);
            }
            Fx.Shockwave(front, length * (final ? 0.75f : 0.6f), Gfx.WithAlpha(Color.white, 0.6f), 0.45f);
            Fx.Glow(front, length * 1.2f, Gfx.WithAlpha(color, 0.45f), 0.3f);
            Vfx.SmokePuff(front, new Color(0.85f, 0.95f, 1f, 0.3f), 5, length * 0.4f, 1.4f, 0.8f);
            Fx.Decal(front, length * 0.45f, new Color(0.2f, 0.45f, 0.75f, 0.25f), 2f);
            Juice.Shake(Mathf.Min(0.18f + carried.Count * 0.02f, final ? 0.6f : 0.45f));
            if (carried.Count >= 8) Juice.HitStop(0.05f);

            carried.Clear();
            carriedUid.Clear();
            Release();
        }

        void UpdateVisuals()
        {
            Vector2 front = Front;
            // 마루: 파도 앞면 (세로로 긴 스프라이트를 앞면 길이에 맞춘다)
            float thick = final ? 1.7f : 1.3f;
            crest.transform.position = front;
            crest.transform.localScale = Gfx.ScaleFor(crest.sprite, thick, length * 1.08f);
            float wobble = 1f + 0.04f * Mathf.Sin(Time.time * 16f);
            crest.transform.localScale = new Vector3(crest.transform.localScale.x * wobble, crest.transform.localScale.y, 1f);
            crest.color = Color.white;

            // 몸통: 파도 뒤로 짧게 끌리는 물결 (길게 깔리지 않는다)
            float trail = Mathf.Min(traveled + 0.4f, final ? 3.2f : 2.4f);
            body.transform.position = front - dir * (trail * 0.5f + thick * 0.25f);
            body.transform.localScale = Gfx.ScaleFor(body.sprite, trail, length);
            body.color = Gfx.WithAlpha(color, 0.45f);

            glow.transform.position = front;
            glow.transform.localScale = Gfx.ScaleFor(glow.sprite, thick * 2.2f, length * 1.2f);
            glow.color = Gfx.WithAlpha(color, 0.3f);
        }

        void EmitFoam(float dt)
        {
            Vector2 front = Front;
            int n = final ? 4 : 3;
            for (int i = 0; i < n; i++)
            {
                Vector2 p = front + perp * Random.Range(-0.5f, 0.5f) * length;
                Vfx.Glow(p + dir * 0.3f, dir * speed * Random.Range(0.8f, 1.2f) + perp * Random.Range(-1f, 1f),
                    Random.Range(0.16f, 0.32f), Random.Range(0.25f, 0.4f), new Color(1f, 1f, 1f, 0.75f));
            }
            Vector2 back = front - dir * 0.6f + perp * Random.Range(-0.5f, 0.5f) * length;
            Vfx.Streak(back, dir * speed * 1.4f, 0.1f, 0.3f, Gfx.WithAlpha(Color.Lerp(color, Color.white, 0.5f), 0.8f));
        }
    }
}
