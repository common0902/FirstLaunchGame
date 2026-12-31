"""전투 바닥 7차. 타이틀과 같은 원칙: 안개처럼 부드러운 빛 얼룩 위에 윤곽이 깨끗한 작은 획 몇 개만. 서 있는 것은 없다.
  넓은 빛 얼룩 + 납작한 잔풀·낙엽·조약돌 몇 개 + 캐릭터와 같은 종이 결"""
import sys, os; sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog"); sys.path.append("C:/AI/p3d"); from PIL import ImageFilter
import fog, world, world2, path2; from world2 import *; from ground5 import path, BL
OUT = "C:/AI/out/ground7"; os.makedirs(OUT, exist_ok=True); ink.OUT = fog.OUT = OUT
C6 = {"forest": dict(base="#bcd2bd", lo="#b0c9b4", hi="#c9dac4", hi2="#d3e1cb", leaf=("#a9c29b", "#9fbba0"), peb="#aec2b1"), "swamp": dict(base="#dccbaf", lo="#d0bd9d", hi="#e5d7bd", hi2="#ecdfc8", leaf=("#c9ab7f", "#bfa379"), peb="#c9b697"), "frost": dict(base="#c6d8e2", lo="#b9ccd9", hi="#d3e1e9", hi2="#dfe9ee", leaf=("#b0c6d4", "#a9c0cf"), peb="#b3c6d3")}
def tileblur(a, s):                                      # 가장자리가 이어지게 흐린다
    p = int(s*4)+2; w = np.pad(a, p, mode="wrap"); im = Image.fromarray(w.astype(np.float32)); r = np.asarray(im.filter(ImageFilter.GaussianBlur(s))) if False else None
    k = np.exp(-(np.arange(-p, p+1)**2)/(2*s*s)); k /= k.sum(); f = np.fft.rfft2(a); n = a.shape[0]; g = np.zeros(n); g[np.arange(-p, p+1) % n] += k; G = np.fft.rfft(g); H = np.fft.fft(g); return np.fft.irfft2(f*H[:, None]*G[None], s=a.shape)
def grain(seed):                                         # 넓은 얼룩 + 고운 결. 어느 칸과도 이어진다
    r = np.random.default_rng(seed); o = 0
    for s, w in ((1.2, .16), (5, .42), (14, .42)): g = tileblur(r.standard_normal((S, S)), s); o = o+g/g.std()*w
    return o
def ground(kind, v):
    p = C6[kind]; k0 = list(C6).index(kind)*50+700; q = np.minimum(np.arange(S), S-1-np.arange(S)); e = np.clip((np.minimum(q[None], q[:, None])-40-per(7, k0+9)*36-20)/210, 0, 1); e = e*e*(3-2*e); n = field(k0)*(1-e)+field(k0+v*7)*e*1.1
    n = n+per(31, k0+77)*.018
    up = lambda m: np.asarray(Image.fromarray(m.astype(np.float32)).resize((S*2, S*2), Image.BICUBIC)); N = up(n); full = (slice(0, S*2),)*2; cut = lambda t, w=22: np.clip((N-t)*w+.5, 0, 1); soft = lambda t, w=2.0: np.clip((N-t)*w+.5, 0, 1)
    c = Fog(S, S, seed=k0+v, ss=2, wob=.5); c.a[..., 3] = 1; c.a[..., :3] = np.array(rgb(p["base"]))/255
    c.put((1-soft(-.38, 2.2),)+full, p["lo"], .50); c.put((soft(.26, 3.4),)+full, p["hi"], .72); c.put((soft(.62, 3.4),)+full, p["hi2"], .62)
    put = []
    def tuft(R, X, Y, k): w0, c.wob = c.wob, 0; m = R.choice((2, 3, 3)); col = BL[kind][R.randrange(3)]; [c.br([(X+(u-(m-1)/2)*5*k, Y), (X+(u-(m-1)/2)*8*k, Y-10*k), (X+(u-(m-1)/2)*13*k+R.uniform(-3, 3), Y-(21-abs(u-(m-1)/2)*4+R.uniform(0, 5))*k)], 5.4*k, 1, col) for u in range(m)]; c.wob = w0
    def fall(R, X, Y, k): a = R.uniform(0, 6.28); l, w = 26*k, 7.5*k; t = np.linspace(0, 1, 14); h = np.sin(np.pi*t**.8)*w; P_ = lambda u, s: (X+math.cos(a)*l*(u-.5)-math.sin(a)*s, Y+(math.sin(a)*l*(u-.5)+math.cos(a)*s)*.75); c.fill([P_(u, s) for u, s in zip(t, h)]+[P_(u, -s) for u, s in zip(t[::-1], h[::-1])], p["leaf"][R.randrange(2)])
    def peb(R, X, Y, k): c.fill(ell(X, Y, 8*k*R.uniform(.7, 1.3), 5*k), p["peb"])
    def cl(R, edge, num, f, lo, hi, sx, sy, k, gap):
        for _ in range(num):
            for _ in range(90):
                x, y = R.uniform(0, S), R.uniform(0, S); m = min(x, y, S-x, S-y)
                if ((m < 100) if edge else (m > 130)) and all(min(abs(x-a), S-abs(x-a))**2+min(abs(y-b), S-abs(y-b))**2 > gap**2 for a, b in put): break
            else: continue
            put.append((x, y)); sd = R.randrange(99999)
            for dx in ((0, S, -S) if edge else (0,)):
                for dy in ((0, S, -S) if edge else (0,)):
                    if not (-140 < x+dx < S+140 and -140 < y+dy < S+140): continue
                    z = random.Random(sd); [f(z, x+dx+z.gauss(0, sx), y+dy+z.gauss(0, sy), z.uniform(*k)) for _ in range(z.randint(lo, hi))]
    A, B = random.Random(k0*31), random.Random(k0*31+v); cl(A, True, 2, tuft, 2, 3, 26, 15, (.95, 1.3), 230); cl(B, False, 3, tuft, 2, 4, 28, 16, (.95, 1.35), 230); cl(B, False, 3, fall, 1, 2, 30, 22, (.8, 1.2), 190); cl(B, False, 2, peb, 2, 3, 22, 10, (.8, 1.3), 190)
    im = c.image().convert("RGB"); a = np.asarray(im, np.float32); r = grain(k0+900)*(1-e)+grain(k0+900+v)*e; return Image.fromarray(np.clip(a*(1+r[..., None]*.0135), 0, 255).astype(np.uint8))
def save(n):
    if n.startswith("path"): path(n[5:]).save(n)
    else: _, k, v = n.split("_"); ground(k, int(v)).save(f"{OUT}/{n}.png")
IT = {f"ground_{k}_{v}": 0 for k in C6 for v in range(1, 5)}; IT.update({f"path_{k}": 0 for k in C6})
def job(n): save(n)
if __name__ == "__main__":
    fog.run(IT, "ground7", 320, 5, n=6); f = lambda k, v: Image.open(f"{OUT}/ground_{k}_{v}.png").convert("RGB").resize((375, 375), Image.LANCZOS); Z = Image.new("RGB", (1500, 1125))
    for j, k in enumerate(C6):
        for i, v in enumerate((1, 3, 2, 4)): Z.paste(f(k, v), (i*375, j*375))
    Z.save("C:/AI/out/p3d/s_ground7.png")
