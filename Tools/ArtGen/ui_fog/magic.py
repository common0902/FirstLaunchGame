"""스킬 이펙트와 줍는 물건. 이 화풍에서 선명한 색은 여기에만 쓴다: 짙은 색 - 본색 - 밝은 색 - 크림색 심지, 외곽선 없음"""
import sys, os, importlib.util; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
_s = importlib.util.spec_from_file_location("fx4", os.path.join(H, "..", "ui_v4", "fx.py")); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
GD = "#2f5a41"                                          # 식물의 가장 짙은 색
class P_(Fog):
    def __init__(s, w, h, line=3, **k): k.setdefault("ink", GD); super().__init__(w, h, line=line, **k)
    def hatch(s, *a, **k): pass
    def edge(s, sh, w=None, col=None, thin=.55, wob=None):   # 색을 정해 준 테두리만 남긴다
        if col and rgb(col) not in (rgb(DK), rgb(GD)): s.rim(sh, w, col, thin)
F_ = ("#b8431c", "#e0602a", "#f58a34", "#ffc85a", "#fff6d4"); B_ = ("#2447a8", "#3a6fdc", "#5a9df4", "#a6dcff", "#f3fcff"); W_ = ("#1f6484", "#2f86a8", "#46aac6", "#9fdfe8", "#f3ffff")
G1, G2, G3 = "#5f9a48", "#3f7446", "#a9cf68"; THN, THN2 = "#f1ecd2", "#cfc9a6"
X.Canvas = P_; X.INK = GD; X.FIRE, X.BLUE, X.WATER = F_, B_, W_; X.GRASS = (GD, G2, G1, G3, "#f4f8d4"); X.G, X.G2, X.GH = G1, G2, G3; X.BONE, X.BONE2 = THN, THN2; X.WOOD, X.WOOD2 = "#8a6a50", "#66503f"
X.leaf.__defaults__ = (G1, G2, 7, G3); X.thorn.__defaults__ = (6, THN, THN2)
pt, flames, cres, W = X.pt, X.flames, X.cres, "#ffffff"
def fireball(c=F_):
    k = Fog(256, 256, seed=2, ss=4, ink=c[0]); k.part([(8, 132, 1), (66, 106), (48, 88, 1), (112, 92), (160, 72), (210, 74), (244, 100), (250, 130), (240, 162), (206, 184), (160, 184), (108, 166), (62, 176, 1), (82, 154)], c[1]); k.fill([(84, 130, 1), (134, 112), (166, 90), (206, 90), (234, 112), (238, 132), (230, 156), (204, 170), (166, 168), (130, 150)], c[3]); k.fill(ell(204, 130, 25, 27), c[4])
    [k.fill(ell(x, y, r), c[2]) for x, y, r in ((40, 74, 5), (28, 160, 4), (92, 70, 4), (96, 194, 5))]; return k
def flame_ring(c):
    k = Fog(512, 512, seed=3, ss=2, ink=c[0]); r = 158; k.part(flames(256, 256, r+26, 246, 17, 22, 3), c[1]); k.fill(flames(256, 256, r+16, 222, 17, 18, 3), c[2]); k.fill(flames(256, 256, r+8, 198, 19, 14, 5), c[3]); k.fill(ell(256, 256, r+9), c[4]); k.cut(flames(256, 256, r-7, r+3, 24, 6, 9), wob=0); return k
def pillar(c):
    k = Fog(512, 512, seed=4, ss=2, ink=c[0]); k.part(flames(256, 258, 134, 246, 15, 26, 7), c[1]); k.fill(flames(256, 258, 114, 214, 15, 24, 8, phase=9), c[2]); k.fill(flames(256, 258, 80, 166, 12, 22, 9), c[3]); k.fill(flames(256, 258, 48, 112, 10, 18, 14), c[4])
    [k.fill(ell(*pt(256, 258, r, a), q), c[2]) for a, r, q in ((20, 236, 6), (75, 228, 5), (140, 238, 6), (205, 230, 4), (262, 240, 6), (318, 232, 5))]; return k
def meteor(c, hot):
    k = Fog(384, 384, seed=6, ss=2, ink=c[0]); b = [(98, 288), (90, 226), (112, 176), (104, 112, 1), (138, 156), (150, 60, 1), (176, 134), (208, 12, 1), (218, 132), (250, 66, 1), (250, 158), (290, 108, 1), (282, 184), (300, 240), (292, 300), (258, 350), (194, 366), (130, 346)]; o = np.array([196, 330])
    k.part(b, c[1]); k.fill(tf(b, 0, 0, 0, .82, o), c[2]); k.fill(tf(b, 0, 0, 0, .62, o), c[3]); k.part([(140, 262), (172, 230), (226, 232), (262, 268), (258, 320), (222, 350), (166, 348), (132, 308)], DK, None, inside=lambda q: (q.fill([(128, 300), (160, 330), (220, 338), (270, 300), (270, 370), (130, 370)], DK2), [q.stroke(z, 7, hot, a=.3, b=.2) for z in ([(150, 262), (178, 280), (196, 268), (226, 288)], [(178, 280), (172, 314), (190, 336)], [(226, 288), (240, 312)])])); [k.fill(ell(x, 276, 9, 10), EYE) for x in ()]
    [k.fill(ell(x, y, r), c[3]) for x, y, r in ((82, 150, 6), (312, 168, 7), (128, 92, 5), (278, 74, 5))]; return k
def burst():
    k = Fog(384, 384, seed=7, ss=2); L = lambda r, q, o: [(192+math.cos(a/11*math.pi+o)*r*(1 if a % 2 else q), 192+math.sin(a/11*math.pi+o)*r*(1 if a % 2 else q)) for a in range(22)]
    k.fill(L(186, .62, .2), W, .55); k.fill(L(140, .66, .4), W, .75); k.fill(ell(192, 192, 62), W); [k.fill(ell(*pt(192, 192, r, a), q), W, .8) for a, r, q in ((12, 176, 7), (60, 182, 5), (118, 174, 8), (170, 182, 5), (224, 178, 7), (290, 182, 6), (336, 170, 5))]; return k
def slash(): k = Fog(512, 512, seed=8, ss=2); k.fill(cres(292, 256, 204, 240, 104), W, .45); k.fill(cres(292, 256, 204, 236, 74), W, .7); k.fill(cres(292, 256, 202, 226, 34), W); return k
def sword_wave(): k = Fog(192, 384, seed=9); k.fill(cres(46, 192, 140, 182, 84), W, .5); k.fill(cres(46, 192, 140, 178, 58), W, .75); k.fill(cres(46, 192, 138, 168, 26), W); return k
def droplet(): c = W_; k = Fog(128, 128, seed=10, ss=4); k.part([(4, 64, 1), (46, 48), (84, 32), (114, 44), (124, 66), (112, 88), (82, 96), (44, 80)], c[2], c[1], (2, 14), lambda q: (q.fill([(56, 60), (78, 46), (100, 46), (86, 54), (70, 66)], c[4]), q.fill(ell(110, 60, 4), c[4])), grain=.05); return k
def water_blade(): c = W_; k = Fog(256, 96, seed=11, ss=4); k.part([(4, 50, 1), (66, 26), (142, 8), (206, 22), (252, 46, 1), (198, 72), (138, 90), (66, 76)], c[2], c[1], (0, 18), lambda q: q.fill([(28, 48, 1), (90, 28), (150, 20), (236, 46, 1), (150, 40), (90, 50)], c[4]), grain=.05); return k
def vortex():
    c = W_; k = Fog(512, 512, seed=14, ss=2); k.fill(flames(256, 256, 216, 248, 13, 20, 2, .5), c[1]); k.fill(ell(256, 256, 208), c[0])
    def arm(a, r0, w, tw, col, op=1.0): t = np.linspace(0, 1, 700); r = r0*(1-t)**1.15+16; b = a+tw*t**.8; k.stroke(np.array([pt(256, 256, q, z) for q, z in zip(r, b)]), w, col, a=.25, b=.15, peak=.4, op=op)
    for i in range(4): arm(i*90, 200, 46, 330, c[1]); arm(i*90+30, 202, 40, 330, c[2]); arm(i*90+33, 196, 14, 325, c[4]); arm(i*90+62, 190, 10, 320, c[3])
    k.fill(ell(256, 256, 34), "#17364a"); [k.fill(ell(256+d, 254, 6, 9), EYE) for d in ()]; return k
def wave_crest():
    c = W_; k = Fog(256, 640, seed=15, ss=2); R = random.Random(5); B = [(178, 34, 40), (196, 104, 50), (174, 172, 38), (200, 246, 52), (180, 322, 40), (198, 394, 50), (176, 462, 38), (200, 534, 50), (180, 604, 38)]
    k.fill([(8, 6, 1), (186, 6, 1), (186, 634, 1), (8, 634, 1)], c[1]); k.fill([(96, 6, 1), (186, 6, 1), (186, 634, 1), (104, 634, 1), (126, 540), (98, 440), (130, 330), (100, 220), (128, 110)], c[2]); [k.stroke([(R.uniform(20, 60), y+R.uniform(-6, 6)), (104, y-6), (170, y)], R.uniform(6, 11), R.choice((c[3], c[2])), a=0, b=.5, peak=.8) for y in range(34, 630, 40)]
    k.fill([(150, 6, 1), (190, 6, 1), (190, 634, 1), (150, 634, 1), (138, 540), (152, 440), (136, 330), (152, 220), (138, 110)], c[3]); [k.fill(ell(x, y, r), c[3]) for x, y, r in B]; [k.fill(ell(x+4, y-4, r*.84, r*.8), c[4]) for x, y, r in B]
    for x, y, r in B: t = np.linspace(0, 1, 60); a = -2.6+t*5.2; q = r*(.62-.48*t); k.stroke(np.stack([x+4+np.cos(a)*q, y+np.sin(a)*q], 1), 7, c[3], a=.3, b=.2, peak=.5)
    [k.fill(ell(x, y, r), c[4]) for x, y, r in ((246, 60, 5), (249, 176, 4), (246, 322, 6), (248, 464, 4), (246, 586, 5))]; k.a *= np.clip((np.arange(256*2)/2-6)/90, 0, 1)[None, :, None].astype(np.float32); return k
def thorn_shield():
    k = P_(384, 384, seed=25, ss=2); [X.thorn(k, *pt(192, 192, 150, i*20), 38 if i % 2 else 28, 11, i*20+8) for i in range(18)]; t = np.linspace(0, 2*math.pi, 500, endpoint=False)
    for ph, col, hi in ((0, "#66503f", "#8a6a50"), (math.pi, "#8a6a50", "#b08d6c")): r = 144+10*np.sin(t*7+ph); p = np.stack([192+r*np.cos(t), 192+r*np.sin(t)], 1); p = np.concatenate([p, p[:4]]); k.stroke(p, 17, col, a=1, b=1, wob=0); k.stroke(p-(2, 3), 5, hi, a=1, b=1, wob=0)
    [X.leaf(k, *pt(192, 192, 140, i*60+24), 40, 14, i*60+150) for i in range(6)]; return k
def bloom():
    k = P_(384, 384, seed=28, ss=2); cx, cy = 194, 194; [leaf(k, cx, cy, 166, 28, i*360/7+26, G2, "#5f9a48") for i in range(7)]
    for i in range(7): a = i*360/7; Q = lambda q: tf(curve(q, True), cx, cy, a); k.part(Q([(0, 0, 1), (54, -42), (112, -44), (160, -4, 1), (112, 34), (54, 40)]), "#e0708c"); k.fill(Q([(20, 0, 1), (60, -22), (104, -20), (132, -4, 1), (104, 14), (60, 18)]), "#f4a3b0"); k.stroke(Q([(26, -4), (110, -6), (110, -2), (26, 0)])[:30], 5, "#fbd3d4")
    k.fill(ell(cx, cy, 40), "#7a2f4c"); k.fill(ell(cx, cy, 27), "#f5b84a"); [k.fill(ell(*pt(cx, cy, 33, i*36), 5), "#fff0b8") for i in range(10)]; return k
def world_tree():
    """빛나는 열매를 단 큰 나무. 몬스터와 헷갈리지 않게 몸통부터 밝은 초록이다"""
    k = Fog(640, 640, seed=29, ss=2, ink=GD); R = random.Random(8); T, T2 = "#7d6450", "#5d4a3e"
    k.part([(268, 330, 1), (282, 430), (262, 520), (190, 600, 1), (244, 586), (268, 626, 1), (304, 590), (338, 628, 1), (370, 588), (446, 612, 1), (386, 530), (370, 430), (388, 330, 1)], T, T2, (26, 4), lambda q: [q.stroke(z, 8, T2, a=.3, b=.3) for z in ([(300, 370), (308, 470), (280, 580)], [(334, 380), (336, 480), (346, 590)])])
    def clump(cx, cy, r, cols):
        for u, n, col in ((1.0, 20, cols[0]), (.76, 16, cols[1]), (.5, 12, cols[2]), (.22, 7, cols[3])):
            k.fill(ell(cx, cy, r*u*.86, r*u*.76), col)
            for i in range(n): a = i/n*6.283+u*3; x, y, d = cx+math.cos(a)*r*u*.62, cy+math.sin(a)*r*u*.54, math.degrees(a)+R.uniform(-14, 14); leaf(k, x, y, r*.46, r*.13, d, col, mix(col, GD, .4))
    A = ("#33684a", "#437c4c", "#5a9450", "#76ab58"); C_ = ("#3f7a4c", "#549250", "#74ae58", "#9ac86a"); clump(456, 262, 152, A); clump(184, 270, 150, A); clump(320, 178, 190, C_)
    for x, y in ((150, 262), (246, 210), (332, 256), (240, 336), (420, 176), (516, 284), (420, 338)): k.fill(ell(x, y, 34), "#ffe08a", .28); k.fill(ell(x, y, 21, 23), "#ffb03e"); k.fill(ell(x-2, y-3, 14, 15), "#ffd873"); k.fill(ell(x-5, y-6, 6), "#fff8dc")
    return k
def trap(open_):
    k = Fog(320, 280, seed=26, ss=3, ink=GD); H1, H2 = "#5f9a48", "#3f7446"; T_ = lambda x, y, l, w, a: k.fill(tf(poly((-6, -w), (l, 0), (-6, w), step=3), x, y, a), THN)
    if open_:
        k.part([(62, 152, 1), (110, 176), (190, 190), (262, 200, 1), (270, 226), (232, 246), (160, 248), (92, 222), (58, 186)], H1, H2, (4, 18)); k.part([(62, 152, 1), (120, 128), (200, 122), (262, 144), (258, 200, 1), (190, 196), (110, 182)], "#d2607c", "#a83f62", (0, -16)); [T_(x, y+6, l, 9, a) for x, y, l, a in ((112, 178, 30, -74), (150, 190, 38, -80), (192, 198, 32, -84), (232, 202, 38, -96))]
        [T_(x, y-8, l, 10, a) for x, y, l, a in ((122, 118, 36, 76), (164, 108, 42, 82), (206, 104, 36, 88), (246, 106, 42, 94), (276, 114, 26, 100))]; k.part([(58, 160, 1), (34, 116), (52, 62), (112, 30), (190, 22), (262, 42), (298, 90), (288, 126, 1), (262, 108), (190, 108), (120, 124)], H1, H2, (-4, -20), lambda q: [q.fill(ell(x, y, r, r*.8), G3) for x, y, r in ((84, 82, 10), (108, 58, 8), (74, 112, 7), (232, 58, 9), (262, 78, 7))]); e = (166, 68)
    else:
        k.part([(38, 138, 1), (100, 160), (190, 162), (280, 138, 1), (276, 174), (230, 208), (150, 216), (84, 204), (46, 172)], H1, H2, (4, 18)); [T_(x, 142, l, 9, 88) for x, l in ((74, 26), (108, 34), (144, 28), (182, 36), (220, 28), (252, 22))]; k.part([(30, 142, 1), (30, 96), (72, 56), (144, 44), (220, 54), (272, 92), (286, 140, 1), (210, 152), (110, 154)], H1, H2, (-4, -20), lambda q: [q.fill(ell(x, y, r, r*.8), G3) for x, y, r in ((70, 96, 10), (102, 74, 8), (62, 124, 7), (232, 84, 8))]); e = (172, 92)
    k.fill(ell(*e, 25, 27), EYE); k.fill(ell(e[0]+6, e[1]+4, 9, 12), DK); return k
def flytrap():
    k = Fog(160, 160, seed=27, ss=4, ink=GD); k.br([(84, 158), (72, 134), (86, 114), (80, 88)], 13, 10, G2); leaf(k, 82, 150, 54, 13, -22, G1, G2); leaf(k, 82, 150, 52, 13, 204, G1, G2); k.paste(trap(True).image(1), 84, 72, 146); return k
def gem(w, h, pts, c, seed):                            # 반쪽은 밝고 반쪽은 짙은 결정
    k = Fog(w, h, seed=seed, ss=5, wob=0); cx = w/2; t, b = min(p[1] for p in pts), max(p[1] for p in pts); g = ell(cx, h/2, w*.47, h*.47); [k.fill(ell(cx, h/2, w*q, h*q), c[1], .10) for q in (.49, .43, .37)]
    L = [p for p in pts if p[0] <= cx]; r = [p for p in pts if p[0] >= cx]; k.fill(poly(*pts, step=2), c[1]); k.fill(poly((cx, t), *[p for p in L if p[0] < cx][::1], (cx, b), step=2) if len(pts) == 4 else poly((cx, t), (cx, b), *[p for p in pts[3:]], step=2), c[2]); k.fill(poly((cx, t), (cx, h*.5), min(pts), step=2), "#ffffff", .55); k.fill(poly((cx, h*.5), (cx, b), max(pts), step=2), c[0], .55); return k
def xp_orb(): return gem(64, 64, ((32, 8), (46, 31), (32, 56), (18, 31)), ("#1c7f77", "#2fa79b", "#a8f0e2"), 30)
def xp_mid(): return gem(96, 96, ((48, 10), (71, 34), (64, 70), (48, 86), (32, 70), (25, 34)), ("#2c5cb0", "#4a86dc", "#c4e4ff"), 31)
def xp_large(): return gem(128, 128, ((64, 10), (98, 42), (88, 94), (64, 116), (40, 94), (30, 42)), ("#8a3fa8", "#b768d0", "#f3d6fa"), 32)
def magnet():
    k = Fog(128, 128, seed=33, ss=4); d = [(17, 18, 1), (47, 18, 1), (47, 66), (53, 82), (75, 82), (81, 66), (81, 18, 1), (111, 18, 1), (111, 70), (92, 108), (64, 116), (36, 108), (17, 70)]; k.part(d, RED, "#9c4338", (8, 7), lambda q: (q.fill(poly((8, 10), (120, 10), (120, 42), (8, 42)), CREAM), q.stroke([(28, 54), (30, 78), (44, 98)], 7, "#eba08c")), grain=.06); return k
def pickup_arrow(): k = Fog(96, 96, seed=34, ss=4); k.part([(20, 14, 1), (84, 48, 1), (20, 82, 1), (36, 48, 1)], DK, None, grain=0); k.fill([(30, 28, 1), (68, 48, 1), (30, 68, 1), (42, 48, 1)], "#fff0c4"); return k
def soft(): k = Fog(256, 256, ss=1, wob=0); y, x = np.mgrid[0:256, 0:256]; d = np.hypot(x-127.5, y-127.5)/126; k.a[..., :3] = 1; k.a[..., 3] = np.clip(1-d, 0, 1)**1.5; k.a[..., :3] *= k.a[..., 3:]; return k
def ring(): k = Fog(512, 512, seed=35, ss=2, wob=1.2); k.rim(ell(256, 256, 236), 7, W, 1); k.a *= .999; return k
def circle(): k = Fog(128, 128, ss=5, wob=0); k.fill(ell(64, 64, 62, n=200), W); return k
def rain(): c = W_; k = Fog(32, 128, seed=16, ss=6, wob=.2); k.fill([(16, 2, 1), (22, 70), (26, 104), (16, 124), (6, 104), (11, 70)], c[1]); k.fill([(16, 40, 1), (21, 88), (21, 108), (15, 117), (11, 106), (13, 84)], c[3]); return k
def chevron(): k = Fog(64, 64, seed=36, ss=6, wob=.4); k.fill([(10, 4, 1), (30, 4, 1), (54, 32, 1), (30, 60, 1), (10, 60, 1), (32, 32, 1)], W); return k
ITEMS = {"fireball": fireball, "flame_ring": lambda: flame_ring(F_), "flame_ring_blue": lambda: flame_ring(B_), "pillar": lambda: pillar(F_), "pillar_blue": lambda: pillar(B_), "meteor": lambda: meteor(F_, "#f58a34"), "meteor_blue": lambda: meteor(B_, "#8fd4ff"), "burst": burst, "slash": slash, "sword_wave": sword_wave, "droplet": droplet, "water_blade": water_blade,
 "jet": X.jet, "jet_pulse": X.jet_pulse, "vortex": vortex, "wave_crest": wave_crest, "rain_streak": rain, "sprout": X.sprout, "vine": X.vine, "root": X.root, "root_bind": X.root_bind, "thorn_patch": X.thorn_patch, "thorn_shield": thorn_shield, "flytrap": flytrap, "flytrap_head": lambda: trap(True), "flytrap_closed": lambda: trap(False), "bloom": bloom, "world_tree": world_tree,
 "xp_orb": xp_orb, "xp_orb_mid": xp_mid, "xp_orb_large": xp_large, "magnet": magnet, "pickup_arrow": pickup_arrow, "soft_circle": soft, "ring": ring, "circle": circle, "chevron": chevron}
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__": run(ITEMS, "fx", 250, 8, "#bcd2bd")
