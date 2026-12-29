"""샘플 4 「대낮의 만화」 — 지금까지 그린 굵은 먹선 그림을 밝은 낮으로 옮긴 것"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import a_scene; from a_scene import SLOTS, BATS
K = lambda n: trim(Image.open(f"{OUT}/{n}.png").convert("RGBA"))
def warm(im, s=1.22, v=1.1):                          # 어두운 색을 낮 색으로: 채도와 밝기를 올린다 (먹선은 그대로)
    a = np.asarray(im, np.float32)/255; c = a[..., :3]; g = c.mean(-1, keepdims=True); m = np.clip((c.max(-1, keepdims=True)-.16)/.2, 0, 1); q = np.clip(g+(c-g)*s, 0, 1)**.86*v; c = c*(1-m)+np.clip(q, 0, 1)*m; return Image.fromarray((np.concatenate([c, a[..., 3:]], -1)*255).astype(np.uint8))
def board(w, h, col, sh, line=9, seed=1, grain=True):
    c = Canvas(w, h, line=line, ss=2, seed=seed); m = line; c.part([(m+10, m, 1), (w-m-8, m+3, 1), (w-m, m+14, 1), (w-m-3, h-m-14, 1), (w-m-12, h-m-3, 1), (m+8, h-m-6, 1), (m+1, h-m-16, 1), (m, m+12, 1)], col, sh, (0, 9), (lambda k: [k.stroke([(m+R*7, y), (w*.4, y+4), (w-m-R*9, y-2)], 4, sh, a=.1) for R, y in ((3, h*.34), (5, h*.66))]) if grain else None); return c.image(1)
def lobby():
    c = Canvas(540, 1080, line=8, ss=2, seed=6); R = random.Random(6)
    c.fill(poly((-10, -10), (550, -10), (550, 1090), (-10, 1090)), "#6cc0dc", wob=0); c.fill([(-10, 210), (140, 190), (300, 214), (550, 186), (550, 700), (-10, 700)], "#8fd3e2"); c.fill([(-10, 330), (180, 320), (360, 336), (550, 316), (550, 700), (-10, 700)], "#c2e8e2")
    def cloud(x, y, s): c.part([(x-80*s, y+24*s), (x-70*s, y-8*s), (x-34*s, y-16*s), (x-10*s, y-46*s), (x+34*s, y-34*s), (x+48*s, y-10*s), (x+84*s, y-2*s), (x+88*s, y+24*s), (x, y+32*s)], "#fffaf0", "#cfe2e6", (4*s, 14*s), w=6)
    cloud(110, 210, .95); cloud(446, 156, .8); cloud(330, 268, .6)
    # 먼 산과 숲의 주인
    c.part([(-20, 520, 1), (60, 400), (110, 420, 1), (180, 330), (250, 400), (290, 384, 1), (380, 300, 1), (450, 380), (500, 366, 1), (570, 470, 1), (570, 620, 1), (-20, 620, 1)], "#7fb3b4", "#5c8f9c", (18, 6), w=6)
    b = K("boss"); a = np.asarray(b, np.float32); q = np.zeros(a.shape, np.float32); q[..., :3] = rgb("#4a7d80"); q[..., 3] = a[..., 3]; e = np.clip((a[..., 0]-a[..., 2]-90)/60, 0, 1)*0; q = Image.fromarray(q.astype(np.uint8)); c.paste(q, 376, 418, 320)
    for x, y in ((360, 346), (392, 344)): c.fill([(x-8, y, 1), (x, y-4), (x+9, y+1, 1), (x, y+4)], "#ffe9a0", wob=0)
    # 숲: 밝은 겹
    for row, (y0, col, sh, s) in enumerate(((548, "#6fae6a", "#4a8a5c", .8), (610, "#8cc261", "#5f9a4c", 1.0))):
        for i in range(12):
            x = i*52-20+row*22; h = (120+R.random()*50)*s; w = 38*s; c.part([(x, y0-h, 1), (x+w*.6, y0-h*.62), (x+w*.42, y0-h*.6, 1), (x+w, y0-h*.24), (x+w*.7, y0-h*.24, 1), (x+w*1.2, y0+16, 1), (x-w*1.2, y0+16, 1), (x-w*.7, y0-h*.24, 1), (x-w, y0-h*.24), (x-w*.42, y0-h*.6, 1), (x-w*.6, y0-h*.62)], col, sh, (13*s, 3), w=6)
    # 들판과 길
    c.part([(-20, 590, 1), (120, 604), (300, 590), (560, 606, 1), (560, 1100, 1), (-20, 1100, 1)], "#a9d463", None, w=7); c.fill([(-20, 720), (160, 690), (400, 716), (560, 690), (560, 1100), (-20, 1100)], "#96c553")
    c.part([(330, 596, 1), (372, 598, 1), (340, 650), (420, 720), (440, 830), (330, 960), (300, 1100, 1), (40, 1100, 1), (90, 960), (240, 830), (300, 730), (290, 660)], "#eccb86", "#cfa562", (12, 4), w=6)
    for _ in range(70):
        x, y = R.random()*540, 640+R.random()*360
        if 90+(960-y)*.5 < x < 430: continue
        [c.stroke([(x+d*.5, y), (x+d*1.5, y-12-R.random()*8)], 4.5, "#4f8a3e", a=1, b=0, wob=.3) for d in (-6, 0, 6)]
    # 이정표
    c.part(poly((420, 560), (440, 560), (442, 880), (418, 880)), "#b3794a", "#7f5232", (9, 0)); im = c.image(2).convert("RGB")
    # 현상 의뢰서
    P = Canvas(330, 420, line=8, ss=2, seed=9); P.part([(12, 14, 1), (100, 10), (318, 16, 1), (314, 200), (320, 402, 1), (260, 396), (240, 408, 1), (200, 400), (14, 404, 1), (18, 200)], "#f6e6bd", "#dcc38a", (0, 12)); P.part(poly((44, 104), (288, 104), (288, 268), (44, 268)), "#e8a04c", "#e8a04c", (0, 0), lambda k: k.dots_tone(50, 60, 280, 290, 12, .5, 5, "#d17f34"), w=6); q = P.image(1.5)
    sl = warm(K("slime")); put(q, sl, 249, 288, w=300); T(q, "토벌 의뢰", 248, 92, 88, "#2a1c1a", "B"); T(q, "초록 숲의 슬라임", 248, 448, 54, "#2a1c1a", "B"); T(q, "위험도", 148, 526, 38, "#8a5a3a")
    st = lambda x, y, r, col: ImageDraw.Draw(q).polygon([(x+math.cos(k*math.pi/5-math.pi/2)*(r if k % 2 == 0 else r*.45), y+math.sin(k*math.pi/5-math.pi/2)*(r if k % 2 == 0 else r*.45)) for k in range(10)], fill=rgb(col), outline=rgb(INK))
    for k in range(3): st(248+k*52, 526, 24, "#d8442e" if k == 0 else "#d9c290")
    put(im, drop(q.resize((590, round(590*q.height/q.width)), Image.LANCZOS), 8, 12, 0, .3).rotate(-3, Image.BICUBIC, True), 772, 1270)
    for x in (582, 972): n = Canvas(40, 40, line=5, wob=0); n.part(ell(20, 20, 11), "#b9b4b0", "#77727c", (3, 4)); put(im, n.image(1.3), x, 938 if x < 700 else 918)
    # 주인공
    z = Image.new("RGBA", (460, 120)); ImageDraw.Draw(z).ellipse((0, 0, 459, 119), fill=rgb("#7a6a34")+(120,)); put(im, z, 296, 1650); put(im, warm(K("hero")), 282, 1660, h=690, foot=True)
    # 제목 띠
    b = board(1010//2, 78, "#fffaf0", "#d8d0c0", 7, 3, False); 
    c = Canvas(540, 130, line=9, ss=2, seed=5); c.part([(20, 40, 1), (90, 34, 1), (90, 104, 1), (18, 110, 1), (40, 74, 1)], "#a83426", "#7c2420", (4, 6)); c.part([(520, 36, 1), (450, 32, 1), (450, 102, 1), (522, 106, 1), (500, 72, 1)], "#a83426", "#7c2420", (4, 6)); c.part([(62, 18, 1), (270, 10), (478, 16, 1), (480, 88, 1), (270, 82), (60, 90, 1)], "#e0502f", "#b83a28", (0, 9)); q = c.image(2); T(q, "오늘의 의뢰", 540, 98, 108, "#fff6dc", "B", "mm", 9, INK); put(im, q, 540, 160)
    # 버튼과 탭
    q = board(880//2, 160//2, "#ffc93c", "#e8952a", 8, 7, False).resize((880, 176), Image.LANCZOS); T(q, "출발!", 440, 84, 96, "#221614", "B"); put(im, q, 540, 1800)
    d = ImageDraw.Draw(im); d.rectangle((0, 1938, 1080, 2160), fill=rgb("#7a4a30")); d.rectangle((0, 1938, 1080, 1950), fill=rgb(INK))
    for y in (2010, 2080): d.line((0, y, 1080, y+4), fill=rgb("#5f3826"), width=5)
    q = board(200, 118, "#f6e6bd", "#dcc38a", 7, 8, False).resize((400, 236), Image.LANCZOS); put(im, q, 540, 2044)
    for k, t in enumerate(("장비", "의뢰", "도감")): T(im, t, 180+k*360, 2046, 66 if k == 1 else 54, "#221614" if k == 1 else "#f0d3a4", "B", "mm", 0 if k == 1 else 5, INK)
    im.save(f"{S}/d_lobby.png"); return im
def battle():
    c = Canvas(540, 1080, line=6, ss=2, seed=16); R = random.Random(9); c.fill(poly((-10, -10), (550, -10), (550, 1090), (-10, 1090)), "#9fcf5c", wob=0)
    for _ in range(22): x, y, r = R.random()*540, R.random()*1080, 40+R.random()*80; c.fill([(x+math.cos(a/9*6.283)*r*(.7+.6*R.random()), y+math.sin(a/9*6.283)*r*.6*(.7+.6*R.random())) for a in range(9)], "#91c150" if R.random() < .6 else "#b2dc70")
    c.edge([(160, -30, 1), (242, -30, 1), (260, 156), (368, 334), (388, 520), (290, 694), (240, 880), (276, 1110, 1), (162, 1110, 1), (132, 900), (182, 706), (282, 524), (262, 354), (162, 186)], 5, "#5f8f3a"); c.fill([(160, -30, 1), (242, -30, 1), (260, 156), (368, 334), (388, 520), (290, 694), (240, 880), (276, 1110, 1), (162, 1110, 1), (132, 900), (182, 706), (282, 524), (262, 354), (162, 186)], "#ecce8c")
    for _ in range(40): x, y = 130+R.random()*250, R.random()*1080; c.stroke([(x-8, y+2), (x, y-1), (x+9, y+1)], 3.4, "#c9a05e", a=.1)
    for _ in range(100):
        x, y = R.random()*540, R.random()*1080; [c.stroke([(x+d*.5, y), (x+d*1.5, y-10-R.random()*6)], 3.8, "#5f9440", a=1, b=0, wob=.3) for d in (-5, 0, 5)]
    for _ in range(24):
        x, y = R.random()*540, R.random()*1080; [c.fill(ell(x+math.cos(q*1.257)*4.4, y+math.sin(q*1.257)*3.8, 3.2), ("#fffaf0", "#f5b83c", "#ef6f52")[_ % 3], wob=0) for q in range(5)]; c.fill(ell(x, y, 2.4), INK, wob=0)
    im = c.image(2).convert("RGB"); W = {n: warm(K(n)) for n in ("player", "slime", "bat", "golem", "prop_stump", "prop_stones")}; W["prop_bush"] = warm(K("prop_bush"), 1.7, 1.75)
    def sh(x, y, w): z = Image.new("RGBA", (int(w), int(w*.36))); ImageDraw.Draw(z).ellipse((0, 0, z.width-1, z.height-1), fill=rgb("#3f6a34")+(150,)); put(im, z, x, y)
    it = [(300, "prop_stones", 960, 300, 200), (1290, "prop_stump", 70, 1290, 200), (1810, "prop_bush", 990, 1810, 220), (1910, "prop_bush", 130, 1910, 220), (1970, "prop_stump", 800, 1970, 170), (380, "prop_bush", 90, 380, 190)]+[(y, "slime", x, y, 122) for x, y in SLOTS if not (y > 1450 and 400 < x < 660)]+[(1075, "player", 540, 1075, 142), (1640, "golem", 540, 1640, 250)]
    for y, n, x, yy, w in sorted(it, key=lambda q: q[0]): sh(x, yy-5, w*.95); put(im, W[n], x, yy, w=w, foot=True, flip=n == "slime" and x > 540)
    for x, y in BATS[:5]+BATS[7:]: sh(x, y+96, 74); put(im, W["bat"], x, y, w=160)
    for x, y in ((640, 1230), (420, 1180), (700, 900), (330, 1010), (470, 760), (590, 700), (690, 1330), (760, 960)): put(im, K("xp_orb"), x, y, w=44)
    fb, bu = K("fireball"), K("burst"); H = [min(SLOTS, key=lambda q: math.hypot(q[0]-x, q[1]-y)) for x, y in ((900, 600), (250, 760), (740, 1250), (300, 1330))]
    for (x, y), t in zip(H, ("24", "31", "27", "42")): y -= 50; an = math.atan2(y-1000, x-540); put(im, fb, x-math.cos(an)*90, y-math.sin(an)*90, w=180, rot=-math.degrees(an)); q = Canvas(200, 200, line=8, seed=2); q.part([(100+math.cos(k*math.pi/8)*(88 if k % 2 == 0 else 48), 100+math.sin(k*math.pi/8)*(88 if k % 2 == 0 else 48), 1) for k in range(16)], "#ff8a2c", None, (0, 0), lambda k: (k.fill(ell(100, 100, 46), "#ffd44a"), k.fill(ell(100, 100, 24), "#fffbe6"))); put(im, q.image(1), x, y, w=150)
    for (x, y), t in zip(H, ("24", "31", "27", "42")): T(im, t, x+46, y-128, 66, "#fff3cf", "B", "mm", 8, INK)
    # HUD
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 1080, 36), fill=rgb(INK)); d.rectangle((0, 6, 640, 28), fill=rgb("#38b8a0")); d.rectangle((0, 6, 640, 12), fill=rgb("#a0ecd0"))
    q = board(172, 92, "#7a4a30", "#5f3826", 6, 4).resize((344, 184), Image.LANCZOS); T(q, "Lv 12", 36, 54, 50, "#ffd44a", "B", "lm", 5, INK); z = ImageDraw.Draw(q); z.rectangle((32, 90, 312, 122), fill=rgb(INK)); z.rectangle((38, 96, 246, 116), fill=rgb("#e0502f")); T(q, "처치 132", 36, 148, 32, "#f6e6bd", "D", "lm"); put(im, q, 194, 150)
    q = board(130, 58, "#f6e6bd", "#dcc38a", 6, 5, False).resize((260, 116), Image.LANCZOS); T(q, "03:24", 130, 54, 64, "#221614", "B"); put(im, q, 540, 112); q = board(56, 56, "#ffc93c", "#e8952a", 6, 6, False).resize((112, 112), Image.LANCZOS); [ImageDraw.Draw(q).rectangle((x, 34, x+12, 74), fill=rgb(INK)) for x in (36, 62)]; put(im, q, 1000, 112)
    q = board(200, 66, "#f6e6bd", "#dcc38a", 6, 7, False).resize((400, 132), Image.LANCZOS); T(q, "오늘의 의뢰", 34, 42, 30, "#b83a28", "D", "lm"); T(q, "초록 숲의 슬라임", 34, 86, 42, "#221614", "B", "lm"); put(im, q.rotate(-1.5, Image.BICUBIC, True), 860, 238)
    for k, n in enumerate(("icon_fireball", "icon_flame_ring", "icon_water_jet", None)):
        q = board(58, 58, "#7a4a30", "#5f3826", 6, 8+k, False).resize((116, 116), Image.LANCZOS)
        if n: put(q, Image.open(f"{OUT}/{n}.png"), 58, 58, w=88)
        put(im, q, 340+k*134, 2060)
    im.save(f"{S}/d_battle.png"); return im
if __name__ == "__main__":
    a = [f() for n, f in (("lobby", lobby), ("battle", battle)) if len(sys.argv) < 2 or n in sys.argv[1:]]
    W = Image.new("RGB", (720*len(a), 1440)); [W.paste(i.resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, i in enumerate(a)]; W.save(f"{S}/s_d2.png")
