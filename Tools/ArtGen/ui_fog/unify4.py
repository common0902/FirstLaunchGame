"""옛 불·물 이펙트를 검기·파도·풀과 같은 재질로 다시 그린다: 종이 결 없음, 다섯 단계 빛, 끝이 휘는 흐름"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
import magic as M, fx3; from fx3 import lick, F_, B_
flames, pt = M.flames, M.pt; W_ = ("#1f6f92", "#2f93b8", "#55bcd6", "#b0e8ee", "#f6ffff")
OUT = "C:/AI/out/fog4"; os.makedirs(OUT, exist_ok=True); ink.OUT = fog.OUT = OUT
LAY = ((1.0, 0), (.84, 1), (.64, 2), (.42, 3), (.22, 4))
def fireball(c=F_):
    """혜성: 머리는 둥글게 달아오르고 불꽃 혀 셋이 뒤로 길게 휜다"""
    k = Fog(256, 256, seed=2, ss=4, wob=.6); hx, hy = 186, 128
    for m, q in LAY:
        r = 58*m; l = 178*(.30+.70*m); u = lambda x, y: (hx+4*(1-m)*4-x*l/178, hy+y*m)
        k.fill([(hx+r*.98+4*(1-m), hy), (hx+r*.66, hy-r*.76), (hx, hy-r), u(62, -50), u(120, -62)+(1,), u(94, -26), u(176, -12)+(1,), u(104, 16), u(142, 56)+(1,), u(66, 48), (hx, hy+r), (hx+r*.66, hy+r*.76)], c[q])
    [k.fill(ell(x, y, r), c[2]) for x, y, r in ((44, 74, 5), (24, 164, 4), (86, 198, 4.5))]; return k
def flame_ring(c):
    k = Fog(512, 512, seed=3, ss=2, wob=.7); r = 162
    for t, w, q, s in ((248, 24, 0, 24), (238, 20, 1, 23), (222, 15, 2, 21), (203, 11, 3, 18)): k.fill(flames(256, 256, r+w, t, 17, s, 3), c[q])
    k.fill(ell(256, 256, r+10), c[4]); k.cut(flames(256, 256, r-8, r+3, 24, 7, 9), wob=0); return k
def pillar(c):
    k = Fog(512, 512, seed=4, ss=2, wob=.7)
    for b, t, q, s, p in ((140, 248, 0, 28, 0), (128, 234, 1, 28, 0), (108, 204, 2, 27, 8), (78, 160, 3, 25, 14), (46, 108, 4, 22, 20)): k.fill(flames(256, 256, b, t, 13, s, 7, phase=p), c[q])
    for i in range(7): fx3.C2 = 256; fx3.wisp(k, i*51+20, 60, 44, 5, 74, c[1]); fx3.C2 = 192     # 소용돌이 결
    return k
def meteor(c, hot):
    k = Fog(384, 384, seed=6, ss=2, wob=.7); o = np.array([194, 300]); b = [(94, 300), (84, 238), (104, 186), (92, 108, 1), (132, 158), (140, 52, 1), (174, 130), (206, 8, 1), (222, 128), (258, 58, 1), (256, 162), (300, 100, 1), (288, 190), (306, 244), (296, 304), (258, 352), (194, 368), (130, 350)]
    for m, q in ((1, 0), (.92, 1), (.80, 2), (.66, 3)): k.fill(tf(b, 0, 0, 0, m, o), c[q])
    k.fill([(132, 272, 1), (166, 232), (208, 222, 1), (256, 246), (268, 296, 1), (236, 340), (186, 350, 1), (138, 322)], "#2c363d"); k.fill([(142, 270, 1), (170, 238), (206, 230, 1), (232, 244), (196, 262), (170, 300), (146, 306)], "#4b5a60")
    [k.stroke(z, w, col, a=.3, b=.2) for z in ([(238, 252), (210, 276), (222, 306), (196, 338)], [(210, 276), (182, 292), (168, 322)], [(222, 306), (252, 312)]) for w, col in ((9, c[1]), (4.5, c[3]))]; [k.fill(ell(x, y, r), c[2]) for x, y, r in ((74, 156, 5), (322, 160, 6), (120, 66, 4), (286, 56, 4))]; return k
def jet():
    """물줄기: 안쪽이 하얗고 결이 앞으로 흐른다"""
    k = Fog(768, 126, seed=12, ss=2, wob=.5); x = np.linspace(4, 762, 300)
    for h, q, a, p in ((50, 0, 4, 0), (47, 1, 4, 0), (39, 2, 4, .5), (26, 3, 4, 1.2), (12, 4, 3, 2)):
        e = np.clip((x-4)/70, 0, 1)**.6*np.clip((762-x)/(34+q*7), 0, 1)**.5; u = 63-(h+a*np.sin(x/31+p)+a*.4*np.sin(x/13))*e; d = 63+(h+a*np.sin(x/29+p+2.2)+a*.4*np.sin(x/12+1))*e; k.fill(np.concatenate([np.stack([x, u], 1), np.stack([x, d], 1)[::-1]]), c_(q))
    R = random.Random(3)
    for i in range(13): X = 60+i*50+R.uniform(-12, 12); y = 63+(-1)**i*R.uniform(17, 33); l = R.uniform(60, 110); k.stroke([(X, y), (X+l*.5, y-(-1)**i*3), (X+l, y+(-1)**i*2)], R.uniform(4, 7), W_[(4, 3, 1)[i % 3]], a=.1, b=.8, peak=.7)
    return k
c_ = lambda q: W_[q]
def crescent(k, cx, cy, r, h, c, th=60, n=7, L=70, seed=5):
    """오른쪽으로 부푼 물의 초승달. 안쪽 가장자리가 뒤로 끌리는 물줄기로 찢어진다"""
    R = random.Random(seed); G = [(R.uniform(.55, 1.1), R.uniform(-8, 8)) for _ in range(n)]
    for m, q in LAY:
        a = 80-(1-m)*20; t = np.radians(np.linspace(-a, a, 90)); ro = r-(1-m)*9; ky = h/r; o = np.stack([cx+np.cos(t)*ro, cy+np.sin(t)*ro*ky], 1); Q = []
        def at(u): b = math.radians(-a+2*a*u); w = max(0, math.sin(u*math.pi))**.7; return cx+math.cos(b)*(ro-th*m*w), cy+math.sin(b)*(ro-th*.3*m*w)*ky, w
        for i in range(n): x0, y0, w0 = at(i/n); xm, ym, w = at((i+.5)/n); g, bd = G[i]; l = L*g*w*m; Q += [(x0, y0, 0 if i else 1), (xm-l*.5, ym-h/n*.32), (xm-l, ym+bd*m, 1), (xm-l*.45, ym+h/n*.30)]
        x1, y1, _ = at(1); Q.append((x1, y1, 1)); k.fill(np.concatenate([o, curve(Q, False, 2.0)[::-1]]), c[q])
def jet_pulse(): k = Fog(160, 256, seed=13, ss=3, wob=.5); crescent(k, 20, 128, 128, 122, W_, 58, 4, 34, 8); return k
def droplet():
    k = Fog(128, 128, seed=10, ss=5, wob=.2)
    for m, q in LAY[:4]: k.fill([(88-84*(.25+.75*m), 64, 1), (52-(1-m)*-14, 64-20*m), (90, 64-31*m), (90+33*m, 64-12*m), (90+33*m, 64+12*m), (90, 64+31*m), (52+(1-m)*14, 64+20*m)], W_[q])
    k.fill([(64, 58), (84, 44), (102, 46), (90, 54), (76, 62)], W_[4]); k.fill(ell(110, 58, 4), W_[4]); return k
def water_blade():
    k = Fog(256, 96, seed=11, ss=4, wob=.3)
    for m, q in LAY: h = 38*m; x0 = 4+(1-m)*60; w = 248-(1-m)*78; f = lambda u, v: (x0+w*u, 48+h*v); k.fill([f(0, .10)+(1,), f(.30, -.62), f(.62, -.98), f(.88, -.62), f(1, -.06)+(1,), f(.86, .50), f(.60, .74), f(.32, .52)], W_[q])
    return k
def vortex():
    """소용돌이: 바깥에서 감겨 들어오는 물살. 안으로 갈수록 깊다"""
    k = Fog(512, 512, seed=14, ss=2, wob=.6); C = 256; k.fill(flames(C, C, 218, 248, 12, 24, 2, .4), W_[1]); k.fill(ell(C, C, 212), W_[0]); k.fill(ell(C, C, 120), "#195a78")
    def arm(a, r0, r1, w, tw, col): t = np.linspace(0, 1, 500); r = r0+(r1-r0)*t**.8; b = a+tw*t; k.stroke(np.array([pt(C, C, q, z) for q, z in zip(r, b)]), w, col, a=.15, b=.05, peak=.35, wob=0)
    for i in range(5): z = i*72; arm(z, 214, 30, 62, 250, W_[1]); arm(z+7, 212, 34, 42, 246, W_[2]); arm(z+13, 209, 42, 22, 238, W_[3]); arm(z+17, 206, 60, 9, 214, W_[4]); arm(z+44, 196, 60, 6, 190, W_[2])
    k.fill(ell(C, C, 30), "#123c52"); return k
def wave_crest():
    """밀려가는 파도 앞면 (오른쪽으로 간다): 둥글게 부푼 앞면이 하얗게 부서지고, 뒤로 긴 물살이 흐른다"""
    k = Fog(256, 640, seed=15, ss=2, wob=.5); R = random.Random(12); H_ = [0, 74, 188, 268, 392, 478, 562, 640]; F = [R.uniform(.55, 1) for _ in H_]
    def front(x0, amp):                                  # 크기가 제각각인 둥근 물마루
        L = []
        for i in range(len(H_)-1): y0, y1 = H_[i], H_[i+1]; g = amp*F[i]*(.6+.4*(y1-y0)/124); L += [(x0-10, y0, 1 if i == 0 else 0), (x0+g*.72, y0+(y1-y0)*.22), (x0+g, y0+(y1-y0)*.52), (x0+g*.70, y0+(y1-y0)*.82)]
        return L+[(x0-10, 640, 1)]
    def body(x0, amp, back): return front(x0, amp)+[(back, 640, 1), (back, 0, 1)]
    k.fill(body(186, 60, 0), W_[0]); k.fill(body(181, 56, 0), W_[1]); k.fill(body(172, 50, 70), W_[2]); k.fill(body(160, 48, 120), W_[3])
    for i in range(26): y = 10+i*24.6+R.uniform(-7, 7); l = R.uniform(70, 150); x1 = 158+R.uniform(-6, 10); k.stroke([(x1-l, y+R.uniform(-9, 9)), (x1-l*.5, y+R.uniform(-5, 5)), (x1, y)], R.uniform(12, 22), W_[(3, 2, 3, 1)[i % 4]], a=0, b=.7, peak=.85)
    k.fill(front(150, 46)+[(p[0], p[1], 0) for p in ((134, 610), (146, 560), (128, 500), (144, 430), (126, 350), (146, 286), (130, 220), (144, 150), (128, 86), (142, 30))], W_[4])
    for i in range(9): y = 36+i*70+R.uniform(-14, 14); l = R.uniform(46, 84); k.stroke([(144-l, y+R.uniform(-8, 8)), (144-l*.4, y), (152, y+2)], R.uniform(8, 14), W_[4], a=0, b=.8, peak=.9)
    [k.fill(ell(x, y, r), W_[4]) for x, y, r in ((248, 66, 5), (249, 226, 4), (250, 350, 5), (247, 440, 4), (249, 590, 5))]; k.a *= np.clip((np.arange(256*2)/2-6)/96, 0, 1)[None, :, None].astype(np.float32); return k
def rain():
    k = Fog(32, 128, seed=16, ss=6, wob=.1)
    for m, q in LAY[:4]: k.fill([(16, 118-116*(.3+.7*m), 1), (16+6*m, 78), (16+10*m, 106), (16, 106+18*m), (16-10*m, 106), (16-6*m, 78)], W_[q])
    return k
def magnet():
    k = Fog(128, 128, seed=33, ss=4, wob=.2); d = lambda t: [(17+t, 18, 1), (47-t, 18, 1), (47-t, 66), (53-t*.6, 80+t), (64, 85+t), (75+t*.6, 80+t), (81+t, 66), (81+t, 18, 1), (111-t, 18, 1), (111-t, 70), (92-t*.6, 106-t), (64, 115-t), (36+t*.6, 106-t), (17+t, 70)]
    k.fill(d(0), "#a83f33"); k.fill(d(4), "#d9614f"); k.fill(d(10), "#f08a72"); [k.fill(poly((x, 18), (x+30, 18), (x+30, 42), (x, 42)), "#cfd9d4") for x in (17, 81)]; [k.fill(poly((x+4, 22), (x+26, 22), (x+26, 42), (x+4, 42)), "#fbfaf0") for x in (17, 81)]; return k
ITEMS = {"fireball": fireball, "flame_ring": lambda: flame_ring(F_), "flame_ring_blue": lambda: flame_ring(B_), "pillar": lambda: pillar(F_), "pillar_blue": lambda: pillar(B_), "meteor": lambda: meteor(F_, 0), "meteor_blue": lambda: meteor(B_, 0), "jet": jet, "jet_pulse": jet_pulse, "droplet": droplet, "water_blade": water_blade, "vortex": vortex, "wave_crest": wave_crest, "rain_streak": rain, "magnet": magnet}
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__": fog.run(ITEMS, "unify4", 260, 6, "#c3d6c2", n=6)
