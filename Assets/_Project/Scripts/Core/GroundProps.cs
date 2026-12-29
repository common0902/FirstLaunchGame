using UnityEngine;

namespace ElementMage
{
    /// <summary>
    /// 바닥 장식(덤불·바위·기둥 등). 충돌이 없는 그림일 뿐이다.
    /// 고르게 흩뿌리지 않고 무리 지어 두어 덤불숲과 빈터가 번갈아 나온다. 길 위와 시작 자리는 비운다.
    /// 월드를 칸으로 나누고 칸 좌표로 종류·위치를 정하므로, 멀리 갔다 돌아와도 같은 자리에 같은 장식이 있다.
    /// 화면 주변 칸 수만큼만 렌더러를 만들어 돌려쓴다.
    /// </summary>
    public class GroundProps : MonoBehaviour
    {
        const float Cell = 3.9f;
        const float ThickChance = 0.85f, ThinChance = 0.2f;   // 덤불숲과 빈터에서 칸에 장식이 놓일 확률
        const float ClearStart = 3.4f;      // 시작 자리 주변은 비워 둔다

        GameManager gm;
        Sprite[] sprites, pathSprites;
        bool hasPath;
        SpriteRenderer[] pool;
        int cols, rows, baseX, baseY;
        bool dirty;

        public void Init(GameManager manager) => gm = manager;

        public void SetStage(StageData stage)
        {
            sprites = stage.props;
            pathSprites = stage.pathProps;
            hasPath = stage.path != null;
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
                pool[i] = Gfx.NewSprite("Prop", transform, null, Gfx.OrderGround + 3, Color.white);
            dirty = true;
        }

        void Fill(SpriteRenderer sr, int cx, int cy)
        {
            uint h = Hash(cx, cy);
            float roll = Next(ref h), pick = Next(ref h), flip = Next(ref h), k = 0.88f + 0.26f * Next(ref h);
            Vector2 pos = new Vector2((cx + 0.12f + 0.76f * Next(ref h)) * Cell, (cy + 0.12f + 0.76f * Next(ref h)) * Cell);
            float thick = Mathf.PerlinNoise(cx * 0.41f + 53.7f, cy * 0.36f + 91.3f);
            Sprite s = null;
            if (hasPath && pathSprites != null && pathSprites.Length > 0 && roll > 0.72f)
            {
                // 길이 이 칸을 지나면 길 위에 놓는다 (연잎)
                float x = GroundPath.NearestX(pos) + (flip - 0.5f) * 0.9f;
                if (Mathf.FloorToInt(x / Cell) == cx)
                {
                    pos.x = x;
                    s = pathSprites[Index(pick, pathSprites.Length)];
                }
            }
            else if (sprites != null && sprites.Length > 0 && roll < Mathf.Lerp(ThinChance, ThickChance, Mathf.InverseLerp(0.36f, 0.58f, thick)))
            {
                s = sprites[Index(pick, sprites.Length)];
                if (hasPath)
                {
                    // 길에 걸치면 길가로 밀어낸다. 덤불이 길을 따라 늘어서게 된다
                    float center = GroundPath.NearestX(pos), side = pos.x < center ? -1f : 1f;
                    float need = GroundPath.HalfRoad + s.bounds.extents.x * k * 0.85f;
                    if (Mathf.Abs(pos.x - center) < need) pos.x = center + side * need;
                }
                if (pos.sqrMagnitude < ClearStart * ClearStart) s = null;
            }
            sr.enabled = s != null;
            if (s == null) return;
            sr.sprite = s;
            sr.flipX = flip < 0.5f;
            sr.transform.position = pos;
            sr.transform.localScale = new Vector3(k, k, 1f);
        }

        static int Index(float roll, int count) => Mathf.Min(count - 1, (int)(roll * count));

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
