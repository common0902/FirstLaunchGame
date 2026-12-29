"""전투 화면 새 배경: 얼룩을 줄인 바닥 + 큰 덤불·유적·물풀. 샘플 12번의 진한 잎 색을 쓴다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog, world; from world import *
OUT = "C:/AI/out/fog2"; ink.OUT = fog.OUT = OUT
G2_ = {"forest": dict(base="#bcd2bd", hi=("#c5d9c3", "#cfe0ca"), lo="#b2cab5", blade=("#7ea08c", "#94b39a", "#5f8577"), petal="#fbfaf0", heart="#e8b04a"),
       "swamp": dict(base="#dccbae", hi=("#e3d4b9", "#eadcc3"), lo="#d3c1a2", blade=("#a8916c", "#bba57e", "#8c7654"), petal="#f8ead8", heart="#c9604a"),
       "frost": dict(base="#c8dae4", hi=("#d2e2ea", "#dfebf0"), lo="#bccfdb", blade=("#8fa9ba", "#a7bfcd", "#7494a8"), petal="#ffffff", heart="#9fc4dc")}
def ground2(kind, v):
    p = G2_[kind]; k0 = list(G2_).index(kind)*50+700; q = np.minimum(np.arange(S), S-1-np.arange(S)); e = np.clip((np.minimum(q[None], q[:, None])-40-per(7, k0+9)*36-20)/210, 0, 1); e = e*e*(3-2*e)
    n = field(k0)*(1-e)+field(k0+v*7)*e*1.1; c = Fog(S, S, seed=k0+v, ss=2, wob=.5); up = lambda m: np.asarray(Image.fromarray(m.astype(np.float32)).resize((S*2, S*2), Image.BICUBIC)); full = (slice(0, S*2),)*2; N = up(n)
    c.a[..., 3] = 1; c.a[..., :3] = np.array(rgb(p["base"]))/255; soft = lambda t, w=4: np.clip((N-t)*w+.5, 0, 1)
    c.put((1-soft(-.30),)+full, p["lo"], .55); c.put((soft(.26),)+full, p["hi"][0], .8); c.put((soft(.56),)+full, p["hi"][1], .7)
    put = []
    def tuftg(R, X, Y, k):                              # 다섯 잎짜리 풀 한 포기
        w0, c.wob = c.wob, 0; m = R.choice((3, 4, 5)); col = p["blade"][R.randrange(3)]; [c.br([(X+(u-(m-1)/2)*4*k, Y), (X+(u-(m-1)/2)*7*k, Y-13*k), (X+(u-(m-1)/2)*12*k+R.uniform(-3, 3), Y-(28-abs(u-(m-1)/2)*5+R.uniform(0, 6))*k)], 5.2*k, 1, col) for u in range(m)]; c.wob = w0
    def flw(R, X, Y, k):
        w0, c.wob = c.wob, 0
        if kind == "frost": [c.stroke([(X-math.cos(a)*7*k, Y-math.sin(a)*7*k), (X+math.cos(a)*7*k, Y+math.sin(a)*7*k)], 2.6, "#ffffff", a=1, b=1) for a in (0, 1.047, 2.094)]
        else: [c.fill(ell(X+math.cos(a*1.257+k)*6*k, Y+math.sin(a*1.257+k)*5.2*k, 4.5*k), p["petal"]) for a in range(5)]; c.fill(ell(X, Y, 3.4*k), p["heart"])
        c.wob = w0
    def clusters(R, edge, num):                         # 풀은 흩뿌리지 않고 무리 지어 둔다. 테두리에 걸친 무리는 네 장이 같아야 이어진다
        for _ in range(num):
            for _ in range(90):
                x, y = R.uniform(0, S), R.uniform(0, S); m = min(x, y, S-x, S-y)
                if ((m < 100) if edge else (m > 150)) and all(min(abs(x-a), S-abs(x-a))**2+min(abs(y-b), S-abs(y-b))**2 > 215**2 for a, b in put): break
            else: continue
            put.append((x, y)); sd = R.randrange(99999)
            for dx in ((0, S, -S) if edge else (0,)):
                for dy in ((0, S, -S) if edge else (0,)):
                    if not (-140 < x+dx < S+140 and -140 < y+dy < S+140): continue
                    q = random.Random(sd); big = q.random() < .55; L = sorted([(q.gauss(0, 46 if big else 26), q.gauss(0, 30 if big else 18)) for _ in range(q.randint(4, 6) if big else q.randint(1, 3))], key=lambda t: t[1])
                    for i, (a, b) in enumerate(L): tuftg(q, x+dx+a, y+dy+b, q.uniform(.95, 1.5))
                    if q.random() < .6: [flw(q, x+dx+q.uniform(-70, 70), y+dy+q.uniform(-34, 44), q.uniform(.9, 1.4)) for _ in range(q.randint(2, 4))]
    clusters(random.Random(k0*31), True, 4); clusters(random.Random(k0*31+v), False, 6); return c
LEAF = {"forest": ("#4f756c", "#5f8a7a", "#76a088", "#92b897"), "swamp": ("#86714f", "#a08a62", "#b9a27a", "#d2bd95"), "frost": ("#6f92a6", "#8caebf", "#aecbd8", "#dcebef")}
SHC = {"forest": "#3f625a", "swamp": "#75603f", "frost": "#5f8296"}
def ros(c, x, y, r, pal, s):                            # 샘플의 덤불: 큰 잎이 네 겹으로 포개진다
    R = random.Random(s*7)
    for u, n, col, base in ((1.0, 17, pal[0], .64), (.74, 14, pal[1], .5), (.48, 10, pal[2], .34), (.2, 6, pal[3], .15)):
        c.fill(ell(x, y, r*base, r*base*.86), col)
        for k in range(n): a = k/n*6.283+s*u*3; X, Y, d = x+math.cos(a)*r*u*.62, y+math.sin(a)*r*u*.52, math.degrees(a)+R.uniform(-20, 20); leaf(c, X, Y, r*.52, r*.15, d, col); c.stroke([(X, Y), (X+math.cos(math.radians(d))*r*.44, Y+math.sin(math.radians(d))*r*.44)], max(1.6, r*.02), mix(col, DK, .28), a=1, b=.3, wob=0)
def shade(c, x, y, rx, ry, col, op=.34): [c.fill(ell(x, y, rx*k, ry*k, n=160), col, op*q, wob=0) for k, q in ((1.10, .30), (1.0, .40), (.9, .5))]
def bush2(kind, v):
    P, sc = LEAF[kind], SHC[kind]
    if (kind, v) == ("swamp", 1): P = ("#6c7a52", "#879466", "#a5ae7e", "#c3c79a")   # 늪에는 올리브색 덤불도 섞어 갈색 일색이 되지 않게 한다
    if v == 0: c = Pr(400, 360, 41); shade(c, 206, 196, 176, 150, sc); ros(c, 200, 176, 168, P, 1)
    elif v == 1:
        c = Pr(470, 380, 42); shade(c, 300, 224, 142, 122, sc); shade(c, 130, 170, 106, 92, sc); ros(c, 126, 152, 104, tuple(mix(q, P[2], .25) for q in P), 2); ros(c, 292, 204, 142, P, 3)
        if kind == "forest": [shroom(c, x, y, k) for x, y, k in ((92, 306, 1.7), (132, 322, 1.2), (62, 326, .9))]
        if kind == "frost": snowcap(c, 292, 204, 142, 3)
    else: c = Pr(330, 300, 43); shade(c, 170, 164, 142, 122, sc); ros(c, 164, 146, 136, P, 5); kind == "frost" and snowcap(c, 164, 146, 136, 5)
    return c
def snowcap(c, x, y, r, s): R = random.Random(s); [leaf(c, x+math.cos(a)*r*.18, y+math.sin(a)*r*.16-4, r*.38, r*.13, math.degrees(a)+R.uniform(-12, 12), "#f6fbfb") for a in np.arange(.2, 6.3, .9)]
def fern(kind):                                         # 옆으로 퍼진 고사리
    P, sc = LEAF[kind], SHC[kind]; c = Pr(360, 260, 44); shade(c, 180, 226, 120, 22, sc)
    for i, (x, y, w) in enumerate(((30, 120, 0), (330, 116, 0), (72, 58, 1), (292, 54, 1), (126, 24, 2), (236, 22, 2), (182, 8, 3))):
        p = curve([(180+(x-180)*.06, 226), (180+(x-180)*.45, 226-(226-y)*.72), (x, y)], step=2); c.stroke(p, 6, P[w if w < 3 else 2], a=1, b=.2); n = 9
        for j in range(1, n+1): q = p[int(len(p)*(.16+.8*j/n))-1]; d = p[min(len(p)-1, int(len(p)*(.16+.8*j/n))+4)]-q; a = math.degrees(math.atan2(d[1], d[0])); l = 46*(1-j/n*.72); [leaf(c, q[0], q[1], l, l*.2, a+s*58, P[min(3, w+(s > 0))]) for s in (-1, 1)]
    return c
def flowerbed():
    c = Pr(330, 230, 45); shade(c, 165, 196, 128, 24, SHC["forest"], .26); R = c.R; P = LEAF["forest"]
    for i in range(13): x = 48+i*19.5; leaf(c, 165+(x-165)*.8, 200, 66+R.uniform(-10, 14), 13, -90+(x-165)*.36+R.uniform(-9, 9), P[1+i % 3])
    for x, y, k in ((56, 108, 1.2), (102, 66, 1.5), (158, 96, 1.25), (206, 50, 1.55), (258, 94, 1.3), (130, 136, .95), (236, 140, 1.0), (292, 134, .9)): c.br([(165+(x-165)*.66, 200), (165+(x-165)*.9, (y+200)/2), (x, y)], 5, 3, P[1]); [c.fill(ell(x+math.cos(a*1.257-1.57)*14*k, y+math.sin(a*1.257-1.57)*12*k, 11*k, 10*k), "#fdfbf0" if a % 2 else "#eef0df") for a in range(5)]; c.fill(ell(x, y, 7.6*k), "#e8b04a")
    return c
def shrooms2():
    c = Pr(300, 240, 46); shade(c, 152, 208, 116, 20, SHC["forest"], .3)
    for x, y, r, h in ((102, 96, 66, 104), (198, 138, 46, 66), (150, 178, 26, 30), (252, 184, 22, 26)): c.br([(x, y+h), (x+3, y)], r*.40, r*.32, STEM); c.part([(x-r, y+4, 1), (x-r*.74, y-r*.6), (x, y-r*.94), (x+r*.76, y-r*.56), (x+r, y+4, 1), (x, y+r*.16)], RED, RED2, (6, 12), lambda q, x=x, y=y, r=r: [q.fill(ell(x+a*r, y+b*r, r*s), "#fbeedd") for a, b, s in ((-.46, -.32, .14), (.06, -.62, .12), (.48, -.24, .1), (-.1, -.22, .08))])
    [blades(c, x, 214, 1.5, c.R) for x in (66, 176, 232)]; return c
def log_():
    c = Pr(470, 240, 47); shade(c, 236, 196, 208, 28, SHC["forest"]); c.part([(58, 108), (150, 84), (300, 74), (402, 82), (424, 130), (408, 184), (300, 200), (150, 204), (62, 192), (40, 150)], "#7f8d7c", "#5f7067", (4, 22), lambda q: [q.stroke(p, 6, "#566860", a=.3, b=.3) for p in ([(110, 122), (220, 106), (350, 104)], [(100, 158), (210, 146), (320, 150)], [(180, 184), (280, 178), (370, 176)])])
    c.part(ell(62, 150, 40, 48), "#d3d0b4", "#b9ba9d", (4, 6), lambda q: [q.rim(ell(62, 150, r*.84, r), 4, "#a3a888") for r in (36, 23, 10)]); c.part([(150, 92), (230, 70), (320, 68), (380, 82), (350, 106), (300, 94), (262, 112), (214, 98), (180, 114)], MOSS[1], MOSS[0], (3, 8)); [blades(c, x, y, 1.3, c.R) for x, y in ((206, 82), (270, 76), (330, 80))]; [shroom(c, x, y, k) for x, y, k in ((392, 100, 1.7), (424, 128, 1.1))]; return c
def rocks2(a="#93a89e", b="#728b82", moss=(MOSS[1], MOSS[0]), sc="#3f625a", snow=0):
    c = Pr(370, 270, 48); shade(c, 186, 228, 160, 26, sc); c.part([(34, 224), (40, 144), (96, 66), (172, 46), (238, 92), (262, 170), (256, 230)], a, b, (20, 14), lambda q: [q.stroke(p, 5, mix(b, DK, .3), a=.4, b=.3) for p in ([(120, 118), (140, 160), (126, 196)], [(196, 120), (206, 156)])]); c.part([(222, 232), (236, 172), (284, 146), (334, 178), (348, 232)], mix(a, b, .3), b, (14, 10))
    if snow: c.part([(40, 144), (96, 66), (172, 46), (238, 92), (248, 130), (206, 116), (180, 142), (142, 116), (104, 146), (76, 126), (52, 164)], "#f7fbfa", "#d9e8ee", (4, 9)); c.part([(236, 176), (284, 146), (334, 178), (330, 196), (300, 184), (272, 200), (252, 186)], "#f7fbfa", "#d9e8ee", (3, 7))
    else: c.part([(52, 124), (96, 66), (172, 46), (232, 86), (214, 102), (176, 84), (142, 112), (108, 94), (78, 134)], moss[0], moss[1], (3, 8)); [blades(c, x, y, 1.2, c.R) for x, y in ((112, 74), (168, 56), (206, 76))]
    return c
def reeds2():
    c = Pr(360, 380, 49); P = LEAF["swamp"]; shade(c, 180, 350, 124, 20, SHC["swamp"])
    for k, (x0, x1, y1) in enumerate(((104, 30, 120), (134, 96, 66), (218, 262, 84), (246, 326, 140), (180, 176, 104), (156, 60, 180), (204, 296, 190), (120, 14, 220), (240, 348, 226))): c.br([(x0, 352), ((x0+x1)/2, 230), (x1, y1)], 20, 2, P[k % 3])
    for x0, x1, y1 in ((164, 146, 92), (196, 214, 56), (230, 284, 130)): c.br([(x0, 352), ((x0+x1)/2, 230), (x1, y1)], 8, 5, P[0]); c.part(tf([(-13, -44), (0, -58), (13, -44), (13, 30), (0, 42), (-13, 30)], x1, y1, (x1-x0)*.25), "#7a4e38", "#5f3a2b", (5, 0)); c.br([(x1+(x1-x0)*.06, y1-56), (x1+(x1-x0)*.1, y1-78)], 4, 1.5, "#5f3a2b")
    return c
def roots():
    c = Pr(430, 270, 50); shade(c, 214, 226, 176, 24, SHC["swamp"]); T, D = "#7d6a4e", "#5f4f39"
    for p, a, b in (([(214, 220), (150, 170), (60, 190), (16, 236)], 40, 6), ([(214, 220), (280, 176), (366, 190), (416, 236)], 40, 6), ([(206, 214), (180, 130), (112, 86), (84, 30)], 38, 5), ([(224, 214), (250, 120), (318, 78), (336, 20)], 34, 5), ([(212, 210), (212, 110), (226, 40)], 30, 4), ([(150, 110), (96, 116), (62, 98)], 14, 3), ([(276, 100), (276, 62), (262, 34)], 12, 3), ([(214, 226), (196, 236), (150, 252)], 26, 5)): c.br(p, a, b, D); c.br([(x-4, y-5) for x, y in p], a*.62, b*.5, T)
    [leaf(c, x, y, 30, 9, r, "#c79a55", "#a87c40") for x, y, r in ((86, 34, -110), (334, 24, -60), (226, 44, -90), (64, 100, 190))]; [blades(c, x, 236, 1.4, c.R, LEAF["swamp"][:3]) for x in (160, 270)]; return c
def lily():
    c = Pr(330, 230, 51)
    for x, y, r, g in ((108, 128, 84, -.5), (226, 82, 60, .9), (238, 172, 48, 2.4)): t = np.linspace(g+.28, g+6.283-.22, 90); L = [(x, y, 1)]+[(x+math.cos(a)*r, y+math.sin(a)*r*.66) for a in t]; c.fill(np.array([(q[0]+4, q[1]+9) for q in L]), "#7d8560", .45, wob=0); c.part(np.array([q[:2] for q in L]), "#86a06a", "#6c8757", (5, 7), lambda q, x=x, y=y, r=r, g=g: [q.stroke([(x, y), (x+math.cos(g+k)*r*.84, y+math.sin(g+k)*r*.56)], 3, "#6c8757", a=1, b=.2) for k in (1.1, 2.1, 3.1, 4.1, 5.1)])
    x, y = 118, 112; [leaf(c, x, y, 40, 12, a, q) for a, q in ((-160, "#e58aa0"), (-20, "#e58aa0"), (-135, "#f0a8b6"), (-45, "#f0a8b6"), (-110, "#f7cdd2"), (-70, "#f7cdd2"), (-90, "#fbe4e4"))]; c.fill(ell(x, y-4, 9, 7), "#f5c25a"); return c
def pillar2(v):                                         # 무너진 옛 왕궁의 기둥
    A, B, Cc = "#a9bfcc", "#7f9cae", "#dbe8ee"
    if v == 0:
        c = Pr(300, 430, 52); shade(c, 152, 394, 126, 28, SHC["frost"]); c.part([(38, 350, 1), (264, 350, 1), (276, 402, 1), (26, 402, 1)], A, B, (30, 6)); c.part([(70, 116, 1), (112, 92, 1), (150, 124, 1), (190, 70, 1), (232, 104, 1), (238, 352, 1), (62, 352, 1)], A, B, (46, 0), lambda q: [q.stroke([(x, 130), (x+2, 346)], 9, B, a=1, b=1, op=.7) for x in (96, 128, 160, 192)])
        c.part([(70, 122, 1), (112, 92, 1), (150, 124, 1), (190, 70, 1), (232, 104, 1), (228, 134), (204, 110), (178, 138), (150, 150), (118, 122), (86, 150)], "#f7fbfa", None); c.part([(30, 352), (92, 338), (160, 352), (226, 336), (270, 352), (270, 368), (200, 362), (120, 374), (34, 366)], "#f7fbfa", None); return c
    c = Pr(470, 240, 53); shade(c, 236, 200, 206, 26, SHC["frost"]); c.part([(60, 90, 1), (300, 60, 1), (316, 176, 1), (72, 204, 1)], A, B, (0, 34), lambda q: [q.stroke([(64, y), (310, y-29)], 8, B, a=1, b=1, op=.7) for y in (120, 146, 172)]); c.part(ell(64, 147, 32, 58), Cc, "#bcd0db", (5, 6), lambda q: q.rim(ell(64, 147, 18, 34), 5, "#a9bfcc")); c.part([(350, 96, 1), (430, 82, 1), (446, 176, 1), (372, 196, 1)], A, B, (0, 26), lambda q: [q.stroke([(352, y), (440, y-14)], 7, B, a=1, b=1, op=.7) for y in (128, 156)])
    c.part([(74, 94), (140, 72), (220, 66), (298, 58), (296, 82), (240, 80), (200, 98), (150, 90), (110, 108)], "#f7fbfa", "#dbe8ee", (2, 6)); c.part([(352, 96), (392, 80), (430, 82), (426, 100), (390, 100), (366, 112)], "#f7fbfa", None); return c
def crystal2():
    c = Pr(330, 330, 54); shade(c, 166, 296, 130, 22, SHC["frost"]); M = ("#5e9fc0", "#8cc6dd", "#c9ebf4", "#f2fdff")
    for x, w, h, t in ((74, 46, 150, -16), (262, 44, 130, 18), (128, 56, 216, -5), (208, 50, 184, 9), (166, 40, 110, 2)): b = 300; T_ = lambda P: tf(poly(*P, step=3), x, b, t); c.fill(T_([(-w/2, 0), (-w/2, -h*.72), (0, -h), (w/2, -h*.66), (w/2, 0)]), M[1]); c.fill(T_([(w*.1, 0), (w*.1, -h*.60), (0, -h), (w/2, -h*.66), (w/2, 0)]), M[0]); c.fill(T_([(-w/2, -h*.1), (-w/2, -h*.72), (0, -h), (-w*.16, -h*.62), (-w*.2, -h*.1)]), M[2]); c.stroke(T_([(-w*.36, -h*.3), (-w*.36, -h*.62)]), 4, M[3], a=.4, b=.4)
    c.part([(20, 304), (70, 280), (130, 292), (190, 278), (260, 288), (312, 304), (250, 314), (80, 316)], "#f7fbfa", "#dbe8ee", (0, 6)); return c
def snowmound(): return rocks2("#8fa9b8", "#6d8a9b", sc=SHC["frost"], snow=1)
PROPS2 = {"big_bush_1": lambda: bush2("forest", 0), "big_bush_2": lambda: bush2("forest", 1), "big_bush_3": lambda: bush2("forest", 2), "big_log": log_, "big_fern": lambda: fern("forest"), "big_shroom": shrooms2, "big_rock": rocks2, "big_flowers": flowerbed,
          "big_sbush_1": lambda: bush2("swamp", 0), "big_sbush_2": lambda: bush2("swamp", 1), "big_sfern": lambda: fern("swamp"), "big_reeds": reeds2, "big_roots": roots, "big_lily": lily, "big_srock": lambda: rocks2("#a59a80", "#857960", ("#a3a068", "#858250"), SHC["swamp"]),
          "big_fbush_1": lambda: bush2("frost", 1), "big_fbush_2": lambda: bush2("frost", 2), "big_ffern": lambda: fern("frost"), "big_pillar_1": lambda: pillar2(0), "big_pillar_2": lambda: pillar2(1), "big_crystal": crystal2, "big_snowrock": snowmound}
def job(n):
    if n.startswith("ground_"): _, k, v = n.split("_"); ground2(k, int(v)).image().convert("RGB").save(f"{OUT}/{n}.png")
    else: PROPS2[n]().save(n)
if __name__ == "__main__":
    g = fog.run
    g([f"ground_{k}_{v}" for k in G2_ for v in range(1, 5)]+list(PROPS2), "world2", 270, 8, n=6)
