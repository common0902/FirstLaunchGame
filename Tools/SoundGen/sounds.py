"""원소 마법사 소리 합성기. 외부 음원 없이 numpy로 만든다 (저작권 문제 없음).
실행: python sounds.py <출력 폴더>   효과음 = 44.1kHz, 음악 = 32kHz, 모두 모노 16비트 WAV.
음악은 끝난 소리의 꼬리를 앞쪽에 겹쳐 넣어 이음매 없이 반복된다."""
import sys, os, wave
import numpy as np
rng = np.random.default_rng(7)
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)

def save(name, x, sr, peak=None, rms=None):
    x = np.asarray(x, float); x = x - x.mean()
    if name.startswith("sfx"): n = min(len(x)//3, int(.03*sr)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n)   # 끝이 딱 끊기며 튀는 소리 방지
    if rms: x = np.tanh(x * (10 ** (rms / 20) / np.sqrt(np.mean(x ** 2))) * 1.0)
    p = np.abs(x).max()
    if peak and (not rms or p > peak): x = x * peak / p
    with wave.open(f"{OUT}/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes())

def T(d, sr): return np.arange(int(d * sr)) / sr
def fft_shape(x, sr, f):
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(X * f(q), len(x))
def low(x, sr, fc, n=2): return fft_shape(x, sr, lambda q: 1 / (1 + (q / fc) ** (2 * n)) ** .5)
def high(x, sr, fc, n=2): return fft_shape(x, sr, lambda q: 1 / (1 + (fc / np.maximum(q, 1e-3)) ** (2 * n)) ** .5)
def band(x, sr, a, b, n=2): return low(high(x, sr, a, n), sr, b, n)
def noise(n): return rng.standard_normal(n)
def env(t, a, d): return np.minimum(t / max(a, 1e-4), 1) * np.exp(-np.maximum(t - a, 0) / d)
def sweep(t, f0, f1, k):                       # f0에서 f1로 지수적으로 다가가는 음
    f = f1 + (f0 - f1) * np.exp(-t / k); return np.sin(2 * np.pi * np.cumsum(f) * (t[1] - t[0]))
def fade(x, sr, out=.01):
    n = int(out * sr); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x
def pad(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
def mix(*xs):
    n = max(len(x) for x in xs); return sum(pad(x, n) for x in xs)
def at(x, d, sr): return np.concatenate([np.zeros(int(d * sr)), x])
def hz(m): return 440 * 2 ** ((m - 69) / 12)
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def m(s):                                      # "A#4" → midi
    k = NOTE[s[0]]; i = 1
    if s[i] in "#b": k += 1 if s[i] == "#" else -1; i += 1
    return 12 * (int(s[i:]) + 1) + k

# ---------------------------------------------------------------- 악기
def marimba(f, d, sr):
    t = T(d, sr); return np.sin(2*np.pi*f*t)*np.exp(-t*5.5) + .32*np.sin(2*np.pi*f*3.98*t)*np.exp(-t*20) + .1*np.sin(2*np.pi*f*9.6*t)*np.exp(-t*45)
def bell(f, d, sr):
    t = T(d, sr); return np.minimum(t/.004, 1)*(np.sin(2*np.pi*f*t)*np.exp(-t*3.2) + .4*np.sin(2*np.pi*f*2.0*t)*np.exp(-t*5) + .16*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*9))
def pluck(f, d, sr):
    t = T(d, sr); x = np.zeros_like(t)
    for k in range(1, 9):
        if f*k < sr*.45: x += np.sin(2*np.pi*f*k*t)/k*np.exp(-t*(3+2.6*k))
    return x*np.minimum(t/.002, 1)
def tri(f, d, sr, a=.006, r=.05):
    t = T(d, sr); x = sum((-1)**i*np.sin(2*np.pi*f*(2*i+1)*t)/(2*i+1)**2 for i in range(5) if f*(2*i+1) < sr*.45)
    return x*np.minimum(t/a, 1)*np.minimum((d-t)/r, 1).clip(0)*(.55+.45*np.exp(-t*6))
def lead(f, d, sr, bright=6):
    t = T(d, sr); vib = 1+.004*np.sin(2*np.pi*5.4*t)*np.minimum(t/.25, 1); ph = 2*np.pi*np.cumsum(f*vib)/sr
    x = sum(np.sin((2*i+1)*ph)/(2*i+1)**1.25 for i in range(bright) if f*(2*i+1) < sr*.42)
    return x*np.minimum(t/.012, 1)*np.minimum((d-t)/.05, 1).clip(0)*(.7+.3*np.exp(-t*5))
def strings(f, d, sr, a=.18):
    t = T(d, sr); x = np.zeros_like(t)
    for det, ph0 in ((.996, .3), (1.0, 1.7), (1.005, 4.1)):
        for k in range(1, 9):
            if f*k*det < sr*.4: x += np.sin(2*np.pi*f*det*k*t+ph0*k)/k**1.45
    return x/3*np.minimum(t/a, 1)*np.minimum((d-t)/.25, 1).clip(0)
def brass(f, d, sr):
    t = T(d, sr); g = np.minimum(t/.035, 1)*np.exp(-t*2.2)*np.minimum((d-t)/.04, 1).clip(0)
    return sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-(1-g)*k*.35) for k in range(1, 10) if f*k < sr*.42)*g
def kick(sr, d=.24, lo=48, hi=150): t = T(d, sr); return sweep(t, hi, lo, .028)*np.exp(-t*14)
def snare(sr): t = T(.19, sr); return band(noise(len(t)), sr, 900, 7000)*np.exp(-t*24)*.55 + np.sin(2*np.pi*190*t)*np.exp(-t*30)*.5
def hat(sr, d=.05): t = T(d, sr); return high(noise(len(t)), sr, 7000, 3)*np.exp(-t/(d*.28))*.35
def shaker(sr): t = T(.09, sr); return band(noise(len(t)), sr, 4500, 11000)*np.sin(np.pi*t/.09)**2*.3
def tom(sr, f): t = T(.3, sr); return sweep(t, f*1.6, f, .05)*np.exp(-t*10)

# ---------------------------------------------------------------- 음악 틀
class Song:
    sr = 32000
    def __init__(s, bpm, bars, beats=4):
        s.beat = 60/bpm; s.bars = bars; s.n = int(round(bars*beats*s.beat*s.sr)); s.beats = beats
        s.dry, s.wet = np.zeros(s.n), np.zeros(s.n)
    def put(s, x, bar, beat, vol, send=.25):
        i = (np.arange(len(x)) + int(round((bar*s.beats+beat)*s.beat*s.sr))) % s.n   # 끝을 넘는 꼬리는 앞으로 이어진다
        np.add.at(s.dry, i, x*vol); np.add.at(s.wet, i, x*vol*send)
    def out(s, name, rms, room=1.1):
        t = T(min(room*2.2, s.n/s.sr), s.sr); ir = noise(len(t))*np.exp(-t*4.5/room); ir[:200] = 0
        ir = band(ir, s.sr, 250, 5200); ir /= np.sqrt((ir**2).sum()); ir = pad(ir, s.n)
        x = s.dry + np.fft.irfft(np.fft.rfft(s.wet)*np.fft.rfft(ir), s.n)
        x = fft_shape(x, s.sr, lambda q: 1/(1+(38/np.maximum(q, 1e-3))**4)**.5)
        save(name, x, s.sr, peak=.89, rms=rms); return x
CH = {"C": "C E G", "G": "G B D", "Am": "A C E", "F": "F A C", "Em": "E G B", "Dm": "D F A", "E": "E G# B", "A": "A C# E", "Bb": "Bb D F", "Gm": "G Bb D", "Eb": "Eb G Bb"}
def chord(name, lowest):                       # lowest 이상에서 가장 가까운 자리바꿈
    r = []
    for q in CH[name].split():
        k = m(q+"0") % 12; r.append(lowest + (k-lowest) % 12)
    return sorted(r)
def root(name, lowest): k = m(CH[name].split()[0]+"0") % 12; return lowest + (k-lowest) % 12
def tune(s, ins, text, vol, send=.35, start=0, legato=.95):
    """한 줄에 한 마디. '음:박자' 를 띄어 쓰고 쉼표는 -"""
    for b, line in enumerate(text.strip().splitlines()):
        p = 0.
        for tok in line.split():
            q, d = tok.split(":"); d = float(d)
            if q != "-": s.put(ins(hz(m(q)), d*s.beat*legato if ins in (lead, tri, strings) else max(.5, d*s.beat*1.4), s.sr), start+b, p, vol, send)
            p += d
        assert abs(p-s.beats) < 1e-6, (b, line, p)

def lobby():
    s = Song(96, 16); prog = "C G Am F C G F G Am Em F C Dm G C G".split()
    for b, c in enumerate(prog):
        r = root(c, m("C2")+4); ch = chord(c, m("G3"))
        s.put(tri(hz(r), s.beat*1.4, s.sr), b, 0, .55, .05); s.put(tri(hz(r+12 if b % 2 else r+7), s.beat*.8, s.sr), b, 2, .4, .05); s.put(tri(hz(r), s.beat*.45, s.sr), b, 3.5, .3, .05)
        arp = [ch[0], ch[1], ch[2], ch[1]+12 if ch[1]+12 < m("E5") else ch[1], ch[2], ch[1], ch[2], ch[1]]
        for i, q in enumerate(arp): s.put(marimba(hz(q), .7, s.sr), b, i*.5, .2 if i % 2 else .27, .3)
        for q in ch: s.put(strings(hz(q), s.beat*4, s.sr, .5), b, 0, .06, .4)
        for i in range(8): s.put(shaker(s.sr), b, i*.5, .28 if i % 2 else .15, .1)
        s.put(kick(s.sr, .2, 55, 110), b, 0, .32, .02); s.put(kick(s.sr, .2, 55, 110), b, 2.5, .2, .02)
    tune(s, bell, """E5:1 G5:1 C6:1.5 B5:.5
B5:1 G5:1 D5:2
C5:1 E5:1 A5:1.5 G5:.5
F5:1 A5:1 C6:2
E5:1 G5:1 C6:1.5 D6:.5
B5:1.5 A5:.5 G5:2
A5:1 G5:1 F5:1 E5:1
D5:3 -:1
A5:1 B5:.5 C6:1.5 B5:.5 A5:.5
G5:2 E5:2
F5:1 G5:.5 A5:1.5 G5:1
E5:3 -:1
F5:1 E5:.5 D5:1.5 F5:1
G5:1 A5:.5 B5:1.5 D6:1
C6:3 G5:1
-:2 G5:.5 A5:.5 B5:1""", .3, .5)
    return s.out("music_lobby", -19)

def battle():
    s = Song(132, 32); A = "Am F C G Am F Dm E".split(); B = "F G Am Am F G C E".split(); prog = A+A+B+B
    for b, c in enumerate(prog):
        r = root(c, m("E1")+5); ch = chord(c, m("E4")); full = b >= 8; two = b >= 16
        for i in range(8): s.put(tri(hz(r+(12 if i in (3, 6) else 0)), s.beat*.42, s.sr), b, i*.5, .62 if i % 2 == 0 else .45, .03)
        seq = [0, 1, 2, 1, 0, 2, 1, 2] if not two else [2, 1, 0, 1, 2, 0, 1, 2]
        for i in range(16):
            q = ch[seq[i % 8]] + (12 if two and i % 4 == 3 else 0); s.put(pluck(hz(q), .28, s.sr), b, i*.25, (.17 if i % 4 == 0 else .11), .25)
        for q in ch: s.put(strings(hz(q-12), s.beat*4, s.sr, .12), b, 0, .075 if full else .05, .35)
        for i in range(4): s.put(kick(s.sr), b, i, .62 if i % 2 == 0 else .42, .02)
        if b % 8 == 7: s.put(kick(s.sr), b, 3.5, .5, .02)
        for i in (1, 3): s.put(snare(s.sr), b, i, .36, .18)
        if b % 4 == 3: s.put(snare(s.sr), b, 3.5, .22, .18); s.put(snare(s.sr), b, 3.75, .28, .18)
        for i in range(8): s.put(hat(s.sr, .09 if i % 2 else .045), b, i*.5, .42 if i % 2 else .3, .05)
    tune(s, lead, """A4:.5 C5:.5 E5:1 D5:.5 C5:.5 D5:1
C5:1.5 A4:.5 F4:1 A4:1
G4:.5 C5:.5 E5:1 G5:.5 E5:.5 C5:1
D5:2 B4:1 G4:1
A4:.5 C5:.5 E5:1 D5:.5 C5:.5 D5:1
C5:1 D5:.5 E5:.5 F5:1 E5:1
D5:1 F5:.5 E5:.5 D5:1 C5:1
B4:2 G#4:1 B4:1""", .1, .35, 8)
    tune(s, lead, """A5:1.5 G5:.5 F5:1 C5:1
B4:.5 D5:.5 G5:1 F5:.5 E5:.5 D5:1
E5:1.5 D5:.5 C5:1 A4:1
-:1 A4:.5 B4:.5 C5:1 E5:1
A5:1.5 G5:.5 F5:1 A5:1
G5:.5 F5:.5 D5:1 G5:1 B5:1
C6:1.5 B5:.5 G5:1 E5:1
G#5:1 E5:1 B4:1 E5:1
F5:1 A5:1 C6:1 A5:1
B5:1.5 A5:.5 G5:1 D5:1
E5:1 A5:1 C6:1 B5:.5 A5:.5
E5:3 -:1
F5:.5 G5:.5 A5:1 C6:1 A5:1
B5:.5 A5:.5 G5:1 D6:1 B5:1
C6:1.5 G5:.5 E5:1 G5:1
B5:2 G#5:1 E5:1""", .1, .35, 16)
    return s.out("music_battle", -18.5, .8)

def boss():
    s = Song(150, 32); A = "Dm Dm Bb A Dm Dm Gm A".split(); B = "Bb Gm Dm A Bb Eb Gm A".split(); prog = A+A+B+A
    for b, c in enumerate(prog):
        r = root(c, m("C2")); ch = chord(c, m("A3")); two = 16 <= b < 24
        ost = [0, 0, 12, 0, 0, 11 if c in ("Dm", "Gm") else 12, 0, 7]
        for i, o in enumerate(ost): s.put(brass(hz(r+o), s.beat*.46, s.sr), b, i*.5, .2 if i in (0, 3, 6) else .13, .15); s.put(tri(hz(r-12+(0 if o in (11, 7) else 0)), s.beat*.42, s.sr), b, i*.5, .5, .02)
        for i in (0, 1.5, 3): s.put(kick(s.sr, .28, 44, 170), b, i, .75, .04)
        for i in (1, 3): s.put(snare(s.sr), b, i, .42, .3)
        for i in range(16): s.put(hat(s.sr, .035), b, i*.25, .32 if i % 4 == 0 else .18, .05)
        if b % 4 == 3:
            for i, f in enumerate((165, 140, 118, 98)): s.put(tom(s.sr, f), b, 3+i*.25, .5, .3)
        for q in ch: s.put(strings(hz(q), s.beat*4, s.sr, .06), b, 0, .1 if two else .075, .45)
        if b >= 8:
            for i, k in enumerate([2, 1, 0, 1]*2): s.put(pluck(hz(ch[k]+12), .3, s.sr), b, i*.5+.25, .1, .3)
        if b % 8 == 0: t = T(1.8, s.sr); s.put(high(noise(len(t)), s.sr, 3500)*np.exp(-t*2.6), b, 0, .16, .4)
    mel = """D5:1.5 F5:.5 E5:1 D5:1
A5:3 F5:1
D5:1 F5:1 Bb5:1.5 A5:.5
C#5:1 E5:1 A5:2
D5:1.5 F5:.5 E5:1 D5:1
A5:2 D6:2
Bb5:1 A5:.5 G5:.5 D5:1 G5:1
E5:1 C#5:1 A4:2"""
    tune(s, lead, mel, .1, .4, 8); tune(s, lead, """Bb5:2 A5:1 F5:1
G5:2 Bb5:1 G5:1
A5:3 F5:1
E5:1 A5:1 C#6:2
D6:2 Bb5:1 F5:1
Eb6:1.5 D6:.5 Bb5:2
G5:1 A5:1 Bb5:1 D6:1
C#6:3 A5:1""", .115, .4, 16); tune(s, lead, mel, .1, .4, 24)
    return s.out("music_boss", -18, .9)

# ---------------------------------------------------------------- 효과음
SR = 44100
def chime(notes, step, ins=bell, d=.7): return mix(*[at(ins(hz(m(q)), d, SR), i*step, SR) for i, q in enumerate(notes.split())])
def whoosh(d, a, b, c, peak=.35):              # 대역이 a→b→c로 움직이는 바람 소리
    t = T(d, SR); n = noise(len(t)); k = 24; x = np.zeros_like(t)
    for i in range(k):                          # 짧은 창마다 다른 대역을 통과시켜 잇는다
        u = (i+.5)/k; f = a+(b-a)*min(u/peak, 1) if u < peak else b+(c-b)*(u-peak)/(1-peak)
        w = np.clip(1-np.abs(t/d*k-(i+.5)), 0, 1); x += band(n, SR, f*.6, f*1.6)*w
    return x*np.interp(t, [0, d*peak, d], [0, 1, 0])
def sfx():
    t = T(.07, SR); save("sfx_tap", fade(sweep(t, 620, 980, .02)*env(t, .002, .018)+.25*band(noise(len(t)), SR, 2000, 6000)*env(t, .001, .004), SR), SR, .5)
    save("sfx_start", mix(whoosh(.55, 300, 2600, 900)*.5, at(chime("C5 G5 C6", .07), .16, SR)*.5), SR, .7)
    save("sfx_levelup", mix(chime("C5 E5 G5 C6 E6", .075, bell, .9), .25*at(high(noise(int(.5*SR)), SR, 6000)*env(T(.5, SR), .05, .12), .28, SR)), SR, .7)
    save("sfx_pick", chime("G5 D6", .06, marimba, .4), SR, .6)
    save("sfx_rare", mix(chime("D5 F#5 A5 D6 F#6 A6 D7", .085, bell, 1.1), .3*whoosh(.9, 1500, 5000, 7000, .7)), SR, .7)
    t = T(.09, SR); save("sfx_xp", fade((np.sin(2*np.pi*1046.5*t)+.3*np.sin(2*np.pi*2093*t))*env(t, .002, .022), SR), SR, .5)
    save("sfx_xp_big", chime("E6 B6", .05, bell, .4), SR, .55)
    t = T(.6, SR); save("sfx_magnet", sweep(t, 260, 1500, .28)*np.sin(np.pi*np.minimum(t/.6, 1))*.6*(1+.4*np.sin(2*np.pi*18*t))+.4*pad(at(bell(hz(m("A5")), .3, SR), .28, SR), len(t)), SR, .55)
    t = T(.08, SR); save("sfx_hit", fade(band(noise(len(t)), SR, 350, 2200)*env(t, .001, .014)*.8+sweep(t, 260, 120, .015)*env(t, .001, .022), SR), SR, .6)
    t = T(.13, SR); save("sfx_pop", fade(sweep(t, 760, 170, .03)*env(t, .002, .035)+.35*band(noise(len(t)), SR, 900, 4500)*env(t, .001, .012), SR), SR, .6)
    t = T(.28, SR); save("sfx_hurt", fade(np.tanh(2.2*sweep(t, 250, 82, .05))*env(t, .002, .07)+.5*band(noise(len(t)), SR, 200, 1600)*env(t, .001, .04), SR), SR, .75)
    save("sfx_heal", chime("F5 A5 C6", .07, bell, .6), SR, .5)
    save("sfx_fire", whoosh(.34, 320, 1300, 480, .25)+.5*pad(low(noise(int(.3*SR)), SR, 220)*env(T(.3, SR), .01, .07), int(.34*SR)), SR, .6)
    bub = [at(sweep(T(.07, SR), f, f*2.1, .05)*env(T(.07, SR), .004, .02), d, SR) for f, d in ((420, .02), (610, .08), (500, .13), (820, .18))]
    save("sfx_water", mix(whoosh(.36, 700, 2100, 900, .3)*.6, *[b*.35 for b in bub]), SR, .6)
    save("sfx_grass", mix(*[at(band(noise(int(.09*SR)), SR, 1800, 7500)*np.sin(np.pi*T(.09, SR)/.09)**2, d, SR)*v for d, v in ((0, .7), (.06, 1), (.13, .5))], .5*at(pluck(196, .2, SR), .03, SR)), SR, .55)
    t = T(1.0, SR); save("sfx_ultimate", fade(np.tanh(1.6*(sweep(t, 190, 42, .09)*env(t, .004, .28)+.7*low(noise(len(t)), SR, 900)*env(t, .01, .2)))+.35*pad(whoosh(.6, 500, 3000, 900, .3), len(t)), SR, .1), SR, .8)
    t = T(.4, SR); save("sfx_reaction", fade(sweep(t, 420, 95, .05)*env(t, .002, .09)+.6*band(noise(len(t)), SR, 300, 3800)*env(t, .002, .06)+.25*pad(bell(hz(m("E6")), .3, SR), len(t)), SR), SR, .65)
    t = T(.16, SR); save("sfx_block", fade(marimba(392, .16, SR)+.6*marimba(587, .16, SR)+.4*band(noise(len(t)), SR, 1500, 5000)*env(t, .001, .008), SR), SR, .6)
    def horn(f, d): t = T(d, SR); return np.tanh(1.5*sum(np.sin(2*np.pi*f*k*t*(1+.003*np.sin(2*np.pi*5*t)))/k**1.1 for k in range(1, 8)))*np.minimum(t/.06, 1)*np.minimum((d-t)/.18, 1).clip(0)
    save("sfx_boss_warn", low(mix(horn(110, .55)+.8*horn(116.5, .55), at(horn(110, 1.0)+.8*horn(155.6, 1.0), .7, SR), .8*kick(SR, .5, 40, 140), at(.8*kick(SR, .6, 40, 140), .7, SR)), SR, 2600), SR, .8)
    t = T(1.6, SR); save("sfx_boss_die", fade(np.tanh(1.8*(sweep(t, 260, 34, .16)*env(t, .003, .42)+low(noise(len(t)), SR, 1400)*env(t, .005, .34)))+.3*pad(mix(*[at(band(noise(int(.2*SR)), SR, 400, 3000)*env(T(.2, SR), .002, .05), d, SR) for d in (.25, .45, .62, .85)]), len(t)), SR, .3), SR, .85)
    def hit(q, d, st): return at(sum(brass(hz(m(k)), d, SR) for k in q.split())+.5*sum(bell(hz(m(k)+12), d, SR) for k in q.split()), st, SR)
    save("sfx_win", mix(hit("C4 E4 G4", .3, 0), hit("C4 E4 G4", .16, .3), hit("D4 G4 B4", .3, .46), hit("E4 G4 C5", 1.3, .78), at(chime("C6 E6 G6 C7", .08, bell, .9)*.6, .82, SR)), SR, .8)
    save("sfx_lose", low(mix(*[at(tri(hz(m(q)), d, SR, .01, .2)+.5*strings(hz(m(q)), d, SR, .05), st, SR) for q, d, st in (("E4", .45, 0), ("D4", .45, .4), ("C4", .45, .8), ("A3", 1.2, 1.2), ("E3", 1.2, 1.2))]), SR, 3000), SR, .7)

def bossfx():                                  # 보스: 땅을 찍는 소리와 포효
    t = T(.62, SR); dust = low(noise(len(t)), SR, 900)*env(t, .003, .09)+.35*band(noise(len(t)), SR, 300, 2600)*env(t, .02, .16)
    save("sfx_boss_slam", fade(np.tanh(2.2*(sweep(t, 330, 64, .05)*env(t, .002, .15)+1.1*dust)), SR, .12), SR, .85)
    d = 1.35; t = T(d, SR); f0 = np.interp(t, [0, .18, .55, d], [82, 138, 112, 58])*(1+.035*np.sin(2*np.pi*27*t)+.02*low(noise(len(t)), SR, 18)/.02)
    ph = 2*np.pi*np.cumsum(f0)/SR; growl = sum(np.sin(k*ph+.6*np.sin(ph*.5))/k**.75 for k in range(1, 15))*(.72+.28*np.sin(ph*.5))
    body = sum(band(growl, SR, a, b)*g for a, b, g in ((60, 260, 1), (420, 820, .9), (1000, 1600, .45)))+.9*band(noise(len(t)), SR, 500, 2600)*(.5+.5*np.sin(ph*.5))
    save("sfx_boss_roar", fade(np.tanh(1.3*body/np.sqrt(np.mean(body**2)))*np.interp(t, [0, .07, .5, .95, d], [0, 1, .95, .55, 0]), SR, .2), SR, .85)

if __name__ == "__main__":
    what = sys.argv[2] if len(sys.argv) > 2 else "all"
    for n, f in (("lobby", lobby), ("battle", battle), ("boss", boss), ("sfx", sfx), ("bossfx", bossfx)):
        if what in ("all", n): f()
