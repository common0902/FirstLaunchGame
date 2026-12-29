"""샘플 8 「고전 RPG」 — 90년대 가정용 게임기풍 도트. 270x540 점을 4배로 키운다. 파란 대화창"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cel, e_art, a_scene; from cel import *; from a_scene import SLOTS, BATS, hall; from c_scene import PT, up, ol
W8, H8, X4 = 270, 540, 4
BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16-.47
def pal(im, n):                                      # 그림에서 고른 n색
    q = im.convert("RGB").quantize(n, Image.MEDIANCUT, kmeans=2); return np.array(q.getpalette()[:n*3]).reshape(-1, 3)
def snap(im, P, dith=0):                              # 정해진 색으로만 찍는다. dith = 격자 디더 세기
    a = np.asarray(im.convert("RGB"), np.float32); h, w = a.shape[:2]; a = a+np.tile(BAY, (h//4+1, w//4+1))[:h, :w, None]*dith; d = ((a[:, :, None]-P[None, None])**2*np.array([.9, 1.2, .8])).sum(-1); return Image.fromarray(P[d.argmin(-1)].astype(np.uint8))
def vivid(im, s=1.3, v=1.14):                         # 작은 도트에서는 색을 더 또렷하게
    a = np.asarray(im.convert("RGBA"), np.float32).copy()/255; c = a[..., :3]; m = c.mean(-1, keepdims=True); a[..., :3] = np.clip((m+(c-m)*s)*v, 0, 1); return Image.fromarray((a*255).astype(np.uint8))
def pix(sp, h, n=18, line=True):                      # 원화를 도트로 줄이기: 색을 고정하고 반투명을 없앤다
    sp = trim(sp); w = max(1, round(sp.width*h/sp.height)); a = np.asarray(sp, np.float32)/255; a[..., :3] *= a[..., 3:]; s = Image.fromarray((a*255).astype(np.uint8), "RGBa").resize((w, h), Image.BOX); al = np.asarray(s)[..., 3] > 118; rgb_ = s.convert("RGBA").convert("RGB"); body = np.asarray(rgb_)[al]; P = pal(Image.fromarray(body[None]), n); o = np.asarray(snap(rgb_, P)); L = Image.fromarray(np.concatenate([o, (al*255).astype(np.uint8)[..., None]], -1)); return ol(L, "#1f1830") if line else L
def pst(im, s, x, y, foot=True): im.paste(s, (int(round(x-s.width/2)), int(round(y-(s.height if foot else s.height/2)))), s)
def win(im, x0, y0, x1, y1, a="#3a50b8", b="#141c5c"):   # 파란 그라데이션 창 + 흰 이중 테두리
    w, h = x1-x0+1, y1-y0+1; t = np.linspace(0, 1, h)[:, None, None]; g = np.array(rgb(a))*(1-t)+np.array(rgb(b))*t; g = np.broadcast_to(g, (h, w, 3)); g = g+np.tile(BAY, (h//4+1, w//4+1))[:h, :w, None]*16; g = np.round(g/14)*14; q = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(q)
    d.rectangle((0, 0, w-1, h-1), outline="#101038"); d.rectangle((1, 1, w-2, h-2), outline="#f4f4fc"); d.rectangle((2, 2, w-3, h-3), outline="#b0b4dc"); d.rectangle((3, 3, w-4, h-4), outline="#141c5c"); m = Image.new("L", (w, h), 255); [m.putpixel(p, 0) for p in ((0, 0), (w-1, 0), (0, h-1), (w-1, h-1))]; im.paste(q, (x0, y0), m)
    d = ImageDraw.Draw(im); [d.point(p, fill="#101038") for p in ((x0+1, y0+1), (x1-1, y0+1), (x0+1, y1-1), (x1-1, y1-1))]
def clerk():                                          # 의뢰를 건네는 길드 접수원
    G_ = e_art.__dict__; old = {k: G_[k] for k in ("HR", "HR2", "HR3", "CK", "CK2", "CK3", "VS", "VS2", "EY", "CLERK")}; G_.update(HR="#c8743c", HR2="#8a4430", HR3="#f0b070", CK="#3f8a68", CK2="#285a56", CK3="#74bc8c", VS="#5a4a78", VS2="#3a3058", EY=("#2a6a54", "#4fb07c", "#b8f0a8", "#16382f"), CLERK=True)
    b = e_art.bust(ss=2); G_.update(old); p = Canvas(240, 300, line=5, ss=3, seed=4, wob=.6, ink=LN); p.part([(16, 12, 1), (224, 18, 1), (220, 286, 1), (12, 282, 1)], "#f6e8c4", "#d4b988", (8, 8), lambda k: ([k.stroke([(40, y), (198, y+2)], 7, "#b08a5a", a=1, b=1) for y in (190, 216, 242)], k.part(poly((42, 60), (196, 62), (194, 168), (42, 166)), "#a8c880", None, w=4), k.stroke([(60, 38), (180, 40)], 10, "#8a4430", a=1, b=1))); q = p.image(1.6); s = trim(Image.open(f"{S}/a_slime.png")); put(q, s, 192, 184, w=170); put(q, Image.new("RGBA", (1, 1)), 0, 0); L = Image.new("RGBA", b.size); L.paste(b, (0, 0)); L.alpha_composite(q.rotate(9, Image.BICUBIC, True), (1130, 560)); return L
def lobby():
    bg = hall().crop((0, 190, 1080, 1390)).resize((W8, 300), Image.BOX); P = pal(bg, 26); im = Image.new("RGB", (W8, H8), "#1f1830"); im.paste(snap(bg, P, 26), (0, 0))
    b = trim(clerk()); w = 268; b = b.crop((0, 0, b.width, int(b.width*1.13))); s = pix(b, round(b.height*w/b.width), 34); pst(im, s, 132, 14, False) if 0 else im.paste(s, (0, 22), s)
    d = ImageDraw.Draw(im); d.rectangle((0, 300, 269, 539), fill="#1a1440")
    for y in range(302, 540, 8):
        for x in range((y//8 % 2)*8, 270, 16): d.point((x, y), fill="#34286c")
    win(im, 4, 4, 100, 26); win(im, 4, 304, 265, 382); win(im, 4, 388, 160, 494); win(im, 166, 388, 265, 494); win(im, 4, 500, 265, 535); win(im, 10, 292, 84, 312)
    d = ImageDraw.Draw(im); d.polygon([(16, 409), (16, 419), (24, 414)], fill="#ffe070"); d.polygon([(250, 368), (258, 368), (254, 374)], fill="#ffffff"); g = pix(Image.open(f"{S}/a_slime.png"), 44, 14); pst(im, g, 216, 450); d.line((172, 452, 259, 452), fill="#8a90d0")
    for k in range(3): pst(im, star8("#ffe070" if k == 0 else "#4a58a8"), 200+k*16, 484)
    im = up(im, X4); PT(im, "모험가 길드", 208, 60, 46, "#ffffff", "B", out="#101038"); PT(im, "접수원", 188, 1208, 46, "#ffe070", "B", out="#101038")
    for k, t in enumerate(("초록 숲에 슬라임 떼가 나타났습니다.", "모험가의 투구까지 삼킨다는군요.", "이 의뢰, 받아 주시겠습니까?")): PT(im, t, 52, 1296+k*72, 52, "#ffffff", "D", "lm", out="#101038")
    for k, t in enumerate(("의뢰를 받는다", "장비를 살핀다", "도감을 펼친다")): PT(im, t, 116, 1656+k*116, 64, "#ffffff" if k == 0 else "#a8b0e4", "B", "lm", out="#101038")
    PT(im, "슬라임", 862, 1862, 42, "#ffffff", "B", out="#101038")
    PT(im, "Lv 12", 56, 2070, 46, "#ffe070", "B", "lm", out="#101038"); PT(im, "원소 마법사", 236, 2070, 46, "#ffffff", "D", "lm", out="#101038"); PT(im, "초록 숲", 1030, 2070, 46, "#a8f0c0", "D", "rm", out="#101038"); im.save(f"{S}/h_lobby.png")
def star8(col): q = Image.new("RGBA", (13, 13)); ImageDraw.Draw(q).polygon([(6, 0), (8, 4), (12, 5), (9, 8), (10, 12), (6, 10), (2, 12), (3, 8), (0, 5), (4, 4)], fill=col); return q
def tree8(R):                                         # 잎 뭉치가 층층이 겹친 나무
    im = Image.new("RGBA", (64, 78)); d = ImageDraw.Draw(im); d.polygon([(26, 52), (38, 52), (39, 70), (44, 76), (20, 76), (25, 70)], fill="#8a5a3a"); d.polygon([(33, 52), (38, 52), (39, 70), (44, 76), (33, 76)], fill="#5e3a34"); d.line((28, 58, 28, 72), fill="#b88050"); C8 = ("#2a5e4c", "#3c8450", "#5cac54", "#9cd860")
    B = [(x, y, r) for x, y, r in ((14, 42, 12), (32, 48, 13), (50, 42, 12), (10, 30, 10), (54, 30, 10), (22, 32, 13), (42, 32, 13), (18, 18, 11), (46, 18, 11), (32, 14, 13), (32, 26, 12))]
    for x, y, r in B:
        for q, k in ((0, 0), (2, 1), (5, 2), (8, 3)):
            rr = r-q
            if rr > 1: d.ellipse((x-rr-q*.35, y-rr*.9-q*.5, x+rr-q*.35, y+rr*.8-q*.5), fill=C8[k])
        for _ in range(9): a = R.uniform(0, 6.28); u = R.uniform(.3, .95)*r; im.putpixel((int(np.clip(x+math.cos(a)*u, 0, 63)), int(np.clip(y+math.sin(a)*u*.85, 0, 77))), rgb(C8[R.randrange(1, 4)])+(255,))
    return ol(im, "#1c3038")
def battle():
    R = random.Random(8); yy, xx = np.mgrid[0:H8, 0:W8]; A = lambda *c: np.array([rgb(q) for q in c]); n = noise(xx/30, yy/24)+noise(xx/11+5, yy/9)*.45; g = A("#4c9c4c", "#62b254", "#7cc85c", "#98da68"); t = np.clip(1.5+n*1.35+np.tile(BAY, (H8//4+1, W8//4+1))[:H8, :W8]*.9, 0, 3.49); a = g[np.round(t).astype(int)].astype(np.uint8)
    cx = np.interp(np.arange(H8), [0, 90, 168, 258, 348, 442, 539], [102, 108, 156, 168, 123, 93, 111])[:, None]; D = np.abs(xx-cx)-(29+noise(yy/12, yy*0+2)*4+noise(yy/4, xx*0+5)*1.4); p = A("#b88850", "#d8ac68", "#ecca88", "#f8e0a8"); tt = np.clip(1.7+noise(xx/9, yy/6)*1.1+np.tile(BAY, (H8//4+1, W8//4+1))[:H8, :W8]*.8, 0, 3.49); pa = p[np.round(tt).astype(int)]; a[D < 3] = rgb("#38784a"); a[D < 1] = rgb("#8a6440"); m = D < 0; a[m] = pa[m]; a[(D < 0) & (D > -2.2)] = rgb("#f8e0a8"); im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); on = lambda x, y, k=6: D[min(H8-1, max(0, int(y))), min(W8-1, max(0, int(x)))] < k
    for _ in range(260):
        x, y = R.randrange(3, 267), R.randrange(6, 536)
        if on(x, y): continue
        for u in (-2, 0, 2): d.line((x+u//2, y, x+u, y-3-(u == 0)), fill="#3c8450"); d.point((x+u, y-3-(u == 0)), fill="#b4ec7c")
    for _ in range(44):
        x, y = R.randrange(4, 266), R.randrange(6, 534); c = ("#fff8e8", "#ffd050", "#f07878", "#8ca8f8")[_ % 4]
        if on(x, y): continue
        d.line((x, y+2, x, y+5), fill="#2f7048"); d.point((x+1, y+4), fill="#2f7048"); d.rectangle((x-1, y-1, x+1, y+1), fill=c); d.point([(x-2, y), (x+2, y), (x, y-2), (x, y+2)], fill=c); d.point((x, y), fill="#e88830")
    thick = 11; he = pix(vivid(cel.hero(line=4).image(1), 1.3, 1.22), 50, 26); sl = pix(vivid(cel.slime(line=5).image(1), 1.45, 1.1), 27, 14); ba = pix(vivid(cel.bat(line=6).image(1), 1.35, 1.25), 25, 12); go = pix(vivid(e_art.golem(line=7), 1.3, 1.1), 62, 16); pr = [pix(q, h, 10) for q, h in zip(a_scene.props(), (30, 32, 26))]; tr = tree8(R)
    fl = lambda s: s.transpose(Image.FLIP_LEFT_RIGHT); wh = np.asarray(sl).copy(); wh[..., :3] = np.maximum(wh[..., :3], 225); wh = Image.fromarray(wh)
    H_ = [min(SLOTS, key=lambda q: math.hypot(q[0]-x, q[1]-y)) for x, y in ((900, 600), (250, 760), (740, 1250), (300, 1330))]
    it = [(100, tr, 20, 104), (92, tr, 240, 92), (476, tr, 24, 484), (454, tr, 248, 462), (505, pr[1], 196, 505), (330, pr[1], 16, 328), (78, pr[2], 150+66, 100), (500, pr[0], 70, 512), (268, he, 135, 268), (402, go, 180, 402)]+[(y/4, wh if (x, y) in H_ else sl if x < 540 else fl(sl), x/4, y/4) for x, y in SLOTS if math.hypot(x-720, (y-1600)*1.2) > 170]
    def shd(x, y, w):
        o = Image.new("L", im.size); ImageDraw.Draw(o).ellipse((x-w/2, y-4, x+w/2, y+3), fill=255); a = np.asarray(im).copy(); k = np.asarray(o) > 0; a[k] = (a[k]*.55+np.array([30, 24, 70])*.3).astype(np.uint8); im.paste(Image.fromarray(a))
    for y, s, x, yy_ in sorted(it, key=lambda q: q[0]): shd(x, yy_-1, s.width*.86); pst(im, s, x, yy_)
    for x, y in BATS: shd(x/4, y/4+24, 18); pst(im, ba, x/4, y/4, False)
    gem = Image.new("RGBA", (9, 12)); z = ImageDraw.Draw(gem); z.polygon([(4, 0), (8, 5), (4, 11), (0, 5)], fill="#4878e8"); z.polygon([(4, 0), (4, 5), (0, 5)], fill="#c8e8ff"); z.polygon([(4, 5), (0, 5), (4, 11)], fill="#80b8ff"); gem = ol(gem, "#1f1830")
    for x, y in ((160, 307), (105, 295), (175, 225), (82, 252), (117, 190), (147, 175), (172, 332), (190, 240)): pst(im, gem, x, y, False)
    fb = pix(a_scene.fireball(lambda *a_, **k: Cel(*a_, **{**k, "line": 7})), 20, 8); bo = Cel(200, 200, line=9, ink="#a8302c"); bo.part([(100+math.cos(k*math.pi/8)*(92 if k % 2 == 0 else 54), 100+math.sin(k*math.pi/8)*(92 if k % 2 == 0 else 54), 1) for k in range(16)], "#ff8838", None, (0, 0), lambda k: (k.fill(ell(100, 100, 52), "#ffd050"), k.fill(ell(100, 100, 30), "#ffffe0"))); bo = pix(bo.image(1), 36, 6, False); num = []
    for (x, y), t_ in zip(H_, ("24", "31", "27", "42")): x, y = x/4, y/4-13; an = math.atan2(y-250, x-135); pst(im, fb.rotate(-math.degrees(an), Image.NEAREST, True), x-math.cos(an)*20, y-math.sin(an)*20, False); pst(im, bo, x, y, False); num.append((x*4+44, y*4-90, t_))
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 269, 7), fill="#101038"); d.rectangle((1, 1, 160, 5), fill="#4878e8"); d.line((1, 1, 160, 1), fill="#c8e8ff"); win(im, 4, 11, 90, 54); win(im, 104, 11, 166, 37); win(im, 240, 11, 265, 36); win(im, 170, 41, 265, 72); d = ImageDraw.Draw(im); d.rectangle((12, 31, 82, 38), fill="#101038"); d.rectangle((13, 32, 64, 37), fill="#e84848"); d.line((13, 33, 64, 33), fill="#ffa088"); d.rectangle((248, 18, 250, 29), fill="#ffffff"); d.rectangle((255, 18, 257, 29), fill="#ffffff")
    for k in range(4):
        x = 71+k*33; win(im, x, 500, x+28, 528)
        if k < 3: pst(im, pix(Image.open(f"{S}/e_orb{k}.png"), 19, 8), x+14.5, 514.5, False)
    im = up(im, X4); PT(im, "Lv 12", 52, 88, 48, "#ffe070", "B", "lm", out="#101038"); PT(im, "처치 132", 52, 184, 36, "#ffffff", "D", "lm", out="#101038"); PT(im, "03:24", 542, 98, 60, "#ffffff", "B", out="#101038"); PT(im, "받은 의뢰", 708, 198, 34, "#a8f0c0", "D", "lm", out="#101038"); PT(im, "초록 숲의 슬라임", 708, 248, 46, "#ffffff", "B", "lm", out="#101038")
    for x, y, t_ in num: PT(im, t_, x, y, 64, "#ffffff", "B", out="#a8302c")
    im.save(f"{S}/h_battle.png")
if __name__ == "__main__":
    [f() for n, f in (("lobby", lobby), ("battle", battle)) if n in sys.argv[1:] or len(sys.argv) < 2]
    W = Image.new("RGB", (1440, 1440)); [W.paste(Image.open(f"{S}/h_{n}.png").convert("RGB").resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, n in enumerate(("lobby", "battle"))]; W.save(f"{S}/s_h2.png")
