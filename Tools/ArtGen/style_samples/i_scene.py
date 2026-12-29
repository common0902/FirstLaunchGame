"""샘플 9 「불씨」 — 종이색·모래색·먹·주홍, 네 칸짜리 색만 쓰는 도트. 180x360 점을 6배로"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n_base import *
Wd, Hd, X = 180, 360, 6; P, M, K, R_ = "#f4e8d0", "#d3bf9c", "#2b2331", "#e8512f"; CM = dict(k=K, w=P, r=R_, m=M)
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16+.03
def spr(t):
    L = t.strip("\n").split("\n"); im = Image.new("RGBA", (max(map(len, L)), len(L)))
    for y, l in enumerate(L):
        for x, ch in enumerate(l):
            if ch in CM: im.putpixel((x, y), rgb(CM[ch])+(255,))
    return im
HERO = spr("""
.....kkkk.......
....kkkkkkk.....
....kkkkk.k.....
...kkkkkkk......
...krrrrrk...r..
kkkkkkkkkkkk.rr.
.kkkkkkkkkk.rrr.
..kwwwwwwk..rwr.
..kwkwwkwk...k..
..kwkwwkwk...k..
..kwwwwwwk...k..
..kkkkkkkkkk.k..
.krrkkrrrrrrwk..
.krrrkrrrrrrwk..
.krrrrrrrrk..k..
.krwrrrrwrk..k..
.krrrrrrrrk..k..
.kkkkkkkkkk..k..
..kkk..kkk...k..""")
SL = spr("""
.....k.......
....kkk......
...kkkkkk....
..kkkkkkkkk..
.kkwkkkkkkkk.
.kwkkkkkkkkk.
kkkkwwkkwwkkk
kkkkwkkkwkkkk
kkkkkkkkkkkkk
kkkkkwwwkkkkk
kkkkkkkkkkkkk
.kkkkkkkkkkk.""")
SL2 = spr("""
......kk.......
..kkkkkkkkkk...
.kkwkkkkkkkkkk.
kkkkkwwkkwwkkkk
kkkkkwkkkwkkkkk
kkkkkkkkkkkkkkk
kkkkkkwwwkkkkkk
.kkkkkkkkkkkkk.""")
BT = spr("""
k.....k.k.....k
kk....kkk....kk
kkkk.kkkkk.kkkk
kkkkkkrkrkkkkkk
kkkkkkkkkkkkkkk
k.kkkkwkwkkkk.k
..k.kkkkkkk.k..
.....kkkkk.....
......k.k......""")
BT2 = spr("""
......k.k......
.....kkkkk.....
...kkkrkrkkk...
.kkkkkkkkkkkkk.
kkkkkkwkwkkkkkk
kkk.kkkkkkk.kkk
kk...kkkkk...kk
k.....k.k.....k""")
MU = spr("""
....kkkkk....
..kkkwwkkkk..
.kkkkwwkkkwk.
kkwwkkkkkkkkk
kkwwkkkkwwkkk
kkkkkkkkwwkkk
.kkkkkkkkkkk.
...kwwwwwk...
...kwkwkwk...
...kwkwkwk...
...kwwwwwk...
...kkk.kkk...""")
GO = spr("""
...........kk..kk...........
........kkkkkkkkkkkk........
.......kkkkkkkkkkkkkk.......
......kkkwwkkkkkkkkkkk......
......kkwkkkkkkkkkkkkk......
......kkkkkkkkkkkkkkkk......
...kkkkkrrrkkkkrrrkkkkkkk...
..kkkkkkrrrkkkkrrrkkkkkkkk..
.kkkkkkkkkkkkkkkkkkkkkkkkkk.
kkkwkkkkkkkkkkkkkkkkkkkkkkkk
kkwkkkkkkwkwkwkwkwkkkkkkkkkk
kkkkkkkkkkkkkkkkkkkkkkkkkkkk
kkkkkkkkkkkkkkkkkkkkkkkkkkkk
kkkkk.kkkkkkkkkkkkkkkk.kkkkk
kkkkk.kkkkkwkkkkkkkkkk.kkkkk
kkkkk.kkkkkkwkkkkkkkkk.kkkkk
kkkkk.kkkkkwkkkkkwkkkk.kkkkk
kkkkkkkkkkkkkkkkkkwkkk.kkkkk
kkkkkkkkkkkkkkkkkkkkkkkkkkkk
.kkkkk.kkkkkkkkkkkkkkkkkkkkk
.kkkk..kkkkkkkkkkkkkk..kkkk.
.......kkkkkkk.kkkkkkk......
.......kkkkkk...kkkkkk......
......kkkkkkk...kkkkkkk.....""")
FL = [spr(t) for t in ("""
...r..
..rr..
.rrr.r
rrrrrr
rrwwrr
rrwwrr
.rrrr.""", """
..r...
..rrr.
r.rrrr
rrrwrr
rrwwrr
.rwwr.
..rr..""")]
HT = spr("""
.rr.rr.
rrrrrrr
rwrrrrr
rrrrrrr
.rrrrr.
..rrr..
...r...""")
HT0 = spr("""
.kk.kk.
k..k..k
k.....k
k.....k
.k...k.
..k.k..
...k...""")
SKULL = spr("""
..kkkkk..
.kwwwwwk.
kwwwwwwwk
kwkkwkkwk
kwkkwkkwk
kwwwkwwwk
.kwwwwwk.
.kwkwkwk.
..kkkkk..""")
def ol(im, col=K):
    a = np.pad(np.asarray(im), ((1, 1), (1, 1), (0, 0))).copy(); m = a[..., 3] > 0; n = (np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~m; a[n] = rgb(col)+(255,); return Image.fromarray(a)
def pst(im, s, x, y, foot=True): im.paste(s, (int(round(x-s.width/2)), int(round(y-(s.height if foot else s.height/2)))), s)
def dith(im, m, col):                                 # m(0~1)만큼 점을 찍는다
    a = np.asarray(im).copy(); h, w = a.shape[:2]; a[m > np.tile(B4, (h//4+1, w//4+1))[:h, :w]] = rgb(col); im.paste(Image.fromarray(a))
def tree(seed, w=30, h=26, th=12):                    # 테두리만 있는 나무: 적(통먹)과 헷갈리지 않게
    R = random.Random(seed); im = Image.new("RGBA", (w+4, h+th+2)); m = Image.new("L", im.size); d = ImageDraw.Draw(m); cx = w/2+2
    for k in range(9): a = k/9*6.283; r = w*.21+R.random()*2; x, y = cx+math.cos(a)*w*.27, h/2+math.sin(a)*h*.26; d.ellipse((x-r, y-r, x+r, y+r), fill=255)
    d.ellipse((cx-w*.3, h*.2, cx+w*.3, h*.8), fill=255); z = ImageDraw.Draw(im); z.rectangle((cx-2, h*.7, cx+1, h+th), fill=rgb(P)+(255,)); z.line((cx+1, h*.7, cx+1, h+th), fill=rgb(K)+(255,)); z.polygon([(cx-5, h+th), (cx-2, h+th-3), (cx+1, h+th-3), (cx+4, h+th)], fill=rgb(P)+(255,))
    im = ol(im); a = np.zeros(im.size[::-1]+(4,), np.uint8); q = np.pad(np.asarray(m) > 0, 1); a[q] = rgb(P)+(255,); sh = q & ~np.roll(np.roll(q, -5, 0), -4, 1); yy, xx = np.mgrid[0:q.shape[0], 0:q.shape[1]]; a[sh] = rgb(M)+(255,); a[sh & ((xx+yy) % 2 == 0) & ~np.roll(np.roll(q, -2, 0), -2, 1)] = rgb(K)+(255,); c = Image.fromarray(a)
    for _ in range(int(w*h/46)):
        x, y = R.randrange(4, w-3), R.randrange(4, h-3)
        if q[y-2:y+4, x-3:x+4].all(): [c.putpixel(p, rgb(K)+(255,)) for p in ((x-1, y), (x, y+1), (x+1, y))]
    c = ol(c.crop((1, 1, c.width-1, c.height-1))); im.alpha_composite(c, (0, 0)); return trim(im)
def pine(seed, w=26, h=44):
    R = random.Random(seed); im = Image.new("RGBA", (w+2, h+6)); d = ImageDraw.Draw(im); cx = w//2+1; d.rectangle((cx-1, h-6, cx+1, h+4), fill=rgb(P)+(255,))
    for k in (3, 2, 1, 0): y0, y1 = h*(k*.2), h*(.36+k*.2); r = w*(.22+k*.09); d.polygon([(cx, y0), (cx+r, y1), (cx+r*.4, y1-2), (cx, y1+1), (cx-r*.4, y1-2), (cx-r, y1)], fill=rgb(P)+(255,)); d.polygon([(cx+1, y0+3), (cx+r, y1), (cx+r*.4, y1-2), (cx+1, y1)], fill=rgb(M)+(255,)); d.line([(cx+r, y1), (cx+r*.4, y1-2), (cx, y1+1), (cx-r*.4, y1-2), (cx-r, y1)], fill=rgb(K)+(255,))
    return trim(ol(im))
def rock(w=20, h=13): im = Image.new("RGBA", (w+2, h+2)); d = ImageDraw.Draw(im); q = [(1, h), (3, h*.4), (w*.4, 1), (w*.75, 3), (w, h*.6), (w, h)]; d.polygon(q, fill=rgb(P)+(255,)); d.polygon([(w*.75, 3), (w, h*.6), (w, h), (w*.6, h), (w*.68, h*.5)], fill=rgb(M)+(255,)); d.line([(w*.35, h*.5), (w*.5, h*.65)], fill=rgb(K)+(255,)); return ol(im)
def GT(im, t, x, y, z, col, f="D", a="lm", g=3, out=0, oc=P):     # g 간격 점으로 떨어지는 글자. 좌표는 최종 화면 기준
    F = font(f, z); b = F.getbbox(t); w = (b[2]//g+4)*g; h = (int(z*1.5)//g)*g; L = Image.new("L", (w, h)); ImageDraw.Draw(L).text((g, h/2), t, font=F, fill=255, anchor="lm"); m = np.asarray(L.resize((w//g, h//g), Image.BOX)) > 118
    x -= {"l": 0, "m": w/2, "r": w}[a[0]]; x, y = int(x//g)*g, int((y-h/2)//g)*g; up = lambda q: Image.fromarray((np.kron(q, np.ones((g, g)))*255).astype(np.uint8))
    if out:
        o = np.pad(m, out); q = o.copy()
        for i in range(-out, out+1):
            for j in range(-out, out+1): q |= np.roll(np.roll(o, i, 0), j, 1)
        im.paste(Image.new("RGB", (q.shape[1]*g, q.shape[0]*g), rgb(oc)), (x-out*g, y-out*g), up(q))
    im.paste(Image.new("RGB", (w//g*g, h//g*g), rgb(col)), (x, y), up(m))
up = lambda im: im.resize((im.width*X, im.height*X), Image.NEAREST)
def lobby():
    im = Image.new("RGB", (Wd, Hd), rgb(P)); d = ImageDraw.Draw(im); R = random.Random(3); yy, xx = np.mgrid[0:Hd, 0:Wd]
    d.ellipse((92, 74, 170, 152), fill=rgb(R_)); dith(im, np.where(np.hypot(xx-131, yy-113) < 39.6, np.clip((yy-118)/52, 0, .7), 0), P)
    for x, y, w in ((14, 132, 34), (24, 136, 40), (112, 92, 44), (128, 96, 48), (60, 152, 30)): d.line((x, y, x+w, y), fill=rgb(M)); d.line((x+5, y+1, x+w-4, y+1), fill=rgb(M))
    for x, y in ((48, 118), (56, 114), (64, 121), (40, 124)): [d.point(p, fill=rgb(K)) for p in ((x-2, y-1), (x-1, y-1), (x, y), (x+1, y-1), (x+2, y-1))]
    for x in range(-4, 190, 9): h = R.randrange(38, 74); [d.polygon([(x, 236-h+k*h*.22), (x+4+k*2.2, 236-h+k*h*.22+h*.34), (x-4-k*2.2, 236-h+k*h*.22+h*.34)], fill=rgb(M)) for k in range(4)]; d.rectangle((x-1, 226, x+1, 238), fill=rgb(M))
    dith(im, np.where((yy > 196) & (yy < 238), (yy-196)/42*.45, 0)*(np.asarray(im)[..., 0] == rgb(M)[0]), K)
    pst(im, pine(1, 40, 92), 12, 238); pst(im, pine(4, 34, 72), 170, 238); pst(im, pine(6, 24, 46), 38, 238) if 0 else None; pst(im, tree(7, 40, 34, 18), 154, 238)
    # 의뢰판
    q = lambda *c, f, o=K: d.rectangle(c, fill=rgb(f), outline=rgb(o)); q(66, 178, 70, 237, f=P); q(118, 178, 122, 237, f=P); q(60, 172, 128, 212, f=M); [d.line((61, y, 127, y), fill=rgb(K)) for y in (182, 192, 202)]
    d.polygon([(54, 172), (94, 156), (134, 172)], fill=rgb(K)); d.line((58, 170, 94, 156), fill=rgb(P)) if 0 else None
    for k, (s, x, y) in enumerate(((SL, 74, 178), (GO.resize((14, 12), Image.NEAREST), 94, 176), (BT, 114, 179))): q(x-9, y, x+9, y+26, f=P); pst(im, s, x, y+15); d.line((x-6, y+18, x+6, y+18), fill=rgb(K)); d.line((x-6, y+21, x+2, y+21), fill=rgb(K)); d.rectangle((x-1, y-1, x+1, y+1), fill=rgb(R_))
    pst(im, SL2, 136, 238); pst(im, ol(HERO, P), 94, 240)
    # 모닥불
    f = spr("""
.....r......
....rr...r..
.r..rrr.....
....rrrr....
r..rrrrr..r.
..rrrwrrr...
..rrwwwrrr..
..rrwwwrrr..
...rrwwrr...
kkkkkkkkkkkk
.kwkkkkkkwk."""); pst(im, f, 44, 239); [d.point(p, fill=rgb(R_)) for p in ((42, 222), (47, 216), (40, 209), (45, 201))]
    # 땅속
    d.rectangle((0, 239, 179, 359), fill=rgb(K)); [d.line((x, 239-R.choice((0, 1, 1, 2, 3)), x, 239), fill=rgb(K)) for x in range(180)]
    for _ in range(90): x, y = R.randrange(180), R.randrange(246, 358); d.point((x, y), fill=rgb(M)); R.random() < .3 and d.line((x, y, x+2, y), fill=rgb(M))
    def bone(x, y, w): d.line((x, y, x+w, y), fill=rgb(P)); [d.point((x+a, y+b), fill=rgb(P)) for a, b in ((-1, -1), (-1, 1), (w+1, -1), (w+1, 1))]
    bone(150, 256, 9); bone(12, 350, 7)
    for k in range(5): r = 15-k*1.6; x = 124-k*7; d.arc((x-4, 340-r, x+6, 340+r*.7), 100, 262, fill=rgb(P))
    d.line((92, 330, 134, 330), fill=rgb(P)); z = Image.new("RGBA", (31, 27)); e = ImageDraw.Draw(z); e.ellipse((1, 0, 28, 21), fill=rgb(P)+(255,)); e.rectangle((6, 16, 23, 25), fill=rgb(P)+(255,)); e.ellipse((5, 7, 12, 15), fill=rgb(K)+(255,)); e.ellipse((17, 7, 24, 15), fill=rgb(K)+(255,)); e.polygon([(14, 15), (12, 18), (16, 18)], fill=rgb(K)+(255,)); [e.line((x, 21, x, 25), fill=rgb(K)+(255,)) for x in (10, 14, 18)]; e.polygon([(4, 4), (0, 0), (1, 9)], fill=rgb(P)+(255,)); e.polygon([(25, 4), (30, 0), (28, 9)], fill=rgb(P)+(255,)); pst(im, z, 152, 345); d.point((145, 330), fill=rgb(R_)); d.rectangle((160-1, 328, 160, 329), fill=rgb(R_)); d.rectangle((147, 328, 148, 329), fill=rgb(R_))
    im = up(im); GT(im, "원소", 54, 216, 288, K, "B", g=6, out=1); GT(im, "마법사", 54, 504, 288, K, "B", g=6, out=1)
    for k, t in enumerate(("의뢰를 고른다", "장비를 챙긴다", "도감을 편다")): GT(im, t, 150, 1590+k*126, 78 if k else 84, M if k else P, "B" if 0 else "D", g=3)
    d = ImageDraw.Draw(im); [d.rectangle((84+k*6, 1590-24+k*6, 89+k*6, 1590+23-k*6), fill=rgb(R_)) for k in range(4)]; im.save(f"{S}/i_lobby.png")
def battle():
    im = Image.new("RGB", (Wd, Hd), rgb(P)); d = ImageDraw.Draw(im); R = random.Random(12); yy, xx = np.mgrid[0:Hd, 0:Wd]; n = noise(xx/34, yy/26)+.4*noise(xx/12+4, yy/10); cx = np.interp(yy[:, 0], [0, 90, 170, 250, 359], [64, 96, 82, 116, 88])[:, None]; pa = np.abs(xx-cx)-22-5*noise(yy/14, yy*0+3); a = np.asarray(im).copy()
    dith(im, np.where(pa > 0, np.clip((n-.05)*.9, 0, .5), 0), M); d = ImageDraw.Draw(im); on = lambda x, y: pa[min(359, int(y)), min(179, int(x))] < 2
    for y in range(0, 360, 3): [d.point((int(cx[y, 0]+s*(22+5*noise(y/14, 3.0))), y+R.randrange(2)), fill=rgb(K)) for s in (-1, 1) if R.random() < .62]
    for _ in range(26): x, y = int(np.clip(cx[(q := R.randrange(360)), 0]+R.randrange(-17, 17), 0, 179)), q; d.line((x, y, x+R.randrange(1, 4), y), fill=rgb(M))
    for _ in range(150):
        x, y = R.randrange(3, 177), R.randrange(4, 356)
        if on(x, y): continue
        t = _ % 5
        if t < 3: d.line((x-2, y-2, x-1, y), fill=rgb(K)); d.line((x, y-3-t % 2, x, y), fill=rgb(K)); d.line((x+2, y-2, x+1, y), fill=rgb(K))
        elif t == 3: d.line((x, y-3, x, y), fill=rgb(K)); d.rectangle((x-1, y-5, x+1, y-3), fill=rgb(R_)); d.point((x, y-4), fill=rgb(P))
        else: d.point((x, y), fill=rgb(K)); d.point((x+2, y+1), fill=rgb(K))
    he = (90, 176); PR = [(18, 72, tree(1, 32, 27)), (164, 96, pine(2)), (150, 62, tree(5, 26, 22)), (14, 210, pine(8, 24, 40)), (168, 232, tree(3, 34, 28)), (24, 330, tree(9, 36, 30)), (160, 338, pine(5, 30, 50)), (140, 322, rock()), (40, 118, rock(16, 10)), (60, 346, rock(13, 9))]
    PO = horde(74, 21, (540, 1040), 200, 78, (20, 330, 1060, 2000), [(x*6, y*6-60, 96) for x, y, _ in PR]+[(780, 1500, 150)]); it = [(y, s, x, y) for x, y, s in PR]+[(he[1], HERO, *he), (258, GO, 130, 258)]
    fl = lambda s: s.transpose(Image.FLIP_LEFT_RIGHT); BA = []
    for k, (x, y) in enumerate(PO):
        x, y = x/6, y/6
        if k % 6 == 5: BA.append((x, y, BT if k % 4 < 2 else BT2)); continue
        s = MU if k % 7 == 3 else SL if k % 3 else SL2; it.append((y, fl(s) if x > 90 else s, x, y))
    for y, s, x, yy_ in it+[(y, s, x, y+9) for x, y, s in BA]: w = s.width*.42; dith(im, (np.hypot((xx-x-1)/w, (yy-yy_+.5)/2.6) < 1)*.62, K if s is not HERO else K)
    for y, s, x, yy_ in sorted(it, key=lambda q: q[0]): pst(im, ol(s, P) if s.width < 29 and s not in [p[2] for p in PR] else s, x, yy_+(1 if s.width < 29 else 0))
    for x, y, s in BA: pst(im, ol(s, P), x, y, False)
    d = ImageDraw.Draw(im)
    for k in range(7): a = k/7*6.283+.3; x, y = he[0]+math.cos(a)*25, he[1]-8+math.sin(a)*21; pst(im, ol(FL[k % 2], P), x, y, False)
    N = []; T4 = [min([p for p in PO], key=lambda q: math.hypot(q[0]/6-x, q[1]/6-y)) for x, y in ((38, 160), (142, 140), (66, 252), (112, 100))]
    for k, (x, y) in enumerate(T4):
        x, y = int(x/6), int(y/6)-5; r = (14, 11, 16, 11)[k]; an = math.atan2(y-he[1]+8, x-he[0]); dist = np.hypot(xx-x, yy-y); jag = r*(1+.16*np.cos(np.arctan2(yy-y, xx-x)*9+k)); A = np.asarray(im).copy(); A[dist < jag+1.5] = rgb(K); A[dist < jag] = rgb(R_); A[dist < r*.55] = rgb(P); im.paste(Image.fromarray(A)); dith(im, ((dist < r*1.7) & (dist > jag+1.5))*.25, R_); d = ImageDraw.Draw(im)
        for q in range(7, int(math.hypot(x-he[0], y-he[1])-r-16), 5): w = 1+(q > 20); px, py = x-math.cos(an)*(r+q), y-math.sin(an)*(r+q); d.rectangle((px-w/2, py-w/2, px+w/2, py+w/2), fill=rgb(R_))
        for q in range(8): b = q*.785+k; d.rectangle((x+math.cos(b)*r*1.6, y+math.sin(b)*r*1.6, x+math.cos(b)*r*1.6+q % 2, y+math.sin(b)*r*1.6+q % 2), fill=rgb(R_))
        N.append((x*6, (y-r)*6-26, ("31", "18", "42", "24")[k]))
    for x, y in ((74, 200), (108, 206), (120, 176), (62, 150), (98, 142), (84, 214)): d.polygon([(x, y-3), (x+2, y), (x, y+3), (x-2, y)], fill=rgb(P), outline=rgb(K))
    # 화면 표시
    d.rectangle((0, 0, 179, 7), fill=rgb(K)); d.rectangle((1, 1, 178, 5), fill=rgb(P)); d.rectangle((2, 2, 108, 4), fill=rgb(R_))
    for k in range(5): pst(im, ol(HT if k < 4 else HT0, P), 9+k*9, 17, False)
    pst(im, ol(SKULL, P), 171, 17, False)
    for k in range(4): x = 52+k*20; d.rectangle((x, 334, x+16, 350), fill=rgb(P), outline=rgb(K)); d.rectangle((x+1, 351, x+17, 351), fill=rgb(K)); d.line((x+17, 335, x+17, 351), fill=rgb(K)); k == 0 and pst(im, FL[0], x+8.5, 342.5, False)
    d.polygon([(80, 337), (83, 342), (83, 345), (81, 347), (79, 347), (77, 345), (77, 342)], fill=rgb(K)); d.point((79, 344), fill=rgb(P)); d.polygon([(96, 347), (97, 341), (101, 338), (105, 337), (104, 342), (101, 345)], fill=rgb(K)); d.line((96, 347, 102, 341), fill=rgb(P))
    im = up(im); GT(im, "03:24", 540, 102, 84, K, "B", "mm", g=6, out=1); GT(im, "132", 984, 104, 60, K, "B", "rm", g=3, out=2)
    for x, y, t in N: GT(im, t, x, y, 66, R_, "B", "mm", g=3, out=2)
    im.save(f"{S}/i_battle.png")
if __name__ == "__main__": main("i", lobby, battle)
