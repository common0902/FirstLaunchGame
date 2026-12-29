"""샘플 7 「석양 여행 포스터」 — 외곽선 없이 면과 고운 모래알 명암만으로 그린다. 해 질 녘 빛"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cel; from cel import *; import a_scene; from a_scene import SLOTS, BATS, props
CR, PLUM = "#fdf0d8", "#4a3258"; RNG = np.random.default_rng(4)
class Flat(Canvas):
    def __init__(s, w, h, line=5, **k): k.pop("ink", None); k.pop("wob", None); super().__init__(w, h, line=line*.7, wob=.4, ink="#5a3a52", **k)
    def _edge(s, *a, **k): pass
    def grain(s, sh, col, p0, p1, soft=.9, op=1.0, raw=False):   # p0->p1 방향으로 모래알처럼 짙어지는 명암
        M = s.mask(shape(sh) if raw else s._wob(s._pos(sh)))
        if M is None: return
        m, sy, sx = M; yy, xx = np.mgrid[sy, sx]/s.ss; d = np.array(p1, float)-p0; t = ((xx-p0[0]-(0 if raw else s.ox))*d[0]+(yy-p0[1]-(0 if raw else s.oy))*d[1])/(d@d); g = (np.clip(t, 0, 1.0)**1.4 > RNG.random(t.shape)*soft+.08).astype(np.float32); s.put((m*g, sy, sx), col, op)
    def part(s, sh, col, shade=None, off=(10, 8), inside=None, w=None, wob=None, grain=0):
        super().part(sh, col, None, off, None, w, wob, 0); p = shape(sh); lo, hi = p.min(0), p.max(0); c = (lo+hi)/2; r = (hi-lo)/2
        old = s.clip; M = s.mask(s._wob(s._pos(sh)))
        if M is None: return
        f = np.zeros((s.h*s.ss, s.w*s.ss), np.float32); f[M[1], M[2]] = M[0] if old is None else M[0]*old[M[1], M[2]]; s.clip = f
        if inside: inside(s)
        s.grain(sh, shade or mix(col, "#6a3a6a", .5), c-r*np.array([.3, .3]), c+r*np.array([1.0, 1.15]), op=.75); s.clip = old
def rim(im, col="#ffe0a0", d=5):                     # 왼쪽 위에서 드는 노을빛
    a = np.asarray(im, np.float32).copy(); al = a[..., 3]/255; m = np.clip(al-np.roll(np.roll(al, d, 1), d, 0), 0, 1)*al; a[..., :3] = a[..., :3]*(1-m[..., None]*.85)+np.array(rgb(col))*m[..., None]*.85; return Image.fromarray(a.astype(np.uint8))
def dusk(im):                                         # 색을 해 질 녘으로 민다
    a = np.asarray(im.convert("RGBA"), np.float32).copy()/255; c = a[..., :3]; l = c.mean(-1, keepdims=True); w = c*np.array([1.09, .98, .84]); v = c*.72+np.array([.29, .19, .36])*.42; k = np.clip((l-.12)/.55, 0, 1); a[..., :3] = np.clip(v*(1-k)+w*k, 0, 1); return Image.fromarray((a*255).astype(np.uint8))
def back_hero():
    """뒷모습: 망토를 날리며 숲을 바라보는 모험가"""
    c = Flat(420, 640, ss=3, seed=6)
    c.stroke([(330, 626), (326, 400), (332, 150)], 13, "#8a5a40", a=1, b=1); c.stroke([(326, 600), (323, 400), (328, 160)], 4, "#e8a868", a=1, b=1)
    c.part([(332, 86, 1), (354, 118, 1), (332, 154, 1), (310, 118, 1)], "#ffd070", "#f08a48")
    for x in (158, 226): c.part([(x, 520, 1), (x+44, 520, 1), (x+46, 610), (x+50, 628, 1), (x-8, 628, 1), (x-2, 610)], "#6e4238", "#4a2a3a")
    c.part([(262, 290), (300, 300), (336, 330), (338, 350), (318, 356), (270, 340)], "#f2dcbc", "#c08a80")
    c.part([(150, 270), (208, 252), (270, 270), (290, 340), (306, 440), (330, 540, 1), (268, 562), (232, 548, 1), (180, 570), (120, 556, 1), (40, 590, 1), (74, 520), (104, 420), (130, 330)], "#2f7280", "#1f3f5e", inside=lambda k: ([k.stroke(q, 7, "#24566a", a=.1, b=.4) for q in ([(196, 290), (170, 420), (130, 546)], [(230, 300), (226, 430), (228, 540)], [(256, 300), (276, 420), (300, 530)])], k.fill([(150, 280), (128, 350), (100, 440), (60, 570), (84, 560), (124, 440), (146, 360)], "#5aa3a0", .8)))
    c.part([(166, 262), (210, 246), (258, 262), (252, 292), (208, 302), (172, 290)], "#e0603c", "#a83a4a"); c.part([(172, 276), (120, 268), (70, 286), (16, 270, 1), (30, 292), (8, 312, 1), (74, 318), (128, 300), (176, 296)], "#e0603c", "#a83a4a")
    c.part([(154, 186), (150, 240), (164, 278, 1), (186, 262), (208, 284, 1), (230, 262), (256, 278, 1), (268, 238), (262, 186)], "#7a4234", "#4e2838")
    c.part([(142, 176), (156, 110), (178, 58, 1), (150, 52), (112, 66), (92, 60, 1), (118, 26), (168, 8), (212, 14), (246, 66), (276, 172), (210, 192)], "#37818c", "#22486a", inside=lambda k: k.fill([(160, 160), (174, 104), (196, 60), (206, 64), (190, 110), (178, 162)], "#6fb8ac", .8))
    c.part([(138, 158, 1), (208, 178), (278, 154, 1), (284, 178, 1), (208, 202), (134, 182, 1)], "#8a5038", "#5e3240"); c.part([(56, 206, 1), (92, 176), (150, 178), (210, 192), (270, 174), (330, 168), (364, 196, 1), (312, 204), (210, 226), (120, 212)], "#37818c", "#22486a"); c.part([(262, 150), (300, 96), (338, 74), (350, 92), (326, 126), (278, 164)], "#fbe6c4", "#d8a888"); return rim(c.image(2), d=6)
def sky(c, w, h, bands):
    c.a[..., 3] = 1; c.a[..., :3] = np.array(rgb(bands[0][1]))/255
    for (y, col), (y2, _) in zip(bands[1:], bands[2:]+[(h, 0)]): c.grain(poly((-9, y-90), (w+9, y-90), (w+9, h+9), (-9, h+9)), col, (0, y-90), (0, y+90), .84, raw=True)
def pine(c, x, y, h, w, a, b):
    L = [(x, y-h, 1)]+sum([[(x+w*(.22+.26*i), y-h*(.70-.24*i)), (x+w*(.12+.2*i), y-h*(.70-.24*i), 1)] for i in range(3)], [])+[(x+w, y, 1), (x-w, y, 1)]+sum([[(x-w*(.12+.2*i), y-h*(.70-.24*i), 1), (x-w*(.22+.26*i), y-h*(.70-.24*i))] for i in (2, 1, 0)], []); c.fill(L, a); c.grain(L, b, (x-w*.4, y-h*.7), (x+w*.9, y), .9)
def lobby():
    c = Flat(540, 1080, ss=3, seed=3); sky(c, 540, 1080, [(0, "#7f74b4"), (150, "#b487b8"), (290, "#ee9c90"), (400, "#ffc07c"), (500, "#ffe0a0")]); R = random.Random(5)
    c.fill(ell(356, 420, 104), "#fff1c4", wob=0); c.grain(ell(356, 420, 104), "#ffce84", (356, 380), (356, 540), 1.0)
    for x, y, l, w, col in ((90, 236, 230, 26, "#f7b6a0"), (170, 262, 200, 18, "#ffcfa4"), (440, 200, 260, 24, "#d79ab4"), (470, 330, 200, 16, "#ffd9a4"), (60, 380, 200, 18, "#ffd9a4")): c.stroke([(x-l/2, y), (x, y-6), (x+l/2, y+2)], w, col, a=.02, b=.02)
    for x, y in ((196, 330), (224, 314), (246, 336), (150, 350)): c.stroke([(x-9, y-4), (x-3, y-6), (x, y)], 3, PLUM, a=.3, b=1); c.stroke([(x, y), (x+3, y-6), (x+9, y-4)], 3, PLUM, a=1, b=.3)
    def hill(p, a, b, y0, y1): q = shape(p+[(560, 1100, 1), (-20, 1100, 1)]); c.fill(q, a); c.grain(q, b, (200, y0), (300, y1), .95)
    hill([(-20, 520, 1), (50, 452), (90, 470, 1), (150, 400, 1), (214, 474), (250, 462, 1), (300, 520), (380, 500), (450, 440, 1), (520, 500), (560, 490, 1)], "#c98aa4", "#94679c", 470, 640); hill([(-20, 570, 1), (90, 530), (200, 566), (330, 540), (440, 560), (560, 530, 1)], "#a0708f", "#6a4f86", 540, 700)
    # 숲 위로 솟은 거대한 슬라임
    for i in range(16): pine(c, i*38-16, 640+R.uniform(-8, 8), R.uniform(86, 130), 25, "#7a6a8c", "#54497c")
    sl = [(196, 720, 1), (190, 640), (210, 566), (262, 510), (330, 494), (352, 470), (378, 462, 1), (380, 492), (440, 520), (486, 590), (500, 660), (500, 720, 1)]; c.part(sl, "#7cc08a", "#2f7a80", inside=lambda k: (k.fill([(206, 640), (224, 576), (268, 530), (284, 536), (244, 582), (224, 650)], "#e2f2a8", .9), k.fill(ell(318, 512, 14, 7, -14), "#f6fbc8"), k.fill(tf(poly((420, 540), (430, 540), (424, 640), (416, 640)), 0, 0, 8, 1, (424, 590)), "#c2ecc4", .8), k.fill(tf(poly((402, 624), (440, 624), (440, 632), (402, 632)), 0, 0, 8, 1, (424, 590)), "#4a9a8a")))
    c.fill([(276, 570, 1), (322, 588, 1), (318, 610), (298, 620), (280, 606)], "#26344e", wob=0); c.fill([(368, 588, 1), (414, 568, 1), (411, 604), (392, 618), (372, 610)], "#26344e", wob=0); [c.fill(ell(x, 596, 6, 7.5), "#ffe49a", wob=0) for x in (300, 390)]; c.stroke([(326, 624), (336, 632), (346, 625), (357, 632), (368, 623)], 5.5, "#26344e", a=.4, b=.4, wob=0)
    for i in range(14): pine(c, i*44-10, 716+R.uniform(-8, 8), R.uniform(90, 128), 30, "#3f7a72", "#2a4a66")
    for i in range(10): pine(c, i*62-6, 782+R.uniform(-8, 8), R.uniform(110, 150), 38, "#5a8f62", "#2f5f66")
    for i in range(7): pine(c, 330+i*40, 872+R.uniform(-6, 10), R.uniform(120, 150), 40, "#6fa062", "#38696a")
    # 절벽
    hill([(-20, 800, 1), (90, 780), (200, 790), (300, 776), (380, 800, 1), (396, 850), (440, 880, 1), (470, 960), (560, 1010, 1)], "#8a5a58", "#4a3258", 800, 960); c.fill([(-20, 800, 1), (90, 780), (200, 790), (300, 776), (380, 800, 1), (350, 818), (260, 812), (150, 828), (-20, 822, 1)], "#d8b060"); c.grain([(-20, 800, 1), (90, 780), (200, 790), (300, 776), (380, 800, 1), (350, 818), (260, 812), (150, 828), (-20, 822, 1)], "#a87a4a", (0, 790), (0, 830), 1.0)
    for x in (30, 60, 250, 300, 344): [c.stroke([(x+d, 800), (x+d*2, 780-R.random()*8)], 4, "#e8c874", a=1, b=0) for d in (-5, 0, 5)]
    im = c.image(2).convert("RGB"); h_ = trim(back_hero()); sh_ = h_.resize((300, 90)); put(im, h_, 300, 1626, h=640, foot=True)
    # 포스터 틀과 제목
    d = ImageDraw.Draw(im); [d.rectangle(q, fill=rgb(CR)) for q in ((0, 0, 1080, 34), (0, 0, 34, 2160), (1046, 0, 1080, 2160), (0, 1770, 1080, 2160))]
    T(im, "초록 숲", 540, 178, 190, CR, "B"); T(im, "슬라임 토벌 의뢰", 540, 318, 66, CR, "B"); d.rectangle((150, 372, 930, 378), fill=rgb(CR))
    q = Image.new("RGBA", (1980, 340)); z = ImageDraw.Draw(q); z.rounded_rectangle((0, 0, 1979, 339), 84, fill=rgb("#e0603c")); q = q.resize((990, 170), Image.LANCZOS); T(q, "길을 떠나기", 495, 84, 88, CR, "B"); put(im, q, 540, 1880)
    for k, t in enumerate(("장비", "의뢰", "도감")):
        x = 200+k*340; T(im, t, x, 2064, 58, "#e0603c" if k == 1 else "#a58a8c", "B")
        if k == 1: d.rounded_rectangle((x-56, 2106, x+56, 2116), 5, fill=rgb("#e0603c"))
    im.save(f"{S}/g_lobby.png")
def longsh(im, sp, x, y, w, k=1.0, op=.42):           # 해가 낮아 길게 눕는 그림자
    h = sp.height*w/sp.width; a = sp.getchannel("A").resize((max(1, round(w)), max(1, round(h*.55*k))), Image.BILINEAR); H2 = a.height; sx = 1.25; W = round(w+H2*sx); a = a.transpose(Image.FLIP_TOP_BOTTOM).transform((W, H2), Image.AFFINE, (1, -sx, 0, 0, 1, 0), Image.BILINEAR); L = Image.new("RGBA", (W, H2), rgb("#4d4078")+(0,)); L.putalpha(a.point(lambda v: int(v*op))); im.paste(L, (round(x-w/2), round(y-6)), L)
def battle():
    c = Flat(540, 1080, ss=3, seed=9); R = random.Random(9); c.a[..., 3] = 1; c.a[..., :3] = np.array(rgb("#d0c866"))/255
    for k in range(34):
        x, y, r = R.random()*540, R.random()*1080, 50+R.random()*90; q = shape([(x+math.cos(a/9*6.283)*r*(.75+.5*R.random()), y+math.sin(a/9*6.283)*r*.6*(.75+.5*R.random())) for a in range(9)]); col, col2 = (("#e6d878", "#d0c866"), ("#b2bc5e", "#ccc464"), ("#c0c462", "#9cb05c"))[k % 3]; c.fill(q, col, .75); c.grain(q, col2, (x-r*.4, y-r*.4), (x+r, y+r*.6), 1.0, .8)
    P = shape([(170, -30, 1), (240, -30, 1), (264, 150), (366, 330), (384, 520), (290, 700), (244, 880), (270, 1110, 1), (170, 1110, 1), (140, 890), (186, 700), (280, 520), (262, 350), (170, 180)]); c.fill(P, "#f4cf90"); c.grain(P, "#dc9f74", (120, 500), (520, 560), 1.3, .8)
    for _ in range(130): x, y = R.random()*540, R.random()*1080; [c.stroke([(x+u*.5, y), (x+u*1.6, y-9-R.random()*7)], 3.4, "#8a9c4c" if _ % 3 else "#eadb86", a=1, b=0, wob=0) for u in (-5, 0, 5)]
    for _ in range(30): x, y = R.random()*540, R.random()*1080; c.fill(ell(x, y, 3.4), ("#fff4d0", "#f08a5a", "#c890c0")[_ % 3], wob=0); c.stroke([(x, y+3), (x, y+11)], 2, "#8a8f4c", a=1, b=1, wob=0)
    im = c.image(2).convert("RGB"); G7 = lambda n: Image.open(f"{S}/g_{n}.png"); he, sl, ba, go = (G7(n) for n in ("hero", "slime", "bat", "golem")); PR = [G7(f"prop{k}") for k in range(3)]; tr = G7("tree"); fb = G7("fire")
    it = [(300, PR[2], 950, 300, 210), (1290, PR[1], 70, 1290, 190), (1990, PR[1], 830, 1990, 180), (1900, PR[0], 130, 1900, 220), (420, tr, 70, 420, 230), (1760, tr, 1010, 1760, 280), (1430, tr, 30, 1560, 250)]+[(y, sl, x, y, 126) for x, y in SLOTS if math.hypot(x-720, (y-1600)*1.2) > 180 and not (x > 860 and 1500 < y < 1800)]+[(1075, he, 540, 1075, 146), (1600, go, 720, 1600, 236)]
    for y, s, x, yy, w in it: longsh(im, s, x, yy, w)
    for x, y in BATS: longsh(im, ba, x+60, y+100, 130, .7, .3)
    for y, s, x, yy, w in sorted(it, key=lambda q: q[0]): put(im, s, x, yy, w=w, foot=True, flip=s is sl and x > 540)
    for x, y in BATS: put(im, ba, x, y, w=150)
    for x, y in ((640, 1230), (420, 1180), (700, 900), (330, 1010), (470, 760), (590, 700), (690, 1330), (760, 960)): d = ImageDraw.Draw(im); d.polygon([(x, y-24), (x+17, y), (x, y+24), (x-17, y)], fill=rgb("#4aa8b0")); d.polygon([(x, y-24), (x, y+24), (x-17, y)], fill=rgb("#aee4d4"))
    H_ = [min(SLOTS, key=lambda q: math.hypot(q[0]-x, q[1]-y)) for x, y in ((900, 600), (250, 760), (740, 1250), (300, 1330))]
    for (x, y), t in zip(H_, ("24", "31", "27", "42")):
        y -= 50; an = math.atan2(y-1000, x-540); g = Image.new("RGBA", (300, 300), rgb("#ffb04a")+(0,)); yy, xx = np.mgrid[0:300, 0:300]; g.putalpha(Image.fromarray((np.clip(1-np.hypot(xx-150, yy-150)/150, 0, 1)**1.6*190).astype(np.uint8))); put(im, g, x, y); put(im, fb, x-math.cos(an)*70, y-math.sin(an)*70, w=190, rot=-math.degrees(an)); d = ImageDraw.Draw(im); [d.ellipse((x-r, y-r, x+r, y+r), fill=rgb(col)) for r, col in ((52, "#f07a3c"), (38, "#ffc25c"), (22, "#fff4d0"))]; T(im, t, x+50, y-86, 64, CR, "B", "mm", 6, PLUM)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 1080, 26), fill=rgb(PLUM)); d.rectangle((0, 0, 640, 26), fill=rgb("#4aa8b0"))
    def pill(w, h, col, r): q = Image.new("RGBA", (w*2, h*2)); ImageDraw.Draw(q).rounded_rectangle((0, 0, w*2-1, h*2-1), r*2, fill=rgb(col)); return q.resize((w, h), Image.LANCZOS)
    q = pill(330, 160, CR, 34); T(q, "Lv 12", 34, 48, 48, PLUM, "B", "lm"); b = pill(262, 26, "#e4cfb4", 13); q.paste(b, (34, 82), b); b = pill(196, 26, "#e0603c", 13); q.paste(b, (34, 82), b); T(q, "처치 132", 34, 132, 31, "#8f6f7c", "D", "lm"); put(im, q, 190, 134); q = pill(240, 96, PLUM, 48); T(q, "03:24", 120, 48, 60, CR, "B"); put(im, q, 540, 102); q = pill(96, 96, "#e0603c", 48); [ImageDraw.Draw(q).rounded_rectangle((x, 30, x+11, 66), 4, fill=rgb(CR)) for x in (32, 53)]; put(im, q, 996, 102)
    q = pill(380, 112, CR, 30); T(q, "토벌 의뢰", 32, 36, 28, "#e0603c", "D", "lm"); T(q, "초록 숲의 슬라임", 32, 76, 40, PLUM, "B", "lm"); put(im, q, 856, 226)
    for k in range(4):
        q = pill(108, 108, CR if k < 3 else "#9a8a78", 32)
        if k < 3: put(q, G7(f"orb{k}"), 54, 54, h=74)
        put(im, q, 342+k*132, 2060)
    im.save(f"{S}/g_battle.png")
def art():
    import e_art
    for n, f in (("hero", cel.hero), ("slime", cel.slime), ("bat", cel.bat)): rim(dusk(trim(f(Flat).image(2))), d=5).save(f"{S}/g_{n}.png")
    rim(dusk(trim(e_art.golem(Flat))), d=5).save(f"{S}/g_golem.png")
    for k, p in enumerate(props(Flat)): rim(dusk(p), d=4).save(f"{S}/g_prop{k}.png")
    for k in range(3): trim(e_art.orb(k, Flat)).save(f"{S}/g_orb{k}.png")
    trim(a_scene.fireball(Flat)).save(f"{S}/g_fire.png"); c = Flat(260, 340, ss=3, seed=2); c.part([(118, 250, 1), (142, 250, 1), (146, 330, 1), (112, 330, 1)], "#8a5a40", "#5a3448"); [c.part(ell(x, y, r, r*.94), "#8a9a50", "#3f6060") for x, y, r in ((78, 200, 62), (184, 204, 62), (130, 116, 88))]; c.fill(ell(100, 82, 34, 20, -24), "#d8cc6c", .8); c.fill(ell(56, 178, 20, 12, -24), "#d8cc6c", .8); rim(trim(c.image(2)), d=5).save(f"{S}/g_tree.png")
if __name__ == "__main__":
    if "art" in sys.argv or not os.path.exists(f"{S}/g_tree.png"): art()
    [f() for n, f in (("lobby", lobby), ("battle", battle)) if n in sys.argv[1:] or not {"lobby", "battle"} & set(sys.argv)]
    W = Image.new("RGB", (1440, 1440)); [W.paste(Image.open(f"{S}/g_{n}.png").convert("RGB").resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, n in enumerate(("lobby", "battle"))]; W.save(f"{S}/s_g2.png")
