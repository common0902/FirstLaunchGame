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
        float age;

        protected override void OnCreated()
        {
            rig = new SpriteRig(transform, Gfx.OrderEnemy - 1);
        }

        public static void Spawn(EnemyData data, Sprite sprite, Vector2 pos, float width, bool facingLeft)
        {
            if (data.animator == null) return;
            EnemyCorpse c = Pool<EnemyCorpse>.Get();
            c.transform.position = pos;
            c.age = 0f;
            c.rig.Setup(sprite, width, data.animator);
            c.rig.SetFacing(facingLeft);
            c.rig.Renderer.color = data.tint;
            // 보스가 죽으면 곧바로 결과 화면이 떠 시간이 멈추므로 실제 시간으로 재생한다
            c.rig.Animator.updateMode = data.isBoss ? AnimatorUpdateMode.UnscaledTime : AnimatorUpdateMode.Normal;
            // 보스는 멈춘 스킬 이펙트에 가려지지 않게 앞으로 꺼낸다
            c.rig.Renderer.sortingOrder = data.isBoss ? Gfx.OrderFx + 5 : Gfx.OrderEnemy - 1;
            c.rig.Play(SpriteRig.DieState, 0f);
        }

        void Update()
        {
            age += Time.unscaledDeltaTime;
            AnimatorStateInfo info = rig.Animator.GetCurrentAnimatorStateInfo(0);
            if (info.shortNameHash == SpriteRig.DieState)
            {
                // 그림자 몸이 안개 속으로 흩어지듯 옅어진다
                float t = Mathf.Clamp01(info.normalizedTime);
                rig.SetShadow(1f - t);
                rig.Renderer.color = Gfx.WithAlpha(rig.Renderer.color, 1f - Mathf.Clamp01((t - 0.35f) / 0.5f));
            }
            bool done = info.shortNameHash == SpriteRig.DieState && info.normalizedTime >= 1f;
            if (done || (age > MaxLifetime && Time.timeScale > 0f)) Release();
        }
    }
}
