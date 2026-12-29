"""전투 이펙트 2차. 흐릿하게 사라지는 대신 손으로 그린 몇 장이 넘어가며 터지고 부서진다. 흰 그림은 게임에서 색을 입힌다"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
OUT = "C:/AI/out/fog2"; ink.OUT = fog.OUT = OUT; W = "#ffffff"
F_ = ("#b8431c", "#e8662c", "#ffab3d", "#ffe08a", "#fff8dc"); B_ = ("#2447a8", "#3f78e6", "#74b6fa", "#c0e8ff", "#f6fdff")
def star(cx, cy, r, q, o, n=11, jit=0.0, seed=0):
    R = random.Random(seed); return [(cx+math.cos(a/n*math.pi+o)*r*(1+R.uniform(-jit, jit) if a % 2 else q), cy+math.sin(a/n*math.pi+o)*r*(1+R.uniform(-jit, jit) if a % 2 else q), 1) for a in range(2*n)]
def tongue(k, cx, cy, a, r0, r1, w, col=W, bend=.18):    # 바깥으로 뻗는 불꽃 조각
    p = lambda r, d: (cx+math.cos(a+d)*r, cy+math.sin(a+d)*r); m = (r0+r1)/2; k.fill([p(r0, 0)+(1,), p(m, -w), p(r1, bend)+(1,), p(m*1.02, w)], col)
def burst(layer, f):
    k = Fog(384, 384, seed=7+f, ss=2, wob=1.2); c = 192
    if layer == "a":                                     # 바깥 불꽃
        if f == 0: k.fill(star(c, c, 128, .60, .2, 9, .10, 1), W)
        if f == 1: k.fill(star(c, c, 184, .62, .2, 11, .10, 2), W); [k.fill(ell(c+math.cos(a)*r, c+math.sin(a)*r, q), W) for a, r, q in ((.3, 182, 7), (1.5, 184, 5), (2.7, 180, 8), (4.0, 184, 6), (5.2, 182, 5))]
        if f == 2: k.fill(star(c, c, 186, .70, .34, 11, .08, 3), W); k.cut(star(c, c, 128, .74, .5, 9, .16, 4), wob=1); [k.cut([(c+math.cos(a-.08)*110, c+math.sin(a-.08)*110, 1), (c+math.cos(a)*176, c+math.sin(a)*176, 1), (c+math.cos(a+.1)*110, c+math.sin(a+.1)*110, 1)], wob=1) for a in (.6, 1.9, 3.1, 4.5, 5.6)]
        if f == 3: [tongue(k, c, c, i*6.283/9+.2, 142+(i*37 % 14), 178+(i*53 % 10), .07) for i in range(9)]; [k.fill(ell(c+math.cos(a)*170, c+math.sin(a)*170, q), W) for a, q in ((.55, 5), (2.0, 6), (3.4, 4), (4.9, 6))]
    else:                                                # 안쪽 밝은 불꽃
        if f == 0: k.fill(star(c, c, 92, .62, .5, 9, .08, 5), W)
        if f == 1: k.fill(star(c, c, 134, .64, .4, 10, .10, 6), W)
        if f == 2: k.fill(star(c, c, 150, .80, .62, 10, .06, 7), W); k.cut(star(c, c, 126, .80, .6, 9, .10, 8), wob=1); [k.cut([(c+math.cos(a-.2)*100, c+math.sin(a-.2)*100, 1), (c+math.cos(a)*170, c+math.sin(a)*170, 1), (c+math.cos(a+.2)*100, c+math.sin(a+.2)*100, 1)], wob=1) for a in (.2, 1.3, 2.6, 3.7, 5.0)]
    return k
def core(): k = Fog(128, 128, seed=5, ss=3, wob=1.4); k.fill(ell(64, 64, 56, 55), W); return k
def band(a0, a1, r1, th, n=90, pk=.55, cx=256, cy=256):  # 안쪽·바깥쪽 호로 만든 초승달. th=가장 두꺼운 곳
    t = np.linspace(0, 1, n); a = np.radians(a0+(a1-a0)*t); w = np.where(t < pk, t/pk, (1-t)/(1-pk)); w = np.sin(w*math.pi/2)**.85*th; o = np.stack([cx+np.cos(a)*r1, cy+np.sin(a)*r1], 1); i = np.stack([cx+np.cos(a)*(r1-w), cy+np.sin(a)*(r1-w)], 1); return np.concatenate([o, i[::-1]])
def slash(c, f):
    k = Fog(512, 512, seed=8+f, ss=2, wob=1.0)
    A = ((-92, -18, 46, .60), (-92, 86, 76, .58), (-34, 92, 50, .60), (30, 96, 24, .60))[f]; a0, a1, th, pk = A
    if f < 3:                                            # 칼 궤적 바깥으로 튀는 불꽃 혀
        for i in range((4, 11, 7)[f]): a = math.radians(a0+(a1-a0)*(i+.8)/((4, 11, 7)[f]+.6)); s = math.sin((i+.8)/((4, 11, 7)[f]+.6)*math.pi); s > (.8 if f == 0 else .6) and tongue(k, 256, 256, a, 190, 226+26*s, .10, c[0], .16)
    k.fill(band(a0, a1, 240, th, pk=pk), c[0]); k.fill(band(a0+3, a1-2, 238, th*.80, pk=pk), c[1]); k.fill(band(a0+8, a1-4, 235, th*.52, pk=pk), c[2]); k.fill(band(a0+14, a1-7, 232, th*.30, pk=pk), c[3]); f < 3 and k.fill(band(a0+22, a1-12, 229, th*.15, pk=pk), c[4])
    if f >= 2: [k.cut(band(x-16, x+13, 246-q*17, 9), wob=1) for q, x in enumerate((2, 32, 58, 16, 46))]
    if f: [k.fill(ell(256+math.cos(math.radians(a))*r, 256+math.sin(math.radians(a))*r, q), c[2]) for a, r, q in (((-58, 250, 5), (-10, 251, 6), (42, 250, 5)), ((14, 250, 6), (52, 248, 5), (82, 246, 5)), ((48, 242, 6), (78, 238, 5), (100, 236, 4)))[f-1]]
    return k
def sword_wave(c):
    k = Fog(256, 384, seed=9, ss=2, wob=1.0); pass
    B = lambda r, th, a=74: band(-a, a, r, th, pk=.5, cx=52, cy=192); k.fill(B(186, 78), c[0]); k.fill(B(183, 60, 72), c[1]); k.fill(B(179, 41, 68), c[2]); k.fill(B(175, 25, 62), c[3]); k.fill(B(171, 12, 54), c[4]); [k.fill(ell(x, y, r), c[2]) for x, y, r in ((62, 70, 6), (40, 130, 5), (34, 214, 6), (58, 300, 5), (90, 348, 4))]; return k
def ring():                                              # 굵기가 살아 있는 붓 고리 (선은 반지름의 0.92 지점)
    k = Fog(512, 512, seed=35, ss=2, wob=1.6)
    for a0, L, w in ((-20, 150, 15), (112, 120, 12), (214, 138, 16), (100, 40, 7), (330, 34, 8)): t = np.radians(np.linspace(a0, a0+L, 140)); k.stroke(np.stack([256+np.cos(t)*235.5, 256+np.sin(t)*235.5], 1), w, W, a=.1, b=.05, peak=.45)
    return k
def hit():
    k = Fog(192, 192, seed=36, ss=3, wob=.6); L = []
    for i, (r, a) in enumerate(((92, -.5), (62, .35), (88, 1.15), (56, 2.0), (92, 2.75), (60, 3.6), (84, 4.35), (58, 5.1))): L += [(96+math.cos(a)*r, 96+math.sin(a)*r, 1), (96+math.cos(a+.39)*24, 96+math.sin(a+.39)*24)]
    k.fill(L, W); return k
def ember(): k = Fog(64, 64, seed=37, ss=5, wob=.3); k.fill([(32, 5), (54, 20), (59, 40), (40, 59), (16, 53), (6, 32), (15, 13)], W); return k
def puff():
    k = Fog(192, 192, seed=38, ss=2, wob=1.2); [k.fill(ell(x, y, r), W) for x, y, r in ((96, 100, 58), (58, 84, 38), (128, 72, 42), (136, 122, 40), (72, 134, 40), (98, 56, 34))]; return k
ITEMS = {**{f"burst_{l}{f}": (lambda l=l, f=f: burst(l, f)) for l, m in (("a", 4), ("b", 3)) for f in range(m)}, "burst_core": core, **{f"slash_fire_{f}": (lambda f=f: slash(F_, f)) for f in range(4)}, **{f"slash_blue_{f}": (lambda f=f: slash(B_, f)) for f in range(4)},
         "wave_fire": lambda: sword_wave(F_), "wave_blue": lambda: sword_wave(B_), "ring": ring, "hit_star": hit, "ember": ember, "puff": puff}
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__": fog.run(ITEMS, "fx2", 250, 8, "#7f9c90", n=6)
