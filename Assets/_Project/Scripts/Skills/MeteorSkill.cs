using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 운석: 여러 운석이 차례로 떨어지는 광역 폭격. 파편·추가 투사체·장판 없음.
    /// Lv.3 3개 / Lv.6 5개 / Lv.7 푸른 화염 운석과 큰 화염 파동.
    /// 수치: damage, cooldown, count(운석 수), area(폭발 반지름), duration(낙하 시간),
    ///       tickInterval(운석 사이 간격), range(대상 탐색 반경)
    /// </summary>
    public class MeteorSkill : SkillBase
    {
        int dropsLeft;
        float dropTimer;

        protected override bool TryActivate()
        {
            if (!Targeting.AnyInRange(player.Position, Stats.range)) return false;
            dropsLeft = Mathf.Max(1, Stats.count);
            dropTimer = 0f;
            return true;
        }

        public override void Tick(float dt)
        {
            base.Tick(dt);
            if (dropsLeft <= 0) return;
            dropTimer -= dt;
            if (dropTimer > 0f) return;

            SkillLevelStats s = Stats;
            float radius = Area(s.area);
            Vector2 target;
            // 첫 발은 가장 몰린 곳, 나머지는 범위 안의 무작위 적
            if (dropsLeft == Mathf.Max(1, s.count))
            {
                if (!Targeting.DensePoint(player.Position, s.range, radius, out target))
                    target = player.Position + Random.insideUnitCircle * s.range * 0.6f;
            }
            else
            {
                Enemy e = Targeting.RandomInRange(player.Position, s.range);
                target = e != null ? e.Position : player.Position + Random.insideUnitCircle * s.range * 0.6f;
            }

            Pool<MeteorStrike>.Get().Launch(this, target, radius, Dmg(s.damage), s.duration);
            dropsLeft--;
            dropTimer = s.tickInterval;
        }
    }

    public class MeteorStrike : Pooled
    {
        static readonly Vector2 FallOffset = new Vector2(2.4f, 7.5f);

        Transform tr;
        SpriteRenderer warning, warningRing, rock, rockGlow;
        float trailTimer, tailTimer;
        Vector2 target;
        float radius, damage, fallTime, time;
        bool final;
        Color color;

        protected override void OnCreated()
        {
            tr = transform;
            GameDatabase db = GameManager.Db;
            warning = Gfx.NewSprite("Warning", tr, db.softCircle, Gfx.OrderZone + 2, Color.white);
            warningRing = Gfx.NewSprite("WarningRing", tr, db.ring, Gfx.OrderZone + 3, Color.white);
            rockGlow = Gfx.NewGlow("MeteorGlow", tr, db.softCircle, Gfx.OrderFx + 1, Color.white);
            rock = Gfx.NewSprite("Meteor", tr, null, Gfx.OrderFx + 2, Color.white);
        }

        public void Launch(MeteorSkill skill, Vector2 pos, float explosionRadius, float explosionDamage, float fall)
        {
            target = pos;
            radius = explosionRadius;
            damage = explosionDamage;
            fallTime = Mathf.Max(0.1f, fall);
            time = 0f;
            final = skill.IsFinal;
            color = skill.MainColor;

            tr.position = pos;
            Gfx.SetDiameter(warning.transform, warning.sprite, radius * 2f);
            Gfx.SetDiameter(warningRing.transform, warningRing.sprite, radius * 2f);
            rock.sprite = final && skill.Data.subSprite != null ? skill.Data.subSprite : skill.Data.mainSprite;
            // 운석 크기는 폭발 범위를 따라가되, 화면을 가리지 않게 상한을 둔다
            Gfx.SetDiameter(rock.transform, rock.sprite, Mathf.Min(radius * (final ? 1.2f : 1.1f), final ? 3.4f : 2.7f));
            // 운석 스프라이트는 머리가 아래를 향한다 → 낙하 방향에 맞춰 회전
            rock.transform.rotation = Quaternion.Euler(0f, 0f, Gfx.Angle(-FallOffset) + 90f);
            Gfx.SetDiameter(rockGlow.transform, rockGlow.sprite, Mathf.Min(radius * 2.6f, 6.5f));
            rockGlow.color = Gfx.WithAlpha(color, 0.6f);
            trailTimer = 0f;
            tailTimer = 0f;
            Apply(0f);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            time += dt;
            float t = time / fallTime;
            if (t < 1f)
            {
                Apply(t);
                // 떨어지는 동안 불꼬리와 연기를 남긴다
                tailTimer -= dt;
                if (tailTimer <= 0f)
                {
                    tailTimer = 0.035f;
                    Fx.Tail(rock.transform.position, -FallOffset.normalized, Mathf.Min(radius * 1.6f, 3.8f), final, 0.3f, Gfx.OrderFx + 1);
                }
                trailTimer -= dt;
                if (trailTimer <= 0f)
                {
                    trailTimer = 0.016f;
                    Vector2 p = rock.transform.position;
                    Vector2 back = FallOffset.normalized;
                    Vfx.Glow(p + back * 0.3f + Random.insideUnitCircle * 0.2f, back * Random.Range(1f, 3f),
                        Random.Range(0.2f, 0.42f), Random.Range(0.25f, 0.4f), color);
                    Vfx.Smoke(p + back * 0.5f, back * 1.2f + Random.insideUnitCircle * 0.5f,
                        Random.Range(0.35f, 0.6f), Random.Range(0.4f, 0.65f), Gfx.SmokeColor(0.3f));
                    if (Random.value < 0.5f)
                        Vfx.Streak(p, Gfx.Rotate(back, Random.Range(-40f, 40f)) * Random.Range(3f, 7f), 0.1f, 0.3f,
                            Color.Lerp(color, Color.white, 0.4f));
                }
                return;
            }

            AreaDamage.Circle(target, radius, damage, Element.Fire);
            Impact();
            Release();
        }

        /// <summary>착탄: 땅이 갈라지고 불길이 솟으며 돌조각과 불똥이 사방으로 튄다. 피해 범위는 그대로이고 그림만 크다</summary>
        void Impact()
        {
            Color hot = Color.Lerp(color, Color.white, 0.5f);
            Fx.Explosion(target, radius * 1.12f, color);
            Fx.Crater(target, radius * (final ? 1.15f : 1.4f), final, final ? 1.7f : 2.4f);      // 많이 떨어질수록 금방 식어서 바닥이 어지럽지 않다
            Pool<FireGeyser>.Get().Launch(target, radius * 1.3f, 1.6f + radius * 1.7f, final, 0.5f);
            // 번쩍: 한순간 하얗게 타오른다
            GameDatabase db = GameManager.Db;
            float k = Gfx.ScaleForWidth(db.softCircle, radius * 3.2f);
            SpriteFx.Play(db.softCircle, target, 0f, Vector3.one * k, Vector3.one * k * 0.55f, Gfx.WithAlpha(Color.Lerp(color, Color.white, 0.75f), 0.95f), Gfx.WithAlpha(color, 0f), 0.16f, Gfx.OrderFx + 3, 0f, true);
            Fx.Glow(target, radius * 5f, Gfx.WithAlpha(color, 0.75f), 0.45f);
            Vfx.Rocks(target, final ? new Color(0.78f, 0.88f, 1f) : Color.white, final ? 12 : 8, 4f + radius * 2f, 8f + radius * 3.2f, 0.28f + radius * 0.1f);
            Vfx.Sparks(target, hot, final ? 20 : 15, radius * 4.5f, radius * 10f);
            Vfx.Burst(target, color, final ? 18 : 13, radius * 2f, radius * 6f, 0.16f, 0.36f, 0.45f, 0.9f);
            Vfx.SmokePuff(target, Gfx.SmokeColor(0.24f), 4, radius * 0.8f, radius * 1.15f, 1.2f);
            Vfx.Stars(target, new Color(1f, 0.97f, 0.86f), 6, radius * 1.1f, 0.9f);
            Fx.Decal(target, radius * 1.1f, Gfx.WithAlpha(UiColor.Outline, 0.5f), 3.4f);
            // 빠른 고리와 느린 고리가 겹쳐 퍼진다
            Fx.Shockwave(target, radius * 1.25f, Gfx.WithAlpha(hot, 0.95f), 0.26f);
            Fx.Shockwave(target, radius * (final ? 1.9f : 1.6f), Gfx.WithAlpha(color, 0.8f), 0.5f);
            Juice.Shake(final ? 0.72f : 0.52f);
            Juice.HitStop(final ? 0.085f : 0.06f);
        }

        void Apply(float t)
        {
            Vector2 p = target + FallOffset * (1f - t * t);
            rock.transform.position = p;
            rockGlow.transform.position = p;
            // 착탄 표시: 떨어질수록 빠르게 깜빡이고 고리가 안쪽으로 조여든다. 빨간색은 보스의 위험 표시에만 쓰므로 스킬 색으로 그린다
            float blink = 0.5f + 0.5f * Mathf.Sin(t * t * 40f);
            warning.color = Gfx.WithAlpha(color, 0.06f + 0.12f * t + 0.05f * blink);
            warningRing.color = Gfx.WithAlpha(color, 0.3f + 0.35f * t);
            Gfx.SetDiameter(warningRing.transform, warningRing.sprite, radius * 2f * Mathf.Lerp(1.35f, 1f, t));
        }
    }

    /// <summary>땅에서 한 번 솟구쳤다 스러지는 불길</summary>
    public class FireGeyser : Pooled
    {
        readonly FireColumn column = new FireColumn();
        float time, duration, width, height;
        Vector2 pos;

        protected override void OnCreated() => column.Create(transform, Gfx.OrderEnemy + 2);      // 적 위, 주인공 아래

        public void Launch(Vector2 at, float columnWidth, float columnHeight, bool blue, float seconds)
        {
            pos = at;
            width = columnWidth;
            height = columnHeight;
            duration = seconds;
            time = 0f;
            transform.position = at;
            column.Use(blue);
            Draw();
        }

        void Update()
        {
            time += Time.deltaTime;
            if (time >= duration) { Release(); return; }
            column.Advance(Time.deltaTime * 20f);
            Draw();
        }

        void Draw()
        {
            float t = time / duration, rise = 1f - Mathf.Pow(1f - Mathf.Clamp01(t / 0.3f), 3f), fall = Mathf.Clamp01((t - 0.4f) / 0.6f);
            column.Place(pos + Vector2.down * width * 0.12f, width * (1f - 0.65f * fall * fall), height * rise * (1f + 0.12f * fall), 1f - fall * fall);
        }
    }

    /// <summary>바닥에 밑동을 둔 불기둥 그림. 크기를 바꿔도 밑동은 제자리에 있다. (운석의 불길과 화염 기둥이 함께 쓴다)</summary>
    public class FireColumn
    {
        const float Base = 0.14f;      // 그림 아래의 빈 자리
        const float Tip = 832f / 704f; // 몸통 위로 갈라져 옅어지는 불길만큼 그림이 더 길다
        SpriteRenderer sr;
        Sprite[] frames;
        float phase;

        public void Create(Transform parent, int order) => sr = Gfx.NewSprite("Column", parent, null, order, Color.white);

        public void Use(bool blue)
        {
            FxArt art = GameManager.Db.fx;
            frames = blue ? art.columnBlue : art.column;
            phase = Random.Range(0f, 8f);
            Advance(0f);
        }

        public void Advance(float amount)
        {
            if (frames == null || frames.Length == 0) return;
            phase = Mathf.Repeat(phase + amount, frames.Length);
            sr.sprite = frames[Mathf.Min((int)phase, frames.Length - 1)];
        }

        /// <param name="foot">밑동의 자리</param>
        public void Place(Vector2 foot, float width, float height, float alpha)
        {
            if (sr.sprite == null) return;
            Vector2 size = sr.sprite.bounds.size;
            float ky = Mathf.Max(0.01f, height * Tip / size.y);
            sr.transform.localScale = new Vector3(Mathf.Max(0.01f, width / size.x), ky, 1f);
            sr.transform.position = foot + Vector2.up * (size.y * 0.5f - Base) * ky;
            sr.color = new Color(1f, 1f, 1f, alpha);
        }
    }
}
