"""정예 몬스터(숲의 주인에게 뿔을 물려받은 권속)와 보물상자. 몸은 다른 몬스터와 같은 어두운 그림자이고, 금빛은 뿔 끝과 눈에만 쓴다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
import chars; from grass4 import blade, orb, GOLD, L_
OUT = "C:/AI/out/fog4"; os.makedirs(OUT, exist_ok=True); ink.OUT = fog.OUT = OUT
EY = "#ffcf57"; GL = ("#a8641c", "#e39a34", "#ffcf62", "#fff0b4", "#fffbe8")
def horns(w, h, X, Y, k, spread=1.0, ss=3):              # 금빛 끝을 가진 뿔
    c = Fog(w, h, seed=12, ss=ss, wob=.6)
    for s in (-1, 1):
        chars.antlers(c, X, Y, s, k, DK, 0)
        for x, y, r in ((176, -204, 9), (50, -164, 7), (234, -98, 7.5), (146, -194, 7), (214, -208, 7), (66, -160, 5)): orb(c, X+s*x*k, Y+y*k, r*max(k, .55), GL[1:4])
    return c.image(2)
def with_eyes(fn, *a):                                   # 같은 그림을 금빛 눈으로
    e = chars.EYE; chars.EYE = EY
    try: return fn(*a)
    finally: chars.EYE = e
def merge(body, hornimg, dx, dy, W, H, bx, by):
    im = Image.new("RGBA", (W, H)); im.alpha_composite(hornimg, (dx, dy)) if dx >= 0 and dy >= 0 else None; im.alpha_composite(body, (bx, by)); return im
def slime(f): b = with_eyes(chars.slime, 0, f); q = (0, 14, 0)[f]; h = horns(460, 300, 230, 238, .78); return square(merge(b, h, 0, 60+q, 920, 1000, 140, 420), 384, 460, 948, .40)
def moth(f): b = with_eyes(chars.moth, f); h = horns(420, 330, 210, 250, .74); return square(merge(b, h, 0, 40, 840, 960, 0, 340), 384, 420, 780, .43, .74)
def golem(f): b = with_eyes(chars.golem, f); h = horns(460, 360, 230, 280, 1.0); return square(merge(b, h, 0, 0, 920, 1280, 40, 380), 448, 464, 1220, .335)
def ring():
    """정예 발밑의 금빛 잎 고리 (위에서 비스듬히 본 모습은 코드가 눌러서 만든다)"""
    k = Fog(384, 384, seed=40, ss=2, wob=.5); n = 20
    from grass4 import P
    for i in range(n): blade(k, *P(192, 192, 148, i*18), i*18+70, (74, 52)[i % 2], 11, 26, GL, n=4)
    k.rim(ell(192, 192, 148), 9, GL[2], 1); k.rim(ell(192, 192, 148), 4, GL[4], 1); return k
WD = ("#2b3034", "#4a4136", "#6d5a43", "#94795a")
def chest(open_):
    """이끼 낀 나무 상자. 금빛 테와 틈새의 빛이 멀리서도 보인다"""
    k = Fog(384, 352, seed=41, ss=3, wob=.8)
    def box(y0, y1): k.fill([(62, y0, 1), (322, y0, 1), (312, y1, 1), (72, y1, 1)], WD[0]); k.fill([(72, y0+6, 1), (312, y0+6, 1), (303, y1-9, 1), (81, y1-9, 1)], WD[1]); [k.fill([(76, y, 1), (308, y, 1), (307, y+20, 1), (77, y+20, 1)], WD[2]) for y in range(int(y0)+12, int(y1)-26, 30)]
    def band(p, w): k.stroke(p, w+7, WD[0], a=1, b=1, wob=0); k.stroke(p, w, GL[1], a=1, b=1, wob=0); k.stroke([(x-w*.18, y) for x, y in p], w*.36, GL[3], a=1, b=1, wob=0)
    if open_:
        for r, a in ((168, .16), (128, .24), (92, .4)): k.fill(ell(192, 150, r, r*.86), GL[2], a)
        k.fill([(58, 172, 1), (74, 74), (112, 40), (192, 30), (272, 40), (310, 74), (326, 172, 1)], WD[0]); k.fill([(74, 166, 1), (90, 84), (122, 56), (192, 48), (262, 56), (294, 84), (310, 166, 1)], WD[1]); k.fill([(90, 166, 1), (102, 100), (132, 74), (192, 66), (252, 74), (282, 100), (294, 166, 1)], "#33291f")
        k.fill([(76, 172, 1), (112, 120), (192, 96), (272, 120), (308, 172, 1), (192, 196)], GL[2]); k.fill([(104, 174, 1), (138, 138), (192, 122), (246, 138), (280, 174, 1), (192, 190)], GL[3]); k.fill([(136, 176, 1), (162, 154), (192, 146), (222, 154), (248, 176, 1), (192, 184)], GL[4])
        [k.fill(tf([(0, -r, 1), (r*.26, -r*.26), (r, 0, 1), (r*.26, r*.26), (0, r, 1), (-r*.26, r*.26), (-r, 0, 1), (-r*.26, -r*.26)], x, y), GL[4]) for x, y, r in ((116, 62, 20), (268, 84, 15), (196, 24, 17), (318, 38, 12), (64, 40, 11))]
        band([(104, 160), (110, 96), (136, 62)], 15); band([(280, 160), (274, 96), (248, 62)], 15); box(174, 318); band([(110, 176), (116, 312)], 17); band([(274, 176), (268, 312)], 17); band([(60, 178), (324, 178)], 15); k.fill(ell(192, 196, 24, 25), WD[0]); k.fill(ell(192, 196, 18, 19), GL[1]); k.fill(ell(189, 193, 12, 13), GL[2])
    else:
        k.fill([(56, 176, 1), (62, 118), (96, 82), (192, 70), (288, 82), (322, 118), (328, 176, 1)], WD[0]); k.fill([(68, 170, 1), (74, 124), (104, 94), (192, 82), (280, 94), (310, 124), (316, 170, 1)], WD[1]); k.fill([(78, 150, 1), (86, 126), (112, 106), (192, 96), (272, 106), (298, 126), (306, 150, 1), (192, 144)], WD[2]); k.fill([(94, 124), (130, 108), (192, 102), (214, 104), (150, 114), (110, 130)], WD[3])
        box(178, 318); k.fill([(60, 172, 1), (324, 172, 1), (322, 184, 1), (62, 184, 1)], GL[3]); band([(108, 168), (112, 112), (124, 90)], 17); band([(276, 168), (272, 112), (260, 90)], 17); band([(110, 188), (116, 312)], 17); band([(274, 188), (268, 312)], 17)
        k.fill([(158, 152, 1), (226, 152, 1), (228, 208), (192, 230), (156, 208)], WD[0]); k.fill([(166, 160, 1), (218, 160, 1), (220, 204), (192, 220), (164, 204)], GL[1]); k.fill([(171, 164, 1), (208, 164, 1), (206, 190), (178, 200)], GL[2]); k.fill(ell(192, 184, 8), WD[0]); k.fill([(188, 186, 1), (196, 186, 1), (199, 206, 1), (185, 206, 1)], WD[0])
    for x, y, a in ((70, 318, -60), (84, 320, -96), (98, 322, -120), (300, 320, -70), (314, 318, -104), (288, 322, -46)): blade(k, x, y+4, a, 30, 6, 16, n=4)
    shroom(k, 330, 326, .9); shroom(k, 346, 328, .62); return k
ITEMS = {**{f"elite_slime_{f}": (lambda f=f: slime(f)) for f in range(3)}, **{f"elite_moth_{f}": (lambda f=f: moth(f)) for f in range(3)}, **{f"elite_golem_{f}": (lambda f=f: golem(f)) for f in range(3)}, "elite_ring": ring, "chest": lambda: chest(False), "chest_open": lambda: chest(True)}
def job(n):
    r = ITEMS[n](); r.save(f"{OUT}/{n}.png") if isinstance(r, Image.Image) else r.save(n)
if __name__ == "__main__": fog.run(ITEMS, "elite4", 300, 6, "#c3d6c2", n=6)
