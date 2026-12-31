"""전투 바닥 5차. 서 있는 것은 아무것도 없다. 부드러운 얼룩과 나뭇가지 그늘, 아주 옅은 풀결만 두어 몬스터와 보석이 가장 먼저 보이게 한다"""
import sys, os; sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog"); from PIL import ImageFilter
import fog, world, world2, path2; from world2 import *
OUT = "C:/AI/out/ground5"; os.makedirs(OUT, exist_ok=True); ink.OUT = fog.OUT = OUT
SH = {"forest": "#9dbba6", "swamp": "#c6b18e", "frost": "#a9c1d0"}; BL = {"forest": ("#a3bfa9", "#acc6b0", "#98b7a1"), "swamp": ("#c9b692", "#cfbd9b", "#c0ab86"), "frost": ("#b2c8d5", "#bacfda", "#a8c0ce")}
def shadow(kind, seed, inside):                          # 머리 위 가지가 드리운 흐린 그늘. inside면 가장자리에 닿지 않는다
    R = random.Random(seed); n = S; m = Image.new("L", (n, n), 0); d = ImageDraw.Draw(m)
    def blob(p):
        for dx in ((0,) if inside else (0, n, -n)):
            for dy in ((0,) if inside else (0, n, -n)): d.polygon([(x+dx, y+dy) for x, y in p], fill=255)
    def lf(x, y, a, l, w): t = np.linspace(0, 1, 12); q = np.sin(np.pi*t**.8)*w; ca, sa = math.cos(a), math.sin(a); blob([(x+ca*l*u-sa*v, y+sa*l*u+ca*v) for u, v in list(zip(t, q))+list(zip(t[::-1], -q[::-1]))])
    for _ in range(1 if inside else 2):
        x, y, a = (R.uniform(300, 700), R.uniform(300, 700), R.uniform(0, 6.28)) if inside else (R.uniform(0, n), R.uniform(0, n), R.uniform(0, 6.28)); L = 9 if inside else 12
        for i in range(L):
            nx, ny = x+math.cos(a)*34, y+math.sin(a)*34; t = 1-i/L; blob([(x-math.sin(a)*7*t, y+math.cos(a)*7*t), (nx-math.sin(a)*6*t, ny+math.cos(a)*6*t), (nx+math.sin(a)*6*t, ny-math.cos(a)*6*t), (x+math.sin(a)*7*t, y-math.cos(a)*7*t)])
            if i > 0: [lf(nx, ny, a+s*R.uniform(.7, 1.2), R.uniform(62, 104)*(.55+.45*t), R.uniform(15, 24)*(.55+.45*t)) for s in (-1, 1)]
            x, y = nx, ny; a += R.uniform(-.22, .22)
    if inside: return np.asarray(m.filter(ImageFilter.GaussianBlur(9)), np.float32)/255
    w = Image.new("L", (n+120, n+120)); [w.paste(m, (60+i*n, 60+j*n)) for i in (-1, 0, 1) for j in (-1, 0, 1)]; return np.asarray(w.filter(ImageFilter.GaussianBlur(9)).crop((60, 60, 60+n, 60+n)), np.float32)/255
def ground(kind, v):
    p = G2_[kind]; k0 = list(G2_).index(kind)*50+700; q = np.minimum(np.arange(S), S-1-np.arange(S)); e = np.clip((np.minimum(q[None], q[:, None])-40-per(7, k0+9)*36-20)/210, 0, 1); e = e*e*(3-2*e); n = field(k0)*(1-e)+field(k0+v*7)*e*1.1
    c = Fog(S, S, seed=k0+v, ss=2, wob=.5); up = lambda m: np.asarray(Image.fromarray(m.astype(np.float32)).resize((S*2, S*2), Image.BICUBIC)); full = (slice(0, S*2),)*2; N = up(n); c.a[..., 3] = 1; c.a[..., :3] = np.array(rgb(p["base"]))/255; soft = lambda t, w=2.6: np.clip((N-t)*w+.5, 0, 1)
    c.put((1-soft(-.30),)+full, p["lo"], .42); c.put((soft(.26),)+full, p["hi"][0], .70); c.put((soft(.56),)+full, p["hi"][1], .60); sh = np.maximum(shadow(kind, k0*3+5, False), shadow(kind, k0*3+v*11, True)*np.clip(e*1.6, 0, 1)); c.put((up(sh),)+full, SH[kind], .34)
    put = []
    def tuft(R, X, Y, k): w0, c.wob = c.wob, 0; m = R.choice((2, 3, 3)); col = BL[kind][R.randrange(3)]; [c.br([(X+(u-(m-1)/2)*5*k, Y), (X+(u-(m-1)/2)*8*k, Y-10*k), (X+(u-(m-1)/2)*13*k+R.uniform(-3, 3), Y-(21-abs(u-(m-1)/2)*4+R.uniform(0, 5))*k)], 5*k, 1, col) for u in range(m)]; c.wob = w0
    def cl(R, edge, num):
        for _ in range(num):
            for _ in range(90):
                x, y = R.uniform(0, S), R.uniform(0, S); m = min(x, y, S-x, S-y)
                if ((m < 100) if edge else (m > 150)) and all(min(abs(x-a), S-abs(x-a))**2+min(abs(y-b), S-abs(y-b))**2 > 250**2 for a, b in put): break
            else: continue
            put.append((x, y)); sd = R.randrange(99999)
            for dx in ((0, S, -S) if edge else (0,)):
                for dy in ((0, S, -S) if edge else (0,)):
                    if not (-140 < x+dx < S+140 and -140 < y+dy < S+140): continue
                    z = random.Random(sd); [tuft(z, x+dx+z.gauss(0, 30), y+dy+z.gauss(0, 18), z.uniform(.9, 1.3)) for _ in range(z.randint(2, 4))]
    cl(random.Random(k0*31), True, 3); cl(random.Random(k0*31+v), False, 4); return c
def path(kind):                                          # 길은 두고 길가 풀만 바닥에 묻히는 색으로 낮춘다
    import inspect; g = path2.path.__globals__; src = inspect.getsource(path2.path)
    for a, b in ((("#7ea08c", "#94b39a", "#5f8577"), BL["forest"]), (("#a8916c", "#bba57e", "#8c7654"), BL["swamp"]), (("#8fa9ba", "#a7bfcd", "#7494a8"), BL["frost"])): src = src.replace('("%s", "%s", "%s")' % a, repr(b))
    d = {}; exec(src, g, d); return d["path"](kind)
IT = {f"ground_{k}_{v}": (lambda k=k, v=v: ground(k, v)) for k in G2_ for v in range(1, 5)}; IT.update({f"path_{k}": (lambda k=k: path(k)) for k in G2_})
def job(n): IT[n]().save(n)
if __name__ == "__main__": fog.run(IT, "ground5", 320, 5, n=6)
