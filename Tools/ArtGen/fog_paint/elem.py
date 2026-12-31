"""속성별 몬스터: 몸의 생김새와 눈은 그대로 두고, 등에 진 것과 발치만 맵의 속성을 따른다.
  물 = 발치가 물에 잠기고 물방울이 맺힌다 / 서리 = 눈이 쌓이고 고드름이 달린다 / 불 = 갈라진 틈이 달아오르고 불꽃이 핀다"""
import sys, os; sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog"); sys.path.append("C:/AI/p3d")
import fog; from fog import *
import chars
from chars import antlers
from grass4 import orb
OUT = "C:/AI/out/elem"; os.makedirs(OUT, exist_ok=True); ink.OUT = fog.OUT = OUT
EY = "#ffcf57"; GL = ("#a8641c", "#e39a34", "#ffcf62", "#fff0b4", "#fffbe8")
W_ = ("#2b6f8f", "#3f9cc0", "#86d3e6", "#e6faff"); S_ = ("#a9c4d4", "#d5e4ec", "#f6fbfa"); F_ = ("#b8431f", "#ee7a34", "#ffbf55", "#fff3c8")
FADE = {"water": "#5d93a6", "frost": "#9fb8c6", "fire": "#8d4a35"}; EYEC = [EYE]
def cfade(c, y0, col, k):
    h = c.a.shape[0]; t = (np.clip((np.arange(h)/h-y0)/(1-y0), 0, 1)*k)[:, None, None]; c.a[..., :3] = c.a[..., :3]*(1-t)+np.array(rgb(col), np.float32)/255*c.a[..., 3:]*t
def bob(c, x, y, r):                                      # 물방울·거품
    c.fill(ell(x, y, r), W_[1]); c.fill(ell(x-r*.12, y-r*.14, r*.74), W_[2]); c.fill(ell(x-r*.3, y-r*.34, r*.3), W_[3])
def drop(c, x, y, r, rot=0):                              # 매달린 물방울 (뾰족한 쪽이 위)
    P = lambda m: tf([(0, -1.9*m, 1), (.62*m, -.7*m), (.95*m, .15*m), (0, 1*m), (-.95*m, .15*m), (-.62*m, -.7*m)], x/r, y/r, rot)*r
    c.fill(P(1), W_[1]); c.fill(P(.7)+(-r*.08, r*.05), W_[2]); c.fill(ell(x-r*.3, y+r*.1, r*.22, r*.34), W_[3])
def tide(k, x0, x1, y, amp=6, n=3, ph=0.0, bottom=900):   # 몸의 아래쪽이 물에 잠긴 자리 (몸 안쪽에만 그려진다)
    xs = np.linspace(x0, x1, 60); f = lambda q, a: y+q+np.sin((xs-x0)/(x1-x0)*math.pi*2*n+ph+a)*amp+np.sin((xs-x0)/(x1-x0)*math.pi*5+a*2)*amp*.35
    for q, a, col, op in ((0, 0, W_[2], 1), (5, 0, W_[1], 1), (22, .9, W_[0], .85), (50, 1.7, "#245a78", .7)): u = f(q, a); k.fill(np.concatenate([np.stack([xs, u], 1), [[x1, bottom], [x0, bottom]]]), col, op, wob=0)
    for t, l in ((.24, 16), (.62, 22), (.83, 11)): i = int(t*59); k.stroke([(xs[i]-l, f(13, 0)[i]), (xs[i], f(11, 0)[i]), (xs[i]+l, f(13, 0)[i])], 3.4, W_[3], a=.2, b=.2, wob=0)
def snow(c, pts, depth, seed=1, up=5, lumps=7):           # 윗면을 따라 쌓인 눈. 아래 가장자리는 둥글게 흘러내린다
    p = curve(pts, step=2.0); R = random.Random(seed); t = np.linspace(0, 1, len(p)); n = np.stack([-(np.gradient(p[:, 1])), np.gradient(p[:, 0])], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-6; n[n[:, 1] < 0] *= -1
    e = np.clip(np.minimum(t, 1-t)*7, 0, 1)**.6; w = np.zeros(len(p)); ks = np.linspace(.06, .94, lumps)
    for i, q in enumerate(ks): w = np.maximum(w, np.clip(1-((t-q)/(.62/lumps))**2, 0, 1)**.5*R.uniform(.55, 1.0))
    lo = p+n*(depth*(.34+.66*w)*e)[:, None]; hi = p-n*(up*e)[:, None]
    c.fill(np.concatenate([hi, lo[::-1]]), S_[0]); c.fill(np.concatenate([hi, (p+n*((depth*(.34+.66*w)-3.6)*e).clip(0)[:, None])[::-1]]), S_[1]); c.fill(np.concatenate([hi, (p+n*((depth*(.34+.66*w)*.5-1)*e).clip(0)[:, None])[::-1]]), S_[2])
def pour(c, pts, depth, seed=1, up=4, lumps=6): S = S_[:]; g = globals(); g["S_"] = (W_[0], W_[1], W_[2]); snow(c, pts, depth, seed, up, lumps); g["S_"] = S
def ice(c, x, y, l, w):                                   # 고드름
    c.fill([(x-w, y, 1), (x+w, y, 1), (x+w*.35, y+l*.55), (x, y+l, 1), (x-w*.45, y+l*.5)], "#a4c8db"); c.fill([(x-w*.8, y, 1), (x+w*.1, y, 1), (x-w*.05, y+l*.8, 1), (x-w*.4, y+l*.45)], "#e4f2f7")
def tongue(c, x, y, h, w, lean=0.0, C=F_, n=3):           # 바닥 (x, y)에서 솟는 불꽃 한 갈래
    for m, q in ((1, 1), (.70, 2), (.40, 3))[:n]: H, V, l = h*m, w*m, lean*m; c.fill([(x+l, y-H, 1), (x+V*.42+l*.5, y-H*.56), (x+V*.56, y-H*.20), (x+V*.3, y+V*.10), (x, y+V*.16), (x-V*.3, y+V*.10), (x-V*.56, y-H*.20), (x-V*.24+l*.25, y-H*.50)], C[q], wob=.5)
def fire(c, x, y, k, s=0.0, seed=0):                      # 세 갈래로 핀 불꽃
    tongue(c, x-11*k, y+1, 27*k, 15*k, -5*k+s); tongue(c, x+12*k, y+1, 23*k, 14*k, 6*k+s); tongue(c, x, y+3*k, 44*k, 22*k, s*1.6)
def crack(k, pts, w=5.0):                                 # 안에서 달아오른 틈
    for m, col, op in ((3.4, F_[0], .34), (2.0, F_[0], 1), (1.25, F_[1], 1), (.7, F_[2], 1), (.26, F_[3], 1)): k.stroke(pts, w*m, col, a=.35, b=.12, op=op, peak=.35)
def spark(c, x, y, r): c.fill(ell(x, y, r*1.9), F_[1], .28, wob=0); c.fill(ell(x, y, r), F_[1], wob=0); c.fill(ell(x, y, r*.55), F_[2], wob=0)
def eye(c, x, y, r, f=0):
    if f == 2: c.stroke([(x-r, y-1), (x, y+5), (x+r, y-1)], 6, EYEC[0], a=.5, b=.5)
    else: c.fill(ell(x, y, r, r*1.12, n=80), EYEC[0]); c.fill(ell(x+4, y+3, r*.36, r*.5, n=30), DK)
# ---------------------------------------------------------------- 슬라임
def slime(e, v=0, f=0):
    c = Fog(320, 280, seed=6+v); R = c.R; q = (0, 9, 0)[f]; T_ = lambda P: [(160+(x-160)*(1+q*.006), 264-(264-y)*(1-q*.012))+tuple(z) for x, y, *z in P]; at = lambda x, y: T_([(x, y)])[0][:2]
    if v == 0: B = [(18, 262, 1), (26, 200), (58, 142), (104, 116), (140, 82), (160+q*.6, 46, 1), (182, 84), (214, 116), (264, 146), (292, 204), (302, 262, 1), (262, 252), (226, 264, 1), (190, 252), (150, 266, 1), (106, 252), (62, 264, 1)]; E_ = ((118, 186, 15), (196, 184, 18)); top = [(52, 150), (104, 116), (140, 82), (160+q*.6, 46, 1), (182, 84), (214, 116), (268, 150)]
    else: B = [(14, 262, 1), (22, 214), (60, 172), (120, 152), (190, 148), (256, 168), (298, 212), (308, 262, 1), (250, 252), (200, 264, 1), (150, 252), (96, 266, 1), (52, 252)]; E_ = ((104, 208, 14), (164, 204, 17), (222, 210, 13)); top = [(44, 184), (78, 162), (120, 152), (190, 148), (244, 163), (276, 184)]
    s = (0, 3, 0)[f]
    if e == "fire":
        for x, y, k in (((160+q*.6, 60, 1.05), (92, 124, .62), (236, 130, .72)) if v == 0 else ((92, 164, .78), (166, 154, 1.06), (236, 166, .7))): fire(c, *at(x, y), k, (3, -4, 2)[f])
    inside = None
    if e == "water": inside = lambda k: tide(k, 0, 320, at(0, 232)[1], 5, 2, f*1.4)
    if e == "fire":
        L = ([(150, 268), (138, 240), (152, 222), (142, 206)], [(70, 266), (82, 240), (70, 214), (82, 190)], [(244, 266), (236, 240), (250, 216), (242, 192)], [(82, 240), (104, 232)], [(236, 240), (214, 230)]) if v == 0 else ([(60, 264), (72, 240), (58, 218)], [(136, 266), (130, 246), (142, 232)], [(196, 264), (204, 242), (192, 230)], [(262, 262), (256, 238), (268, 214)])
        inside = lambda k: ([crack(k, T_(p), 4.6) for p in L], k.glow(160, 286, 150, "#c2512a", .55))
    c.part(T_(B), DK, None, inside=inside)
    if e == "water":
        for x, y, r in (((160+q*.6, 40, 8.5), (214, 104, 6), (232, 90, 3.6), (84, 118, 5)) if v == 0 else ((110, 142, 7), (130, 126, 4.2), (214, 140, 8), (236, 128, 4))): bob(c, *at(x, y), r)
        [k_(c, *at(x, y), r) for x, y, r, k_ in (((60, 172, 5, drop), (262, 176, 6, drop)) if v == 0 else ((40, 206, 5, drop), (280, 210, 5.5, drop)))]
    if e == "frost":
        if v: snow(c, T_(top), 25, 6, 5, 6)
        else:
            H = [(50, 152), (102, 111), (138, 78), (160+q*.6, 40, 1), (184, 80), (216, 111), (270, 152)]
            for D, col in (([(258, 158), (246, 152), (232, 164), (214, 146), (200, 158), (184, 130), (170, 142), (158, 122), (144, 140), (130, 130), (114, 156), (96, 146), (80, 164), (64, 156)], S_[0]), ([(256, 153), (246, 147), (232, 158), (214, 140), (200, 151), (184, 124), (170, 135), (158, 114), (144, 133), (130, 124), (114, 149), (96, 140), (80, 158), (66, 151)], S_[1]), ([(250, 146), (232, 146), (214, 128), (198, 134), (182, 108), (168, 114), (158, 94), (146, 112), (132, 110), (114, 134), (98, 130), (80, 148), (64, 150)], S_[2])): c.fill(T_(H+D), col)
        for x, l, w in ((62, 17, 6), (106, 12, 5), (150, 19, 6.5), (226, 17, 6), (262, 11, 5)) if v == 0 else ((96, 18, 6), (150, 11, 5), (200, 17, 6), (252, 11, 5)): ice(c, *at(x, 256), l*.8, w)
    cfade(c, .55, FADE[e], .24 if e == "water" else .5)
    for x, y, r in E_: eye(c, *at(x, y), r, f)
    return c.image(2)
# ---------------------------------------------------------------- 그늘나방
def moth(e, f=0):
    c = Fog(420, 300, seed=8); X, Y = 210, 158; wx, up = ((1, 0), (.8, 24), (.5, 46))[f]; M = lambda P, s: [(X+s*x*wx, Y+y-up*(x/190)**1.0)+tuple(z) for x, y, *z in P]
    SP_, IN = {"water": (W_[1], W_[3]), "frost": ("#b9d3e2", S_[2]), "fire": (F_[1], F_[3])}[e]
    if e == "fire":                                       # 타들어 가는 날개 끝에서 불꽃이 인다
        for s in (-1, 1):
            for x, y, h, w, l in ((178, -92, 40, 25, 3), (150, -106, 48, 28, 0), (120, -100, 38, 24, -4), (94, -92, 28, 18, -6)): p = M([(x, y)], s)[0]; tongue(c, p[0], p[1]+10, h, w*max(wx, .7), s*l+(4, -3, 5)[f])
    for s in (-1, 1):
        E = lambda x, y, a, b, col, k=c: k.fill(ell(X+s*x*wx, Y+y-up*(x/190), a*max(wx, .6), b), col)
        def ins(k, s=s, E=E):
            if e == "fire":                               # 달아오른 가장자리
                for w, col in ((26, F_[0]), (15, F_[1]), (6.5, F_[2])): k.stroke(M([(58, -84), (150, -114), (198, -88, 1), (190, -30), (148, 6), (132, 14, 1), (142, 60), (110, 98, 1), (64, 72)], s), w, col, a=.5, b=.5)
            if e == "frost":
                for w, col in ((30, S_[0]), (20, S_[1]), (9, S_[2])): k.stroke(M([(60, -86), (150, -115), (199, -88, 1), (192, -40)], s), w, col, a=.2, b=.15)
            if e == "water":
                for w, col in ((26, W_[0]), (14, W_[1]), (5.5, W_[2])): k.stroke(M([(166, -4), (132, 14, 1), (142, 60), (110, 99, 1), (64, 72), (24, 30)], s), w, col, a=.4, b=.4)
            E(132, -58, 27, 24, SP_, k); E(132, -58, 15, 13, DK, k); E(136, -62, 5, 5, IN, k); E(96, 46, 14, 16, SP_, k); [k.stroke(M([(30, -14), (80+q*18, -50+q*26)], s), 3, DK2, a=1, b=.2) for q in range(4)]
        c.part(M([(14, -20, 1), (70, -88), (150, -112), (196, -86, 1), (188, -30), (150, 4), (132, 14, 1), (140, 60), (110, 96, 1), (64, 70), (20, 26, 1)], s), DK, None, inside=ins)
        if e == "water": [drop(c, M([(x, y)], s)[0][0], M([(x, y)], s)[0][1]+d, r) for x, y, r, d in ((110, 96, 7, 10+f*4), (142, 60, 4.6, 14), (78, 80, 4, 20-f*3))]
        if e == "frost": [ice(c, M([(x, y)], s)[0][0], M([(x, y)], s)[0][1], l, w) for x, y, l, w in ((112, 90, 20, 5.5), (92, 82, 13, 4.5), (134, 72, 13, 4.5))]
        if e == "fire": [spark(c, M([(x, y)], s)[0][0], M([(x, y)], s)[0][1], r) for x, y, r in ((192, 6, 3.2), (172, 38, 2.4), (138, 104, 3))]
        c.br([(X+s*8, Y-50), (X+s*26, Y-84), (X+s*52, Y-96)], 4, 2); [c.br([(X+s*(18+q*9), Y-72-q*7), (X+s*(14+q*10), Y-90-q*6)], 2.4, 1) for q in range(4)]
        if e != "frost": orb_ = bob if e == "water" else spark; orb_(c, X+s*53, Y-97, 4.6 if e == "water" else 3.6)
    c.part(ell(X, Y+14, 25, 62), DK, None, inside=lambda k: [k.stroke([(X-24, y), (X, y+7), (X+24, y)], 4, {"water": W_[0], "frost": DK2, "fire": F_[0]}[e], a=.6, b=.4) for y in (Y+20, Y+36, Y+52)]); c.part(ell(X, Y-34, 29, 26), DK)
    if e == "frost": snow(c, [(X-25, Y-46), (X-10, Y-59), (X+10, Y-59), (X+25, Y-46)], 11, 3, 3, 3)
    [(c.fill(ell(X+d, Y-34, 10.5, 11.5), EYEC[0]), c.fill(ell(X+d+2, Y-32, 3.4, 5), DK)) for d in (-12.5, 12.5)]; return c.image(2)
# ---------------------------------------------------------------- 바위 골렘
CR = ([(96, 250), (150, 268), (176, 252), (214, 280), (272, 270), (330, 246)], [(214, 280), (206, 316), (226, 350)], [(150, 268), (134, 306)])
def golem(e, f=0):
    c = Fog(420, 440, seed=11); w = (0, 1, -1)[f]; a = w*3
    for x, d in ((150, w), (270, -w)): y = 420-max(0, d)*16; c.part([(x-38, 330, 1), (x+38, 330, 1), (x+44, y-20), (x+34, y, 1), (x-36, y, 1), (x-46, y-22)], DK3, None, inside=(lambda k: tide(k, 90, 340, 386, 4, 3, w*1.2)) if e == "water" else (lambda k, x=x: crack(k, [(x-6, 424), (x+4, 396), (x-8, 372)], 5)) if e == "fire" else None)
    if e == "frost": [ice(c, x, 414, 15, 5) for x in (126, 172, 250, 292)]
    for s in (-1, 1):
        h = w*s*12; c.part([(210+s*104, 176), (210+s*158, 186), (210+s*182, 246), (210+s*186, 306+h), (210+s*150, 316+h), (210+s*132, 250)], DK, None, inside=(lambda k, s=s, h=h: crack(k, [(210+s*166, 214), (210+s*150, 244), (210+s*168, 278+h)], 5)) if e == "fire" else None)
        c.part([(210+s*138, 296+h, 1), (210+s*176, 286+h), (210+s*200, 318+h), (210+s*196, 366+h), (210+s*160, 382+h, 1), (210+s*126, 362+h), (210+s*122, 322+h)], DK3, None, inside=(lambda k, h=h: tide(k, 0, 420, 342+h, 4, 4, w)) if e == "water" else None); [c.stroke([(210+s*(148+q*18), 352+h), (210+s*(150+q*18), 372+h)], 4, F_[1] if e == "fire" else W_[2] if e == "water" else DK2, a=1, b=.4) for q in range(3)]
        if e == "frost": [ice(c, 210+s*x, 372+h-(x-160)**2*.012, l, 5) for x, l in ((146, 17), (164, 24), (184, 15))]
        if e == "water": drop(c, 210+s*160, 396+h, 6); drop(c, 210+s*182, 388+h, 4)
    if e == "fire": [fire(c, x, y, k, (3, -4, 4)[f]) for x, y, k in ((104, 148, 1.15), (140, 126, .8), (322, 150, 1.25), (286, 124, .8))]
    def ins(k):
        for p in CR: (crack(k, p, 6.5) if e == "fire" else k.stroke(p, 5, DK2, a=.4, b=.3))
        if e == "water":                                  # 갈라진 틈마다 물이 배어 나온다
            for p in CR: [k.stroke(p, 6.5*m, col, a=.35, b=.15, peak=.35) for m, col in ((2.0, W_[0]), (1.25, W_[1]), (.6, W_[2]))]
        if e != "fire": [k.fill(ell(x, y, m, n), DK2, .5) for x, y, m, n in ((128, 190, 16, 9), (300, 200, 12, 7), (276, 318, 15, 8))]
    c.part([(72, 266), (66, 206), (92, 148), (148, 116), (214, 106), (284, 118), (334, 156), (354, 214), (344, 282), (312, 336), (250, 356), (170, 356), (104, 332)], DK, None, inside=ins)
    if e == "frost": snow(c, [(66, 206), (92, 148), (148, 116), (214, 106), (284, 118), (334, 156), (354, 214)], 27, 9, 6, 9)
    if e == "water":
        pour(c, [(66, 206), (92, 148), (148, 116), (214, 106), (284, 118), (334, 156), (354, 214)], 40, 9, 4, 9); [drop(c, x, y, r) for x, y, r in ((92, 218, 6), (318, 224, 7), (146, 186, 5))]
        [bob(c, x, y, r) for x, y, r in ((118, 116, 6), (104, 130, 4), (318, 118, 7), (334, 134, 4.5))]
    c.part([(152, 150), (160, 104), (184, 84), (214, 78), (246, 86), (268, 108), (274, 152), (260, 190), (212, 202), (166, 188)], DK3)
    if e == "water":                                      # 정수리에 고인 물이 넘친다
        pour(c, [(154, 126), (163, 98), (186, 83), (214, 78), (246, 86), (267, 104), (273, 128)], 27, 4, 5, 5)
        c.stroke([(190, 88), (212, 83), (232, 88)], 3.4, W_[3], a=.2, b=.2); drop(c, 214+a, 58-(0, 5, 2)[f], 10)
    if e == "frost": snow(c, [(154, 122), (164, 98), (186, 83), (214, 78), (246, 86), (266, 104), (272, 124)], 22, 4, 6, 5)
    cfade(c, .6, FADE[e], .16 if e == "water" else .5); [(c.fill(ell(x, 142, 14, 15, n=80), EYEC[0]), c.fill(ell(x+3, 145, 5, 7), DK)) for x in (190, 238)]; c.stroke([(172, 118), (190, 124), (204, 122)], 5, F_[0] if e == "fire" else DK2, a=.4, b=.4); c.stroke([(222, 122), (238, 124), (256, 118)], 5, F_[0] if e == "fire" else DK2, a=.4, b=.4)
    if e == "frost":                                      # 잎이 다 진 어린나무
        c.br([(212, 80), (210+a*.4, 54), (216+a, 22)], 10, 4, "#5a4a42"); c.br([(212, 58), (234+a, 36)], 6, 2.5, "#5a4a42"); c.br([(211, 48), (194+a, 28)], 5, 2, "#5a4a42"); [c.fill(ell(x+a, y, r, r*.62), S_[2]) for x, y, r in ((216, 21, 6), (235, 35, 6), (194, 27, 5))]
    if e == "fire": c.fill([(184, 88), (198, 76), (214, 73), (232, 77), (246, 88), (214, 97)], F_[0]); fire(c, 214, 86, 1.25, (3, -5, 5)[f])
    return c.image(2)
# ---------------------------------------------------------------- 정예: 속성 몸 + 금빛 눈 + 뿔
def horns(e, w, h, X, Y, k, ss=3, tips=True, wt=1.0):
    c = Fog(w, h, seed=12, ss=ss, wob=.6); old = chars.leaf; chars.leaf = lambda *z, **q: None
    try:
        for s in (-1, 1):
            antlers(c, X, Y, s, k, DK, 0); P = lambda x, y: (X+s*x*k, Y+y*k)
            for x, y in ((120, -80), (170, -130), (76, -110), (206, -70), (60, -50)):
                p = P(x, y)
                if e == "water": drop(c, p[0], p[1]+17*k, 6.6*k*wt)
                if e == "fire": tongue(c, p[0], p[1]+3*k, 30*k*wt, 15*k*wt, s*4*k)
            if e == "frost":
                for p, d in (([(78, -62), (104, -76), (128, -88)], 13), ([(134, -92), (154, -112), (170, -136)], 12), ([(150, -86), (180, -80), (208, -73)], 11), ([(54, -154), (66, -138), (74, -120)], 8)): snow(c, [P(*q) for q in (p if s > 0 else p[::-1])], d*k*wt, int(d), 4*k, 3)
            for x, y, r in ((176, -204, 9), (50, -164, 7), (234, -98, 7.5), (146, -194, 7), (214, -208, 7), (66, -160, 5)): orb(c, X+s*x*k, Y+y*k, r*max(k, .55), GL[1:4])
    finally: chars.leaf = old
    return c.image(2)
def gold(fn, *a):
    EYEC[0] = EY
    try: return fn(*a)
    finally: EYEC[0] = EYE
def merge(body, hornimg, dx, dy, W, H, bx, by): im = Image.new("RGBA", (W, H)); im.alpha_composite(hornimg, (dx, dy)); im.alpha_composite(body, (bx, by)); return im
def e_slime(e, f): b = gold(slime, e, 0, f); q = (0, 14, 0)[f]; h = horns(e, 460, 300, 230, 238, .78); return square(merge(b, h, 0, 60+q, 920, 1000, 140, 420), 384, 460, 948, .40)
def e_moth(e, f): b = gold(moth, e, f); h = horns(e, 420, 330, 210, 250, .74); return square(merge(b, h, 0, 40, 840, 960, 0, 340), 384, 420, 780, .43, .74)
def e_golem(e, f): b = gold(golem, e, f); h = horns(e, 460, 360, 230, 280, 1.0); return square(merge(b, h, 0, 0, 920, 1280, 40, 380), 448, 464, 1220, .335)
# ---------------------------------------------------------------- 이끼뿔 (물·서리)
def boss(e, f=0):
    c = Fog(640, 724, seed=12, ss=2); c.oy = 22; R = random.Random(3); X = 320; w = (0, 1, -1)[f]; y0 = 234+(0, 4, 2)[f]
    old = chars.leaf; chars.leaf = lambda *z, **q: None; [antlers(c, X, y0, s, 1.14, DK, 1) for s in (-1, 1)]; chars.leaf = old
    for s in (-1, 1):
        P = lambda x, y: (X+s*x*1.14, y0+y*1.14)
        if e == "water": [drop(c, P(x, y)[0], P(x, y)[1]+18, r) for x, y, r in ((120, -80, 8), (170, -130, 6.5), (76, -110, 6.5), (206, -70, 7.5), (60, -50, 6))]
        else: [snow(c, [P(*q) for q in (p if s > 0 else p[::-1])], d, int(d), 5, 3) for p, d in (([(74, -60), (104, -76), (130, -89)], 15), ([(134, -92), (154, -112), (171, -138)], 13), ([(150, -86), (180, -80), (210, -73)], 12), ([(54, -154), (66, -138), (74, -118)], 9))]
    for x, d in ((112, -w), (176, w), (464, -w), (528, w)): y = 690-max(0, d)*20; c.br([(x, 500), (x-4, 600), (x, y-8)], 58, 36); c.fill([(x-20, y-18, 1), (x+20, y-18, 1), (x+27, y, 1), (x-27, y, 1)], DK3)
    fur = lambda k: [k.stroke([(x+(y//46 % 2)*15, y), (x+4+(y//46 % 2)*15, y+26)], 5, DK2, a=.4, b=.2) for x in range(74, 580, 30) for y in range(340, 620, 46) if (x*y) % 7 < 5]
    def ins(k):
        fur(k)
        if e == "water":
            tide(k, 40, 600, 572, 9, 4, w*1.1)
    c.part([(54, 580), (54, 448), (108, 330), (204, 270), (320, 252), (436, 270), (532, 330), (586, 448), (586, 580), (510, 630), (320, 644), (130, 630)], DK, None, inside=ins)
    if e == "water":                                      # 등에 고인 웅덩이와 부들
        for s in (-1, 1):
            for x, y, h, l in ((120, 266, 74, -4), (146, 270, 98, 5), (176, 284, 70, 10), (228, 330, 76, 16)): c.br([(X+s*x, y+8), (X+s*(x+l*.4), y-h*.5), (X+s*(x+l), y-h)], 5, 3, "#3f6f78"); c.fill(ell(X+s*(x+l*.92), y-h+8, 7, 19, s*8), "#7a4a34"); c.fill(ell(X+s*(x+l*.92)-2, y-h+3, 3, 11, s*8), "#a0674a"); c.br([(X+s*(x+l), y-h-10), (X+s*(x+l*1.1), y-h-20)], 2.4, 1.2, "#3f6f78")
            [bob(c, X+s*x, y, r) for x, y, r in ((196, 268, 8), (248, 322, 7), (262, 344, 4.5))]
        pour(c, [(54, 440), (108, 330), (204, 270), (320, 252), (436, 270), (532, 330), (586, 440)], 74, 6, 7, 11); [drop(c, x, y, r) for x, y, r in ((112, 430, 9), (182, 392, 7), (470, 398, 7), (536, 436, 10))]
    else:
        for x, y, h in ((120, 330, 66), (164, 296, 50), (500, 304, 58), (540, 356, 44)):
            c.fill([(x, y-h, 1), (x+h*.32, y+4, 1), (x-h*.32, y+4, 1)], "#35524c")
            for q in (2, 1, 0): c.fill([(x, y-h*(1-q*.26), 1), (x+h*(.18+q*.09), y-h*(.60-q*.26), 1), (x-h*(.18+q*.09), y-h*(.60-q*.26), 1)], ("#4d6d74", "#46656e", "#3d5b66")[q]); c.fill([(x, y-h*(1-q*.26), 1), (x+h*(.10+q*.05), y-h*(.77-q*.26)), (x, y-h*(.72-q*.26)), (x-h*(.10+q*.05), y-h*(.77-q*.26))], S_[2])
        snow(c, [(54, 440), (108, 330), (204, 270), (320, 252), (436, 270), (532, 330), (586, 440)], 46, 6, 8, 12); [ice(c, x, y, l, 8) for x, y, l in ((96, 612, 30), (150, 628, 42), (206, 634, 28), (286, 640, 36), (372, 640, 28), (440, 634, 44), (500, 626, 30), (546, 610, 24))]
    c.part([(228, 246), (250, 206), (320, 192), (390, 206), (412, 246), (396, 338), (362, 420), (320, 444), (278, 420), (244, 338)], DK3); [c.part([(X+s*78, 230, 1), (X+s*140, 200), (X+s*176, 224, 1), (X+s*126, 264), (X+s*78, 266, 1)], DK3) for s in (-1, 1)]
    if e == "frost": snow(c, [(234, 240), (252, 206), (320, 192), (388, 206), (406, 240)], 26, 8, 7, 5); [snow(c, ([(X+s*92, 220), (X+s*140, 201), (X+s*170, 220)] if s > 0 else [(X-170, 220), (X-140, 201), (X-92, 220)]), 14, 3, 5, 3) for s in (-1, 1)]
    for s in (-1, 1):
        x, y = X+s*45, 298; c.fill(ell(x, y, 25, 28, n=120), "#ffcf6a", .35); c.fill(ell(x, y, 21, 24, n=120), EYE); c.fill(ell(x+3, y+4, 7.5, 11, n=50), DK); c.stroke([(X+s*18, 398), (X+s*24, 408)], 7, DK2, a=.6, b=.5)
    if e == "water": drop(c, 320, 462, 9); drop(c, 304, 452, 5)
    else: ice(c, 320, 436, 26, 7); ice(c, 300, 430, 16, 5.5); ice(c, 340, 430, 18, 5.5)
    return fade(c.image(1.5), .62, FADE[e], .22 if e == "water" else .5)
EL = ("water", "frost", "fire"); TAG = {"water": "w", "frost": "f", "fire": "h"}
IT = {}
for e in EL:
    t = TAG[e]
    for f in range(3):
        for v in (0, 1): IT[f"slime_{t}{v}{f}"] = lambda e=e, v=v, f=f: square(slime(e, v, f), 256, 320, 528, .37)
        IT[f"moth_{t}{f}"] = lambda e=e, f=f: square(moth(e, f), 256, 420, 520, .31, .74); IT[f"golem_{t}{f}"] = lambda e=e, f=f: square(golem(e, f), 320, 424, 840, .335)
        IT[f"elite_slime_{t}{f}"] = lambda e=e, f=f: e_slime(e, f); IT[f"elite_moth_{t}{f}"] = lambda e=e, f=f: e_moth(e, f); IT[f"elite_golem_{t}{f}"] = lambda e=e, f=f: e_golem(e, f)
        if e != "fire": IT[f"boss_{t}{f}"] = lambda e=e, f=f: square(boss(e, f), 640, 480, 1068, .545)
def job(n): IT[n]().save(f"{OUT}/{n}.png")
if __name__ == "__main__":
    import time; from multiprocessing import Pool; t = time.time(); N = [n for n in IT if len(sys.argv) < 2 or any(a in n for a in sys.argv[1:])]
    with Pool(8) as p: p.map(job, N, chunksize=1)
    print(len(N), round(time.time()-t, 1))
