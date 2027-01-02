"""2~5챕터의 새 얼굴들. 몬스터: 밤송이·갓머리·달해파리·그믐늑대 / 보스: 안개깃(부엉이)·바위등(거북)·달두꺼비·그믐나무
기존 몬스터와 같은 규칙: 어두운 통짜 몸, 크림색 눈, 외곽선 없음. 맵의 속성은 등에 진 것과 틈의 색으로만 드러난다"""
import sys, os; sys.path.insert(0, "C:/AI/p3d")
import elem; from elem import *
OUT = "C:/AI/out/beasts"; os.makedirs(OUT, exist_ok=True)
FD = {**FADE, "grass": "#6f8a86"}; ACC = {"grass": (MOSS[0], MOSS[1], MOSS[2], "#d9e6a8"), "water": W_, "frost": ("#7f9fb4", "#b9d3e2", "#e4f0f4", "#ffffff"), "fire": F_}
SPOT = {"grass": (RED2, RED, "#e39a7d"), "water": W_[:3], "frost": ("#8fb0c4", "#c4dae6", "#f0f7f8"), "fire": F_[:3]}
def along(pts, n, a=0.0, b=1.0): p = curve(pts, step=2.0); return [tuple(p[int(t*(len(p)-1))][:2]) for t in np.linspace(a, b, n)]
def moss(c, pts, k=1.0, seed=1, gap=13, d=10, up=1.0):    # 윗면을 따라 난 풀
    p = curve(pts, step=1.0); R = random.Random(seed); L = len(p)
    for i in range(4, L-4, max(2, int(gap*k))): x, y = p[i][:2]; e = min(1, min(i, L-i)/(L*.16)+.35); [c.br([(x+R.uniform(-2, 2), y+12*k), (x+q*k, y-(12+R.random()*15)*k*e*up)], 6.4*k, 1.6, MOSS[R.randrange(3)]) for q in (-d, 0, d)]
def behind(c, e, pts, k, f, n=4, seed=3, a=.1, b=.9):     # 몸 뒤에서 피어오르는 것
    R = random.Random(seed)
    for i, (x, y) in enumerate(along(pts, n, a, b)):
        if e == "fire": h = R.uniform(.8, 1.25)*k; tongue(c, x, y+10*k, (46+((i*7) % 3-1)*(0, 7, -7)[f])*h, 26*h, (x-along(pts, 3)[1][0])*.05*k+(3, -4, 4)[f]*k)
        if e == "water" and i % 2 == 0: bob(c, x+R.uniform(-8, 8)*k, y-(13+R.random()*12)*k-(0, 3, 1)[f], R.uniform(4, 7)*k)
def mantle(c, e, pts, depth, k=1.0, seed=3, lumps=7):     # 등에 진 것
    if e == "grass": moss(c, pts, k, seed)
    if e == "water": pour(c, pts, depth*1.15, seed, 4, lumps)
    if e == "frost": snow(c, pts, depth, seed, 5, lumps)
def vein(k, e, P, w): [crack(k, p, w) if e == "fire" else [k.stroke(p, w*m, col, a=.35, b=.15, peak=.35) for m, col in ((1.9, W_[0]), (1.2, W_[1]), (.55, W_[2]))] if e == "water" else k.stroke(p, w*.9, DK2, a=.4, b=.3) for p in P]
def eyes(c, L, glow=None):
    for x, y, r in L:
        if glow: c.fill(ell(x, y, r*1.22, r*1.34, n=100), glow, .38, wob=0)
        c.fill(ell(x, y, r, r*1.12, n=100), EYE); c.fill(ell(x+r*.15, y+r*.18, r*.36, r*.52, n=50), DK)
GLOW = {"grass": "#ffcf6a", "water": "#a8e6f4", "frost": "#dff2f8", "fire": "#ff9a4a"}
# ================================================================ 일반 몬스터
def burr(e, f=0, roll=False):
    """밤송이: 가시투성이 밤송이에 짧은 발이 달렸다. 몸을 말고 굴러온다"""
    c = Fog(320, 330, seed=31); w = (0, 1, -1)[f]; b = (0, -6, -6)[f] if not roll else 0; X, Y, A = 160, 186, ACC[e]; R = random.Random(5)
    if not roll:
        for x, d in ((128, w), (192, -w)): y = 308-max(0, d)*16; c.fill([(x-17, y-34, 1), (x+17, y-34, 1), (x+20, y-5), (x+22, y+2, 1), (x-22, y+2, 1), (x-20, y-5)], DK3)
    c.oy = b
    def ring(r0, r1, n, w0, seed, col, tip, t0=.62):
        R = random.Random(seed)
        for i in range(n):
            a = (i+R.uniform(-.25, .25))/n*math.tau; L = r1*R.uniform(.9, 1.1); ca, sa = math.cos(a), math.sin(a); P = lambda r, s=0: (X+ca*r-sa*s, Y+sa*r+ca*s)
            c.fill([P(r0, -w0)+(1,), P(L)+(1,), P(r0, w0)+(1,)], col); m = r0+(L-r0)*t0; c.fill([P(m, -w0*(1-t0)*1.02)+(1,), P(L+1)+(1,), P(m, w0*(1-t0)*1.02)+(1,)], tip)
    Q = ("#5f86a0", "#8fb4ca") if e == "frost" else (A[0], A[1]); ring(70, 138, 26, 13, 1, DK, Q[1]); ring(64, 116, 22, 13, 2, DK3, Q[0])
    def ins(k):
        if e == "fire": k.glow(X, Y+80, 130, "#c2512a", .55); [crack(k, p, 4.4) for p in ([(96, 232), (112, 212), (104, 192)], [(222, 236), (210, 214), (220, 196)], [(150, 262), (160, 244), (152, 232)])]
        if e == "water": tide(k, 50, 270, Y+46, 4, 2, f*1.4)
    c.part(ell(X, Y, 90, 88, n=90), DK, None, inside=ins)
    for i, (x, y) in enumerate(((104, 138), (130, 120), (162, 114), (196, 122), (218, 142), (84, 176), (236, 178), (146, 142), (178, 140))):   # 앞쪽 가시
        a = math.atan2(y-Y-30, x-X); c.fill([(x-math.sin(a)*8, y+math.cos(a)*8, 1), (x+math.cos(a)*25, y+math.sin(a)*25, 1), (x+math.sin(a)*8, y-math.cos(a)*8, 1)], A[1] if i % 2 else A[2])
    if e == "frost": snow(c, [(96, 130), (124, 106), (160, 97), (196, 106), (224, 130)], 26, 4, 6, 6)
    if e == "water": drop(c, 92, 120, 7); drop(c, 236, 126, 6); bob(c, 160, 40+(0, 4, 2)[f], 7)
    if e == "fire": [spark(c, x, y, r) for x, y, r in (((60, 60, 4), (262, 70, 3.4)), ((70, 46, 3.4), (250, 52, 4)), ((52, 50, 3.6), (270, 56, 3.6)))[f]]
    if e == "grass": c.br([(160, 100), (164, 62)], 8, 5, "#5a4a42"); leaf(c, 163, 66, 44, 13, -28, MOSS[1], MOSS[0]); leaf(c, 163, 66, 38, 12, -156, MOSS[2], MOSS[0])
    cfade(c, .62, FD[e], .4 if e != "water" else .16)
    if roll: c.stroke([(118, 196), (132, 204), (146, 196)], 6, EYE, a=.5, b=.5); c.stroke([(176, 196), (190, 204), (204, 196)], 6, EYE, a=.5, b=.5)
    else: eyes(c, ((130, 190, 15), (188, 188, 18)))
    return c.image(2)
def cap(e, f=0, baby=False):
    """갓머리: 커다란 갓을 눌러쓴 버섯. 쓰러지면 아기 버섯 둘로 갈라진다"""
    c = Fog(340, 340, seed=33); w = (0, 1, -1)[f]; b = (0, -5, -5)[f]; X = 170; S = SPOT[e]
    for x, d in ((142, w), (198, -w)): y = 324-max(0, d)*16; c.fill([(x-16, y-40, 1), (x+16, y-40, 1), (x+20, y-5), (x+23, y+2, 1), (x-23, y+2, 1), (x-20, y-5)], DK3)
    c.oy = b; t = w*3
    def body(k):
        if e == "fire": k.glow(X, 330, 110, "#c2512a", .6); [crack(k, p, 4) for p in ([(136, 300), (142, 282), (134, 268)], [(204, 302), (198, 284), (208, 266)])]
        if e == "water": tide(k, 90, 250, 284, 4, 2, f*1.4)
    c.part([(128, 170, 1), (122, 236), (110, 288), (124, 308), (170, 314), (216, 308), (230, 288), (218, 236), (212, 170, 1)], DK, None, inside=body)
    top = [(40+t, 168), (66+t, 104), (112+t, 58), (170+t, 42), (228+t, 58), (274+t, 104), (300+t, 168)]
    behind(c, e, top, 1.0, f, 5)
    c.fill([(26+t, 190), (60+t, 212), (110+t, 224), (170+t, 228), (230+t, 224), (280+t, 212), (314+t, 190), (240+t, 172), (100+t, 172)], DK3)
    for i in range(-5, 6): c.stroke([(X+t+i*12, 190), (X+t+i*24, 216-abs(i)*2.4)], 3.4, DK2, a=.3, b=.3)
    def ins(k):
        if e != "frost":
            for x, y, a_, b_ in ((96, 128, 25, 21), (164, 88, 27, 21), (240, 116, 22, 20), (150, 158, 20, 13), (214, 168, 24, 13), (56, 174, 17, 12), (292, 172, 15, 13)): k.fill(ell(x+t, y, a_, b_, -6), S[0]); k.fill(ell(x+t-1, y-2, a_*.8, b_*.78, -6), S[1]); k.fill(ell(x+t-a_*.2, y-b_*.28, a_*.34, b_*.28, -10), S[2])
        k.stroke([(24+t, 190), (100+t, 212), (170+t, 218), (240+t, 212), (316+t, 190)], 9, S[0] if e != "frost" else S_[0], a=.3, b=.3)
    c.part([(22+t, 186, 1), (34+t, 138), (74+t, 84), (118+t, 54), (170+t, 42), (222+t, 54), (266+t, 84), (306+t, 138), (318+t, 186, 1), (250+t, 206), (170+t, 212), (90+t, 206)], DK, None, inside=ins)
    if e == "frost": snow(c, [(34+t, 146), (66+t, 92), (114+t, 56), (170+t, 42), (226+t, 56), (274+t, 92), (306+t, 146)], 52, 7, 7, 8); [ice(c, x+t, 204-abs(x-170)*.05, l, 5) for x, l in ((66, 18), (112, 26), (228, 24), (274, 17))]
    if e == "water": pour(c, [(44+t, 130), (76+t, 84), (118+t, 54), (170+t, 42), (222+t, 54), (264+t, 84), (296+t, 130)], 24, 5, 4, 7); [drop(c, x+t, y+(0, 5, 2)[f], r) for x, y, r in ((48, 220, 6), (292, 222, 7), (246, 234, 4.6))]
    if e == "grass": moss(c, [(70+t, 92), (116+t, 56), (170+t, 44), (224+t, 56), (270+t, 92)], .8, 4, 20)
    cfade(c, .66, FD[e], .4 if e != "water" else .16); eyes(c, ((144, 252, 14), (196, 250, 17))); return c.image(2)
def jelly(e, f=0):
    """달해파리: 안개 속을 떠다니는 해파리. 멀찍이서 빛방울을 쏜다"""
    c = Fog(340, 420, seed=35); A = ACC[e]; q = (0, 1, -1)[f]; X = 170; sw = lambda x, y, p=0: x+math.sin(y/34+p+f*2.1)*(y-196)*.11
    for i, (x, L, w0) in enumerate(((84, 138, 9), (116, 188, 12), (150, 158, 11), (188, 196, 12), (222, 164, 11), (254, 130, 9))):
        P = [(sw(x+(170-x)*.12*(y/L), 200+y, i*1.3), 200+y) for y in np.linspace(0, L, 9)]; c.br(P, w0*1.5, 3, DK if i % 2 else DK2)
        for m in (4, 7): orb_ = P[m]; (ice(c, orb_[0], orb_[1]-4, 15, 4.4) if e == "frost" else leaf(c, orb_[0], orb_[1], 21, 6.4, 40 if i % 2 else 140, MOSS[1+m % 2]) if e == "grass" else bob(c, orb_[0], orb_[1], 5) if e == "water" else spark(c, orb_[0], orb_[1], 4))
    d = q*4; top = [(36-d, 180), (54-d, 108), (104, 56+d), (170, 38+d), (236, 56+d), (286+d, 108), (304+d, 180)]; behind(c, e, top, .9, f, 5)
    for i in range(7): x = 52+i*39.5; c.fill(ell(170+(x-170)*(1+d*.006), 202, 24, 20), DK2 if i % 2 else DK)
    def ins(k):
        k.glow(X, 190, 120, {"grass": "#7fa06a", "water": "#3f9cc0", "frost": "#a9c8da", "fire": "#c2512a"}[e], .55)
        vein(k, e if e in ("fire", "water") else "grass", ([(104, 92), (88, 130), (84, 176)], [(236, 92), (252, 130), (256, 176)], [(170, 66), (166, 88)]), 4.4)
    c.part([(28-d, 204, 1), (36-d, 138), (66-d, 84), (112, 50+d), (170, 38+d), (228, 50+d), (274+d, 84), (304+d, 138), (312+d, 204, 1), (250, 194), (170, 200), (90, 194)], DK, None, inside=ins)
    for i in range(8): x = 44+i*36; c.fill(ell(170+(x-170)*(1+d*.006), 198-abs(i-3.5)*.4, 6.4, 7), A[2]); c.fill(ell(170+(x-170)*(1+d*.006)-1, 196, 2.8, 3), A[3])
    mantle(c, e, [(60-d, 96), (106, 55+d), (170, 38+d), (234, 55+d), (280+d, 96)], 25, .85, 5, 6)
    eyes(c, ((138, 144, 16), (202, 142, 19)), GLOW[e]); return c.image(2)
def wolf(e, f=0):
    """그믐늑대: 낮게 엎드려 떼로 달려드는 늑대. 등의 갈기가 곤두서 있다"""
    c = Fog(460, 360, seed=37); A = ACC[e]; w = (0, 1, -1)[f]; b = (0, -6, 3)[f]
    for h, k in ((0, DK3),): c.part([(330, 190+w*3, 1), (372, 168+w*7), (408, 118+w*10), (446, 104+w*12, 1), (440, 150+w*10), (452, 178+w*9, 1), (424, 206+w*7), (430, 232+w*5, 1), (384, 240+w*3), (332, 236, 1)], k)       # 꼬리
    if e == "fire": tongue(c, 440, 120+w*11, 46, 26, 8)
    L = ((178, 262, 168, 1, 0), (222, 262, 226, -1, 0), (318, 250, 332, 1, 1), (352, 244, 372, -1, 1))
    for x0, y0, x1, d, back in L:
        z = d*w; y = 342-max(0, z)*20; X1 = x1+z*12
        if back: c.br([(x0-6, y0-26), (x0+18, y0+16), (x1-4+z*4, y0+44), (X1, y-8)], 46, 13, DK3)
        else: c.br([(x0, y0-20), (x0-2, y0+30), (X1, y-8)], 34, 15, DK3)
        c.fill([(X1-20, y-13, 1), (X1+10, y-13, 1), (X1+13, y, 1), (X1-26, y, 1)], DK3)
    c.oy = b; back = [(150, 134), (200, 108), (250, 118), (306, 134), (352, 168)]; behind(c, e, back, 1.0, f, 5)
    c.part([(126, 200), (140, 142), (196, 108), (252, 120), (312, 134), (362, 176), (366, 222), (336, 250), (286, 240), (236, 258), (176, 282), (132, 258)], DK, None, inside=lambda k: (vein(k, e if e in ("fire", "water") else "grass", ([(300, 150), (322, 182), (310, 214)], [(262, 226), (282, 206), (308, 212)]), 5.4), tide(k, 90, 400, 238, 4, 3, f*1.3) if e == "water" else None, [k.stroke([(x, y), (x+9, y+16)], 4.4, DK2, a=.4, b=.2) for x, y in ((262, 142), (284, 150), (256, 176), (338, 186))]))
    R = random.Random(4)
    for i, (x, y) in enumerate(along(back, 11, .02, .86)): h = (40-abs(i-3)*3.4)*R.uniform(.85, 1.1); c.fill([(x-19, y+14, 1), (x+h*.62, y-h*.72-(0, 4, 2)[f], 1), (x+20, y+18, 1)], DK if i % 2 else DK3); (c.fill([(x+h*.24, y-h*.20, 1), (x+h*.62, y-h*.72-(0, 4, 2)[f], 1), (x+h*.42, y-h*.10, 1)], A[1]) if e != "fire" else None)
    hx, hy = 132, 176+w*3; H = lambda P: [(hx+x, hy+y)+tuple(z) for x, y, *z in P]
    for i, a in enumerate(np.linspace(-.9, 2.25, 9)): r = 84+(i % 2)*13; c.fill([(hx+16+math.cos(a-.24)*50, hy+8+math.sin(a-.24)*50, 1), (hx+16+math.cos(a)*r, hy+8+math.sin(a)*r, 1), (hx+16+math.cos(a+.24)*50, hy+8+math.sin(a+.24)*50, 1)], DK2)         # 목 갈기
    c.part(H([(30, -42, 1), (44, -96, 1), (74, -60), (72, -14, 1)]), DK3); c.part(H([(-18, -42, 1), (-8, -106, 1), (26, -76), (30, -34, 1)]), DK); c.fill(H([(-8, -48, 1), (-3, -88, 1), (16, -70), (18, -42, 1)]), A[0])
    c.part(H([(-40, -30), (-4, -52), (40, -46), (74, -14), (76, 28), (46, 60), (4, 66), (-34, 62), (-82, 66), (-112, 56, 1), (-118, 38), (-104, 26, 1), (-66, 8)]), DK)
    c.fill(H([(-120, 30, 1), (-108, 18), (-92, 24), (-98, 40)]), DK3); c.stroke(H([(-108, 54), (-70, 46), (-30, 50), (4, 40)]), 4.6, DK2, a=.2, b=.3); [c.fill(H([(x, 49, 1), (x+13, 48, 1), (x+5, 65, 1)]), EYE) for x in (-88, -60)]
    if e == "frost": snow(c, H([(-36, -32), (-4, -51), (36, -46), (66, -24)]), 17, 3, 4, 4); [ice(c, hx+x, hy+62, l, 5) for x, l in ((-40, 15), (-16, 21), (12, 14))]
    if e == "fire": crack(c, H([(26, -36), (34, -12), (24, 8)]), 5)
    if e == "water": drop(c, hx-30, hy+80, 7); drop(c, hx+30, hy+84, 5)
    if e == "grass": leaf(c, hx+30, hy-46, 28, 8, -66, MOSS[2], MOSS[0]); leaf(c, hx+26, hy-46, 24, 8, -140, MOSS[1], MOSS[0])
    cfade(c, .62, FD[e], .4 if e != "water" else .16)
    x, y = hx-10, hy-2; c.fill(ell(x, y, 17, 16, n=80), EYE); c.fill(ell(x-5, y+2, 5, 9, n=40), DK); c.fill([(x-26, y-2, 1), (x+20, y-17, 1), (x+14, y-27, 1), (x-28, y-16, 1)], DK)
    return c.image(2).transpose(Image.FLIP_LEFT_RIGHT)
# ================================================================ 보스
NECK = 0                                                  # 로비 풍경에서는 거북이 고개를 든다
def owl(e, f=0):
    """안개깃: 안개를 가르고 내려앉은 커다란 부엉이. 깃털을 부채꼴로 쏟아 낸다"""
    c = Fog(640, 724, seed=41, ss=2); c.oy = 22; w = (0, 1, -1)[f]; X = 320; A = ACC[e]; up = (0, -12, 10)[f]; R = random.Random(4)
    for s in (-1, 1):                                      # 반쯤 편 날개
        W = lambda P, s=s: [(X+s*x*.93, y+up*(x/300))+tuple(z) for x, y, *z in P]; arm = [(130, 300), (200, 214), (262, 166), (306, 120)]
        if e == "fire": [tongue(c, *W([(x, y)])[0], h, 34, s*8+(4, -5, 5)[f]) for x, y, h in ((180, 244, 62), (226, 202, 72), (268, 172, 62), (304, 134, 54))]
        for i, (x0, y0, x1, y1, t) in enumerate(((150, 320, 196, 606, 40), (176, 296, 242, 566, 42), (204, 262, 278, 510, 42), (232, 226, 302, 446, 40), (262, 190, 314, 374, 38), (286, 154, 318, 296, 34))):
            c.part(W([(x0-t, y0), (x1-t*.72, y1-46), (x1, y1, 1), (x1+t*.34, y1-60), (x0+t*.8, y0-8)]), DK3 if i % 2 else DK, None, inside=lambda k, x0=x0, y0=y0, x1=x1, y1=y1: (k.stroke(W([(x0, y0+40), ((x0+x1)/2, (y0+y1)/2), (x1-4, y1-26)]), 4, DK2, a=.4, b=.2), [k.stroke(W([(x1-30, y1-42+q*12), (x1+14, y1-52+q*12)]), 7, A[q], a=.2, b=.2, op=.9) for q in (0,)] if e != "grass" else k.stroke(W([(x1-30, y1-42), (x1+14, y1-52)]), 7, MOSS[0], a=.2, b=.2)))
        c.part(W([(110, 330), (150, 262), (206, 204), (262, 152), (304, 104, 1), (326, 128), (312, 190), (262, 250), (206, 318), (150, 392)]), DK)
        if e == "grass": moss(c, W(arm), 1.25, 7+s, 11)
        elif e != "fire": mantle(c, e, W(arm) if s > 0 else W(arm)[::-1], 38, 1.2, 5, 6)
        if e == "frost": [ice(c, *W([(x, y)])[0], l, 7) for x, y, l in ((196, 600, 26), (242, 560, 30), (278, 504, 26), (302, 440, 22))]
        if e == "water": [drop(c, *W([(x, y)])[0], r) for x, y, r in ((198, 634, 9), (246, 594, 8), (304, 472, 8))]
    for s in (-1, 1):                                      # 발
        x = X+s*66; c.br([(x, 600), (x, 676)], 44, 30, DK3); [c.br([(x+q*6, 672), (x+q*22, 690), (x+q*27, 698)], 15, 7, DK3) for q in (-1, 0, 1)]
    def ins(k):
        for r, y in enumerate(range(404, 640, 36)):
            for x in range(-4, 5): u = X+x*36+(r % 2)*18; k.stroke([(u-13, y), (u, y+14), (u+13, y)], 5.4, DK2 if (r+x) % 3 else A[0], a=.5, b=.5)
        if e == "fire": k.glow(X, 690, 250, "#c2512a", .55)
        if e == "water": tide(k, 130, 510, 582, 8, 3, w*1.1)
    c.part([(168, 440), (184, 330), (250, 268), (320, 254), (390, 268), (456, 330), (472, 440), (450, 556), (396, 636), (320, 660), (244, 636), (190, 556)], DK, None, inside=ins)
    for s in (-1, 1): c.part([(X+s*40, 190, 1), (X+s*88, 150), (X+s*150, 62+up*.4, 1), (X+s*172, 150), (X+s*158, 232, 1)], DK3); c.stroke([(X+s*96, 186), (X+s*126, 136), (X+s*146, 88+up*.4)], 9, A[1], a=.6, b=.15)       # 귀깃
    c.part([(150, 268), (164, 202), (226, 160), (320, 148), (414, 160), (476, 202), (490, 268), (462, 348), (396, 394), (320, 408), (244, 394), (178, 348)], DK)
    for s in (-1, 1):                                      # 얼굴판
        x, y = X+s*74, 274; c.fill(ell(x, y, 82, 80, s*8, n=120), DK2); c.fill(ell(x, y+2, 70, 68, s*8, n=120), "#4d6166"); [c.stroke([(x+math.cos(a)*52, y+2+math.sin(a)*50), (x+math.cos(a)*74, y+2+math.sin(a)*72)], 4, DK2, a=.3, b=.3) for a in np.linspace(0, math.tau, 19)[:-1]]
    if e == "grass": moss(c, [(206, 170), (262, 152), (320, 147), (378, 152), (434, 170)], 1.3, 8, 11); shroom(c, 262, 156, 1.3); shroom(c, 238, 166, .9)
    else: mantle(c, e, [(196, 178), (256, 154), (320, 147), (384, 154), (444, 178)], 30, 1.2, 9, 7)
    if e == "fire": [tongue(c, x, 168+abs(x-320)*.08, h, 26, (x-320)*.06+(3, -4, 4)[f]) for x, h in ((262, 52), (292, 68), (324, 84), (354, 66), (384, 50))]
    c.fill([(296, 290, 1), (320, 278), (344, 290, 1), (332, 330), (320, 352, 1), (308, 330)], "#c98f4a"); c.fill([(296, 290, 1), (320, 278), (322, 300), (318, 350, 1), (308, 330)], "#e8b76a")
    cfade(c, .68, FD[e], .42 if e != "water" else .18)
    for s in (-1, 1):
        x, y = X+s*74, 274; c.fill(ell(x, y, 50, 50, n=140), GLOW[e], .4, wob=0); c.fill(ell(x, y, 43, 44, n=140), EYE); c.fill(ell(x-s*3, y+3, 17, 20, n=80), DK); c.fill(ell(x-s*3-6, y-5, 5, 6, n=40), EYE); c.part([(x-s*58, y-22, 1), (x-s*10, y-46), (x+s*52, y-60, 1), (x+s*40, y-72), (x-s*40, y-58)], DK)
    return c.image(1.5)
def tortoise(e, f=0):
    """바위등: 바위산을 통째로 진 거북. 발을 굴러 땅을 울린다"""
    c = Fog(640, 724, seed=43, ss=2); c.oy = 22; w = (0, 1, -1)[f]; X = 320; A = ACC[e]; hy = (0, 7, -4)[f]
    for x, h, t, l in ((150, 150, 62, -10), (224, 214, 78, -6), (322, 262, 92, 4), (414, 204, 76, 10), (488, 140, 58, 8)):     # 등에 솟은 바위
        y = 330+abs(x-320)*.32; c.part([(x-t*.6, y+40, 1), (x-t*.5+l, y-h*.5), (x-t*.24+l, y-h, 1), (x+t*.16+l, y-h*1.06, 1), (x+t*.42+l, y-h*.58), (x+t*.62, y+40, 1)], DK3 if x in (224, 414) else DK, None, inside=lambda k, x=x, y=y, h=h, l=l: (vein(k, e, ([(x+l*.5, y-h*.86), (x+10, y-h*.55), (x-8, y-h*.24)],), 7), k.fill([(x+l-4, y-h*1.1, 1), (x+80, y-h*.9, 1), (x+80, y+60, 1), (x+20, y+60, 1), (x+14, y-h*.5)], DK2, .45)))
        p = [(x-t*.42+l, y-h*.72), (x-t*.24+l, y-h), (x+t*.16+l, y-h*1.06), (x+t*.36+l, y-h*.74)]
        if e == "fire": [tongue(c, x+l+q, y-h+4, 50*k, 28*k, q*.3+(3, -4, 4)[f]) for q, k in ((-14, .8), (4, 1.15), (18, .75))]
        elif e == "grass": moss(c, p, 1.05, 3+x % 7, 10)
        else: mantle(c, e, p, 30, 1, 3+x % 5, 4); c.fill(ell(x+l-t*.04, y-h+13, t*.15, 17), S_[1] if e == "frost" else W_[1]); c.fill(ell(x+l-t*.06, y-h+6, t*.16, 12), S_[2] if e == "frost" else W_[2])
    for s, d in ((-1, w), (1, -w)):                        # 뒷발·앞발
        y = 668-max(0, d)*14; c.part([(X+s*196, 520, 1), (X+s*286, 530), (X+s*300, 610), (X+s*286, y, 1), (X+s*206, y, 1), (X+s*190, 610)], DK3)
        y = 696-max(0, -d)*20; c.part([(X+s*104, 540, 1), (X+s*206, 530), (X+s*226, 620), (X+s*222, y, 1), (X+s*110, y, 1), (X+s*98, 620)], DK3, None, inside=(lambda k, s=s: vein(k, e, ([(X+s*170, 690), (X+s*158, 650), (X+s*176, 612)],), 7)) if e in ("fire", "water") else None); [c.fill([(X+s*(126+q*34), y-18, 1), (X+s*(146+q*34), y-18, 1), (X+s*(150+q*34), y, 1), (X+s*(122+q*34), y, 1)], "#5b6a6c") for q in range(3)]
    rim = [(34, 540), (40, 440), (92, 352), (186, 296), (320, 276), (454, 296), (548, 352), (600, 440), (606, 540)]
    def ins(k):
        L = ([(206, 300), (228, 380), (196, 448), (214, 560)], [(434, 300), (412, 380), (444, 448), (426, 560)], [(56, 430), (130, 428), (196, 448)], [(584, 430), (510, 428), (444, 448)], [(228, 380), (320, 360), (412, 380)], [(116, 340), (150, 384), (130, 428)], [(524, 340), (490, 384), (510, 428)], [(130, 428), (112, 500), (120, 560)], [(510, 428), (528, 500), (520, 560)])
        if e == "fire": k.glow(X, 640, 330, "#c2512a", .5)
        vein(k, e, L, 9); k.stroke([(20, 556), (150, 590), (320, 600), (490, 590), (620, 556)], 26, DK2, a=.3, b=.3)
    c.part([(24, 560), (30, 440), (88, 346), (186, 292), (320, 274), (454, 292), (552, 346), (610, 440), (616, 560), (520, 606), (320, 622), (120, 606)], DK, None, inside=ins)
    if e == "grass": moss(c, rim[1:5], 1.3, 11, 11); moss(c, rim[4:8], 1.3, 12, 11); shroom(c, 122, 344, 1.7); shroom(c, 152, 330, 1.1); shroom(c, 520, 346, 1.3)
    else: mantle(c, e, rim[1:-1], 46, 1.3, 13, 11)
    if e == "frost": [ice(c, x, 604-abs(x-320)*.06, l, 9) for x, l in ((66, 28), (132, 40), (196, 30), (446, 32), (512, 42), (574, 27))]
    if e == "water": [drop(c, x, y, r) for x, y, r in ((70, 612, 11), (162, 628, 9), (486, 630, 9), (566, 614, 11))]
    c.oy = 22+hy-NECK
    c.part([(226, 530), (232, 452), (270, 414), (320, 404), (370, 414), (408, 452), (414, 530), (392, 594), (352, 628, 1), (320, 640), (288, 628, 1), (248, 594)], DK3, None, inside=lambda k: (k.stroke([(262, 590), (320, 606), (378, 590)], 6, DK2, a=.3, b=.3), k.fill(ell(302, 560, 5, 8), DK2), k.fill(ell(338, 560, 5, 8), DK2), vein(k, e, ([(320, 408), (314, 440), (324, 470)],), 7)))
    if e == "grass": moss(c, [(268, 418), (320, 404), (372, 418)], 1, 14, 11)
    elif e != "fire": mantle(c, e, [(244, 444), (272, 414), (320, 403), (368, 414), (396, 444)], 22, 1, 4, 5)
    cfade(c, .7, FD[e], .42 if e != "water" else .18); eyes(c, ((276, 506, 23), (364, 506, 23)), GLOW[e])
    for s in (-1, 1): c.part([(X+s*16, 484, 1), (X+s*70, 468), (X+s*78, 484, 1), (X+s*44, 488)], DK3)
    return c.image(1.5)
def toad(e, f=0):
    """달두꺼비: 이마에 초승달을 인 두꺼비. 하늘로 뛰어올라 덮친다"""
    c = Fog(640, 724, seed=45, ss=2); c.oy = 22; X = 320; A = ACC[e]; q = (0, 10, -6)[f]; G = {"grass": ("#a88f3a", "#e6cf72", "#fff4c0"), "water": ("#5fa9c4", "#b5e6f2", "#f4fdff"), "frost": ("#8fb4c8", "#dcebf2", "#ffffff"), "fire": ("#c9602a", "#ffb04e", "#fff0c0")}[e]
    for s in (-1, 1):                                      # 접은 뒷다리
        c.part([(X+s*170, 430, 1), (X+s*262, 404+q), (X+s*310, 470+q), (X+s*300, 580), (X+s*312, 672), (X+s*300, 692, 1), (X+s*190, 692, 1), (X+s*168, 600)], DK3, None, inside=lambda k, s=s: vein(k, e, ([(X+s*262, 430+q), (X+s*284, 490), (X+s*270, 560)],), 8)); [c.br([(X+s*(228+z*30), 680), (X+s*(240+z*36), 698)], 20, 13, DK3) for z in range(3)]
    back = [(74, 430+q), (104, 330+q), (176, 268+q), (320, 246+q), (464, 268+q), (536, 330+q), (566, 430+q)]; behind(c, e, back, 1.7, f, 7, 5, .08, .92)
    def ins(k):
        k.fill([(150, 560), (210, 500), (320, 484), (430, 500), (490, 560), (450, 660), (320, 690), (190, 660)], DK2, .75)                               # 배
        [k.stroke([(200+z*6, 566+z*26), (320, 584+z*27), (440-z*6, 566+z*26)], 5, DK, a=.4, b=.4, op=.6) for z in range(4)]
        for x, y, r in ((112, 420, 21), (150, 352, 17), (528, 420, 21), (490, 352, 17), (92, 500, 15), (548, 500, 15), (176, 430, 12), (466, 432, 12)): k.fill(ell(x, y+q, r, r*.86), A[0]); k.fill(ell(x-r*.14, y+q-r*.16, r*.66, r*.56), A[1]); k.fill(ell(x-r*.3, y+q-r*.34, r*.24, r*.2), A[3])
        if e == "fire": k.glow(X, 690, 300, "#c2512a", .55)
        if e == "water": tide(k, 40, 600, 604, 9, 4, f*1.1)
    c.part([(58, 560), (56, 440+q), (96, 340+q), (176, 270+q), (320, 246+q), (464, 270+q), (544, 340+q), (584, 440+q), (582, 560), (530, 650), (320, 690), (110, 650)], DK, None, inside=ins)
    if e == "grass": moss(c, back[:3], 1.25, 15, 11); moss(c, back[4:], 1.25, 16, 11); shroom(c, 110, 340+q, 1.5); shroom(c, 536, 342+q, 1.2); shroom(c, 556, 362+q, .9)
    else: mantle(c, e, back[:4], 40, 1.3, 15, 6); mantle(c, e, back[3:], 40, 1.3, 16, 6)
    for s in (-1, 1):                                      # 앞다리
        c.part([(X+s*128, 556, 1), (X+s*196, 548), (X+s*212, 620), (X+s*196, 690, 1), (X+s*132, 690, 1), (X+s*138, 620)], DK3); [c.br([(X+s*(140+z*26), 676), (X+s*(134+z*33), 698)], 19, 12, DK3) for z in range(3)]
    for s in (-1, 1): c.part([(X+s*64, 300+q, 1), (X+s*74, 218+q), (X+s*126, 176+q), (X+s*182, 206+q), (X+s*200, 272+q), (X+s*186, 330+q, 1)], DK)                                                                                             # 튀어나온 눈두덩
    c.part([(112, 400+q), (136, 318+q), (220, 282+q), (320, 274+q), (420, 282+q), (504, 318+q), (528, 400+q), (470, 462+q), (320, 482+q), (170, 462+q)], DK)
    c.stroke([(132, 392+q), (180, 430+q), (320, 448+q), (460, 430+q), (508, 392+q)], 11, DK3, a=.25, b=.25); c.stroke([(138, 384+q), (184, 421+q), (320, 439+q), (456, 421+q), (502, 384+q)], 5, "#5b7074", a=.25, b=.25); [c.fill(ell(X+s*22, 346+q, 6, 9), DK3) for s in (-1, 1)]
    if e == "frost": [snow(c, [(X+s*84, 206+q), (X+s*126, 176+q), (X+s*178, 200+q)] if s > 0 else [(X-178, 200+q), (X-126, 176+q), (X-84, 206+q)], 19, 3, 5, 4) for s in (-1, 1)]; [ice(c, x, 440+q-abs(x-320)*.09, l, 7) for x, l in ((230, 22), (284, 30), (352, 26), (410, 22))]
    if e == "water": [pour(c, [(X+s*84, 206+q), (X+s*126, 176+q), (X+s*178, 200+q)] if s > 0 else [(X-178, 200+q), (X-126, 176+q), (X-84, 206+q)], 20, 3, 4, 4) for s in (-1, 1)]; drop(c, 196, 470+q, 9); drop(c, 452, 474+q, 8)
    if e == "grass": [moss(c, [(X+s*88, 200+q), (X+s*126, 177+q), (X+s*168, 192+q)], .9, 17, 11) for s in (-1, 1)]
    if e == "fire": [tongue(c, X+s*126, 186+q, 52, 30, s*6+(3, -4, 4)[f]) for s in (-1, 1)]
    def moon(r, r2, dx, dy, col, op=1): a = np.linspace(math.radians(118), math.radians(422), 50); o = [(X+math.cos(t)*r, 236+q+dy+math.sin(t)*r) for t in a]; d = np.linspace(math.radians(408), math.radians(132), 50); i = [(X+math.cos(t)*r2, 236+q+dx+math.sin(t)*r2) for t in d]; c.fill(o+i, col, op, wob=0)
    c.part([(X-120, 320+q, 1), (X-92, 246+q), (X, 228+q), (X+92, 246+q), (X+120, 320+q, 1)], DK)
    for r, col in ((62, G[0]), (56, G[1]), (45, G[2])):                                                                                                 # 이마의 초승달 (뿔처럼 위로 벌어졌다)
        t = np.linspace(math.radians(-22), math.radians(202), 40); o = [(X+math.cos(z)*r, 196+q+math.sin(z)*r) for z in t]; i = [(X+math.cos(z)*r*.80, 178+q+math.sin(z)*r*.80) for z in t[::-1]]; c.fill([(*o[0], 1)]+o[1:-1]+[(*o[-1], 1)]+i[1:-1], col, wob=0)
    cfade(c, .7, FD[e], .4 if e != "water" else .18)
    for s in (-1, 1): x, y = X+s*130, 246+q; c.fill(ell(x, y, 45, 45, n=120), GLOW[e], .4, wob=0); c.fill(ell(x, y, 38, 39, n=120), EYE); c.fill(ell(x-s*2, y+5, 23, 10, n=80), DK); c.part([(x-46, y-16, 1), (x-20, y-32), (x+20, y-32), (x+46, y-16, 1), (x+44, y-44), (x-44, y-44)], DK)
    return c.image(1.5)
def elder(e, f=0):
    """그믐나무: 숲에서 가장 오래된 나무가 깨어났다. 뿌리가 땅을 가르고 솟는다"""
    c = Fog(640, 724, seed=47, ss=2); c.oy = 22; X = 320; A = ACC[e]; w = (0, 1, -1)[f]; R = random.Random(9); t = w*5
    B = (([(270, 300), (226, 232), (150, 190), (92, 120+t), (70, 48+t)], 58, 8), ([(206, 214), (132, 222), (56, 196+t), (18, 214+t)], 30, 6), ([(140, 180), (146, 112), (120, 42+t)], 26, 6), ([(286, 280), (268, 186), (222, 112), (226, 26+t)], 46, 7), ([(244, 146), (276, 84), (274, 22)], 22, 5), ([(370, 300), (414, 232), (490, 190), (548, 120-t), (570, 48-t)], 58, 8), ([(434, 214), (508, 222), (584, 196-t), (622, 214-t)], 30, 6), ([(500, 180), (494, 112), (520, 42-t)], 26, 6), ([(354, 280), (372, 186), (418, 112), (414, 26-t)], 46, 7), ([(396, 146), (364, 84), (366, 22)], 22, 5))
    B = tuple(([(X+(x-X)*.90, y) for x, y in p], a, z) for p, a, z in B)
    TIP = [p[-1] for p, _, _ in B]+[p[-2] for p, _, _ in B]
    if e == "fire": [tongue(c, x, y+10, h, 26, (x-X)*.03+(4, -5, 5)[f]) for (x, y), h in zip(TIP[:10], (58, 44, 52, 62, 46, 58, 44, 52, 62, 46))]
    for p, a, z in B: c.br(p, a, z, DK)
    for s in (-1, 1):                                      # 팔
        c.br([(X+s*96, 400), (X+s*196, 380+w*s*8), (X+s*258, 436+w*s*14), (X+s*270, 510+w*s*16)], 52, 24, DK3); [c.br([(X+s*268, 500+w*s*16), (X+s*(258+z*17), 548+w*s*16), (X+s*(250+z*24), 586+w*s*16)], 15, 4, DK3) for z in (-1, 0, 1, 2)]
    for s in (-1, 1):                                      # 뿌리 다리
        for x0, x1, x2, d, a in ((70, 150, 236, w, 62), (40, 96, 150, -w, 58), (10, 34, 62, w, 50)): y = 696-max(0, d*s)*16; c.br([(X+s*x0, 560), (X+s*x1, 620), (X+s*x2, y-10), (X+s*(x2+26), y)], a, 9, DK3)
    def ins(k):
        for x in range(214, 440, 24): k.stroke([(x, 300+(x % 5)*12), (x+(x-320)*.04+5, 400), (x+(x-320)*.10, 480), (x+(x-320)*.3, 640)], 5, DK2, a=.3, b=.3)
        if e == "fire": k.glow(X, 560, 230, "#c2512a", .5)
        vein(k, e if e in ("fire", "water") else "grass", ([(232, 330), (222, 400), (240, 470), (214, 560)], [(412, 330), (420, 410), (402, 480), (428, 570)], [(300, 606), (314, 640), (296, 680)]), 9)
    c.part([(214, 300, 1), (262, 268), (320, 282), (378, 268), (426, 300, 1), (440, 400), (442, 500), (486, 600), (520, 668), (420, 650), (320, 668), (220, 650), (120, 668), (154, 600), (198, 500), (200, 400)], DK, None, inside=ins)
    if e == "grass":                                       # 잎이 무성한 가지
        for i, (x, y) in enumerate(TIP): [leaf(c, x+R.uniform(-8, 8), y+R.uniform(-4, 12), R.uniform(28, 42), R.uniform(8, 12), a+R.uniform(-16, 16), MOSS[(i+j) % 3], MOSS[0]) for j, a in enumerate((-150, -95, -40, 15, 165))]
        moss(c, [(214, 300), (262, 268), (320, 282), (378, 268), (426, 300)], 1.2, 18, 11); shroom(c, 206, 430, 1.6); shroom(c, 184, 446, 1.1); shroom(c, 444, 520, 1.4)
    for i, (p, a, z) in enumerate(B):
        q = [tuple(v[:2]) for v in curve(p, step=6)]; n = len(q); u = q[int(n*.3):int(n*.94)]; u = u if u[0][0] < u[-1][0] else u[::-1]
        if e in ("frost", "water") and abs(u[-1][0]-u[0][0]) > 26: u = [(x, y-a*.16) for x, y in u[::max(1, len(u)//5)]]; (snow if e == "frost" else pour)(c, u, 17 if a > 30 else 12, 3+i, 4, 4)
        if e == "fire" and a > 40: c.stroke([(x, y) for x, y in q[int(n*.2):int(n*.8):4]], 7, F_[0], a=.4, b=.2); c.stroke([(x, y) for x, y in q[int(n*.24):int(n*.76):4]], 3.4, F_[1], a=.4, b=.2)
    if e == "frost": mantle(c, e, [(212, 302), (262, 268), (320, 282), (378, 268), (428, 302)], 26, 1, 6, 6); [ice(c, x, y+4, l, 6) for x, y, l in ((60, 210, 26), (100, 214, 18), (580, 212, 26), (540, 216, 18), (X-262, 596, 20), (X+262, 596, 20))]
    if e == "water": [drop(c, x, y, r) for x, y, r in ((52, 226, 9), (108, 236, 7), (590, 226, 9), (530, 238, 7), (246, 92, 7), (396, 96, 7), (62, 610, 8), (578, 612, 8))]; [bob(c, x, y, r) for x, y, r in ((150, 76, 7), (490, 70, 8), (320, 120+(0, 6, 3)[f], 9))]
    if e == "fire": [spark(c, x, y, r) for x, y, r in (((180, 60, 5), (460, 84, 4.4), (320, 90, 5)), ((196, 40, 4.4), (446, 60, 5), (320, 66, 4.4)), ((170, 36, 5), (474, 58, 4.4), (322, 108, 5)))[f]]
    M = [(244, 496, 1), (272, 512), (290, 500, 1), (306, 518), (322, 504, 1), (338, 518), (354, 500, 1), (372, 512), (400, 496, 1), (384, 552), (356, 560, 1), (342, 546), (322, 566, 1), (300, 546), (286, 560, 1), (258, 548)]   # 옹이 입
    c.fill([(238, 484, 1), (280, 500), (322, 494), (364, 500), (406, 484, 1), (392, 560), (322, 582), (252, 560)], DK3); c.fill(M, {"grass": "#3e5a46", "water": W_[0], "frost": "#6f92a8", "fire": F_[0]}[e]); (c.fill([(x*.72+322*.28, y*.72+530*.28)+tuple(z) for x, y, *z in M], {"fire": F_[1], "water": W_[1]}[e]) if e in ("fire", "water") else None)
    cfade(c, .72, FD[e], .4 if e != "water" else .18)
    for s in (-1, 1): x, y = X+s*56, 412; c.fill([(x-s*44, y+4, 1), (x-s*14, y-36), (x+s*42, y-44, 1), (x+s*46, y+8), (x+s*14, y+40), (x-s*30, y+32)], DK3); c.fill(ell(x+s*2, y, 32, 32, n=120), GLOW[e], .4, wob=0); c.fill(ell(x+s*2, y, 25, 27, n=120), EYE); c.fill(ell(x+s*2-s*2, y+4, 8.5, 12.5, n=60), DK); c.part([(x-s*46, y-8, 1), (x+s*44, y-36, 1), (x+s*40, y-56, 1), (x-s*36, y-30, 1)], DK)
    return c.image(1.5)
MON = {"burr": (burr, (256, 320, 620, .345)), "cap": (cap, (256, 340, 652, .345)), "jelly": (jelly, (256, 340, 800, .29)), "wolf": (wolf, (288, 460, 684, .30))}
BOSS = {"owl": (owl, .545), "tortoise": (tortoise, .545), "toad": (toad, .545), "elder": (elder, .545)}
ELS = ("grass", "water", "frost", "fire"); IT = {}
for n_, (fn, a) in MON.items():
    for e_ in ELS:
        for f_ in range(3): IT[f"{n_}_{e_}_{f_}"] = lambda fn=fn, a=a, e=e_, f=f_: square(fn(e, f), *a)
for e_ in ELS:
    for f_ in (0,): IT[f"burr_{e_}_roll"] = lambda e=e_: square(burr(e, 0, True), 256, 320, 620, .345)
for n_, (fn, k) in BOSS.items():
    for e_ in ELS:
        for f_ in range(3): IT[f"{n_}_{e_}_{f_}"] = lambda fn=fn, k=k, e=e_, f=f_: square(fn(e, f), 640, 480, 1068, k)
def job(n): IT[n]().save(f"{OUT}/{n}.png")
def look(a): n, e = a; fn = MON[n][0] if n in MON else BOSS[n][0]; fn(e, 0).save(f"{OUT}/raw_{n}_{e}.png")
if __name__ == "__main__":
    from multiprocessing import Pool; import time; t = time.time()
    if sys.argv[1] == "raw": N = [(n, e) for n in (sys.argv[2].split(",") if len(sys.argv) > 2 else [*MON, *BOSS]) for e in (sys.argv[3].split(",") if len(sys.argv) > 3 else ELS)]; fn = look
    else: N = [n for n in IT if any(n.startswith(a) for a in sys.argv[1:]) or sys.argv[1] == "all"]; fn = job
    with Pool(10) as p: p.map(fn, N, chunksize=1)
    print(len(N), round(time.time()-t, 1))
