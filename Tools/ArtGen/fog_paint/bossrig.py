"""보스를 부위별로 나눠 그린다 (머리·뿔·다리·날개·팔·입·눈). 쉬는 자세로 겹쳐 놓으면 지금까지의 보스 그림과 같다.
  결과: C:/AI/out/rig/<종>_<속성>.png (부위를 모은 한 장) + rig.json (부위의 부모·축·순서·자리)
  좌표는 모두 640×724 그림판 기준이고, 화면 아래쪽(발)은 y=712. 부위의 축(pivot)을 중심으로 돌고 늘어난다"""
import sys, os, json; sys.path.insert(0, "C:/AI/p3d")
import beasts, chars, elem; from beasts import *
from relight import PAL, H as HX, ss as sm, noise as nz
from scipy import ndimage as nd
ROUT = "C:/AI/out/rig"; os.makedirs(ROUT, exist_ok=True)
K = 1.5*.545; PX = 640; FOOT = 1068/1.5; CX = 320              # 그림판 1 = 최종 그림 K픽셀, 발치 y
RED_IN, RED_DK, TOOTH = "#8f2f33", "#4c1a20", "#efe6c8"
class Lay(Fog):
    """부위마다 따로 쌓는 그림판"""
    def __init__(s, *a, **k): super().__init__(*a, **k); s.L = {}; s.order = []; s.zero = s.a
    def lay(s, n):
        if n not in s.L: s.L[n] = np.zeros_like(s.zero); s.order.append(n)
        s.a = s.L[n]; return s
def both(f): [f(s) for s in (-1, 1)]
def sd(s): return "L" if s < 0 else "R"
def mouth(c, x, y, w, h, teeth=True):                    # 벌린 입. 축은 윗변이라 위아래로 늘이면 턱이 벌어진다
    c.lay("Mouth"); c.part([(x-w*.62, y-4, 1), (x+w*.62, y-4, 1), (x+w*.52, y+h*.72), (x, y+h*1.12), (x-w*.52, y+h*.72)], DK3)
    c.fill([(x-w*.5, y, 1), (x+w*.5, y, 1), (x+w*.38, y+h*.66), (x, y+h*.96), (x-w*.38, y+h*.66)], RED_DK); c.fill(ell(x, y+h*.72, w*.26, h*.22), RED_IN)
    if teeth: [c.fill([(x+q*w*.34-w*.09, y-1, 1), (x+q*w*.34+w*.09, y-1, 1), (x+q*w*.34, y+h*.34, 1)], TOOTH) for q in (-1, 1)]
# ---------------------------------------------------------------- 이끼뿔
def stag(e):
    c = Lay(640, 724, seed=12, ss=2); c.oy = 22; R = random.Random(3); X = 320; y0 = 234
    def horn(s):
        c.lay("Antler"+sd(s)); old = chars.leaf
        if e != "grass": chars.leaf = lambda *z, **q: None
        antlers(c, X, y0, s, 1.14, DK, 1); chars.leaf = old; P = lambda x, y: (X+s*x*1.14, y0+y*1.14)
        if e == "water": [drop(c, P(x, y)[0], P(x, y)[1]+18, r) for x, y, r in ((120, -80, 8), (170, -130, 6.5), (76, -110, 6.5), (206, -70, 7.5), (60, -50, 6))]
        if e == "frost": [snow(c, [P(*q) for q in (p if s > 0 else p[::-1])], d, int(d), 5, 3) for p, d in (([(74, -60), (104, -76), (130, -89)], 15), ([(134, -92), (154, -112), (171, -138)], 13), ([(150, -86), (180, -80), (210, -73)], 12), ([(54, -154), (66, -138), (74, -118)], 9))]
    for n, x in (("LegBL", 176), ("LegBR", 464), ("LegFL", 112), ("LegFR", 528)):
        c.lay(n); y = 690; c.br([(x, 500), (x-4, 600), (x, y-8)], 58, 36); c.fill([(x-20, y-18, 1), (x+20, y-18, 1), (x+27, y, 1), (x-27, y, 1)], DK3)
    c.lay("Body")
    def ins(k):
        [k.stroke([(x+(y//46 % 2)*15, y), (x+4+(y//46 % 2)*15, y+26)], 5, DK2, a=.4, b=.2) for x in range(74, 580, 30) for y in range(340, 620, 46) if (x*y) % 7 < 5]
        if e == "water": tide(k, 40, 600, 572, 9, 4, 0)
    c.part([(54, 580), (54, 448), (108, 330), (204, 270), (320, 252), (436, 270), (532, 330), (586, 448), (586, 580), (510, 630), (320, 644), (130, 630)], DK, None, inside=ins)
    if e == "grass":
        for x in range(76, 570, 15):
            if abs(x-320) < 40: continue
            y = 268+((x-320)/266)**2*150; [c.br([(x, y+16), (x+d, y-20-R.random()*18)], 7, 1.8, MOSS[R.randrange(3)]) for d in (-10, 0, 10)]
        for x, y, h in ((120, 330, 66), (164, 296, 50), (500, 304, 58), (540, 356, 44)):
            c.fill([(x, y-h, 1), (x+h*.32, y+4, 1), (x-h*.32, y+4, 1)], "#35524c"); [c.fill([(x, y-h*(1-q*.26), 1), (x+h*(.18+q*.09), y-h*(.60-q*.26), 1), (x-h*(.18+q*.09), y-h*(.60-q*.26), 1)], ("#4e7350", "#456a50", "#3c5f50")[q]) for q in (2, 1, 0)]
        shroom(c, 446, 280, 1.5); shroom(c, 476, 296, 1.0)
    if e == "water":
        for s in (-1, 1):
            for x, y, h, l in ((120, 266, 74, -4), (146, 270, 98, 5), (176, 284, 70, 10), (228, 330, 76, 16)): c.br([(X+s*x, y+8), (X+s*(x+l*.4), y-h*.5), (X+s*(x+l), y-h)], 5, 3, "#3f6f78"); c.fill(ell(X+s*(x+l*.92), y-h+8, 7, 19, s*8), "#7a4a34"); c.fill(ell(X+s*(x+l*.92)-2, y-h+3, 3, 11, s*8), "#a0674a"); c.br([(X+s*(x+l), y-h-10), (X+s*(x+l*1.1), y-h-20)], 2.4, 1.2, "#3f6f78")
            [bob(c, X+s*x, y, r) for x, y, r in ((196, 268, 8), (248, 322, 7), (262, 344, 4.5))]
        pour(c, [(54, 440), (108, 330), (204, 270), (320, 252), (436, 270), (532, 330), (586, 440)], 74, 6, 7, 11); [drop(c, x, y, r) for x, y, r in ((112, 430, 9), (182, 392, 7), (470, 398, 7), (536, 436, 10))]
    if e == "frost":
        for x, y, h in ((120, 330, 66), (164, 296, 50), (500, 304, 58), (540, 356, 44)):
            c.fill([(x, y-h, 1), (x+h*.32, y+4, 1), (x-h*.32, y+4, 1)], "#35524c")
            for q in (2, 1, 0): c.fill([(x, y-h*(1-q*.26), 1), (x+h*(.18+q*.09), y-h*(.60-q*.26), 1), (x-h*(.18+q*.09), y-h*(.60-q*.26), 1)], ("#4d6d74", "#46656e", "#3d5b66")[q]); c.fill([(x, y-h*(1-q*.26), 1), (x+h*(.10+q*.05), y-h*(.77-q*.26)), (x, y-h*(.72-q*.26)), (x-h*(.10+q*.05), y-h*(.77-q*.26))], S_[2])
        snow(c, [(54, 440), (108, 330), (204, 270), (320, 252), (436, 270), (532, 330), (586, 440)], 46, 6, 8, 12); [ice(c, x, y, l, 8) for x, y, l in ((96, 612, 30), (150, 628, 42), (206, 634, 28), (286, 640, 36), (372, 640, 28), (440, 634, 44), (500, 626, 30), (546, 610, 24))]
    both(horn)
    def ear(s):
        c.lay("Ear"+sd(s)); c.part([(X+s*60, 232, 1), (X+s*140, 200), (X+s*176, 224, 1), (X+s*126, 264), (X+s*60, 270, 1)], DK3)
        if e == "frost": snow(c, ([(X+s*92, 220), (X+s*140, 201), (X+s*170, 220)] if s > 0 else [(X-170, 220), (X-140, 201), (X-92, 220)]), 14, 3, 5, 3)
    both(ear); mouth(c, X, 410, 74, 54)
    c.lay("Head"); c.part([(228, 246), (250, 206), (320, 192), (390, 206), (412, 246), (396, 338), (362, 420), (320, 444), (278, 420), (244, 338)], DK3)
    if e == "frost": snow(c, [(234, 240), (252, 206), (320, 192), (388, 206), (406, 240)], 26, 8, 7, 5); ice(c, 320, 436, 26, 7); ice(c, 300, 430, 16, 5.5); ice(c, 340, 430, 18, 5.5)
    if e == "water": drop(c, 320, 462, 9); drop(c, 304, 452, 5)
    both(lambda s: c.stroke([(X+s*18, 398), (X+s*24, 408)], 7, DK2, a=.6, b=.5))
    fog_all(c, .62, "#6f8a86" if e == "grass" else FADE[e], .22 if e == "water" else .5)
    c.lay("Eyes"); both(lambda s: (c.fill(ell(X+s*45, 298, 25, 28, n=120), "#ffcf6a", .35), c.fill(ell(X+s*45, 298, 21, 24, n=120), EYE), c.fill(ell(X+s*45+3, 302, 7.5, 11, n=50), DK)))
    return c
# ---------------------------------------------------------------- 화산뿔
def volcano(e="fire"):
    import fireboss as fb
    c = Lay(640, 724, seed=22, ss=2); c.oy = 22; X = 320
    c.lay("Flame"); [tongue(c, x, y+22, h, v, l) for x, y, h, v, l in ((262, 122, 92, 50, -18), (300, 116, 128, 60, -6), (346, 114, 138, 62, 9), (386, 122, 88, 48, 20))]
    for n, x in (("LegBL", 196), ("LegBR", 444), ("LegFL", 118), ("LegFR", 522)):
        c.lay(n); y = 690; c.part([(x-36, 540, 1), (x+36, 540, 1), (x+34, y-24), (x+42, y, 1), (x-42, y, 1), (x-34, y-24)], DK3, None, inside=lambda k: crack(k, [(x-8, y-6), (x+6, y-34), (x-6, y-62)], 7)); [c.stroke([(x+q, y-15), (x+q*1.1, y-2)], 5, DK2, a=1, b=.6) for q in (-14, 14)]
    def ins(k):
        k.glow(320, 720, 330, "#c2512a", .55)
        for p in ([(120, 356), (176, 372), (212, 344)], [(86, 470), (140, 452), (168, 480)], [(520, 356), (466, 372), (430, 344)], [(556, 470), (500, 452), (474, 480)], [(222, 236), (250, 262), (240, 300)], [(420, 236), (392, 262), (400, 300)]): k.stroke(p, 6, DK2, a=.4, b=.3)
        for p, q in (([(280, 112), (256, 168), (222, 214), (196, 282), (142, 352), (120, 440), (134, 520), (108, 640)], 30), ([(362, 112), (390, 170), (412, 214), (450, 286), (496, 350), (524, 436), (506, 520), (534, 640)], 32), ([(322, 112), (330, 170), (316, 226), (322, 300)], 24), ([(236, 196), (262, 250), (250, 330)], 11), ([(402, 196), (380, 250), (394, 330)], 11)):
            for m, col in ((1.5, "#6d2f22"), (1, F_[0]), (.74, F_[1]), (.42, F_[2]), (.15, F_[3])): k.stroke(p, q*m, col, a=.75, b=.35, peak=.2)
    c.lay("Body"); c.part([(246, 112, 1), (232, 172), (196, 236), (132, 300), (78, 380), (50, 480), (52, 566), (104, 616), (210, 636), (320, 642), (430, 636), (536, 616), (588, 566), (590, 480), (562, 380), (508, 300), (444, 236), (408, 172), (394, 112, 1)], DK, None, inside=ins)
    for a, b, y, q in ((82, 21, 114, DK3), (73, 16.5, 113, F_[0]), (62, 12.6, 113, F_[1]), (44, 8.4, 113, F_[2]), (22, 4, 112, F_[3])): c.fill(ell(320, y, a, b), q)
    both(lambda s: c.lay("Ear"+sd(s)).part([(X+s*78, 404, 1), (X+s*150, 398), (X+s*182, 430, 1), (X+s*130, 458), (X+s*78, 444, 1)], DK3))
    mouth(c, X, 556, 74, 50)
    c.lay("Head"); c.part([(228, 408), (248, 368), (320, 352), (392, 368), (412, 408), (398, 494), (366, 566), (320, 588), (274, 566), (242, 494)], DK3, None, inside=lambda k: (crack(k, [(320, 352), (314, 386), (326, 414)], 7),))
    both(lambda s: (c.stroke([(X+s*17, 540), (X+s*24, 550)], 7, F_[0], a=.6, b=.5), c.stroke([(X+s*22, 420), (X+s*50, 412), (X+s*72, 420)], 8, DK2, a=.4, b=.4)))
    both(lambda s: fb.curl(c.lay("Horn"+sd(s)), X, s, "#4b4447"))
    fog_all(c, .62, FADE["fire"], .42)
    c.lay("Eyes"); both(lambda s: (c.fill(ell(X+s*44, 452, 25, 28, n=120), "#ff9a4a", .45), c.fill(ell(X+s*44, 452, 21, 24, n=120), EYE), c.fill(ell(X+s*44+3, 456, 7.5, 11, n=50), DK)))
    return c
# ---------------------------------------------------------------- 안개깃
def owl(e):
    c = Lay(640, 724, seed=41, ss=2); c.oy = 22; X = 320; A = ACC[e]
    def wing(s):
        c.lay("Wing"+sd(s)); W = lambda P: [(X+s*x*.93, y)+tuple(z) for x, y, *z in P]; arm = [(130, 300), (200, 214), (262, 166), (306, 120)]
        if e == "fire": [tongue(c, *W([(x, y)])[0], h, 34, s*8) for x, y, h in ((180, 244, 62), (226, 202, 72), (268, 172, 62), (304, 134, 54))]
        for i, (x0, y0, x1, y1, t) in enumerate(((150, 320, 196, 606, 40), (176, 296, 242, 566, 42), (204, 262, 278, 510, 42), (232, 226, 302, 446, 40), (262, 190, 314, 374, 38), (286, 154, 318, 296, 34))):
            c.part(W([(x0-t, y0), (x1-t*.72, y1-46), (x1, y1, 1), (x1+t*.34, y1-60), (x0+t*.8, y0-8)]), DK3 if i % 2 else DK, None, inside=lambda k: (k.stroke(W([(x0, y0+40), ((x0+x1)/2, (y0+y1)/2), (x1-4, y1-26)]), 4, DK2, a=.4, b=.2), k.stroke(W([(x1-30, y1-42), (x1+14, y1-52)]), 7, A[0] if e != "grass" else MOSS[0], a=.2, b=.2, op=.9)))
        c.part(W([(90, 350), (150, 262), (206, 204), (262, 152), (304, 104, 1), (326, 128), (312, 190), (262, 250), (206, 318), (150, 400)]), DK)
        if e == "grass": moss(c, W(arm), 1.25, 7+s, 11)
        elif e != "fire": mantle(c, e, W(arm) if s > 0 else W(arm)[::-1], 38, 1.2, 5, 6)
        if e == "frost": [ice(c, *W([(x, y)])[0], l, 7) for x, y, l in ((196, 600, 26), (242, 560, 30), (278, 504, 26), (302, 440, 22))]
        if e == "water": [drop(c, *W([(x, y)])[0], r) for x, y, r in ((198, 634, 9), (246, 594, 8), (304, 472, 8))]
    both(wing)
    def foot(s): x = X+s*66; c.lay("Foot"+sd(s)); c.br([(x, 590), (x, 676)], 44, 30, DK3); [c.br([(x+q*6, 672), (x+q*22, 690), (x+q*27, 698)], 15, 7, DK3) for q in (-1, 0, 1)]
    both(foot)
    def ins(k):
        for r, y in enumerate(range(404, 640, 36)):
            for x in range(-4, 5): u = X+x*36+(r % 2)*18; k.stroke([(u-13, y), (u, y+14), (u+13, y)], 5.4, DK2 if (r+x) % 3 else A[0], a=.5, b=.5)
        if e == "fire": k.glow(X, 690, 250, "#c2512a", .55)
        if e == "water": tide(k, 130, 510, 582, 8, 3, 0)
    c.lay("Body").part([(168, 440), (184, 330), (250, 268), (320, 254), (390, 268), (456, 330), (472, 440), (450, 556), (396, 636), (320, 660), (244, 636), (190, 556)], DK, None, inside=ins)
    both(lambda s: (c.lay("Ear"+sd(s)).part([(X+s*40, 200, 1), (X+s*88, 150), (X+s*150, 62, 1), (X+s*172, 150), (X+s*158, 240, 1)], DK3), c.stroke([(X+s*96, 186), (X+s*126, 136), (X+s*146, 88)], 9, A[1], a=.6, b=.15)))
    c.lay("Head"); c.part([(150, 268), (164, 202), (226, 160), (320, 148), (414, 160), (476, 202), (490, 268), (462, 348), (396, 394), (320, 408), (244, 394), (178, 348)], DK)
    def face(s): x, y = X+s*74, 274; c.fill(ell(x, y, 82, 80, s*8, n=120), DK2); c.fill(ell(x, y+2, 70, 68, s*8, n=120), "#4d6166"); [c.stroke([(x+math.cos(a)*52, y+2+math.sin(a)*50), (x+math.cos(a)*74, y+2+math.sin(a)*72)], 4, DK2, a=.3, b=.3) for a in np.linspace(0, math.tau, 19)[:-1]]
    both(face)
    if e == "grass": moss(c, [(206, 170), (262, 152), (320, 147), (378, 152), (434, 170)], 1.3, 8, 11); shroom(c, 262, 156, 1.3); shroom(c, 238, 166, .9)
    else: mantle(c, e, [(196, 178), (256, 154), (320, 147), (384, 154), (444, 178)], 30, 1.2, 9, 7)
    if e == "fire": [tongue(c, x, 168+abs(x-320)*.08, h, 26, (x-320)*.06+3) for x, h in ((262, 52), (292, 68), (324, 84), (354, 66), (384, 50))]
    c.lay("Mouth"); c.part([(300, 318, 1), (340, 318, 1), (344, 350), (320, 384, 1), (296, 350)], "#a86f34"); c.fill([(305, 318, 1), (335, 318, 1), (337, 346), (320, 370, 1), (303, 346)], RED_DK); c.fill(ell(320, 346, 9, 13), RED_IN)
    c.lay("Beak"); c.fill([(296, 290, 1), (320, 278), (344, 290, 1), (332, 330), (320, 352, 1), (308, 330)], "#c98f4a"); c.fill([(296, 290, 1), (320, 278), (322, 300), (318, 350, 1), (308, 330)], "#e8b76a")
    fog_all(c, .68, FD[e], .42 if e != "water" else .18)
    def eye_(s): x, y = X+s*74, 274; c.fill(ell(x, y, 50, 50, n=140), GLOW[e], .4, wob=0); c.fill(ell(x, y, 43, 44, n=140), EYE); c.fill(ell(x-s*3, y+3, 17, 20, n=80), DK); c.fill(ell(x-s*3-6, y-5, 5, 6, n=40), EYE)
    c.lay("Eyes"); both(eye_); both(lambda s: c.lay("Brow"+sd(s)).part([(X+s*74-s*58, 252, 1), (X+s*64, 228), (X+s*126, 214, 1), (X+s*114, 202), (X+s*34, 216)], DK))
    return c
# ---------------------------------------------------------------- 바위등
def tortoise(e):
    c = Lay(640, 724, seed=43, ss=2); c.oy = 22; X = 320; A = ACC[e]
    def back(s): y = 668; c.lay("LegB"+sd(s)).part([(X+s*196, 500, 1), (X+s*286, 520), (X+s*300, 610), (X+s*286, y, 1), (X+s*206, y, 1), (X+s*190, 610)], DK3)
    def front(s): y = 696; c.lay("LegF"+sd(s)).part([(X+s*104, 520, 1), (X+s*206, 510), (X+s*226, 620), (X+s*222, y, 1), (X+s*110, y, 1), (X+s*98, 620)], DK3, None, inside=(lambda k: vein(k, e, ([(X+s*170, 690), (X+s*158, 650), (X+s*176, 612)],), 7)) if e in ("fire", "water") else None); [c.fill([(X+s*(126+q*34), y-18, 1), (X+s*(146+q*34), y-18, 1), (X+s*(150+q*34), y, 1), (X+s*(122+q*34), y, 1)], "#5b6a6c") for q in range(3)]
    both(back); both(front); c.lay("Body")
    for x, h, t, l in ((150, 150, 62, -10), (224, 214, 78, -6), (322, 262, 92, 4), (414, 204, 76, 10), (488, 140, 58, 8)):
        y = 330+abs(x-320)*.32; c.part([(x-t*.6, y+40, 1), (x-t*.5+l, y-h*.5), (x-t*.24+l, y-h, 1), (x+t*.16+l, y-h*1.06, 1), (x+t*.42+l, y-h*.58), (x+t*.62, y+40, 1)], DK3 if x in (224, 414) else DK, None, inside=lambda k: (vein(k, e, ([(x+l*.5, y-h*.86), (x+10, y-h*.55), (x-8, y-h*.24)],), 7), k.fill([(x+l-4, y-h*1.1, 1), (x+80, y-h*.9, 1), (x+80, y+60, 1), (x+20, y+60, 1), (x+14, y-h*.5)], DK2, .45)))
        p = [(x-t*.42+l, y-h*.72), (x-t*.24+l, y-h), (x+t*.16+l, y-h*1.06), (x+t*.36+l, y-h*.74)]
        if e == "fire": [tongue(c, x+l+q, y-h+4, 50*k, 28*k, q*.3+3) for q, k in ((-14, .8), (4, 1.15), (18, .75))]
        elif e == "grass": moss(c, p, 1.05, 3+x % 7, 10)
        else: mantle(c, e, p, 30, 1, 3+x % 5, 4); c.fill(ell(x+l-t*.04, y-h+13, t*.15, 17), S_[1] if e == "frost" else W_[1]); c.fill(ell(x+l-t*.06, y-h+6, t*.16, 12), S_[2] if e == "frost" else W_[2])
    rim = [(34, 540), (40, 440), (92, 352), (186, 296), (320, 276), (454, 296), (548, 352), (600, 440), (606, 540)]
    def ins(k):
        L = ([(206, 300), (228, 380), (196, 448), (214, 560)], [(434, 300), (412, 380), (444, 448), (426, 560)], [(56, 430), (130, 428), (196, 448)], [(584, 430), (510, 428), (444, 448)], [(228, 380), (320, 360), (412, 380)], [(116, 340), (150, 384), (130, 428)], [(524, 340), (490, 384), (510, 428)], [(130, 428), (112, 500), (120, 560)], [(510, 428), (528, 500), (520, 560)])
        if e == "fire": k.glow(X, 640, 330, "#c2512a", .5)
        vein(k, e, L, 9); k.stroke([(20, 556), (150, 590), (320, 600), (490, 590), (620, 556)], 26, DK2, a=.3, b=.3)
    c.part([(24, 560), (30, 440), (88, 346), (186, 292), (320, 274), (454, 292), (552, 346), (610, 440), (616, 560), (520, 606), (320, 622), (120, 606)], DK, None, inside=ins)
    c.fill([(238, 560), (240, 470), (272, 430), (320, 420), (368, 430), (400, 470), (402, 560), (364, 592), (320, 598), (276, 592)], "#0e1417"); c.fill([(250, 560), (253, 482), (280, 446), (320, 438), (360, 446), (387, 482), (390, 560), (356, 584), (320, 589), (284, 584)], "#080c0e")     # 머리가 드나드는 구멍 (평소에는 머리에 가린다)
    if e == "grass": moss(c, rim[1:5], 1.3, 11, 11); moss(c, rim[4:8], 1.3, 12, 11); shroom(c, 122, 344, 1.7); shroom(c, 152, 330, 1.1); shroom(c, 520, 346, 1.3)
    else: mantle(c, e, rim[1:-1], 46, 1.3, 13, 11)
    if e == "frost": [ice(c, x, 604-abs(x-320)*.06, l, 9) for x, l in ((66, 28), (132, 40), (196, 30), (446, 32), (512, 42), (574, 27))]
    if e == "water": [drop(c, x, y, r) for x, y, r in ((70, 612, 11), (162, 628, 9), (486, 630, 9), (566, 614, 11))]
    c.oy = 22-beasts.NECK; mouth(c, X, 592, 92, 46)
    c.lay("Head"); c.part([(226, 530), (232, 452), (270, 414), (320, 404), (370, 414), (408, 452), (414, 530), (392, 594), (352, 628, 1), (320, 640), (288, 628, 1), (248, 594)], DK3, None, inside=lambda k: (k.stroke([(262, 590), (320, 606), (378, 590)], 6, DK2, a=.3, b=.3), k.fill(ell(302, 560, 5, 8), DK2), k.fill(ell(338, 560, 5, 8), DK2), vein(k, e, ([(320, 408), (314, 440), (324, 470)],), 7)))
    if e == "grass": moss(c, [(268, 418), (320, 404), (372, 418)], 1, 14, 11)
    elif e != "fire": mantle(c, e, [(244, 444), (272, 414), (320, 403), (368, 414), (396, 444)], 22, 1, 4, 5)
    fog_all(c, .7, FD[e], .42 if e != "water" else .18); c.lay("Eyes"); eyes(c, ((276, 506, 23), (364, 506, 23)), GLOW[e])
    both(lambda s: c.lay("Brow"+sd(s)).part([(X+s*16, 484, 1), (X+s*70, 468), (X+s*78, 484, 1), (X+s*44, 488)], DK3)); return c
# ---------------------------------------------------------------- 달두꺼비
def toad(e):
    c = Lay(640, 724, seed=45, ss=2); c.oy = 22; X = 320; A = ACC[e]; G = {"grass": ("#a88f3a", "#e6cf72", "#fff4c0"), "water": ("#5fa9c4", "#b5e6f2", "#f4fdff"), "frost": ("#8fb4c8", "#dcebf2", "#ffffff"), "fire": ("#c9602a", "#ffb04e", "#fff0c0")}[e]
    def hind(s): c.lay("LegB"+sd(s)).part([(X+s*150, 440, 1), (X+s*262, 404), (X+s*310, 470), (X+s*300, 580), (X+s*312, 672), (X+s*300, 692, 1), (X+s*190, 692, 1), (X+s*150, 600)], DK3, None, inside=lambda k: vein(k, e, ([(X+s*262, 430), (X+s*284, 490), (X+s*270, 560)],), 8)); [c.br([(X+s*(228+z*30), 680), (X+s*(240+z*36), 698)], 20, 13, DK3) for z in range(3)]
    both(hind); c.lay("Body"); back = [(74, 430), (104, 330), (176, 268), (320, 246), (464, 268), (536, 330), (566, 430)]; behind(c, e, back, 1.7, 0, 7, 5, .08, .92)
    def ins(k):
        k.fill([(150, 560), (210, 500), (320, 484), (430, 500), (490, 560), (450, 660), (320, 690), (190, 660)], DK2, .75); [k.stroke([(200+z*6, 566+z*26), (320, 584+z*27), (440-z*6, 566+z*26)], 5, DK, a=.4, b=.4, op=.6) for z in range(4)]
        for x, y, r in ((112, 420, 21), (150, 352, 17), (528, 420, 21), (490, 352, 17), (92, 500, 15), (548, 500, 15), (176, 430, 12), (466, 432, 12)): k.fill(ell(x, y, r, r*.86), A[0]); k.fill(ell(x-r*.14, y-r*.16, r*.66, r*.56), A[1]); k.fill(ell(x-r*.3, y-r*.34, r*.24, r*.2), A[3])
        if e == "fire": k.glow(X, 690, 300, "#c2512a", .55)
        if e == "water": tide(k, 40, 600, 604, 9, 4, 0)
    c.part([(58, 560), (56, 440), (96, 340), (176, 270), (320, 246), (464, 270), (544, 340), (584, 440), (582, 560), (530, 650), (320, 690), (110, 650)], DK, None, inside=ins)
    if e == "grass": moss(c, back[:3], 1.25, 15, 11); moss(c, back[4:], 1.25, 16, 11); shroom(c, 110, 340, 1.5); shroom(c, 536, 342, 1.2); shroom(c, 556, 362, .9)
    else: mantle(c, e, back[:4], 40, 1.3, 15, 6); mantle(c, e, back[3:], 40, 1.3, 16, 6)
    def arm(s): c.lay("Arm"+sd(s)).part([(X+s*128, 540, 1), (X+s*196, 530), (X+s*212, 620), (X+s*196, 690, 1), (X+s*132, 690, 1), (X+s*138, 620)], DK3); [c.br([(X+s*(140+z*26), 676), (X+s*(134+z*33), 698)], 19, 12, DK3) for z in range(3)]
    both(arm)
    c.lay("Throat").part(ell(X, 474, 132, 78), DK2, None, inside=lambda k: [k.stroke([(X-120, 470+z*20), (X, 492+z*24), (X+120, 470+z*20)], 5, DK, a=.4, b=.4, op=.5) for z in range(3)]); c.fill(ell(X-46, 448, 30, 14, -14), "#5b7074", .6)
    mouth(c, X, 424, 300, 92, False)
    c.lay("Head"); both(lambda s: c.part([(X+s*64, 300, 1), (X+s*74, 218), (X+s*126, 176), (X+s*182, 206), (X+s*200, 272), (X+s*186, 330, 1)], DK))
    c.part([(112, 400), (136, 318), (220, 282), (320, 274), (420, 282), (504, 318), (528, 400), (470, 462), (320, 482), (170, 462)], DK)
    c.stroke([(132, 392), (180, 430), (320, 448), (460, 430), (508, 392)], 11, DK3, a=.25, b=.25); c.stroke([(138, 384), (184, 421), (320, 439), (456, 421), (502, 384)], 5, "#5b7074", a=.25, b=.25); both(lambda s: c.fill(ell(X+s*22, 346, 6, 9), DK3))
    bump = lambda s: [(X+s*84, 206), (X+s*126, 176), (X+s*178, 200)] if s > 0 else [(X-178, 200), (X-126, 176), (X-84, 206)]
    if e == "frost": both(lambda s: snow(c, bump(s), 19, 3, 5, 4)); [ice(c, x, 440-abs(x-320)*.09, l, 7) for x, l in ((230, 22), (284, 30), (352, 26), (410, 22))]
    if e == "water": both(lambda s: pour(c, bump(s), 20, 3, 4, 4)); drop(c, 196, 470, 9); drop(c, 452, 474, 8)
    if e == "grass": both(lambda s: moss(c, [(X+s*88, 200), (X+s*126, 177), (X+s*168, 192)], .9, 17, 11))
    if e == "fire": both(lambda s: tongue(c, X+s*126, 186, 52, 30, s*6+3))
    c.part([(X-120, 320, 1), (X-92, 246), (X, 228), (X+92, 246), (X+120, 320, 1)], DK)
    c.lay("Moon")
    for r, col in ((62, G[0]), (56, G[1]), (45, G[2])):
        t = np.linspace(math.radians(-22), math.radians(202), 40); o = [(X+math.cos(z)*r, 196+math.sin(z)*r) for z in t]; i = [(X+math.cos(z)*r*.80, 178+math.sin(z)*r*.80) for z in t[::-1]]; c.fill([(*o[0], 1)]+o[1:-1]+[(*o[-1], 1)]+i[1:-1], col, wob=0)
    fog_all(c, .7, FD[e], .4 if e != "water" else .18, skip=("Throat",))
    c.lay("Eyes"); both(lambda s: (c.fill(ell(X+s*130, 246, 45, 45, n=120), GLOW[e], .4, wob=0), c.fill(ell(X+s*130, 246, 38, 39, n=120), EYE), c.fill(ell(X+s*128, 251, 23, 10, n=80), DK)))
    both(lambda s: c.lay("Brow"+sd(s)).part([(X+s*130-46, 230, 1), (X+s*130-20, 214), (X+s*130+20, 214), (X+s*130+46, 230, 1), (X+s*130+44, 202), (X+s*130-44, 202)], DK)); return c
# ---------------------------------------------------------------- 그믐나무
def elder(e):
    c = Lay(640, 724, seed=47, ss=2); c.oy = 22; X = 320; A = ACC[e]; R = random.Random(9)
    B = (([(300, 330), (226, 232), (150, 190), (92, 120), (70, 48)], 58, 8), ([(206, 214), (132, 222), (56, 196), (18, 214)], 30, 6), ([(140, 180), (146, 112), (120, 42)], 26, 6), ([(300, 320), (268, 186), (222, 112), (226, 26)], 46, 7), ([(244, 146), (276, 84), (274, 22)], 22, 5), ([(340, 330), (414, 232), (490, 190), (548, 120), (570, 48)], 58, 8), ([(434, 214), (508, 222), (584, 196), (622, 214)], 30, 6), ([(500, 180), (494, 112), (520, 42)], 26, 6), ([(340, 320), (372, 186), (418, 112), (414, 26)], 46, 7), ([(396, 146), (364, 84), (366, 22)], 22, 5))
    B = tuple(([(X+(x-X)*.90, y) for x, y in p], a, z) for p, a, z in B); TIP = [p[-1] for p, _, _ in B]+[p[-2] for p, _, _ in B]
    def crown(s):
        c.lay("Crown"+sd(s)); I = range(0, 5) if s < 0 else range(5, 10)
        if e == "fire": [tongue(c, TIP[i][0], TIP[i][1]+10, (58, 44, 52, 62, 46, 58, 44, 52, 62, 46)[i], 26, (TIP[i][0]-X)*.03+4) for i in I]
        for i in I: c.br(*B[i], DK)
        if e == "grass": [leaf(c, TIP[i+k][0]+R.uniform(-8, 8), TIP[i+k][1]+R.uniform(-4, 12), R.uniform(28, 42), R.uniform(8, 12), a+R.uniform(-16, 16), MOSS[(i+k+j) % 3], MOSS[0]) for k in (0, 10) for i in I for j, a in enumerate((-150, -95, -40, 15, 165))]
        for i in I:
            p, a, z = B[i]; q = [tuple(v[:2]) for v in curve(p, step=6)]; n = len(q); u = q[int(n*.3):int(n*.94)]; u = u if u[0][0] < u[-1][0] else u[::-1]
            if e in ("frost", "water") and abs(u[-1][0]-u[0][0]) > 26: u = [(x, y-a*.16) for x, y in u[::max(1, len(u)//5)]]; (snow if e == "frost" else pour)(c, u, 17 if a > 30 else 12, 3+i, 4, 4)
            if e == "fire" and a > 40: c.stroke([(x, y) for x, y in q[int(n*.2):int(n*.8):4]], 7, F_[0], a=.4, b=.2); c.stroke([(x, y) for x, y in q[int(n*.24):int(n*.76):4]], 3.4, F_[1], a=.4, b=.2)
        m = lambda x: (x < X) == (s < 0)
        if e == "frost": [ice(c, x, y+4, l, 6) for x, y, l in ((60, 210, 26), (100, 214, 18), (580, 212, 26), (540, 216, 18)) if m(x)]
        if e == "water": [drop(c, x, y, r) for x, y, r in ((52, 226, 9), (108, 236, 7), (590, 226, 9), (530, 238, 7), (246, 92, 7), (396, 96, 7)) if m(x)]
    both(crown)
    def roots(s):
        c.lay("Root"+sd(s))
        for x0, x1, x2, a in ((70, 150, 236, 62), (40, 96, 150, 58), (10, 34, 62, 50)): c.br([(X+s*x0, 560), (X+s*x1, 620), (X+s*x2, 686), (X+s*(x2+26), 696)], a, 9, DK3)
    both(roots)
    def hand(s):
        c.lay("Hand"+sd(s)); c.br([(X+s*200, 382), (X+s*258, 436), (X+s*270, 510)], 40, 24, DK3); [c.br([(X+s*268, 500), (X+s*(258+z*17), 548), (X+s*(250+z*24), 586)], 15, 4, DK3) for z in (-1, 0, 1, 2)]
        if e == "frost": ice(c, X+s*262, 596, 20, 6)
        if e == "water": drop(c, X+s*258, 612, 8)
    both(hand); both(lambda s: c.lay("Arm"+sd(s)).br([(X+s*80, 410), (X+s*140, 392), (X+s*200, 382)], 54, 40, DK3))
    def ins(k):
        for x in range(214, 440, 24): k.stroke([(x, 300+(x % 5)*12), (x+(x-320)*.04+5, 400), (x+(x-320)*.10, 480), (x+(x-320)*.3, 640)], 5, DK2, a=.3, b=.3)
        if e == "fire": k.glow(X, 560, 230, "#c2512a", .5)
        vein(k, e if e in ("fire", "water") else "grass", ([(232, 330), (222, 400), (240, 470), (214, 560)], [(412, 330), (420, 410), (402, 480), (428, 570)], [(300, 606), (314, 640), (296, 680)]), 9)
    c.lay("Body"); c.part([(214, 300, 1), (262, 268), (320, 282), (378, 268), (426, 300, 1), (440, 400), (442, 500), (486, 600), (520, 668), (420, 650), (320, 668), (220, 650), (120, 668), (154, 600), (198, 500), (200, 400)], DK, None, inside=ins)
    if e == "grass": moss(c, [(214, 300), (262, 268), (320, 282), (378, 268), (426, 300)], 1.2, 18, 11); shroom(c, 206, 430, 1.6); shroom(c, 184, 446, 1.1); shroom(c, 444, 520, 1.4)
    if e == "frost": mantle(c, e, [(212, 302), (262, 268), (320, 282), (378, 268), (428, 302)], 26, 1, 6, 6)
    M = [(244, 496, 1), (272, 512), (290, 500, 1), (306, 518), (322, 504, 1), (338, 518), (354, 500, 1), (372, 512), (400, 496, 1), (384, 552), (356, 560, 1), (342, 546), (322, 566, 1), (300, 546), (286, 560, 1), (258, 548)]
    c.lay("Mouth"); c.fill([(238, 484, 1), (280, 500), (322, 494), (364, 500), (406, 484, 1), (392, 560), (322, 582), (252, 560)], DK3); c.fill(M, {"grass": "#3e5a46", "water": W_[0], "frost": "#6f92a8", "fire": F_[0]}[e]); (c.fill([(x*.72+322*.28, y*.72+530*.28)+tuple(z) for x, y, *z in M], {"fire": F_[1], "water": W_[1]}[e]) if e in ("fire", "water") else None)
    fog_all(c, .72, FD[e], .4 if e != "water" else .18)
    c.lay("Body"); both(lambda s: c.fill([(X+s*12, 416, 1), (X+s*42, 376), (X+s*98, 368, 1), (X+s*102, 420), (X+s*70, 452), (X+s*26, 444)], DK3))
    c.lay("Eyes"); both(lambda s: (c.fill(ell(X+s*58, 412, 32, 32, n=120), GLOW[e], .4, wob=0), c.fill(ell(X+s*58, 412, 25, 27, n=120), EYE), c.fill(ell(X+s*56, 416, 8.5, 12.5, n=60), DK)))
    both(lambda s: c.lay("Brow"+sd(s)).part([(X+s*10, 404, 1), (X+s*100, 376, 1), (X+s*96, 356, 1), (X+s*20, 382, 1)], DK)); return c
# ---------------------------------------------------------------- 안개 물들임과 다시 칠하기 (온몸을 기준으로)
def fog_all(c, y0, col, k, skip=()):
    for n in c.order:
        if n not in skip: c.a = c.L[n]; cfade(c, y0, col, k)
def image(a, w=640, h=724):                             # 미리곱 알파 그림판 → 최종 크기
    im = Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8), "RGBa"); return im.resize((round(w*K), round(h*K)), Image.LANCZOS)
SHINY = ("Eyes", "Moon", "Beak")
def relight_parts(L, el, seed, fog=1.15, body=1.1, px=2.5):
    """relight.py와 같은 처리. 부위마다 제 둥근 면을 쓰되, 아래쪽 안개는 온몸 높이를 기준으로 삼고 안쪽 이음매의 빛 테두리는 약하게 한다"""
    A = {n: np.asarray(im.convert("RGBA"), np.float32)/255 for n, im in L.items()}; R, U, B = (HX(c) for c in PAL[el]); O = {}
    rest = [n for n in A if n != "Mouth" and n != "Throat"]; un = np.max([A[n][..., 3] for n in rest], 0); h, w = un.shape; ys = np.where(un.max(1) > .5)[0]; y0, y1 = ys[0], ys[-1]; yy = np.repeat((np.arange(h)[:, None]-y0)/max(1, y1-y0), w, 1)
    inner = nd.gaussian_filter((nd.distance_transform_edt(un > .5) > 9*px/2.5).astype(np.float32), 2); N1, N2, N3 = nz(h, w, int(18*px), seed), nz(h, w, int(6*px), seed+1), nz(h, w, int(12*px), seed+2); brush = .55*N1+.45*N2; g = np.random.default_rng(seed+5).normal(0, 1, (h, w)).astype(np.float32); g = nd.gaussian_filter(g, .7*px); g /= g.std()
    for n, a in A.items():
        if n in SHINY: O[n] = L[n].convert("RGBA"); continue
        rgb_, al = a[..., :3].copy(), a[..., 3]; solid = al > .5
        if not solid.any(): O[n] = L[n].convert("RGBA"); continue
        lum = rgb_@np.array([.3, .59, .11], np.float32); sat = rgb_.max(-1)-rgb_.min(-1); dark = sm(.46, .20, lum)*sm(.42, .16, sat)
        d = nd.distance_transform_edt(solid); r = max(6., np.percentile(d[solid], 97)); z = np.sqrt(np.clip(1-(1-np.clip(d/r, 0, 1))**2, 0, 1))*r; z = nd.gaussian_filter(z, 4.5*px); gy, gx = np.gradient(z); q = np.stack([-gx, -gy, np.ones_like(z)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True)
        V = np.array([-.42, -.80, .43], np.float32); V /= np.linalg.norm(V); lit = np.clip(q@V, 0, 1); lit2 = lit+(brush-.5)*.09; out = rgb_; m = (dark*body)[..., None]
        top = sm(.34, .86, lit2)[..., None]; out = out*(1-m*top*.34)+U*(m*top*.34); t = m*.05*sm(.3, .9, brush)[..., None]; out = out*(1-t)+U*t
        f = (sm(.45, 1.05, yy+(brush-.5)*.08)*.34*fog)[..., None]*m*(.5 if n == "Throat" else 1); out = out*(1-f)+B*f
        det = lum-nd.gaussian_filter(lum*al, 3*px)/(nd.gaussian_filter(al, 3*px)+1e-4); out = np.clip(out+(det*.9*dark*solid)[..., None], 0, 1)
        k = 2.6*px; sh = nd.shift(al, (k*.92, k*.5), order=1, mode="constant"); edge = np.clip(al-sh, 0, 1); edge = nd.gaussian_filter(edge, .55*px)*al; wob = .55+.75*N3
        e = np.clip(edge*1.35*wob, 0, 1)*(1-.55*sm(.5, 1., yy))*(.35+.65*dark)*(1-.5*inner); out = out*(1-.80*e[..., None])+R*(.80*e[..., None]); out = out*(1+.022*g[..., None])
        O[n] = Image.fromarray((np.concatenate([np.clip(out, 0, 1), al[..., None]], -1)*255+.5).astype(np.uint8), "RGBA")
    # 눈 둘레의 은은한 빛은 눈 그림에 함께 넣는다
    ey = A["Eyes"]; lum = ey[..., :3]@np.array([.3, .59, .11], np.float32); em = ((lum > .8) & (ey[..., 3] > .9)).astype(np.float32); gl = np.clip(nd.gaussian_filter(em, 6*px)*1.3, 0, .26)*(1-ey[..., 3]); col = HX("#fff1c4"); al = ey[..., 3]+gl; rgb_ = (ey[..., :3]*ey[..., 3:]+col*gl[..., None])/np.maximum(al, 1e-4)[..., None]; O["Eyes"] = Image.fromarray((np.concatenate([np.clip(rgb_, 0, 1), np.clip(al, 0, 1)[..., None]], -1)*255+.5).astype(np.uint8), "RGBA"); return O
# ---------------------------------------------------------------- 뼈대: 부위 → (부모, 축 x, 축 y, 그리는 순서). y는 그림판 좌표(oy 포함)
def S2(n, par, x, y, z, parS=False): return {n+"L": (par+"L" if parS else par, 320-x, y, z), n+"R": (par+"R" if parS else par, 320+x, y, z)}
NK = beasts.NECK
RIG = {
 "stag": {**S2("LegB", "All", 144, 530, 1), **S2("LegF", "All", 208, 530, 2), "Body": ("All", 320, 660, 3), **S2("Antler", "Head", 28, 256, 4), **S2("Ear", "Head", 84, 270, 5), "Mouth": ("Head", 320, 430, 6), "Head": ("Body", 320, 350, 7), "Eyes": ("Head", 320, 320, 9)},
 "volcano": {"Flame": ("Body", 320, 142, 0), **S2("LegB", "All", 124, 566, 1), **S2("LegF", "All", 202, 566, 2), "Body": ("All", 320, 660, 3), **S2("Ear", "Head", 84, 446, 4), "Mouth": ("Head", 320, 574, 5), "Head": ("Body", 320, 500, 6), **S2("Horn", "Head", 60, 410, 7), "Eyes": ("Head", 320, 474, 9)},
 "owl": {**S2("Wing", "Body", 128, 350, 0), **S2("Foot", "All", 66, 630, 1), "Body": ("All", 320, 672, 2), **S2("Ear", "Head", 100, 225, 3), "Head": ("Body", 320, 390, 4), "Mouth": ("Head", 320, 342, 5), "Beak": ("Head", 320, 304, 6), "Eyes": ("Head", 320, 296, 7), **S2("Brow", "Head", 74, 250, 8)},
 "tortoise": {**S2("LegB", "All", 244, 540, 0), **S2("LegF", "All", 158, 550, 1), "Body": ("All", 320, 470, 2), "Mouth": ("Head", 320, 614-NK, 3), "Head": ("Body", 320, 540-NK, 4), "Eyes": ("Head", 320, 528-NK, 6), **S2("Brow", "Head", 46, 500-NK, 7)},
 "toad": {**S2("LegB", "All", 226, 690, 0), "Body": ("All", 320, 700, 1), "Throat": ("Body", 320, 450, 2), **S2("Arm", "Body", 166, 560, 3), "Mouth": ("Head", 320, 446, 4), "Head": ("Body", 320, 440, 5), "Moon": ("Head", 320, 240, 6), "Eyes": ("Head", 320, 268, 7), **S2("Brow", "Head", 130, 236, 8)},
 "elder": {**S2("Crown", "Body", 30, 350, 0), **S2("Root", "All", 40, 600, 1), **S2("Hand", "Arm", 196, 406, 2, True), **S2("Arm", "Body", 92, 430, 3), "Body": ("All", 320, 690, 4), "Mouth": ("Body", 322, 512, 5), "Eyes": ("Body", 320, 434, 6), **S2("Brow", "Body", 54, 404, 7)},
}
FN = {"stag": stag, "volcano": volcano, "owl": owl, "tortoise": tortoise, "toad": toad, "elder": elder}
ELEM = {"stag": ("grass", "water", "frost"), "volcano": ("fire",), **{n: ("grass", "water", "frost", "fire") for n in ("owl", "tortoise", "toad", "elder")}}
def make(a):
    n, e = a; c = FN[n](e); L = {p: image(c.L[p]) for p in c.order}; assert set(L) == set(RIG[n]), set(L) ^ set(RIG[n]); L = relight_parts(L, e, len(n)*7+ord(n[0]))
    parts = {}; boxes = []
    for p, im in L.items():
        b = im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox(); pad = 3; b = (max(0, b[0]-pad), max(0, b[1]-pad), min(im.width, b[2]+pad), min(im.height, b[3]+pad)); parts[p] = (im.crop(b), b); boxes.append((b[3]-b[1], b[2]-b[0], p))
    # 선반 쌓기: 키 큰 것부터 (부위 사이 4픽셀)
    boxes.sort(reverse=True); best = None
    for W in (768, 1024, 1152):
        x = y = sh = 0; pos = {}
        for h, w, p in boxes:
            if x+w > W: x = 0; y += sh+4; sh = 0
            pos[p] = (x, y); x += w+4; sh = max(sh, h)
        if best is None or W*(y+sh) < best[0]: best = (W*(y+sh), W, y+sh, pos)
    _, W, Ht, pos = best; W += -W % 4; Ht += -Ht % 4; S = Image.new("RGBA", (W, Ht)); J = {}
    for p, (im, b) in parts.items():
        S.paste(im, pos[p]); x, y = pos[p]; px_, py_ = RIG[n][p][1]*K, RIG[n][p][2]*K
        J[p] = {"rect": [x, Ht-y-im.height, im.width, im.height], "pivot": [round((px_-b[0])/im.width, 5), round(1-(py_-b[1])/im.height, 5)]}
    S.save(f"{ROUT}/{n}_{e}.png"); json.dump({"size": [W, Ht], "parts": J}, open(f"{ROUT}/{n}_{e}.json", "w")); return n, e, W, Ht
def dump():
    J = {n: {p: {"parent": q[0], "x": round((q[1]-CX)*K/PX, 5), "y": round((FOOT-q[2])*K/PX, 5), "z": q[3]} for p, q in r.items()} for n, r in RIG.items()}; json.dump(J, open(ROUT+"/rig.json", "w"), indent=1)
if __name__ == "__main__":
    import time; from multiprocessing import Pool; t = time.time(); W = [(n, e) for n in FN for e in ELEM[n] if len(sys.argv) < 2 or any(a in f"{n}_{e}" for a in sys.argv[1:])]
    with Pool(6) as p: r = p.map(make, W, chunksize=1)
    dump(); print(r, round(time.time()-t, 1))
