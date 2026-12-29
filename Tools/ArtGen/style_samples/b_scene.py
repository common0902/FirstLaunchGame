"""샘플 2 「모험 일지」 — 종이 위에 펜 선과 수채. 로비는 의뢰지로 가는 손그림 지도"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cel, a_scene; from cel import *; from a_scene import battle_layout, props
PAP, SEP = "#f6ecd6", "#4b382f"
class Wash(Canvas):
    def __init__(s, w, h, line=5, **k):
        k.pop("ink", None); k.pop("wob", None); super().__init__(w, h, line=line*.62, wob=1.5, ink=SEP, **k); y, x = np.mgrid[0:h, 0:w]; up = lambda n: np.asarray(Image.fromarray(n.astype(np.float32)).resize((w*s.ss, h*s.ss), Image.BILINEAR))
        s.nf = up(noise(x/34+s.sd, y/30)*.65+noise(x/90, y/80+s.sd)*.6); s.gf = up(noise(x/2.1+s.sd, y/2.1))
    def wash(s, M, col, op=1.0, base=.76):
        if M is None: return
        m, sy, sx = M; e = np.exp(-EDT(np.pad(m > .5, 1))[1:-1, 1:-1]/(2.4*s.ss)); d = np.clip(base+.24*s.nf[sy, sx]+.26*e+.08*s.gf[sy, sx], 0, 1); s.put((m*d, sy, sx), col, op)
    def fill(s, sh, col, op=1.0, wob=None):
        if wob == 0: return super().fill(sh, col, op, wob)
        s.wash(s.mask(s._wob(s._pos(sh), wob)), col, op)
    def _edge(s, p, w=None, col=None, thin=.55):
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[p, p[:1]], axis=0).T))]; t = np.linspace(0, L[-1], max(8, int(L[-1]/.45))); q = np.r_[p, p[:1]]; p = np.stack([np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])], 1)
        w = s.line if w is None else min(w, s.line); n = noise(p[:, 0]/33+s.sd, p[:, 1]/33+3); r = w*.5*(.55+.5*np.clip(n+.5, 0, 1.4))*(noise(p[:, 0]/52+9, p[:, 1]/52+s.sd) > -.42); s.put(s.dots(p, r), col or s.ink, .92)
    def part(s, sh, col, shade=None, off=(10, 8), inside=None, w=None, wob=None, grain=0):
        p = s._wob(s._pos(sh), wob); M = s.mask(p)
        if M is None: return
        m, sy, sx = M; s.put(M, PAP); old = s.clip; full = np.zeros((s.h*s.ss, s.w*s.ss), np.float32); full[sy, sx] = m if old is None else m*old[sy, sx]; s.clip = full
        s.wash(s.mask(s._wob(p+(2.2, 2.0), 1.3)), col)
        if shade:
            q = Image.new("L", (m.shape[1], m.shape[0]), 0); ImageDraw.Draw(q).polygon([(float(x), float(y)) for x, y in s._wob(p-np.array(off), 2.2)*s.ss-(sx.start, sy.start)], fill=255); s.wash(((1-np.asarray(q, np.float32)/255)*m, sy, sx), shade, .85)
        if inside: inside(s)
        s.clip = old; s._edge(p, w)
def paper(w, h, seed=0, col=PAP, age=.16):
    yy, xx = np.mgrid[0:h:2, 0:w:2]; n = noise(xx/3+seed, yy/3)*.012+noise(xx/9, yy/140+seed)*.012+noise(xx/170+seed, yy/170)*.03; e = np.clip(1-np.minimum.reduce([xx, yy, w-xx, h-yy])/130, 0, 1)**2*age; a = np.ones(xx.shape+(3,))*np.array(rgb(col)); a = a*(1+n[..., None]); a = a*(1-e[..., None])+np.array([176, 128, 78])*e[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
def blot(R, x, y, r, n=11, sq=.7): return [(x+math.cos(a/n*6.283)*r*(.72+.5*R.random()), y+math.sin(a/n*6.283)*r*sq*(.72+.5*R.random())) for a in range(n)]
def tree(c, x, y, s=1.0, col="#7ba05a", sh="#4d7a4a"):
    c.part([(x-5*s, y-20*s, 1), (x+5*s, y-20*s, 1), (x+6*s, y, 1), (x-6*s, y, 1)], "#a07850", "#74513a", (4, 0)); c.part([(x, y-84*s, 1), (x+16*s, y-56*s), (x+12*s, y-54*s, 1), (x+27*s, y-32*s), (x+20*s, y-31*s, 1), (x+32*s, y-12*s, 1), (x, y-7*s), (x-32*s, y-12*s, 1), (x-20*s, y-31*s, 1), (x-27*s, y-32*s), (x-12*s, y-54*s, 1), (x-16*s, y-56*s)], col, sh, (9*s, 4*s))
def mount(c, x, y, s=1.0): c.part([(x-70*s, y, 1), (x-34*s, y-62*s, 1), (x-22*s, y-56*s, 1), (x+4*s, y-116*s, 1), (x+30*s, y-60*s, 1), (x+42*s, y-66*s, 1), (x+80*s, y, 1)], "#dfe6ea", "#8fa6ba", (22*s, 2*s), lambda k: [k.stroke([(x+a*s, y-b*s), (x+(a+9)*s, y-(b-26)*s)], 2.6) for a, b in ((8, 84), (20, 56), (-20, 40), (46, 46))])
def house(c, x, y, s, wall, roof):
    c.part(poly((x-26*s, y-34*s), (x+26*s, y-34*s), (x+26*s, y), (x-26*s, y)), wall, None, inside=lambda k: (k.fill(poly((x-7*s, y-20*s), (x+7*s, y-20*s), (x+7*s, y), (x-7*s, y)), "#7a5238"), k.stroke([(x-26*s, y-18*s), (x+26*s, y-18*s)], 2.2, a=1, b=1))); c.part([(x-36*s, y-30*s, 1), (x-14*s, y-68*s, 1), (x+16*s, y-68*s, 1), (x+36*s, y-30*s, 1)], roof, "#8f3f34", (14*s, 3*s))
def lobby():
    im = paper(1080, 2160, 3, "#f3e6c8", .55); c = Wash(540, 1080, line=5, ss=2, seed=3); R = random.Random(4)
    # 땅의 밑색
    c.fill([(20, 250), (140, 170), (300, 190), (430, 150), (520, 220), (524, 420), (470, 600), (520, 720), (400, 780), (200, 760), (60, 790), (24, 640), (60, 460)], "#dfe0a8", .62); c.fill(blot(R, 380, 430, 150), "#b6cd84", .7); c.fill(blot(R, 120, 420, 104), "#d9b57c", .75); c.fill(blot(R, 270, 250, 175, 13, .42), "#cbd9de", .85)
    # 강
    c.stroke([(330, 236), (300, 310), (232, 360), (250, 450), (200, 540), (90, 600), (10, 612)], 26, "#8fb9c4", a=.3, b=1, peak=.8, op=.85); c.stroke([(330, 244), (302, 314), (236, 364), (254, 452), (206, 544), (92, 606), (10, 618)], 3, a=.4, b=1, op=.55)
    # 서리 폐허
    mount(c, 146, 276, .85); mount(c, 396, 266, .85); mount(c, 262, 262, 1.02)
    for x, h in ((330, 50), (352, 34), (374, 60)): c.part(poly((x, 290-h), (x+15, 290-h), (x+15, 290), (x, 290)), "#d5d3c8", "#98a0a6", (5, 0))
    # 황혼 늪
    c.fill(ell(108, 446, 62, 22), "#8a9a78", .9); c.fill(ell(168, 408, 34, 12), "#8a9a78", .9)
    for x, y in ((66, 420), (142, 470), (186, 440)): c.stroke([(x, y), (x+4, y-34), (x-4, y-62)], 6, a=1, b=.2); c.stroke([(x+3, y-34), (x+22, y-54)], 4, a=1, b=.1); c.stroke([(x, y-42), (x-18, y-56)], 4, a=1, b=.1)
    # 초록 숲
    for x, y, s in sorted(((300, 420, .8), (346, 396, .9), (396, 404, .85), (446, 392, .95), (490, 424, .9), (318, 470, .9), (480, 480, .95), (300, 524, .85), (500, 536, .85), (350, 556, .9), (450, 566, .95), (400, 580, .85), (356, 462, .9), (410, 446, 1.0), (440, 470, .85), (446, 610, .9), (346, 604, .85), (300, 580, .8)), key=lambda q: q[1]): tree(c, x, y, s)
    # 마을 (길드)
    for x, y, s, r in ((96, 712, 1.0, "#c8694c"), (158, 698, 1.15, "#b9553f"), (214, 724, .95, "#c8694c")): house(c, x, y, s, "#f1e0ba", r)
    c.stroke([(158, 620), (158, 586)], 4, a=1, b=1); c.part([(159, 586, 1), (194, 592), (186, 602, 1), (194, 612), (159, 610, 1)], "#3f6b78", "#2a4a5a", (3, 6))
    # 길: 점선
    P = curve([(210, 740), (290, 712), (372, 700), (420, 650), (398, 600), (404, 520)], step=1); 
    for k in range(0, len(P)-14, 24): c.stroke(P[k:k+13], 7, "#b23c2c", a=1, b=1, wob=.4)
    P = curve([(380, 470), (290, 440), (214, 470), (150, 440)], step=1); [c.stroke(P[k:k+9], 4.5, "#8c6b52", a=1, b=1, wob=.4, op=.8) for k in range(0, len(P)-10, 20)]
    P = curve([(118, 400), (130, 340), (220, 316), (320, 300)], step=1); [c.stroke(P[k:k+9], 4.5, "#8c6b52", a=1, b=1, wob=.4, op=.8) for k in range(0, len(P)-10, 20)]
    # 나침반
    for k in range(8): r = 42 if k % 2 == 0 else 24; a = k*math.pi/4-math.pi/2; q = lambda o, z: (478+math.cos(a+o)*z, 686+math.sin(a+o)*z); c.fill([(478, 686, 1), q(.42, 12)+(1,), q(0, r)+(1,), q(-.42, 12)+(1,)], "#c8694c" if k == 0 else "#a98a66", .9); c.stroke([q(-.42, 12), q(0, r)], 2.6, a=1, b=.6, wob=.3); c.stroke([q(.42, 12), q(0, r)], 2.6, a=1, b=.6, wob=.3)
    m = c.image(2); im.paste(m, (0, 0), m)
    # 제목
    T(im, "모험 일지", 540, 116, 104, SEP, "B"); T(im, "의뢰지를 골라 길을 떠나세요", 540, 204, 40, "#8a6b52")
    d = ImageDraw.Draw(im); 
    sl, he, ba = (trim(Image.open(f"{S}/b_{n}.png")) for n in ("slime", "hero", "bat"))
    ring = Wash(200, 150, line=5, ss=2, seed=8); ring.stroke(ell(100, 75, 84, 58, -4, 300), 9, "#b23c2c", a=.4, b=.7, peak=.3); put(im, sl, 806, 1000, w=170); put(im, ring.image(1), 806, 1000, w=270)
    for t, x, y in (("서리 폐허", 700, 610), ("황혼 늪", 210, 960), ("모험가 길드", 290, 1492)):
        w = font("D", 38).getlength(t)+44; q = paper(int(w), 62, 5, "#fbf3df", 0); g = q.convert("RGBA"); put(im, drop(g, 2, 5, 4, .35, "#5a3a20"), x, y); T(im, t, x, y, 38, "#7a6656" if t != "모험가 길드" else SEP)
    # 의뢰 쪽지
    q = paper(1000, 560, 9, "#fdf6e4", .2).convert("RGBA"); T(q, "이번 의뢰", 460, 66, 36, "#b23c2c", "D", "lm"); T(q, "초록 숲의 슬라임", 460, 130, 66, SEP, "B", "lm"); ImageDraw.Draw(q).line((460, 182, 940, 182), fill=rgb("#b99a72"), width=3)
    for k, t in enumerate(("모험가의 투구까지 삼킨다.", "떼로 몰려오니 둘러싸이지 말 것.", "숲 깊은 곳에 주인이 산다.")): T(q, t, 460, 226+k*52, 37, "#6a5244", "D", "lm")
    put(q, sl, 230, 210, w=350); T(q, "실제 크기 아님", 230, 392, 30, "#a08468")
    put(im, drop(q, 0, 10, 12, .35, "#5a3a20").rotate(-.8, Image.BICUBIC, True), 540, 1812)
    for x, r in ((90, 40), (990, -40)): tp = Image.new("RGBA", (150, 46), (226, 202, 150, 215)); put(im, tp.rotate(r, Image.BICUBIC, True), x, 1548)
    # 출발 도장
    bt = Wash(300, 82, line=6, ss=3, seed=12); bt.part([(8, 10, 1), (150, 6), (292, 10, 1), (294, 72, 1), (150, 76), (6, 72, 1)], "#b23c2c", None); b = bt.image(2); T(b, "출발!", 300, 80, 82, "#fff3da", "B"); put(im, b, 690, 1984, w=520)
    put(im, sticker(he, 5, PAP), 600, 1470, h=262, foot=True)
    # 책갈피 탭
    for k, (t, col) in enumerate((("장비", "#c9a86a"), ("지도", "#fdf6e4"), ("도감", "#9fb08a"))): g = paper(300, 90, k, col, .1).convert("RGBA"); T(g, t, 150, 46, 46, SEP, "B"); put(im, drop(g, 0, -3, 5, .3, "#5a3a20"), 200+k*340, 2124)
    im.save(f"{S}/b_lobby.png"); return im
def battle():
    im = paper(1080, 2160, 6, "#f6ecd6", .3); c = Wash(540, 1080, line=5, ss=2, seed=17); R = random.Random(8)
    c.fill([(26, 60), (200, 34), (380, 52), (518, 40), (526, 300), (508, 560), (528, 820), (512, 1046), (300, 1040), (120, 1050), (18, 1030), (34, 700), (14, 400)], "#c3d492", .8)
    for _ in range(18): c.fill(blot(R, 60+R.random()*420, 100+R.random()*900, 40+R.random()*70), ("#a9c47a", "#d3dca0", "#9dbb78")[R.randrange(3)], .6)
    c.fill([(180, 40), (250, 40), (262, 156), (368, 334), (388, 520), (290, 694), (240, 880), (276, 1050), (162, 1050), (132, 900), (182, 706), (282, 524), (262, 354), (172, 186)], "#e9d3a0", .95)
    for _ in range(90):
        x, y = 40+R.random()*460, 70+R.random()*960
        for q in (-5, 0, 5): c.stroke([(x+q*.5, y), (x+q*1.4, y-9-R.random()*6)], 2.4, "#6f8450", a=1, b=0, wob=.3)
    for _ in range(26):
        x, y = 40+R.random()*460, 70+R.random()*960
        for q in range(5): c.fill(ell(x+math.cos(q*1.257)*4, y+math.sin(q*1.257)*3.4, 3), ("#d9775c", "#e6b04a", "#7d8fc0")[_ % 3], .9)
    g = c.image(2); im.paste(g, (0, 0), g)
    fb = a_scene.fireball(Wash); gem = Wash(60, 70, line=5, seed=3); gem.part([(30, 4, 1), (54, 30, 1), (30, 66, 1), (6, 30, 1)], "#5aa3b8", "#2f6d88", (8, 6)); halo = lambda n: trim(Image.open(f"{S}/b_{n}.png"))
    battle_layout(im, halo("hero"), halo("slime"), halo("bat"), fb, props(Wash), lambda i, x, y, w: a_scene.sh(i, x, y, w, "#6a6a48", .3), lambda i, x, y, t: T(i, t, x, y, 58, "#b23c2c", "B", "mm", 6, "#fff8e6"), gem=gem.image(2))
    # HUD: 종이 조각
    q = paper(330, 170, 2, "#fdf6e4", .15).convert("RGBA"); T(q, "Lv 12", 28, 46, 46, SEP, "B", "lm"); b = Wash(140, 18, line=4, ss=3); b.part(poly((2, 3), (138, 3), (138, 15), (2, 15)), PAP, None); b.fill(poly((3, 4), (102, 4), (102, 14), (3, 14)), "#c64a36"); g = b.image(2); q.paste(g, (24, 78), g); T(q, "처치 132", 28, 138, 32, "#7a6656", "D", "lm"); put(im, drop(q, 0, 5, 6, .3, "#5a3a20"), 190, 130)
    q = paper(236, 96, 4, "#fdf6e4", .12).convert("RGBA"); T(q, "03:24", 118, 48, 58, SEP, "B"); put(im, drop(q, 0, 5, 6, .3, "#5a3a20"), 540, 94)
    q = paper(96, 96, 7, "#fdf6e4", .12).convert("RGBA"); [ImageDraw.Draw(q).rectangle((x, 28, x+10, 68), fill=rgb(SEP)) for x in (32, 54)]; put(im, drop(q, 0, 5, 6, .3, "#5a3a20"), 996, 94)
    q = paper(380, 116, 8, "#f7e6b8", .12).convert("RGBA"); T(q, "이번 의뢰", 28, 36, 28, "#b23c2c", "D", "lm"); T(q, "초록 숲의 슬라임", 28, 78, 38, SEP, "B", "lm"); put(im, drop(q, 0, 5, 6, .3, "#5a3a20").rotate(-1.5, Image.BICUBIC, True), 862, 218)
    for k, n in enumerate(("icon_fireball", "icon_flame_ring", "icon_water_jet", None)):
        q = paper(108, 108, k, "#fdf6e4", .12).convert("RGBA")
        if n == "icon_fireball": put(q, fb, 54, 54, w=88)
        elif n: z = Wash(60, 60, line=4, seed=k); (z.part(ell(30, 30, 24, n=90), "#e2703a", None, inside=lambda v: v.fill(ell(30, 30, 13), PAP, wob=0)) if k == 1 else z.part([(30, 4, 1), (48, 32), (40, 52), (20, 52), (12, 32)], "#5aa3c4", "#2f6d98", (6, 4))); put(q, z.image(2), 54, 54, w=78)
        put(im, drop(q, 0, 5, 6, .3, "#5a3a20"), 345+k*130, 2060)
    im.save(f"{S}/b_battle.png"); return im
if __name__ == "__main__":
    for n, f, sd in (("hero", cel.hero, 0), ("slime", cel.slime, 0), ("bat", cel.bat, 0)):
        if not os.path.exists(f"{S}/b_{n}.png") or "art" in sys.argv: f(Wash).image(2).save(f"{S}/b_{n}.png")
    a = [f() for n, f in (("lobby", lobby), ("battle", battle)) if n in sys.argv[1:] or not {"lobby", "battle"} & set(sys.argv)]
    W = Image.new("RGB", (720*len(a), 1440)); [W.paste(i.resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, i in enumerate(a)]; W.save(f"{S}/s_b2.png")
