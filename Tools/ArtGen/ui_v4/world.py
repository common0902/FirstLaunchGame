"""바닥 타일과 장식. 바닥은 한 가지 색으로 죽이고, 먹 대신 바닥보다 조금 짙은 색으로 그어 적보다 뒤로 물러나게 한다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import *
PAL = {"forest": dict(base="#4b5542", hi="#566149", lo="#414a3a", ink="#2c3328", lit="#69755a", ink2="#1f241d"),
       "swamp": dict(base="#5a493d", hi="#665446", lo="#4e3e34", ink="#372b25", lit="#7c6853", ink2="#271e1b"),
       "frost": dict(base="#4a5365", hi="#565f73", lo="#404859", ink="#2d3341", lit="#7b879c", ink2="#20242f")}
S = 1024
def per(freq, seed):                                   # 가장자리가 이어지는 잡음
    r = np.random.default_rng(seed).random((freq, freq))*2-1; t = np.arange(S)/S*freq; i = t.astype(int); u = t-i; u = u*u*(3-2*u); a = r[i % freq][:, i % freq]; b = r[i % freq][:, (i+1) % freq]; c = r[(i+1) % freq][:, i % freq]; d = r[(i+1) % freq][:, (i+1) % freq]
    ux, uy = u[None], u[:, None]; return (a*(1-ux)+b*ux)*(1-uy)+(c*(1-ux)+d*ux)*uy
def field(seed): return per(5, seed)*.62+per(11, seed+1)*.3+per(29, seed+2)*.16+per(83, seed+3)*.1
def ground(kind, v):
    p = PAL[kind]; q = np.minimum(np.arange(S), S-1-np.arange(S)); e = np.clip((np.minimum(q[None], q[:, None])-70)/150, 0, 1); e = e*e*(3-2*e); k0 = list(PAL).index(kind)*50+900
    n = field(k0)*(1-e)+field(k0+v*7)*e*1.12; C = Canvas(S, S, line=6, ss=2, seed=k0+v, ink=p["ink"]); up = lambda m: np.asarray(Image.fromarray((np.clip(m, 0, 1)*255).astype(np.uint8)).resize((S*2, S*2), Image.BICUBIC), np.float32)/255
    C.a[..., 3] = 1; C.a[..., :3] = np.array(rgb(p["base"]))/255; full = (slice(0, S*2), slice(0, S*2)); soft = lambda t: up((n-t)*26+.5)
    C.put((soft(.2),)+full, p["hi"]); C.put((1-soft(-.24),)+full, p["lo"]); C.put((1-soft(-.42),)+full, mix(p["lo"], p["ink"], .3))
    gr = np.asarray(Image.fromarray((per(256, k0+31)*.6+per(128, k0+32)*.5).astype(np.float32)).resize((S*2, S*2), Image.BILINEAR)); C.a[..., :3] = np.clip(C.a[..., :3]*(1+gr[..., None]*.035), 0, 1)
    R = random.Random(k0*31+v); put = []
    def spot(r, m=70):
        for _ in range(60):
            x, y = R.uniform(m, S-m), R.uniform(m, S-m)
            if all((x-a)**2+(y-b)**2 > (r+c)**2 for a, b, c in put): put.append((x, y, r)); return x, y
        return None
    if kind == "frost":                                # 깨진 포석
        def ln(pts, w=7):
            a, b = np.array(pts[0], float), np.array(pts[1], float); d = np.linalg.norm(b-a); t = np.linspace(0, 1, int(d/2))[:, None]; g = a+(b-a)*t; win = np.clip(np.minimum(np.minimum(g[:, 0], S-g[:, 0]), np.minimum(g[:, 1], S-g[:, 1]))/60, 0, 1); nrm = np.array([-(b-a)[1], (b-a)[0]])/d; h = noise(g[:, 0]/38+C.sd, g[:, 1]/38)*5*win; g = g+nrm*h[:, None]
            r = w/2*(1+.5*noise(g[:, 0]/50+3, g[:, 1]/50)*win); C.put(C.dots(g, r), p["ink"]); C.put(C.dots(g+(3, 4), r*.35), p["hi"], .8)
        for j in range(4):
            y = 128+256*j; ln([(0, y), (S, y)]); xs = [170+341.33*i+(170 if j % 2 else 0) for i in range(3)]
            for x in xs:
                x %= S; y1 = y+256
                if y1 <= S: ln([(x, y), (x, y1)])
                else: ln([(x, y), (x, S)]); ln([(x, 0), (x, y1-S)])
        for _ in range(4):
            s = spot(90, 130)
            if s: x, y = s; C.stroke([(x-60, y-20), (x-20, y-4), (x+10, y+26), (x+56, y+30)], 7, a=.1); C.stroke([(x-18, y-4), (x-4, y-40), (x+10, y-58)], 5, a=.6); C.stroke([(x+10, y+26), (x-4, y+58)], 5, a=.6)
        for _ in range(5):                             # 바람에 쌓인 눈
            s = spot(80, 110)
            if s:
                x, y = s; w = R.uniform(50, 86); b = [(x+math.cos(a)*w*(1+.25*(R.random()-.5)), y+math.sin(a)*w*.42*(1+.3*(R.random()-.5))) for a in np.linspace(0, 6.283, 12, endpoint=False)]; C.fill(tf(b, 4, 7), p["ink"], .55); C.fill(b, p["lit"], .85); C.fill(tf(b, -w*.12, -w*.06, 0, .7, (x, y)), "#94a0b4", .8)
    if kind == "swamp":
        for _ in range(3):                             # 검은 웅덩이
            s = spot(140, 170)
            if s:
                x, y = s; w = R.uniform(84, 124); b = [(x+math.cos(a)*w*(1+.35*(R.random()-.5)), y+math.sin(a)*w*.52*(1+.35*(R.random()-.5))) for a in np.linspace(0, 6.283, 13, endpoint=False)]
                C.fill(tf(b, 0, 0, 0, 1.13, (x, y)), p["ink"]); C.fill(b, "#262a2b"); C.fill(tf(b, 3, 7, 0, .86, (x, y)), "#313a39")
                for dx, dy, l in ((-.45, -.16, .5), (.05, .1, .42), (-.2, .24, .22)): C.stroke([(x+dx*w, y+dy*w), (x+(dx+l/2)*w, y+dy*w-3), (x+(dx+l)*w, y+dy*w)], 6, "#6c7f76", a=.1)
        for _ in range(4):
            s = spot(60)
            if s: x, y = s; C.stroke([(x-50, y+8), (x-16, y-6), (x+18, y+4), (x+54, y-10)], 9, a=.2); C.stroke([(x-10, y-4), (x+8, y-26), (x+26, y-34)], 6, a=.7)
    for _ in range({"forest": 24, "swamp": 16, "frost": 7}[kind]):   # 풀포기
        s = spot(34, 40)
        if not s: break
        x, y = s; m = R.choice((3, 4, 5)); col = p["ink"] if R.random() < .72 else p["lit"]; k = R.uniform(.75, 1.25)
        for i in range(m): t = (i-(m-1)/2); C.stroke([(x+t*7*k, y), (x+t*9*k, y-12*k), (x+t*14*k+3, y-(26-abs(t)*5)*k)], 6.5*k, col, a=1, b=0, peak=.05)
    for _ in range({"forest": 6, "swamp": 6, "frost": 5}[kind]):     # 돌멩이
        s = spot(26, 40)
        if s: x, y = s; w = R.uniform(9, 17); C.part([(x-w, y+w*.4), (x-w*.8, y-w*.4), (x-w*.1, y-w*.7), (x+w*.8, y-w*.4), (x+w, y+w*.3), (x+w*.4, y+w*.6)], p["lit"], p["lo"], (w*.4, w*.35), w=6, grain=0)
    if kind == "forest":
        for _ in range(9):                             # 낙엽
            s = spot(18, 30)
            if s: x, y = s; r = R.uniform(0, 360); C.fill(tf([(-9, 0, 1), (0, -5), (10, 0, 1), (0, 5)], x, y, r), R.choice(("#7d6a3c", "#6d5434", "#59643f")))
        for _ in range(3):
            s = spot(50)
            if s: x, y = s; C.stroke([(x-40, y+6), (x-6, y-4), (x+40, y+2)], 7, a=.3); C.stroke([(x, y-4), (x+14, y-20)], 5, a=.8)
    return C
# ---- 장식
class Pr(Canvas):
    def __init__(s, w, h, kind, seed=1): p = PAL[kind]; super().__init__(w, h, line=11, ss=3, seed=seed, ink=p["ink2"]); s.p = p
def sh(c, x, y, rx, ry): c.fill(ell(x, y, rx, ry), c.ink, .45)
def stump():
    c = Pr(220, 190, "forest", 3); sh(c, 112, 164, 92, 17); W, W2 = "#6b5744", "#453628"
    c.part([(62, 60), (66, 110), (52, 142), (22, 164, 1), (62, 160), (84, 174, 1), (112, 162), (146, 174, 1), (160, 156), (202, 160, 1), (166, 132), (160, 60)], W, W2, (16, 4), lambda q: (q.fill([(136, 60), (176, 60), (210, 170), (120, 176), (142, 130)], c.ink), q.stroke([(84, 76), (88, 116), (78, 148)], 6), q.hatch([(140, 80), (146, 116), (130, 150)], -18, 2, 6, 14)))
    c.part([(58, 60), (76, 42), (112, 36), (150, 42), (166, 60), (150, 76), (112, 82), (74, 76)], "#a28a68", "#7b664a", (4, 8), lambda q: (q.edge(ell(112, 59, 34, 13), 5), q.edge(ell(112, 59, 14, 5), 4), q.stroke([(112, 59), (150, 50)], 5)))
    return c
def stones():
    c = Pr(240, 160, "forest", 4); sh(c, 122, 136, 104, 16)
    def rk(p, a, b): c.part(p, a, b, (12, 8))
    c.part([(26, 136, 1), (34, 84, 1), (76, 42, 1), (124, 38, 1), (158, 82, 1), (164, 138, 1)], "#7a7a6c", "#54554c", (16, 8), lambda q: (q.fill([(118, 34, 1), (170, 80, 1), (170, 144, 1), (104, 144, 1), (130, 96, 1)], c.ink), q.hatch([(120, 60), (128, 96), (106, 138)], -20, 2, 7, 15), q.fill([(44, 86, 1), (78, 52, 1), (108, 48, 1), (76, 72, 1), (56, 104, 1)], "#9b9b88")))
    c.part([(146, 138, 1), (156, 102, 1), (190, 88, 1), (222, 108, 1), (224, 140, 1)], "#6f6f62", "#4a4b43", (12, 8), lambda q: q.fill([(196, 90, 1), (230, 104, 1), (230, 144, 1), (186, 144, 1), (202, 118, 1)], c.ink))
    return c
def shroom():
    c = Pr(200, 170, "forest", 5); sh(c, 100, 148, 74, 13)
    for x, y, r, h in ((66, 86, 40, 58), (138, 112, 28, 34), (102, 124, 20, 22)):
        c.part([(x-r*.24, y, 1), (x+r*.24, y, 1), (x+r*.3, y+h, 1), (x-r*.32, y+h, 1)], "#a89c80", "#70664f", (6, 2)); c.part([(x-r, y+4, 1), (x-r*.7, y-r*.62), (x, y-r*.95), (x+r*.75, y-r*.55), (x+r, y+6, 1), (x, y+r*.2)], "#7d4038", "#4e2524", (r*.3, r*.1), lambda q, x=x, y=y, r=r: [q.fill(ell(x+a*r, y+b*r, d*r, d*r*.75), "#b9a98a") for a, b, d in ((-.42, -.4, .17), (.02, -.6, .13), (.16, -.18, .16), (-.6, -.05, .1))])
    return c
def grave():
    c = Pr(200, 220, "forest", 6); sh(c, 100, 194, 80, 15)
    c.part(tf([(46, 190, 1), (46, 82), (62, 44), (100, 28), (138, 44), (152, 82), (152, 192, 1)], 0, 0, -5, 1, (100, 190)), "#74756a", "#4d4f47", (16, 6), lambda q: (q.fill([(118, 28), (164, 60), (164, 200), (112, 200), (128, 120)], c.ink), q.hatch([(124, 56), (130, 120), (114, 184)], -22, 2, 7, 18), q.stroke([(80, 66), (80, 118)], 11, a=.8, b=.6), q.stroke([(62, 82), (99, 80)], 11, a=.8, b=.6), q.stroke([(56, 140), (72, 150), (66, 172)], 6)))
    for x, h in ((36, 30), (48, 40), (60, 26), (146, 34), (158, 24)): c.stroke([(x, 200), (x-3, 200-h*.5), (x-9, 200-h)], 9, "#3a4531", a=1, peak=.05)
    return c
def tuft(kind="forest", col=("#5d6a49", "#48543a"), w=220, h=170, n=9, seed=7):
    c = Pr(w, h, kind, seed); sh(c, w/2, h-18, w*.36, 11)
    B = [((i-(n-1)/2)/((n-1)/2)) for i in range(n)]
    for t in sorted(B, key=lambda t: -abs(t)): c.stroke([(w/2+t*w*.2, h-16), (w/2+t*w*.3, h*.55), (w/2+t*w*.44+4, h*(.1+.28*abs(t)))], 25, a=1, peak=.1)
    for k, t in enumerate(sorted(B, key=lambda t: -abs(t))): c.stroke([(w/2+t*w*.2, h-18), (w/2+t*w*.3, h*.55), (w/2+t*w*.44+4, h*(.1+.28*abs(t))+9)], 12, col[k % 2], a=1, peak=.1)
    return c
def bush():
    c = Pr(240, 180, "forest", 8); sh(c, 120, 158, 96, 14)
    pts = []
    for k in range(26): a = math.pi+math.pi*k/25; r = 1 if k % 2 else .8; pts.append((120+math.cos(a)*104*r, 154+math.sin(a)*128*r, 1))
    c.part(pts, "#404c35", "#2b3426", (16, 10), lambda q: (q.fill([(150, 40), (236, 80), (240, 170), (120, 170), (170, 120)], c.ink), [q.stroke([(x, y), (x+7, y-12), (x+3, y-22)], 8, "#5b6a49", a=1, peak=.05) for x, y in ((60, 128), (84, 96), (104, 134), (118, 74), (140, 108), (72, 156))]))
    return c
def branch():
    c = Pr(300, 190, "swamp", 9); sh(c, 150, 164, 116, 13); W, W2 = "#6e5a4a", "#4a3a30"
    L = [([(24, 158), (90, 134), (170, 124), (262, 84)], 36), ([(110, 130), (128, 92), (118, 48)], 26), ([(176, 122), (214, 132), (276, 142)], 24), ([(126, 92), (156, 66), (166, 34)], 18), ([(216, 104), (228, 70), (252, 48)], 18)]
    for p, w in L: c.stroke(p, w, a=.8, peak=.2)
    for p, w in L: c.stroke(p, w*.5, W, a=.8, peak=.2)
    c.stroke([(40, 158), (100, 139), (172, 130), (240, 100)], 7, W2, a=.3); return c
def reeds():
    c = Pr(280, 280, "swamp", 10); sh(c, 140, 258, 92, 13)
    for x0, x1, y1 in ((80, 40, 84), (112, 92, 60), (168, 196, 74), (196, 244, 110)): c.stroke([(x0, 262), ((x0+x1)/2, 170), (x1, y1)], 22, a=1, peak=.1); c.stroke([(x0, 260), ((x0+x1)/2, 170), (x1, y1+10)], 10, "#5d5a3a", a=1, peak=.1)
    for x0, x1, y1 in ((126, 116, 64), (150, 160, 36), (178, 214, 92)):
        c.stroke([(x0, 262), ((x0+x1)/2, 170), (x1, y1)], 14, a=1, b=1); c.stroke([(x0, 262), ((x0+x1)/2, 170), (x1, y1)], 5, "#7a744c", a=1, b=1); c.part(tf([(-11, -34), (0, -44), (11, -34), (11, 24), (0, 32), (-11, 24)], x1, y1+16, (x1-x0)*.25), "#6a4530", "#432a20", (6, 2))
    return c
def bones():
    c = Pr(260, 210, "frost", 11); sh(c, 130, 182, 104, 14); B, B2 = "#a9a896", "#6e7076"
    for k, x in enumerate((84, 118, 152, 184)): h = (92, 118, 112, 84)[k]; q = [(x, 184), (x-22, 184-h*.5), (x+2, 184-h), (x+30, 184-h*.92)]; c.stroke(q, 27, a=1, b=.3, peak=.1); c.stroke(q, 13, B if k < 2 else B2, a=1, b=.2, peak=.1)
    c.part([(24, 184, 1), (30, 150), (60, 134), (94, 146), (102, 170, 1), (90, 188, 1)], B, B2, (8, 6), lambda q: (q.fill(ell(50, 164, 8, 9), c.ink), q.fill(ell(76, 164, 8, 9), c.ink))); return c
def pillar():
    c = Pr(240, 230, "frost", 12); sh(c, 122, 206, 96, 15); A, B = "#7d8595", "#535a6b"
    c.part([(66, 200, 1), (70, 84, 1), (88, 66, 1), (104, 86, 1), (126, 52, 1), (146, 80, 1), (170, 70, 1), (176, 200, 1)], A, B, (18, 6), lambda q: (q.fill([(140, 50), (190, 60), (190, 210), (132, 210), (146, 130)], c.ink), [q.stroke([(x, 90), (x-1, 196)], 6, a=.6, b=.6) for x in (92, 116)], q.hatch([(142, 92), (148, 140), (134, 196)], -20, 0, 7, 17)))
    c.part([(44, 210, 1), (48, 186, 1), (196, 186, 1), (202, 212, 1)], A, B, (10, 8)); c.part([(56, 192), (70, 176), (96, 182), (128, 174), (160, 184), (190, 178), (200, 194), (150, 200), (96, 198)], "#b6bfcc", "#8993a5", (4, 6), w=8); return c
def shard():
    c = Pr(220, 210, "frost", 13); sh(c, 110, 186, 78, 13); A, B, H = "#6f8ba3", "#3f5268", "#a6bfcf"
    for p, l in (([(40, 184, 1), (34, 120, 1), (56, 88, 1), (78, 126, 1), (80, 186, 1)], 0), ([(138, 186, 1), (140, 112, 1), (168, 70, 1), (188, 118, 1), (182, 186, 1)], 1), ([(74, 188, 1), (72, 82, 1), (104, 26, 1), (138, 80, 1), (142, 188, 1)], 2)):
        q0 = p; mx = q0[2][0]; c.part(p, A, B, (10, 2), lambda q, p=p, mx=mx: (q.fill([(mx+2, p[2][1], 1), (p[3][0]+10, p[3][1], 1), (p[4][0]+10, 200, 1), (mx+4, 200, 1)], B), q.fill([(mx-4, p[2][1]+16, 1), (p[1][0]+8, p[1][1]+6, 1), (p[1][0]+9, p[1][1]+50, 1), (mx-10, p[2][1]+60, 1)], H), q.stroke([(mx, p[2][1]+4), (mx+2, 190)], 6, a=.8, b=.8)))
    return c
PROPS = {"prop_stump": stump, "prop_stones": stones, "prop_shroom": shroom, "prop_flowers": grave, "prop_tuft": tuft, "prop_bush": bush, "prop_deadbranch": branch, "prop_reeds": reeds, "prop_frosttuft": bones, "prop_snowrock": pillar, "prop_crystal": shard}
def job(n):
    if n.startswith("ground_"): _, k, v = n.split("_"); ground(k, int(v)).save(n)
    else: PROPS[n]().save(n)
ALL = [f"ground_{k}_{v}" for k in PAL for v in range(1, 5)]+list(PROPS)
if __name__ == "__main__":
    import time; from multiprocessing import Pool
    t = time.time(); names = [n for n in ALL if len(sys.argv) < 2 or any(a in n for a in sys.argv[1:])]
    with Pool(4) as p: p.map(job, names)
    print(len(names), round(time.time()-t, 1))
