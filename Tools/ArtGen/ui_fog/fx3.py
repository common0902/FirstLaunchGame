"""전투 이펙트 3차. 원소마다 터지는 모양이 다르다: 불은 휘감는 불꽃, 물은 왕관처럼 튀는 물보라, 풀은 흩날리는 잎. 흰 그림은 게임에서 색을 입힌다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
import magic as M; flames, pt = M.flames, M.pt
OUT = "C:/AI/out/fog3"; os.makedirs(OUT, exist_ok=True); ink.OUT = fog.OUT = OUT; W = "#ffffff"
F_ = ("#b8431c", "#e8662c", "#ffab3d", "#ffe08a", "#fff8dc"); B_ = ("#2447a8", "#3f78e6", "#74b6fa", "#c0e8ff", "#f6fdff")
def P(cx, cy, r, a): a = math.radians(a); return cx+math.cos(a)*r, cy+math.sin(a)*r
def lick(k, cx, cy, a, r0, r1, w, lean, col=W):          # 끝이 휘는 불꽃 혀. 각도 a에서 r0부터 r1까지, lean만큼 휜다
    m = r0+(r1-r0)*.5; k.fill([(*P(cx, cy, r0, a), 1), P(cx, cy, m, a-w+lean*.3), (*P(cx, cy, r1, a+lean), 1), P(cx, cy, m, a+w+lean*.45)], col)
def dotsat(k, L, col=W): [k.fill(ell(*P(192, 192, r, a), q), col) for a, r, q in L]
C2 = 192
def wisp(k, a, r, l, w, lift, col=W, cut=False):          # 양끝이 가늘고 휘도는 불꽃 한 가닥. 각도 a, 반지름 r에서 l도만큼 돌며 lift만큼 바깥으로 벌어진다
    t = np.linspace(0, 1, 26); A = np.radians(a+l*t); R_ = r+lift*t**1.4; h = w*np.sin(np.pi*t**.75)**1.1; o = np.stack([C2+np.cos(A)*(R_+h), C2+np.sin(A)*(R_+h)], 1); q = np.stack([C2+np.cos(A)*(R_-h*.8), C2+np.sin(A)*(R_-h*.8)], 1); L = np.concatenate([o, q[::-1]]); k.cut(L, wob=.4) if cut else k.fill(L, col)
def fire(l, f):
    k = Fog(384, 384, seed=7+f, ss=2, wob=.8); c = C2; R = random.Random(90+f+(9 if l == "b" else 0))
    def swirl(n, r0, r1, l, w, lift): [wisp(k, i*360/n+R.uniform(-9, 9), R.uniform(r0, r1), l*R.uniform(.7, 1.2), w*R.uniform(.7, 1.15), lift, cut=True) for i in range(n)]
    if l == "a":
        if f == 0: k.fill(flames(c, c, 84, 138, 11, 20, 2), W); swirl(5, 40, 70, 60, 5, 26)
        if f == 1: k.fill(flames(c, c, 122, 187, 13, 24, 3), W); swirl(7, 52, 78, 62, 8, 40); swirl(6, 92, 112, 44, 6, 26); dotsat(k, ((14, 184, 6), (98, 186, 5), (171, 184, 7), (246, 186, 5), (318, 184, 6)))
        if f == 2: k.fill(flames(c, c, 138, 189, 13, 26, 3, phase=8), W); k.cut(flames(c, c, 92, 134, 12, 20, 6), wob=.6); swirl(8, 134, 146, 32, 5, 16); dotsat(k, ((34, 186, 5), (140, 187, 6), (262, 186, 5)))
        if f == 3: [wisp(k, i*30+(i*17 % 13), 140+(i*37 % 16), 25+(i*11 % 12), 8-(i % 3)*1.6, 26) for i in range(12)]; dotsat(k, ((8, 180, 4), (69, 172, 3), (133, 184, 5), (205, 176, 3), (287, 182, 4)))
        if f == 4: [wisp(k, i*40+(i*23 % 19), 162+(i*29 % 10), 17+(i*7 % 8), 3.8, 14) for i in range(9)]; dotsat(k, ((22, 186, 2.6), (118, 187, 3), (230, 186, 2.6), (300, 187, 3)))
    else:
        if f == 0: k.fill(flames(c, c, 60, 102, 10, 18, 5), W)
        if f == 1: k.fill(flames(c, c, 88, 146, 12, 24, 6), W); swirl(6, 34, 52, 74, 7, 38); swirl(6, 74, 86, 40, 5, 24)
        if f == 2: k.fill(flames(c, c, 112, 158, 12, 26, 6, phase=9), W); k.cut(flames(c, c, 84, 120, 12, 22, 4), wob=.6); swirl(7, 116, 124, 30, 4, 14)
        if f == 3: [wisp(k, i*40+(i*19 % 13), 122+(i*31 % 14), 22+(i*13 % 10), 5, 20) for i in range(9)]
    return k
def drop(k, x, y, r, a, L=2.1, col=W):                   # 뒤로 꼬리가 달린 물방울
    k.fill(tf([(r, 0), (r*.62, r*.8), (-r*.5, r*.62), (-r*L, 0, 1), (-r*.5, -r*.62), (r*.62, -r*.8)], x, y, a), col)
def crown(k, r0, r1, n, seed, ball, col=W):              # 길이가 제각각인 물줄기. 가늘어지다 끝에 물방울이 맺힌다
    R = random.Random(seed); L = []; T = []
    for i in range(n):
        s_ = 360/n; a = (i+.5)*s_+R.uniform(-.18, .18)*s_; u = r0+(r1-r0)*(R.uniform(.72, 1.0) if i % 2 else R.uniform(.3, .55)); b = r0+(u-r0)*.5; L += [P(C2, C2, r0*R.uniform(.93, 1.0), i*s_), P(C2, C2, b, a-s_*.13), (*P(C2, C2, u, a), 1), P(C2, C2, b, a+s_*.13)]; i % 2 and T.append((a, u))
    k.fill(L, col); [k.fill(ell(*P(C2, C2, u-2, a), ball*.55), col) for a, u in T]
def water(l, f):
    k = Fog(384, 384, seed=17+f, ss=2, wob=.7); c = C2
    if l == "a":
        if f == 0: crown(k, 82, 138, 14, 1, 11)
        if f == 1: crown(k, 116, 186, 18, 2, 13); [drop(k, *P(c, c, 180, a), 7, a) for a in (18, 96, 170, 243, 320)]
        if f == 2: crown(k, 142, 186, 20, 3, 12); k.cut(tf(shape(flames(c, c, 124, 104, 9, 4, 5)), 0, 0), wob=1); [drop(k, *P(c, c, 180, a), 8, a) for a in (4, 62, 121, 185, 236, 300)]
        if f == 3: [drop(k, *P(c, c, 150+(i*37 % 32), i*27.7+(i*13 % 9)), 7+(i*5 % 6), i*27.7+(i*13 % 9), 2.6) for i in range(13)]; k.rim(ell(c, c, 128, 127), 7, W, .3)
        if f == 4: [drop(k, *P(c, c, 172+(i*29 % 12), i*45+(i*23 % 19)+10), 5+(i % 3), i*45+(i*23 % 19)+10, 1.8) for i in range(8)]; k.rim(ell(c, c, 146, 145), 3.5, W, .2)
    else:
        if f == 0: crown(k, 56, 96, 12, 5, 9)
        if f == 1: crown(k, 82, 134, 16, 6, 10)
        if f == 2: crown(k, 110, 146, 16, 7, 8); k.cut(tf(shape(flames(c, c, 98, 82, 8, 4, 6)), 0, 0), wob=1)
        if f == 3: [drop(k, *P(c, c, 118+(i*31 % 24), i*40+(i*17 % 13)+15), 6+(i % 3), i*40+(i*17 % 13)+15, 2.0) for i in range(9)]
    return k
def leafs(k, n, r, l, w, seed, col=W, spin=22):          # 가운데에서 퍼지는 잎
    R = random.Random(seed)
    for i in range(n): a = i*360/n+R.uniform(-9, 9); q = r+R.uniform(-10, 10); x, y = P(C2, C2, q, a); leaf(k, x, y, l*R.uniform(.82, 1.08), w, a+spin+R.uniform(-14, 14), col)
def grass(l, f):
    k = Fog(384, 384, seed=27+f, ss=2, wob=.5)
    if l == "a": f == 0 and leafs(k, 11, 26, 88, 17, 1); f == 1 and leafs(k, 14, 62, 106, 19, 2); f == 2 and leafs(k, 14, 104, 74, 15, 3, spin=30); f == 3 and leafs(k, 12, 138, 46, 10, 4, spin=48); f == 4 and leafs(k, 9, 162, 26, 6, 5, spin=66)
    else: f == 0 and leafs(k, 9, 12, 66, 13, 6, spin=10); f == 1 and leafs(k, 11, 36, 82, 14, 7, spin=12); f == 2 and leafs(k, 10, 84, 50, 10, 8, spin=20); f == 3 and leafs(k, 8, 122, 26, 6, 9, spin=40)
    return k
def band(a0, a1, r1, th, n=140, pk=.55, cx=256, cy=256, blunt=.75):
    t = np.linspace(0, 1, n); a = np.radians(a0+(a1-a0)*t); w = np.where(t < pk, t/pk, (1-t)/(1-pk)); w = np.sin(np.clip(w, 0, 1)*math.pi/2)**blunt*th; o = np.stack([cx+np.cos(a)*r1, cy+np.sin(a)*r1], 1); i = np.stack([cx+np.cos(a)*(r1-w), cy+np.sin(a)*(r1-w)], 1); return np.concatenate([o, i[::-1]])
SZ = 640; SC = SZ/2
def comma(cx, cy, a0, a1, r, th, pk, n, L, back, seed, m=1.0, jit=.35, closed=False):
    """휘두른 자국 한 겹. 바깥은 매끈한 호, 안쪽은 휘두른 반대쪽으로 누운 불꽃 혀. th=가장 두꺼운 곳, L=혀 길이, back=뒤로 눕는 각도"""
    R = random.Random(seed); T = np.linspace(a0, a1, 160); o = np.stack([cx+np.cos(np.radians(T))*r, cy+np.sin(np.radians(T))*r], 1)
    def w(u): v = 1.0 if closed else math.sin(np.clip(u/pk if u < pk else (1-u)/(1-pk), 0, 1)*math.pi/2)**.7; return v
    q = []; st = (a1-a0)/n
    for i in range(n):
        u0, u1 = i/n, (i+.62)/n; g = (1-jit*R.random())*(1 if i % 2 else .7); b0, b1 = r-th*m*w(u0), r-th*m*w(min(1, u1)); l = L*m*w((i+.5)/n)*g; a = a0+i*st
        q += [(*P(cx, cy, b0, a), 1), P(cx, cy, b0-l*.5, a-back*.25), (*P(cx, cy, b0-l, a-back*w((i+.5)/n)), 1), P(cx, cy, (b0+b1)/2-l*.42, a+st*.36-back*.22), P(cx, cy, b1, a+st*.8)]
    q = curve(q+[(*(P(cx, cy, r-th*m*w(1), a1)), 1)], False, 2.0); return np.concatenate([o, q[::-1]])
SZ = 640; SC = SZ/2
LAY = ((1.0, 0), (.80, 1), (.58, 2), (.36, 3), (.19, 4))
def fan(c, f):
    """180도 부채꼴. 바깥은 하얗게 달아오른 칼날, 안쪽은 뒤로 끌리는 불꽃"""
    k = Fog(SZ, SZ, seed=8+f, ss=2, wob=.8); a0, a1, th, pk, n, L = ((-92, 12, 88, .74, 6, 78), (-92, 90, 150, .66, 10, 118), (-88, 94, 128, .64, 10, 140), (-34, 97, 74, .62, 7, 118), (36, 99, 30, .6, 4, 60))[f]; r = 300; back = (15, 22, 28, 28, 20)[f]
    for i in range((4, 8, 7, 4, 0)[f]):                  # 칼날 바깥으로 튀는 불꽃
        u = (i+.9)/((4, 8, 7, 4, 1)[f]+.8); lick(k, SC, SC, a0+(a1-a0)*u, r-8, r+8+9*math.sin(u*math.pi), 3.4, -9, c[1])
    for m, q in LAY[:5 if f < 3 else 4]: k.fill(comma(SC, SC, a0+(1-m)*9, a1-(1-m)*5, r-(1-m)*13, th, pk, max(3, round(n*(.72+.28*m))), L, back, 11+q, m), c[q])
    if f >= 2:                                           # 부서지며 결이 갈라진다
        for q, x in enumerate(((-30, 22, 58), (4, 38, 66, 84), (50, 66, 82))[f-2]): k.cut(comma(SC, SC, x-24, x+15, r-34-(q % 3)*24, 13, .5, 3, 8, 4, 40+q), wob=.6)
    [k.fill(ell(*P(SC, SC, q, a), z), c[2]) for a, q, z in (((-30, 160, 6), (2, 190, 5)), ((52, 92, 7), (8, 66, 5), (-44, 92, 6), (80, 126, 6)), ((62, 84, 7), (20, 52, 5), (-50, 100, 5), (88, 110, 6)), ((58, 118, 6), (20, 130, 5), (90, 160, 5)), ((64, 214, 5), (88, 200, 5)))[f]]
    return k
def spin(c, f):
    """한 바퀴 도는 불의 고리. 이음매가 없다"""
    S = 768; k = Fog(S, S, seed=50+f, ss=2, wob=.8); m_ = S/2; r = (348, 360, 364, 366)[f]; th = (74, 70, 48, 22)[f]; L = (70, 104, 112, 84)[f]; ph = f*8
    [lick(k, m_, m_, i*18+ph, r-8, r+16, 3.0, -7, c[1]) for i in range(20)]
    for m, q in LAY[:(5, 5, 4, 3)[f]]: k.fill(comma(m_, m_, ph, ph+360, r-(1-m)*12, th, .5, round(26*(.75+.25*m)), L, 17, 60+q, m, closed=True), c[q])
    if f >= 2: [k.cut(comma(m_, m_, x-17, x+17, r-20-(i % 3)*13, 9, .5, 3, 5, 3, 70+i), wob=.5) for i, x in enumerate(range(0, 360, 40 if f == 2 else 26))]
    return k
def wave(c):                                             # 날아가는 검기: 초승달 + 뒤로 길게 끌리는 불꽃. 겹마다 같은 불꽃을 안쪽으로 줄여 그린다
    k = Fog(320, 448, seed=9, ss=2, wob=.8); cx, cy, r = 84, 224, 212; n = 9; R = random.Random(23)
    T_ = [((1.0 if i % 2 == 0 else .55)*R.uniform(.75, 1.15), R.uniform(-26, 26), R.uniform(.3, .7)) for i in range(n)]      # 길이, 끝이 휘는 쪽, 뿌리가 갈라지는 자리
    for m, q in LAY:
        a = 84-(1-m)*22; ro = r-(1-m)*13; t = np.radians(np.linspace(-a, a, 120)); o = np.stack([cx+np.cos(t)*ro, cy+np.sin(t)*ro], 1); Q = []
        def at(u): b = math.radians(-a+2*a*u); w = max(0, math.sin(u*math.pi))**.6; return cx+math.cos(b)*(ro-84*m*w), cy+math.sin(b)*(ro-26*m*w), w
        for i in range(n):
            x0, y0, w0 = at(i/n); g, bend, sp = T_[i]; xm, ym, w = at((i+.5)/n); l = 150*g*w*m; h = abs(at((i+1)/n)[1]-y0); Q += [(x0-(0 if i == 0 else 22*w0*m*T_[i-1][2]), y0, 0 if 0 < i else 1)]
            Q += [(xm-l*.42, ym-h*.24+bend*.55*m), (xm-l, ym+bend*m*1.25+(ym-cy)*.05, 1), (xm-l*.36, ym+h*.22+bend*.30*m)]
        x1, y1, _ = at(1); Q.append((x1, y1, 1)); k.fill(np.concatenate([o, curve(Q, False, 2.0)[::-1]]), c[q])
    [k.fill(ell(x, y, z), c[2]) for x, y, z in ((34, 92, 6), (12, 176, 5), (18, 286, 6), (50, 366, 5))]; return k
def tail(c, f):                                          # 화염구 뒤에 남는 불꽃 자락 (왼쪽으로 끌린다)
    k = Fog(256, 160, seed=70+f, ss=3, wob=.7); L, h = ((214, 50), (190, 40), (140, 26), (84, 13))[f]; x1 = 244
    for q, col in ((1, c[1]), (.72, c[2]), (.42, c[3])): H_ = h*q; l = L*(.35+.65*q); k.fill([(x1-(1-q)*10, 80), (x1-l*.12, 80-H_), (x1-l*.5, 80-H_*.8), (x1-l*.86, 80-H_*(1.2 if f % 2 else .3), 1), (x1-l*.6, 80-H_*.1), (x1-l, 80+H_*(.2 if f % 2 else .9), 1), (x1-l*.5, 80+H_*.85), (x1-l*.12, 80+H_)], col)
    return k
def core(): k = Fog(384, 384, seed=61, ss=2, wob=.8); k.fill(flames(192, 192, 92, 186, 11, 26, 8), W); return k     # 폭발 한가운데의 하얗게 달아오른 불꽃
def twinkle(): k = Fog(96, 96, seed=5, ss=5, wob=0); k.fill([(48, 2, 1), (54, 42), (94, 48, 1), (54, 54), (48, 94, 1), (42, 54), (2, 48, 1), (42, 42)], W); return k
def pleaf(): k = Fog(64, 64, seed=6, ss=5, wob=.2); leaf(k, 6, 40, 54, 14, -14, W); k.cutstroke([(12, 39), (34, 33), (52, 28)], 3, .55); return k
def pdrop(): k = Fog(64, 64, seed=7, ss=5, wob=0); k.fill([(58, 32), (50, 47), (32, 47), (4, 32, 1), (32, 17), (50, 17)], W); return k
def splash(f):                                           # 바닥에 튀는 작은 물보라 (옆에서 본 모습): 얇은 물막이 솟았다가 끝이 찢어진다
    c = M.W_; k = Fog(192, 160, seed=40+f, ss=4, wob=.4); y = 124; w = (40, 58, 74, 84)[f]; h = (34, 74, 58, 0)[f]
    def sheet(w, h, dip, n, col, seed, up=0):            # 아랫변은 바닥에 닿은 타원, 윗변은 바깥으로 벌어지며 찢어진 물막
        R = random.Random(seed); L = [(96-w, y-up, 1), (96-w*.6, y+dip-up), (96, y+dip*1.25-up), (96+w*.6, y+dip-up), (96+w, y-up, 1)]
        for i in range(n):
            u = 1-2*(i+.5)/n+R.uniform(-.1, .1)/n; q = h*(1-.45*u*u)*(R.uniform(.82, 1.05) if (i+seed) % 2 else R.uniform(.45, .62)); x = 96+u*(w+h*.34); v = 1-2*(i+1)/n
            L += [(96+u*w+w*.5/n, y-up-q*.42), (x, y-up-q, 1), (96+u*w-w*.5/n, y-up-q*.42)]
            if i < n-1: L.append((96+v*w, y-up-h*.16))
            if q > h*.7 and f: drop(k, x+u*5, y-up-q-(7, 7, 13)[f], (0, 4.6, 4)[f], -90+u*48, 1.7, c[4])
        k.fill(L, col)
    if f < 3: sheet(w, h, -5, 6, c[2], 3+f, 3); sheet(w, h*.66, 13, 5, c[3], 8+f); k.stroke([(96-w*.7, y+6), (96, y+13), (96+w*.6, y+8)], 4, c[4], a=.2)
    if f == 2: k.cut(ell(96, y-3, 40, 9), wob=.8); k.cut(ell(70, y-20, 6, 9)); k.cut(ell(126, y-16, 5, 8))
    if f == 3: k.rim(ell(96, y+4, w, w*.2), 4, c[3], .7); [drop(k, 96+u*84, y-20-20*(1-abs(u)), 4.4, 90-u*30, 1.6, c[3]) for u in (-.85, -.35, .25, .8)]
    return k
ITEMS = {}
for n, fn in (("fire", fire), ("water", water), ("grass", grass)):
    ITEMS.update({f"boom_{n}_a{f}": (lambda fn=fn, f=f: fn("a", f)) for f in range(5)}); ITEMS.update({f"boom_{n}_b{f}": (lambda fn=fn, f=f: fn("b", f)) for f in range(4)})
for n, c in (("fire", F_), ("blue", B_)):
    ITEMS.update({f"fan_{n}_{f}": (lambda c=c, f=f: fan(c, f)) for f in range(5)}); ITEMS.update({f"wave2_{n}": (lambda c=c: wave(c))}); ITEMS.update({f"tail_{n}_{f}": (lambda c=c, f=f: tail(c, f)) for f in range(4)})
ITEMS["boom_core"] = core; ITEMS.update({f"spin_blue_{f}": (lambda f=f: spin(B_, f)) for f in range(4)}); ITEMS.update({f"splash_{f}": (lambda f=f: splash(f)) for f in range(4)}); ITEMS.update({"twinkle": twinkle, "pleaf": pleaf, "pdrop": pdrop})
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__": fog.run(ITEMS, "fx3", 190, 9, "#8fae9d", n=6)
