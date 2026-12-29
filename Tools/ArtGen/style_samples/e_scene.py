import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e_art import *; import a_scene; from a_scene import plate, star, rule, hall, battle_layout, props, portrait
IND, IND2, IV, IV2, GO, TX = "#2f3563", "#454d85", "#f8f0dd", "#dccfae", "#e3b557", "#33304e"
E = lambda n: trim(Image.open(f"{S}/{n}.png"))
def lobby():
    im = hall(); a = np.asarray(im, np.float32); yy, xx = np.mgrid[0:2160, 0:1080]; g = np.clip(1-np.hypot((xx-540)/620, (yy-760)/760), 0, 1)[..., None]; a = np.clip(a*(1+.10*g)+np.array([40, 26, 4])*g, 0, 255); im = Image.fromarray(a.astype(np.uint8))
    b = E("e_bust"); put(im, drop(b, 18, 10, 14, .28, "#2a1c30"), 520, 860, h=1500)
    for k, (x, y, w, r) in enumerate(((968, 560, 150, 0), (900, 330, 116, 8), (150, 520, 122, -8))): 
        L = Image.new("RGBA", (w*3, w*3)); d = ImageDraw.Draw(L); d.ellipse((w*.7, w*.7, w*2.3, w*2.3), fill=rgb(("#ffb45a", "#8fd4f4", "#c4ec8a")[k])+(150,)); L = L.filter(ImageFilter.GaussianBlur(w*.28)); put(im, L, x, y); put(im, E(f"e_orb{k}"), x, y, h=w, rot=r)
    # 위 막대
    put(im, drop(plate(1080, 124, IND, r=0), 0, 6, 8, .35), 540, 62); ImageDraw.Draw(im).line((0, 124, 1080, 124), fill=rgb(GO), width=5); T(im, "모험가 길드", 44, 62, 46, IV, "B", "lm"); put(im, Image.open(f"{OUT}/ui_gear.png"), 1016, 62, w=56)
    # 대사
    q = plate(900, 128, IV, GO, r=16, tex=.02); T(q, "어떤 의뢰부터 갈까?", 60, 66, 50, TX, "D", "lm"); star(q, 846, 66, 18, "#c08a34"); put(im, drop(q, 0, 8, 10, .35), 540, 1310)
    n = plate(230, 62, IND, r=10, tex=.02); T(n, "원소술사", 115, 31, 36, GO, "B"); put(im, drop(n, 0, 4, 4, .3), 230, 1244)
    # 의뢰 카드 세 장
    for k, (nm, pl, sp, x, bg, lv) in enumerate((("서리 거인", "서리 폐허", "e_golem", 880, "#a9c4d4", 3), ("붉은 박쥐", "황혼 늪", "a_bat", 200, "#d9a878", 2), ("슬라임 떼", "초록 숲", "a_slime", 540, "#b9cf8f", 1))):
        on = k == 2; w, h = (380, 520) if on else (310, 440); c = plate(w, h, IV, GO if on else IV2, r=16, tex=.03); pt = Image.new("RGB", (w-48, int(h*.5)), rgb(bg)); [star(pt, xx_, yy_, 9, mix(bg, "#ffffff", .3)) for yy_ in range(14, 280, 34) for xx_ in range(14+(yy_//34 % 2)*17, 400, 48)]
        put(pt, drop(E(sp), 12, 8, 0, .22, "#3a2a3a"), pt.width/2, pt.height*.54, h=pt.height*(.8 if sp != "a_bat" else .62)); c.paste(pt, (24, 24)); ImageDraw.Draw(c).rectangle((24, 24, w-25, 24+pt.height), outline=rgb(IND), width=4); y0 = 24+pt.height
        T(c, nm, w/2, y0+(62 if on else 52), 54 if on else 44, TX, "B"); T(c, pl, w/2, y0+(114 if on else 98), 34, "#8a7a6a"); [star(c, w/2-48+q*48, y0+(172 if on else 148), 20, "#d0503c" if q < lv else "#dccfae") for q in range(3)]
        if not on: a = np.asarray(c, np.float32).copy(); a[..., :3] *= .82; c = Image.fromarray(a.astype(np.uint8))
        put(im, drop(c, 0, 10, 12, .4).rotate((0, 4, -4)[(k+1) % 3] if not on else 0, Image.BICUBIC, True), x, 1640 if on else 1660)
    # 출발과 탭
    put(im, plate(1080, 230, IND, r=0), 540, 2046); d = ImageDraw.Draw(im); d.line((0, 1931, 1080, 1931), fill=rgb(GO), width=5)
    q = plate(470, 150, "#d0503c", "#f2a488", r=18, tex=.03); T(q, "의뢰 받기", 235, 74, 64, "#fff6e4", "B"); put(im, drop(q, 0, 8, 8, .45), 540, 1996)
    for x, t in ((150, "장비"), (930, "도감")): T(im, t, x, 2030, 52, "#c4c6e4", "B")
    im.save(f"{S}/e_lobby.png")
def ground():
    c = Cel(540, 1080, line=2.4, ss=3, seed=22, ink="#4f7a4a"); R = c.R; c.fill(poly((-10, -10), (550, -10), (550, 1090), (-10, 1090)), "#8dbb6e", wob=0)
    for _ in range(30):
        x, y, r = R.random()*540, R.random()*1080, 36+R.random()*70; c.fill([(x+math.cos(a/9*6.283)*r*(.75+.5*R.random()), y+math.sin(a/9*6.283)*r*.6*(.75+.5*R.random())) for a in range(9)], "#a3cd7c" if R.random() < .6 else "#7cab64", .85)
    for _ in range(34):                              # 옛길의 포석
        x, y = 270+math.sin(_*.42)*90+R.uniform(-50, 50), _*33-10; c.part([(x-26+R.uniform(-5, 5), y-9, 1), (x-4, y-14), (x+24, y-9, 1), (x+27, y+8, 1), (x, y+13), (x-25, y+9, 1)], "#cbc3a8", "#a69e8a", (3, 5), w=2.4)
        if R.random() < .7: x += R.choice((-58, 56)); c.part([(x-20, y-3, 1), (x, y-10), (x+20, y-2, 1), (x+18, y+10, 1), (x-18, y+11, 1)], "#bdb69e", "#989180", (3, 4), w=2.4)
    for _ in range(110): x, y = R.random()*540, R.random()*1080; [c.stroke([(x+d*.5, y), (x+d*1.4, y-10-R.random()*6)], 3, "#5f8f52", a=1, b=0, wob=0) for d in (-5, 0, 5)]
    for _ in range(24): x, y = R.random()*540, R.random()*1080; [c.fill(ell(x+math.cos(q*1.257)*4, y+math.sin(q*1.257)*3.4, 3), ("#fffaf0", "#f3cb5a", "#b9a4e4")[_ % 3], wob=0) for q in range(5)]; c.fill(ell(x, y, 2.2), "#d98f2e", wob=0)
    return c.image(2)
def crown(sd=1):
    c = Cel(420, 380, line=5, seed=sd); 
    def leaf(x, y, r, n): return [(x+math.cos(k/(2*n)*6.283+.2)*r*(1 if k % 2 else .86), y+math.sin(k/(2*n)*6.283+.2)*r*.9*(1 if k % 2 else .86))+(() if k % 2 else (1,)) for k in range(2*n)]
    for x, y, r in ((130, 236, 104), (292, 240, 104), (210, 150, 126)): c.part(leaf(x, y, r, 14), "#5f9e5c", "#3f7a55", (18, 26), lambda k, x=x, y=y, r=r: ([k.fill(leaf(x-r*.34+q*r*.3, y-r*.4+q*r*.16, r*.26, 7), "#86c26c") for q in (0, 1)], [k.stroke([(x+u-10, y+v), (x+u, y+v+9), (x+u+10, y+v)], 4, "#2f5f4a") for u, v in ((10, 24), (-34, 40), (40, 0), (-4, 62))]))
    return c.image(2)
def battle():
    im = ground().convert("RGB"); fx = Cel(200, 200, line=4, ink="#6b2a1e"); fx.part([(100+math.cos(k*math.pi/6)*(92 if k % 2 == 0 else 52), 100+math.sin(k*math.pi/6)*(92 if k % 2 == 0 else 52)) for k in range(12)], "#ff9a4c", None, (0, 0), lambda k: (k.fill(ell(100, 100, 48), "#ffdc84"), k.fill(ell(100, 100, 27), "#fffbe6"))); fx = fx.image(1)
    gem = Cel(60, 70, line=5); gem.part([(30, 4, 1), (54, 30, 1), (30, 66, 1), (6, 30, 1)], "#8a78e0", "#5a48b4", (8, 6), lambda k: k.fill([(30, 8, 1), (30, 34, 1), (10, 30, 1)], "#dcd4ff"))
    battle_layout(im, E("e_sd"), E("a_slime"), E("a_bat"), a_scene.fireball(), props(), a_scene.sh, lambda i, x, y, t: T(i, t, x, y, 58, "#fff6dc", "B", "mm", 6, IND), hw=142, gem=gem.image(2), hit=fx, extra=[(720, 1600, 250, E("e_golem"))])
    for k, a in enumerate((-2.5, -.35, 1.75)): x, y = 540+math.cos(a)*150, 1000+math.sin(a)*120; put(im, E(f"e_orb{k}"), x, y, h=70)
    for x, y, w, r in ((60, 40, 420, 0), (1060, 1240, 380, 20), (1010, 2010, 460, -10), (20, 1700, 400, 12)): put(im, drop(E("e_crown"), 14, 34, 10, .3, "#24402e"), x, y, w=w, rot=r)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 1080, 34), fill=rgb(IND)); d.rectangle((0, 5, 640, 28), fill=rgb("#8a78e0")); d.rectangle((0, 5, 640, 12), fill=rgb("#c4b8ff"))
    q = plate(340, 176, IND, GO, r=16); T(q, "Lv 12", 32, 50, 46, GO, "B", "lm"); z = ImageDraw.Draw(q); z.rounded_rectangle((30, 88, 310, 118), 15, fill=rgb("#1f2346")); z.rounded_rectangle((30, 88, 240, 118), 15, fill=rgb("#d0503c")); T(q, "처치 132", 32, 146, 32, "#d6d6ee", "D", "lm"); put(im, drop(q, 0, 6, 6, .35), 194, 148)
    q = plate(240, 100, IV, GO, r=16); T(q, "03:24", 120, 50, 58, TX, "B"); put(im, drop(q, 0, 6, 6, .35), 540, 110); q = plate(100, 100, IND, GO, r=16); [ImageDraw.Draw(q).rectangle((x, 32, x+9, 68), fill=rgb(IV)) for x in (35, 56)]; put(im, drop(q, 0, 6, 6, .35), 1000, 110)
    q = plate(370, 116, IV, IV2, r=12, tex=.03); T(q, "받은 의뢰", 28, 38, 28, "#a9762f", "D", "lm"); T(q, "슬라임 떼", 28, 78, 40, TX, "B", "lm"); put(im, drop(q, 0, 6, 6, .35), 870, 236)
    for k in range(4):
        q = plate(108, 108, IV if k < 3 else IND2, GO if k < 3 else IND, r=16, tex=.02)
        if k < 3: put(q, E(f"e_orb{k}"), 54, 54, h=74)
        put(im, drop(q, 0, 5, 5, .35), 342+k*132, 2060)
    im.save(f"{S}/e_battle.png")
if __name__ == "__main__":
    crown().save(f"{S}/e_crown.png"); [f() for n, f in (("lobby", lobby), ("battle", battle)) if n in sys.argv[1:] or len(sys.argv) < 2]
    W = Image.new("RGB", (1440, 1440)); [W.paste(Image.open(f"{S}/e_{n}.png").convert("RGB").resize((720, 1440), Image.LANCZOS), (720*k, 0)) for k, n in enumerate(("lobby", "battle"))]; W.save(f"{S}/s_e2.png")
