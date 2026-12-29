import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cel import *
INKP, INKL, BRASS, PAR, PAR2, TXT = "#23202b", "#383440", "#d8ae5c", "#efe2c4", "#d9c59a", "#43322c"
def star(im, x, y, r, col): ImageDraw.Draw(im).polygon([(x+math.cos(k*math.pi/4)*(r if k % 2 == 0 else r*.32), y+math.sin(k*math.pi/4)*(r if k % 2 == 0 else r*.32)) for k in range(8)], fill=rgb(col))
def plate(w, h, col, line=None, r=10, tex=.03, notch=0):
    k = 2; im = Image.new("RGBA", (w*k, h*k)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w*k-1, h*k-1), r*k, fill=rgb(col)+(255,))
    if line: d.rounded_rectangle((7*k, 7*k, w*k-1-7*k, h*k-1-7*k), max(1, r-4)*k, outline=rgb(line)+(255,), width=2*k)
    im = im.resize((w, h), Image.LANCZOS)
    if tex:
        yy, xx = np.mgrid[0:h, 0:w]; n = noise(xx/2.3, yy/2.3)*.5+noise(xx/60+3, yy/50)*1.1; a = np.asarray(im, np.float32).copy(); a[..., :3] = np.clip(a[..., :3]*(1+n[..., None]*tex), 0, 255); im = Image.fromarray(a.astype(np.uint8))
    return im
def rule(im, x0, x1, y, col, w=2):
    d = ImageDraw.Draw(im); m = (x0+x1)//2; d.line((x0, y, m-22, y), fill=rgb(col), width=w); d.line((m+22, y, x1, y), fill=rgb(col), width=w); star(im, m, y, 13, col)
    for x in (x0, x1): star(im, x, y, 7, col)
def hall():
    """길드 홀: 아치 창으로 햇살이 드는 나무 홀"""
    c = Cel(540, 1080, line=2.6, ss=3, seed=2, ink="#5a3f33")
    c.fill(poly((-10, -10), (550, -10), (550, 1090), (-10, 1090)), "#d9bd92", wob=0)
    R = c.R
    for y in range(40, 640, 44):                       # 회벽의 돌 자국
        for x in range(-20+(y//44 % 2)*40, 560, 88):
            if R.random() < .42: c.fill([(x+6, y+5), (x+78, y+3), (x+80, y+36), (x+8, y+38)], mix("#d9bd92", "#c4a276" if R.random() < .6 else "#ead4ac", .55))
    # 창
    for x in (74, 466):
        fr = [(x-62, 430, 1), (x-62, 210), (x-40, 140), (x, 112), (x+40, 140), (x+62, 210), (x+62, 430, 1)]
        def vw(k, x=x):
            k.fill([(x-90, 300), (x-40, 270), (x, 290), (x+50, 262), (x+90, 290), (x+90, 450), (x-90, 450)], "#a9cf9c"); k.fill([(x-90, 350), (x-30, 336), (x+30, 356), (x+90, 332), (x+90, 450), (x-90, 450)], "#7db184")
            k.fill([(x-60, 210), (x-30, 190), (x, 200), (x+24, 186), (x+50, 206), (x+20, 218), (x-40, 220)], "#ffffff", .85)
            for q in (-21, 21): k.stroke([(x+q, 100), (x+q, 440)], 7, "#8a6040", a=1, b=1, wob=0)
            for y in (210, 285, 360): k.stroke([(x-70, y), (x+70, y)], 7, "#8a6040", a=1, b=1, wob=0)
        c.part([(p[0]+(12 if p[0] > x else -12 if p[0] < x else 0), p[1]+(12 if p[1] > 400 else -12))+tuple(p[2:]) for p in fr], "#9a6d48", "#744c34", (8, 4)); c.part(fr, "#bfe4ee", None, (0, 0), vw)
    # 기둥과 들보
    for x in (150, 372): c.part(poly((x, -10), (x+22, -10), (x+22, 660), (x, 660)), "#a1714a", "#7c5237", (10, 0), lambda k, x=x: (k.stroke([(x+8, 0), (x+10, 640)], 2.4, "#7c5237", a=1, b=1),))
    c.part(poly((-10, 40), (550, 40), (550, 78), (-10, 78)), "#a1714a", "#7c5237", (0, 16))
    for x, s in ((150, -1), (394, 1)): c.part([(x, 78, 1), (x+s*70, 78, 1), (x, 150, 1)], "#8f6241", "#6d4630", (4, 8))
    # 길드 깃발
    for x, a in ((-4, 1), (544, -1)): pass
    # 접수대
    c.part(poly((-10, 640), (550, 640), (550, 1100), (-10, 1100)), "#8b5c3c", None, inside=lambda k: ([k.part(poly((x, 690), (x+118, 690), (x+118, 860), (x, 860)), "#9d6b46", "#7a4f35", (0, -10), lambda q, x=x: q.stroke([(x+20, 720), (x+30, 800)], 2, "#7a4f35")) for x in (-30, 106, 242, 378, 514)], k.fill(poly((-10, 880), (550, 880), (550, 1100), (-10, 1100)), "#5f7f86"), [k.stroke([(x, 880), (x-60, 1090)], 3, "#547078", a=1, b=1) for x in range(-20, 700, 90)]))
    c.part(poly((-10, 626), (550, 626), (550, 662), (-10, 662)), "#c08a58", "#96633f", (0, 14))
    im = c.image(2).convert("RGB").filter(ImageFilter.GaussianBlur(1.6))
    # 창에서 들어오는 빛줄기
    L = Image.new("L", im.size); d = ImageDraw.Draw(L); d.polygon([(40, 300), (250, 260), (900, 1500), (420, 1600)], fill=90); d.polygon([(820, 260), (1040, 300), (1500, 1300), (1200, 1500)], fill=70); L = L.filter(ImageFilter.GaussianBlur(36)); im = Image.composite(Image.new("RGB", im.size, "#fff0c4"), im, L)
    yy, xx = np.mgrid[0:2160, 0:1080]; v = np.clip((np.hypot((xx-540)/760, (yy-900)/1500)-.55), 0, 1)*.55; a = np.asarray(im, np.float32); a = a*(1-v[..., None])+np.array([64, 40, 44])*v[..., None]; return Image.fromarray(a.astype(np.uint8))
def portrait(sp, w, h, bg="#cdb78a", dia="#bda476"):
    im = Image.new("RGB", (w, h), rgb(bg)); d = ImageDraw.Draw(im)
    for j, y in enumerate(range(0, h+30, 26)):
        for x in range((j % 2)*26, w+30, 52): star(im, x, y, 11, dia)
    put(im, drop(sp, 16, 10, 0, .28, "#5a3f33"), w/2, h*.54, h=h*.86); return im
def lobby():
    im = hall(); hero_, sl = trim(Image.open(f"{S}/a_hero.png")), trim(Image.open(f"{S}/a_slime.png"))
    # 위 막대
    put(im, drop(plate(1080, 132, INKP, r=0), 0, 6, 8, .4), 540, 66); T(im, "모험가 길드", 48, 66, 46, "#f4ead2", "B", "lm"); T(im, "의뢰 게시판", 330, 70, 34, "#a69c8c", "D", "lm")
    for k, n in enumerate(("gear",)): put(im, Image.open(f"{OUT}/ui_gear.png"), 1016, 66, w=58)
    # 뒤에 겹친 다른 의뢰서
    for x, y, r, col in ((236, 560, 5, "#d6c49c"), (856, 600, -6, "#dccba4")): put(im, drop(plate(420, 760, col, r=8, tex=.05), 0, 10, 12, .4).rotate(r, Image.BICUBIC, True), x, y)
    # 의뢰서
    P = plate(780, 1010, PAR, r=10, tex=.05); d = ImageDraw.Draw(P); d.rounded_rectangle((20, 20, 759, 989), 6, outline=rgb(PAR2), width=3)
    T(P, "토벌 의뢰", 390, 78, 34, "#9b7f55"); T(P, "초록 숲의 슬라임", 390, 138, 74, TXT, "B"); rule(P, 90, 690, 200, "#b8935a")
    pt = portrait(sl, 640, 400); P.paste(pt, (70, 232)); d.rectangle((70, 232, 709, 631), outline=rgb("#8a6a45"), width=4)
    nb = plate(420, 76, BRASS, "#a87c34", r=8, tex=.02); T(nb, "슬라임", 210, 38, 42, "#3a2a22", "B"); star(nb, 54, 38, 14, "#8a5f28"); star(nb, 366, 38, 14, "#8a5f28"); P.paste(nb, (180, 594), nb)
    for k, t in enumerate(("모험가의 투구까지 삼키는 녀석들이 숲길을", "막고 있습니다. 숲 깊은 곳의 주인도 조심하세요.")): T(P, t, 390, 716+k*46, 33, TXT)
    d.line((80, 800, 700, 800), fill=rgb("#c3ab7a"), width=3)
    for k, (a, b) in enumerate((("장소", "초록 숲"), ("위험도", None), ("의뢰인", "숲지기"))):
        x = 180+k*210; T(P, a, x, 836, 30, "#9b7f55")
        if b: T(P, b, x, 884, 40, TXT, "B")
        else: [star(P, x-44+q*44, 884, 20, "#b3402f" if q < 1 else "#cbb68a") for q in range(3)]
    P2 = drop(P, 0, 14, 16, .45); put(im, P2, 540, 684)
    pin = Canvas(60, 60, line=4, wob=0, ink=LN); pin.part(ell(30, 28, 18), SC, SC2, (6, 7), lambda k: k.fill(ell(24, 21, 5, 4), "#f0a08a")); put(im, drop(pin.image(1.4), 4, 8, 4, .4), 540, 196)
    # 주인공과 말풍선
    put(im, drop(sticker(hero_, 11, "#fdf8ea"), 10, 14, 10, .35), 250, 1880, h=860, foot=True)
    bub = plate(560, 150, "#fffaf0", r=22, tex=0); ImageDraw.Draw(bub); T(bub, "의뢰서 챙겼어요.", 280, 52, 42, TXT); T(bub, "바로 출발할까요?", 280, 102, 42, TXT); B = Image.new("RGBA", (600, 150)); B.paste(bub, (40, 0), bub); ImageDraw.Draw(B).polygon([(46, 60), (4, 92), (46, 100)], fill=rgb("#fffaf0")); put(im, drop(B, 0, 8, 8, .3), 742, 1330)
    # 장비 요약
    ck = plate(520, 190, INKP, INKL, r=12); T(ck, "챙긴 장비", 40, 50, 34, BRASS, "D", "lm")
    for k, n in enumerate(("eq_staff", "eq_robe", "eq_boots", "icon_fireball")):
        q = plate(100, 100, "#3b3541", "#5d5563", r=10, tex=0); put(q, Image.open(f"{OUT}/{n}.png"), 50, 50, w=80); ck.paste(q, (32+k*116, 76), q)
    put(im, drop(ck, 0, 8, 8, .4), 760, 1530)
    # 출발 버튼
    bt = plate(540, 150, BRASS, "#f6dc9c", r=14, tex=.03); T(bt, "의뢰 받기", 270, 74, 66, "#33241f", "B"); put(im, drop(bt, 0, 10, 8, .45), 760, 1742)
    # 탭
    put(im, plate(1080, 220, INKP, r=0), 540, 2050); ImageDraw.Draw(im).line((0, 1942, 1080, 1942), fill=rgb(BRASS), width=4)
    for k, t in enumerate(("장비", "의뢰", "도감")):
        x = 180+k*360
        if k == 1: ImageDraw.Draw(im).rectangle((360, 1946, 720, 2160), fill=rgb("#37313e")); star(im, 540, 1944, 22, BRASS)
        T(im, t, x, 2050, 56 if k == 1 else 46, "#f7dc9f" if k == 1 else "#8f8790", "B")
    im.save(f"{S}/a_lobby.png"); return im
def ground():
    c = Cel(540, 1080, line=2.2, ss=3, seed=12, ink="#5c7a3f"); R = c.R
    c.fill(poly((-10, -10), (550, -10), (550, 1090), (-10, 1090)), "#a3bf6a", wob=0)
    for _ in range(26):
        x, y, r = R.random()*540, R.random()*1080, 40+R.random()*90; c.fill([(x+math.cos(a/9*6.283)*r*(.75+.5*R.random()), y+math.sin(a/9*6.283)*r*.6*(.75+.5*R.random())) for a in range(9)], "#98b562" if R.random() < .6 else "#b0c977", .8)
    # 흙길
    c.fill([(150, -20), (250, -20), (270, 150), (380, 330), (400, 520), (300, 700), (250, 880), (290, 1100), (150, 1100), (120, 900), (170, 700), (270, 520), (250, 360), (150, 190)], "#8aa858", .9); c.fill([(160, -20), (242, -20), (260, 156), (368, 334), (388, 520), (290, 694), (240, 880), (276, 1100), (162, 1100), (132, 900), (182, 706), (282, 524), (262, 354), (162, 186)], "#d9c08c")
    for _ in range(46):
        x, y = 140+R.random()*260, R.random()*1080; c.fill(ell(x, y, 3+R.random()*6, 2+R.random()*3), "#c4a873", .8)
    for _ in range(120):
        x, y = R.random()*540, R.random()*1080
        for d in (-5, 0, 5): c.stroke([(x+d*.5, y), (x+d*1.3, y-9-R.random()*5)], 3, "#7d9c4c", a=1, b=0, wob=0)
    for _ in range(26):
        x, y = R.random()*540, R.random()*1080; col = ("#fff6e2", "#f4c95e", "#e88f72")[R.randrange(3)]
        for q in range(5): c.fill(ell(x+math.cos(q*1.257)*3.6, y+math.sin(q*1.257)*3, 2.6), col, wob=0)
        c.fill(ell(x, y, 2), "#d9962e", wob=0)
    return c.image(2)
def props(C=Cel):
    a = C(200, 170, line=5, seed=21)
    def leaf(x, y, r, n): return [(x+math.cos(k/(2*n)*6.283+.2)*r*(1 if k % 2 else .8), y+math.sin(k/(2*n)*6.283+.2)*r*.84*(1 if k % 2 else .8))+(() if k % 2 else (1,)) for k in range(2*n)]
    for x, y, r in ((58, 108, 42), (144, 110, 42), (100, 80, 54)): a.part(leaf(x, y, r, 9), "#7fae52", "#578a46", (10, 14), lambda k, x=x, y=y, r=r: ([k.fill(leaf(x-r*.3+q*r*.28, y-r*.4+q*r*.22, r*.24, 5), "#a5cc6c") for q in (0, 1)], [k.stroke([(x+u-8, y+v), (x+u, y+v+7), (x+u+8, y+v)], 3.5, "#3f6a38") for u, v in ((8, 18), (-14, 24), (20, -6))]))
    for x, y in ((74, 82), (124, 70), (112, 112), (48, 116), (152, 100)): a.part(ell(x, y, 6), "#d9553f", "#a3392f", (2, 3), w=3)
    b = C(200, 170, line=5, seed=22); b.part([(40, 60, 1), (52, 120), (24, 148, 1), (70, 140), (100, 152, 1), (128, 140), (176, 150, 1), (150, 118), (160, 60, 1)], "#96694a", "#6c4836", (30, 0), lambda k: [k.stroke([(x, 76), (x+3, 134)], 4) for x in (66, 92, 122)]); b.part(ell(100, 60, 61, 26), "#e3c491", "#c49d68", (8, 4), lambda k: [k.stroke(ell(100, 60, r, r*.42, n=160), 3, "#a87c50", a=1, b=1) for r in (42, 24, 8)])
    r = C(180, 130, line=5, seed=23); r.part([(16, 112, 1), (24, 62), (60, 30, 1), (106, 26), (150, 58, 1), (166, 112, 1), (90, 120)], "#a7a493", "#7a786f", (18, 8), lambda k: (k.fill([(34, 62), (62, 38), (100, 34), (66, 58), (46, 84)], "#c8c4ae"), k.stroke([(110, 60), (102, 84), (116, 104)], 4)))
    return [trim(q.image(2)) for q in (a, b, r)]
def sh(im, x, y, w, col="#3f5a34", op=.45):
    L = Image.new("RGBA", (int(w*3), int(w*3*.36))); ImageDraw.Draw(L).ellipse((0, 0, L.width-1, L.height-1), fill=rgb(col)+(int(255*op),)); L = L.resize((int(w), int(w*.36)), Image.LANCZOS); im.paste(L, (int(x-w/2), int(y-w*.18)), L)
def fireball(C=Cel):
    c = C(320, 160, line=5, seed=31, ink="#6b2a1e"); c.part([(10, 84, 1), (70, 62), (50, 38, 1), (130, 44), (170, 24, 1), (230, 22), (292, 52), (298, 100), (256, 138), (190, 136), (140, 120, 1), (110, 134, 1), (100, 108), (50, 108, 1), (64, 92)], "#ec6a2c", None, (0, 0), lambda k: (k.fill([(90, 80, 1), (160, 58), (230, 42), (280, 66), (280, 98), (240, 122), (180, 114), (130, 98)], "#ffb648"), k.fill(ell(236, 82, 34, 28), "#fff2bc"))); return c.image(2)
_r = random.Random(5); SLOTS = []
while len(SLOTS) < 44:
    x, y = _r.uniform(40, 1040), _r.uniform(420, 1840); q = math.hypot(x-540, (y-1010)*.8)
    if q < 300 or (y < 480 and x > 640) or _r.random() > min(1, .35+(q-300)/500): continue
    if all(math.hypot(x-a, (y-b)*1.5) > 96 for a, b in SLOTS): SLOTS.append((x, y))
BATS = [(560, 520), (740, 610), (400, 560), (150, 1030), (820, 1050), (560, 1420), (340, 1290), (1010, 740)]
def battle_layout(im, H_, SL, BT, FB, PR, shadow, num, hw=150, sw=126, bw=150, gem=None, hit=None, extra=()):
    items = [(y, s, x, y, w, None) for x, y, w, s in extra]; clear = lambda x, y: all(math.hypot(x-a, (y-b)*1.2) > w*.75 for a, b, w, _ in extra)
    for k, (x, y, w) in enumerate(((960, 300, 210), (70, 1290, 190), (1000, 1800, 210), (120, 1900, 200), (560, 1960, 170), (90, 360, 170), (720, 330, 150), (900, 1980, 170))): items.append((y, PR[k % 3], x, y, w, w*.9))
    for k, (x, y) in enumerate(SLOTS): clear(x, y) and items.append((y, SL, x, y, sw*(1+.1*((k*7) % 3-1)), None))
    items.append((1075, H_, 540, 1075, hw, None))
    for y, sp, x, yy, w, swd in sorted(items, key=lambda q: q[0]): shadow(im, x, yy-4, w*.92); put(im, sp, x, yy, w=w, foot=True, flip=(sp is SL and x > 540))
    for x, y in BATS: shadow(im, x, y+96, bw*.5); put(im, BT, x, y, w=bw)
    if gem:
        for k, (x, y) in enumerate(((640, 1230), (420, 1180), (700, 900), (330, 1010), (470, 760), (590, 700), (690, 1330), (760, 960), (280, 1190))): put(im, gem, x, y, w=40)
    hits = []
    for x, y, t in ((900, 600, "24"), (250, 760, "31"), (740, 1250, "27"), (300, 1330, "42")):
        a, b = min(SLOTS, key=lambda q: math.hypot(q[0]-x, q[1]-y)); b -= 50; hits.append((a, b, t)); an = math.atan2(b-1000, a-540); put(im, FB, a-math.cos(an)*70, b-math.sin(an)*70, w=190, rot=-math.degrees(an))
    if hit: [put(im, hit, a, b, w=150) for a, b, t in hits]
    for a, b, t in hits: num(im, a+46, b-78, t)
def battle():
    im = ground().convert("RGB"); st = lambda n, w: trim(Image.open(f"{S}/a_{n}.png"))   # 전투에서는 흰 테두리를 두르지 않는다
    # 타격 섬광
    fx = Cel(200, 200, line=4, ink="#6b2a1e"); fx.part([(100+math.cos(k*math.pi/8)*(92 if k % 2 == 0 else 48), 100+math.sin(k*math.pi/8)*(92 if k % 2 == 0 else 48), 1) for k in range(16)], "#ff9a3c", None, (0, 0), lambda k: (k.fill(ell(100, 100, 46), "#ffd876"), k.fill(ell(100, 100, 26), "#fffbe6"))); fx = fx.image(1)
    gem = Cel(60, 70, line=5); gem.part([(30, 4, 1), (54, 30, 1), (30, 66, 1), (6, 30, 1)], "#4aa8b8", "#2c6f8a", (8, 6), lambda k: k.fill([(30, 8, 1), (30, 34, 1), (10, 30, 1)], "#b8ecec")); gem = gem.image(2)
    battle_layout(im, st("hero", 10), st("slime", 9), st("bat", 9), fireball(), props(), sh, lambda i, x, y, t: T(i, t, x, y, 58, "#fff3cf", "B", "mm", 6, "#6b2a1e"), gem=gem, hit=fx)
    # HUD
    d = ImageDraw.Draw(im); put(im, plate(1080, 34, INKP, r=0), 540, 17); d.rectangle((0, 4, 640, 28), fill=rgb("#4fb0a4")); d.rectangle((0, 4, 640, 11), fill=rgb("#8fd8c4"))
    q = plate(330, 176, INKP, INKL, r=12); T(q, "Lv 12", 30, 50, 46, "#f7dc9f", "B", "lm"); ImageDraw.Draw(q).rounded_rectangle((28, 88, 302, 118), 8, fill=rgb("#4a404a")); ImageDraw.Draw(q).rounded_rectangle((28, 88, 236, 118), 8, fill=rgb("#c8553a")); T(q, "처치 132", 30, 146, 32, "#cfc5b4", "D", "lm"); put(im, drop(q, 0, 6, 6, .35), 190, 146)
    q = plate(240, 100, INKP, BRASS, r=12); T(q, "03:24", 120, 50, 58, "#f8efd9", "B"); put(im, drop(q, 0, 6, 6, .35), 540, 108)
    q = plate(100, 100, INKP, INKL, r=12); ImageDraw.Draw(q).rectangle((34, 30, 44, 70), fill=rgb("#f4ead2")); ImageDraw.Draw(q).rectangle((56, 30, 66, 70), fill=rgb("#f4ead2")); put(im, drop(q, 0, 6, 6, .35), 1000, 108)
    # 의뢰 쪽지
    q = plate(380, 120, PAR, PAR2, r=6, tex=.05); T(q, "토벌 의뢰", 30, 38, 28, "#9b7f55", "D", "lm"); T(q, "초록 숲의 슬라임", 30, 80, 38, TXT, "B", "lm"); put(im, drop(q, 0, 6, 6, .35).rotate(-1.5, Image.BICUBIC, True), 866, 236)
    for k, n in enumerate(("icon_fireball", "icon_flame_ring", "icon_water_jet", None)):
        q = plate(104, 104, "#3b3541", BRASS if n else "#5d5563", r=10, tex=0)
        if n: put(q, Image.open(f"{OUT}/{n}.png"), 52, 52, w=84)
        put(im, drop(q, 0, 5, 5, .35), 345+k*130, 2066)
    im.save(f"{S}/a_battle.png"); return im
if __name__ == "__main__":
    a = [f() for n, f in (("lobby", lobby), ("battle", battle)) if len(sys.argv) < 2 or n in sys.argv[1:]]
    W = Image.new("RGB", (720*len(a), 1440)); [W.paste(i.resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, i in enumerate(a)]; W.save(f"{S}/s_a2.png")
