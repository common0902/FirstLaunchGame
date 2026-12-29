"""스킬 이펙트. 마법만 채도가 높다: 거의 검은 가장자리 - 짙은 색 - 밝은 색 - 하얗게 타는 심지. 식물은 물건이라 먹선으로 그린다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import *
FIRE = ("#3a0c12", "#b8261c", "#f4661a", "#ffbd38", "#fff4c8"); BLUE = ("#0c1140", "#2b3ac8", "#3f86f7", "#97dcff", "#f3fcff")
WATER = ("#0a2740", "#1b6a9a", "#2fa8d2", "#9ce8f0", "#f3ffff"); GRASS = ("#0f1c10", "#38602a", "#6c9c34", "#b4d84c", "#f0fbb4")
BONE, BONE2 = "#e8dfc6", "#a89c80"; WOOD, WOOD2 = "#76543a", "#472f24"
def pt(cx, cy, r, a): a = math.radians(a); return cx+r*math.cos(a), cy+r*math.sin(a)
def flames(cx, cy, base, tip, n, sweep, seed=1, jit=.3, phase=0):
    R = random.Random(seed); st = 360/n; out = []
    for i in range(n):
        a = phase+i*st+(R.random()-.5)*st*.35; t = base+(tip-base)*(1-jit*R.random())*(1 if i % 2 == 0 else .68); d = t-base
        out += [pt(cx, cy, base, a-st*.5)+(1,), pt(cx, cy, base+d*.5, a-st*.26+sweep*.3), pt(cx, cy, t, a+sweep)+(1,), pt(cx, cy, base+d*.42, a+st*.2+sweep*.42)]
    return curve(out, True)
def cres(cx, cy, r, h, thick, a0=-1.0, a1=1.0, n=40, sh=0):       # 오른쪽으로 부푼 초승달
    t = np.sin(np.linspace(math.asin(a0), math.asin(a1), 160)); o = np.stack([cx+r*np.sqrt(np.clip(1-t*t, 0, 1)), cy+h*t], 1); i = np.stack([cx+(r-thick)*np.sqrt(np.clip(1-(t-sh)**2, 0, 1)), cy+h*t], 1); return np.concatenate([o, i[::-1]])

def fireball(c=FIRE):
    k = Canvas(256, 256, line=9, seed=2, ink=c[0], wob=1.2)
    b = [(250, 128), (238, 92), (204, 70), (160, 72), (128, 86), (84, 66, 1), (104, 98), (52, 96, 1), (84, 116), (6, 128, 1), (84, 142), (46, 164, 1), (104, 160), (88, 194, 1), (132, 172), (164, 186), (206, 184), (238, 164)]
    k.part(b, c[1], None, grain=0); o = np.array([206, 128])
    k.fill(tf(b, 0, 0, 0, .84, o), c[2]); k.fill(tf(b, 4, -4, 0, .6, o), c[3]); k.fill([(236, 126), (224, 102), (198, 98), (172, 108), (134, 118, 1), (166, 128), (140, 144, 1), (184, 148), (216, 150)], c[4])
    for p in ([(120, 80), (92, 74), (70, 60)], [(70, 150), (40, 152), (18, 146)]): k.stroke(p, 6, c[2])
    return k
def flame_ring(c):
    k = Canvas(512, 512, line=9, ss=2, seed=3, ink=c[0], wob=1.6); r = 156
    o = flames(256, 256, r+26, 250, 17, 24, 3); k.edge(o, 12); k.fill(o, c[1], wob=None); k.fill(flames(256, 256, r+18, 230, 17, 20, 3), c[2]); k.fill(flames(256, 256, r+10, 202, 19, 15, 5), c[3])
    k.edge(ell(256, 256, r+7), 10, c[4], thin=1); k.cut(flames(256, 256, r-6, r+4, 26, 6, 9), wob=0)
    return k
def pillar(c):
    k = Canvas(512, 512, line=10, ss=2, seed=4, ink=c[0], wob=1.8); o = flames(256, 258, 132, 250, 15, 26, 7)
    k.edge(o, 13); k.fill(o, c[1]); k.fill(flames(256, 258, 112, 220, 15, 24, 8, phase=9), c[2]); k.fill(flames(256, 258, 78, 172, 12, 22, 9), c[3]); k.fill(flames(256, 258, 46, 118, 10, 18, 14), c[4])
    for i in range(9): a = i*40+12; k.stroke([pt(256, 258, 150, a), pt(256, 258, 178, a+9), pt(256, 258, 214, a+24)], 8, c[0], op=.8)
    return k
def meteor(c, rock=("#6a5850", "#352c30", "#94806c")):
    k = Canvas(384, 384, line=13, ss=2, seed=6, ink=c[0], wob=1.8)
    b = [(98, 288), (90, 226), (112, 176), (104, 116, 1), (138, 156), (150, 64, 1), (176, 134), (208, 12, 1), (218, 132), (250, 70, 1), (250, 158), (290, 110, 1), (282, 184), (300, 240), (292, 300), (258, 350), (194, 366), (130, 346)]
    k.part(b, c[1], None, grain=0); o = np.array([196, 330]); k.fill(tf(b, 0, 0, 0, .84, o), c[2]); k.fill(tf(b, 0, 0, 0, .66, o), c[3]); k.fill(tf(b, 0, 0, 0, .5, o), c[4])
    k.part([(140, 262, 1), (176, 232, 1), (228, 236, 1), (260, 270, 1), (256, 318, 1), (222, 348, 1), (166, 346, 1), (134, 308, 1)], rock[0], rock[1], (16, 14), lambda q: (q.fill([(224, 230, 1), (270, 270, 1), (260, 330, 1), (210, 356, 1), (232, 300, 1)], INK), q.hatch([(228, 250), (236, 296), (212, 344)], -22, -4, 7, 17), q.fill([(146, 264, 1), (178, 240, 1), (204, 242, 1), (172, 266, 1), (156, 292, 1)], rock[2]), q.stroke([(176, 296), (194, 306), (188, 326)], 8, c[2]), q.stroke([(204, 262), (196, 280), (212, 290)], 7, c[3])))
    return k
W = "#ffffff"
def burst():
    k = Canvas(384, 384, line=8, ss=2, seed=7, wob=2); k.fill(flames(192, 192, 78, 188, 14, 5, 11, .45), W, .6); k.fill(flames(192, 192, 58, 158, 12, 4, 12, .4, 8), W, .85); k.fill(flames(192, 192, 34, 104, 9, 3, 13), W)
    R = random.Random(4)
    for i in range(9): a = R.uniform(0, 360); r = R.uniform(140, 178); k.fill(ell(*pt(192, 192, r, a), R.uniform(3, 8)), W, .8)
    return k
def brush(k, cx, cy, r, h, th, seed):                    # 마른 붓으로 그은 초승달
    k.fill(cres(cx, cy, r, h, th), W, .5); k.fill(cres(cx, cy, r, h*.96, th*.62), W, .92); R = random.Random(seed)
    for i in range(11):
        q = r-th*R.uniform(.16, .95); t0 = R.uniform(-.95, .5); t1 = t0+R.uniform(.3, .6); p = [(cx+q*math.sqrt(max(0, 1-t*t)), cy+h*t) for t in np.linspace(t0, min(.98, t1), 5)]; k.cutstroke(p, R.uniform(3, 9), .85)
def slash(): k = Canvas(512, 512, line=8, ss=2, seed=8, wob=2.4); brush(k, 292, 256, 204, 240, 104, 5); return k
def sword_wave():
    k = Canvas(192, 384, line=8, ss=3, seed=9, wob=1.8); brush(k, 46, 192, 140, 182, 84, 6)
    return k
def droplet():
    c = WATER; k = Canvas(128, 128, line=8, seed=10, ink=c[0], wob=.8); k.part([(4, 64, 1), (46, 48), (84, 32), (114, 44), (124, 66), (112, 88), (82, 96), (44, 80)], c[2], c[1], (2, 14), lambda q: (q.fill([(56, 60), (78, 46), (100, 46), (86, 54), (70, 66)], c[4]), q.fill(ell(108, 58, 5, 4), c[4])), grain=0); return k
def water_blade():
    c = WATER; k = Canvas(256, 96, line=8, seed=11, ink=c[0], wob=1); k.part([(4, 50, 1), (66, 26), (142, 8), (206, 22), (252, 46, 1), (198, 72), (138, 90), (66, 76)], c[2], c[1], (0, 16), lambda q: (q.fill([(28, 48, 1), (90, 28), (150, 24), (232, 46, 1), (150, 44), (90, 52)], c[4]), q.stroke([(70, 70), (130, 76), (190, 62)], 6, c[3])), grain=0); return k
def jet():
    c = WATER; k = Canvas(768, 126, line=8, ss=2, seed=12, ink=c[0], wob=1.2)
    def body(h, x0, x1, amp, f, ph):
        x = np.linspace(x0, x1, 260); e = np.clip(np.minimum(x-x0, x1-x)/46, 0, 1)**.5; a = 63-(h+amp*np.sin(x/f+ph)+amp*.6*np.sin(x/f*2.3))*e; b = 63+(h+amp*np.sin(x/f+ph+2)+amp*.6*np.sin(x/f*2.1+1))*e; return np.concatenate([np.stack([x, a], 1), np.stack([x, b], 1)[::-1]])
    o = body(47, 6, 760, 7, 19, 0); k.edge(o, 8); k.fill(o, c[1]); k.fill(body(35, 16, 750, 6, 23, 1), c[2]); k.fill(body(19, 28, 740, 5, 17, 2), c[3]); k.fill(body(9, 40, 728, 3, 21, 3), c[4])
    R = random.Random(3)
    for i in range(12): x = R.uniform(60, 640); y = 63+R.choice((-1, 1))*R.uniform(26, 38); k.stroke([(x, y), (x+30, y-2), (x+R.uniform(50, 100), y)], 6, R.choice((c[0], c[3])), op=.8)
    return k
def jet_pulse():
    c = WATER; k = Canvas(160, 256, line=8, seed=13, ink=c[0], wob=1.6); o = cres(12, 128, 142, 122, 82); k.edge(o, 8); k.fill(o, c[1]); k.fill(cres(18, 128, 128, 108, 52), c[2]); k.fill(cres(26, 128, 114, 88, 26), c[4]); return k
def vortex():
    c = WATER; k = Canvas(512, 512, line=9, ss=2, seed=14, ink=c[0], wob=2); o = flames(256, 256, 214, 250, 13, 20, 2, .5); k.edge(o, 12); k.fill(o, c[1])
    k.fill(ell(256, 256, 206), "#175a86")
    def arm(a, r0, w, tw, col, op=1.0):
        t = np.linspace(0, 1, 700); r = r0*(1-t)**1.15+16; b = a+tw*t**.8; p = np.array([pt(256, 256, q, z) for q, z in zip(r, b)]); k.stroke(p, w, col, a=.25, b=.15, peak=.4, op=op)
    for i in range(4): arm(i*90, 204, 58, 330, c[0], .9)
    for i in range(4): arm(i*90+30, 202, 36, 330, c[2]); arm(i*90+33, 196, 13, 325, c[4]); arm(i*90+62, 190, 9, 320, c[3])
    k.fill(ell(256, 256, 36), c[0]); k.fill(ell(256, 256, 22), "#05101c"); return k
def wave_crest():
    """뭉게뭉게 말린 물마루가 앞(오른쪽)으로 나간다"""
    c = WATER; k = Canvas(256, 640, line=11, ss=2, seed=15, ink=c[0], wob=1.8); R = random.Random(5)
    k.fill([(8, 6, 1), (170, 6, 1), (176, 200), (168, 420), (172, 634, 1), (8, 634, 1)], c[1]); k.fill([(96, 6, 1), (180, 6, 1), (180, 634, 1), (104, 634, 1), (126, 540), (98, 440), (130, 330), (100, 220), (128, 110)], c[2])
    for y in range(34, 630, 40): x = R.uniform(20, 60); k.stroke([(x, y+R.uniform(-6, 6)), (104, y-6), (176, y)], R.uniform(7, 13), R.choice((c[3], c[0], c[2])), a=0, b=.5, peak=.8)
    B = [(178, 34, 40), (196, 104, 50), (174, 172, 38), (200, 246, 52), (180, 322, 40), (198, 394, 50), (176, 462, 38), (200, 534, 50), (180, 604, 38)]
    for x, y, r in B: k.edge(ell(x, y, r), 12)
    k.edge([(150, 6, 1), (160, 6, 1), (160, 634, 1), (150, 634, 1), (138, 540), (152, 440), (136, 330), (152, 220), (138, 110)], 10)
    k.fill([(150, 6, 1), (190, 6, 1), (190, 634, 1), (150, 634, 1), (138, 540), (152, 440), (136, 330), (152, 220), (138, 110)], c[3])
    for x, y, r in B: k.fill(ell(x, y, r), c[3])
    for x, y, r in B: k.fill(ell(x+3, y-5, r*.86, r*.8), c[4])
    for x, y, r in B: t = np.linspace(0, 1, 60); a = -2.6+t*5.2; q = r*(.66-.5*t); k.stroke(np.stack([x+4+np.cos(a)*q, y+np.sin(a)*q], 1), 9, c[1], a=.3, b=.2, peak=.5)
    for x, y, r in ((246, 60, 6), (250, 176, 5), (247, 322, 7), (248, 464, 5), (246, 586, 5)): k.edge(ell(x, y, r), 6); k.fill(ell(x, y, r), c[4])
    a = np.clip((np.arange(256*2)/2-6)/90, 0, 1)[None, :, None]; k.a *= a.astype(np.float32); return k
def rain_streak(): c = WATER; k = Canvas(32, 128, line=4, ss=4, seed=16, wob=.3); k.fill([(16, 2, 1), (22, 70), (26, 104), (16, 124), (6, 104), (11, 70)], c[2]); k.fill([(16, 40, 1), (20, 88), (20, 108), (15, 116), (11, 106), (13, 84)], c[4]); return k
# ---- 식물 (먹선)
G, G2, GH = "#66862f", "#364a22", "#a3bf4c"
def leaf(k, x, y, l, w, a, c1=G, c2=G2, lw=7, hi=GH):
    P = lambda *q: tf(curve(list(q), True), x, y, a); k.part(P((0, 0, 1), (l*.32, -w), (l*.72, -w*.7), (l, 0, 1), (l*.66, w*.8), (l*.28, w*.9)), c1, None, w=lw, grain=0); k.fill(P((0, 0, 1), (l*.5, w*.1), (l*.95, 0, 1), (l*.66, w*.72), (l*.28, w*.8)), c2); k.fill(P((l*.24, -w*.5), (l*.5, -w*.72), (l*.76, -w*.4), (l*.5, -w*.4)), hi)
def thorn(k, x, y, l, w, a, lw=6, c1=BONE, c2=BONE2):
    P = lambda *q: tf(poly(*q, step=3), x, y, a); k.part(P((-3, -w), (l, 0), (-3, w)), c1, None, w=lw, grain=0, wob=.4); k.fill(P((-3, w*.1), (l*.9, 0), (-3, w)), c2)
def sprout():
    k = Canvas(128, 128, line=9, seed=20, wob=.8); q = [(62, 124), (58, 98), (66, 66)]; k.stroke(q, 19, a=1, b=.8); k.stroke(q, 9, G, a=1, b=.8); leaf(k, 66, 72, 56, 22, -34, "#8ab03a", G2, 9); leaf(k, 62, 72, 50, 20, 206, "#8ab03a", G2, 9); return k
def vine():
    k = Canvas(512, 96, line=8, ss=3, seed=21, wob=0); x = np.arange(-40, 553, 1.5); y = 48+17*np.sin(x*2*math.pi/256)+4*np.sin(x*2*math.pi/128+1); p = np.stack([x, y], 1)
    k.stroke(p, 27, a=1, b=1); k.stroke(p, 15, G2, a=1, b=1); k.stroke(p-(0, 3), 8, G, a=1, b=1)
    for i in range(16): u = i*32+6; v = 48+17*math.sin(u*2*math.pi/256)+4*math.sin(u*2*math.pi/128+1); k.stroke([(u, v+6), (u+7, v), (u+9, v-7)], 4, a=.7, wob=0)
    for u, a in ((52, -78), (118, 74), (186, -82), (244, 78), (308, -78), (374, 74), (442, -82), (500, 78)): v = 48+17*math.sin(u*2*math.pi/256)+4*math.sin(u*2*math.pi/128+1); thorn(k, u, v+(-9 if a < 0 else 9), 27, 8, a)
    for u, a in ((84, 60), (212, -58), (340, 60), (468, -58)): v = 48+17*math.sin(u*2*math.pi/256)+4*math.sin(u*2*math.pi/128+1); leaf(k, u, v, 38, 12, a, lw=6)
    return k
def root():
    k = Canvas(512, 64, line=8, seed=22, wob=1); k.part([(-14, 7, 1), (120, 8), (240, 14), (380, 22), (508, 32, 1), (380, 44), (240, 50), (120, 57), (-14, 57, 1)], WOOD, WOOD2, (0, 14), lambda q: [q.stroke(z, 5) for z in ([(20, 24), (90, 28), (160, 22)], [(120, 40), (220, 36), (320, 34)], [(260, 22), (330, 28), (400, 28)])], w=9)
    for x, y, a in ((84, 8, -52), (214, 13, -54), (340, 20, -56), (146, 56, 52), (290, 48, 54)): thorn(k, x, y+(4 if a < 0 else -4), 20, 8, a)
    return k
def root_bind():
    k = Canvas(256, 128, line=9, seed=23, wob=1.2); e = ell(128, 66, 104, 38); 
    for w, c in ((34, INK), (20, G2)): k.edge(e, w, c, thin=1)
    k.edge(ell(128, 63, 104, 38), 9, G, thin=.8)
    for a in range(0, 360, 24): x, y = 128+104*math.cos(math.radians(a)), 66+38*math.sin(math.radians(a)); k.stroke([(x-8, y+8), (x+1, y), (x+7, y-9)], 5, a=.6)
    for x, y, a in ((44, 92, 126), (96, 106, 98), (150, 107, 84), (208, 94, 56), (24, 58, 190), (232, 58, -10), (90, 30, -100), (166, 30, -80)): thorn(k, x, y, 25, 9, a)
    return k
def thorn_patch():
    k = Canvas(512, 512, line=10, ss=2, seed=24, wob=1.4); R = random.Random(2)
    for r in range(10):
        a = r*36; l = (236, 178)[r % 2]; q = [pt(256, 252, 10, a), pt(256, 252, l*.4, a+5), pt(256, 252, l*.74, a+20), pt(256, 252, l, a+48)]; p = curve(q, step=1.5); w = (1, .8)[r % 2]
        k.stroke(p, 36*w, a=1, b=.1, peak=.05); k.stroke(p, 21*w, G2, a=1, b=0, peak=.05); k.stroke(p-(2, 3), 10*w, G, a=1, b=0, peak=.05); n = len(p)
        for j, f in enumerate((.34, .54, .72, .88)[:4 if r % 2 == 0 else 3]): z = p[int(f*n)]; d = p[min(n-1, int(f*n)+6)]-z; g = math.degrees(math.atan2(d[1], d[0])); thorn(k, z[0], z[1], 36*(1.1-f*.45)*w, 10*w, g+(64 if j % 2 else -64), 7)
    for i in range(6): leaf(k, 256, 252, 70, 24, i*60+18, lw=9)
    k.part(ell(256, 252, 20), "#a23a3c", "#5c1c26", (6, 6), w=9); return k
def thorn_shield():
    k = Canvas(384, 384, line=10, ss=2, seed=25, wob=1.4)
    for i in range(18): x, y = pt(192, 192, 148, i*20); thorn(k, x, y, 40 if i % 2 else 30, 12, i*20+8, 9)
    t = np.linspace(0, 2*math.pi, 500, endpoint=False)
    for ph in (0, math.pi):                             # 두 가닥이 꼬인 덩굴 고리
        r = 144+10*np.sin(t*7+ph); p = np.stack([192+r*np.cos(t), 192+r*np.sin(t)], 1); k.stroke(np.concatenate([p, p[:4]]), 27, a=1, b=1, wob=0); k.stroke(np.concatenate([p, p[:4]]), 14, WOOD if ph else WOOD2, a=1, b=1, wob=0); k.stroke(np.concatenate([p, p[:4]])-(2, 3), 5, "#a37c52" if ph else WOOD, a=1, b=1, wob=0)
    for i in range(6): x, y = pt(192, 192, 140, i*60+24); leaf(k, x, y, 36, 13, i*60+150, lw=8)
    return k
def trap(open_, k=None, M=None):
    k = k or Canvas(320, 280, line=13, seed=26, wob=1.6); M = M or (lambda p: shape(p)); H, H2 = "#6d8a34", "#33461f"; t = lambda x, y, l, w, a: k.part(M(tf(poly((-4, -w), (l*.6, -w*.35), (l, 0), (l*.5, w*.6), (-4, w), step=3), x, y, a)), BONE, BONE2, (2, 4), w=k.line*.6, grain=0, wob=.4)
    if open_:
        k.part(M([(62, 152, 1), (110, 176), (190, 190), (262, 200, 1), (270, 226), (232, 246), (160, 248), (92, 222), (58, 186)]), H, H2, (4, 18), lambda q: q.fill(M([(200, 220), (280, 210), (260, 260), (150, 260)]), INK))
        k.part(M([(62, 152, 1), (120, 128), (200, 122), (262, 144), (258, 200, 1), (190, 196), (110, 182)]), "#8c2c4c", "#4a1230", (0, -16), lambda q: (q.stroke(M([(92, 158), (150, 164), (222, 174)]), 9, "#c9577a"),), grain=0)
        for x, y, l, a in ((112, 178, 30, -74), (150, 190, 40, -80), (192, 198, 32, -84), (232, 202, 40, -96)): t(x, y+4, l, 11, a)
        up = [(58, 160, 1), (34, 116), (52, 62), (112, 30), (190, 22), (262, 42), (298, 90), (288, 126, 1), (262, 108), (190, 108), (120, 124)]; eye = (168, 70)
        for x, y, l, a in ((122, 118, 34, 76), (164, 108, 42, 82), (206, 104, 34, 88), (246, 106, 44, 94), (276, 114, 26, 100)): t(x, y-6, l, 12, a)
        k.part(M(up), H, H2, (10, 16), lambda q: (q.fill(M([(230, 20), (310, 60), (300, 130), (240, 112), (262, 80)]), INK), q.hatch(M([(236, 44), (256, 76), (240, 106)]), -22, 0, 7, 16), [q.fill(M(ell(x, y, r, r*.7)), GH) for x, y, r in ((84, 76, 10), (108, 54, 8), (76, 108, 7), (136, 44, 6))]))
    else:
        k.part(M([(38, 138, 1), (100, 160), (190, 162), (280, 138, 1), (276, 174), (230, 208), (150, 216), (84, 204), (46, 172)]), H, H2, (4, 14), lambda q: q.fill(M([(220, 150), (290, 140), (260, 220), (160, 224)]), INK))
        for x, l in ((74, 24), (108, 32), (144, 26), (182, 34), (220, 26), (252, 20)): t(x, 144, l, 11, 88)
        k.part(M([(30, 142, 1), (30, 96), (72, 56), (144, 44), (220, 54), (272, 92), (286, 140, 1), (210, 152), (110, 154)]), H, H2, (10, 16), lambda q: (q.fill(M([(226, 50), (300, 100), (292, 150), (220, 156), (250, 110)]), INK), q.hatch(M([(228, 68), (250, 104), (228, 146)]), -22, 0, 7, 16), [q.fill(M(ell(x, y, r, r*.7)), GH) for x, y, r in ((70, 92, 10), (100, 72, 8), (62, 122, 7))])); eye = (176, 88)
    ex, ey = eye; k.part(M(ell(ex, ey, 25, 23)), "#f0d56a", "#b98a2c", (5, 6), lambda q: (q.stroke(M([(ex+6, ey-20), (ex+8, ey), (ex+6, ey+20)]), 13*(k.line/13), a=.1, b=.1, peak=.5), q.fill(M([(ex-34, ey-34), (ex+34, ey-30), (ex+30, ey-4, 1), (ex-34, ey-12, 1)]), H2)), w=k.line*.75, grain=0); return k
def flytrap():
    k = Canvas(160, 160, line=8, seed=27, wob=.8); q = [(84, 156), (74, 134), (88, 116), (80, 92)]; k.stroke(q, 21, a=1, b=1); k.stroke(q, 10, G, a=1, b=1); leaf(k, 82, 148, 48, 14, -22, lw=7); leaf(k, 82, 148, 46, 14, 204, lw=7); return trap(True, k, lambda p: shape(p)*.45+(12, 8))
def bloom():
    k = Canvas(384, 384, line=11, ss=2, seed=28, wob=1.8); R1, R2 = "#a8324a", "#5a1530"; cx, cy = 196, 194
    for i in range(7): leaf(k, cx, cy, 158, 26, i*360/7+26, lw=10)
    for i in range(7):
        a = i*360/7; P = lambda q: tf(curve(q, True), cx, cy, a); k.part(P([(0, 0, 1), (54, -42), (112, -44), (164, -4, 1), (112, 34), (54, 40)]), R1, None, w=11); k.fill(P([(0, 0, 1), (60, 6), (156, 0, 1), (110, 30), (54, 36)]), R2); k.stroke(P([(30, -6), (120, -8), (120, -4), (30, -2)])[:30], 6, "#e08a96"); [k.fill(tf(ell(x, y, r), cx, cy, a), "#e9b7a0") for x, y, r in ((70, -20, 5), (92, -26, 4), (84, -8, 3))]
    k.part(ell(cx, cy, 40), "#2a0f1c", None, w=11)
    for i in range(12): thorn(k, *pt(cx, cy, 37, i*30), 24, 7, i*30+180, 5)
    k.fill(ell(cx, cy, 12), "#ffc64a"); return k
def world_tree():
    k = Canvas(640, 640, line=17, ss=2, seed=29, wob=2.4); T, T2 = "#64503f", "#352a28"
    k.part([(262, 330, 1), (276, 430), (258, 520), (196, 596, 1), (240, 588), (262, 622, 1), (302, 592), (338, 624, 1), (372, 590), (440, 612, 1), (388, 530), (374, 430), (392, 330, 1)], T, T2, (22, 4), lambda q: (q.fill([(340, 330), (420, 330), (410, 520), (460, 630), (330, 640), (356, 520)], INK), q.hatch([(346, 380), (352, 480), (338, 600)], -34, 4, 12, 28), q.stroke([(292, 380), (300, 460), (276, 560)], 12), q.part([(296, 446), (316, 436), (328, 458), (322, 496), (302, 500), (292, 474)], "#ffbe45", "#d9691c", (5, 5), w=10, grain=0)))
    R = random.Random(8); L1, L2, L3 = "#4c6a34", "#263a22", "#7f9a3e"
    def clump(cx, cy, rx, ry, a, b, n=17, ins=None):
        p = []
        for i in range(n*2): t = i/(n*2)*2*math.pi; r = (1.0 if i % 2 else .84)*R.uniform(.95, 1.05); p.append((cx+math.cos(t)*rx*r, cy+math.sin(t)*ry*r, 1))
        k.part(p, a, b, (18, 26), ins, w=16)
    clump(452, 250, 146, 128, L2, "#16231a"); clump(186, 268, 142, 118, L1, L2, ins=lambda q: q.fill([(200, 300), (330, 260), (330, 400), (150, 400)], INK)); clump(322, 164, 188, 142, L1, L2, 21, lambda q: (q.fill([(400, 40), (540, 120), (500, 320), (300, 330), (430, 240)], INK), q.hatch([(420, 70), (450, 150), (420, 240), (330, 300)], -46, -4, 12, 28), [q.stroke([(x, y), (x+16, y-20), (x+8, y-38)], 13, L3, a=1, peak=.05) for x, y in ((200, 170), (240, 120), (268, 200), (300, 100), (330, 160), (220, 230), (370, 90))]))
    for x, y in ((150, 262), (246, 210), (330, 250), (236, 330), (420, 176), (512, 280), (420, 330)): k.part(ell(x, y, 23, 25), "#ffbe45", "#e0701e", (7, 8), lambda q, x=x, y=y: q.fill(ell(x-6, y-8, 7, 6), "#fff4c4"), w=11, grain=0)
    return k
# ---- 줍는 물건
def gem(w, h, pts, c, lw, seed):
    k = Canvas(w, h, line=lw, ss=4, seed=seed, wob=0); cx = w/2; n = len(pts); k.part(poly(*pts, step=2), c[1], None, w=lw, grain=0); m = (cx, h*.46); b = (cx, max(p[1] for p in pts))
    k.fill(poly(pts[0], pts[-1], m, step=2), c[3], wob=0); k.fill(poly(*([pts[-1], pts[-2], b, m] if n > 4 else [pts[-1], b, m]), step=2), c[2], wob=0); k.fill(poly(*([m, pts[1], pts[2], b] if n > 4 else [m, pts[1], b]), step=2), c[0], wob=0); return k
def xp_orb(): return gem(64, 64, ((32, 7), (48, 28), (32, 57), (16, 28)), ("#1c7a4c", "#2fbd6c", "#46d88a", "#d4ffe0"), 7, 30)
def xp_mid(): return gem(96, 96, ((48, 11), (76, 34), (65, 74), (31, 74), (20, 34)), ("#1f4fb4", "#2f7ae0", "#4aa2f6", "#d6f0ff"), 10, 31)
def xp_large():
    k = gem(128, 128, ((64, 13), (104, 42), (90, 104), (38, 104), (24, 42)), ("#6a22b0", "#9a3ee0", "#b968f4", "#f2dcff"), 13, 32); return k
def magnet():
    k = Canvas(128, 128, line=12, seed=33, wob=.8); d = [(17, 18, 1), (47, 18, 1), (47, 66), (53, 82), (75, 82), (81, 66), (81, 18, 1), (111, 18, 1), (111, 70), (92, 108), (64, 116), (36, 108), (17, 70)]
    k.part(d, "#b03038", "#5e1826", (10, 8), lambda q: (q.fill(poly((8, 10), (120, 10), (120, 44), (8, 44)), "#d8d2c4"), q.fill(poly((36, 10), (50, 10), (50, 44), (36, 44)), "#8f897e"), q.fill(poly((98, 10), (116, 10), (116, 44), (98, 44)), "#8f897e"), q.stroke([(12, 44), (60, 44), (116, 44)], 7, a=1, b=1), q.stroke([(28, 54), (30, 78), (44, 98)], 8, "#e07a72"))); return k
def pickup_arrow(): k = Canvas(96, 96, line=11, seed=34, wob=.6); k.part([(20, 14, 1), (84, 48, 1), (20, 82, 1), (36, 48, 1)], "#f2ead6", "#b3a78f", (3, 10), grain=0); return k
ROCKB = ("#4d567c", "#262b48", "#7c8ab4")
ITEMS = {"fireball": fireball, "flame_ring": lambda: flame_ring(FIRE), "flame_ring_blue": lambda: flame_ring(BLUE), "pillar": lambda: pillar(FIRE), "pillar_blue": lambda: pillar(BLUE), "meteor": lambda: meteor(FIRE), "meteor_blue": lambda: meteor(BLUE, ROCKB), "burst": burst,
 "slash": slash, "sword_wave": sword_wave, "droplet": droplet, "water_blade": water_blade, "jet": jet, "jet_pulse": jet_pulse, "vortex": vortex, "wave_crest": wave_crest, "rain_streak": rain_streak, "sprout": sprout, "vine": vine, "root": root, "root_bind": root_bind, "thorn_patch": thorn_patch,
 "thorn_shield": thorn_shield, "flytrap": flytrap, "flytrap_head": lambda: trap(True), "flytrap_closed": lambda: trap(False), "bloom": bloom, "world_tree": world_tree, "xp_orb": xp_orb, "xp_orb_mid": xp_mid, "xp_orb_large": xp_large, "magnet": magnet, "pickup_arrow": pickup_arrow}
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__":
    import time; from multiprocessing import Pool
    t = time.time(); names = [n for n in ITEMS if len(sys.argv) < 2 or n in sys.argv[1:]]
    with Pool(4) as p: p.map(job, names, chunksize=1)
    print(len(names), round(time.time()-t, 1)); sheet(list(ITEMS), OUT+"/s_fx.png", 236, 8)
