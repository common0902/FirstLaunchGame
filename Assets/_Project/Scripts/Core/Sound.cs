using System;
using System.Collections.Generic;
using UnityEngine;

namespace ElementMage
{
    /// <summary>효과음 종류. 저장된 번호가 바뀌지 않도록 새 항목은 맨 끝에 추가한다.</summary>
    public enum Sfx
    {
        None, Tap, Start, LevelUp, Pick, Rare, Xp, XpBig, Magnet, Hit, Pop, Hurt, Heal,
        Fire, Water, Grass, Ultimate, Reaction, Block, BossWarn, BossDie, Win, Lose,
        BossSlam, BossRoar
    }

    /// <summary>효과음 하나의 파일과 재생 설정 (GameDatabase의 '소리'에서 조정)</summary>
    [Serializable]
    public class SoundEntry
    {
        public Sfx id;
        public AudioClip clip;
        [Range(0f, 1f)] public float volume = 0.5f;
        [Tooltip("같은 소리가 다시 나기까지의 최소 간격(초). 적이 많아도 소리가 뭉개지지 않게 한다")]
        public float interval = 0.05f;
        [Tooltip("재생할 때마다 음높이를 이만큼 무작위로 바꾼다")]
        [Range(0f, 0.3f)] public float pitchJitter = 0.04f;
    }

    /// <summary>플레이어가 고른 설정. 자주 읽히므로 PlayerPrefs 값을 한 번만 읽어 기억해 둔다.</summary>
    public static class GameSettings
    {
        const string Prefix = "EM_Set_";
        static bool loaded, music, sound, shake, numbers;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => loaded = false;

        static void Load()
        {
            if (loaded) return;
            loaded = true;
            music = PlayerPrefs.GetInt(Prefix + "Music", 1) != 0;
            sound = PlayerPrefs.GetInt(Prefix + "Sound", 1) != 0;
            shake = PlayerPrefs.GetInt(Prefix + "Shake", 1) != 0;
            numbers = PlayerPrefs.GetInt(Prefix + "Numbers", 1) != 0;
        }

        static void Save(string key, bool value)
        {
            PlayerPrefs.SetInt(Prefix + key, value ? 1 : 0);
            PlayerPrefs.Save();
        }

        public static bool Music { get { Load(); return music; } set { Load(); music = value; Save("Music", value); } }
        public static bool Sound { get { Load(); return sound; } set { Load(); sound = value; Save("Sound", value); } }
        /// <summary>화면 흔들림</summary>
        public static bool Shake { get { Load(); return shake; } set { Load(); shake = value; Save("Shake", value); } }
        /// <summary>피해 숫자 표시</summary>
        public static bool Numbers { get { Load(); return numbers; } set { Load(); numbers = value; Save("Numbers", value); } }
    }

    /// <summary>
    /// 효과음과 배경음악 창구. 씬을 다시 불러와도 음악이 끊기지 않도록 재생기 하나를 계속 유지한다.
    /// 시간이 멈춘 상태(레벨업·일시정지)에서도 소리는 정상 속도로 난다.
    /// </summary>
    public static class Sound
    {
        static SoundPlayer player;
        static float lastXp = -10f;
        static int xpStep;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            player = null;
            lastXp = -10f;
        }

        static SoundPlayer Player
        {
            get
            {
                if (player != null) return player;
                GameDatabase db = GameManager.Db;
                if (db == null) return null;
                var go = new GameObject("Sound");
                UnityEngine.Object.DontDestroyOnLoad(go);
                player = go.AddComponent<SoundPlayer>();
                player.Init(db);
                return player;
            }
        }

        public static void Play(Sfx id, float pitch = 1f)
        {
            if (id == Sfx.None || !GameSettings.Sound) return;
            SoundPlayer p = Player;
            if (p != null) p.PlayEffect(id, pitch);
        }

        /// <summary>경험치를 연달아 주우면 음이 한 단계씩 올라간다</summary>
        public static void PlayXp()
        {
            float now = Time.unscaledTime;
            if (now - lastXp < 0.045f) return;
            xpStep = now - lastXp < 0.5f ? Mathf.Min(xpStep + 1, 14) : 0;
            lastXp = now;
            Play(Sfx.Xp, Mathf.Pow(2f, xpStep / 12f));
        }

        /// <summary>스킬을 쓸 때 원소에 맞는 소리</summary>
        public static void PlayCast(SkillData data)
        {
            if (data.kind == SkillKind.Ultimate) { Play(Sfx.Ultimate); return; }
            Play(data.element == Element.Water ? Sfx.Water : data.element == Element.Grass ? Sfx.Grass : Sfx.Fire);
        }

        /// <summary>배경음악을 부드럽게 바꾼다. 같은 곡이면 그대로 이어진다.</summary>
        public static void Music(AudioClip clip)
        {
            SoundPlayer p = Player;
            if (p != null) p.PlayMusic(clip);
        }

        /// <summary>일시정지·결과 화면에서 음악을 작게 줄인다</summary>
        public static void Duck(bool on)
        {
            SoundPlayer p = Player;
            if (p != null) p.Ducked = on;
        }
    }

    /// <summary>실제 재생기. AudioSource를 정해진 수만 만들어 돌려쓴다.</summary>
    public class SoundPlayer : MonoBehaviour
    {
        const int Voices = 14;
        const float FadeTime = 0.9f, DuckLevel = 0.35f;

        public bool Ducked;

        GameDatabase db;
        readonly Dictionary<Sfx, SoundEntry> entries = new Dictionary<Sfx, SoundEntry>();
        readonly Dictionary<Sfx, float> nextTime = new Dictionary<Sfx, float>();
        readonly AudioSource[] voices = new AudioSource[Voices];
        readonly AudioSource[] music = new AudioSource[2];
        int current, cursor;
        float duck = 1f;

        /// <summary>지금 흐르는 곡 (없으면 null)</summary>
        public AudioClip CurrentMusic => music[current] != null ? music[current].clip : null;

        public void Init(GameDatabase database)
        {
            db = database;
            foreach (SoundEntry e in db.sounds)
                if (e != null && e.clip != null) entries[e.id] = e;
            for (int i = 0; i < Voices; i++) voices[i] = Make(false);
            for (int i = 0; i < music.Length; i++) music[i] = Make(true);
        }

        AudioSource Make(bool loop)
        {
            var source = gameObject.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.loop = loop;
            source.spatialBlend = 0f;
            source.volume = 0f;
            source.priority = loop ? 0 : 128;
            return source;
        }

        public void PlayEffect(Sfx id, float pitch)
        {
            if (!entries.TryGetValue(id, out SoundEntry e)) return;
            float now = Time.unscaledTime;
            if (nextTime.TryGetValue(id, out float t) && now < t) return;
            nextTime[id] = now + e.interval;
            for (int i = 0; i < Voices; i++)
            {
                AudioSource v = voices[(cursor + i) % Voices];
                if (v.isPlaying) continue;
                cursor = (cursor + i + 1) % Voices;
                v.clip = e.clip;
                v.volume = e.volume;
                v.pitch = pitch * (1f + UnityEngine.Random.Range(-e.pitchJitter, e.pitchJitter));
                v.Play();
                return;
            }
        }

        public void PlayMusic(AudioClip clip)
        {
            if (music[current].clip == clip) return;
            current = 1 - current;
            music[current].clip = clip;
            music[current].volume = 0f;
            if (clip != null) music[current].Play();
        }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            duck = Mathf.MoveTowards(duck, Ducked ? DuckLevel : 1f, dt * 2.5f);
            for (int i = 0; i < music.Length; i++)
            {
                AudioSource m = music[i];
                if (m.clip == null) continue;
                bool on = i == current && GameSettings.Music;
                float goal = on ? db.musicVolume * duck : 0f;
                m.volume = Mathf.MoveTowards(m.volume, goal, dt * Mathf.Max(0.1f, db.musicVolume) * (duck < 1f && on ? 2.5f : 1f / FadeTime));
                if (on && !m.isPlaying) m.Play();
                else if (!on && m.volume <= 0f && m.isPlaying)
                {
                    // 꺼진 곡은 멈춰서 휴대폰 부담을 줄인다. 설정에서 다시 켜면 처음부터 흐른다
                    m.Stop();
                    if (i != current) m.clip = null;
                }
            }
        }
    }
}
