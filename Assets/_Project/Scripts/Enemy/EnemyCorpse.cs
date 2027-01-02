using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 적이 죽을 때 사망 모션만 보여 주는 잔상. 판정·보상은 Enemy.Kill에서 이미 끝났다.
    /// Die 클립이 끝나면 스스로 사라지므로 클립 길이를 바꿔도 코드를 고칠 필요가 없다.
    /// </summary>
    public class EnemyCorpse : Pooled
    {
        const float MaxLifetime = 4f;

        SpriteRig rig;
        Color tint;
        bool boss;
        float age, width, burst;

        protected override void OnCreated()
        {
            rig = new SpriteRig(transform, Gfx.OrderEnemy - 1);
        }

        public static void Spawn(EnemyData data, Sprite sprite, Element element, Vector2 pos, float width, bool facingLeft)
        {
            if (data.animator == null && data.rig == null) return;
            EnemyCorpse c = Pool<EnemyCorpse>.Get();
            c.transform.position = pos;
            c.age = 0f;
            c.boss = data.isBoss;
            c.width = width;
            c.tint = data.tint;
            c.burst = 0.1f;
            if (data.rig != null) c.rig.Setup(data.rig, element, width);
            else c.rig.Setup(sprite, width, data.animator);
            c.rig.SetFacing(facingLeft);
            c.rig.SetColor(data.tint);
            c.rig.Animator.cullingMode = data.isBoss ? AnimatorCullingMode.AlwaysAnimate : AnimatorCullingMode.CullUpdateTransforms;
            c.rig.Animator.updateMode = AnimatorUpdateMode.Normal;
            // 보스는 멈춘 스킬 이펙트에 가려지지 않게 앞으로 꺼낸다
            c.rig.SetOrder(data.isBoss ? Gfx.OrderFx + 5 : Gfx.OrderEnemy - 1);
            c.rig.Play(SpriteRig.DieState, 0f);
        }

        void Update()
        {
            age += Time.deltaTime;
            if (boss) Crumble();
            AnimatorStateInfo info = rig.Animator.GetCurrentAnimatorStateInfo(0);
            if (info.shortNameHash == SpriteRig.DieState)
            {
                // 그림자 몸이 안개 속으로 흩어지듯 옅어진다
                float t = Mathf.Clamp01(info.normalizedTime);
                float fade = boss ? Mathf.Clamp01((t - 0.72f) / 0.28f) : Mathf.Clamp01((t - 0.35f) / 0.5f);
                rig.SetShadow(boss ? 1f - fade : 1f - t);
                rig.SetColor(Gfx.WithAlpha(tint, tint.a * (1f - fade)));
            }
            bool done = info.shortNameHash == SpriteRig.DieState && info.normalizedTime >= 1f;
            if (!done && age <= MaxLifetime) return;
            if (boss) Scatter();
            Release();
        }

        Vector2 Middle => (Vector2)transform.position + new Vector2(0f, rig.FootY * 0.25f);

        /// <summary>쓰러지는 동안 몸 여기저기가 터져 나간다. 뒤로 갈수록 잦아진다</summary>
        void Crumble()
        {
            burst -= Time.deltaTime;
            if (burst > 0f || age > 1.6f) return;
            burst = Mathf.Lerp(0.2f, 0.09f, age / 1.6f);
            Vector2 at = Middle + Random.insideUnitCircle * width * 0.3f;
            Fx.Puff(at, width * Random.Range(0.3f, 0.5f), new Color(1f, 0.95f, 0.8f));
            Vfx.Burst(at, new Color(0.33f, 0.36f, 0.36f), 5, 3f, 8f, 0.1f, 0.22f, 0.3f, 0.6f);
            Vfx.SmokePuff(at, Gfx.SmokeColor(0.4f), 2, 0.4f, 0.9f, 0.6f);
            Juice.Shake(0.13f);
            Sound.Play(Sfx.Pop, Random.Range(0.6f, 0.8f));
        }

        void Scatter()
        {
            Fx.Shockwave(Middle, width * 0.9f, new Color(1f, 0.95f, 0.8f, 0.9f), 0.5f);
            Fx.Puff(Middle, width * 1.1f, new Color(1f, 0.97f, 0.86f));
            Vfx.Death(Middle, width);
            Vfx.Stars(Middle, new Color(1f, 0.9f, 0.6f), 9, width * 0.4f, 0.5f);
            Juice.Shake(0.5f);
        }
    }
}
