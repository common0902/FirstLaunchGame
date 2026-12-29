"""로비 풍경 3장 + 탑 안쪽 방. 달을 등진 검은 실루엣이 겹겹이 물러난다. 주인공 발은 위에서 67.5% (y=1382)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import *
W, H, FOOT = 1024, 2048, 1382
def torn(y, amp, seed, f=1.0, x0=-20, x1=W+20):
    x = np.arange(x0, x1+1, 6.0); return np.stack([x, y+amp*noise(x/190*f+seed, x*0+seed*3.1)+amp*.4*noise(x/47*f+seed, x*0+seed*7)], 1)
def below(l): return np.concatenate([l, [(l[-1, 0], H+20), (l[0, 0], H+20)]])
def base(cols, ys, seed):                                # 하늘: 손으로 자른 색 띠
    c = Canvas(W, H, line=12, ss=2, seed=seed, wob=2.2); c.a[..., 3] = 1; c.a[..., :3] = np.array(rgb(cols[0]))/255
    for k, (col, y) in enumerate(zip(cols[1:], ys)): c.fill(below(torn(y, 46, seed+k*3.3)), col, wob=0)
    g = c._grain(); c.a[..., :3] *= 1+g[..., None]*.03; return c
def moon(c, x, y, r, col, rim, dark):
    for k, op in ((1.42, .16), (1.2, .28)): c.fill(ell(x, y, r*k), rim, op)
    c.fill(ell(x, y, r), col); M = c.mask(ell(x, y, r)); f = np.zeros((H*2, W*2), np.float32); f[M[1], M[2]] = M[0]; old = c.clip; c.clip = f
    c.dots_tone(x-r*.3, y-r*.3, x+r, y+r, 17, .2, 8.2, dark, op=.9)
    for a, b, q in ((-.42, -.34, .2), (.26, -.52, .12), (-.1, .16, .27), (.44, .06, .15), (-.52, .36, .1)): c.fill(ell(x+a*r, y+b*r, q*r, q*r*.86), dark, .55); c.stroke([(x+(a-q*.8)*r, y+(b+q*.5)*r), (x+a*r, y+(b+q*.9)*r), (x+(a+q*.9)*r, y+(b+q*.2)*r)], 7, dark)
    c.clip = old
def cloud(c, x, y, l, w, col, op=1): c.stroke([(x-l/2, y+8), (x-l*.1, y-5), (x+l/2, y+4)], w, col, a=.02, b=.02, op=op); c.stroke([(x-l*.3, y+w*.5), (x+l*.05, y+w*.42), (x+l*.36, y+w*.56)], w*.6, col, a=.02, b=.02, op=op)
def tree(c, x, y, h, w, col, seed, lean=0, depth=4, leaf=None):   # 뒤틀린 맨가지 나무
    R = random.Random(seed)
    def br(px, py, a, l, w, d):
        p = [(px, py)]; b = a
        for _ in range(3): b += R.uniform(-.3, .3); px += math.cos(b)*l/3; py += math.sin(b)*l/3; p.append((px, py))
        c.stroke(curve(p, step=2.5), w, col, a=1, b=.42 if d else 0, peak=.02, wob=1.4)
        if d:
            for s in (-1, 1): br(px, py, b+s*R.uniform(.28, .72), l*R.uniform(.58, .8), w*.52, d-1)
            if R.random() < .7: q = p[2]; br(q[0], q[1], b+R.choice((-1, 1))*R.uniform(.7, 1.1), l*.5, w*.36, max(0, d-2))
    br(x, y, -math.pi/2+lean, h*.46, w, depth)
    for s in (-1, 1): c.stroke([(x+s*w*.1, y-w*1.6), (x+s*w*.5, y-w*.3), (x+s*w*1.5, y+w*.25)], w*.8, col, a=1, b=0, peak=.05)
def pine(c, x, y, h, w, col, seed):
    R = random.Random(seed); n = max(5, int(h/62)); L, r = [], []
    for i in range(n+1):
        t = i/n; q = w*(.1+.9*t)*R.uniform(.82, 1.12); yy = y-h*(1-t); r.append((x+q, yy+h/n*.75, 1)); r.append((x+q*.5, yy+h/n*.62, 1)); L.append((x-q*R.uniform(.86, 1.1), yy+h/n*.75, 1)); L.append((x-q*.5, yy+h/n*.62, 1))
    c.fill([(x, y-h-20, 1)]+r+L[::-1], col); c.fill(poly((x-w*.1, y-20), (x+w*.1, y-20), (x+w*.13, y+30), (x-w*.13, y+30)), col)
def eyes(c, L, col="#ffd45a"):
    for x, y, s, a in L:
        for q in (-1, 1): c.fill(tf(curve([(-9*s, 0, 1), (0, -5*s), (9*s, -1*s, 1), (0, 5*s)], True), x+q*13*s, y+q*a, q*a*1.4), col, wob=.4)
def grass(c, l, col, seed, n=60, h=(16, 44), w=9, x0=0, x1=W):
    R = random.Random(seed)
    for _ in range(n):
        x = R.uniform(x0, x1); i = min(len(l)-1, max(0, int((x-l[0, 0])/6))); y = l[i, 1]+4; g = R.uniform(*h); c.stroke([(x, y), (x+R.uniform(-4, 6), y-g*.6), (x+R.uniform(-14, 16), y-g)], w*R.uniform(.7, 1.2), col, a=1, b=0, peak=.05)
def ledge(c, top, face, lit, seed, stones=None):         # 주인공이 선 땅
    l = torn(FOOT-34, 14, seed, 1.0); c.edge(below(l), 15, thin=1); c.fill(below(l), top, wob=0); R = random.Random(int(seed*10))
    m = torn(FOOT+70, 34, seed+2, 1.6); c.fill(below(m), face, wob=0); c.fill(below(torn(FOOT+190, 60, seed+4, 2.2)), INK, wob=0)
    c.hatch(torn(FOOT+186, 60, seed+4, 2.2)[::2], 0, -62, 15, 26, jit=.6); c.hatch(m, 0, 34, 10, 34, jit=.7)
    for _ in range(9): x = R.uniform(40, 980); y = R.uniform(FOOT-8, FOOT+52); q = R.uniform(40, 110); c.stroke([(x-q/2, y+3), (x, y-3), (x+q/2, y+2)], R.uniform(7, 12), lit, a=.05)
    return l
def rock(c, x, y, w, h, a, b, seed):
    R = random.Random(seed); p = [(x-w*.5, y, 1), (x-w*.46, y-h*.5, 1), (x-w*.2, y-h*R.uniform(.85, 1), 1), (x+w*.16, y-h*R.uniform(.86, 1), 1), (x+w*.42, y-h*.56, 1), (x+w*.52, y, 1)]
    c.part(p, a, b, (w*.12, h*.1), lambda q: (q.fill([(x+w*.1, y-h*1.1, 1), (x+w*.6, y-h*.6, 1), (x+w*.6, y+9, 1), (x-w*.02, y+9, 1), (x+w*.14, y-h*.5, 1)], INK), q.hatch([(x+w*.13, y-h*.9), (x+w*.14, y-h*.5), (x, y)], -w*.16, 2, 8, max(10, h*.13))))
def front(c, seed, col=INK):                             # 화면 앞을 가리는 검은 틀
    for s in (0, 1):
        x = -30 if s == 0 else W+30; q = 1 if s == 0 else -1; c.fill([(x-q*40, 700, 1), (x+q*36, 800), (x+q*52, 1000), (x+q*42, 1250), (x+q*120, 1430), (x+q*240, 1560), (x+q*330, 1700), (x-q*40, 1760, 1)], col)
        for y, l, d in ((820, 210, -120), (900, 150, 30), (1010, 180, -60), (1130, 120, -80)): p = [(x+q*20, y), (x+q*(30+l*.4), y+d*.3), (x+q*(30+l*.75), y+d*.55), (x+q*(30+l), y+d)]; c.stroke(p, 34, col, a=1, b=0, peak=.05); c.stroke([p[1], (p[1][0]+q*30, p[1][1]+44), (p[1][0]+q*76, p[1][1]+70)], 15, col, a=1, b=0, peak=.05); c.stroke([p[2], (p[2][0]+q*14, p[2][1]-40), (p[2][0]+q*8, p[2][1]-84)], 12, col, a=1, b=0, peak=.05)
def forest():
    c = base(["#16282c", "#1b3337", "#234345", "#2f5852", "#40705e"], [330, 640, 900, 1120], 3); R = random.Random(1)
    for _ in range(46): x, y = R.uniform(0, W), R.uniform(0, 760); c.fill(ell(x, y, R.uniform(1.4, 3.6)), "#c9d8b0", .8)
    moon(c, 512, 950, 318, "#ece5b8", "#8fae7a", "#c4bd84"); cloud(c, 220, 800, 520, 40, "#2f5852"); cloud(c, 840, 1060, 560, 46, "#40705e"); cloud(c, 760, 700, 380, 26, "#234345")
    for i in range(13): pine(c, i*88+R.uniform(-20, 20)-20, 1330, R.uniform(260, 430)*(1+.5*abs(i-6)/6), R.uniform(54, 76), "#24453f", i)
    # 무너진 감시탑
    t = [(706, 1330, 1), (716, 980, 1), (700, 976, 1), (700, 926, 1), (726, 926, 1), (726, 948, 1), (752, 948, 1), (754, 922, 1), (782, 924, 1), (780, 950, 1), (806, 962, 1), (812, 1004, 1), (842, 1040, 1), (850, 1330, 1)]; c.fill(t, "#182e2d"); c.fill([(762, 1010, 1), (774, 992), (788, 1010, 1), (788, 1052, 1), (762, 1052, 1)], "#ffc24a")
    for i in range(9): pine(c, i*134+R.uniform(-26, 26)-30, 1370, R.uniform(300, 470)*(.75+.7*abs(i-4)/4), R.uniform(74, 104), "#162a29", 40+i)
    tree(c, 128, 1390, 900, 74, INK, 5, .1, 5); tree(c, 912, 1390, 820, 66, INK, 11, -.12, 5)
    eyes(c, [(66, 1246, 1.5, 6), (206, 1296, 1.0, 5), (868, 1270, 1.3, 6), (968, 1190, 1.0, 5)])
    l = ledge(c, "#5b6b45", "#3f4d36", "#82925c", 2.2); grass(c, l, INK, 3, 46, (22, 50), 10); grass(c, l+(0, 26), "#36432d", 4, 40, (18, 36), 9)
    rock(c, 206, 1420, 190, 116, "#6f7264", "#4a4d44", 2); rock(c, 836, 1412, 130, 78, "#6f7264", "#4a4d44", 5)
    c.part(tf([(-44, 60, 1), (-44, -40), (-28, -74), (0, -86), (28, -74), (44, -40), (44, 60, 1)], 726, 1388, 8), "#74756a", "#4d4f47", (12, 6), lambda q: (q.fill(tf([(14, -90), (60, -60), (60, 70), (8, 70), (22, -10)], 726, 1388, 8), INK), q.stroke(tf(curve([(-12, -52), (-12, 14)]), 726, 1388, 8), 10, a=1, b=1), q.stroke(tf(curve([(-30, -30), (6, -30)]), 726, 1388, 8), 10, a=1, b=1)))
    front(c, 1); return c
def swamp():
    c = base(["#2a1a22", "#46252a", "#6b3329", "#94492a", "#b9652f"], [320, 600, 860, 1090], 7); R = random.Random(2)
    moon(c, 512, 960, 310, "#f3c06a", "#d9803a", "#d98a3c"); cloud(c, 260, 840, 620, 44, "#94492a"); cloud(c, 800, 1010, 520, 50, "#b9652f"); cloud(c, 700, 640, 460, 30, "#6b3329"); cloud(c, 240, 560, 380, 24, "#46252a")
    c.fill(below(torn(1180, 26, 5)), "#6d3a2b", wob=0)
    for i, (x, h, w) in enumerate(((60, 560, 36), (236, 420, 26), (356, 300, 18), (690, 330, 20), (806, 460, 28), (980, 580, 38))): tree(c, x, 1210, h, w, "#4b2826", 60+i, R.uniform(-.14, .14), 4)
    c.fill(below(torn(1236, 6, 9)), "#3a2a2c", wob=0)              # 물
    for i in range(30): y = R.uniform(1250, 1370); x = R.uniform(0, W); q = R.uniform(50, 190)*(y-1100)/200; c.stroke([(x-q/2, y), (x, y-2), (x+q/2, y+1)], R.uniform(4, 9), "#c9763a" if abs(x-512) < 220 else "#6d4538", a=.02, b=.02)
    for x, y, h, a in ((176, 1352, 300, 6), (286, 1330, 200, -9), (842, 1344, 250, 8)): c.part(tf(poly((-13, 0), (13, 0), (11, -h), (-9, -h-10), step=6), x, y, a), "#5a4034", "#32231f", (8, 0), w=11)
    c.stroke([(182, 1090), (240, 1130), (292, 1140)], 9); c.stroke([(208, 1112), (208, 1140)], 6); c.part(poly((192, 1140), (226, 1140), (230, 1186), (188, 1186)), "#ffb53a", "#f07a1e", (0, 12), w=10, grain=0); c.part(poly((184, 1132), (234, 1132), (226, 1118), (192, 1118)), "#5b5560", "#2f2b35", (3, 3), w=8)
    tree(c, 122, 1400, 760, 76, INK, 23, .16, 5); tree(c, 924, 1400, 880, 72, INK, 29, -.1, 5); eyes(c, [(60, 1290, 1.4, 6), (962, 1262, 1.5, 6), (880, 1318, .9, 5)], "#d8f05a")
    l = ledge(c, "#75583f", "#54402f", "#a37c50", 5.2); grass(c, l, INK, 8, 40, (20, 60), 10); rock(c, 846, 1416, 170, 96, "#786454", "#4c3d35", 7)
    for x, h, a in ((196, 210, -7), (232, 260, 2), (262, 190, 9)): e = (x+a*4, 1410-h); c.stroke([(x, 1412), (x+a, 1410-h*.5), e], 16, a=1, b=1); c.stroke([(x, 1412), (x+a, 1410-h*.5), e], 6, "#8a7a4a", a=1, b=1); c.part(tf([(-14, 36), (-15, -30), (0, -46), (15, -30), (14, 36), (0, 46)], e[0], e[1]+24, a), "#7a4c32", "#4a2c22", (7, 3), w=11)
    front(c, 2); return c
def frost():
    c = base(["#171b2c", "#1f2740", "#2b3855", "#3d4f6e", "#566b88"], [330, 640, 900, 1130], 11); R = random.Random(3)
    for _ in range(60): x, y = R.uniform(0, W), R.uniform(0, 900); c.fill(ell(x, y, R.uniform(1.4, 4)), "#dfe8f2", .8)
    moon(c, 512, 940, 322, "#dfe8ee", "#7f9ab8", "#a9bccd"); cloud(c, 200, 1010, 520, 46, "#3d4f6e"); cloud(c, 850, 860, 540, 40, "#3d4f6e")
    # 달을 가린 군주의 그림자
    c.oy = -196
    B = "#22293f"; c.fill([(270, 1700, 1), (322, 1210), (380, 1110), (444, 1078), (470, 1030), (470, 960), (512, 930), (554, 960), (554, 1030), (580, 1078), (644, 1110), (702, 1210), (754, 1700, 1)], B)
    for s in (-1, 1):
        for q, w in (([(512+s*30, 965), (512+s*90, 930), (512+s*136, 860), (512+s*132, 780)], 40), ([(512+s*100, 918), (512+s*160, 900), (512+s*204, 840)], 26), ([(512+s*134, 850), (512+s*106, 812), (512+s*104, 774)], 20)): c.stroke(q, w, B, a=1, b=0, peak=.05)
        c.fill(tf(curve([(-19, 5, 1), (0, -8), (19, -9, 1), (4, 9)], True), 512+s*22, 996, 0, 1, (0, 0), s < 0), "#ff4a34"); c.stroke([(512+s*150, 1106), (512+s*170, 1070), (512+s*174, 1040)], 20, B, a=1, b=0, peak=.05)
    c.oy = 0
    c.fill(below(torn(1206, 34, 4)), "#3a4a68", wob=0)
    for x, h, w, brk in ((70, 520, 74, 0), (214, 380, 60, 1), (806, 420, 62, 1), (956, 560, 78, 0)):   # 무너진 기둥
        y = 1330; top = [(x-w*.5, y-h, 1), (x-w*.2, y-h+36*brk, 1), (x+w*.1, y-h-20*brk, 1), (x+w*.5, y-h+50*brk, 1)]; c.part([(x-w*.5, y, 1)]+top+[(x+w*.5, y, 1)], "#4a5a78", "#2f3b55", (16, 4), lambda q, x=x, w=w, y=y, h=h: (q.fill([(x+w*.12, y-h-30, 1), (x+w*.6, y-h-30, 1), (x+w*.6, y+9, 1), (x+w*.08, y+9, 1)], "#20283d"), [q.stroke([(x+k*w, y-h+40), (x+k*w, y-10)], 7, "#2f3b55", a=1, b=1) for k in (-.28, -.08)]), w=12)
        if not brk: c.part(poly((x-w*.75, y-h-34), (x+w*.75, y-h-38), (x+w*.62, y-h+8), (x-w*.62, y-h+8), step=5), "#5d6e8c", "#364360", (8, 10), w=12)
    c.fill(below(torn(1318, 18, 8)), "#2a344d", wob=0); tree(c, 40, 1400, 700, 60, INK, 31, .14, 4); tree(c, 990, 1400, 640, 58, INK, 37, -.16, 4); eyes(c, [(150, 1290, 1.2, 6), (900, 1296, 1.3, 6)], "#9fe4ff")
    l = ledge(c, "#a7b4c4", "#66748a", "#dfe8f0", 8.2); rock(c, 214, 1420, 200, 128, "#7c8799", "#4d576b", 4); rock(c, 832, 1414, 150, 86, "#7c8799", "#4d576b", 9)
    for x, y, w in ((206, 1312, 128), (828, 1338, 96)): c.part([(x-w*.5, y+10), (x-w*.3, y-14), (x, y-20), (x+w*.36, y-8), (x+w*.5, y+14), (x+w*.2, y+8), (x, y+20), (x-w*.22, y+8)], "#e6edf3", "#b4c1d0", (6, 7), w=10)
    c.stroke([(720, 1408), (738, 1290), (752, 1170)], 22, a=1, b=1); c.stroke([(720, 1408), (738, 1290), (752, 1170)], 9, "#8f97a3", a=1, b=1); c.stroke([(700, 1236), (742, 1244), (786, 1254)], 22, a=1, b=1); c.stroke([(704, 1237), (742, 1244), (782, 1253)], 9, "#b98a3c", a=1, b=1)
    front(c, 3); return c
def room():
    """장비·도감 탭 뒤: 마법사의 탑 안. 창으로 달빛이 든다"""
    c = Canvas(576, 1008, line=9, ss=2, seed=41, wob=1.6); c.a[..., 3] = 1; c.a[..., :3] = np.array(rgb("#37303f"))/255; R = random.Random(9)
    for j in range(24):
        y = j*44; x = -R.uniform(0, 60)
        while x < 576: w = R.uniform(62, 112); c.fill(poly((x+4, y+4), (x+w-4, y+3), (x+w-5, y+40), (x+3, y+41), step=8), R.choice(("#3f3848", "#443c4e", "#3b3444", "#49414f"))); x += w
    c.part([(166, 520, 1), (166, 220), (206, 130), (288, 84, 1), (370, 130), (410, 220), (410, 520, 1)], "#1b2740", None, w=20, inside=lambda q: (q.fill(ell(300, 280, 86), "#ece5b8"), q.dots_tone(270, 240, 390, 380, 13, .2, 6, "#c4bd84"), q.fill(poly((166, 430), (420, 400), (420, 530), (160, 530)), "#121a2c"), q.stroke([(288, 80), (288, 300), (288, 530)], 16, a=1, b=1), q.stroke([(160, 330), (288, 330), (420, 330)], 14, a=1, b=1)))
    c.edge([(166, 520, 1), (166, 220), (206, 130), (288, 84, 1), (370, 130), (410, 220), (410, 520, 1)], 9, "#6a6072", thin=.9)
    for x0, y0 in ((8, 300), (8, 470), (438, 300), (438, 470)):
        x = x0+10
        while x < x0+116: w = R.uniform(12, 24); h = R.uniform(56, 100); c.part(poly((x, y0), (x+w, y0), (x+w-1, y0-h), (x+1, y0-h), step=5), R.choice(("#6a2f33", "#33506a", "#4f5f38", "#7a5a30", "#4a3a5e")), None, w=6); x += w+1
        c.part(poly((x0-20, y0), (x0+134, y0), (x0+134, y0+16), (x0-20, y0+16), step=5), "#6b4c34", "#40291d", (0, 7), w=8)
    for x, y in ((92, 214), (486, 214)): c.part(poly((x-12, y), (x+12, y), (x+12, y-46), (x-12, y-46), step=5), "#e8dfc6", "#a89c80", (6, 0), w=8); c.paste("fireball", x, y-72, 66, 90-0, 3)
    c.fill(poly((0, 700), (576, 690), (576, 1010), (0, 1010)), "#241d2b"); c.edge(poly((-20, 700), (600, 690), (600, 1030), (-20, 1030)), 10, thin=1)
    for k in range(-6, 7): c.stroke([(288+k*40, 700), (288+k*90, 850), (288+k*150, 1010)], 7, a=1, b=1)
    return c
IT = {"scene_forest": forest, "scene_swamp": swamp, "scene_frost": frost, "lobby_back": room}
def job(n): IT[n]().image().convert("RGB").save(f"{OUT}/{n}.png")
if __name__ == "__main__":
    import time; from multiprocessing import Pool
    t = time.time(); names = [n for n in IT if len(sys.argv) < 2 or n in sys.argv[1:]]
    with Pool(min(4, len(names))) as p: p.map(job, names, chunksize=1)
    print(len(names), round(time.time()-t, 1)); S = Image.new("RGB", (2000, 1000)); wz = Image.open(OUT+"/player.png")
    for k, n in enumerate(IT):
        i = Image.open(f"{OUT}/{n}.png"); i = i.resize((500, int(i.height*500/i.width)))
        if k < 3: h = wz.resize((210, 245), Image.LANCZOS); i.paste(h, (145, 675-226), h)
        S.paste(i, (k*500, 0))
    S.save(OUT+"/s_scene.png")
