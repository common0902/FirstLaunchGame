"""풀 마법 5차. 주인공의 새싹 머리와 같은 짜임: 물방울 모양 큰 잎 몇 장, 네 겹의 색, 크림색 심지.
  잎을 한 장씩 그리지 않고 겹(색)마다 한꺼번에 칠해 불의 고리·불기둥처럼 한 덩어리로 읽힌다"""
import sys, os; sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog")
import fog; from fog import *
OUT = "C:/AI/out/grass5"; os.makedirs(OUT, exist_ok=True); ink.OUT = fog.OUT = OUT; W = "#ffffff"
L_ = ("#3b7a42", "#5fa348", "#9ecb58", "#dbed98", "#fbfde2"); R_ = ("#cf6b7c", "#ec95a0", "#f8bdb8", "#ffe3d8", "#fffaf0"); GOLD = ("#eeaa42", "#ffd470", "#fff9e4")
LAY = ((1.0, 0), (.84, 1), (.62, 2), (.38, 3), (.18, 4))
def P(cx, cy, r, a): a = math.radians(a); return cx+math.cos(a)*r, cy+math.sin(a)*r
def lf(x, y, a, l, w, bend=0, m=1.0, at=.40, belly=.80):
    """물방울 모양 잎. (x, y)가 뿌리, a 방향으로 l만큼. m으로 줄이면 뿌리 쪽 at 지점을 향해 작아진다 (불꽃 머리의 안쪽 겹과 같다)"""
    t = np.linspace(0, 1, 46); u = at+(t-at)*m; A = np.radians(a+bend*u); s = np.linspace(0, 1, 200); B = np.radians(a+bend*s); X = np.concatenate([[0], np.cumsum(np.cos(B[:-1]))/199])*l; Y = np.concatenate([[0], np.cumsum(np.sin(B[:-1]))/199])*l; cx, cy = x+np.interp(u, s, X), y+np.interp(u, s, Y); q = np.sin(np.pi*t**belly); q = np.where(t**belly < .5, q**.80, q**1.12)*w*m; nx, ny = -np.sin(A), np.cos(A); return np.concatenate([np.stack([cx+nx*q, cy+ny*q], 1), np.stack([cx-nx*q, cy-ny*q], 1)[::-1]])
def mass(k, L, lay=LAY, c=L_): [k.fill(lf(*z[:6], m), c[q]) for m, q in lay for z in L]     # 겹마다 모든 잎을 칠한다
def orb(k, x, y, r, c=GOLD): k.fill(ell(x, y, r*1.55), c[0], .22); k.fill(ell(x, y, r), c[0]); k.fill(ell(x-r*.06, y-r*.08, r*.72), c[1]); k.fill(ell(x-r*.12, y-r*.16, r*.38), c[2])
def shield():
    """잎 고리: 큰 잎이 불의 고리처럼 한 방향으로 누워 이어진다"""
    k = Fog(384, 384, seed=25, ss=2, wob=.6); c = 192; R = random.Random(4); n = 11; L = [(*P(c, c, 126, i*360/n), i*360/n+58, (106, 90)[i % 2]*R.uniform(.97, 1.02), (31, 26)[i % 2], 30) for i in range(n)]
    for (m, q), r in zip(LAY[:4], (153, 150, 147, 144)): [k.fill(lf(*z, m), L_[q]) for z in L]; k.fill(ell(c, c, r), L_[q])
    k.fill(ell(c, c, 141), L_[4]); k.cut(ell(c, c, 130), wob=.8); return k
def patch():
    """가시밭: 떨어진 잎 일곱 장이 도는 바람개비. 여러 개가 겹쳐도 잎 사이로 바닥·적·보석이 보인다"""
    k = Fog(512, 512, seed=24, ss=2, wob=.7); c = 256; n = 7; mass(k, [(*P(c, c, 40, i*360/n), i*360/n+20, 196*(1, .90)[i % 2], 37*(1, .92)[i % 2], 70) for i in range(n)], LAY[:4]); [k.fill(ell(c, c, r), L_[q]) for r, q in ((46, 1), (32, 2), (17, 4))]; return k
def jaw(k, hx, hy, s, turn, l, w, lay=LAY):               # 턱 한 짝: 바깥으로 부풀고 끝이 살짝 들린 큰 잎
    b = [(-8, 0), (l*.12, -w*.52), (l*.36, -w*.98), (l*.66, -w*.92), (l*.88, -w*.52), (l*1.02, -w*.40, 1), (l*.84, -w*.10), (l*.56, w*.02), (l*.24, w*.08)]; o = np.array([l*.42, -w*.42])
    for m, q in lay: p = np.asarray(tf(b, 0, 0, 0, m, o))*(1, s); k.fill(tf([tuple(z) for z in p], hx, hy, s*turn), L_[q])
def trap(open_):
    """꽃부리: 큰 잎 두 장이 벌어졌다 닫힌다. 벌어지면 안쪽에 빛이 보인다 (오른쪽을 본다)"""
    k = Fog(320, 280, seed=26, ss=3, wob=.5); hx, hy = 78, 142
    if open_:
        mass(k, [(hx+34, hy, 150, 82, 20, 26), (hx+34, hy, -150, 82, 20, -26)], LAY[:4]); [k.fill(ell(hx+x, hy, a, b), c_, o) for x, a, b, o, c_ in ((104, 92, 50, .22, L_[3]), (86, 66, 36, .35, GOLD[2]))]
        [jaw(k, hx-4, hy, s, -20, 214, 82) for s in (1, -1)]; orb(k, hx+58, hy, 19); [k.fill(ell(hx+x, hy+y, r), GOLD[1]) for x, y, r in ((106, -8, 5), (134, 8, 4), (158, -4, 3))]
    else: mass(k, [(hx+34, hy, 158, 86, 20, 22), (hx+34, hy, -158, 86, 20, -22)], LAY[:4]); [k.fill(lf(hx-8, hy, 0, 226, 62, 0, m), L_[q]) for m, q in LAY[:4]]; k.stroke([(hx+2, hy+1), (hx+64, hy+13), (hx+138, hy+9), (hx+216, hy-1)], 9, L_[0], a=.35, b=.15)
    return k
def flytrap():
    k = Fog(160, 160, seed=27, ss=4, wob=.4); mass(k, [(80, 152, -152, 62, 17, 28), (80, 152, -28, 62, 17, -28)], LAY[:4]); k.stroke([(80, 154), (78, 120), (80, 96)], 11, L_[0], a=.9, b=.8); k.stroke([(80, 154), (78, 120), (80, 96)], 6, L_[2], a=.9, b=.8); k.paste(trap(True).image(1), 86, 66, 148); return k
def neck():
    """식인꽃의 목: 잎 없는 매끈한 줄기. 늘어나도 모양이 망가지지 않는다"""
    k = Fog(512, 128, seed=22, ss=3, wob=0); t = np.linspace(20, 492, 160); p = np.stack([t, 64+np.sin((t-20)/472*2*math.pi)*13], 1); [k.stroke(p, w, L_[q], a=1, b=1, wob=0) for w, q in ((32, 0), (22, 1), (11, 2), (4, 3))]; return k
def grove():
    k = Fog(1024, 1024, seed=30, ss=1, wob=.8); c = 512; n = 18; L = [(*P(c, c, 404, i*360/n), i*360/n+62, (168, 140)[i % 2], (40, 34)[i % 2], 26) for i in range(n)]
    for (m, q), w in zip(LAY[:4], (34, 26, 17, 9)): [k.fill(lf(*z, m), L_[q]) for z in L]; k.rim(ell(c, c, 420, n=240), w, L_[q], 1)
    k.rim(ell(c, c, 420, n=240), 4, L_[4], 1); return k
def tree():
    """세계수: 뭉게뭉게한 둥근 잎 뭉치 안에 새싹 머리와 같은 물방울 빛이 들어 있다"""
    k = Fog(640, 640, seed=29, ss=2, wob=1.0); B = ((320, 156, 118), (206, 214, 108), (434, 214, 108), (140, 318, 96), (500, 318, 96), (240, 356, 92), (400, 356, 92), (320, 270, 150)); o = (320, 282)
    for w, q in ((104, 0), (84, 1), (52, 2), (22, 3)): [k.stroke([(x0, 630), (x1, 590), (x2, 520), (320, 390)], w*z, L_[q], a=.10, b=1.0, peak=.6) for x0, x1, x2, z in ((150, 236, 296, .62), (490, 404, 344, .62), (320, 320, 320, .95))]
    for m, q in ((1, 0), (.90, 1), (.72, 2)): [k.fill(ell(o[0]+(x-o[0])*m-(1-m)*10, o[1]+(y-o[1])*m-(1-m)*34, r*m, r*m*.96), L_[q]) for x, y, r in B]
    D = [(0, -150, 1), (30, -92), (78, -34), (98, 30), (70, 88), (0, 106), (-70, 88), (-98, 30), (-78, -34), (-30, -92)]; [k.fill([((z[0]*m)+316, 262+(z[1]-40)*m+30)+z[2:] for z in D], L_[q]) for m, q in ((1.10, 3), (.66, 4))]
    [orb(k, x, y, 17) for x, y in ((186, 238), (452, 236), (128, 336), (510, 340), (258, 414), (390, 412), (322, 104))]; return k
def vine():
    """덩굴: 물줄기처럼 겹친 굵은 줄기에 큰 잎이 성기게 달린다 (256px마다 이어진다)"""
    k = Fog(512, 128, seed=21, ss=3, wob=0); t = np.linspace(-12, 524, 240); f = lambda x: 64+np.sin(np.asarray(x, float)/256*2*math.pi)*9; p = np.stack([t, f(t)], 1); L = [(i*64+6, float(f(i*64+6)), (-1 if i % 2 else 1)*38, 84, 21, (1 if i % 2 else -1)*30) for i in range(-2, 9)]
    for (m, q), w in zip(LAY, (28, 21, 13, 6.5, 3)): m > .3 and [k.fill(lf(*z, m), L_[q], wob=0) for z in L]; k.stroke(p, w, L_[q], a=1, b=1, wob=0)
    return k
def bind():
    k = Fog(256, 128, seed=23, ss=4, wob=.5); c = (128, 68)
    def band(a0, a1, w): A = np.radians(np.linspace(a0, a1, 80)); h = np.sin(np.linspace(0, math.pi, 80))**.5*w/2; f = lambda d: np.stack([c[0]+np.cos(A)*(96+d), c[1]+np.sin(A)*(34+d*.8)], 1); return np.concatenate([f(h), f(-h)[::-1]])
    E = lambda a: (c[0]+math.cos(math.radians(a))*96, c[1]+math.sin(math.radians(a))*34); [k.fill(band(190, 350, w), L_[q], wob=0) for w, q in ((15, 0), (10, 1), (5, 2))]; L = [(*E(a), t, 54, 14, b) for a, t, b in ((18, -70, 30), (68, -62, 26), (124, -58, 26), (170, -78, 24))]
    for (m, q), w in zip(LAY[:4], (24, 18, 11, 5)): k.fill(band(2, 178, w), L_[q], wob=0); [k.fill(lf(*z, m), L_[q]) for z in L]
    return k
def sprout():
    k = Fog(128, 128, seed=20, ss=5, wob=.3); [k.stroke([(64, 117), (61, 96), (65, 74)], w, L_[q], a=.8, b=.8, wob=0) for w, q in ((15, 0), (10, 1), (5, 2))]; mass(k, [(66, 80, -152, 66, 21, 34), (62, 80, -28, 66, 21, -34)], LAY[:4]); return k
def bloom():
    k = Fog(384, 384, seed=28, ss=2, wob=.7); c = 192; mass(k, [(*P(c, c, 60, i*60+30), i*60+44, 122, 28, 24) for i in range(6)], LAY[:3]); L = [(*P(c, c, 14, i*60), i*60+8, 160, 50, 26) for i in range(6)]
    for m, q in LAY: [k.fill(lf(*z, m, .34), R_[q]) for z in L]
    orb(k, c, c, 30); return k
def burst(l, f):                                         # 흰 그림. 게임에서 색을 입힌다
    k = Fog(384, 384, seed=27+f, ss=2, wob=.5); c = 192; R = lambda n, r, ln, w, b, a0=0, sp=20: [k.fill(lf(*P(c, c, r, i*360/n+a0), i*360/n+a0+sp, ln*(1 if i % 2 else .86), w, b), W) for i in range(n)]
    if l == "a":
        if f == 0: k.fill(ell(c, c, 62), W); R(8, 30, 112, 34, 26)
        if f == 1: k.fill(ell(c, c, 104), W); R(8, 72, 122, 36, 30); k.cut(ell(c, c, 58))
        if f == 2: R(8, 98, 92, 27, 30, 6, 26)
        if f == 3: R(8, 132, 58, 16, 26, 12, 40)
        if f == 4: R(8, 158, 32, 8.5, 20, 18, 56)
    else:
        if f == 0: k.fill(ell(c, c, 44), W); R(7, 20, 84, 27, 26, 20)
        if f == 1: k.fill(ell(c, c, 70), W); R(7, 46, 96, 28, 30, 22); k.cut(ell(c, c, 34))
        if f == 2: R(7, 74, 66, 19, 28, 26, 28)
        if f == 3: R(7, 112, 34, 9, 20, 32, 44)
    return k
def bit(): k = Fog(96, 64, seed=31, ss=5, wob=.2); k.fill(lf(4, 34, 0, 86, 22, -10), W); return k
ITEMS = {"flytrap": flytrap, "flytrap_head": lambda: trap(True), "flytrap_closed": lambda: trap(False), "thorn_patch": patch, "thorn_shield": shield, "grove": grove, "world_tree": tree, "vine": vine, "root_bind": bind, "sprout": sprout, "bloom": bloom, "flytrap_neck": neck}
ITEMS.update({f"burst_grass_a{i}": (lambda i=i: burst("a", i)) for i in range(5)}); ITEMS.update({f"burst_grass_b{i}": (lambda i=i: burst("b", i)) for i in range(4)})
def job(n): ITEMS[n]().save(n)
if __name__ == "__main__":
    fog.run(ITEMS, "grass5", 300, 7, "#c3d6c2", n=6); A = "C:/UnityProjects/FirstLaunchGame/Assets/_Project/Art/Sprites/"; C = [["flame_ring", "pillar", "fireball", "meteor", "burst_a2"], ["water_blade", "vortex", "jet", "droplet", "burst_water_a2"], ["thorn_shield", "thorn_patch", "flytrap_head", "world_tree", "burst_grass_a1"], ["grove", "bloom", "vine", "flytrap_closed", "root_bind"]]; S = Image.new("RGB", (5*300, 4*300), "#bcd2bd")
    for j, r in enumerate(C):
        for i, n in enumerate(r):
            f = f"{OUT}/{n}.png" if j > 1 else A+n+".png"; z = Image.open(f).convert("RGBA"); q = 280/max(z.size); z = z.resize((max(1, round(z.width*q)), max(1, round(z.height*q))), Image.LANCZOS); S.paste(z, (i*300+(300-z.width)//2, j*300+(300-z.height)//2), z)
    S.save(OUT+"/s_family.png")
