using UnityEngine;

namespace ElementMage
{
    // 저장 데이터와 에셋이 정수 값으로 기억하므로 새 항목은 항상 끝에 추가한다
    public enum Element { None, Fire, Water, Grass }

    public enum SkillKind { Normal, Ultimate }

    public enum SkillId
    {
        Fireball, FlameSword, FlameRing, Meteor,
        WaterSwarm, WaterJet, Torrent, Rain,
        FirePillar, AbyssVortex,
        VineChain, Bramble, Flytrap, ThornShield, WorldTree
    }

    public enum PassiveType { Area, Damage, Cooldown, MoveSpeed }

    public enum GameState { ElementSelect, Playing, LevelUp, Victory, Defeat }

    /// <summary>원소별 이름·색·문장·궁극기·반응 이름을 한곳에서 꺼내 쓴다</summary>
    public static class ElementInfo
    {
        /// <summary>선택할 수 있는 원소 (로비 슬롯을 누를 때 이 순서로 바뀐다)</summary>
        public static readonly Element[] Playable = { Element.Fire, Element.Water, Element.Grass };

        public static bool IsPlayable(Element e) => e == Element.Fire || e == Element.Water || e == Element.Grass;

        public static Element Next(Element e)
        {
            for (int i = 0; i < Playable.Length; i++)
                if (Playable[i] == e) return Playable[(i + 1) % Playable.Length];
            return Playable[0];
        }

        public static string Name(Element e)
        {
            switch (e)
            {
                case Element.Fire: return "불";
                case Element.Water: return "물";
                case Element.Grass: return "풀";
                default: return "무";
            }
        }

        public static Color ColorOf(GameDatabase db, Element e)
        {
            switch (e)
            {
                case Element.Fire: return db.fireColor;
                case Element.Water: return db.waterColor;
                case Element.Grass: return db.grassColor;
                default: return Color.white;
            }
        }

        public static Sprite Emblem(GameDatabase db, Element e)
        {
            switch (e)
            {
                case Element.Water: return db.waterEmblem;
                case Element.Grass: return db.grassEmblem;
                default: return db.fireEmblem;
            }
        }

        /// <summary>같은 원소 2개일 때 등장하는 궁극기 이름</summary>
        public static string UltimateName(Element e)
        {
            switch (e)
            {
                case Element.Fire: return "화염 기둥";
                case Element.Water: return "심해 소용돌이";
                case Element.Grass: return "세계수";
                default: return "";
            }
        }

        /// <summary>서로 다른 원소 2개일 때의 원소 반응 이름</summary>
        public static string ReactionName(Element a, Element b)
        {
            bool fire = a == Element.Fire || b == Element.Fire;
            bool water = a == Element.Water || b == Element.Water;
            bool grass = a == Element.Grass || b == Element.Grass;
            if (fire && water) return "증발 폭발";
            if (grass && fire) return "산불";
            if (grass && water) return "개화";
            return "";
        }

        /// <summary>로비에 보여 줄 조합 이름과 설명</summary>
        public static void Describe(Element a, Element b, out string combo, out string detail)
        {
            if (a != b)
            {
                // 표시 순서를 고정한다 (불 → 물 → 풀)
                Element first = a < b ? a : b, second = a < b ? b : a;
                combo = Name(first) + " + " + Name(second);
                detail = "양쪽 일반기 8개 · 원소 반응 '" + ReactionName(a, b) + "'";
            }
            else
            {
                combo = Name(a) + " + " + Name(a);
                detail = Name(a) + " 일반기 4개 · 궁극기 '" + UltimateName(a) + "'";
            }
        }
    }
}
