"""로비 배경 세 장(초록 숲·황혼 늪·서리 폐허)과 장비 화면 뒤 배경. 안개 속에 숲의 주인이 서 있다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fog import *
W, HH = 512, 1024; GY = 834                              # 주인공이 서는 땅 높이 (그림 높이의 0.815)
def lerp3(cols):
    yy = np.mgrid[0:HH*2, 0:W*2][0]/(HH*2); A, B, C_ = (np.array(rgb(q)) for q in cols); t = yy[..., None]; return Image.fromarray(np.where(t < .5, A+(B-A)*np.clip(t*2, 0, 1), B+(C_-B)*np.clip(t*2-1, 0, 1)).astype(np.uint8))
def glow(im, x, y, r, col, k):
    x0, y0, x1, y1 = max(0, int(x-r)), max(0, int(y-r)), min(im.width, int(x+r)), min(im.height, int(y+r)); a = np.asarray(im.crop((x0, y0, x1, y1)), np.float32); yy, xx = np.mgrid[y0:y1, x0:x1]; g = (np.clip(1-np.hypot(xx-x, yy-y)/r, 0, 1)**2*k)[..., None]; im.paste(Image.fromarray(np.clip(a*(1-g)+np.array(rgb(col))*g, 0, 255).astype(np.uint8)), (x0, y0))
def mist(im, y0, y1, col, k, seed=0):
    a = np.asarray(im, np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; t = np.clip(1-np.abs((yy-(y0+y1)/2)/((y1-y0)/2)), 0, 1); t = t*t*(3-2*t)*np.clip(.72+noise(xx/260+seed, yy/80)*.5, 0, 1)*k; return Image.fromarray((a*(1-t[..., None])+np.array(rgb(col))*t[..., None]).astype(np.uint8))
def lay(im, c, col=None, blur=0):
    q = c.image(2)
    if col: m = q.getchannel("A"); im.paste(Image.new("RGB", im.size, rgb(col)), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)) if blur else m)
    else: im.paste(q, (0, 0), q)
def cv(seed): return Fog(W, HH, seed=seed, ss=2)
def tree(c, x, w, col, R, n=4, base=HH, top=-20):
    c.fill([(x-w*.5, base, 1), (x-w*.34, base*.7), (x-w*.26, base*.35), (x-w*.3, top, 1), (x+w*.3, top, 1), (x+w*.24, base*.35), (x+w*.36, base*.7), (x+w*.6, base, 1)], col)
    for k in range(n): s = 1 if k % 2 else -1; y = R.uniform(150, 560); L = R.uniform(1.6, 3.2)*w+30; c.br([(x, y+20), (x+s*L*.4, y-10), (x+s*L*.75, y-14), (x+s*L, y-46)], w*.26+2, 1.6, col); c.br([(x+s*L*.5, y-10), (x+s*L*.62, y-44)], w*.12+1.4, 1.2, col)
def beast(im, col, k, w, y, x=None):                      # 안개에 잠긴 숲의 주인. 눈만 또렷하다
    b = Image.open(OUT+"/beast_big.png"); a = np.asarray(b, np.float32).copy(); e = a[..., :3].min(-1, keepdims=True) > 200; a[..., :3] = np.where(e, a[..., :3], a[..., :3]*(1-k)+np.array(rgb(col))*k); a = np.concatenate([a[..., :3]*a[..., 3:]/255, a[..., 3:]], -1).astype(np.uint8)
    q = Image.fromarray(a, "RGBa").resize((w, round(w*b.height/b.width)), Image.LANCZOS).convert("RGBA"); x = x or W; im.paste(q, (round(x-w/2), round(y-q.height)), q); return [(x+s*45/640*w, y-q.height+q.height*320/724) for s in (-1, 1)]
def turf(c, R, col, x0=-20, x1=W+20, seed=0, tall=34, num=200):   # 주인공이 서는 검은 땅
    G0 = [(-20, GY-22), (70, GY-36), (160, GY-10), (256, GY), (350, GY-10), (442, GY-38), (532, GY-24), (532, HH+20, 1), (-20, HH+20, 1)]; c.fill(G0, col); top = curve(G0[:7], step=2)
    for _ in range(num): x, y = top[R.randrange(len(top))]; k = .55 if 190 < x < 330 else 1; h = R.uniform(10, tall)*k; c.br([(x, y+6), (x+R.uniform(-4, 4), y-h*.6), (x+R.uniform(-13, 13), y-h)], 4, 1, col)
def fire(im, L, col="#ffd98a"): d = ImageDraw.Draw(im); [(glow(im, x, y, r*5, col, .9), d.ellipse((x-r, y-r, x+r, y+r), fill=rgb("#fff6d0"))) for x, y, r in L]
def trees(im, rows, fogc, R):
    for i, (col, xs, w, blur, my, mk, n) in enumerate(rows): c = cv(20+i); [tree(c, x+R.uniform(-7, 7), w*R.uniform(.8, 1.25), col, R, n) for x in xs]; lay(im, c, col, blur); im = mist(im, my-600, my+600, fogc, mk, i*3)
    return im
def forest():
    im = lerp3(("#bcd6cf", "#f7f3dc", "#a5c2b7")); glow(im, W, 780, 740, "#fffbe6", .95); R = random.Random(4); im = trees(im, [("#cddcd0", range(10, 512, 41), 12, 3, 1240, .7, 4), ("#aac5bb", (20, 92, 160, 360, 430, 494), 18, 2, 1300, .75, 4)], "#eef2df", R)
    E = beast(im, "#bfd6cb", .46, 920, 1748); im = mist(im, 1270, 1990, "#eef2df", .92, 5); [glow(im, x, y, 74, "#fffbe6", .35) for x, y in E]
    im = trees(im, [("#5d7f79", (50, 472), 32, 0, 1560, .6, 0)], "#eef2df", R); c = cv(9); [tree(c, x, w, DK, R, 0) for x, w in ((-6, 88), (522, 80))]
    [c.br(p, a, 1.6) for p, a in (([(10, 330), (60, 298), (116, 292), (164, 256)], 22), ([(94, 294), (124, 314), (146, 312)], 8), ([(68, 296), (90, 266), (94, 242)], 8), ([(504, 402), (456, 376), (408, 378), (372, 354)], 20), ([(446, 377), (426, 348), (424, 328)], 8), ([(418, 377), (396, 398)], 7), ([(8, 560), (44, 536), (74, 540)], 16), ([(508, 630), (476, 602), (450, 602)], 14))]
    turf(c, R, DK); [shroom(c, x, y, k) for x, y, k in ((100, GY-20, 1.2), (122, GY-14, .8), (408, GY-22, 1.0))]; lay(im, c); glow(im, W, GY*2-250, 320, "#ffe9b8", .5); fire(im, ((240, 1280, 5), (312, 1420, 4), (752, 1310, 5), (820, 1450, 4), (664, 1190, 3), (180, 1510, 4), (400, 1230, 3))); return im
def swamp():
    im = lerp3(("#d9b7a0", "#fbe9c6", "#cfae8c")); glow(im, W, 700, 700, "#fff6dc", .95); R = random.Random(8); d = cv(3); d.fill(ell(256, 300, 92), "#fff6df"); lay(im, d)
    im = trees(im, [("#e2c7aa", (14, 70, 120, 170, 330, 384, 440, 500), 11, 3, 1240, .7, 5), ("#c9a88a", (34, 108, 404, 482), 17, 2, 1300, .7, 5)], "#fbeccf", R); E = beast(im, "#d8b698", .46, 900, 1640); im = mist(im, 1230, 1900, "#fbeccf", .9, 5); [glow(im, x, y, 74, "#fffbe6", .4) for x, y in E]
    c = cv(6); c.fill(poly((-10, 770), (522, 770), (522, 1034), (-10, 1034)), "#e9cfa9"); lay(im, c); a = np.asarray(im, np.float32).copy(); yy, xx = np.mgrid[1540:1720, 0:W*2]; k = np.clip((yy-1540)/180, 0, 1)[..., None]*.55; src = a[1539-(yy-1540)*2, np.clip(xx+(np.sin(yy/7)*3).astype(int), 0, W*2-1)]; a[1540:1720] = src*(1-k)*.92+np.array(rgb("#e9cfa9"))*(1-(1-k)*.92); im = Image.fromarray(a.clip(0, 255).astype(np.uint8))   # 물에 비친 모습
    c = cv(7); [c.stroke([(x, y), (x+l/2, y-1), (x+l, y)], 3, "#fff6e0", a=.1) for x, y, l in ((60, 782, 90), (210, 796, 120), (340, 780, 110), (110, 812, 80), (300, 818, 100))]; lay(im, c); B = "#4a3b3a"
    c = cv(9); [tree(c, x, w, B, R, 0) for x, w in ((-4, 74), (520, 70))]; [c.br(p, a, 1.6, B) for p, a in (([(6, 300), (52, 316), (96, 300), (150, 316), (176, 346)], 20), ([(92, 301), (112, 270), (140, 262)], 8), ([(48, 315), (64, 344), (60, 376)], 8), ([(506, 420), (462, 436), (420, 424), (372, 446)], 18), ([(428, 425), (410, 398), (384, 392)], 8), ([(462, 435), (452, 466), (462, 486)], 7), ([(8, 590), (40, 604), (70, 594)], 14))]
    [c.br([(x, y), (x+3, y+l*.5), (x-2, y+l)], 5, 1.5, "#6f6a4a") for x, y, l in ((70, 314, 60), (120, 306, 46), (150, 318, 70), (440, 430, 66), (398, 436, 44))]; turf(c, R, DK, tall=40)
    for x, x1, y1 in ((66, 50, 664), (92, 100, 634), (118, 138, 690), (398, 384, 668), (430, 440, 628), (456, 478, 676)): c.br([(x, GY-20), ((x+x1)/2, (GY+y1)/2), (x1, y1)], 7, 4); c.fill(tf([(-8, -28), (0, -38), (8, -28), (8, 20), (0, 28), (-8, 20)], x1, y1, (x1-x)*.3), "#8a4c3c")
    lay(im, c); glow(im, W, GY*2-250, 320, "#fff0c8", .45); fire(im, ((250, 1300, 5), (330, 1450, 4), (770, 1340, 5), (700, 1210, 3), (190, 1490, 4), (840, 1420, 4)), "#ffc27a"); return im
def frost():
    im = lerp3(("#a9c3d6", "#eef3ee", "#a3bccb")); glow(im, W, 760, 740, "#ffffff", .9); R = random.Random(12); FC = "#eaf2f3"
    def pillar(c, x, w, y0, col, br=0):                    # 무너진 돌기둥
        c.fill([(x-w*.5, HH, 1), (x-w*.42, y0+14, 1), (x+w*.42, y0+14, 1), (x+w*.5, HH, 1)], col); br or c.fill(poly((x-w*.72, y0-14), (x+w*.72, y0-14), (x+w*.6, y0+18), (x-w*.6, y0+18)), col)
        if br: c.fill([(x-w*.42, y0+20, 1), (x-w*.40, y0-10, 1), (x-w*.12, y0-34, 1), (x+w*.06, y0-6, 1), (x+w*.24, y0-20, 1), (x+w*.42, y0+20, 1)], col)
    for i, (col, L, bl, my, mk) in enumerate((("#cbdae1", ((40, 26, 250, 0), (104, 26, 250, 0), (168, 26, 250, 0), (344, 26, 250, 0), (408, 26, 330, 1), (472, 26, 250, 0)), 3, 1240, .75), ("#abc1ce", ((20, 40, 330, 1), (124, 40, 210, 0), (398, 40, 210, 0), (494, 40, 400, 1)), 2, 1300, .72))):
        c = cv(30+i); [pillar(c, x, w, y, col, b) for x, w, y, b in L]; i == 0 and c.fill(poly((14, 226), (206, 226), (206, 244), (14, 244)), col); i and c.fill(poly((92, 176), (430, 176), (424, 202), (98, 202)), col); lay(im, c, col, bl); im = mist(im, my-600, my+600, FC, mk, i*3)
    E = beast(im, "#b7ccd8", .46, 900, 1744); c = cv(5); im = mist(im, 1260, 1980, FC, .9, 5); [glow(im, x, y, 74, "#ffffff", .4) for x, y in E]
    B = "#3a4c5a"; c = cv(9); pillar(c, 14, 92, 300, B, 1); pillar(c, 498, 88, 470, B, 1); c.fill([(-12, 330), (-12, 262), (14, 254), (40, 272), (58, 316), (42, 330), (22, 320), (4, 334)], "#f2f7f7"); c.fill([(452, 490), (462, 446), (488, 428), (530, 440), (530, 500), (508, 486), (484, 500), (466, 486)], "#f2f7f7")
    [c.br(p, a, 1.6, B) for p, a in (([(40, 560), (84, 528), (130, 524), (166, 496)], 15), ([(104, 526), (128, 546), (148, 544)], 6), ([(76, 532), (92, 504)], 6))]
    turf(c, R, DK, tall=20, num=110); S0 = [(-20, GY-30), (60, GY-48), (150, GY-22), (256, GY-6), (356, GY-20), (446, GY-50), (532, GY-34), (532, GY-14), (446, GY-24), (360, GY-2), (256, GY+10), (150, GY-2), (64, GY-22), (-20, GY-8)]; c.fill(S0, "#f2f7f7"); [c.fill([(x-w, y+4), (x-w*.5, y-h), (x+w*.4, y-h*.9), (x+w, y+4), (x, y+9)], "#f2f7f7") for x, y, w, h in ((96, GY-30, 40, 24), (420, GY-32, 46, 28))]
    for x, y, h, w in ((432, GY-38, 70, 20), (456, GY-34, 46, 15), (72, GY-34, 52, 16)): c.fill([(x-w*.5, y, 1), (x-w*.6, y-h*.6, 1), (x, y-h, 1), (x+w*.6, y-h*.6, 1), (x+w*.5, y, 1)], "#9cc8da"); c.fill([(x-w*.5, y, 1), (x-w*.6, y-h*.6, 1), (x, y-h, 1), (x-w*.1, y, 1)], "#dff2f6")
    lay(im, c); glow(im, W, GY*2-250, 320, "#fff3d2", .4); d = ImageDraw.Draw(im); [d.ellipse((x-r, y-r, x+r, y+r), fill="#ffffff") for x, y, r in [(R.uniform(80, 940), R.uniform(200, 1500), R.uniform(1.5, 5)) for _ in range(70)]]; return im
def room():
    im = lerp3(("#a9c6be", "#dce7d4", "#8fb0a6")); glow(im, W, 700, 760, "#f6f6e0", .8); R = random.Random(6); im = trees(im, [("#bfd3c7", range(6, 512, 52), 13, 3, 1200, .7, 4), ("#9cbab0", (28, 118, 400, 486), 20, 2, 1300, .7, 3)], "#e6eeda", R)
    c = cv(9); [tree(c, x, w, "#4c6d68", R, 0) for x, w in ((-2, 70), (516, 64))]; lay(im, c); im = mist(im, 900, 2300, "#c9dccd", .7, 2); return im.resize((576, 1152), Image.LANCZOS).crop((0, 72, 576, 1080))
IT = {"scene_forest": forest, "scene_swamp": swamp, "scene_frost": frost, "lobby_back": room}
def job(n): IT[n]().convert("RGB").save(f"{OUT}/{n}.png")
if __name__ == "__main__":
    if not os.path.exists(OUT+"/beast_big.png") or "big" in sys.argv: import chars; chars.boss_raw().save(OUT+"/beast_big.png")
    run(IT, "x", 100, 4); S = Image.new("RGB", (2080, 1040)); wz = Image.open(OUT+"/hero_fire.png").resize((250, 250), Image.LANCZOS)
    for k, n in enumerate(IT):
        i = Image.open(f"{OUT}/{n}.png"); i = i.resize((520, int(i.height*520/i.width)))
        if k < 3: i.paste(wz, (135, round(GY/HH*1040-250*.945)), wz)
        S.paste(i, (k*520, 0))
    S.save(OUT+"/s_scene.png")
