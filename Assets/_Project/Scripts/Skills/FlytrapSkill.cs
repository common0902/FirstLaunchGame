using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 식인꽃: 플레이어 발밑에 식인꽃을 심는다. 꽃은 그 자리를 지키며 가까이 온 적에게 목을 쭉 뻗어 깨문다.
    /// 깨무는 피해 × 삼킴 배율 이하로 체력이 남은 일반 적은 통째로 삼키고(즉사), 대신 잠깐 씹느라 쉰다. 보스는 깨물기만.
    /// 적이 플레이어를 쫓아오므로 꽃을 심어 두면 쫓아오던 적이 꽃 앞을 지나며 물린다 (설치형 근접).
    /// Lv.5 꽃 2송이 / Lv.7 거대 식인꽃: 머리 2개.
    /// 수치: damage(깨물기 피해), cooldown, count(심는 꽃 수), area(꽃 크기), speed(꽃 하나의 머리 수),
    ///       duration(꽃 수명), range(목이 닿는 거리), tickInterval(깨문 뒤 다음 깨물기까지),
    ///       special(삼킴 배율: 남은 체력 ≤ 깨물기 피해 × 이 값이면 삼킨다, 0=삼키지 않음), special2(삼킨 뒤 씹는 시간)
    /// extras: plantOffset(꽃 2송이 이상일 때 벌어지는 거리), searchRange(심기 전 적 확인 반경), lungeTime(목을 뻗는 시간)
    /// </summary>
    public class FlytrapSkill : SkillBase
    {
        public static int Swallowed;

        protected override bool TryActivate()
        {
            SkillLevelStats s = Stats;
            if (!Targeting.AnyInRange(player.Position, Data.Extra("searchRange", 9f))) return false;
            int n = Mathf.Max(1, s.count);
            float offset = Data.Extra("plantOffset", 1.6f);
            Vector2 side = new Vector2(-player.Facing.y, player.Facing.x);
            for (int i = 0; i < n; i++)
            {
                float t = n == 1 ? 0f : (i / (float)(n - 1) - 0.5f) * 2f;
                Vector2 pos = player.Position + side * t * offset - player.Facing * 0.3f;
                Pool<FlytrapPlant>.Get().Launch(this, pos);
            }
            return true;
        }
    }

    public class FlytrapPlant : Pooled
    {
        const int MaxHeads = 2;
        enum HeadState { Idle, Lunge, Return, Chew }

        class Head
        {
            public SpriteRenderer sr, neck;
            public Vector2 rootOffset;       // 목이 시작되는 곳 (꽃 중심 기준)
            public Vector2 restOffset;       // 쉬고 있을 때 머리 위치
            public Vector2 current;          // 지금 머리 위치 (꽃 중심 기준)
            public Vector2 from, to;
            public HeadState state;
            public float timer, wait;
            public Enemy target;
            public int targetUid;
            public bool closed, swallowed;
        }

        readonly Head[] heads = new Head[MaxHeads];
        SpriteRenderer basePlant, shadow;
        Transform tr;
        FlytrapSkill skill;
        Vector2 pos;
        float life, time, size, reach, biteInterval, damage, swallowMul, chewTime, lungeTime;
        int headCount;
        Color color;

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            shadow = Gfx.NewSprite("Shadow", tr, db.softCircle, Gfx.OrderZone, new Color(0.16f, 0.36f, 0.2f, 0.3f));
            basePlant = Gfx.NewSprite("Base", tr, null, Gfx.OrderEnemy - 1, Color.white);
            for (int i = 0; i < MaxHeads; i++)
            {
                var h = new Head();
                h.neck = Gfx.NewSprite("Neck", tr, null, Gfx.OrderEnemy - 2, Color.white);
                h.sr = Gfx.NewSprite("Head", tr, null, Gfx.OrderEnemy + 4, Color.white);
                heads[i] = h;
            }
        }

        public void Launch(FlytrapSkill owner, Vector2 at)
        {
            skill = owner;
            SkillLevelStats s = owner.Stats;
            SkillData data = owner.Data;
            pos = at;
            life = Mathf.Max(0.5f, s.duration);
            size = owner.Area(s.area);
            reach = owner.Area(s.range);
            biteInterval = Mathf.Max(0.1f, s.tickInterval);
            damage = owner.Dmg(s.damage);
            swallowMul = s.special;
            chewTime = s.special2;
            lungeTime = data.Extra("lungeTime", 0.1f);
            headCount = Mathf.Clamp(Mathf.RoundToInt(s.speed), 1, MaxHeads);
            color = owner.MainColor;
            time = 0f;
            tr.position = pos;

            basePlant.sprite = GameManager.Db.sprout;
            basePlant.transform.localScale = Vector3.one * Gfx.ScaleForWidth(basePlant.sprite, size * 0.9f);
            basePlant.transform.localPosition = new Vector3(0f, -size * 0.1f, 0f);
            Gfx.SetDiameter(shadow.transform, shadow.sprite, size * 1.1f);
            shadow.transform.localPosition = new Vector3(0f, -size * 0.35f, 0f);

            for (int i = 0; i < MaxHeads; i++)
            {
                Head h = heads[i];
                bool on = i < headCount;
                h.sr.gameObject.SetActive(on);
                h.neck.gameObject.SetActive(on);
                if (!on) continue;
                float side = headCount == 1 ? 0f : (i == 0 ? -1f : 1f);
                h.rootOffset = new Vector2(side * size * 0.15f, -size * 0.1f);
                h.restOffset = new Vector2(side * size * 0.45f, size * 0.45f);
                h.current = h.restOffset;
                h.state = HeadState.Idle;
                h.wait = 0.2f + i * 0.25f;
                h.target = null;
                h.closed = false;
                h.sr.sprite = data.mainSprite;
                h.sr.flipX = side < 0f;
                h.neck.sprite = data.effectSprite;
            }
            Apply();
            Vfx.Leaves(pos, color, 8, 1.5f, 4.5f, 0.28f);
            Vfx.Stars(pos, new Color(0.97f, 1f, 0.8f), 3, size * 0.5f, 0.35f);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;
            time += dt;
            if (time >= life || skill == null)
            {
                Vfx.Leaves(pos, color, 6, 1.5f, 4f, 0.26f);
                Release();
                return;
            }
            for (int i = 0; i < headCount; i++) TickHead(heads[i], dt, i);
            Apply();
        }

        bool TargetedByOther(Head self, Enemy e)
        {
            for (int i = 0; i < headCount; i++)
                if (heads[i] != self && heads[i].target == e && heads[i].state == HeadState.Lunge) return true;
            return false;
        }

        void TickHead(Head h, float dt, int index)
        {
            switch (h.state)
            {
                case HeadState.Idle:
                {
                    h.closed = false;
                    // 쉬는 동안 살랑거린다
                    h.current = h.restOffset + new Vector2(Mathf.Sin(time * 3f + index) * 0.05f, Mathf.Sin(time * 4f + index * 2f) * 0.06f) * size;
                    h.wait -= dt;
                    if (h.wait > 0f) break;
                    Enemy target = FindTarget(h);
                    if (target == null) { h.wait = 0.1f; break; }
                    h.target = target;
                    h.targetUid = target.Uid;
                    h.from = h.current;
                    h.state = HeadState.Lunge;
                    h.timer = 0f;
                    break;
                }
                case HeadState.Lunge:
                {
                    h.timer += dt;
                    bool alive = h.target != null && !h.target.IsDead && h.target.Uid == h.targetUid;
                    if (alive) h.to = h.target.Position - pos;
                    float t = Mathf.Clamp01(h.timer / lungeTime);
                    h.current = Vector2.LerpUnclamped(h.from, h.to, 1f - (1f - t) * (1f - t));
                    if (t >= 1f)
                    {
                        Chomp(h, alive);
                        h.state = HeadState.Return;
                        h.timer = 0f;
                        h.from = h.current;
                    }
                    break;
                }
                case HeadState.Return:
                {
                    h.timer += dt;
                    float t = Mathf.Clamp01(h.timer / 0.18f);
                    h.current = Vector2.Lerp(h.from, h.restOffset, t * t);
                    if (t >= 1f)
                    {
                        h.timer = 0f;
                        if (h.swallowed && chewTime > 0f) { h.state = HeadState.Chew; h.wait = chewTime; }
                        else { h.state = HeadState.Idle; h.wait = biteInterval; }
                        h.swallowed = false;
                    }
                    break;
                }
                case HeadState.Chew:
                {
                    // 우물우물 씹는다: 입을 여닫으며 통통 튄다
                    h.wait -= dt;
                    h.timer += dt;
                    h.closed = Mathf.Repeat(h.timer, 0.24f) < 0.12f;
                    h.current = h.restOffset + new Vector2(0f, (h.closed ? -0.04f : 0.03f) * size);
                    if (h.wait <= 0f) { h.state = HeadState.Idle; h.wait = biteInterval * 0.5f; }
                    break;
                }
            }
        }

        Enemy FindTarget(Head h)
        {
            Vector2 root = pos + h.rootOffset;
            Enemy best = null;
            float bestSqr = reach * reach;
            var list = Enemy.Active;
            for (int i = 0; i < list.Count; i++)
            {
                Enemy e = list[i];
                float d = (e.Position - root).sqrMagnitude;
                if (d > bestSqr || TargetedByOther(h, e)) continue;
                bestSqr = d;
                best = e;
            }
            return best;
        }

        void Chomp(Head h, bool alive)
        {
            h.closed = true;
            Vector2 p = pos + h.current;
            Enemy e = h.target;
            h.target = null;
            if (!alive || (e.Position - p).sqrMagnitude > 0.8f * 0.8f + e.Radius * e.Radius)
            {
                // 헛물기
                Vfx.SparksCone(p, Vector2.up, 60f, Color.Lerp(color, Color.white, 0.5f), 2, 2f, 4f);
                return;
            }

            GameDatabase db = GameManager.Db;
            bool swallow = !e.IsBoss && !e.IsElite && swallowMul > 0f && e.Hp <= damage * swallowMul;
            if (swallow)
            {
                // 꿀꺽: 통째로 삼킨다
                FlytrapSkill.Swallowed++;
                h.swallowed = true;
                Fx.Burst(p, 0.9f, db.grassColor, Element.Grass);
                Vfx.Leaves(p, db.grassColor, 8, 2.5f, 6f, 0.3f);
                Fx.Shockwave(p, 1f, Gfx.WithAlpha(Color.Lerp(color, Color.white, 0.4f), 0.8f), 0.25f);
                DamagePopup.ShowText(p, "꿀꺽!", Color.Lerp(color, Color.white, 0.35f), 1.15f, 0.08f);
                e.Kill(true);
                Juice.Shake(0.12f);
            }
            else
            {
                DamageSystem.Deal(e, damage, Element.Grass);
                Vfx.Sparks(p, new Color(1f, 0.95f, 0.8f), 6, 4f, 9f);
                Fx.Glow(p, 1.4f, Gfx.WithAlpha(color, 0.5f), 0.18f);
                Juice.Shake(0.07f);
            }
        }

        void Apply()
        {
            float grow = Mathf.Clamp01(time / 0.25f);
            float fade = Mathf.Clamp01((life - time) / 0.3f);
            float pop = 1f - (1f - grow) * (1f - grow) * (1f - grow);
            Color c = new Color(1f, 1f, 1f, fade);
            basePlant.color = c;
            shadow.color = new Color(0.16f, 0.36f, 0.2f, 0.3f * fade);
            SkillData data = skill != null ? skill.Data : null;

            for (int i = 0; i < headCount; i++)
            {
                Head h = heads[i];
                Vector2 head = h.current * pop;
                // 그림은 두 잎 사이 마디에서 나와 꽃부리 바로 뒤에서 끝난다
                Vector2 root = new Vector2(h.rootOffset.x * 0.3f, h.rootOffset.y - size * 0.1f);
                Vector2 d = head - root;
                d *= Mathf.Max(0.1f, 1f - size * 0.1f / Mathf.Max(0.01f, d.magnitude));

                // 목: 뿌리에서 머리까지 늘어나는 덩굴
                float len = Mathf.Max(0.05f, d.magnitude);
                Transform nt = h.neck.transform;
                nt.localPosition = root + d * 0.5f;
                nt.localRotation = Quaternion.Euler(0f, 0f, Gfx.Angle(d));
                nt.localScale = Gfx.ScaleFor(h.neck.sprite, len, size * 0.5f);
                h.neck.color = c;

                // 머리: 입 방향(오른쪽 기준)으로 기울인다
                if (data != null) h.sr.sprite = h.closed ? data.subSprite : data.mainSprite;
                Vector2 face = h.state == HeadState.Lunge || h.state == HeadState.Return ? d : new Vector2(h.restOffset.x >= 0f ? 1f : -1f, 0.3f);
                bool left = face.x < 0f;
                h.sr.flipX = left;
                float tilt = Mathf.Clamp(Gfx.Angle(new Vector2(Mathf.Abs(face.x), face.y)), -40f, 40f);
                Transform ht = h.sr.transform;
                ht.localPosition = head;
                ht.localRotation = Quaternion.Euler(0f, 0f, left ? -tilt : tilt);
                float k = Gfx.ScaleForWidth(h.sr.sprite, size * 0.85f) * Mathf.Max(0.2f, pop);
                ht.localScale = new Vector3(k, k, 1f);
                h.sr.color = c;
            }
        }
    }
}
