"""샘플 3 「픽셀 모험단」 — 한 점씩 찍은 도트. 화면은 180x360 점을 6배로 키운다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
PX = 6; Wd, Hd = 180, 360
C = dict(k="#2b1e2e", b="#3f8391", B="#2a5870", l="#7cc4b4", h="#94583a", H="#63382f", s="#f6cda0", S="#d99874", r="#d9583e", R="#983a40", w="#f6ead0", W="#cfb58c", n="#9c653c", N="#66402f", y="#f6c04e", Y="#c9822e", o="#f08438", g="#74c06a", G="#3f8f62", L="#c6ea9a", K="#1f3a3c", a="#a9c8bc", A="#5f8f8c", m="#b85c50", M="#7c3a44", p="#6a5272", P="#463650", v="#3f6b8c", t="#a97a50", T="#75513a", c="#5cc0c8", C="#b8f0ea")
HERO = """............kkk
..........kkbBBk
.........kbbBBkBk
........kblbbBk.k
.kk.....kblbbBBk
kyyk...kblbbbbBBk
kyoTk..kNNNNyyNNk
.kttk.kblbbbyybbBkk
.ktkkkbllbbbbbbbbBBkk
.ktkbbbbbbbbbbbbbBBBBk
.kt.kkkkkhhhhhhhkkkkk
.kt...khhhshhshhHk
.kt...khhsssssssHk
.kt...khsksssksSHk
.kt...khsksssksSHk
.kt...kHsssssssSHk
.kt....kkrrrrrrkkrrk
.kt...kBrrRRRRrrkRRrk
.ktk.kwwkNnnnNkwwkkk
kNNkkwwkknnnnNkkWwk
kNNkwWkBknyynNkBkNNk
.kt.kkbBkwwwwWkBBkNk
.kt..kbBkwwwwWkBBBk
.kt..kbBkbbbbBkBBBk
.kt..kBBkNNkNNkBBBk
.kt...kkkNNkNNkkkk
.kk.....kNNNkNNNk
........kkkkkkkkk"""
SLIME = """............kk
...........kLLk
.......kkkkkggk
.....kkgLLggggkk
....kgLLggggggggk
...kgLLLgggggggGGk
..kgLggggggggggGGGk
..kggKKKgggggKKKGGk
.kgLgKwKgggggKwKGGGk
.kgLggKKgggggKKgGGGk
.kggggggKgKgKgggGGGk
kgLggggggKgKggggLgGGGk
kggggLgggggggggggGGGGk
kgggggggggLggggggGGGGk
kGggggggggggggggGGGGGk
.kGGGGGGGGGGGGGGGGGGk
..kkkkkkkkkkkkkkkkk"""
_B = """....k.......k.
...kmkk....kpk
..kmmmmkk..kpp
.kmmMmmmmkkppp
.kmmMmmMmmkppp
kmmMMmmMmmkpyy
kmmMkmMMmMkpyK
kmMk.kMMMMkppp
kkk..kMkkMkpPw
.k....k..kkpPP
...........kpp
............kk"""
BAT = "\n".join(q+q[::-1] for q in _B.split("\n"))
CLERK = """......kkkk
.....khHHhk
....kkhhhhkk
...kHHHHHHHHk
..kHhhHHHHhHHk
..kHhsssssshHk
..kHssssssssHk
..kHkkkkkkkkHk
..kkkCkkkCkkkk
...kskkssksSk
....kssRRsSk
.....kkSSkk
...kkwwrrwwkk
..kwwvwrrwvWWk
.kwwvvvrrvvvWWk
.kwwvvvvvvvvWWk"""
TREE = None
def spr(t, **sw):
    r = t.split("\n"); w = max(map(len, r)); im = Image.new("RGBA", (w, len(r)))
    for y, q in enumerate(r):
        for x, ch in enumerate(q):
            if ch != ".": im.putpixel((x, y), rgb(sw.get(ch, C.get(ch)))+(255,))
    return im
def ol(im, col=None):                                 # 한 점 테두리
    P = Image.new("RGBA", (im.width+2, im.height+2)); P.paste(im, (1, 1)); a = np.asarray(P.getchannel("A")) > 0; o = np.zeros_like(a)
    for d, x in ((1, 0), (-1, 0), (1, 1), (-1, 1)): o |= np.roll(a, d, x)
    b = np.asarray(P).copy(); b[o & ~a] = rgb(col or C["k"])+(255,); return Image.fromarray(b)
def paste(im, s, x, y, foot=True): im.paste(s, (int(round(x-s.width/2)), int(round(y-(s.height if foot else s.height/2)))), s)
R = random.Random(3)
def clump(w, h, cols, blobs, leaf=.35):               # 잎 덩어리: 세 단계 색을 점으로 흩는다
    im = Image.new("RGBA", (w, h)); 
    for y in range(h):
        for x in range(w):
            v = max((1-math.hypot((x-a)/r, (y-b)/r*1.1) for a, b, r in blobs))
            if v <= 0: continue
            a, b, r = max(blobs, key=lambda q: 1-math.hypot((x-q[0])/q[2], (y-q[1])/q[2]*1.1)); t = (-(x-a)*.5-(y-b)*.85)/r+(.55 if (x+(y//2)*3) % 5 < 2 and y % 2 else -.1)*.55+(R.random()-.5)*leaf*1.2; im.putpixel((x, y), rgb(cols[0] if t > .42 else cols[1] if t > -.18 else cols[2])+(255,))
    return ol(im)
GR = ("#a8d468", "#6aa84c", "#3f7d48")
def tree():
    im = Image.new("RGBA", (40, 52)); d = ImageDraw.Draw(im); d.rectangle((17, 38, 23, 50), fill=C["t"]); d.rectangle((21, 38, 23, 50), fill=C["T"]); im = ol(im); c = clump(40, 42, GR, [(20, 14, 13), (11, 25, 11), (29, 25, 11), (20, 29, 12)]); im.paste(c, (0, 0), c); return im
def bush(): return clump(24, 16, GR, [(7, 9, 7), (16, 9, 7), (12, 6, 6)])
def rock():
    im = Image.new("RGBA", (22, 15)); d = ImageDraw.Draw(im); d.polygon([(1, 14), (3, 6), (9, 1), (16, 2), (20, 8), (21, 14)], fill="#8f8f98"); d.polygon([(3, 7), (9, 1), (15, 2), (11, 6), (6, 10)], fill="#c5c6c4"); d.polygon([(16, 6), (20, 8), (21, 14), (13, 14)], fill="#66667a"); return ol(im)
def stump():
    im = Image.new("RGBA", (22, 18)); d = ImageDraw.Draw(im); d.rectangle((3, 5, 18, 16), fill=C["n"]); d.rectangle((13, 5, 18, 16), fill=C["N"]); d.rectangle((1, 14, 20, 17), fill=C["N"]); d.ellipse((2, 0, 19, 9), fill="#e6bd80"); d.ellipse((6, 2, 15, 7), outline="#b5804c"); return ol(im)
def fire(big=1):
    im = Image.new("RGBA", (22, 12)); d = ImageDraw.Draw(im); d.polygon([(0, 6), (8, 2), (6, 0), (14, 1), (14, 10), (5, 11), (8, 9)], fill="#e2502c"); d.ellipse((10, 0, 21, 11), fill="#f08438"); d.ellipse((12, 2, 20, 9), fill="#fcd060"); d.ellipse((14, 3, 18, 7), fill="#fffbe0"); return im
def boom():
    im = Image.new("RGBA", (25, 25)); d = ImageDraw.Draw(im)
    for k in range(8): a = k*math.pi/4; d.line((12, 12, 12+math.cos(a)*(12 if k % 2 == 0 else 8), 12+math.sin(a)*(12 if k % 2 == 0 else 8)), fill="#f08438", width=3)
    d.ellipse((5, 5, 19, 19), fill="#f08438"); d.ellipse((7, 7, 17, 17), fill="#fcd060"); d.ellipse((9, 9, 15, 15), fill="#fffbe0"); return im
def up(im, k=PX): return im.resize((im.width*k, im.height*k), Image.NEAREST)
def PT(im, t, x, y, z, col, f="D", a="mm", out=None, g=2):   # 도트 글자: 작은 크기로 찍고 g배로 키운다
    fo = font(f, z/g); L = Image.new("L", (im.width//g, im.height//g)); d = ImageDraw.Draw(L); d.fontmode = "1"; d.text((x/g, y/g), t, font=fo, fill=255, anchor=a); m = np.asarray(L) > 127
    if out:
        o = m.copy()
        for i in (-1, 0, 1):
            for j in (-1, 0, 1, 2): o |= np.roll(m, (j, i), (0, 1))
        O = Image.fromarray((o*255).astype(np.uint8)).resize((L.width*g, L.height*g), Image.NEAREST); im.paste(rgb(out), (0, 0), O)
    im.paste(rgb(col), (0, 0), Image.fromarray((m*255).astype(np.uint8)).resize((L.width*g, L.height*g), Image.NEAREST))
def win(im, x0, y0, x1, y1, col="#3a3148", hi="#6a5a80", lo="#241c30", edge=None):   # 도트 창틀 (180x360 좌표)
    d = ImageDraw.Draw(im); e = edge or C["k"]; d.rectangle((x0+1, y0, x1-1, y1), fill=e); d.rectangle((x0, y0+1, x1, y1-1), fill=e); d.rectangle((x0+1, y0+1, x1-1, y1-1), fill=hi); d.rectangle((x0+2, y0+2, x1-1, y1-1), fill=lo); d.rectangle((x0+2, y0+2, x1-2, y1-2), fill=col)
def lobby():
    im = Image.new("RGB", (Wd, Hd), "#c99a62"); d = ImageDraw.Draw(im)
    # 벽: 회벽과 나무 기둥
    d.rectangle((0, 0, 179, 118), fill="#ecd5a2")
    for y in range(16, 118, 9):
        for x in range((y % 2)*9-4, 180, 22):
            if R.random() < .4: d.rectangle((x, y, x+13, y+5), fill="#dfc28a"); d.line((x, y+5, x+13, y+5), fill="#cfae78")
    d.rectangle((0, 16, 179, 23), fill="#9c653c"); d.rectangle((0, 22, 179, 23), fill="#66402f"); d.line((0, 17, 179, 17), fill="#c48a54")
    for x in (0, 58, 116, 172): d.rectangle((x, 16, x+7, 118), fill="#9c653c"); d.rectangle((x+5, 16, x+7, 118), fill="#74492f"); d.line((x+1, 16, x+1, 118), fill="#c48a54")
    # 창
    for x in (12,):
        d.rectangle((x, 34, x+40, 80), fill=C["N"]); d.rectangle((x+3, 37, x+37, 77), fill="#a8e0ee"); d.pieslice((x+4, 62, x+24, 92), 180, 360, fill="#7cc46c"); d.pieslice((x+16, 66, x+37, 88), 180, 360, fill="#5aa85a"); d.rectangle((x+3, 78, x+43, 80), fill=C["N"]); d.rectangle((x+38, 37, x+44, 80), fill="#9c653c" if 0 else C["N"]); d.rectangle((x+19, 37, x+21, 77), fill=C["n"]); d.rectangle((x+3, 55, x+37, 57), fill=C["n"]); d.rectangle((x+8, 42, x+15, 44), fill="#ffffff"); d.rectangle((x+11, 41, x+13, 45), fill="#ffffff"); d.rectangle((x-2, 80, x+42, 83), fill="#c48a54"); d.line((x-2, 83, x+42, 83), fill=C["N"])
        d.rectangle((x+41, 34, x+45, 84), fill="#ecd5a2")
    # 의뢰 게시판
    d.rectangle((69, 30, 113, 92), fill=C["k"]); d.rectangle((70, 31, 112, 91), fill="#c48a54"); d.rectangle((73, 34, 109, 88), fill="#a97046")
    for k, (x, y, w, h) in enumerate(((75, 36, 14, 18), (92, 38, 15, 14), (76, 58, 12, 14), (91, 56, 16, 20), (78, 75, 16, 11))): d.rectangle((x+1, y+1, x+w+1, y+h+1), fill="#7c4c34"); d.rectangle((x, y, x+w, y+h), fill="#f6ead0" if k % 2 else "#ead6a8"); [d.line((x+2, y+4+q*3, x+w-2-q % 2*3, y+4+q*3), fill="#b89a72") for q in range((h-5)//3)]; d.point((x+w//2, y), fill=C["r"]); d.point((x+w//2, y+1), fill=C["R"])
    # 선반
    for y in (52, 78):
        d.rectangle((126, y, 170, y+2), fill=C["n"]); d.line((126, y+3, 170, y+3), fill=C["N"])
        for k, c in enumerate(("#d9583e", "#3f8391", "#f6c04e", "#74c06a", "#9a6ab0")): x = 128+k*8; d.rectangle((x+1, y-9, x+3, y-6), fill="#e8e4d0"); d.rectangle((x, y-6, x+5, y-1), fill=c); d.line((x+1, y-5, x+1, y-3), fill="#ffffff"); d.rectangle((x+5, y-6, x+5, y-1), fill=mix(c, C["k"], .4))
    # 깃발
    d.rectangle((140, 24, 156, 38), fill=C["b"]); d.polygon([(140, 38), (148, 43), (156, 38)], fill=C["b"]); d.rectangle((153, 24, 156, 38), fill=C["B"]); d.rectangle((146, 29, 150, 33), fill=C["y"]); d.line((148, 27, 148, 35), fill=C["y"]); d.line((144, 31, 152, 31), fill=C["y"])
    # 바닥
    for y in range(119, 226, 9):
        d.rectangle((0, y, 179, y+8), fill="#c08a54"); d.line((0, y+8, 179, y+8), fill="#94623e"); d.line((0, y, 179, y), fill="#d4a26a")
        for x in range((y*7) % 40, 180, 46): d.line((x, y, x, y+8), fill="#94623e")
    d.rectangle((0, 119, 179, 122), fill="#8a5a3a")
    # 양탄자
    d.rectangle((28, 168, 150, 222), fill=C["R"]); d.rectangle((31, 171, 147, 219), outline=C["y"]); d.rectangle((33, 173, 145, 217), fill=C["r"])
    for x in range(40, 142, 12): d.point([(x, 176), (x+1, 177), (x-1, 177), (x, 178), (x, 214), (x+1, 213), (x-1, 213), (x, 212)], fill=C["y"])
    # 접수대와 직원
    ck = spr(CLERK, h="#e6b25a", H="#c0813a"); paste(im, ck, 126, 122)
    d.rectangle((84, 122, 171, 126), fill=C["k"]); d.rectangle((84, 121, 171, 125), fill="#e0ac6c"); d.line((84, 121, 171, 121), fill="#f4cc90"); d.rectangle((86, 126, 169, 150), fill="#9c653c"); d.rectangle((86, 126, 169, 128), fill="#66402f"); d.rectangle((86, 149, 169, 151), fill=C["k"])
    for x in range(88, 166, 16): d.rectangle((x+1, 131, x+13, 146), fill="#b87c4a"); d.rectangle((x+1, 145, x+13, 146), fill="#74492f"); d.rectangle((x+12, 131, x+13, 146), fill="#74492f")
    d.rectangle((92, 117, 104, 121), fill="#f6ead0"); d.line((94, 119, 101, 119), fill="#b89a72"); d.rectangle((150, 115, 156, 121), fill=C["y"]); d.rectangle((152, 112, 154, 115), fill="#fffbe0")
    # 모험가들
    sh = lambda x, y, w=16: [d.line((x-w//2+abs(k), y+k, x+w//2-abs(k), y+k), fill="#8c3338" if 28 < x < 150 and 168 < y < 222 else "#94623e") for k in (-1, 0, 1)]
    for x, y, sw, fl in ((22, 158, dict(b="#a4583f", B="#6f3838", l="#d98a5a", r="#e9b84a", R="#b07a2c", h="#3f3a4a", H="#2b2634"), 0), (158, 196, dict(b="#6a8f4a", B="#46683c", l="#a4c46a", r="#7a5a9a", R="#523a70", h="#e6b25a", H="#b07a3a"), 1)): sh(x, y); s = spr(HERO, **sw); paste(im, s.transpose(Image.FLIP_LEFT_RIGHT) if fl else s, x, y)
    sh(88, 204, 18); paste(im, spr(HERO), 88, 205)
    # 느낌표 말풍선
    win(im, 80, 162, 96, 174, "#fffbe8", "#ffffff", "#e6d8b8"); d.polygon([(86, 174), (90, 174), (88, 177)], fill="#fffbe8"); d.rectangle((87, 165, 89, 169), fill=C["r"]); d.rectangle((87, 171, 89, 172), fill=C["r"])
    # 빛
    a = np.asarray(im, np.float32).copy(); yy, xx = np.mgrid[0:Hd, 0:Wd]; m = ((xx > 18+(yy-80)*.62) & (xx < 60+(yy-80)*.72) & (yy > 84) & (yy < 226)); a[m] = a[m]*.86+np.array([255, 236, 160])*.14; im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    # ---- 의뢰 창
    d.rectangle((0, 226, 179, 359), fill="#2b2338"); win(im, 3, 230, 176, 322, "#f3e2b8", "#fff6dc", "#cfae78"); win(im, 9, 237, 63, 291, "#8fc46a", "#5a8c4a", "#b8dc8a")
    for _ in range(20): x, y = R.randrange(12, 60), R.randrange(242, 288); d.line((x, y, x, y-2), fill="#6aa84c")
    d.ellipse((14, 278, 58, 287), fill="#6aa84c"); g = spr(SLIME); im.paste(up(g, 2), (15, 250), up(g, 2))
    win(im, 9, 294, 63, 309, C["y"], "#fff0a8", C["Y"]); win(im, 70, 292, 170, 316, C["r"], "#ff9a78", C["R"])
    for k in range(3): x = 118+k*13; d.polygon([(x+4, 276), (x+6, 280), (x+10, 280), (x+7, 283), (x+8, 287), (x+4, 285), (x, 287), (x+1, 283), (x-2, 280), (x+2, 280)], fill=C["r"] if k == 0 else "#d4bc8c")
    for k in range(3): win(im, 3+k*59, 328, 58+k*59, 355, "#4f4468" if k == 1 else "#3a3148", "#8f80b0" if k == 1 else "#54486a", "#2b2338")
    win(im, 3, 3, 176, 14, "#3a3148", "#6a5a80", "#241c30"); im = up(im)
    PT(im, "모험가 길드", 40, 54, 52, "#fff0c0", "B", "lm"); PT(im, "의뢰 게시판", 1040, 54, 34, "#b8a8c8", "D", "rm")
    PT(im, "초록 숲의 슬라임", 422, 1452, 62, "#43283a", "B", "lm"); PT(im, "모험가의 투구까지 삼킨다.", 422, 1534, 42, "#7a5444", "D", "lm"); PT(im, "숲길을 막은 떼를 몰아낼 것.", 422, 1586, 42, "#7a5444", "D", "lm"); PT(im, "위험도", 422, 1690, 40, "#43283a", "D", "lm")
    PT(im, "슬라임", 218, 1810, 46, "#43283a", "B"); PT(im, "의뢰 받기", 722, 1824, 74, "#fffbe8", "B", out="#6f2a34")
    for k, t in enumerate(("장비", "의뢰", "도감")): PT(im, t, 186+k*354, 2052, 56, "#ffe08a" if k == 1 else "#a898b8", "B")
    im.save(f"{S}/c_lobby.png"); return im
def battle():
    from a_scene import SLOTS, BATS
    im = Image.new("RGB", (Wd, Hd), "#86c45c"); d = ImageDraw.Draw(im); yy, xx = np.mgrid[0:Hd, 0:Wd]; n = noise(xx/22, yy/18)+noise(xx/9+4, yy/8)*.5; ro = .5*np.asarray([[R.random() for _ in range(Wd)] for _ in range(Hd)]); a = np.asarray(im).copy(); a[n+ro > .62] = rgb("#98d068"); a[n-ro < -.62] = rgb("#74b454")
    cx = np.interp(np.arange(Hd), [0, 60, 112, 172, 232, 295, 359], [68, 72, 104, 112, 82, 62, 74])[:, None]; w = 20+noise(yy/9, yy*0+2)*3+noise(yy/3, xx*0+5)*1.2; D = np.abs(xx-cx); a[D < w+2] = rgb("#5f9c4a"); a[D < w] = rgb("#e6c88a"); a[(D < w) & (noise(xx/6, yy/4)+ro > .72)] = rgb("#d4b070"); a[(D < w) & (noise(xx/5+9, yy/3) > .55)] = rgb("#f2dca4"); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for _ in range(190):
        x, y = R.randrange(180), R.randrange(360)
        if abs(x-float(cx[y, 0])) < 24: continue
        d.point([(x, y), (x-1, y-1), (x+1, y-1), (x+1, y-2)], fill="#4f9048")
    for _ in range(34):
        x, y = R.randrange(4, 176), R.randrange(4, 356); c = ("#fff6e0", "#f6c04e", "#ee8a7a", "#9cb0ee")[_ % 4]
        if abs(x-float(cx[y, 0])) < 24: continue
        d.point([(x-1, y), (x+1, y), (x, y-1), (x, y+1)], fill=c); d.point((x, y), fill="#e08a30" if c != "#f6c04e" else "#fff6e0"); d.point((x, y+2), fill="#4f9048")
    he, sl, ba = spr(HERO), spr(SLIME), spr(BAT); s2 = spr(SLIME, g="#6ab4d0", G="#3f7aa8", L="#c0ecf4"); hurt = spr(SLIME, **{q: "#ffffff" for q in "gGLaA"})
    def shade(x, y, w):
        a = im.load()
        for j in range(-2, 3):
            for i in range(-int(w*math.sqrt(1-(j/3)**2)/2), int(w*math.sqrt(1-(j/3)**2)/2)+1):
                if 0 <= x+i < Wd and 0 <= y+j < Hd: a[int(x+i), int(y+j)] = mix(a[int(x+i), int(y+j)], "#2f5a48", .42)
    it = [(48, tree(), 160, 60), (64, tree(), 12, 74), (218, stump(), 12, 216), (316, tree(), 166, 312), (330, tree(), 14, 330), (338, bush(), 140, 338), (345, rock(), 44, 346), (106, rock(), 170, 118), (70, bush(), 120, 74)]
    H = [min(SLOTS, key=lambda q: math.hypot(q[0]-x, q[1]-y)) for x, y in ((900, 600), (250, 760), (740, 1250), (300, 1330))]
    for k, (x, y) in enumerate(SLOTS): s = hurt if (x, y) in H else s2 if k % 9 == 4 else sl; it.append((y/6, s if x < 540 else s.transpose(Image.FLIP_LEFT_RIGHT), x/6, y/6))
    it.append((180, he, 90, 180))
    for y, s, x, yy_ in sorted(it, key=lambda q: q[0]): shade(int(x), int(yy_), s.width-2); paste(im, s, x, yy_)
    for x, y in BATS: shade(int(x/6), int(y/6+16), 14); paste(im, ba, x/6, y/6, False)
    d = ImageDraw.Draw(im)
    for x, y in ((106, 205), (70, 197), (117, 150), (55, 168), (78, 127), (98, 117), (115, 222), (127, 160)): paste(im, ol(spr(".c.\ncCc\nccc\n.c.", )), x, y, False)
    num = []
    for (x, y), t in zip(H, ("24", "31", "27", "42")): x, y = x/6, y/6-8; an = math.atan2(y-168, x-90); f = fire(); f = f if abs(an) < math.pi/2 else f.transpose(Image.FLIP_LEFT_RIGHT); q = an if abs(an) < math.pi/2 else an-math.pi; paste(im, f.rotate(-math.degrees(q), Image.NEAREST, True), x-math.cos(an)*16, y-math.sin(an)*16, False); paste(im, boom(), x, y, False); num.append((x*6+30, y*6-84, t))
    # HUD
    d.rectangle((0, 0, 179, 5), fill=C["k"]); d.rectangle((1, 1, 107, 4), fill="#3fb4a4"); d.line((1, 1, 107, 1), fill="#a4f0d8")
    win(im, 3, 9, 58, 38); d.rectangle((8, 22, 53, 28), fill=C["k"]); d.rectangle((9, 23, 43, 27), fill=C["r"]); d.line((9, 23, 43, 23), fill="#ff9a78"); win(im, 70, 9, 110, 26); win(im, 160, 9, 176, 25); d.rectangle((165, 13, 166, 21), fill="#fff0c0"); d.rectangle((169, 13, 170, 21), fill="#fff0c0"); win(im, 114, 29, 176, 50, "#f3e2b8", "#fff6dc", "#cfae78")
    for k in range(4):
        x = 48+k*22; win(im, x, 334, x+18, 352, "#4f4468" if k < 3 else "#3a3148", "#f6c04e" if k < 3 else "#54486a", "#2b2338")
        if k == 0: f = fire().crop((4, 0, 22, 12)); im.paste(f, (x+1, 337), f)
        if k == 1: d.ellipse((x+3, 337, x+15, 349), outline="#f08438", width=3); d.ellipse((x+5, 339, x+13, 347), outline="#fcd060")
        if k == 2: d.polygon([(x+9, 337), (x+14, 344), (x+12, 348), (x+6, 348), (x+4, 344)], fill="#5cc0c8"); d.line((x+7, 343, x+7, 345), fill="#ffffff")
    im = up(im); PT(im, "Lv 12", 50, 96, 48, "#ffe08a", "B", "lm"); PT(im, "처치 132", 50, 200, 34, "#d8c8e0", "D", "lm"); PT(im, "03:24", 544, 108, 56, "#fff6dc", "B"); PT(im, "토벌 의뢰", 706, 204, 36, C["R"], "D", "lm"); PT(im, "초록 숲의 슬라임", 706, 256, 44, "#43283a", "B", "lm")
    for x, y, t in num: PT(im, t, x, y, 60, "#fff6dc", "B", out="#6f2a34")
    im.save(f"{S}/c_battle.png"); return im
if __name__ == "__main__":
    a = [f() for n, f in (("lobby", lobby), ("battle", battle)) if len(sys.argv) < 2 or n in sys.argv[1:]]
    W = Image.new("RGB", (720*len(a), 1440)); [W.paste(i.resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, i in enumerate(a)]; W.save(f"{S}/s_c2.png")
