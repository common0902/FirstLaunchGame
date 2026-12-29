"""바닥 타일과 장식. 밝은 안개색 바닥 위에 옅은 풀·꽃만 두어 검은 몬스터가 또렷하게 보이게 한다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fog import *
S = 1024
G = {"forest": dict(base="#bcd2bd", hi=("#c7dac4", "#d1e0ca", "#dbe5cf"), lo="#b1cab4", blade=("#7ea08c", "#94b39a", "#6b9181"), petal="#fbfaf0", heart="#e8b04a"),
     "swamp": dict(base="#dfcfb4", hi=("#e6d8bd", "#ecdfc5", "#f1e6ce"), lo="#d6c4a6", blade=("#a8916c", "#b9a37c", "#96805f"), petal="#f6e3d2", heart="#c9604a"),
     "frost": dict(base="#c9dae3", hi=("#d3e1e8", "#dde9ed", "#e8f0f1"), lo="#becfda", blade=("#8fa9ba", "#a2bac8", "#7e99ab"), petal="#ffffff", heart="#9fc4dc")}
def per(freq, seed):                                    # 가장자리가 이어지는 잡음
    r = np.random.default_rng(seed).random((freq, freq))*2-1; t = np.arange(S)/S*freq; i = t.astype(int); u = t-i; u = u*u*(3-2*u); a = r[i % freq][:, i % freq]; b = r[i % freq][:, (i+1) % freq]; c = r[(i+1) % freq][:, i % freq]; d = r[(i+1) % freq][:, (i+1) % freq]
    ux, uy = u[None], u[:, None]; return (a*(1-ux)+b*ux)*(1-uy)+(c*(1-ux)+d*ux)*uy
def field(s, n=26):                                     # 정수 주기의 물결을 겹쳐 만든 둥근 얼룩 (네모난 자국이 없다)
    R = np.random.default_rng(s); y, x = np.mgrid[0:S, 0:S]/S*2*math.pi; f = np.zeros((S, S), np.float32)
    for _ in range(n): kx, ky = R.integers(-5, 6, 2); m = math.hypot(kx, ky); m = m if m else 9; f += np.cos(kx*x+ky*y+R.random()*6.283)/m**.9*.42
    return f+per(23, s+2)*.05
def ground(kind, v):
    p = G[kind]; k0 = list(G).index(kind)*50+300; q = np.minimum(np.arange(S), S-1-np.arange(S)); e = np.clip((np.minimum(q[None], q[:, None])-40-per(7, k0+9)*36-20)/210, 0, 1); e = e*e*(3-2*e)
    n = field(k0)*(1-e)+field(k0+v*7)*e*1.1; c = Fog(S, S, seed=k0+v, ss=2, wob=.5); up = lambda m: np.asarray(Image.fromarray(m.astype(np.float32)).resize((S*2, S*2), Image.BICUBIC)); full = (slice(0, S*2),)*2; N = up(n)
    c.a[..., 3] = 1; c.a[..., :3] = np.array(rgb(p["base"]))/255; soft = lambda t, w=9: np.clip((N-t)*w+.5, 0, 1)   # 수채 물감처럼 번진 얼룩
    c.put((1-soft(-.16),)+full, p["lo"], .75); c.put((soft(.10),)+full, p["hi"][0]); c.put((soft(.30),)+full, p["hi"][1]); c.put((soft(.50),)+full, p["hi"][2], .8)
    gr = up(per(256, k0+31)*.6+per(128, k0+32)*.5); c.a[..., :3] = np.clip(c.a[..., :3]*(1+gr[..., None]*.012), 0, 1)
    put = []
    def items(R, edge, num):                            # edge: 테두리에 걸친 것은 네 장이 모두 같아야 이어진다
        for _ in range(num):
            for _ in range(60):
                x, y = R.uniform(0, S), R.uniform(0, S); m = min(x, y, S-x, S-y)
                if (m < 46) == edge and all(min(abs(x-a), S-abs(x-a))**2+min(abs(y-b), S-abs(y-b))**2 > 62**2 for a, b in put): break
            else: continue
            put.append((x, y)); t = R.random(); sd = R.randrange(9999); L = [(x+dx, y+dy) for dx in ((0, S, -S) if edge else (0,)) for dy in ((0, S, -S) if edge else (0,)) if -60 < x+dx < S+60 and -60 < y+dy < S+60]
            for X, Y in L:
                q = random.Random(sd); w0, c.wob = c.wob, 0
                if t < .62: k = q.uniform(.8, 1.35); m = q.choice((3, 4, 5)); col = p["blade"][q.randrange(3)]; [c.br([(X+(u-(m-1)/2)*4*k, Y), (X+(u-(m-1)/2)*7*k, Y-11*k), (X+(u-(m-1)/2)*11*k+q.uniform(-3, 3), Y-(24-abs(u-(m-1)/2)*4+q.uniform(0, 5))*k)], 4.6*k, 1, col) for u in range(m)]
                elif t < .80 and kind != "frost": k = q.uniform(.9, 1.4); [c.fill(ell(X+math.cos(a*1.257+k)*5.6*k, Y+math.sin(a*1.257+k)*4.8*k, 4.1*k), p["petal"]) for a in range(5)]; c.fill(ell(X, Y, 3*k), p["heart"])
                elif t < .80: k = q.uniform(5, 9); [c.stroke([(X-math.cos(a)*k, Y-math.sin(a)*k), (X+math.cos(a)*k, Y+math.sin(a)*k)], 2.6, "#ffffff", a=1, b=1) for a in (0, 1.047, 2.094)]
                elif kind == "forest": [leaf(c, X+q.uniform(-8, 8), Y+q.uniform(-6, 6), q.uniform(13, 20), 4.5, q.uniform(0, 360), mix(p["blade"][1], "#d9a45a", q.random()*.5)) for _ in range(2)]
                elif kind == "swamp": [c.rim(ell(X, Y, r, r*.45), 2.4, mix(p["base"], "#fff8e6", .8)) for r in (24*q.uniform(.8, 1.2), 11)]
                else: w = q.uniform(22, 40); c.fill([(X-w, Y+3), (X-w*.3, Y-6), (X+w*.4, Y-4), (X+w, Y+3), (X, Y+8)], "#f4f8f7", .9)
                c.wob = w0
    items(random.Random(k0*31), True, 15); items(random.Random(k0*31+v), False, 44); return c
# ---- 장식: 바닥 위에 놓이는 그림. 몬스터보다 밝아서 뒤로 물러나 보인다
class Pr(Fog):
    def __init__(s, w, h, seed=1, **k): super().__init__(w, h, seed=seed, ss=4, **k)
def sh(c, x, y, rx, ry, col="#5b7f76", op=.32): [c.fill(ell(x, y, rx*k, ry*k), col, op*.4, wob=0) for k in (1.06, .96, .84)]
def rosette(cols, w=330, h=290, seed=3, vein=.25, shc="#5b7f76"):   # 위에서 내려다본 큰 잎 덤불
    c = Pr(w, h, seed); R = c.R; sh(c, w/2+5, h/2+12, w*.44, h*.42, shc)
    for u, n, col in ((1.0, 15, cols[0]), (.74, 12, cols[1]), (.47, 9, cols[2]), (.2, 6, cols[3])):
        for k in range(n): a = k/n*6.283+seed+u*3; r = w*.45; X, Y, d = w/2+math.cos(a)*r*u*.56, h/2+math.sin(a)*r*u*.48, math.degrees(a)+R.uniform(-14, 14); leaf(c, X, Y, r*.50, r*.15, d, col, mix(col, DK, vein))
    return c
def bush(): return rosette(("#6f988b", "#84ab9a", "#9bbfa9", "#b4d1b6"))
def tuft(cols=("#6f988b", "#84ab9a", "#9bbfa9"), w=230, h=190, n=11, seed=7, shc="#5b7f76"):
    c = Pr(w, h, seed); sh(c, w/2, h-20, w*.34, 12, shc)
    for k, i in enumerate(sorted(range(n), key=lambda i: -abs(i-(n-1)/2))): t = (i-(n-1)/2)/((n-1)/2); c.br([(w/2+t*w*.14, h-16), (w/2+t*w*.24, h*.55), (w/2+t*w*.42+4, h*(.08+.3*abs(t)))], 15, 2, cols[k % len(cols)])
    return c
def flowers():
    c = Pr(230, 200, 8); sh(c, 115, 176, 74, 12); R = c.R
    for x, y, k in ((60, 88, .9), (112, 52, 1.15), (166, 82, 1.0), (88, 122, .7), (146, 126, .75)): c.br([(115+(x-115)*.3, 176), ((x+115)/2, (y+176)/2), (x, y)], 5, 3, "#7fa48f")
    for i, (x, r) in enumerate(((72, -150), (98, -120), (138, -58), (162, -32), (115, -90))): leaf(c, 115+(x-115)*.4, 172, 46, 10, r, "#84ab9a", "#648a7c")
    for x, y, k in ((60, 88, .9), (112, 52, 1.15), (166, 82, 1.0), (88, 122, .7), (146, 126, .75)): [c.fill(ell(x+math.cos(a*1.257-1.57)*13*k, y+math.sin(a*1.257-1.57)*11*k, 10*k, 9*k), "#fdfbf0" if a % 2 else "#f3f1e2") for a in range(5)]; c.fill(ell(x, y, 7*k), "#e8b04a")
    return c
def shrooms(cap="#d98069", capd="#c26a57"):
    c = Pr(190, 150, 9); sh(c, 95, 128, 70, 12)
    for x, y, r, h in ((62, 74, 40, 52), (128, 92, 28, 34), (98, 112, 17, 16)): c.br([(x, y+h), (x+2, y)], r*.36, r*.3, "#eef1e0"); c.part([(x-r, y+3, 1), (x-r*.72, y-r*.6), (x, y-r*.92), (x+r*.74, y-r*.56), (x+r, y+3, 1), (x, y+r*.14)], cap, capd, (4, 8), lambda q, x=x, y=y, r=r: [q.fill(ell(x+a*r, y+b*r, r*s), "#fbeedd", .9) for a, b, s in ((-.42, -.34, .13), (.1, -.6, .11), (.46, -.26, .1))])
    return c
def stump():
    c = Pr(210, 180, 10); sh(c, 105, 154, 86, 15); c.part([(50, 64), (54, 118), (36, 148), (14, 162, 1), (56, 158), (82, 170, 1), (108, 160), (140, 170, 1), (154, 154), (196, 158, 1), (158, 130), (156, 64)], "#8d9c8b", "#71857a", (14, 4), lambda q: [q.stroke([(x, 80), (x+3, 110), (x-2, 148)], 4, "#647a70", a=.3, b=.3) for x in (72, 94, 122, 142)])
    c.part(ell(103, 62, 54, 25), "#dcd9bf", "#c5c6ab", (3, 6), lambda q: [q.rim(ell(103, 62, r, r*.45), 3, "#b3b89d") for r in (38, 23, 9)]); [c.br([(x, 74), (x-4, 96+h)], 8, 3, "#a6c08a") for x, h in ((54, 14), (66, 22), (80, 8))]; shroom(c, 168, 140, 1.0, "#d98069"); return c
def stones(a="#a9bbb0", b="#8fa69c", moss="#b7cda6"):
    c = Pr(230, 160, 11); sh(c, 115, 134, 96, 14); c.part([(18, 134), (24, 84), (66, 42), (116, 40), (152, 78), (158, 136)], a, b, (14, 9)); c.part([(134, 138), (146, 100), (180, 86), (210, 106), (216, 138)], mix(a, b, .35), b, (10, 7)); moss and c.part([(30, 78), (66, 42), (116, 40), (148, 74), (118, 66), (96, 80), (70, 64), (50, 86)], moss, None); return c
def branch():
    c = Pr(300, 190, 12); sh(c, 150, 162, 112, 11, "#8c7a5c"); [c.br(p, a, b, "#9c8a70") for p, a, b in (([(24, 156), (90, 134), (170, 124), (268, 84)], 24, 6), ([(110, 130), (128, 92), (118, 44)], 15, 3), ([(176, 122), (214, 132), (276, 142)], 13, 3), ([(124, 92), (156, 66), (166, 30)], 10, 2), ([(216, 104), (228, 72), (222, 44)], 10, 2))]; [leaf(c, x, y, 22, 6, r, "#c9a86a") for x, y, r in ((118, 46, -70), (222, 46, -110), (166, 34, -40))]; return c
def reeds():
    c = Pr(280, 280, 13); sh(c, 140, 258, 86, 12, "#8c7a5c")
    for k, (x0, x1, y1) in enumerate(((84, 36, 84), (108, 88, 56), (168, 198, 70), (192, 246, 106), (140, 140, 90), (124, 62, 130), (160, 226, 140))): c.br([(x0, 260), ((x0+x1)/2, 170), (x1, y1)], 14, 2, ("#a9966d", "#bba87d", "#98855e")[k % 3])
    for x0, x1, y1 in ((126, 112, 78), (152, 164, 54), (178, 216, 102)): c.br([(x0, 260), ((x0+x1)/2, 170), (x1, y1)], 6, 4, "#98855e"); c.part(tf([(-9, -30), (0, -40), (9, -30), (9, 22), (0, 30), (-9, 22)], x1, y1, (x1-x0)*.25), "#8a5f48", "#744c3b", (4, 0))
    return c
def crystal():
    c = Pr(220, 200, 14); sh(c, 110, 178, 78, 12, "#6f8ea3")
    for p, l in (([(38, 176, 1), (32, 116, 1), (54, 84, 1), (76, 122, 1), (78, 178, 1)], 0), ([(138, 178, 1), (140, 106, 1), (168, 66, 1), (188, 114, 1), (182, 178, 1)], 0), ([(72, 182, 1), (70, 78, 1), (104, 22, 1), (140, 80, 1), (138, 182, 1)], 1)): m = p[2][0]; c.part(p, "#c5e2ec", None, inside=lambda q, p=p, m=m: (q.fill([(m, p[2][1], 1), (p[3][0]+9, p[3][1], 1), (p[4][0]+9, 200, 1), (m+4, 200, 1)], "#9cc3d6"), q.fill([(p[0][0]-8, 200, 1), (p[1][0]-8, p[1][1], 1), (m, p[2][1], 1), (m-14, p[1][1]+20, 1), (m-12, 200, 1)], "#e6f5f7")))
    return c
def snowrock(): c = stones("#a9bcc8", "#8ea6b5", None); c.part([(22, 88), (66, 40), (116, 38), (152, 76), (140, 92), (118, 80), (98, 96), (74, 82), (50, 100)], "#f7fbfa", "#dfebef", (4, 7), grain=.03); c.part([(144, 104), (180, 84), (212, 106), (196, 116), (176, 106), (158, 118)], "#f7fbfa", "#dfebef", (3, 5), grain=.03); return c
PROPS = {"prop_bush": bush, "prop_tuft": tuft, "prop_flowers": flowers, "prop_shroom": shrooms, "prop_stump": stump, "prop_stones": stones, "prop_deadbranch": branch, "prop_reeds": reeds, "prop_crystal": crystal, "prop_snowrock": snowrock, "prop_frosttuft": lambda: tuft(("#9db8c8", "#b3cbd7", "#cfe0e6"), seed=9, shc="#6f8ea3")}
def job(n):
    if n.startswith("ground_"): _, k, v = n.split("_"); ground(k, int(v)).image().convert("RGB").save(f"{OUT}/{n}.png")
    else: PROPS[n]().save(n)
ALL = [f"ground_{k}_{v}" for k in G for v in range(1, 5)]+list(PROPS)
if __name__ == "__main__":
    run(ALL, "world", 260, 8)
    T = Image.new("RGB", (S*3, S*2)); [T.paste(Image.open(f"{OUT}/ground_{k}_{v}.png"), (i*S, j*S)) for i, k in enumerate(G) for j, v in enumerate((1, 3)) if os.path.exists(f"{OUT}/ground_{k}_{v}.png")]; T.resize((1536, 1024), Image.LANCZOS).save(OUT+"/s_ground.png")
