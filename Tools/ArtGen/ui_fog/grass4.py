"""풀 마법 4차. 실물 식물(이빨·뼈 가시·나무껍질) 대신 불·물과 같은 재료로 그린다: 짙은 색 - 본색 - 밝은 색 - 연한 색 - 크림색 심지로 겹친 '빛나는 잎'"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fog; from fog import *
import magic as M; flames = M.flames
OUT = "C:/AI/out/fog4"; os.makedirs(OUT, exist_ok=True); ink.OUT = fog.OUT = OUT
L_ = ("#2f8a55", "#57b254", "#97d558", "#d8f290", "#fcffe6"); R_ = ("#d9748c", "#f09aa2", "#fbc3b8", "#ffe6d6", "#fffaee"); GOLD = ("#f0b04a", "#ffd873", "#fffaea")
def P(cx, cy, r, a): a = math.radians(a); return cx+math.cos(a)*r, cy+math.sin(a)*r
LAY = ((1.0, 1.0, 0), (.84, .93, 1), (.60, .82, 2), (.34, .68, 3), (.14, .50, 4))      # 폭, 길이, 색: 안으로 갈수록 가늘고 밝다
def blade(k, x, y, a, l, w, bend, c=L_, n=5, side=.35):
    """휘어진 잎 칼날 하나. 뿌리 (x, y)에서 각도 a로 l만큼 뻗으며 끝이 bend도만큼 휜다. 밝은 결은 휘는 바깥쪽으로 치우친다"""
    t = np.linspace(0, 1, 40); s = 1 if bend >= 0 else -1
    for fw, fl, q in LAY[:n]:
        u = t*fl+(1-fl)*.18; A = np.radians(a+bend*u); q_ = np.sin(np.pi*np.clip(t, 0, 1)**.72)**.9*w*fw; cx = x+np.cumsum(np.cos(A))*l*fl/40+math.cos(math.radians(a))*l*(1-fl)*.18; cy = y+np.cumsum(np.sin(A))*l*fl/40+math.sin(math.radians(a))*l*(1-fl)*.18
        nx, ny = -np.sin(A), np.cos(A); o = -s*w*(1-fw)*side; cx = cx+nx*o*np.sin(np.pi*t); cy = cy+ny*o*np.sin(np.pi*t)
        k.fill(np.concatenate([np.stack([cx+nx*q_, cy+ny*q_], 1), np.stack([cx-nx*q_, cy-ny*q_], 1)[::-1]]), c[q])
def orb(k, x, y, r, c): k.fill(ell(x, y, r*1.7), c[0], .22); k.fill(ell(x, y, r), c[0]); k.fill(ell(x-r*.08, y-r*.1, r*.74), c[1]); k.fill(ell(x-r*.16, y-r*.2, r*.4), c[2])
def petal(k, pts, c, o, n=5):                            # 같은 모양을 o 쪽으로 줄여 가며 겹친다
    for m, q in ((1, 0), (.86, 1), (.66, 2), (.42, 3), (.2, 4))[:n]: k.fill(tf(pts, 0, 0, 0, m, o), c[q])
def trap(open_):
    """꽃잎 부리: 길게 휜 잎 여러 장이 위아래로 벌어졌다 닫힌다. 벌어지면 안쪽의 빛이 보인다 (오른쪽을 본다)"""
    k = Fog(320, 280, seed=26, ss=3, wob=.5); hx, hy = 96, 144
    for a, l, w, b in ((166, 84, 13, 36), (194, 92, 14, -30)): blade(k, hx+18, hy, a, l, w, b, n=4)
    if open_:
        k.fill(ell(hx+70, hy, 58, 46), L_[3], .30); k.fill(ell(hx+58, hy, 38, 30), L_[4], .7)
        for s in (1, -1):
            for a, l, w, b in ((84, 118, 24, -46), (62, 160, 27, -58), (38, 196, 27, -46)): blade(k, hx-6, hy+s*6, s*a, l, w, s*b)
        orb(k, hx+26, hy, 17, GOLD); [k.fill(ell(hx+x, hy+y, r), GOLD[1]) for x, y, r in ((84, -8, 5), (112, 9, 4), (138, -5, 3.4))]
    else:
        for s in (1, -1):
            for a, l, w, b in ((62, 128, 22, -66), (44, 178, 26, -60), (20, 212, 25, -30)): blade(k, hx-6, hy+s*3, s*a, l, w, s*b)
        k.stroke([(hx+8, hy), (hx+96, hy), (hx+196, hy)], 7, L_[3], a=.5, b=.3); k.stroke([(hx+18, hy), (hx+96, hy), (hx+176, hy)], 3.4, L_[4], a=.5, b=.3)
    return k
def flytrap():
    k = Fog(160, 160, seed=27, ss=4, wob=.4); [blade(k, 80, 152, a, l, w, b) for a, l, w, b in ((-150, 58, 9, 34), (-30, 58, 9, -34), (-92, 70, 7, 8))]; k.paste(trap(True).image(1), 84, 66, 146); return k
def patch():
    """잎 소용돌이: 가운데가 비어 바닥이 보이고, 휘감은 잎 칼날이 돈다"""
    k = Fog(512, 512, seed=24, ss=2, wob=.6); R = random.Random(5); c = 256
    for i in range(9): a = i*40+R.uniform(-5, 5); blade(k, *P(c, c, 92, a), a+38, R.uniform(150, 168), 20, 62, n=4)
    for i in range(9): a = i*40+20+R.uniform(-5, 5); blade(k, *P(c, c, 46, a), a+30, R.uniform(112, 126), 17, 66)
    [blade(k, *P(c, c, 10, i*60+8), i*60+30, 62, 11, 60, n=5) for i in range(6)]; k.fill(ell(c, c, 13), L_[4]); [k.fill(ell(*P(c, c, r, a), q), L_[2]) for a, r, q in ((18, 240, 5), (96, 232, 6), (171, 242, 4), (247, 236, 6), (320, 240, 5))]; return k
def shield():
    """잎 고리: 불의 고리와 같은 짜임. 안쪽이 하얗게 빛나고 잎 끝이 바깥으로 흩날린다"""
    k = Fog(384, 384, seed=25, ss=2, wob=.5); c = 192; R = random.Random(9); n = 18
    for i in range(n): a = i*360/n+R.uniform(-3, 3); blade(k, *P(c, c, 138, a), a+62, (78, 64)[i % 2]*R.uniform(.92, 1.06), 13, 26, n=4)
    k.fill(ell(c, c, 150), L_[1]); k.fill(ell(c, c, 146), L_[3]); k.fill(ell(c, c, 142), L_[4]); k.cut(flames(c, c, 128, 137, 26, 6, 9), wob=0)
    for i in range(n): a = i*360/n+9; blade(k, *P(c, c, 139, a), a+76, 46, 7, 22, n=5)
    return k
def grove():
    """세계수의 거점: 잎 고리와 가운데에서 휘어 나오는 빛줄기. 천천히 돈다"""
    k = Fog(1024, 1024, seed=30, ss=1, wob=.6); c = 512; R = random.Random(4)
    for i in range(8):                                   # 휘어지는 빛줄기 (직선 뿌리는 거미 다리처럼 보인다)
        a = i*45; blade(k, *P(c, c, 70, a), a+8, 370, 13, 46, n=4); [blade(k, *P(c, c, q, a+d), a+d+s*44+20, 58, 10, s*24, n=4) for q, d, s in ((214, 14, 1), (292, 24, -1))]
    n = 44
    for i in range(n): a = i*360/n+R.uniform(-1.5, 1.5); blade(k, *P(c, c, 452, a), a+70, (84, 66)[i % 2], 14, 28, n=4)
    k.rim(ell(c, c, 455), 9, L_[3], .8); k.rim(ell(c, c, 455), 4, L_[4], .8); return k
def tree():
    """빛의 나무: 물줄기처럼 휘어 오르는 줄기와 겹겹의 잎 구름. 잎은 몽글한 덩어리에 끝만 뾰족하다"""
    k = Fog(640, 640, seed=29, ss=2, wob=.6); R = random.Random(8)
    for w, col in ((58, L_[0]), (44, L_[1]), (27, L_[2]), (13, L_[3]), (5, L_[4])):
        for x0, x1, x2, q in ((226, 302, 270, .66), (414, 340, 372, .66), (322, 318, 322, 1)): k.stroke([(x0, 624), (x0*.35+x1*.65, 556), (x1, 470), (x2, 330)], w*q, col, a=.25, b=.75, peak=.45)
    def puff(x, y, r, q, n, ph):                         # 둥근 잎 덩어리 + 가장자리에서 튀어나온 잎 끝
        k.fill(ell(x, y, r*.80, r*.76), L_[q])
        for i in range(n): a = -90+(i+.5)*360/n; s = 1 if i*2 < n else -1; ux, uy = P(x, y, r*.56, a); blade(k, ux, uy, a+s*24, r*.62, r*.21, s*-30, (L_[q],)*5, n=1)
    def cloud(cx, cy, r, ph):
        for m, q, n in ((1, 0, 13), (.84, 1, 12), (.63, 2, 10), (.40, 3, 8), (.17, 4, 6)): puff(cx-r*(1-m)*.16, cy-r*(1-m)*.36, r*m, q, n, ph+q*13)
    cloud(466, 312, 134, 10); cloud(174, 314, 132, 40); cloud(320, 206, 172, 0)
    for x, y in ((132, 330), (226, 262), (352, 300), (430, 206), (528, 330), (268, 372), (412, 384)): orb(k, x, y, 14, GOLD)
    return k
def vine():
    """덩굴: 가는 줄기에 잎이 촘촘히 달린 잎줄기 (오른쪽으로 뻗는다. 256px마다 무늬가 이어져 가로로 반복해도 끊기지 않는다)"""
    k = Fog(512, 128, seed=21, ss=3, wob=0); t = np.linspace(-8, 520, 200); f = lambda x: 64+np.sin(x/256*2*math.pi)*7
    k.stroke(np.stack([t, f(t)], 1), 13, L_[0], a=1, b=1, wob=0)
    for i in range(-2, 17):
        x = i*32+10; s = 1 if i % 2 else -1; blade(k, x, f(x), s*(38 if i % 4 < 2 else 46), (62, 54)[(i//2) % 2], 13, -s*24, n=4)
    for w, q in ((9, 1), (5.4, 2), (2.6, 4)): k.stroke(np.stack([t, f(t)-(9-w)*.08], 1), w, L_[q], a=1, b=1, wob=0)
    return k
def bind():
    """발목을 감는 잎 띠"""
    k = Fog(256, 128, seed=23, ss=4, wob=.4); c = (128, 66)
    def band(a0, a1, w, q):                              # 끝으로 갈수록 가늘어지는 타원 띠
        A = np.radians(np.linspace(a0, a1, 80)); h = np.sin(np.linspace(0, math.pi, 80))**.55*w/2; f = lambda d: np.stack([c[0]+np.cos(A)*(98+d), c[1]+np.sin(A)*(36+d*.8)], 1); k.fill(np.concatenate([f(h), f(-h)[::-1]]), L_[q], wob=0)
    E = lambda a: (c[0]+math.cos(math.radians(a))*98, c[1]+math.sin(math.radians(a))*36)
    [band(192, 348, w, q) for w, q in ((13, 0), (10, 1), (6, 2), (3, 3))]; [blade(k, *E(a), a+52, 32, 7, 30, n=4) for a in (208, 252, 300)]
    [band(4, 176, w, q) for w, q in ((19, 0), (15, 1), (10, 2), (5.6, 3), (2.4, 4))]; [blade(k, *E(a), t, 44, 8.5, b) for a, t, b in ((28, -62, 34), (72, -76, 30), (112, -104, -30), (154, -118, -34))]; return k
def sprout():
    k = Fog(128, 128, seed=20, ss=5, wob=.3)
    for w, q in ((13, 0), (9, 1), (5, 2), (2.4, 3)): k.stroke([(64, 122), (60, 96), (66, 70)], w, L_[q], a=.7, b=.6, wob=0)
    blade(k, 66, 74, -156, 62, 15, 44); blade(k, 64, 74, -26, 62, 15, -44); return k
def bloom():
    """개화: 풀 마법과 같은 결로 감기는 연분홍 꽃"""
    k = Fog(384, 384, seed=28, ss=2, wob=.6); c = 192
    [blade(k, *P(c, c, 70, i*45+20), i*45+44, 118, 15, 36, n=4) for i in range(8)]; [blade(k, *P(c, c, 26, i*45), i*45+10, 146, 36, 34, R_, n=5) for i in range(8)]; [blade(k, *P(c, c, 12, i*60+14), i*60+20, 88, 24, 40, R_, n=5) for i in range(6)]; orb(k, c, c, 24, GOLD); [k.fill(ell(*P(c, c, 36, i*45+10), 4.4), GOLD[1]) for i in range(8)]; return k
ITEMS = {"flytrap": flytrap, "flytrap_head": lambda: trap(True), "flytrap_closed": lambda: trap(False), "thorn_patch": patch, "thorn_shield": shield, "grove": grove, "world_tree": tree, "vine": vine, "root_bind": bind, "sprout": sprout, "bloom": bloom}
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__": fog.run(ITEMS, "grass4", 300, 6, "#c3d6c2", n=6)
