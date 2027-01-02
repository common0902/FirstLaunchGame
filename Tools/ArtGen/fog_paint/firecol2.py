"""화염 기둥 다시: 속이 위로 갈수록 식고, 꼭대기가 여러 갈래 불길로 갈라져 떨어져 나가며 옅어진다 (예전 그림은 흰 속이 꼭대기에서 평평하게 잘렸다)"""
import sys, os, math; sys.path.insert(0, "C:/AI/p3d")
import firecol as F; from firecol import *
H2 = 832; N2 = 8; BOT = H2-46; L2 = BOT-20; OUTD = "C:/AI/out/firecol2"
YY, XX = np.mgrid[0:H2*SS, 0:W*SS].astype(np.float32); YY, XX = YY/SS, XX/SS; F.YY, F.XX = YY, XX
def noise(x, y, cx, cy, n, seed):                         # 세로로 n칸마다 되풀이되는 부드러운 무늬
    g = np.random.RandomState(seed).rand(n, 64).astype(np.float32); u, v = x/cx+7, y/cy; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u-i, v-j; a, b = a*a*(3-2*a), b*b*(3-2*b); G = lambda p, q: g[q % n, p % 64]
    return (G(i, j)*(1-a)+G(i+1, j)*a)*(1-b)+(G(i, j+1)*(1-a)+G(i+1, j+1)*a)*b
def column2(c, i):
    ph = i/N2; v = np.clip((BOT-YY)/L2, -.1, 1.05); vp = v.clip(0, 1); P = 512.
    sway = (10*np.sin((BOT-YY)/112-ph*2*math.pi)+7*np.sin((BOT-YY)/61-ph*4*math.pi+1))*np.clip(vp*2.6, 0, 1); x = XX-CX-sway*(.7+.9*vp)
    f = YY+ph*P                                           # 무늬 전체가 위로 흐른다
    wx = (noise(x+200, f, 46, 64, 8, 3)-.5)*34*(.35+vp); big = noise(x+wx+300, f, 34, 128, 4, 5); mid = noise(x+wx*1.3+100, f*1., 19, 64, 8, 7); fine = noise(x+wx*.8+50, f, 10, 32, 16, 9); n = big*.5+mid*.34+fine*.16-.5
    # 굵은 불길 네 갈래가 아래에서 하나로 엉겨 있다가 위에서 서로 다른 높이로 갈라진다
    heat = np.full_like(x, -2.)
    for o, w0, tip, lean, p0 in ((-4, 78, .93, 10, .0), (-34, 52, .80, -34, 1.7), (36, 54, .86, 38, 3.1), (10, 48, .66, 4, 4.4)):
        tp = tip*(1+.05*math.sin(ph*2*math.pi+p0)); u = vp/tp; ww = w0*(1+.34*np.exp(-vp/.05)+.10*np.sin(vp*9-ph*2*math.pi+p0))*np.clip(1-u.clip(0, 1)**2.1, 0, 1)**.82; xx = x-o*(1-.35*vp)-lean*u**2.2-8*np.sin(vp*8.5-ph*2*math.pi+p0)*u
        q = np.abs(xx)/np.maximum(ww, 1.5); h = np.where(u < 1, 1.10-q**1.05*1.06-.66*u**1.5, -1); heat = np.maximum(heat, h)+.05*np.clip(np.minimum(heat, h)+.3, 0, 1)
    heat = heat+n*(.72+.85*vp)-.10*np.exp(-vp/.10)
    foot = BOT+22*np.sqrt(np.clip(1-(x/122)**2, 0, 1)); heat = heat-np.clip((YY-foot+74)/74, 0, None)**1.5*.85    # 밑동은 둥글게 바닥에 닿으며 식는다
    heat = np.where(v > 1.0, -1, heat)
    for k in range(19):                                   # 바닥에서 바깥으로 퍼지는 불길
        u = (k-9)/9; z = .5+.5*math.sin(k*2.4); g = .78+.22*math.sin(ph*2*math.pi+k*2.1); b = F.tongue(CX+u*112, BOT+20-16*u*u+z*5, (118-58*abs(u)+z*26)*g, 23-8*abs(u), u*40, .56+.34*(1-abs(u))); heat = np.maximum(heat, b)
    R = random.Random(5); E = [(CX+R.choice((-1, 1))*R.uniform(60, 126), R.random(), R.uniform(2.6, 5.8)) for _ in range(14)]
    out = np.zeros((H2*SS, W*SS, 4), np.float32)
    for th, col in zip((.02, .17, .38, .62, .90), c): m = ss_(th-.022, th+.022, heat)[..., None]; out[..., :3] = out[..., :3]*(1-m)+np.array(rgb(col), np.float32)/255*m; out[..., 3:] = np.maximum(out[..., 3:], m)
    out[..., 3] *= 1-.62*ss_(.60, .98, vp)                # 꼭대기로 갈수록 옅어진다
    for x0, o, r in E: t = (o+ph) % 1; y = BOT-t*(BOT-30); r = r*(1-.6*t); m = np.clip(r-np.hypot(XX-x0-9*math.sin(t*9), YY-y)+.5, 0, 1)[..., None]*(1-.5*t); out[..., :3] = out[..., :3]*(1-m)+np.array(rgb(c[3]), np.float32)/255*m; out[..., 3:] = np.maximum(out[..., 3:], m)
    a = out; a[..., :3] *= a[..., 3:]; a = a.reshape(H2, SS, W, SS, 4).mean((1, 3)); al = a[..., 3:]; a = np.concatenate([np.where(al > 1e-3, a[..., :3]/np.maximum(al, 1e-3), np.array(rgb(c[0]))/255), al], 2); return Image.fromarray((a.clip(0, 1)*255+.5).astype(np.uint8), "RGBA")
def job2(a): n, i = a; im = polish(column2(B_ if "blue" in n else F_, i), halo=.75, hs=.030, soft=.35, brush=.12, core=.55); im.save(f"{OUTD}/{n}_{i}.png"); return im.size
if __name__ == "__main__":
    from multiprocessing import Pool; import time; t = time.time(); os.makedirs(OUTD, exist_ok=True); J = [(n, i) for n in ("fire_column", "fire_column_blue") for i in range(N2)]
    if len(sys.argv) > 1: J = [("fire_column", int(i)) for i in sys.argv[1].split(",")]
    with Pool(8) as p: print(p.map(job2, J, chunksize=1)[0], len(J), round(time.time()-t, 1))
    if len(sys.argv) > 2: I = [Image.open(f"{OUTD}/{n}_{i}.png") for n, i in J]; b = Image.new("RGBA", (330*len(I), H2), "#8fb5a8"); [b.paste(m, (330*k, 0), m) for k, m in enumerate(I)]; b.save(sys.argv[2])
