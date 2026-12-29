using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 바닥 장식(풀·꽃·돌 등). 충돌이 없는 그림일 뿐이다.
    /// 월드를 칸으로 나누고 칸 좌표로 종류·위치를 정하므로, 멀리 갔다 돌아와도 같은 자리에 같은 장식이 있다.
    /// 화면 주변 칸 수만큼만 렌더러를 만들어 돌려쓴다.
    /// </summary>
    public class GroundProps : MonoBehaviour
    {
        const float Cell = 3.4f;
        const float Chance = 0.34f;         // 칸에 장식이 놓일 확률 (바닥 그림에도 풀·돌이 있어 드문드문 놓는다)

        GameManager gm;
        Sprite[] sprites;
        SpriteRenderer[] pool;
        int cols, rows, baseX, baseY;
        bool dirty;

        public void Init(GameManager manager) => gm = manager;

        public void SetStage(StageData stage)
        {
            sprites = stage.props;
            dirty = true;
        }

        void LateUpdate()
        {
            if (gm == null || gm.Cam == null) return;
            Vector2 half = Gfx.ViewHalfExtents;
            int needCols = Mathf.CeilToInt(half.x * 2f / Cell) + 3, needRows = Mathf.CeilToInt(half.y * 2f / Cell) + 3;
            if (pool == null || needCols != cols || needRows != rows) Resize(needCols, needRows);

            Vector3 cam = gm.Cam.transform.position;
            int x = Mathf.FloorToInt(cam.x / Cell) - cols / 2, y = Mathf.FloorToInt(cam.y / Cell) - rows / 2;
            if (!dirty && x == baseX && y == baseY) return;
            baseX = x;
            baseY = y;
            dirty = false;
            for (int j = 0; j < rows; j++)
            for (int i = 0; i < cols; i++)
                Fill(pool[j * cols + i], baseX + i, baseY + j);
        }

        void Resize(int newCols, int newRows)
        {
            if (pool != null)
                for (int i = 0; i < pool.Length; i++) Destroy(pool[i].gameObject);
            cols = newCols;
            rows = newRows;
            pool = new SpriteRenderer[cols * rows];
            for (int i = 0; i < pool.Length; i++)
                pool[i] = Gfx.NewSprite("Prop", transform, null, Gfx.OrderGround + 1, Color.white);
            dirty = true;
        }

        void Fill(SpriteRenderer sr, int cx, int cy)
        {
            uint h = Hash(cx, cy);
            bool on = sprites != null && sprites.Length > 0 && Next(ref h) < Chance;
            sr.enabled = on;
            if (!on) return;
            Sprite s = sprites[Mathf.Min(sprites.Length - 1, (int)(Next(ref h) * sprites.Length))];
            sr.sprite = s;
            sr.flipX = Next(ref h) < 0.5f;
            sr.transform.position = new Vector3((cx + 0.15f + 0.7f * Next(ref h)) * Cell, (cy + 0.15f + 0.7f * Next(ref h)) * Cell, 0f);
            float k = 0.85f + 0.3f * Next(ref h);
            sr.transform.localScale = new Vector3(k, k, 1f);
        }

        static uint Hash(int x, int y)
        {
            unchecked
            {
                uint h = (uint)x * 374761393u + (uint)y * 668265263u + 1274126177u;
                h = (h ^ (h >> 13)) * 1274126177u;
                return h ^ (h >> 16);
            }
        }

        /// <returns>0 이상 1 미만의 다음 난수</returns>
        static float Next(ref uint h)
        {
            unchecked { h = h * 1664525u + 1013904223u; }
            return (h >> 8) / 16777216f;
        }
    }
}
