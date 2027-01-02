using UnityEngine;
using UnityEngine.UI;

namespace ElementMage
{
    /// <summary>창이 뜰 때 화면을 덮는 안개 숲. 단색 덮개 위에 깔리고, 덮개의 투명도를 그대로 따라간다.</summary>
    public class Mist : MonoBehaviour
    {
        static Sprite sprite;

        Image image, cover;
        float strength;

        /// <param name="cover">화면을 덮는 단색 그림. 이 그림 바로 위(내용 아래)에 깔린다</param>
        /// <param name="amount">안개 숲이 보이는 정도 (1 = 단색 덮개를 완전히 대신한다)</param>
        public static void Add(Image cover, float amount)
        {
            if (sprite == null) sprite = Resources.Load<Sprite>("Air/mist");
            if (sprite == null) return;
            Image image = UIFactory.Image("Mist", cover.transform, sprite, Color.clear);
            // 어느 화면비에서도 빈 곳이 없게 채우고, 천천히 흔들려도 가장자리가 보이지 않게 조금 크게 둔다
            var fit = image.gameObject.AddComponent<AspectRatioFitter>();
            fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
            fit.aspectRatio = sprite.rect.width / sprite.rect.height;
            image.rectTransform.SetAsFirstSibling();
            var mist = image.gameObject.AddComponent<Mist>();
            mist.image = image;
            mist.cover = cover;
            mist.strength = amount;
            mist.LateUpdate();
        }

        void LateUpdate()
        {
            if (cover == null) return;
            image.color = new Color(1f, 1f, 1f, cover.color.a * strength);
            float s = 1.06f + 0.02f * Mathf.Sin(Time.unscaledTime * 0.35f);
            image.rectTransform.localScale = new Vector3(s, s, 1f);
        }
    }
}
