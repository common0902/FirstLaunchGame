"""샘플 12 「안개 숲」 — 밝은 안개와 통째로 어두운 생물. 색은 마법의 불빛에만 쓴다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n_base import *
DK, DK2, EYE, FI, FI2, FI3 = "#243036", "#3b4c50", "#fffbe8", "#ee7a34", "#ffbf55", "#fff3c8"
class Fog(Canvas):
    def __init__(s, w, h, **k): super().__init__(w, h, line=3, wob=k.pop("wob", .9), ink=DK, **k)
    def _edge(s, *a, **k): pass
    def part(s, sh, col, shade=None, off=(10, 8), inside=None, **k): super().part(sh, col, shade, off, inside, 0, None, .10)
    def br(s, pts, w0, w1, col=None):                  # 뿌리 쪽이 굵고 끝이 가는 가지
        p = s._wob(curve(pts, step=1.0)+(s.ox, s.oy)); s.put(s.dots(p, np.linspace(w0, w1, len(p))/2), col or s.ink)
def fade(im, y0, col, k=.55):                          # 발치가 안개에 잠긴다
    a = np.asarray(im, np.float32).copy(); h = a.shape[0]; t = np.clip((np.arange(h)/h-y0)/(1-y0), 0, 1)[:, None, None]*k; a[..., :3] = a[..., :3]*(1-t)+np.array(rgb(col))*t; return Image.fromarray(a.astype(np.uint8))
def leaf(c, x, y, l, w, rot, col): c.fill(tf([(0, 0, 1), (l*.35, -w), (l, 0, 1), (l*.35, w)], x, y, rot), col)
def flame(c, x, y, k=1.0):
    P = lambda q: [(x+a*k, y+b*k)+tuple(e) for a, b, *e in q]
    c.part(P([(4, -118, 1), (16, -80), (46, -52), (62, -10), (46, 34), (0, 50), (-46, 36), (-62, -4), (-50, -44), (-34, -58, 1), (-22, -44), (-10, -78)]), FI); c.fill(P([(4, -78, 1), (14, -50), (38, -26), (46, 4), (32, 32), (0, 42), (-34, 32), (-46, 6), (-34, -24), (-20, -34)]), FI2); c.fill(P([(2, -34, 1), (22, -10), (28, 12), (16, 30), (0, 35), (-18, 30), (-28, 12), (-18, -10)]), FI3)
def hero():
    c = Fog(300, 440, seed=4); c.br([(238, 424), (232, 300), (242, 190), (226, 140)], 8, 6); c.br([(228, 150), (240, 122), (264, 128), (258, 150)], 6, 3); [leaf(c, 258, 148, 26, 7, r, "#7da35c") for r in (60, 100)]
    for x in (118, 156): c.br([(x, 370), (x+2, 420)], 11, 9); c.fill([(x-7, 412, 1), (x+8, 412, 1), (x+20, 428, 1), (x-8, 428, 1)], DK)
    c.part([(104, 206), (138, 194), (174, 206), (196, 270), (216, 342), (232, 392, 1), (206, 378), (186, 396, 1), (160, 380), (134, 398, 1), (110, 380), (82, 396, 1), (72, 380), (46, 390, 1), (66, 340), (84, 262)], DK, None, inside=lambda k: ([k.stroke(p, 5, DK2, a=.2, b=.3) for p in ([(118, 226), (104, 300), (86, 378)], [(140, 230), (138, 310), (134, 384)], [(162, 226), (178, 300), (196, 378)])], k.glow(140, 170, 90, "#a8542a", 1.0)))
    c.br([(176, 232), (206, 268), (236, 262)], 17, 11); c.fill(ell(236, 262, 8), DK2); c.br([(104, 232), (78, 276), (82, 312)], 16, 10); c.part([(92, 206), (138, 220), (184, 206), (192, 222), (140, 240), (86, 222)], "#a83f33", "#7c2f30", (0, 8)); c.part([(100, 228, 1), (120, 232, 1), (112, 290, 1), (100, 280), (88, 288, 1)], "#a83f33", "#7c2f30", (5, 4))
    flame(c, 140, 154, 1.12); [c.fill(ell(x, 160, 7, 12), DK) for x in (118, 158)]; return trim(c.image(2))
def slime(v=0):
    c = Fog(320, 280, seed=6+v); R = c.R
    if v == 0: c.part([(18, 262, 1), (26, 200), (58, 142), (104, 116), (140, 82), (160, 50, 1), (182, 84), (214, 116), (264, 146), (292, 204), (302, 262, 1), (262, 252), (226, 264, 1), (190, 252), (150, 266, 1), (106, 252), (62, 264, 1)], DK); B = [(76, 134, -34), (104, 114, -20), (218, 116, 22), (252, 138, 34)]; E = ((118, 186, 14), (196, 184, 17))
    else: c.part([(14, 262, 1), (22, 214), (60, 172), (120, 152), (190, 148), (256, 168), (298, 212), (308, 262, 1), (250, 252), (200, 264, 1), (150, 252), (96, 266, 1), (52, 252)], DK); B = [(70, 164, -30), (108, 152, -14), (150, 148, 0), (206, 148, 14), (246, 162, 28)]; E = ((104, 208, 13), (164, 204, 16), (222, 210, 12))
    for x, y, r in B:
        for d in (-26, 0, 24): c.br([(x, y+6), (x+math.sin(math.radians(r+d))*22, y-math.cos(math.radians(r+d))*(24+R.random()*14))], 5, 1.5, "#6c8f52" if d else "#4e7350")
    m = lambda x, y, k: (c.br([(x, y), (x+2, y-26*k)], 7*k, 6*k, "#dfe6cf"), c.part(tf([(-19, 4, 1), (-12, -14), (0, -20), (13, -13), (20, 4, 1)], x+2, y-26*k, 0, k), "#c9604a", None))
    m(230, 124, 1.0) if v == 0 else (m(128, 154, 1.1), m(178, 150, .8))
    for x, y, r in E: c.fill(ell(x, y, r, r*1.12, n=80), EYE); c.fill(ell(x+3, y+3, r*.34, r*.5, n=30), DK)
    return fade(trim(c.image(2)), .55, "#6f8a86", .5)
def moth():
    c = Fog(420, 260, seed=8); X, Y = 210, 128
    for s in (-1, 1): c.part([(X+s*14, Y-20, 1), (X+s*70, Y-88), (X+s*150, Y-112), (X+s*196, Y-86, 1), (X+s*188, Y-30), (X+s*150, Y+4), (X+s*132, Y+14, 1), (X+s*140, Y+60), (X+s*110, Y+96, 1), (X+s*64, Y+70), (X+s*20, Y+26, 1)], DK, None, inside=lambda k, s=s: (k.fill(ell(X+s*132, Y-58, 25, 22), "#6f8f8a"), k.fill(ell(X+s*132, Y-58, 14, 12), DK), k.fill(ell(X+s*136, Y-62, 5, 5), EYE), k.fill(ell(X+s*96, Y+46, 13, 15), "#6f8f8a"), [k.stroke([(X+s*30, Y-14), (X+s*(80+q*18), Y-50+q*26)], 3, DK2, a=1, b=.2) for q in range(4)])); c.br([(X+s*8, Y-50), (X+s*26, Y-84), (X+s*52, Y-96)], 4, 2); [c.br([(X+s*(18+q*9), Y-72-q*7), (X+s*(14+q*10), Y-90-q*6)], 2.4, 1) for q in range(4)]
    c.part(ell(X, Y+14, 25, 62), DK, None, inside=lambda k: [k.stroke([(X-24, y), (X, y+7), (X+24, y)], 4, DK2, a=.6, b=.4) for y in (40+Y-20, 56+Y-20, 72+Y-20)]); c.part(ell(X, Y-34, 28, 25), DK); [c.fill(ell(X+d, Y-34, 9, 10), EYE) for d in (-12, 12)]; return trim(c.image(2))
def antlers(c, X, Y, s, k, col):
    b = lambda p, a, z: c.br([(X+s*x*k, Y+y*k) for x, y in p], a*k, z*k, col); b([(26, 0), (60, -50), (120, -80), (170, -130), (176, -200)], 20, 5); b([(74, -58), (76, -110), (50, -160)], 13, 3); b([(124, -84), (150, -84), (206, -70), (232, -96)], 12, 3); b([(150, -108), (136, -150), (146, -190)], 11, 3); b([(172, -150), (204, -168), (214, -204)], 9, 3); b([(66, -130), (88, -156)], 6, 2)
def beast():
    c = Fog(560, 640, seed=12); X = 280; [antlers(c, X, 214, s, .92, DK) for s in (-1, 1)]
    for x, r in ((92, 0), (140, 0), (420, 0), (468, 0)): c.br([(x, 470), (x-4, 560), (x, 630)], 44, 26)
    c.part([(50, 540), (52, 420), (100, 310), (180, 256), (280, 240), (380, 256), (460, 310), (508, 420), (510, 540), (440, 580), (280, 592), (120, 580)], DK, None, inside=lambda k: [k.stroke([(x, y), (x+4, y+22)], 4, DK2, a=.4, b=.2) for x in range(80, 490, 27) for y in range(330, 560, 42) if (x*y) % 5 < 3])
    for x in range(78, 490, 17):
        y = 254+((x-280)/232)**2*120+R_(x); [c.br([(x, y+14), (x+d, y-18-R_(x+d)*2)], 6, 1.6, ("#4e7350", "#6c8f52", "#86a860")[(x//17+d) % 3]) for d in (-9, 0, 9)] if abs(x-280) > 70 else None
    c.part([(204, 226), (222, 190), (280, 178), (338, 190), (356, 226), (342, 300), (316, 366), (280, 384), (244, 366), (218, 300)], "#1b2429", None); [c.part([(X+s*62, 212, 1), (X+s*112, 186), (X+s*140, 206, 1), (X+s*100, 238), (X+s*62, 240, 1)], "#1b2429") for s in (-1, 1)]
    for s in (-1, 1): c.fill(ell(X+s*36, 268, 17, 20, n=90), EYE); c.fill(ell(X+s*36+3, 272, 6, 9, n=40), DK)
    c.br([(384, 262), (392, 232)], 9, 8, "#dfe6cf"); c.part(tf([(-26, 5, 1), (-16, -18), (0, -26), (17, -17), (27, 5, 1)], 392, 232), "#c9604a"); return fade(trim(c.image(2)), .55, "#6f8a86", .55)
R_ = lambda x: (math.sin(x*12.9)*43758.5) % 1*6
def bigtree(c, x, w, col, R, top=-20, base=1090, n=4):
    c.fill([(x-w*.5, base, 1), (x-w*.34, base*.7), (x-w*.26, base*.35), (x-w*.3, top, 1), (x+w*.3, top, 1), (x+w*.24, base*.35), (x+w*.36, base*.7), (x+w*.6, base, 1)], col)
    for k in range(n): s = 1 if k % 2 else -1; y = R.uniform(120, 560); L = R.uniform(1.6, 3.2)*w+30; c.br([(x, y+20), (x+s*L*.4, y-10), (x+s*L*.75, y-14), (x+s*L, y-46)], w*.26+2, 1.6, col); c.br([(x+s*L*.5, y-10), (x+s*L*.62, y-44)], w*.12+1.4, 1.2, col)
def glow(im, x, y, r, col, k):                        # 빛 번짐
    x0, y0, x1, y1 = max(0, int(x-r)), max(0, int(y-r)), min(im.width, int(x+r)), min(im.height, int(y+r)); a = np.asarray(im.crop((x0, y0, x1, y1)), np.float32); yy, xx = np.mgrid[y0:y1, x0:x1]; g = (np.clip(1-np.hypot(xx-x, yy-y)/r, 0, 1)**2*k)[..., None]; im.paste(Image.fromarray(np.clip(a*(1-g)+np.array(rgb(col))*g, 0, 255).astype(np.uint8)), (x0, y0))
def mist(im, y0, y1, col, k, seed=0):                  # 가로로 흐르는 안개 띠
    a = np.asarray(im, np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; t = np.clip(1-np.abs((yy-(y0+y1)/2)/((y1-y0)/2)), 0, 1); t = t*t*(3-2*t)*np.clip(.72+noise(xx/260+seed, yy/80)*.5, 0, 1)*k; return Image.fromarray((a*(1-t[..., None])+np.array(rgb(col))*t[..., None]).astype(np.uint8))
L_ = lambda n: Image.open(f"{S}/l_{n}.png")
def lobby():
    yy, xx = np.mgrid[0:2160, 0:1080]; t = yy/2160; A, B, C_ = (np.array(rgb(q)) for q in ("#bcd6cf", "#f7f3dc", "#a5c2b7")); g = np.where(t[..., None] < .5, A+(B-A)*np.clip(t*2, 0, 1)[..., None], B+(C_-B)*np.clip(t*2-1, 0, 1)[..., None]); im = Image.fromarray(g.astype(np.uint8)); glow(im, 540, 820, 760, "#fffbe6", .95); R = random.Random(4)
    def layer(col, xs, w, blur, my, mk, n=4):
        nonlocal im; c = Fog(540, 1080, seed=int(w), ss=2); [bigtree(c, x+R.uniform(-8, 8), w*R.uniform(.8, 1.25), col, R, n=n) for x in xs]; q = c.image(2); m = q.getchannel("A"); im.paste(Image.new("RGB", im.size, rgb(col)), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)) if blur else m); im = mist(im, my-620, my+620, "#eef2df", mk, w)
    layer("#cddcd0", range(10, 540, 42), 12, 3, 1300, .7); layer("#aac5bb", (20, 96, 168, 380, 452, 520), 19, 2, 1360, .75)
    b = L_("beast"); a = np.asarray(b, np.float32).copy(); k = .46; e = a[..., :3].min(-1, keepdims=True) > 205; a[..., :3] = np.where(e, a[..., :3], a[..., :3]*(1-k)+np.array(rgb("#bfd6cb"))*k); put(im, Image.fromarray(a.astype(np.uint8)), 556, 1800, w=960, foot=True); im = mist(im, 1340, 2100, "#eef2df", .92, 5)
    for x, y in ((494, 1060), (620, 1060)): glow(im, x, y, 80, "#fffbe6", .35)
    layer("#5d7f79", (52, 498), 34, 0, 1640, .6, 0)
    c = Fog(540, 1080, seed=9); [bigtree(c, x, w, DK, R, n=0) for x, w in ((-6, 92), (552, 84))]; [c.br(p, a, 1.6) for p, a in (([(10, 300), (60, 268), (120, 262), (172, 226)], 22), ([(96, 264), (128, 284), (150, 282)], 8), ([(70, 266), (92, 236), (96, 212)], 8), ([(530, 392), (480, 366), (430, 368), (392, 344)], 20), ([(470, 367), (448, 338), (446, 318)], 8), ([(440, 367), (416, 388)], 7), ([(8, 560), (44, 536), (74, 540)], 16), ([(534, 640), (500, 612), (474, 612)], 14))]
    G0 = [(-20, 858), (70, 842), (160, 866), (270, 880), (370, 866), (470, 838), (560, 850), (560, 1100, 1), (-20, 1100, 1)]; c.fill(G0, DK); top = curve(G0[:7], step=2)
    for _ in range(190): x, y = top[R.randrange(len(top))]; h = R.uniform(10, 34); c.br([(x, y+6), (x+R.uniform(-4, 4), y-h*.6), (x+R.uniform(-13, 13), y-h)], 4, 1, DK)
    for x, y, k in ((116, 846, 1.2), (138, 852, .8), (424, 846, 1.0)): c.br([(x, y+8), (x+2, y-30*k)], 7*k, 6*k, "#dfe6cf"); c.part(tf([(-19, 4, 1), (-12, -14), (0, -20), (13, -13), (20, 4, 1)], x+2, y-30*k, 0, k), "#c9604a")
    letters("원소마법사", 58, 74, 74, lambda p: c.scr_(p) if 0 else c.stroke(p, 9.5, DK, a=.62, b=.42, peak=.3), 1.17, (-2, 2, -1, 2, -2)); q = c.image(2); im.paste(q, (0, 0), q)
    glow(im, 540, 1500, 330, "#ffc46a", .72); put(im, L_("hero"), 540, 1766, h=420, foot=True); [glow(im, x, y, r*5, "#ffd98a", .9) or ImageDraw.Draw(im).ellipse((x-r, y-r, x+r, y+r), fill=rgb("#fff6d0")) for x, y, r in ((250, 1330, 5), (330, 1480, 4), (790, 1380, 5), (860, 1520, 4), (700, 1250, 3), (190, 1580, 4), (420, 1290, 3))]
    s = L_("slime0"); put(im, s, 880, 1730, w=130, foot=True); T(im, "떠난다", 540, 1920, 92, "#ffe3a6", "D"); d = ImageDraw.Draw(im); d.line((420, 1986, 660, 1986), fill=rgb(FI), width=5); T(im, "장비", 214, 1926, 58, "#8fb0a8", "D"); T(im, "도감", 866, 1926, 58, "#8fb0a8", "D"); im.save(f"{S}/l_lobby.png")
def battle():
    c = Fog(540, 1080, seed=15); R = c.R; c.fill(poly((-9, -9), (549, -9), (549, 1089), (-9, 1089)), "#bcd2bd", wob=0)
    for k in range(34): x, y, r = R.random()*540, R.random()*1080, 44+R.random()*80; c.fill([(x+math.cos(a/9*6.283)*r*(.75+.5*R.random()), y+math.sin(a/9*6.283)*r*.6*(.75+.5*R.random())) for a in range(9)], ("#cadcc6", "#aec8b2", "#d6e3cc")[k % 3], .7)
    g0 = c.image(2).filter(ImageFilter.GaussianBlur(7)); c = Fog(540, 1080, seed=16)
    c.fill([(158, -30, 1), (232, -30, 1), (262, 150), (356, 330), (374, 520), (300, 700), (244, 880), (264, 1110, 1), (170, 1110, 1), (140, 890), (196, 700), (276, 520), (256, 350), (166, 180)], "#e6ead3", .8)
    for _ in range(120): x, y = R.random()*540, R.random()*1080; [c.br([(x+u*.4, y), (x+u*1.7, y-11-R.random()*9)], 3, .8, ("#7ea08c", "#94b39a", "#5f8577")[_ % 3]) for u in (-6, -2, 2, 6)]
    for _ in range(40): x, y = R.random()*540, R.random()*1080; [c.fill(ell(x+math.cos(q*1.257)*4, y+math.sin(q*1.257)*3.4, 2.9), "#fbfaf0", wob=0) for q in range(5)]; c.fill(ell(x, y, 2.1), "#e8b04a", wob=0)
    im = g0.convert("RGB"); q = c.image(2); im.paste(q, (0, 0), q); glow(im, 540, 1010, 520, "#fff0c0", .85); H_, S0, S1, MO_, BE = (L_(n) for n in ("hero", "slime0", "slime1", "moth", "beast"))
    PO = horde(50, 17, (540, 1050), 235, 122, (30, 340, 1050, 1980), [(800, 1560, 230)]); it = [(1100, H_, 540, 150), (1690, BE, 800, 350)]; BB = []
    for k, (x, y) in enumerate(PO): BB.append((x, y)) if (k*11) % 23 < 5 and math.hypot(x-540, y-960) > 330 else it.append((y, S1 if k % 3 == 1 else S0, x, 118*(1+.14*((k*7) % 3-1))))
    def shd(x, y, w, op=.4): L = Image.new("RGBA", (int(w*1.3), int(w*.5)), rgb("#4c6a66")+(0,)); m = Image.new("L", L.size); ImageDraw.Draw(m).ellipse((w*.12, w*.1, w*1.18, w*.4), fill=int(255*op)); L.putalpha(m.filter(ImageFilter.GaussianBlur(w*.05))); im.paste(L, (int(x-L.width/2), int(y-L.height/2)), L)
    for y, s, x, w in it: shd(x, y-4, w)
    for x, y in BB: shd(x, y+92, 100, .28)
    for y, s, x, w in sorted(it, key=lambda q: q[0]): s is H_ and glow(im, 540, 960, 170, "#ffb95a", .75); put(im, s, x, y, w=w, foot=True, flip=s in (S0, S1) and x > 540)
    for x, y in BB: put(im, MO_, x, y, w=156, rot=(x % 24)-12)
    for x, y in ((640, 1230), (430, 1200), (700, 1080), (370, 1030), (460, 830), (640, 850), (570, 1290)): glow(im, x, y, 44, "#7fe0d0", .75); d = ImageDraw.Draw(im); d.polygon([(x, y-19), (x+12, y), (x, y+19), (x-12, y)], fill=rgb("#2fa79b")); d.polygon([(x, y-19), (x, y+19), (x-12, y)], fill=rgb("#d5fff2"))
    fb = Fog(320, 140, seed=3); fb.part([(6, 70, 1), (90, 48), (70, 30, 1), (150, 34), (230, 26), (300, 70), (230, 114), (150, 106), (100, 112, 1), (110, 92)], FI, inside=lambda k: (k.fill([(120, 70, 1), (190, 48), (246, 46), (284, 70), (246, 94), (190, 92)], FI2), k.fill(ell(248, 70, 24, 18), FI3))); fb = fb.image(2)
    for (x, y), t in zip([min(PO, key=lambda q: math.hypot(q[0]-x, q[1]-y)) for x, y in ((250, 860), (860, 980), (330, 1400), (620, 640))], ("31", "24", "42", "18")):
        y -= 46; an = math.atan2(y-1000, x-540); glow(im, x, y, 210, "#ffb45a", .85); put(im, fb, x-math.cos(an)*92, y-math.sin(an)*92, w=190, rot=-math.degrees(an)); b = Fog(240, 240, seed=int(x) % 7); L = lambda r, k_, o: [(120+math.cos(a/9*3.1416+o)*r*(1 if a % 2 else k_), 120+math.sin(a/9*3.1416+o)*r*(1 if a % 2 else k_)) for a in range(18)]; b.part(L(108, .64, .2), FI); b.fill(L(76, .7, .4), FI2); b.fill(ell(120, 120, 36, n=90), FI3); [b.fill(ell(120+math.cos(a)*110, 120+math.sin(a)*110, 4), FI) for a in np.arange(.4, 6.4, .8)]; put(im, b.image(2), x, y, w=170); T(im, t, x+54, y-86, 74, DK, "D", "mm", 7, "#fffbe8")
    F = Fog(540, 1080, seed=22); 
    for x, y, r, s in ((-6, 250, 92, 1), (556, 330, 88, 2), (-14, 760, 84, 3), (556, 860, 96, 4), (40, 1060, 110, 5), (500, 1080, 90, 6)):
        for u, n, col in ((1.0, 17, "#4f756c"), (.74, 14, "#5f8a7a"), (.48, 10, "#76a088"), (.2, 6, "#92b897")):
            for k in range(n): a = k/n*6.283+s*u*3; X, Y, d = x+math.cos(a)*r*u*.62, y+math.sin(a)*r*u*.52, math.degrees(a)+((k*37) % 40-20); leaf(F, X, Y, r*.52, r*.15, d, col); F.stroke([(X, Y), (X+math.cos(math.radians(d))*r*.44, Y+math.sin(math.radians(d))*r*.44)], 1.8, mix(col, DK, .3), a=1, b=.3)
    q = F.image(2); im.paste(Image.new("RGB", im.size, rgb("#4c6a66")), (10, 26), q.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v*.32))); im.paste(q, (0, 0), q); im = mist(im, -260, 330, "#eef3e2", .8, 1); im = mist(im, 1900, 2500, "#e4ecdc", .45, 3); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 34, 1040, 46), 6, fill=rgb("#8fb0a4")); d.rounded_rectangle((40, 34, 630, 46), 6, fill=rgb(DK)); f = Fog(100, 130, seed=1); flame(f, 50, 82, .66); f = f.image(1)
    for k in range(5): q = f if k < 4 else Image.fromarray((np.asarray(f)*np.array([0, 0, 0, .3])+np.array([*rgb("#3b4c50"), 0])).astype(np.uint8)); put(im, q, 70+k*58, 108, h=88)
    T(im, "3:24", 540, 114, 92, DK, "D"); T(im, "132", 1030, 114, 64, DK, "D", "rm")
    for k in range(4):
        x, y = 342+k*132, 2050; d = ImageDraw.Draw(im, "RGBA"); d.ellipse((x-54, y-54, x+54, y+54), fill=rgb(DK)+(255 if k < 3 else 120,)); q = Fog(100, 110, seed=k)
        if k == 0: flame(q, 50, 72, .56)
        if k == 1: q.part([(50, 12, 1), (76, 58), (66, 84), (50, 92), (34, 84), (24, 58)], "#4fa9c4", "#2f7da0", (7, 6), lambda z: z.fill(ell(42, 66, 5, 10), "#e6fbff"))
        if k == 2: q.part([(18, 90, 1), (20, 50), (44, 24), (84, 16, 1), (80, 52), (54, 80)], "#86b35c", "#5a8a4c", (8, 8), lambda z: z.stroke([(20, 88), (70, 30)], 4, "#dcefb0", a=1, b=.4))
        k < 3 and put(im, q.image(2), x, y, h=76)
    im.save(f"{S}/l_battle.png")
if __name__ == "__main__":
    for n, f in (("hero", hero), ("slime0", slime), ("slime1", lambda: slime(1)), ("moth", moth), ("beast", beast)):
        if "art" in sys.argv or not os.path.exists(f"{S}/l_{n}.png"): f().save(f"{S}/l_{n}.png")
    main("l", lobby, battle)
