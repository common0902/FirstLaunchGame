"""샘플 10 「이상한 숲」 — 펜촉으로 여러 번 긁은 선, 빗금 그림자, 삐뚤어진 비율. 빛바랜 밝은 종이"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n_base import *
IK, PAP, RU, MO, TE, OC, BR, SK, CH = "#241d1c", "#efe3bd", "#c04a2f", "#8f9a52", "#5b8280", "#dba53c", "#967350", "#f4e8cf", "#4d4547"
def rs(p, closed=False, d=.45):
    q = np.r_[p, p[:1]] if closed else p; L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, L[-1], max(4, int(L[-1]/d))); return np.stack([np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])], 1)
class Pen(Canvas):
    def __init__(s, w, h, line=3, **k): super().__init__(w, h, line=line, wob=k.pop("wob", 1.8), ink=IK, **k)
    def scr(s, pts, w=None, n=2, j=1.6, col=None, closed=False, raw=False, op=1.0):    # 같은 선을 조금씩 어긋나게 여러 번 긁는다
        w = w or s.line; p = pts if isinstance(pts, np.ndarray) else curve(pts, closed, step=1.5); p = rs(p if raw else p+(s.ox, s.oy), closed); L = np.arange(len(p))*.45
        for i in range(n):
            e = s.R.random()*60; f = lambda k, o: noise(L/k+e+o, L*0+e*.7+o); q = p+np.stack([f(30, 0), f(30, 23)], 1)*j+np.stack([f(6, 5), f(6, 41)], 1)*j*.35; r = w*.5*(.6+.75*np.abs(f(24, 11)))
            if not closed: r = r*np.clip(np.minimum(L, L[-1]-L)/9, .2, 1)
            s.put(s.dots(q, r), col or s.ink, op)
    def hat(s, ang, gap, w=1.6, col=None, op=1.0):    # 지금 오려 둔 자리에 빗금
        ys, xs = np.where(s.clip[::6, ::6] > .5)
        if not len(ys): return
        k = 6/s.ss; x0, x1, y0, y1 = xs.min()*k, xs.max()*k, ys.min()*k, ys.max()*k; c = np.array([(x0+x1)/2, (y0+y1)/2]); R = math.hypot(x1-x0, y1-y0)/2+4; a = math.radians(ang); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); t = -R
        while t < R: b = (s.R.random()-.5)*.12; s.scr(np.stack([c+v*t-u*R, c+v*(t+R*b)+u*R]), w, 1, 1.4, col, raw=True, op=op); t += gap*(.65+.7*s.R.random())
    def part(s, sh, col, off=(14, 10), inside=None, w=None, n=2, hat=(62, 5.4, 1.5), cross=False, **_):
        p = s._wob(s._pos(sh)); old = s.clip; ful = np.zeros((s.h*s.ss, s.w*s.ss), np.float32); M = s.mask(p)
        if M is None: return
        s.put(s.mask(p+(-1.2, 1.0)), col); ful[M[1], M[2]] = M[0] if old is None else M[0]*old[M[1], M[2]]
        g = s._grain(); a = s.a[M[1], M[2]]; a[..., :3] = np.clip(a[..., :3]*(1+(g[M[1], M[2]]*M[0]*.08)[..., None]), 0, 1)
        if hat:
            z = ful.copy(); Q = s.mask(p-np.array(off))
            if Q: z[Q[1], Q[2]] *= 1-Q[0]
            s.clip = z; s.hat(*hat)
            if cross: s.hat(hat[0]+62, hat[1]*1.3, hat[2])
        s.clip = ful
        if inside: inside(s)
        s.clip = old; s.scr(p, w, n, 1.7, closed=True, raw=True)
    def limb(s, pts, w, col, stripe=0, taper=1.0):
        p = curve(pts, step=1.0)+(s.ox, s.oy); t = np.linspace(1, taper, len(p)); d = np.gradient(p, axis=0); m = np.stack([-d[:, 1], d[:, 0]], 1)/(np.hypot(*d.T)[:, None]+1e-6); a, b = p+m*(w/2*t)[:, None], p-m*(w/2*t)[:, None]; s.put(s.mask(np.r_[a, b[::-1]]), col)
        if stripe:
            for k in range(0, len(p)-stripe, stripe*2): s.put(s.mask(np.r_[a[k:k+stripe], b[k:k+stripe][::-1]]), IK)
        s.scr(a, None, 2, 1.0, raw=True); s.scr(b, None, 2, 1.0, raw=True)
    def scrib(s, x, y, r, n=3, w=None, col=None, k=.8):  # 뱅글뱅글 낙서
        t = np.linspace(0, n*6.283, 60*n); s.scr(np.stack([x+np.cos(t)*r*(1-t/t[-1]*k), y+np.sin(t)*r*(1-t/t[-1]*k)*.9], 1), w, 1, 1.6, col)
def burst(x, y, a, b, n, k, R): return [(x+math.cos(q/(2*n)*6.283)*a*(1 if q % 2 else k)*(.92+.16*R.random()), y+math.sin(q/(2*n)*6.283)*b*(1 if q % 2 else k)*(.92+.16*R.random()), 1) for q in range(2*n)]
def hero():
    c = Pen(380, 580, line=3.4, seed=5); R = c.R
    c.limb([(300, 566), (292, 420), (304, 300), (290, 170)], 11, BR, taper=.8); c.limb([(291, 178), (276, 140), (300, 118), (322, 138), (312, 158)], 9, BR, taper=.5)
    c.part([(302, 74, 1), (316, 104), (332, 116), (330, 142), (306, 154), (282, 142), (284, 114), (298, 106)], OC, (0, 0), lambda k: (k.fill([(306, 108, 1), (318, 130), (306, 144), (294, 130)], "#fbeeb8"),), hat=None, n=2)
    for x, d in ((152, -4), (206, 6)): c.limb([(x, 430), (x+d, 480), (x+d*.5, 532)], 15, SK, 8); c.part([(x-14, 524, 1), (x+14, 524, 1), (x+16, 546), (x+(34 if d > 0 else 16), 566, 1), (x-(16 if d > 0 else 36), 566, 1), (x-14, 548)], CH, (6, 5))
    c.part(burst(178, 236, 116, 104, 17, .80, R), "#3a3032", hat=None, inside=lambda k: [k.scr([(178+math.cos(a)*50, 236+math.sin(a)*46), (178+math.cos(a+.1)*110, 236+math.sin(a+.1)*98)], 2, 1, 2, "#7a6a64") for a in np.arange(0, 6.3, .17)])
    c.part([(124, 312, 1), (178, 296), (232, 312, 1), (262, 390), (282, 462, 1), (250, 448), (236, 470, 1), (206, 450), (180, 472, 1), (150, 452), (122, 470, 1), (112, 448), (78, 460, 1), (104, 390)], RU, (22, 8), lambda k: ([k.scr([(178, 330), (180, 390), (176, 460)], 2.4, 2)], [k.scr([(186, y), (194, y+4), (190, y+8)], 3, 1) for y in (346, 376, 406)], [k.scr(q, 1.8, 1) for q in ([(140, 330), (124, 390), (112, 440)], [(222, 340), (238, 400), (244, 450)])]))
    c.limb([(136, 326), (98, 372), (92, 420)], 19, RU); c.part(ell(92, 430, 11, 13), SK, (4, 4)); c.limb([(222, 326), (262, 372), (292, 356)], 19, RU); c.part(ell(297, 352, 13, 11), SK, (4, 4))
    c.part([(118, 304), (178, 292), (238, 304), (244, 326), (180, 338), (112, 326)], OC, (6, 8)); c.part([(130, 326, 1), (152, 330, 1), (146, 392, 1), (134, 382), (120, 392, 1)], OC, (6, 8))
    c.part([(104, 226), (112, 180), (178, 164), (246, 180), (254, 226), (232, 278), (180, 298), (126, 278)], SK, (12, 10), hat=(62, 6, 1.2))
    for x, r in ((148, 23), (212, 26)): c.part(ell(x, 232, r, r*1.2), "#1a1516", hat=None, n=3); c.fill(ell(x+6, 222, 5.5, 6.5), "#fffaf0"); [c.scr([(x-r-2+q*5, 232+r*1.2+6+q*1.5), (x+r-6-q*3, 232+r*1.2+7+q*3)], 1.4, 1) for q in range(2)]
    c.scr([(164, 280), (178, 276), (198, 282)], 3, 2); c.scr([(170, 274), (172, 286)], 1.8, 1); c.scr([(186, 274), (186, 287)], 1.8, 1)
    c.part([(112, 172, 1), (138, 120), (140, 76), (178, 38), (246, 30, 1), (262, 44), (224, 62), (220, 110), (246, 168, 1), (180, 182)], TE, (18, 4), lambda k: (k.part([(110, 150), (178, 162), (250, 146), (254, 170), (180, 184), (106, 176)], RU, (2, 6), n=1), k.part(poly((160, 88), (190, 84), (194, 112), (164, 116)), OC, (4, 4), n=1), [k.scr([(158+q*9, 82-q), (160+q*9, 92-q)], 1.6, 1) for q in range(4)]), cross=True)
    c.part([(52, 196, 1), (106, 164), (178, 170), (250, 158), (318, 172, 1), (256, 194), (180, 204), (104, 204)], TE, (0, 12)); return trim(c.image(2))
def slime():
    c = Pen(340, 290, line=3.6, seed=9); R = c.R
    c.part([(24, 244), (16, 184), (48, 132), (58, 88), (104, 58), (150, 66), (196, 44), (246, 72), (266, 118), (302, 160), (314, 226), (296, 256), (278, 240), (262, 276, 1), (244, 248), (206, 252), (190, 270, 1), (172, 250), (120, 254), (102, 284, 1), (84, 252), (52, 264)], MO, (30, 14), lambda k: ([k.fill(ell(*q), "#b7be72", .8) for q in ((80, 120, 20, 28, 24), (58, 178, 12, 18, 10))], [k.scrib(x, y, r, 1, 1.6, k=.2) for x, y, r in ((262, 170, 13), (240, 206, 8), (62, 224, 9), (276, 206, 6))]), cross=True)
    for q in ([(118, 58), (112, 34), (124, 16)], [(134, 60), (138, 40), (130, 24)], [(212, 48), (222, 26), (214, 10)], [(200, 48), (196, 30), (204, 18)]): c.scr(q, 2.6, 2)
    for x, y, r in ((116, 136, 35), (206, 128, 24)): c.part(ell(x, y, r, r*1.05), SK, (4, 5), hat=(40, 5, 1.1), n=3); c.scrib(x+5, y+4, r*.36, 3, 3); c.scrib(x+5, y+4, r*.26, 3, 3)
    c.part([(84, 194, 1), (150, 182), (236, 188, 1), (218, 222), (154, 230), (102, 218)], "#1e1616", hat=None, n=3, inside=lambda k: ([k.part([(x, 180, 1), (x+15, 180, 1), (x+8, 180+h, 1)], SK, hat=None, n=1) for x, h in ((96, 24), (122, 19), (150, 25), (178, 18), (204, 24))], [k.part([(x, 234, 1), (x+14, 234, 1), (x+7, 234-h, 1)], SK, hat=None, n=1) for x, h in ((112, 18), (140, 15), (168, 19), (192, 16))])); return trim(c.image(2))
def bat():
    c = Pen(420, 260, line=3.4, seed=14); R = c.R; X, Y = 210, 136
    for s in (-1, 1): c.part([(X+s*30, Y-20, 1), (X+s*80, Y-84), (X+s*110, Y-112, 1), (X+s*150, Y-84), (X+s*194, Y-30, 1), (X+s*176, Y-16), (X+s*184, Y+26, 1), (X+s*152, Y+2), (X+s*140, Y+48, 1), (X+s*112, Y+10), (X+s*88, Y+44, 1), (X+s*66, Y+10), (X+s*36, Y+26, 1)], RU, (8, 16), lambda k, s=s: ([k.scr([(X+s*110, Y-110), (X+s*(104+q*.42), Y-40), (X+s*q, Y+z)], 2.6, 2) for q, z in ((180, 20), (140, 40), (90, 34), (44, 16))], k.fill(ell(X+s*126, Y-22, 9, 11), "#e9d9ae"), k.scr(ell(X+s*126, Y-22, 9, 11), 1.6, 1, closed=True)))
    for s in (-1, 1): c.part([(X+s*12, Y-44, 1), (X+s*46, Y-96, 1), (X+s*52, Y-26, 1)], "#6b4d44", (5, 5))
    c.part(burst(X, Y, 68, 66, 19, .84, R), "#6b4d44", (12, 10), cross=True)
    for x, r in ((-25, 23), (23, 18)): c.part(ell(X+x, Y-10, r, r), "#f3d88a", hat=None, n=3); c.scrib(X+x+3, Y-8, r*.3, 3, 3)
    c.scr([(X-26, Y+26), (X, Y+32), (X+28, Y+24)], 3, 2); [c.part([(X+q, Y+28, 1), (X+q+9, Y+29, 1), (X+q+4, Y+46, 1)], SK, hat=None, n=1) for q in (-18, 9)]; return trim(c.image(2))
def stump():
    c = Pen(480, 480, line=4, seed=21); R = c.R
    for p in ([(140, 250), (76, 230), (46, 290), (60, 350)], [(340, 250), (404, 220), (436, 282), (420, 344)]): c.limb(p, 34, BR, taper=.45); x, y = p[-1]; [c.limb([(x, y-6), (x+d*.6, y+22), (x+d, y+48)], 10, BR, taper=.3) for d in (-26, -4, 20)]
    c.part([(118, 440, 1), (146, 400), (128, 300), (142, 200), (118, 118), (150, 92, 1), (172, 128), (206, 82, 1), (228, 126), (268, 78, 1), (292, 124), (330, 98, 1), (352, 130), (336, 210), (354, 310), (336, 400), (372, 442, 1), (312, 432), (282, 456, 1), (244, 434), (204, 458, 1), (172, 434)], BR, (34, 6), lambda k: [k.scr([(x+R.uniform(-5, 5), y), (x+R.uniform(-9, 9), y+34), (x+R.uniform(-6, 6), y+70)], 2, 1) for x in range(140, 350, 17) for y in range(120, 420, 84) if R.random() < .85], cross=True)
    for x, r in ((192, 31), (284, 25)): c.part(ell(x, 212, r, r*1.1), "#1e1616", hat=None, n=3); c.part(ell(x+2, 214, r*.45, r*.5), OC, hat=None, n=1)
    c.part([(176, 292, 1), (236, 276), (306, 288, 1), (296, 350), (240, 372), (188, 348)], "#1e1616", hat=None, n=3, inside=lambda k: ([k.part([(x, 270, 1), (x+20, 270, 1), (x+10, 280+h, 1)], SK, hat=None, n=1) for x, h in ((184, 34), (214, 24), (244, 34), (274, 26))], [k.part([(x, 376, 1), (x+18, 376, 1), (x+9, 366-h, 1)], SK, hat=None, n=1) for x, h in ((206, 26), (238, 18), (266, 28))]))
    for x, y, s in ((132, 116, 1.0), (346, 126, .8)): c.part(tf([(-20, 6, 1), (-14, -16), (0, -24), (16, -16), (22, 6, 1)], x, y-10, 0, s), RU, (5, 4)); c.part(tf(poly((-7, 6), (7, 6), (6, 24), (-6, 24)), x, y-10, 0, s), SK, (3, 2))
    for a in range(7): c.scr([(196+a*18, 96), (192+a*20, 70), (184+a*24, 46+(a % 3)*8)], 3, 2, col="#5d6a34" if a % 2 else IK)
    return trim(c.image(2))
def tree(sd=1, col=MO):
    c = Pen(360, 480, line=3.4, seed=sd); s = 1 if sd % 2 else -1; X = 180
    c.limb([(X, 468), (X-s*12, 380), (X+s*20, 300), (X-s*6, 210)], 40, BR, taper=.4); c.limb([(X+s*14, 320), (X+s*60, 280), (X+s*86, 236)], 16, BR, taper=.4); [c.scr([(X+q-s*4, 456), (X+q-s*8, 400), (X+q+s*12, 330)], 1.8, 1) for q in (-9, 0, 9)]
    for x, y, r in ((X-60, 190, 78), (X+70, 180, 74), (X+4, 108, 88)): c.part(burst(x, y, r, r*.86, 15, .86, c.R), col, (18, 16), lambda k, x=x, y=y, r=r: [k.scrib(x+a*r, y+b*r, r*.2, 2, 1.7) for a, b in ((-.4, -.3), (.3, -.35), (0, .2), (-.5, .3), (.5, .25))], cross=True)
    return trim(c.image(2))
def tuft(c, x, y, k=1.0, col=IK): [c.scr([(x+d*3*k, y), (x+d*5*k, y-9*k), (x+d*9*k, y-(20-abs(d)*4+c.R.random()*7)*k)], 1.9, 1, .8, col) for d in (-2, -1, 0, 1, 2)]
def rock(sd=1): c = Pen(200, 140, line=3.2, seed=sd); c.part([(14, 122, 1), (22, 72), (62, 34), (112, 22), (156, 48), (186, 94), (188, 124, 1)], "#b5a888", (26, 14), lambda k: (k.scr([(70, 60), (84, 80), (76, 98)], 2, 2), k.scr([(110, 40), (122, 58)], 1.8, 1)), cross=True); tuft(c, 40, 128, .9); tuft(c, 166, 130, .8); return trim(c.image(2))
def paper(im, k=.10):                                 # 종이 얼룩과 테두리 그을음
    a = np.asarray(im.convert("RGB"), np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; n = noise(xx/3, yy/3)*.012+noise(xx/90, yy/130)*.03+noise(xx/310+9, yy/240)*.04; e = np.clip(1-np.minimum.reduce([xx, yy, w-xx, h-yy])/210, 0, 1)**2*k*1.6; return Image.fromarray(np.clip(a*(1+n[..., None])*(1-e[..., None]*np.array([.7, 1.0, 1.35])), 0, 255).astype(np.uint8))
G10 = lambda n: Image.open(f"{S}/j_{n}.png")
def lobby():
    c = Pen(540, 1080, line=2.6, seed=3); R = c.R; c.fill(poly((-9, -9), (549, -9), (549, 1089), (-9, 1089)), PAP, wob=0)
    c.fill(ell(372, 432, 118), "#f6c25c", .85); c.scr(ell(372, 432, 118), 2, 3, 2.6, closed=True); [c.scr([(372+math.cos(a)*134, 420+math.sin(a)*134+12), (372+math.cos(a)*(150+R.random()*22), 420+math.sin(a)*(150+R.random()*22))], 2, 1) for a in np.arange(0, 6.28, .2) if math.sin(a) > -.72]
    for x, y in ((480, 484),): c.part([(x-56, y+4, 1), (x-50, y-12), (x-30, y-18), (x-14, y-30), (x+10, y-28), (x+22, y-14), (x+44, y-16), (x+60, y+4, 1)], "#f8efd2", (0, 7), w=2, hat=(4, 5, 1.2))
    c.part([(-20, 640), (70, 590), (170, 620), (290, 574), (420, 612), (560, 580), (560, 1100, 1), (-20, 1100, 1)], "#c9c47e", hat=None)
    for x in range(6, 540, 23): y = 604+12*math.sin(x/50); h = R.uniform(34, 62); c.scr([(x, y+10), (x+R.uniform(-4, 4), y-h)], 2.4, 2); [c.scr([(x, y-h*q), (x+s*(17-q*13), y-h*q+9)], 1.8, 1) for q in (.25, .45, .65, .85) for s in (-1, 1)]
    c.part([(-20, 742), (120, 700), (280, 726), (420, 694), (560, 716), (560, 1100, 1), (-20, 1100, 1)], "#a9aa5e", hat=None); c.part([(-20, 830), (150, 794), (330, 806), (560, 780), (560, 1100, 1), (-20, 1100, 1)], "#dccb8c", hat=None)
    # 언덕 뒤에서 엿보는 눈
    c.part([(-30, 872, 1), (6, 846), (10, 800), (70, 800), (76, 844), (104, 874, 1), (70, 866), (40, 882, 1), (16, 866)], BR, (10, 4)); c.limb([(38, 846), (22, 700), (54, 560), (34, 420), (70, 330)], 62, BR, taper=.5); [c.scr([(20+q, 836), (6+q, 700), (36+q, 570), (22+q, 440)], 2, 1) for q in (0, 12, 26, 38)]; c.limb([(56, 392), (120, 356), (196, 366), (232, 344)], 20, BR, taper=.35); c.limb([(40, 470), (4, 430), (-20, 420)], 20, BR, taper=.5); c.scr([(206, 364), (208, 404)], 2, 2)
    c.part([(192, 404, 1), (224, 404, 1), (230, 446), (208, 458), (186, 446)], OC, hat=None, inside=lambda k: k.fill([(208, 414, 1), (218, 434), (208, 446), (198, 434)], "#fdf2c0")); c.scr(ell(208, 432, 46, 44), 1.4, 2, 3, closed=True)
    c.part([(112, 352), (110, 326), (126, 306), (142, 304), (160, 312, 1), (144, 318), (146, 340), (138, 356)], "#2c2526", hat=None); c.fill(ell(140, 312, 3, 3), "#fffaf0"); [c.scr([(x, 354), (x, 366)], 2, 1) for x in (122, 132)]
    # 이정표
    c.limb([(418, 872), (410, 740), (420, 600), (412, 486)], 22, BR, taper=.8); [c.scr([(414+q, 860), (408+q, 740), (416+q, 520)], 1.6, 1) for q in (-4, 3)]
    c.part([(318, 524, 1), (486, 508, 1), (516, 540, 1), (490, 576, 1), (322, 584, 1), (330, 556)], RU, (4, 12), n=3); c.part([(500, 612, 1), (344, 620, 1), (316, 650, 1), (346, 678, 1), (502, 672, 1), (494, 640)], BR, (4, 12), n=3); c.part([(330, 712, 1), (480, 700, 1), (506, 730, 1), (482, 762, 1), (332, 766, 1), (340, 738)], BR, (4, 12), n=3)
    for _ in range(46): x, y = R.random()*540, R.uniform(850, 1070); y = y if y < 940 or y > 1022 else y+70; tuft(c, x, y, R.uniform(.9, 1.7), IK if _ % 3 else "#6d7436")
    letters("원소", 52, 52, 118, lambda p: c.scr(p, 9, 4, 3.4), 1.08, (-4, 3)); letters("마법사", 160, 180, 118, lambda p: c.scr(p, 9, 4, 3.4), 1.05, (3, -3, 4))
    im = c.image(2).convert("RGB"); put(im, G10("slime"), 880, 1716, w=200, foot=True); put(im, G10("hero"), 380, 1770, h=690, foot=True); put(im, G10("rock"), 960, 1790, w=230, foot=True)
    RT(im, "의뢰", 822, 1090, 104, SK, "B", 3, seed=1); RT(im, "장비", 826, 1292, 84, IK, "B", 1, seed=2); RT(im, "도감", 822, 1468, 84, IK, "B", 2, seed=3); RT(im, "숲에서 자꾸 이상한 것들이 나온다", 540, 1950, 58, IK, "D", -1, .5); im = paper(im); im.save(f"{S}/j_lobby.png")
def battle():
    c = Pen(540, 1080, line=2.2, seed=8); R = c.R; c.fill(poly((-9, -9), (549, -9), (549, 1089), (-9, 1089)), "#e2d198", wob=0)
    for k in range(26): x, y, r = R.random()*540, R.random()*1080, 46+R.random()*70; q = [(x+math.cos(a/9*6.283)*r*(.7+.6*R.random()), y+math.sin(a/9*6.283)*r*.62*(.7+.6*R.random())) for a in range(9)]; c.fill(q, ("#d6c584", "#ecdfae", "#d2bf80")[k % 3], .8)
    c.fill([(150, -30, 1), (232, -30, 1), (250, 150), (330, 330), (360, 520), (300, 700), (236, 880), (270, 1110, 1), (160, 1110, 1), (134, 890), (190, 700), (262, 520), (240, 350), (160, 180)], "#f3e9c6", 1)
    for s in ([(150, -10), (160, 180), (240, 350), (262, 520), (190, 700), (134, 890), (160, 1090)], [(232, -10), (250, 150), (330, 330), (360, 520), (300, 700), (236, 880), (270, 1090)]): c.scr(s, 1.8, 2, 4)
    for _ in range(64): x, y = R.random()*540, R.random()*1080; tuft(c, x, y, R.uniform(.55, 1.1), IK if _ % 3 else "#8c7a3e")
    for _ in range(40): x, y = R.random()*540, R.random()*1080; [c.scr([(x+q*5, y), (x+q*5-7, y+13)], 1.3, 1, .8) for q in range(R.randrange(3, 7))]
    for _ in range(16): x, y = R.random()*540, R.uniform(100, 1060); c.scr([(x, y), (x+1, y-12)], 2, 1); c.part(ell(x+1, y-15, 5.5, 5), (RU, "#f4e8cf", OC)[_ % 3], hat=None, n=1)
    im = c.image(2).convert("RGB"); H_, SL, BA, ST = (G10(n) for n in ("hero", "slime", "bat", "stump")); pr = [(100, 520, G10("tree1"), 270), (985, 640, G10("tree2"), 250), (1010, 1400, G10("tree1"), 290), (70, 1500, G10("tree2"), 260), (170, 2010, G10("tree1"), 320), (960, 2060, G10("rock"), 230), (730, 420, G10("rock"), 160), (330, 1960, G10("rock"), 150)]
    PO = horde(44, 5, (540, 1050), 230, 128, (30, 380, 1050, 1980), [(x, y-70, 130) for x, y, _, _ in pr]+[(800, 1620, 220)]); it = [(y, s, x, w) for x, y, s, w in pr]+[(1090, H_, 540, 168), (1690, ST, 800, 330)]; BB = []
    for k, (x, y) in enumerate(PO): (BB.append((x, y)) if k % 5 == 4 else it.append((y, SL, x, 122*(1+.14*((k*7) % 3-1)))))
    def shd(x, y, w):
        z = Pen(120, 40, line=2, seed=int(x) % 97); z.clip = np.zeros((120, 360), np.float32); M = z.mask(ell(60, 20, 54, 15)); z.clip[M[1], M[2]] = M[0]; z.hat(-18, 4.2, 1.9); put(im, z.image(2), x+8, y, w=w*1.05)
    for y, s, x, w in it: shd(x, y-4, w)
    for x, y in BB: shd(x, y+86, 90)
    for y, s, x, w in sorted(it, key=lambda q: q[0]): put(im, s, x, y, w=w, foot=True, flip=s is SL and x > 540)
    for x, y in BB: put(im, BA, x, y, w=168, flip=x > 540)
    fx = Pen(240, 240, line=3.4, seed=4); fx.part(burst(120, 120, 108, 108, 12, .56, fx.R), RU, hat=None, n=3, inside=lambda k: (k.fill(burst(120, 120, 74, 74, 11, .62, k.R), OC), k.fill(ell(120, 120, 28), "#fdf2c4"))); [fx.scr([(120+math.cos(a)*84, 120+math.sin(a)*84), (120+math.cos(a)*116, 120+math.sin(a)*116)], 3, 1) for a in np.arange(.2, 6.4, .52)]; fx = fx.image(1)
    fb = Pen(300, 130, line=3.2, seed=6); fb.part([(8, 60, 1), (70, 44), (50, 24, 1), (120, 34), (140, 10, 1), (200, 22), (262, 34), (288, 66), (262, 100), (190, 110), (130, 122, 1), (120, 96), (50, 106, 1), (66, 80)], RU, hat=None, n=3, inside=lambda k: (k.fill([(90, 66, 1), (160, 46), (240, 44), (272, 68), (240, 92), (160, 88)], OC), k.fill(ell(236, 68, 22, 18), "#fdf2c4"))); fb = fb.image(1)
    for (x, y), t in zip([min(PO, key=lambda q: math.hypot(q[0]-x, q[1]-y)) for x, y in ((250, 860), (850, 960), (330, 1400), (610, 640))], ("31", "24", "42", "18")): y -= 50; an = math.atan2(y-1000, x-540); put(im, fb, x-math.cos(an)*96, y-math.sin(an)*96, w=200, rot=-math.degrees(an)); put(im, fx, x, y, w=176); [RT(im, t, x+56+a, y-88+b, 76, SK, "B", 5, .4) for a in (-5, 0, 5) for b in (-5, 0, 5)]; RT(im, t, x+56, y-88, 76, IK, "B", 5, .4)
    g = Pen(60, 80, line=3); g.part([(30, 6, 1), (52, 34, 1), (32, 74, 1), (8, 38, 1)], TE, (8, 6), lambda k: k.fill([(28, 12, 1), (30, 40, 1), (12, 38, 1)], "#b9d6cc")); g = g.image(2)
    for x, y in ((640, 1230), (430, 1190), (690, 1080), (380, 1030), (470, 830), (620, 860), (560, 1270)): put(im, g, x, y, h=50, rot=(x % 40)-20)
    im = paper(im, .08); c = Pen(540, 1080, line=2.6, seed=31); c.part(poly((10, 8), (530, 8), (530, 22), (10, 22)), SK, hat=None, inside=lambda k: (k.fill(poly((0, 0), (318, 0), (318, 30), (0, 30)), TE), setattr(k, "clip", k.clip) or None)); 
    for k in range(5):
        x, y = 34+k*36, 62; c.part([(x, y+17, 1), (x-15, y+1), (x-13, y-12), (x-4, y-13), (x, y-6, 1), (x+5, y-13), (x+14, y-11), (x+15, y+1)], RU if k < 4 else "#d9cda0", (5, 4), hat=(60, 4, 1.2))
    for k in range(4): x = 171+k*66; c.part([(x-27, 1003, 1), (x+27, 1001, 1), (x+28, 1056, 1), (x-28, 1057, 1)], SK, (4, 5), n=3)
    c.part([(171, 1010, 1), (181, 1026), (184, 1040), (171, 1050), (158, 1040), (161, 1026)], RU, hat=None, inside=lambda k: k.fill([(171, 1026, 1), (177, 1040), (171, 1047), (165, 1040)], OC)); c.part([(237, 1009, 1), (249, 1030), (246, 1046), (237, 1050), (228, 1046), (225, 1030)], TE, (5, 4), hat=(60, 4, 1.2)); c.part([(288, 1048, 1), (290, 1024), (306, 1012), (320, 1010, 1), (316, 1030), (302, 1044)], MO, (4, 4), lambda k: k.scr([(288, 1048), (312, 1018)], 1.8, 1), hat=(60, 4, 1.2))
    q = c.image(2); im.paste(q, (0, 0), q); RT(im, "3:24", 560, 124, 104, IK, "B", -2, .5); RT(im, "132 마리", 930, 122, 58, IK, "D", 2, .4); im.save(f"{S}/j_battle.png")
if __name__ == "__main__":
    for n, f in (("hero", hero), ("slime", slime), ("bat", bat), ("stump", stump), ("tree1", lambda: tree(1)), ("tree2", lambda: tree(2, "#a8a24e")), ("rock", rock)):
        if "art" in sys.argv or n in sys.argv or not os.path.exists(f"{S}/j_{n}.png"): f().save(f"{S}/j_{n}.png")
    main("j", lobby, battle)
