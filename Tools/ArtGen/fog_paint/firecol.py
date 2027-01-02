"""솟구치는 불기둥 (여러 장이 이어지며 위로 흐른다), 운석이 남기는 갈라진 땅, 튀는 돌조각. 색과 겹치는 방식은 ui_fog/magic.py의 불꽃과 같다"""
import sys, os, math, random; sys.path.insert(0, "C:/AI/p3d"); sys.path.insert(0, "C:/UnityProjects/FirstLaunchGame/Tools/ArtGen/ui_fog")
import numpy as np; from PIL import Image
import fog; from fog import *
from fxpolish import polish
F_ = ("#b8431c", "#e0602a", "#f58a34", "#ffc85a", "#fff6d4"); B_ = ("#2447a8", "#3a6fdc", "#5a9df4", "#a6dcff", "#f3fcff")
W, H_, N = 320, 704, 8; CX = W/2; OUTD = "C:/AI/out/firecol"
SS = 2
def ss_(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
YY, XX = np.mgrid[0:H_*SS, 0:W*SS].astype(np.float32); YY, XX = YY/SS, XX/SS
def tongue(x, y, h, w, bend, heat=1.0):
    """아래가 둥글고 위가 뾰족한 불길 하나의 뜨거움. (x,y) 밑동, h 길이, w 반폭, bend 끝이 휘는 양"""
    s = (y-YY)/h; i = (s > -.22) & (s < 1); q = np.clip((s+.22)/1.22, 0, 1); wd = w*np.where(q < .24, np.sqrt(np.clip(q/.24, 0, 1)), np.clip(1-(q-.24)/.76, 0, 1)**.85)
    d = np.abs(XX-x-bend*np.clip(s, 0, 1)**1.6)/np.maximum(wd, .5); return np.where(i, np.clip(1-d, -1, 1)*heat*(1-.35*np.clip(s, 0, 1)), -1)
def width(v):                                            # 높이 v(0~1)에서 기둥의 반폭(0~1): 밑동이 벌어지고 허리가 조이고 위에서 살짝 퍼졌다가 닫힌다
    return (.80+.34*np.exp(-v/.07)+.10*np.sin(np.clip((v-.15)/.6, 0, 1)*math.pi))*np.clip(1-np.clip((v-.66)/.36, 0, 1)**1.8, 0, 1)
def column(c, i):
    ph = i/N; R = random.Random(21); bot, top = H_-44, 58; L = bot-top; v = np.clip((bot-YY)/L, 0, 1); sway = lambda y: 9*np.sin((bot-y)/118-ph*2*math.pi)*np.clip((bot-y)/200, 0, 1)
    w = 84*width(v); x = XX-CX-sway(YY); heat = np.where((YY < bot+6) & (v < .999), 1.22-np.abs(x)/np.maximum(w, 1)*1.22, -1.)
    wob = sum(a*np.sin((YY+ph*P)*2*math.pi/P+x/q+o) for a, P, q, o in ((.10, 176., 21., 0), (.08, 132., -15., 2), (.06, 88., 11., 4))); heat = np.where(heat > -.5, heat+wob, -1.); heat = np.where(YY > bot-8, heat-(YY-bot+8)/22, heat)          # 속의 결이 위로 흐른다
    for k in range(46):                                  # 옆구리를 타고 오르는 불길
        f = (ph*R.choice((1, 1, 2))+R.random()) % 1; s = 1 if k % 2 else -1; y0 = bot-(-.05+f*.92)*L*1.0; vv = (bot-y0)/L; ww = 84*float(width(np.float32(min(1, max(0, vv))))); life = math.sin(min(1, f*1.08)*math.pi)**.5 if f < .92 else .3
        heat = np.maximum(heat, tongue(CX+float(sway(y0))+s*ww*R.uniform(.52, .86), y0, R.uniform(72, 128)*(.5+.5*life), R.uniform(13, 24)*(.45+.55*life), s*R.uniform(-4, 20), R.uniform(.50, .78)))
    for k in range(9):                                   # 꼭대기에서 날름거리는 불길
        f = (ph+R.random()) % 1; y0 = top+112-f*70; heat = np.maximum(heat, tongue(CX+float(sway(y0))+R.uniform(-40, 40), y0, R.uniform(88, 138)*(1-.35*f), R.uniform(16, 27)*(1-.45*f), R.uniform(-16, 16), R.uniform(.55, .95)*(1-.3*f)))
    for k in range(17):                                  # 바닥에서 바깥으로 갈라지는 불길
        u = (k-8)/8; z = .5+.5*math.sin(k*2.4); f = .78+.22*math.sin(ph*2*math.pi+k*2.1); heat = np.maximum(heat, tongue(CX+u*112, bot+16-10*abs(u)**2+z*6, (96-46*abs(u))*f, 19-5*abs(u), u*30, .62+.3*(1-abs(u))))
    for k in range(7): u = (k-3)/3; f = .75+.25*math.sin(ph*2*math.pi*2+k*1.7); heat = np.maximum(heat, tongue(CX+u*66, bot+27-5*abs(u), 62*f, 17, u*13, .95))
    E = [(CX+R.choice((-1, 1))*R.uniform(74, 130), R.random(), R.uniform(2.6, 5.6)) for _ in range(12)]
    out = np.zeros((H_*SS, W*SS, 4), np.float32)
    for th, col in zip((.02, .16, .36, .60, .86), c): m = ss_(th-.022, th+.022, heat)[..., None]; out[..., :3] = out[..., :3]*(1-m)+np.array(rgb(col), np.float32)/255*m; out[..., 3:] = np.maximum(out[..., 3:], m)
    for x0, o, r in E: f = (o+ph) % 1; y = bot-f*(bot-36); r = r*(1-.6*f); m = np.clip(r-np.hypot(XX-x0-8*math.sin(f*9), YY-y)+.5, 0, 1)[..., None]; out[..., :3] = out[..., :3]*(1-m)+np.array(rgb(c[3]), np.float32)/255*m; out[..., 3:] = np.maximum(out[..., 3:], m)
    a = out.copy(); a[..., :3] *= a[..., 3:]; a = a.reshape(H_, SS, W, SS, 4).mean((1, 3)); al = a[..., 3:]; a = np.concatenate([np.where(al > 1e-3, a[..., :3]/np.maximum(al, 1e-3), np.array(rgb(c[0]))/255), al], 2); return Image.fromarray((a.clip(0, 1)*255+.5).astype(np.uint8), "RGBA")
def crater(c):
    """갈라진 땅: 꺾이며 뻗는 짙은 금 속이 달아올라 있다 (바닥에 깔린다)"""
    k = Fog(384, 384, seed=12, ss=2, ink=DK, wob=.5); R = random.Random(9); n = 9; L = []
    def crack(x, y, a, ln, w):
        p = [(x, y, w)]; r = 0; z = R.choice((-1, 1))
        while r < ln: d = R.uniform(16, 34); r += d; b = a+z*R.uniform(.18, .50); z = -z; x += math.cos(b)*d; y += math.sin(b)*d; p.append((x, y, w*max(0, 1-r/ln)**.8))
        L.append(p); return p
    for i in range(n):
        a = i/n*2*math.pi+R.uniform(-.16, .16); p = crack(192+math.cos(a)*4, 192+math.sin(a)*4, a, R.uniform(70, 110) if i % 3 == 1 else R.uniform(130, 172), R.uniform(24, 32))
        for j in range(2, len(p)-2, 2): crack(p[j][0], p[j][1], a+R.choice((-1, 1))*R.uniform(.6, .9), R.uniform(30, 52), p[j][2]*.7)
    def draw(g, col, op=1.0):
        for p in L:
            l, r = [], []
            for j, (x, y, w) in enumerate(p):
                q = p[min(j+1, len(p)-1)]; o = p[max(j-1, 0)]; dx, dy = q[0]-o[0], q[1]-o[1]; d = math.hypot(dx, dy)+1e-6; h = max(.3, w*g*.5); l.append((x-dy/d*h, y+dx/d*h, 1)); r.append((x+dy/d*h, y-dx/d*h, 1))
            k.fill(l+r[::-1], col, op)
    k.fill(ell(192, 192, 30), "#2b2a2c", .8); draw(1.9, "#2b2a2c", .80); k.fill(ell(192, 192, 15), c[1]); draw(.98, c[0]); draw(.58, c[2]); draw(.22, c[4]); k.fill(ell(192, 192, 7), c[4])
    return k.image(1)
def rock(): k = Fog(96, 96, seed=3, ss=5, ink=DK); k.part([(16, 50), (30, 20), (62, 14), (84, 38), (78, 72), (46, 84), (22, 74)], "#39474b", "#232d32", (6, 10)); k.fill([(34, 26), (58, 20), (66, 34), (44, 42)], "#5b6c6c"); return k.image(1)
def job(a):
    n, i = a; c = B_ if "blue" in n else F_
    if n.startswith("fire_column"): im = polish(column(c, i), halo=.75, hs=.030, soft=.35, brush=.12, core=.55); n = f"{n}_{i}"
    elif n.startswith("crater"): im = polish(crater(c), halo=.35, hs=.03, soft=.35, brush=.14, core=.7)
    else: im = rock()
    im.save(f"{OUTD}/{n}.png"); return n, im.size
if __name__ == "__main__":
    from multiprocessing import Pool; import time; t = time.time(); os.makedirs(OUTD, exist_ok=True)
    J = [(n, i) for n in ("fire_column", "fire_column_blue") for i in range(N)]+[("crater", 0), ("crater_blue", 0), ("rock_bit", 0)]
    if len(sys.argv) > 1: J = [j for j in J if j[0] == sys.argv[1]][:int(sys.argv[2]) if len(sys.argv) > 2 else 99]
    with Pool(10) as p: print(p.map(job, J, chunksize=1)[:3], len(J), round(time.time()-t, 1))
