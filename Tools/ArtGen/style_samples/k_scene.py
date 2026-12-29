"""샘플 11 「판화책」 — 파랑·산호·노랑 잉크 세 판을 겹쳐 찍은 인쇄물. 망점, 살짝 어긋난 판, 기하학 모양
   그림의 RGB 자리에 색 대신 (파랑, 산호, 노랑) 잉크 농도를 넣고 마지막에 한꺼번에 찍는다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n_base import *
q_ = lambda b, p, y: (round(b*255), round(p*255), round(y*255))
BL, PK, YE, PL, OR, GR, NO, SKY, BL2 = q_(1, 0, 0), q_(0, 1, 0), q_(0, 0, 1), q_(1, 1, 0), q_(0, 1, 1), q_(.62, 0, 1), q_(0, 0, 0), q_(.32, 0, 0), q_(.68, 0, 0)
INKS = (("#2b4ba6", 18, 7.2, 3, -2), ("#ff5a55", 72, 7.2, -4, 3), ("#ffd23c", 45, 8.0, 2, 5)); PAPER = "#f8f2e4"
class Riso(Canvas):
    def __init__(s, w, h, line=4, **k): super().__init__(w, h, line=line, wob=k.pop("wob", .7), ink=PL, **k)
    def _edge(s, *a, **k): pass
    def part(s, sh, col, shade=None, off=(12, 8), inside=None, **k): super().part(sh, col, shade, off, inside, 0, None, 0)
    def over(s, sh, b=0, p=0, y=0):                   # 아래 색을 지우지 않고 잉크를 덧찍는다
        M = s.mask(s._wob(s._pos(sh)))
        if M is None: return
        m, sy, sx = M; m = m if s.clip is None else m*s.clip[sy, sx]; a = s.a[sy, sx]; a[..., :3] = np.maximum(a[..., :3], m[..., None]*np.array([b, p, y], np.float32)*(a[..., 3:] if s.clip is not None else 1)); a[..., 3] = np.maximum(a[..., 3], m if s.clip is None else 0)
def press(im, seed=1):
    a = np.asarray(im.convert("RGB"), np.float32)/255; h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); out = np.ones((h, w, 3), np.float32)*np.array(rgb(PAPER), np.float32)/255; g = np.random.default_rng(seed)
    for ch, (ink, an, pt, dx, dy) in enumerate(INKS):
        v = np.roll(a[..., ch], (dy, dx), (0, 1)); r = math.radians(an); c, s = math.cos(r)*2*math.pi/pt, math.sin(r)*2*math.pi/pt; scr = (np.cos(xx*c+yy*s)+np.cos(-xx*s+yy*c))/4+.5; on = np.clip((v*1.3-.15-scr)*3.4+.5, 0, 1)
        n = g.random((h//2+1, w//2+1)).astype(np.float32); n = np.kron(n, np.ones((2, 2), np.float32))[:h, :w]; wear = noise(xx/150+ch*7, yy/210)*.5+noise(xx/26, yy/40+ch*5)*.5; on *= 1-.55*(n > .978-.03*np.clip(wear, 0, 1)); on *= .95-.06*np.clip(wear, -1, 1); out *= 1-on[..., None]*(1-np.array(rgb(ink), np.float32)/255)
    return Image.fromarray(np.clip(out*255, 0, 255).astype(np.uint8))
def star(x, y, r, n=5, k=.46, rot=-90): return [(x+math.cos(math.radians(rot+q*180/n))*r*(1 if q % 2 == 0 else k), y+math.sin(math.radians(rot+q*180/n))*r*(1 if q % 2 == 0 else k), 1) for q in range(2*n)]
def hero():
    c = Riso(360, 480, seed=3)
    c.part([(104, 188), (66, 200), (30, 176), (14, 200), (34, 238), (78, 250), (120, 232)], BL, q_(1, .5, 0), (0, 12)); c.stroke([(60, 196), (52, 218), (62, 242)], 5, NO, a=1, b=1); c.stroke([(32, 188), (26, 208), (36, 228)], 5, NO, a=1, b=1); c.part(star(16, 178, 17), PK)
    for x in (142, 196): c.part([(x, 404, 1), (x+26, 404, 1), (x+27, 446), (x+42, 462, 1), (x-6, 462, 1)], PL)
    c.part([(168, 220), (124, 250), (92, 340), (70, 420, 1), (276, 420, 1), (250, 330), (216, 250)], PK, q_(.55, 1, 0), (30, 4), lambda k: ([k.fill(ell(x, y, 9), OR) for x, y in ((120, 380), (160, 350), (200, 384), (236, 350), (168, 404), (140, 306), (212, 304), (244, 398), (92, 408))], k.stroke([(172, 240), (170, 420)], 5, PL, a=1, b=1)))
    c.part([(206, 262), (246, 276), (286, 250), (298, 270), (268, 310), (216, 306)], PK, q_(.55, 1, 0), (2, 14)); c.stroke([(304, 340), (300, 130)], 11, PL, a=1, b=1); c.part(ell(297, 258, 14), NO); c.stroke(ell(297, 258, 14, n=90), 4, PL, a=1, b=1); c.part(star(300, 104, 40, 8, .55), YE); c.part(star(300, 104, 25, 8, .55), OR); c.fill(ell(300, 104, 8), NO)
    c.part(ell(168, 184, 60, 56), NO); c.stroke(ell(168, 184, 60, 56, n=300), 5, PL, a=1, b=1); c.part([(108, 190), (112, 146), (168, 128), (226, 146), (230, 192), (212, 160), (190, 172, 1), (176, 154), (150, 174, 1), (136, 158), (120, 178)], BL)
    for x in (146, 194): c.fill(ell(x, 192, 7, 10), PL)
    c.fill(ell(130, 208, 11, 8), q_(0, .55, 0)); c.fill(ell(210, 208, 11, 8), q_(0, .55, 0)); c.stroke([(160, 212), (170, 220), (181, 212)], 5, PL, a=.8, b=.8)
    c.part([(100, 142, 1), (134, 78), (142, 30), (192, 4), (246, 26, 1), (206, 44), (212, 90), (238, 142, 1)], PK, q_(.55, 1, 0), (22, 0), lambda k: [k.stroke([(90, y), (170, y+12), (250, y-4)], 11, OR, a=1, b=1) for y in (62, 92)]); c.part([(44, 150, 1), (100, 128), (168, 134), (240, 126), (300, 146, 1), (240, 164), (168, 168), (98, 164)], PL); return trim(c.image(2))
def slime(big=False):
    c = Riso(420, 420, seed=7, ss=4 if big else 3)
    for x, d in ((142, -1), (262, 1)): c.stroke([(x, 280), (x+d*4, 330), (x+d*2, 372)], 20, BL, a=1, b=1); c.part([(x-20, 356, 1), (x+18, 356, 1), (x+20+(16 if d > 0 else 0), 392, 1), (x-20-(16 if d < 0 else 0), 392, 1)], OR, PL, (0, 10))
    c.part([(40, 306, 1), (44, 210), (90, 120), (170, 84), (216, 60), (204, 88), (290, 116), (350, 200), (366, 306, 1), (338, 290), (312, 318, 1), (282, 296), (250, 324, 1), (214, 298), (180, 326, 1), (148, 296), (112, 320, 1), (78, 292)], BL, q_(1, .55, 0), (40, 10), lambda k: (k.fill([(66, 250), (72, 190), (112, 134), (132, 142), (100, 196), (88, 254)], q_(.5, 0, 0)), k.fill(ell(148, 118, 15, 9, -24), NO), [k.fill(ell(x, y, r), q_(.5, 0, 0)) for x, y, r in ((316, 240, 13), (296, 270, 8), (94, 282, 8), (330, 210, 7))]))
    for p in ([(214, 66), (196, 34), (156, 30), (164, 58)], [(214, 66), (226, 24), (268, 12), (262, 46)]): c.part(p, GR, None)
    for x, y, r in ((134, 192, 30), (206, 172, 38), (280, 194, 28)): c.part(ell(x, y, r, n=120), NO); c.fill(ell(x+6, y+5, r*.46, n=60), PL); c.fill(ell(x+1, y-2, r*.15, n=30), NO)
    c.part([(128, 244, 1), (204, 256), (286, 242, 1), (262, 280), (206, 290), (150, 280)], PL, inside=lambda k: (k.fill(poly((156, 236), (178, 236), (178, 262), (156, 262)), NO), k.fill(poly((226, 236), (246, 236), (246, 260), (226, 260)), NO))); c.part([(190, 270, 1), (232, 268, 1), (238, 316), (228, 342), (204, 340), (194, 314)], PK, q_(0, .55, 0), (10, 0), lambda k: k.stroke([(213, 274), (216, 322)], 4, PL, a=1, b=.4)); return trim(c.image(2))
def eye():
    c = Riso(420, 280, seed=9); X, Y = 210, 134
    for s in (-1, 1): c.part([(X+s*40, Y-24, 1), (X+s*84, Y-92), (X+s*140, Y-112, 1), (X+s*188, Y-60), (X+s*196, Y+10, 1), (X+s*164, Y-14), (X+s*146, Y+36, 1), (X+s*118, Y+2), (X+s*92, Y+48, 1), (X+s*70, Y+14), (X+s*44, Y+34, 1)], BL, q_(1, .55, 0), (4, 22), lambda k, s=s: [k.stroke([(X+s*138, Y-106), (X+s*(100+q*.4), Y-34), (X+s*q, Y+z)], 5, NO, a=1, b=1) for q, z in ((146, 30), (92, 42), (190, 6))])
    for d in (-18, 18): c.stroke([(X+d, Y+56), (X+d, Y+86), (X+d-9, Y+98)], 7, PL, a=1, b=1); c.stroke([(X+d, Y+84), (X+d+10, Y+98)], 7, PL, a=1, b=1)
    c.part(ell(X, Y, 70, n=200), NO, q_(0, .5, 0), (12, 12)); c.stroke(ell(X, Y, 70, n=400), 7, PL, a=1, b=1); c.part(ell(X+4, Y+8, 38, n=120), OR); c.fill(ell(X+4, Y+8, 21, n=80), PL); c.fill(ell(X-8, Y-6, 10, n=40), NO); [c.stroke([(X+math.cos(a)*68, Y+math.sin(a)*68), (X+math.cos(a+.12)*46, Y+math.sin(a+.12)*46)], 3.4, PK, a=1, b=.3) for a in (2.6, 3.1, 3.7, 0.2)]; c.part([(X-70, Y-14), (X-46, Y-58), (X, Y-72), (X+48, Y-56), (X+70, Y-12), (X, Y-34)], PL); return trim(c.image(2))
def stack():
    c = Riso(480, 560, seed=5); 
    for s, x in ((-1, 96), (1, 384)): c.stroke([(x, 270), (x+s*44, 340), (x+s*20, 430)], 42, BL, a=1, b=.9); [c.stroke([(x+s*20+d, 430), (x+s*20+d*1.7, 474)], 17, BL, a=1, b=1) for d in (-20, 0, 20)]
    c.part([(92, 516, 1), (74, 440), (120, 384), (240, 368), (366, 386), (408, 446), (390, 518, 1)], BL2, PL, (40, 14), lambda k: [k.fill(tf(poly((-24, -5), (24, -5), (24, 5), (-24, 5)), x, y, r), BL) for x, y, r in ((150, 460, -14), (240, 488, 6), (320, 440, 12))]); c.part([(84, 380), (66, 300), (110, 236), (240, 216), (376, 238), (412, 304), (390, 378), (240, 398)], BL, q_(1, .55, 0), (44, 14)); c.part([(134, 232), (126, 160), (170, 104), (246, 92), (320, 110), (352, 168), (338, 232), (240, 246)], BL2, PL, (34, 14))
    for x in (196, 284): c.part(ell(x, 172, 26, n=90), NO); c.fill(ell(x+4, 178, 11, n=40), PL); c.part(tf(poly((-34, -9), (34, -9), (34, 9), (-34, 9)), x, 142, 14 if x < 240 else -14), PL)
    c.part([(170, 290, 1), (240, 302), (316, 288, 1), (298, 336), (238, 346), (188, 334)], PL, inside=lambda k: [k.fill(poly((x, 280), (x+22, 280), (x+22, 312), (x, 312)), NO) for x in (196, 246)])
    c.part([(232, 92), (240, 58), (272, 40), (300, 56), (326, 60, 1), (300, 74), (290, 94)], PK); c.fill(ell(286, 58, 4.5), PL); [c.part(tf([(0, 0, 1), (-16, -16), (0, -44), (16, -16)], x, y, r), GR) for x, y, r in ((130, 246, -40), (146, 240, 4), (166, 236, 36))]; return trim(c.image(2))
def tree(k=0):
    c = Riso(300, 440, seed=k+2); c.part(poly((138, 330), (164, 330), (168, 430), (134, 430)), PL)
    if k == 0: c.part(ell(150, 190, 128, 148, n=300), GR, q_(1, 0, 1), (56, 22), lambda z: [z.fill(tf([(0, -15, 1), (10, 0), (0, 15, 1), (-10, 0)], x, y, 30), YE) for x, y in ((90, 120), (140, 90), (80, 190), (140, 170), (110, 250), (180, 230), (190, 130))])
    else: [c.part([(150, y, 1), (150+w, y+130, 1), (150, y+142), (150-w, y+130, 1)], GR, q_(1, 0, 1), (w*.5, 0)) for y, w in ((190, 126), (112, 104), (36, 78))]
    return trim(c.image(2))
def bloom(c, x, y, k, col): c.stroke([(x, y), (x+1, y-20*k)], 3*k, BL, a=1, b=1); c.part([(x+math.cos(q/12*6.283)*(9 if q % 2 else 6)*k, y-24*k+math.sin(q/12*6.283)*(9 if q % 2 else 6)*k) for q in range(12)], col); c.fill(ell(x, y-24*k, 2.8*k), YE if col != YE else OR)
def rock(): c = Riso(220, 150, seed=4); c.part([(10, 134, 1), (22, 74), (70, 30), (130, 24), (184, 62), (206, 134, 1)], q_(.32, 0, 0), BL2, (40, 14)); return trim(c.image(2))
K_ = lambda n: Image.open(f"{S}/k_{n}.png")
def over_put(im, sp, x, y, w, foot=True):              # 판끼리 겹쳐 찍기: 농도가 더 짙은 쪽을 남긴다
    B = Image.new("RGB", im.size, (0, 0, 0)); put(B, sp, x, y, w=w, foot=foot); im.paste(ImageChops.lighter(im, B))
def lobby():
    c = Riso(540, 1080, seed=2); R = c.R; c.fill(poly((-9, -9), (549, -9), (549, 1089), (-9, 1089)), NO, wob=0); c.fill(poly((0, 52), (540, 52), (540, 838), (0, 838)), YE, wob=0)
    for a in range(0, 360, 15): r = math.radians(a); c.fill([(270, 470, 1), (270+math.cos(r-.055)*900, 470+math.sin(r-.055)*900, 1), (270+math.cos(r+.055)*900, 470+math.sin(r+.055)*900, 1)], q_(0, .22, 1), wob=0)
    c.fill(poly((-9, 838), (549, 838), (549, 1089), (-9, 1089)), NO, wob=0); c.part([(-20, 720), (90, 684), (210, 712), (340, 676), (460, 706), (560, 690), (560, 838, 1), (-20, 838, 1)], q_(.5, 0, 1), None); c.part([(-20, 772), (140, 742), (300, 768), (430, 746), (560, 764), (560, 838, 1), (-20, 838, 1)], GR, None, inside=lambda k: [k.stroke([(x, 780+(x*7) % 50), (x+d, 768+(x*7) % 50)], 3, BL, a=1, b=.3) for x in range(6, 540, 26) for d in (-5, 0, 5)])
    im = c.image(2).convert("RGB"); tr, pi = K_("tree0"), K_("tree1")
    T(im, "원소", 540, 350, 470, PK, "B"); T(im, "마법사", 540, 760, 392, PK, "B")
    for k, (x, y, w, t) in enumerate(((70, 1470, 120, tr), (190, 1440, 96, pi), (900, 1440, 104, pi), (1010, 1480, 130, tr), (800, 1430, 84, tr))): put(im, t, x, y, w=w, foot=True)
    over_put(im, K_("slimebig"), 610, 1596, 770); h = Riso(130, 130, seed=1)
    for x, y, w in ((150, 1592, 1), (980, 1600, .9)): h = Riso(140, 130, seed=int(x)); h.part(poly((22, 60), (118, 60), (118, 122), (22, 122)), NO); h.part([(10, 64, 1), (70, 10, 1), (130, 64, 1)], PK); h.part(poly((58, 84), (80, 84), (80, 122), (58, 122)), PL); h.fill(poly((94, 74), (108, 74), (108, 90), (94, 90)), YE); put(im, h.image(2), x, y, w=130*w, foot=True)
    put(im, K_("hero"), 322, 1672, h=330, foot=True); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1080, 104), fill=NO); T(im, "제1호", 40, 54, 50, BL, "B", "lm"); T(im, "초록 숲에 나타난 것", 540, 54, 50, BL, "D"); T(im, "값: 용기", 1040, 54, 50, BL, "B", "rm"); d.rectangle((0, 100, 1080, 106), fill=PL); d.rectangle((0, 1674, 1080, 1682), fill=PL)
    d.rectangle((0, 1682, 720, 1912), fill=PK); T(im, "의뢰 받기", 360, 1796, 146, NO, "B"); d.rectangle((720, 1682, 1080, 1912), fill=YE); put(im, K_("eye"), 900, 1798, w=290); d.rectangle((716, 1682, 724, 1912), fill=PL); d.rectangle((0, 1912, 1080, 1920), fill=PL); d.rectangle((536, 1920, 544, 2160), fill=PL); d.rectangle((544, 1920, 1080, 2160), fill=q_(.32, 0, 0)); T(im, "장비", 268, 2040, 116, BL, "B"); T(im, "도감", 812, 2040, 116, BL, "B"); press(im).save(f"{S}/k_lobby.png")
def battle():
    c = Riso(540, 1080, seed=6); R = c.R; c.fill(poly((-9, -9), (549, -9), (549, 1089), (-9, 1089)), q_(0, 0, .52), wob=0)
    for k in range(24): x, y, r = R.random()*540, R.random()*1080, 50+R.random()*70; c.fill([(x+math.cos(a/9*6.283)*r*(.75+.5*R.random()), y+math.sin(a/9*6.283)*r*.62*(.75+.5*R.random())) for a in range(9)], (YE, q_(.2, 0, .8), YE)[k % 3])
    c.fill([(150, -30, 1), (240, -30, 1), (262, 150), (356, 330), (374, 520), (300, 700), (244, 880), (270, 1110, 1), (160, 1110, 1), (134, 890), (186, 700), (270, 520), (250, 350), (160, 180)], NO)
    for _ in range(70): x, y = R.random()*540, R.random()*1080; [c.stroke([(x+u*.4, y), (x+u*1.5, y-10-R.random()*6)], 3.4, GR, a=1, b=.3) for u in (-5, 0, 5)]
    for _ in range(26): bloom(c, R.random()*540, R.random()*1080, R.uniform(.7, 1.1), (PK, NO, OR)[_ % 3])
    im = c.image(2).convert("RGB"); H_, SL, EY, ST, T0, T1, RK = (K_(n) for n in ("hero", "slime", "eye", "stack", "tree0", "tree1", "rock"))
    pr = [(90, 520, T0, 190), (990, 610, T1, 210), (1010, 1400, T0, 210), (60, 1460, T1, 200), (150, 2010, T0, 220), (960, 2080, T1, 220), (740, 420, RK, 150), (330, 1960, RK, 140)]; PO = horde(46, 11, (540, 1050), 230, 126, (30, 400, 1050, 1980), [(x, y-70, 125) for x, y, _, _ in pr]+[(270, 1610, 200)]); it = [(y, s, x, w) for x, y, s, w in pr]+[(1100, H_, 540, 176), (1690, ST, 270, 290)]; BB = []
    for k, (x, y) in enumerate(PO): BB.append((x, y)) if k % 5 == 4 else it.append((y, SL, x, 122*(1+.12*((k*7) % 3-1))))
    def shd(x, y, w): L = Image.new("RGB", im.size); ImageDraw.Draw(L).ellipse((x-w*.44, y-w*.13, x+w*.52, y+w*.13), fill=q_(.55, 0, 0)); im.paste(ImageChops.lighter(im, L))
    for y, s, x, w in it: shd(x, y-6, w)
    for x, y in BB: shd(x, y+90, 100)
    for y, s, x, w in sorted(it, key=lambda q: q[0]): put(im, s, x, y, w=w, foot=True, flip=s is SL and x > 540)
    for x, y in BB: put(im, EY, x, y, w=160)
    g = Riso(60, 80); g.part([(30, 4, 1), (54, 40, 1), (30, 76, 1), (6, 40, 1)], GR, BL, (12, 0)); g = g.image(2)
    for x, y in ((640, 1230), (430, 1200), (700, 1080), (370, 1030), (460, 830), (630, 850), (560, 1280)): put(im, g, x, y, h=48)
    for (x, y), t in zip([min(PO, key=lambda q: math.hypot(q[0]-x, q[1]-y)) for x, y in ((250, 860), (860, 980), (700, 1400), (620, 640))], ("31", "24", "42", "18")):
        y -= 50; an = math.atan2(y-1000, x-540); f = Riso(300, 150, seed=5); f.part([(10, 75, 1), (80, 40, 1), (74, 56), (150, 24, 1), (146, 40), (230, 22), (286, 75), (230, 128), (146, 110), (150, 126, 1), (74, 94), (80, 110, 1)], PK, inside=lambda k: k.fill([(110, 75, 1), (180, 50), (236, 48), (268, 75), (236, 102), (180, 100)], OR)); put(im, f.image(2), x-math.cos(an)*96, y-math.sin(an)*96, w=196, rot=-math.degrees(an))
        b = Riso(220, 220, seed=int(x) % 9); b.part(star(110, 110, 104, 11, .66, x % 30), PK); b.part(star(110, 110, 72, 11, .7, x % 30), OR); b.fill(ell(110, 110, 40, n=100), YE); b.fill(ell(110, 110, 20, n=60), NO); put(im, b.image(2), x, y, w=176); T(im, t, x+58, y-88, 84, BL, "B", "mm", 8, NO)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 1080, 36), fill=NO); d.rectangle((0, 0, 640, 36), fill=BL); d.rectangle((0, 36, 1080, 42), fill=PL); h = Riso(60, 60); h.part([(30, 54, 1), (6, 26), (8, 10), (22, 6), (30, 16, 1), (38, 6), (52, 10), (54, 26)], PK); h1 = h.image(2); h = Riso(60, 60); h.part([(30, 54, 1), (6, 26), (8, 10), (22, 6), (30, 16, 1), (38, 6), (52, 10), (54, 26)], SKY); h0 = h.image(2)
    d.rectangle((0, 42, 372, 150), fill=NO); d.rectangle((372, 42, 378, 150), fill=PL); d.rectangle((0, 150, 378, 156), fill=PL); [put(im, h1 if k < 4 else h0, 48+k*68, 98, w=64) for k in range(5)]; d.rectangle((430, 42, 650, 150), fill=PL); T(im, "3:24", 540, 98, 88, YE, "B"); d.rectangle((760, 42, 1080, 150), fill=NO); d.rectangle((754, 42, 760, 150), fill=PL); d.rectangle((754, 150, 1080, 156), fill=PL); T(im, "132마리", 920, 98, 68, BL, "B")
    for k in range(4):
        x = 342+k*132; d.rectangle((x-58, 2000, x+58, 2116), fill=PL); d.rectangle((x-51, 2007, x+51, 2109), fill=(YE, SKY, q_(0, .3, 0), NO)[k]); q = Riso(80, 80)
        if k == 0: q.part([(40, 6, 1), (62, 36), (62, 60), (40, 74), (18, 60), (18, 36)], PK, inside=lambda z: z.fill([(40, 34, 1), (52, 54), (40, 68), (28, 54)], YE))
        if k == 1: q.part([(40, 6, 1), (64, 44), (56, 66), (40, 73), (24, 66), (16, 44)], BL, inside=lambda z: z.fill([(28, 42), (26, 56), (34, 62), (34, 50)], NO))
        if k == 2: q.part([(12, 70, 1), (14, 36), (36, 14), (70, 10, 1), (66, 40), (44, 62)], GR, BL, (10, 10), lambda z: z.stroke([(14, 68), (58, 22)], 4, NO, a=1, b=.6))
        k < 3 and put(im, q.image(2), x, 2058, w=84)
    press(im).save(f"{S}/k_battle.png")
if __name__ == "__main__":
    for n, f in (("hero", hero), ("slime", slime), ("slimebig", lambda: slime(True)), ("eye", eye), ("stack", stack), ("tree0", lambda: tree(0)), ("tree1", lambda: tree(1)), ("rock", rock)):
        if "art" in sys.argv or not os.path.exists(f"{S}/k_{n}.png"): f().save(f"{S}/k_{n}.png")
    main("k", lobby, battle)
