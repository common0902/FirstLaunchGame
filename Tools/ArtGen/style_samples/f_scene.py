"""샘플 6 「금박 연대기」 — 중세 필사본. 양피지, 금박, 덩굴 테두리, 사람 얼굴을 한 괴물"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *; import a_scene; from a_scene import battle_layout
VK, RED, BLU, GRN, GLD, VEL = "#3a2620", "#c23b2a", "#2f5aa0", "#4f8a50", "#dba63a", "#f5e9cc"
class Vel(Canvas):
    def __init__(s, w, h, line=3.4, **k): super().__init__(w, h, line=line, wob=k.pop("wob", .9), ink=VK, **k)
    def _edge(s, p, w=None, col=None, thin=.55):
        w = s.line if w is None else w; q = np.r_[p, p[:1]]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, L[-1], max(8, int(L[-1]/.5))); p = np.stack([np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])], 1); s.put(s.dots(p, w*.5*(.85+.35*noise(p[:, 0]/24+s.sd, p[:, 1]/24))), col or s.ink)
    def part(s, sh, col, shade=None, off=(6, 4), inside=None, w=None, wob=None, grain=.07): super().part(sh, col, shade, off, inside, w, wob, grain)
    def leafgold(s, sh, w=None, inside=None):
        def g(k):
            M = k.mask(k._pos(sh)); m, sy, sx = M; yy, xx = np.mgrid[sy, sx]/k.ss; n = noise(xx/11+k.sd, yy/9)*.10+noise(xx/2.6, yy/2.4)*.05+.13*np.sin((xx+yy*.6)/46+noise(xx/60, yy/60)*3); a = k.a[sy, sx]; c = k.clip[sy, sx][..., None]; a[..., :3] = a[..., :3]*(1-c)+np.clip(a[..., :3]*(1.04+n[..., None]*1.5), 0, 1)*c
            if inside: inside(k)
        s.part(sh, GLD, None, inside=g, w=w, grain=0)
def white(c, pts, w=2.4): c.stroke(pts, w, "#fff4dc", a=.3, b=.2)
def vine(c, P, seed, s=1.0):                          # 덩굴: 줄기를 따라 잎과 금 방울
    R = random.Random(seed); p = curve(P, step=1.0); c.stroke(p, 3.4*s, GRN, a=1, b=.8, peak=.1, wob=.3); L = len(p); k = 14; sd = 1
    while k < L-8:
        q = p[k]; t = p[min(L-1, k+4)]-p[max(0, k-4)]; t = t/(np.linalg.norm(t)+1e-6); n = np.array([-t[1], t[0]])*sd; b = q+n*17*s+t*7*s; c.stroke([q, q+n*9*s, b], 2.2*s, GRN, a=1, b=1, wob=.2); col = R.choice((RED, BLU, GRN, "gold", "dot"))
        a = math.degrees(math.atan2(n[1], n[0]))
        if col == "dot": [c.leafgold(ell(*(b+np.array([math.cos(x), math.sin(x)])*5*s), 3.6*s, n=24), w=1.6) for x in (0, 2.1, 4.2)]
        elif col == "gold": c.leafgold(ell(*(b+n*3*s), 6.4*s, n=30), w=1.8); [c.stroke([b+n*9*s, b+n*9*s+np.array([math.cos(math.radians(a+x)), math.sin(math.radians(a+x))])*8*s], 1.5, VK, wob=0) for x in (-24, 0, 24)]
        else: c.part([tuple(b+np.array([math.cos(math.radians(a+x)), math.sin(math.radians(a+x))])*r*s+n*4*s)+e for x, r, e in ((0, 13, (1,)), (38, 8, ()), (72, 12, (1,)), (110, 7, ()), (180, 6, (1,)), (250, 7, ()), (288, 12, (1,)), (322, 8, ()))], col, None, w=1.8); white(c, [b-n*1*s, b+n*8*s], 1.8)
        k += int(R.uniform(19, 27)*s); sd = -sd
def slime(ss=3):
    c = Vel(330, 270, line=5, seed=5, ss=ss); c.part([(20, 244), (12, 196), (36, 134), (86, 80), (138, 58), (152, 30), (176, 14, 1), (178, 48), (212, 68), (268, 118), (304, 180), (314, 236), (290, 256, 1), (262, 244), (236, 260, 1), (204, 246), (170, 262, 1), (134, 248), (100, 262, 1), (62, 250), (40, 258, 1)], "#7fb35e", "#5a9150", (16, 6), lambda k: (white(k, [(40, 190), (54, 140), (92, 96)], 6), white(k, [(60, 200), (72, 156), (104, 114)], 4), [white(k, [(x, 236), (x+10, 226), (x+24, 234)], 3) for x in (70, 130, 190, 240)]))
    # 사람 같은 얼굴
    for x in (122, 194): c.part([(x-24, 134, 1), (x-6, 122), (x+14, 124), (x+26, 136, 1), (x+8, 148), (x-10, 147)], "#fbf2dc", None, w=3.4); c.fill(ell(x+9, 135, 8, 10), VK, wob=0); c.stroke([(x-28, 118), (x-4, 104), (x+28, 112)], 6, VK, a=.4, b=.3)
    c.stroke([(162, 124), (170, 154), (180, 172), (166, 180), (150, 174)], 4.4, VK, a=.4, b=.7); c.stroke([(124, 204), (146, 198), (162, 202), (180, 197), (206, 200)], 5, VK, a=.3, b=.3); c.fill([(140, 204), (162, 208), (186, 203), (164, 214)], RED); c.fill(ell(104, 172, 13, 9), "#d9806a", .6); c.fill(ell(222, 170, 13, 9), "#d9806a", .6)
    return c.image(2)
def bat(ss=3):
    c = Vel(380, 230, line=5, seed=8, ss=ss); X, Y = 190, 122
    for s in (-1, 1): c.part([(X+s*26, Y-10, 1), (X+s*70, Y-70), (X+s*120, Y-92, 1), (X+s*172, Y-40, 1), (X+s*150, Y-22), (X+s*142, Y+18, 1), (X+s*116, Y-4), (X+s*96, Y+32, 1), (X+s*72, Y+6), (X+s*48, Y+36, 1)], RED, "#96302a", (6, 8), lambda k, s=s: [k.stroke([(X+s*118, Y-88), (X+s*(80+q*.3), Y-30), (X+s*q, Y+z)], 3.6, GLD, a=1, b=.6) for q, z in ((142, 14), (96, 28), (50, 32))])
    for s in (-1, 1): c.part([(X+s*8, Y-40, 1), (X+s*30, Y-84, 1), (X+s*40, Y-26, 1)], "#7a5a48", "#54392f", (4, 4))
    c.part([(X-42, Y-10), (X-30, Y-44), (X, Y-52), (X+30, Y-44), (X+42, Y-10), (X+34, Y+40), (X, Y+64, 1), (X-34, Y+40)], "#7a5a48", "#54392f", (10, 6), lambda k: [white(k, [(X-20+q*12, Y+24+(q % 2)*8), (X-15+q*12, Y+32+(q % 2)*8), (X-10+q*12, Y+24+(q % 2)*8)], 2.6) for q in range(4)])
    for s in (-1, 1): c.part(ell(X+s*17, Y-14, 13, 10, n=40), "#fbf2dc", None, w=3); c.fill(ell(X+s*17+4, Y-13, 5, 6.5), VK, wob=0)
    c.stroke([(X-2, Y-10), (X+3, Y+4), (X-4, Y+7)], 3.4, VK, a=.6, b=.6); c.stroke([(X-16, Y+18), (X, Y+14), (X+16, Y+19)], 4, VK, a=.4, b=.4); [c.fill([(X+q, Y+16, 1), (X+q+7, Y+16, 1), (X+q+3, Y+26, 1)], "#fbf2dc", wob=0) for q in (-12, 6)]; return c.image(2)
def hero(ss=3):
    c = Vel(400, 640, line=5, seed=12, ss=ss)
    c.stroke([(84, 628), (86, 300), (84, 120)], 15, VK, a=1, b=1); c.stroke([(84, 626), (86, 300), (84, 122)], 9, "#a9713f", a=1, b=1); c.leafgold(ell(84, 96, 24, n=60)); c.part(ell(84, 96, 13, n=40), RED, None, w=3)
    for x in (150, 226): c.part([(x, 594, 1), (x+34, 594, 1), (x+52, 614), (x+84, 626, 1), (x+40, 634), (x-2, 632, 1)], RED, "#8a2a22", (4, 6))
    # 겉옷: 긴 주름
    c.part([(152, 270, 1), (206, 256), (262, 270, 1), (284, 360), (290, 460), (326, 604, 1), (286, 594), (262, 608, 1), (226, 596), (196, 610, 1), (160, 596), (118, 604, 1), (140, 470), (142, 360)], BLU, "#223f78", (18, 0), lambda k: ([white(k, [(a, 420), (a+b*.4, 500), (a+b, 590)], 4) for a, b in ((168, -14), (196, -4), (226, 6), (254, 18))], [k.stroke([(a, 400), (a+b*.4, 500), (a+b, 596)], 4, VK) for a, b in ((180, -12), (212, 0), (242, 12))], [k.leafgold(ell(a, b, 6, n=24), w=2) for a, b in ((180, 330), (228, 326), (204, 366), (160, 470), (272, 480), (150, 550), (296, 560), (216, 540))]))
    c.leafgold([(134, 586, 1), (160, 580), (196, 594, 1), (228, 580), (262, 592, 1), (288, 578), (322, 590, 1), (326, 606, 1), (286, 594), (262, 608, 1), (226, 596), (196, 610, 1), (160, 596), (128, 602, 1)], w=3); c.leafgold([(146, 392, 1), (214, 402), (284, 392, 1), (285, 410, 1), (214, 420), (145, 410, 1)], w=3)
    # 팔: 하나는 지팡이, 하나는 가리킨다
    c.part([(160, 282), (150, 330), (112, 360), (84, 352, 1), (76, 392), (104, 420, 1), (160, 400), (186, 340)], RED, "#8a2a22", (4, 14), lambda k: (white(k, [(150, 340), (128, 376), (108, 396)], 4), white(k, [(166, 330), (152, 372), (130, 398)], 4))); c.part([(70, 340), (92, 334), (104, 346), (98, 362), (76, 364)], "#f6d6b4", "#dba684", (3, 6), lambda k: [k.stroke([(74, y), (96, y-2)], 3) for y in (346, 355)])
    c.part([(250, 282), (280, 312), (318, 306), (348, 290, 1), (362, 330), (346, 384, 1), (300, 386), (256, 350)], RED, "#8a2a22", (4, 14), lambda k: (white(k, [(290, 330), (316, 340), (338, 330)], 4), white(k, [(286, 350), (310, 364), (334, 356)], 4))); c.part([(346, 292), (360, 278), (376, 258, 1), (384, 262), (378, 286), (392, 288), (386, 302), (360, 312)], "#f6d6b4", "#dba684", (3, 6))
    # 머리와 모자
    c.part([(152, 190), (142, 232), (158, 262), (182, 258), (232, 260), (262, 262), (274, 230), (264, 190)], "#d99a3f", "#a86a28", (8, 6), lambda k: [k.stroke([(a, 196), (a-6, 224), (a+4, 254)], 3.4, VK) for a in (160, 172, 250, 264)])
    c.part([(174, 170), (170, 212), (180, 246), (208, 264), (236, 250), (250, 214), (248, 170)], "#f8dcbc", "#e2b08e", (8, 6), lambda k: (k.fill(ell(188, 230, 9, 7), "#e08a70", .6), k.fill(ell(238, 230, 9, 7), "#e08a70", .6)))
    for x in (194, 232): c.part([(x-13, 208, 1), (x-2, 201), (x+13, 208, 1), (x, 215)], "#fffaf0", None, w=2.8); c.fill(ell(x+4, 208, 5, 6), VK, wob=0); c.stroke([(x-14, 196), (x, 189), (x+14, 194)], 3.6, VK, a=.4, b=.4)
    c.stroke([(214, 204), (218, 226), (222, 232), (212, 235)], 3.4, VK, a=.5, b=.5); c.stroke([(202, 246), (212, 249), (224, 244)], 4, RED, a=.4, b=.4)
    c.part([(156, 172), (174, 110), (196, 58), (214, 8, 1), (230, 60), (250, 112), (268, 172), (212, 184)], RED, "#8a2a22", (14, 4), lambda k: ([k.leafgold(tf([(math.cos(q*math.pi/5-1.57)*(9 if q % 2 == 0 else 4), math.sin(q*math.pi/5-1.57)*(9 if q % 2 == 0 else 4), 1) for q in range(10)], a, b), w=1.8) for a, b in ((196, 134), (230, 140), (212, 96), (214, 56))],)); c.leafgold([(136, 170, 1), (212, 188), (288, 170, 1), (280, 194), (212, 206), (144, 194)])
    return c.image(2)
def tower(ss=3):
    c = Vel(300, 380, line=5, seed=15, ss=ss)
    for x in (76, 176): c.part([(x, 300, 1), (x+44, 300, 1), (x+46, 350), (x+(60 if x > 100 else 46), 368, 1), (x-(0 if x > 100 else 16), 368, 1), (x-2, 350)], "#c9b48a", "#9a835e", (8, 6))
    for s, x in ((1, 40), (-1, 258)): c.part([(x, 180), (x-s*28, 210), (x-s*26, 260), (x-s*4, 268), (x+s*2, 226), (x+s*16, 206)], "#c9b48a", "#9a835e", (6, 6))
    def br(k):
        for j, y in enumerate(range(120, 330, 30)): k.stroke([(30, y), (270, y)], 3, "#9a835e", a=1, b=1); [k.stroke([(x, y), (x, y+30)], 3, "#9a835e", a=1, b=1) for x in range(50+(j % 2)*24, 270, 48)]
    c.part(poly((46, 100), (254, 100), (246, 318), (54, 318)), "#e6d5ad", "#c9b48a", (22, 0), br)
    c.part([(30, 100, 1), (30, 50, 1), (72, 50, 1), (72, 72, 1), (108, 72, 1), (108, 50, 1), (150, 50, 1), (150, 72, 1), (190, 72, 1), (190, 50, 1), (228, 50, 1), (228, 72, 1), (252, 72, 1), (252, 50, 1), (272, 50, 1), (272, 104, 1)], "#e6d5ad", "#c9b48a", (6, 12))
    for x in (112, 188): c.part([(x-24, 170, 1), (x-4, 156), (x+24, 168, 1), (x, 182)], "#fffaf0", None, w=3.4); c.fill(ell(x+4, 169, 8, 9), VK, wob=0); c.stroke([(x-28, 150), (x, 136), (x+28, 146)], 6, VK, a=.4, b=.4)
    c.part([(108, 300, 1), (108, 244), (150, 214), (192, 244), (192, 300, 1)], "#5b3428", "#3a2620", (0, 0), lambda k: ([k.stroke([(x, 214), (x, 304)], 4, GLD, a=1, b=1) for x in (128, 150, 172)], [k.stroke([(104, y), (196, y)], 4, GLD, a=1, b=1) for y in (246, 274)])); return c.image(2)
def vellum(w, h, seed=0):
    yy, xx = np.mgrid[0:h:2, 0:w:2]; n = noise(xx/2.7+seed, yy/2.7)*.012+noise(xx/14, yy/40+seed)*.015+noise(xx/130+seed, yy/170)*.045; e = np.clip(1-np.minimum.reduce([xx, yy, w-xx, h-yy])/90, 0, 1)**2*.3; a = np.array(rgb(VEL))*(1+n[..., None]); a = a*(1-e[..., None])+np.array([186, 142, 92])*e[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
def mtree(c, x, y, s, col=GRN, sh="#356842"):         # 버섯처럼 둥근 중세 나무
    c.part([(x-5*s, y, 1), (x-4*s, y-50*s), (x+4*s, y-50*s), (x+5*s, y, 1)], "#a9713f", "#7a4c2c", (3, 0)); n = 9; c.part([(x+math.cos(k/n*6.283)*30*s, y-74*s+math.sin(k/n*6.283)*32*s) for k in range(n)], col, sh, (8*s, 6*s), lambda k: [white(k, [(x+a*s, y-(74+b)*s), (x+(a+5)*s, y-(68+b)*s), (x+(a+10)*s, y-(74+b)*s)], 2.2) for a, b in ((-18, 12), (2, 18), (-10, -6), (8, -2), (-22, -10), (-4, -22))])
def scroll(w, h, col="#fbf2dc", sd=1):                # 양끝이 말린 두루마리 띠
    c = Vel(w, h, line=4, seed=sd); m = 6; c.part([(w-40, 14, 1), (w-m, 20), (w-m-6, h-12), (w-42, h-m, 1)], "#dcc693", "#b99a62", (6, 0)); c.part([(40, 14, 1), (m, 20), (m+6, h-12), (42, h-m, 1)], "#dcc693", "#b99a62", (-6, 0)); c.part([(26, m+4, 1), (w/2, m), (w-26, m+4, 1), (w-28, h-18, 1), (w/2, h-22), (28, h-18, 1)], col, "#e6d2a2", (0, 6)); return c.image(2)
def lobby():
    im = vellum(1080, 2160, 2); c = Vel(540, 1080, line=3, ss=3, seed=2)
    # 금 막대와 덩굴 테두리
    c.leafgold(poly((30, 60), (42, 60), (42, 1010), (30, 1010))); c.part(poly((42, 60), (50, 60), (50, 1010), (42, 1010)), BLU, None, inside=lambda k: [white(k, [(46, y), (46, y+12)], 2.4) for y in range(70, 1000, 22)])
    vine(c, [(36, 64), (70, 30), (150, 26), (230, 38), (310, 24), (400, 34), (470, 24), (516, 50), (522, 120), (512, 200), (524, 300)], 3); vine(c, [(36, 1004), (80, 1030), (170, 1020), (260, 1034), (360, 1022), (450, 1034), (512, 1010), (524, 930), (514, 840), (524, 760)], 5)
    vine(c, [(34, 420), (18, 460), (20, 520), (12, 580), (22, 640), (14, 700)], 9, .8)
    # 첫 글자
    c.leafgold(poly((64, 74), (188, 74), (188, 198), (64, 198))); c.part(poly((73, 83), (179, 83), (179, 189), (73, 189)), BLU, "#223f78", (0, 0), lambda k: ([white(k, [(x, 86), (x-30, 128), (x, 186)], 1.8) for x in range(84, 220, 22)],))
    # 그림 틀
    c.leafgold(poly((64, 262), (500, 262), (500, 640), (64, 640))); 
    def pic(k):
        for y in range(270, 470, 26):                 # 금박 하늘의 마름모 무늬
            for x in range(70+(y//26 % 2)*13, 500, 26): k.stroke([(x, y-13), (x+13, y), (x, y+13), (x-13, y), (x, y-13)], 1.5, "#a8741f", a=1, b=1, wob=0); k.fill(ell(x, y, 2.6, n=16), RED if (x//26+y//26) % 2 else BLU, wob=0)
        k.part([(60, 470), (130, 438), (210, 452), (290, 420), (380, 440), (440, 424), (520, 450), (520, 660, 1), (60, 660, 1)], "#8fb765", "#6d9a52", (0, 0)); 
        k.part(poly((416, 356), (478, 356), (478, 446), (416, 446)), "#f0dfb8", "#cdb68a", (10, 0)); [k.part(poly((x, 346), (x+12, 346), (x+12, 360), (x, 360)), "#f0dfb8", None, w=2.4) for x in (412, 432, 452, 470)]; k.part([(424, 346, 1), (447, 300, 1), (470, 346, 1)], RED, "#8a2a22", (6, 0)); k.part([(438, 446, 1), (438, 420), (447, 408), (456, 420), (456, 446, 1)], "#5b3428", None, w=2.4); k.stroke([(447, 300), (447, 282)], 2.6, a=1, b=1); k.part([(448, 282, 1), (466, 287, 1), (448, 293, 1)], BLU, None, w=2)
        for x, y, s in ((100, 490, .9), (156, 474, .8), (372, 470, .8), (330, 452, .7)): mtree(k, x, y, s)
        k.part([(60, 556), (170, 530), (300, 548), (420, 526), (520, 544), (520, 660, 1), (60, 660, 1)], "#a9c878", "#86ad5c", (0, 0)); 
        for x, y in ((90, 600), (140, 622), (250, 590), (300, 626), (222, 624), (470, 616), (480, 580), (380, 628)): [k.stroke([(x, y), (x+d, y-12)], 2.4, "#3f6f3a", a=1, b=.2) for d in (-7, 0, 7)]; k.fill(ell(x, y-14, 3.6, n=20), RED if x % 4 else "#fff4dc")
    c.part(poly((72, 270), (492, 270), (492, 632), (72, 632)), GLD, None, inside=lambda k: (k.leafgold(poly((72, 270), (492, 270), (492, 632), (72, 632)), w=.5), pic(k)), w=4)
    q = c.image(2); im.paste(q, (0, 0), q); put(im, F("hero"), 330, 1240, h=600, foot=True); put(im, F("slime"), 720, 1236, w=440, foot=True)
    # 글
    T(im, "초", 252, 268, 176, "#fff0cc", "B"); T(im, "록 숲의", 420, 222, 104, VK, "B", "lm"); T(im, "슬라임", 420, 338, 104, RED, "B", "lm"); d = ImageDraw.Draw(im)
    T(im, "토벌 의뢰서 제 일 장", 400, 452, 40, RED, "D", "lm"); T(im, "¶" if 0 else "", 0, 0, 10, VK)
    for y in (1370, 1440, 1510): d.line((130, y, 1000, y), fill=rgb("#d9bf94"), width=2)
    for k, t in enumerate(("모험가의 투구를 삼킨 괴물이 숲길을 막으니,", "용감한 이는 나아가 무리를 몰아낼지어다.", "숲 깊은 곳에는 뿔 달린 주인이 잠들어 있다.")): T(im, t, 140, 1348+k*70, 44, VK, "D", "lm")
    # 밀랍 도장 단추
    r = scroll(400, 104, RED, 6); put(im, drop(r, 0, 8, 8, .3, "#5a3a20"), 560, 1690, w=720); T(im, "길을 떠난다", 600, 1684, 84, "#fff4dc", "B"); w = Vel(130, 130, line=4, seed=9); w.part([(65+math.cos(k/12*6.283)*(56+4*(-1)**k), 65+math.sin(k/12*6.283)*(56+4*(-1)**k)) for k in range(12)], "#a32c22", "#74201c", (6, 7), lambda k: (k.stroke(ell(65, 65, 40, n=160), 4, "#74201c", a=1, b=1), k.part([(65, 32, 1), (74, 54), (96, 58, 1), (78, 72), (84, 96, 1), (65, 82), (46, 96, 1), (52, 72), (34, 58, 1), (56, 54)], "#c4483a", "#8a2a22", (3, 3), w=2.4))); put(im, drop(w.image(2), 0, 6, 6, .35, "#5a3a20"), 236, 1690, w=210)
    for k, t in enumerate(("장비", "의뢰", "도감")): q = scroll(170, 70, "#fbf2dc" if k != 1 else GLD, 20+k); put(im, q, 270+k*286, 1890, w=280 if k != 1 else 310); T(im, t, 270+k*286, 1884, 52, VK, "B")
    im.save(f"{S}/f_lobby.png")
F = lambda n: trim(Image.open(f"{S}/f_{n}.png"))
def ground():
    c = Vel(540, 1080, line=2.4, ss=3, seed=30); R = c.R; c.fill(poly((-10, -10), (550, -10), (550, 1090), (-10, 1090)), "#a5c67a", wob=0); G_ = c._grain(); c.a[..., :3] *= 1+G_[..., None]*.05
    c.part([(170, -30, 1), (240, -30, 1), (264, 150), (366, 330), (384, 520), (290, 700), (244, 880), (270, 1110, 1), (170, 1110, 1), (140, 890), (186, 700), (280, 520), (262, 350), (170, 180)], "#ecd9a8", "#d9bf86", (8, 0), w=2.4)
    path = lambda y: np.interp(y, [0, 150, 350, 520, 700, 880, 1080], [205, 215, 312, 332, 240, 192, 215])
    pts = []
    while len(pts) < 86:                               # 천 송이 꽃 무늬
        x, y = R.uniform(14, 526), R.uniform(14, 1066)
        if abs(x-path(y)) > 74 and all(math.hypot(x-a, y-b) > 46 for a, b in pts) or R.random() < .002: pts.append((x, y))
    for k, (x, y) in enumerate(pts):
        for d in (-1, 1): c.part([(x, y+10, 1), (x+d*6, y+2), (x+d*13, y+1, 1), (x+d*8, y+9)], "#5f9150", None, w=1.6)
        c.stroke([(x, y+10), (x, y-6)], 2.2, "#3f6f3a", a=1, b=1); q = k % 4
        if q == 0: [c.part(ell(x+math.cos(a*1.257-1.57)*5.4, y-9+math.sin(a*1.257-1.57)*5.4, 4, n=20), RED, None, w=1.4) for a in range(5)]; c.fill(ell(x, y-9, 3, n=16), GLD, wob=0)
        elif q == 1: [c.part(ell(x+math.cos(a*1.047)*5, y-9+math.sin(a*1.047)*5, 3.4, n=18), "#fff4dc", None, w=1.4) for a in range(6)]; c.fill(ell(x, y-9, 3, n=16), GLD, wob=0)
        elif q == 2: c.part([(x-8, y-14, 1), (x-3, y-9), (x, y-18, 1), (x+3, y-9), (x+8, y-14, 1), (x+5, y-3), (x-5, y-3)], BLU, None, w=1.6)
        else: [c.leafgold(ell(x+a, y+b, 3.4, n=18), w=1.4) for a, b in ((-5, -6), (5, -6), (0, -12))]
    return c.image(2)
def bush(): c = Vel(180, 150, line=4, seed=3); c.part([(90+math.cos(k/9*6.283)*76, 74+math.sin(k/9*6.283)*56) for k in range(9)], GRN, "#356842", (12, 12), lambda k: ([white(k, [(x, y), (x+9, y+8), (x+18, y)], 3) for x, y in ((40, 50), (76, 36), (110, 52), (52, 80), (92, 74), (30, 98), (122, 88))], [k.part(ell(x, y, 7, n=26), RED, None, w=2.4) for x, y in ((70, 62), (112, 78), (60, 104), (100, 108), (134, 60))])); return c.image(2)
def flame():
    c = Vel(300, 150, line=4, seed=4); c.part([(6, 76, 1), (60, 58), (40, 30, 1), (110, 40), (120, 10, 1), (190, 22), (262, 40), (286, 76), (262, 112), (190, 130), (120, 142, 1), (110, 112), (40, 122, 1), (60, 94)], RED, None, inside=lambda k: (k.leafgold([(84, 76, 1), (150, 54), (220, 44), (268, 76), (220, 108), (150, 98)], w=2.4), k.fill(ell(232, 76, 18, 15), "#fff4dc"))); return c.image(2)
def battle():
    im = ground().convert("RGB"); gem = Vel(60, 70, line=4); gem.leafgold([(30, 4, 1), (54, 34, 1), (30, 66, 1), (6, 34, 1)]); gem.part([(30, 16, 1), (44, 34, 1), (30, 54, 1), (16, 34, 1)], BLU, None, w=2.4); t = Vel(200, 260, line=4, seed=6); mtree(t, 100, 250, 2.2); tr = t.image(2)
    fx = Vel(200, 200, line=4, seed=2); [fx.part([(100+math.cos(a-.16)*52, 100+math.sin(a-.16)*52, 1), (100+math.cos(a+.05)*95, 100+math.sin(a+.05)*95, 1), (100+math.cos(a+.16)*52, 100+math.sin(a+.16)*52, 1)], RED if k % 2 else GLD, None, w=2.6) for k, a in enumerate(np.arange(12)*math.pi/6)]; fx.leafgold(ell(100, 100, 52, n=120)); fx.fill(ell(100, 100, 30, n=80), "#fff4dc")
    battle_layout(im, F("hero"), F("slime"), F("bat"), flame(), [bush(), trim(tr), bush()], lambda i, x, y, w: a_scene.sh(i, x, y, w, "#4f6a3a", .4), lambda i, x, y, t: T(i, t, x, y, 60, RED, "B", "mm", 7, "#fff4dc"), hw=128, gem=gem.image(2), hit=fx.image(1), extra=[(720, 1600, 200, F("tower"))])
    # 금 테두리
    c = Vel(540, 1080, line=2.6, ss=3, seed=40); [c.leafgold(poly(*q)) for q in (((0, 0), (12, 0), (12, 1080), (0, 1080)), ((528, 0), (540, 0), (540, 1080), (528, 1080)), ((0, 0), (540, 0), (540, 12), (0, 12)), ((0, 1068), (540, 1068), (540, 1080), (0, 1080)))]; q = c.image(2); im.paste(q, (0, 0), q)
    d = ImageDraw.Draw(im); q = Vel(500, 24, line=3); q.part(poly((4, 4), (496, 4), (496, 20), (4, 20)), "#fbf2dc", None, inside=lambda k: (k.fill(poly((0, 0), (300, 0), (300, 24), (0, 24)), BLU, wob=0), white(k, [(8, 9), (290, 9)], 2.6))); put(im, q.image(2), 540, 46)
    q = Vel(168, 88, line=3.4, seed=3); q.part(poly((5, 5), (163, 5), (163, 83), (5, 83)), "#fbf2dc", None, inside=lambda k: (k.stroke(poly((10, 10), (158, 10), (158, 78), (10, 78)), 2, RED, a=1, b=1), k.part(poly((18, 44), (150, 44), (150, 57), (18, 57)), "#e6d2a2", None, inside=lambda z: z.fill(poly((18, 44), (118, 44), (118, 57), (18, 57)), RED, wob=0), w=2))); q = q.image(2); T(q, "Lv 12", 36, 56, 46, VK, "B", "lm"); T(q, "처치 132", 36, 138, 31, "#7a5444", "D", "lm"); put(im, drop(q, 0, 5, 5, .3), 206, 164)
    q = scroll(140, 62, "#fbf2dc", 5); T(q, "03:24", 140, 52, 54, VK, "B"); put(im, q, 540, 130); q = Vel(54, 54, line=3); q.leafgold(ell(27, 27, 23, n=90)); q = q.image(2); [ImageDraw.Draw(q).rectangle((x, 36, x+9, 72), fill=rgb(VK)) for x in (38, 60)]; put(im, q, 986, 132)
    q = scroll(210, 74, "#fbf2dc", 8); T(q, "토벌 의뢰", 70, 40, 28, RED, "D", "lm"); T(q, "초록 숲의 슬라임", 70, 80, 38, VK, "B", "lm"); put(im, q, 838, 252)
    for k in range(4):
        q = Vel(56, 56, line=3, seed=k); q.leafgold(poly((3, 3), (53, 3), (53, 53), (3, 53))); q.part(poly((9, 9), (47, 9), (47, 47), (9, 47)), (BLU, "#2f6b4a", "#7a2a3a", "#d9c08a")[k], None, w=2); q = q.image(2)
        if k == 0: put(q, flame(), 56, 56, w=74)
        if k == 1: z = Vel(80, 80, line=4); z.leafgold(ell(40, 40, 32, n=90)); z.part(ell(40, 40, 18, n=60), "#2f6b4a", None, w=3); put(q, z.image(1), 56, 56, w=70)
        if k == 2: z = Vel(80, 80, line=4); z.part([(40, 8, 1), (60, 44), (40, 70), (20, 44)], "#7fc0e4", "#4a86c0", (6, 5)); put(q, z.image(1), 56, 56, w=66)
        put(im, drop(q, 0, 4, 4, .3), 342+k*132, 2060)
    im.save(f"{S}/f_battle.png")
if __name__ == "__main__":
    for n, f in (("hero", hero), ("slime", slime), ("bat", bat), ("tower", tower)):
        if "art" in sys.argv or not os.path.exists(f"{S}/f_{n}.png"): f().save(f"{S}/f_{n}.png")
    [f() for n, f in (("lobby", lobby), ("battle", battle)) if n in sys.argv[1:] or not {"lobby", "battle"} & set(sys.argv)]
    W = Image.new("RGB", (1440, 1440)); [W.paste(Image.open(f"{S}/f_{n}.png").convert("RGB").resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, n in enumerate(("lobby", "battle"))]; W.save(f"{S}/s_f2.png")
