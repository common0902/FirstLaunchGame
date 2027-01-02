using UnityEngine;

namespace ElementMage
{
    /// <summary>스프라이트 생성·크기 계산 등 비주얼 공용 함수</summary>
    public static class Gfx
    {
        // 정렬 순서
        public const int OrderGround = -100;   // 바닥, +1 길, +3 장식, +4 공기(그림자·안개), +5 땅에 비친 빛, +6·7 떠다니는 빛 알갱이
        public const int OrderLight = OrderGround + 5;
        public const int OrderZone = -10;
        public const int OrderOrb = 0;
        public const int OrderShadow = 5;
        public const int OrderEnemy = 10;
        public const int OrderPlayer = 20;
        public const int OrderProjectile = 30;
        public const int OrderFx = 40;
        public const int OrderPopup = 60;

        public static SpriteRenderer NewSprite(string name, Transform parent, Sprite sprite, int order, Color color)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var sr = go.AddComponent<SpriteRenderer>();
            Material mat = GameManager.Db != null ? GameManager.Db.spriteMaterial : null;
            if (mat != null) sr.sharedMaterial = mat;
            sr.sprite = sprite;
            sr.sortingOrder = order;
            sr.color = color;
            return sr;
        }

        /// <summary>빛 번짐용 스프라이트</summary>
        public static SpriteRenderer NewGlow(string name, Transform parent, Sprite sprite, int order, Color color)
        {
            SpriteRenderer sr = NewSprite(name, parent, sprite, order, color);
            Material mat = Vfx.Additive;
            if (mat != null) sr.sharedMaterial = mat;
            return sr;
        }

        /// <summary>스프라이트 가로 폭이 월드에서 width가 되도록 하는 균일 스케일</summary>
        public static float ScaleForWidth(Sprite s, float width)
        {
            if (s == null) return width;
            float w = s.bounds.size.x;
            return w > 0.0001f ? width / w : width;
        }

        /// <summary>스프라이트를 월드 크기 (width, height)로 늘리는 스케일</summary>
        public static Vector3 ScaleFor(Sprite s, float width, float height)
        {
            if (s == null) return new Vector3(width, height, 1f);
            Vector3 size = s.bounds.size;
            return new Vector3(size.x > 0.0001f ? width / size.x : width, size.y > 0.0001f ? height / size.y : height, 1f);
        }

        public static void SetDiameter(Transform t, Sprite s, float diameter)
        {
            float k = ScaleForWidth(s, diameter);
            t.localScale = new Vector3(k, k, 1f);
        }

        public static Vector2 Rotate(Vector2 v, float degrees)
        {
            float r = degrees * Mathf.Deg2Rad;
            float c = Mathf.Cos(r), s = Mathf.Sin(r);
            return new Vector2(v.x * c - v.y * s, v.x * s + v.y * c);
        }

        public static float Angle(Vector2 dir) => Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;

        public static Vector2 Dir(float degrees)
        {
            float r = degrees * Mathf.Deg2Rad;
            return new Vector2(Mathf.Cos(r), Mathf.Sin(r));
        }

        /// <summary>연기 색. 안개 낀 숲에 어울리는 옅은 청회색</summary>
        public static Color SmokeColor(float a) => new Color(0.5f, 0.58f, 0.56f, a);

        public static Color WithAlpha(Color c, float a) => new Color(c.r, c.g, c.b, a);

        /// <summary>카메라가 보는 영역의 절반 크기 (월드 단위)</summary>
        public static Vector2 ViewHalfExtents
        {
            get
            {
                Camera cam = GameManager.I != null ? GameManager.I.Cam : Camera.main;
                if (cam == null) return new Vector2(5f, 9f);
                return new Vector2(cam.orthographicSize * cam.aspect, cam.orthographicSize);
            }
        }
    }

    /// <summary>한 번 재생되고 사라지는 스프라이트 이펙트 (크기·색 보간)</summary>
    public class SpriteFx : Pooled
    {
        SpriteRenderer sr;
        Transform tr;
        Vector3 scaleFrom, scaleTo;
        Color colorFrom, colorTo;
        float duration, time, spin;
        bool isAdditive;
        Sprite[] frames;

        protected override void OnCreated()
        {
            tr = transform;
            sr = Gfx.NewSprite("Sprite", tr, null, Gfx.OrderFx, Color.white);
        }

        public static SpriteFx Play(Sprite sprite, Vector2 pos, float angle, Vector3 scaleFrom, Vector3 scaleTo,
            Color colorFrom, Color colorTo, float duration, int order = Gfx.OrderFx, float spin = 0f, bool additive = false)
        {
            SpriteFx fx = Pool<SpriteFx>.Get();
            fx.tr.position = pos;
            fx.tr.rotation = Quaternion.Euler(0f, 0f, angle);
            fx.sr.sprite = sprite;
            fx.sr.sortingOrder = order;
            if (fx.isAdditive != additive)
            {
                fx.isAdditive = additive;
                Material mat = additive ? Vfx.Additive : GameManager.Db.spriteMaterial;
                if (mat != null) fx.sr.sharedMaterial = mat;
            }
            fx.scaleFrom = scaleFrom;
            fx.scaleTo = scaleTo;
            fx.colorFrom = colorFrom;
            fx.colorTo = colorTo;
            fx.duration = Mathf.Max(0.01f, duration);
            fx.time = 0f;
            fx.spin = spin;
            fx.frames = null;
            fx.Apply(0f);
            return fx;
        }

        /// <summary>그림 여러 장을 차례로 넘기는 이펙트. 옅어지지 않고 또렷한 채로 부서진다.</summary>
        public static SpriteFx Play(Sprite[] sprites, Vector2 pos, float angle, Vector3 scaleFrom, Vector3 scaleTo,
            Color color, float duration, int order = Gfx.OrderFx, float spin = 0f)
        {
            if (sprites == null || sprites.Length == 0) return null;
            SpriteFx fx = Play(sprites[0], pos, angle, scaleFrom, scaleTo, color, color, duration, order, spin);
            fx.frames = sprites;
            return fx;
        }

        void Update()
        {
            time += Time.deltaTime;
            float t = time / duration;
            if (t >= 1f) { Release(); return; }
            Apply(t);
            if (spin != 0f) tr.Rotate(0f, 0f, spin * Time.deltaTime);
        }

        void Apply(float t)
        {
            float eased = 1f - (1f - t) * (1f - t);
            tr.localScale = Vector3.LerpUnclamped(scaleFrom, scaleTo, eased);
            sr.color = Color.LerpUnclamped(colorFrom, colorTo, t);
            if (frames != null) sr.sprite = frames[Mathf.Min(frames.Length - 1, (int)(t * frames.Length))];
        }
    }

    /// <summary>자주 쓰는 이펙트 조합</summary>
    public static class Fx
    {
        static readonly Color Cream = new Color(1f, 0.965f, 0.84f);
        const int OrderBigBurst = Gfx.OrderZone - 3;     // 큰 폭발은 적·주인공·보스 경고 표시 아래에 깔아 아무것도 가리지 않게 한다

        /// <summary>
        /// 원형 폭발: 원소에 맞는 그림이 터졌다가 조각나 흩어진다 + 튀는 조각 + 연기 + 땅을 비추는 빛 + 자국 + 화면 흔들림
        /// </summary>
        public static void Explosion(Vector2 pos, float radius, Color color, Element shape = Element.Fire)
        {
            GameDatabase db = GameManager.Db;
            if (db == null) return;
            Color hot = Hot(color);
            Burst(pos, radius, color, shape);
            Glow(pos, radius * 4f, Gfx.WithAlpha(hot, 0.9f), 0.3f);

            int bits = Mathf.Clamp(Mathf.RoundToInt(4f + radius * 5f), 6, 16);
            Color mark = Gfx.WithAlpha(UiColor.Outline, 0.16f), smoke = Gfx.SmokeColor(0.3f);
            if (shape == Element.Water)
            {
                Vfx.Drops(pos, color, bits, radius * 2.6f, radius * 6f, 0.24f);
                mark = new Color(0.2f, 0.45f, 0.6f, 0.2f);
                smoke = new Color(0.93f, 0.97f, 1f, 0.34f);
            }
            else if (shape == Element.Grass) Vfx.Leaves(pos, color, bits, radius * 2.4f, radius * 5.5f, 0.34f);
            else
            {
                Vfx.Burst(pos, color, bits, radius * 2.5f, radius * 6f, 0.1f, 0.24f, 0.25f, 0.5f);
                Vfx.Sparks(pos, hot, bits / 2, radius * 4f, radius * 9f);
            }
            Vfx.Stars(pos, Cream, 2 + Mathf.RoundToInt(radius), radius * 0.9f, 0.55f);
            Vfx.SmokePuff(pos, smoke, Mathf.Clamp(Mathf.RoundToInt(radius * 1.6f), 1, 4), radius * 0.55f, radius * 0.5f, 0.55f);
            if (radius >= 0.8f) Decal(pos, radius * 0.85f, mark, 1.6f);

            Juice.Shake(Mathf.Clamp(radius * 0.09f, 0.05f, 0.32f));
        }

        /// <summary>달아오른 안쪽 색. 불은 노랗게, 나머지는 희게</summary>
        static Color Hot(Color c) => c.r > c.b + 0.25f && c.r > c.g + 0.12f
            ? Color.Lerp(c, new Color(1f, 0.87f, 0.4f), 0.78f) : Color.Lerp(c, Color.white, 0.5f);

        /// <summary>터지는 그림만: 짙은 겉불, 제 색, 밝은 속불, 하얀 심지가 겹쳐 터진다</summary>
        public static void Burst(Vector2 pos, float radius, Color color, Element shape)
        {
            GameDatabase db = GameManager.Db;
            if (db == null) return;
            FxArt art = db.fx;
            Sprite[] outer = shape == Element.Water ? art.waterOuter : shape == Element.Grass ? art.grassOuter : art.burstOuter;
            Sprite[] inner = shape == Element.Water ? art.waterInner : shape == Element.Grass ? art.grassInner : art.burstInner;
            if (outer == null || outer.Length == 0) return;
            int order = radius > 1.5f ? OrderBigBurst : Gfx.OrderFx;
            float k = Gfx.ScaleForWidth(outer[0], radius * 2.15f), angle = Random.Range(0f, 360f), time = Mathf.Lerp(0.32f, 0.44f, radius / 3f);
            float spin = shape == Element.Water ? 0f : 70f;      // 불꽃과 잎은 휘돌며 퍼지고 물은 곧게 튄다
            Vector3 from = Vector3.one * k * 0.78f, to = Vector3.one * k * 1.05f;
            color.a = 1f;
            SpriteFx.Play(outer, pos, angle + 14f, from * 1.04f, to * 1.12f, Color.Lerp(color, UiColor.Outline, 0.12f), time * 1.05f, order, spin * 0.6f);
            SpriteFx.Play(outer, pos, angle, from, to, color, time, order + 1, spin);
            SpriteFx.Play(inner, pos, angle + 25f, from, to, Gfx.WithAlpha(Hot(color), 1f), time * 0.85f, order + 2, spin * 1.6f);
            if (shape == Element.Grass) return;
            float c = Gfx.ScaleForWidth(art.burstCore, Mathf.Min(radius * 1.3f, 2.2f));
            SpriteFx.Play(art.burstCore, pos, angle, Vector3.one * c, Vector3.one * c * 0.3f, Cream, Cream, time * 0.42f, order + 3, spin * 2f);
        }

        /// <summary>바닥에 튀는 작은 물 왕관. pos는 물이 닿은 바닥 지점</summary>
        public static void Crown(Vector2 pos, float width, float duration = 0.3f, int order = Gfx.OrderFx)
        {
            GameDatabase db = GameManager.Db;
            if (db == null || db.fx.splash == null || db.fx.splash.Length == 0) return;
            float k = Gfx.ScaleForWidth(db.fx.splash[0], width);
            Vector3 side = new Vector3(Random.value < 0.5f ? -k : k, k, 1f);
            SpriteFx.Play(db.fx.splash, pos + Vector2.up * width * 0.24f, 0f, side * 0.85f, side, Color.white, duration, order);
        }

        /// <summary>날아가는 불덩이 뒤에 남아 사그라드는 불꽃 자락</summary>
        public static void Tail(Vector2 pos, Vector2 dir, float width, bool blue, float duration, int order)
        {
            GameDatabase db = GameManager.Db;
            Sprite[] art = db == null ? null : blue ? db.fx.tailBlue : db.fx.tail;
            if (art == null || art.Length == 0) return;
            float k = Gfx.ScaleForWidth(art[0], width);
            Vector3 size = new Vector3(k, Random.value < 0.5f ? -k : k, 1f);
            SpriteFx.Play(art, pos - dir * width * 0.4f, Gfx.Angle(dir), size, size * 0.85f, Color.white, duration, order);
        }

        /// <summary>퍼져 나가는 고리 파동</summary>
        public static void Shockwave(Vector2 pos, float radius, Color color, float duration = 0.4f)
        {
            GameDatabase db = GameManager.Db;
            if (db == null) return;
            float k = Gfx.ScaleForWidth(db.ring, radius * 2f);
            SpriteFx.Play(db.ring, pos, 0f, Vector3.one * k * 0.2f, Vector3.one * k,
                color, Gfx.WithAlpha(color, 0f), duration, Gfx.OrderFx - 1);
        }

        /// <summary>작은 타격 번쩍임 (뾰족한 별)</summary>
        public static void Puff(Vector2 pos, float size, Color color, float duration = 0.16f)
        {
            GameDatabase db = GameManager.Db;
            if (db == null) return;
            Sprite star = db.fx.hit != null ? db.fx.hit : db.softCircle;
            float k = Gfx.ScaleForWidth(star, size);
            color.a = 1f;
            SpriteFx.Play(star, pos, Random.Range(0f, 360f), Vector3.one * k * 0.7f, Vector3.one * k * 0.25f, color, color, duration);
        }

        /// <summary>땅을 비추는 빛. 덤불·적·주인공 아래에 깔리므로 까만 몸이 뿌옇게 뜨지 않는다.</summary>
        public static void Glow(Vector2 pos, float diameter, Color color, float duration = 0.25f)
        {
            GameDatabase db = GameManager.Db;
            if (db == null) return;
            // 넓을수록 옅게 그려 바닥 그림이 남아 보이게 한다
            color.a *= Mathf.Clamp(3.4f / Mathf.Max(0.1f, diameter), 0.35f, 1f);
            float k = Gfx.ScaleForWidth(db.softCircle, diameter);
            SpriteFx.Play(db.softCircle, pos, 0f, Vector3.one * k * 0.7f, Vector3.one * k,
                color, Gfx.WithAlpha(color, 0f), duration, Gfx.OrderLight);
        }

        /// <summary>달아오른 채 갈라진 땅. 천천히 식으며 사라진다</summary>
        public static void Crater(Vector2 pos, float radius, bool blue, float duration)
        {
            GameDatabase db = GameManager.Db;
            Sprite art = db == null ? null : blue ? db.fx.craterBlue : db.fx.crater;
            if (art == null) return;
            float k = Gfx.ScaleForWidth(art, radius * 2f);
            SpriteFx.Play(art, pos, Random.Range(0f, 360f), Vector3.one * k * 0.8f, Vector3.one * k, Color.white, new Color(0.22f, 0.2f, 0.22f, 0f), duration, Gfx.OrderZone - 2);
        }

        /// <summary>바닥에 잠시 남는 자국 (그을음·물웅덩이)</summary>
        public static void Decal(Vector2 pos, float radius, Color color, float duration)
        {
            GameDatabase db = GameManager.Db;
            if (db == null) return;
            float k = Gfx.ScaleForWidth(db.softCircle, radius * 2f);
            SpriteFx.Play(db.softCircle, pos, 0f, Vector3.one * k * 0.9f, Vector3.one * k,
                color, Gfx.WithAlpha(color, 0f), duration, Gfx.OrderZone - 3);
        }
    }

    /// <summary>
    /// 파티클 이펙트. 파티클 시스템 7개(빛 입자 / 늘어나는 불꽃 줄기 / 연기 / 별 / 잎 / 물방울 / 돌조각)를 공유하고
    /// 필요한 곳에서 Emit만 호출한다. 프레임당 방출 수에 상한이 있어 적이 많아도 부담이 일정하다.
    /// </summary>
    public static class Vfx
    {
        const int MaxEmitPerFrame = 260;
        const int MaxHitsPerFrame = 10;
        const float GlowBlend = 10f;        // 빛을 섞는 방식. 땅이 밝아서 가산(1)은 하얗게 날아가므로 일반 혼합(10)을 쓴다
        const float SoftStatus = 0.45f;     // 보스에게 입히는 상태이상 색의 세기 (일반 적 대비)

        static bool materialsReady;
        static Material additive, flash, softFlash, burn, wet, seed, burnSoft, wetSoft, seedSoft, glowMat, smokeMat, starMat, leafMat, dropMat, rockMat;
        static Transform root;
        static ParticleSystem glow, streak, smoke, star, leaf, drop, rock;
        static ParticleSystem.EmitParams ep;
        static int frame, emitted, hits;

        /// <summary>빛 번짐 스프라이트 머티리얼 (셰이더가 없으면 일반 머티리얼)</summary>
        public static Material Additive { get { EnsureMaterials(); return additive; } }
        /// <summary>피격 번쩍임 머티리얼 (셰이더가 없으면 null)</summary>
        public static Material Flash { get { EnsureMaterials(); return flash; } }
        /// <summary>그림이 비치는 약한 번쩍임 (보스용)</summary>
        public static Material SoftFlash { get { EnsureMaterials(); return softFlash; } }
        /// <summary>상태이상(화상·젖음·씨앗)에 걸린 적 머티리얼 (셰이더가 없으면 null)</summary>
        public static Material Burn { get { EnsureMaterials(); return burn; } }
        public static Material Wet { get { EnsureMaterials(); return wet; } }
        public static Material Seed { get { EnsureMaterials(); return seed; } }
        /// <summary>보스용: 원래 그림이 알아보이도록 옅게 입히는 상태이상 색</summary>
        public static Material Soft(Material m) => ReferenceEquals(m, burn) ? burnSoft : ReferenceEquals(m, wet) ? wetSoft : ReferenceEquals(m, seed) ? seedSoft : m;

        static void EnsureMaterials()
        {
            if (materialsReady && additive != null) return;
            GameDatabase db = GameManager.Db;
            if (db == null) return;
            materialsReady = true;
            Shader fx = Resources.Load<Shader>("Shaders/EMFx");
            Shader fl = Resources.Load<Shader>("Shaders/EMFlash");
            bool fxOk = fx != null && fx.isSupported;
            Texture tex = db.softCircle != null ? db.softCircle.texture : null;

            additive = fxOk ? new Material(fx) : db.spriteMaterial;
            glowMat = fxOk ? new Material(fx) : new Material(db.spriteMaterial);
            smokeMat = fxOk ? new Material(fx) : new Material(db.spriteMaterial);
            if (fxOk)
            {
                additive.SetFloat("_DstBlend", GlowBlend);
                glowMat.SetFloat("_DstBlend", GlowBlend);
                smokeMat.SetFloat("_DstBlend", 10f);
                // 파티클은 정점 색을 쓰고, 스프라이트는 렌더러 색(unity_SpriteColor)을 쓴다
                additive.SetFloat("_UseSpriteColor", 1f);
                glowMat.SetFloat("_UseSpriteColor", 0f);
                smokeMat.SetFloat("_UseSpriteColor", 0f);
            }
            else
            {
                Debug.LogWarning("Vfx: 이펙트 셰이더(Resources/Shaders/EMFx)를 쓸 수 없어 일반 머티리얼로 대체합니다.");
            }
            // 튀는 조각과 연기는 가장자리가 또렷한 그림을 쓴다 (흐릿한 점은 화면을 뿌옇게 만든다)
            glowMat.mainTexture = db.fx.ember != null ? db.fx.ember.texture : tex;
            smokeMat.mainTexture = db.fx.puff != null ? db.fx.puff.texture : tex;
            starMat = new Material(glowMat) { mainTexture = db.fx.star != null ? db.fx.star.texture : tex };
            leafMat = new Material(glowMat) { mainTexture = db.fx.leaf != null ? db.fx.leaf.texture : tex };
            dropMat = new Material(glowMat) { mainTexture = db.fx.drop != null ? db.fx.drop.texture : tex };
            rockMat = new Material(glowMat) { mainTexture = db.fx.rock != null ? db.fx.rock.texture : tex };
            flash = fl != null && fl.isSupported ? new Material(fl) : null;
            softFlash = flash != null ? new Material(fl) : null;
            if (softFlash != null) softFlash.SetFloat("_Amount", 0.5f);
            Shader st = Resources.Load<Shader>("Shaders/EMBurn");
            bool stOk = st != null && st.isSupported;
            burn = stOk ? StatusMaterial(st, db.burnColor, 1f) : null;
            wet = stOk ? StatusMaterial(st, db.wetColor, 0f) : null;
            seed = stOk ? StatusMaterial(st, db.seedColor, 0f) : null;
            burnSoft = stOk ? StatusMaterial(st, Gfx.WithAlpha(db.burnColor, db.burnColor.a * SoftStatus), 1f) : null;
            wetSoft = stOk ? StatusMaterial(st, Gfx.WithAlpha(db.wetColor, db.wetColor.a * SoftStatus), 0f) : null;
            seedSoft = stOk ? StatusMaterial(st, Gfx.WithAlpha(db.seedColor, db.seedColor.a * SoftStatus), 0f) : null;
            if (!stOk) Debug.LogWarning("Vfx: 상태이상 셰이더(Resources/Shaders/EMBurn)를 쓸 수 없어 상태이상에 걸린 적의 색이 바뀌지 않습니다.");
        }

        static Material StatusMaterial(Shader shader, Color color, float fromTop)
        {
            var m = new Material(shader);
            m.SetColor("_BurnColor", color);
            m.SetFloat("_FromTop", fromTop);
            return m;
        }

        /// <summary>코드로 만든 메시(길)에 쓸 머티리얼. 정점 색을 곱하고 일반 알파로 섞는다.</summary>
        public static Material MeshMaterial(Texture texture)
        {
            EnsureMaterials();
            return new Material(smokeMat) { mainTexture = texture };
        }

        /// <summary>바닥·길을 스테이지의 시간대로 물들이는 머티리얼. 처음이면 만들고, 있으면 색만 바꾼다 (셰이더가 없으면 null로 둔다)</summary>
        public static void GradeGround(ref Material m, StageData stage, bool sprite)
        {
            if (m == null)
            {
                Shader shader = Resources.Load<Shader>("Shaders/EMGround");
                if (shader == null || !shader.isSupported) return;
                m = new Material(shader);
                m.SetFloat("_UseSpriteColor", sprite ? 1f : 0f);
            }
            m.SetVector("_GradeDark", stage.gradeDark);
            m.SetVector("_GradeLight", stage.gradeLight);
            m.SetFloat("_Grade", stage.grade);
        }

        static bool Ready()
        {
            if (root != null) return true;
            if (GameManager.Db == null) return false;
            EnsureMaterials();
            root = new GameObject("Vfx").transform;
            glow = Make("Glow", glowMat, Gfx.OrderFx + 2, false, false, 2.5f);
            streak = Make("Streak", glowMat, Gfx.OrderFx + 3, true, false, 4f);
            smoke = Make("Smoke", smokeMat, Gfx.OrderShadow - 1, false, true, 2f);   // 캐릭터 뒤에 깔려 까만 몸이 뿌옇게 뜨지 않는다
            leaf = Make("Leaf", leafMat, Gfx.OrderFx + 2, false, false, 2.2f, 0.12f, 0.55f);
            drop = Make("Drop", dropMat, Gfx.OrderFx + 2, false, false, 1.2f, 1.1f, 0.5f);
            rock = Make("Rock", rockMat, Gfx.OrderFx + 2, false, false, 0.5f, 2.2f, 0.7f);
            star = Make("Star", starMat, Gfx.OrderFx + 4, false, false, 3f);
            ParticleSystem.SizeOverLifetimeModule twinkle = star.sizeOverLifetime;   // 별은 확 커졌다가 사그라든다
            twinkle.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(new Keyframe(0f, 0.2f), new Keyframe(0.3f, 1f), new Keyframe(1f, 0f)));
            return true;
        }

        static ParticleSystem Make(string name, Material mat, int order, bool stretch, bool grow, float drag, float gravity = 0f, float endSize = 0.15f)
        {
            var go = new GameObject(name);
            go.transform.SetParent(root, false);
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);

            ParticleSystem.MainModule main = ps.main;
            main.loop = true;
            main.playOnAwake = false;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = 1500;
            main.startSpeed = 0f;
            main.gravityModifier = gravity;

            ParticleSystem.EmissionModule emission = ps.emission;
            emission.enabled = false;
            ParticleSystem.ShapeModule shape = ps.shape;
            shape.enabled = false;

            ParticleSystem.ColorOverLifetimeModule col = ps.colorOverLifetime;
            col.enabled = true;
            var gradient = new Gradient();
            gradient.SetKeys(
                new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                grow
                    ? new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.15f), new GradientAlphaKey(0f, 1f) }
                    : new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(1f, 0.8f), new GradientAlphaKey(0f, 1f) });
            col.color = new ParticleSystem.MinMaxGradient(gradient);

            ParticleSystem.SizeOverLifetimeModule size = ps.sizeOverLifetime;
            size.enabled = true;
            AnimationCurve curve = grow
                ? new AnimationCurve(new Keyframe(0f, 0.45f), new Keyframe(1f, 1.5f))
                : new AnimationCurve(new Keyframe(0f, 1f), new Keyframe(1f, endSize));
            size.size = new ParticleSystem.MinMaxCurve(1f, curve);

            ParticleSystem.LimitVelocityOverLifetimeModule limit = ps.limitVelocityOverLifetime;
            limit.enabled = true;
            limit.limit = 1000f;
            limit.dampen = 0f;
            limit.drag = drag;
            limit.multiplyDragByParticleSize = false;
            limit.multiplyDragByParticleVelocity = false;

            var renderer = go.GetComponent<ParticleSystemRenderer>();
            renderer.sharedMaterial = mat;
            renderer.sortingOrder = order;
            if (stretch)
            {
                renderer.renderMode = ParticleSystemRenderMode.Stretch;
                renderer.velocityScale = 0.07f;
                renderer.lengthScale = 1.4f;
            }
            ps.Play();
            return ps;
        }

        static void Emit(ParticleSystem ps, Vector2 pos, Vector2 vel, float size, float life, Color color, float angle = 0f, float spin = 0f)
        {
            if (Time.frameCount != frame) { frame = Time.frameCount; emitted = 0; hits = 0; }
            if (emitted >= MaxEmitPerFrame) return;
            emitted++;
            ep.position = pos;
            ep.velocity = vel;
            ep.startSize = size;
            ep.startLifetime = life;
            ep.startColor = color;
            ep.rotation = -angle;          // 파티클의 회전은 시계 방향이 양수
            ep.angularVelocity = spin;
            ps.Emit(ep, 1);
        }

        /// <summary>빛 입자 하나</summary>
        public static void Glow(Vector2 pos, Vector2 vel, float size, float life, Color color)
        {
            if (Ready()) Emit(glow, pos, vel, size, life, color);
        }

        /// <summary>속도 방향으로 늘어나는 불꽃 줄기 하나</summary>
        public static void Streak(Vector2 pos, Vector2 vel, float size, float life, Color color)
        {
            if (Ready()) Emit(streak, pos, vel, size, life, color);
        }

        /// <summary>연기 입자 하나 (일반 알파 혼합, 커지면서 사라진다)</summary>
        public static void Smoke(Vector2 pos, Vector2 vel, float size, float life, Color color)
        {
            if (Ready()) Emit(smoke, pos, vel, size, life, color);
        }

        /// <summary>잠깐 반짝이는 네 갈래 별 하나</summary>
        public static void Star(Vector2 pos, float size, float life, Color color)
        {
            if (Ready()) Emit(star, pos, Vector2.zero, size, life, color, Random.Range(-12f, 12f));
        }

        /// <summary>둘레에서 반짝이는 별 여럿</summary>
        public static void Stars(Vector2 pos, Color color, int count, float spread, float size)
        {
            if (!Ready()) return;
            for (int i = 0; i < count; i++)
                Star(pos + Random.insideUnitCircle * spread, size * Random.Range(0.6f, 1.15f), Random.Range(0.22f, 0.45f), color);
        }

        /// <summary>빙글빙글 돌며 떨어지는 잎 하나</summary>
        public static void Leaf(Vector2 pos, Vector2 vel, float size, float life, Color color)
        {
            if (Ready()) Emit(leaf, pos, vel, size, life, color, Random.Range(0f, 360f), Random.Range(-320f, 320f));
        }

        /// <summary>사방으로 흩날리는 잎. 밝고 짙은 잎이 섞인다</summary>
        public static void Leaves(Vector2 pos, Color color, int count, float speedMin, float speedMax, float size, float life = 0.7f)
        {
            if (!Ready()) return;
            Color light = Color.Lerp(color, new Color(0.93f, 0.97f, 0.62f), 0.45f), dark = Color.Lerp(color, UiColor.Outline, 0.3f);
            for (int i = 0; i < count; i++)
            {
                Vector2 dir = Gfx.Dir(Random.Range(0f, 360f));
                Leaf(pos + dir * 0.12f, dir * Random.Range(speedMin, speedMax), size * Random.Range(0.7f, 1.2f), life * Random.Range(0.7f, 1.25f),
                    i % 3 == 0 ? light : i % 3 == 1 ? color : dark);
            }
        }

        /// <summary>튀는 물방울 하나. 날아가는 쪽으로 머리를 두고 포물선으로 떨어진다</summary>
        public static void Drop(Vector2 pos, Vector2 vel, float size, float life, Color color)
        {
            if (Ready()) Emit(drop, pos, vel, size, life, color, Gfx.Angle(vel));
        }

        /// <summary>사방으로 튀는 물방울</summary>
        public static void Drops(Vector2 pos, Color color, int count, float speedMin, float speedMax, float size)
        {
            DropsCone(pos, Vector2.up, 180f, color, count, speedMin, speedMax, size);
        }

        /// <summary>한쪽으로 쏠려 튀는 물방울</summary>
        public static void DropsCone(Vector2 pos, Vector2 dir, float spreadDeg, Color color, int count, float speedMin, float speedMax, float size)
        {
            if (!Ready()) return;
            Color bright = Color.Lerp(color, Color.white, 0.6f);
            for (int i = 0; i < count; i++)
                Drop(pos, Gfx.Rotate(dir, Random.Range(-spreadDeg, spreadDeg)) * Random.Range(speedMin, speedMax),
                    size * Random.Range(0.65f, 1.2f), Random.Range(0.26f, 0.48f), i % 2 == 0 ? bright : color);
        }

        /// <summary>위로 튀어 올랐다가 떨어지는 돌조각</summary>
        public static void Rocks(Vector2 pos, Color color, int count, float speedMin, float speedMax, float size)
        {
            if (!Ready()) return;
            for (int i = 0; i < count; i++)
            {
                Vector2 dir = Gfx.Dir(Random.Range(15f, 165f));
                Emit(rock, pos + dir * 0.2f, dir * Random.Range(speedMin, speedMax), size * Random.Range(0.55f, 1.2f), Random.Range(0.5f, 0.85f), color,
                    Random.Range(0f, 360f), Random.Range(-540f, 540f));
            }
        }

        /// <summary>사방으로 튀는 빛 입자</summary>
        public static void Burst(Vector2 pos, Color color, int count, float speedMin, float speedMax,
            float sizeMin, float sizeMax, float lifeMin, float lifeMax)
        {
            if (!Ready()) return;
            for (int i = 0; i < count; i++)
            {
                Vector2 dir = Gfx.Dir(Random.Range(0f, 360f));
                Emit(glow, pos + dir * 0.1f, dir * Random.Range(speedMin, speedMax),
                    Random.Range(sizeMin, sizeMax), Random.Range(lifeMin, lifeMax), color);
            }
        }

        /// <summary>사방으로 튀는 불꽃 줄기</summary>
        public static void Sparks(Vector2 pos, Color color, int count, float speedMin, float speedMax)
        {
            if (!Ready()) return;
            for (int i = 0; i < count; i++)
            {
                Vector2 dir = Gfx.Dir(Random.Range(0f, 360f));
                Emit(streak, pos, dir * Random.Range(speedMin, speedMax), Random.Range(0.07f, 0.13f),
                    Random.Range(0.16f, 0.32f), color);
            }
        }

        /// <summary>한쪽 방향으로 쏠려 튀는 불꽃 줄기</summary>
        public static void SparksCone(Vector2 pos, Vector2 dir, float spreadDeg, Color color, int count, float speedMin, float speedMax)
        {
            if (!Ready()) return;
            for (int i = 0; i < count; i++)
            {
                Vector2 d = Gfx.Rotate(dir, Random.Range(-spreadDeg, spreadDeg));
                Emit(streak, pos, d * Random.Range(speedMin, speedMax), Random.Range(0.07f, 0.14f),
                    Random.Range(0.16f, 0.34f), color);
            }
        }

        public static void SmokePuff(Vector2 pos, Color color, int count, float spread, float size, float life)
        {
            if (!Ready()) return;
            for (int i = 0; i < count; i++)
            {
                Vector2 offset = Random.insideUnitCircle * spread;
                Emit(smoke, pos + offset, offset * 0.8f + Vector2.up * Random.Range(0.2f, 0.7f),
                    size * Random.Range(0.7f, 1.2f), life * Random.Range(0.75f, 1.25f), color);
            }
        }

        /// <summary>피격 불꽃. 프레임당 횟수 상한이 있어 광역기가 수십 마리를 쳐도 일정하다.</summary>
        public static void Hit(Vector2 pos, Element element)
        {
            if (!Ready()) return;
            if (Time.frameCount != frame) { frame = Time.frameCount; emitted = 0; hits = 0; }
            if (hits >= MaxHitsPerFrame) return;
            hits++;
            Color c = element == Element.Fire ? new Color(1f, 0.62f, 0.22f)
                : element == Element.Water ? new Color(0.42f, 0.78f, 0.9f)
                : element == Element.Grass ? new Color(0.6f, 0.82f, 0.34f) : Color.white;
            if (element == Element.Water)
            {
                // 물: 물 왕관이 튀고 물방울이 솟는다
                Fx.Crown(pos, 1.15f, 0.26f);
                DropsCone(pos, Vector2.up, 80f, c, 3, 3f, 6f, 0.18f);
                return;
            }
            Fx.Puff(pos, 1.15f, Color.Lerp(c, new Color(1f, 0.97f, 0.86f), 0.55f), 0.13f);
            if (element == Element.Grass) { Leaves(pos, new Color(0.45f, 0.7f, 0.3f), 3, 2.5f, 5.5f, 0.24f, 0.45f); return; }
            for (int i = 0; i < 3; i++)
            {
                Vector2 dir = Gfx.Dir(Random.Range(0f, 360f));
                Emit(streak, pos, dir * Random.Range(4f, 8.5f), Random.Range(0.06f, 0.1f), Random.Range(0.12f, 0.22f), c);
            }
            if (element == Element.Fire) Glow(pos, Vector2.up * Random.Range(1.5f, 3f), Random.Range(0.2f, 0.3f), 0.3f, c);
        }

        /// <summary>적 처치 연출: 그림자가 흩어지며 이끼 조각이 튄다</summary>
        public static void Death(Vector2 pos, float width)
        {
            if (!Ready()) return;
            int n = Mathf.Clamp(Mathf.RoundToInt(width * 5f), 4, 8);
            for (int i = 0; i < n; i++)
            {
                Vector2 dir = Gfx.Dir(Random.Range(0f, 360f));
                Emit(glow, pos + dir * (width * 0.2f), dir * Random.Range(2.2f, 5.5f), Random.Range(0.1f, 0.2f),
                    Random.Range(0.25f, 0.45f), i % 3 == 0 ? new Color(0.44f, 0.58f, 0.34f, 0.95f) : new Color(0.14f, 0.19f, 0.21f, 0.9f));
            }
            Emit(smoke, pos, Vector2.up * 0.4f, width * 0.62f, 0.4f, new Color(0.2f, 0.27f, 0.29f, 0.42f));
        }

        /// <summary>물 튀김: 물 왕관이 솟고 물방울이 흩어지며 물결 고리가 퍼진다</summary>
        public static void Splash(Vector2 pos, Color color, float scale = 1f)
        {
            if (!Ready()) return;
            Fx.Crown(pos, 1.35f * scale, 0.32f);
            DropsCone(pos, Vector2.up, 100f, color, 5, 2.6f * scale, 6f * scale, 0.2f * Mathf.Sqrt(scale));
            Fx.Shockwave(pos, 0.7f * scale, Gfx.WithAlpha(Color.Lerp(color, Color.white, 0.45f), 0.6f), 0.28f);
        }
    }

    /// <summary>
    /// 타격감 연출: 화면 흔들림과 히트스톱(아주 짧은 시간 정지).
    /// CameraFollow가 매 프레임 Tick을 호출한다.
    /// </summary>
    public static class Juice
    {
        const float MaxOffset = 0.34f;      // 흔들림 최대 폭 (월드 단위)
        const float StopScale = 0.05f;
        const float StopGap = 0.3f;         // 히트스톱 사이의 최소 간격

        /// <summary>테스트·접근성용: 끄면 흔들림과 히트스톱이 모두 꺼진다</summary>
        public static bool Enabled = true;

        static float trauma, stopTimer, nextStopTime, savedScale = 1f;
        static bool stopping;

        public static void Reset()
        {
            trauma = 0f;
            stopTimer = 0f;
            nextStopTime = 0f;
            stopping = false;
        }

        /// <summary>흔들림을 더한다 (0~1 누적, 실제 폭은 제곱에 비례해서 작은 값은 거의 안 보인다)</summary>
        public static void Shake(float amount)
        {
            if (Enabled && GameSettings.Shake) trauma = Mathf.Min(1f, trauma + amount);
        }

        /// <summary>큰 타격 순간 아주 잠깐 시간을 늦춘다</summary>
        public static void HitStop(float seconds)
        {
            GameManager gm = GameManager.I;
            if (!Enabled || gm == null || gm.State != GameState.Playing) return;
            if (!stopping)
            {
                if (Time.unscaledTime < nextStopTime || Time.timeScale <= 0f) return;
                savedScale = Time.timeScale;
                stopping = true;
                Time.timeScale = savedScale * StopScale;
            }
            stopTimer = Mathf.Max(stopTimer, Mathf.Min(seconds, 0.15f));
        }

        /// <returns>이번 프레임의 카메라 흔들림 오프셋</returns>
        public static Vector2 Tick(float unscaledDt)
        {
            if (stopping)
            {
                GameManager gm = GameManager.I;
                if (gm == null || gm.State != GameState.Playing)
                {
                    // 레벨업·결과 화면이 시간을 직접 관리하므로 손대지 않고 물러난다
                    stopping = false;
                    stopTimer = 0f;
                }
                else
                {
                    stopTimer -= unscaledDt;
                    if (stopTimer <= 0f)
                    {
                        stopping = false;
                        Time.timeScale = savedScale;
                        nextStopTime = Time.unscaledTime + StopGap;
                    }
                }
            }

            trauma = Mathf.Max(0f, trauma - unscaledDt * 2.4f);
            if (trauma <= 0f) return Vector2.zero;
            float s = trauma * trauma * MaxOffset;
            float t = Time.unscaledTime * 42f;
            return new Vector2((Mathf.PerlinNoise(t, 0.3f) - 0.5f) * 2f * s, (Mathf.PerlinNoise(0.7f, t) - 0.5f) * 2f * s);
        }
    }
}
