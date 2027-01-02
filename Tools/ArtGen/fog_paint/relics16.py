"""판 안에서 얻는 유물 여덟 개 더. 방법과 칠은 relics8.py와 같다"""
import sys, time, os; sys.path.insert(0, "C:/AI/p3d"); from relics8 import *; import relics8 as B
WOOD = Q("#6b4129", "#a8703f", "#d09a62"); BONE = Q("#b9a47c", "#e6dcb8", "#fbf6e0"); SAND = Q("#c98a35", "#f2c25a", "#ffe9a8"); GLOWY = Q("#ffcf62", "#ffe89a", "#fffbe0", glow=1); PETAL = Q("#4a6fae", "#86aee0", "#d6e8fa"); STARQ = Q("#d79a34", "#f8d468", "#fff6c4"); SHELL = Q("#8a5632", "#c98a52", "#f0c892"); HORNQ = Q("#4a3a34", "#8a6e58", "#cdb393"); CR_ = Q("#9c2f1d", "#e8633a", "#ffc08a"); CB = Q("#1f5f9c", "#4aa6dc", "#c4ecfa"); CG = Q("#2c6b3e", "#5fae55", "#cdeb9c"); GLASS = Q("#6fa3a8", "#b9dcd8", "#f4fffa")
def lamp(p):                                             # 반딧불이 들어앉은 초롱꽃
    p = rot(p, "z", -6); o = [(tube(p, [(-.62, -1.10, -.10), (-.66, -.30, -.10), (-.46, .62, -.06), (.0, 1.02, .0), (.34, .84, .02), (.36, .56, .02)], .060, .050, .02, 22), LEAF)]
    b = sub(p, .36, -.16, 0); x, y, z = b.unbind(-1); t = ((.66-y)/1.20).clamp(0, 1); an = torch.atan2(x, z); w = .17+.40*torch.sin((t.clamp(min=1e-4)**.60)*1.45)+.20*(t**5)+.035*torch.cos(an*5)*t; r = torch.sqrt(x*x+z*z+1e-9); d = smax((r-w)*.62, smax(y-.66, -.56-y-.10*torch.cos(an*5), .03), .06); hol = (torch.sqrt(x*x+(y+.66)**2*1.1+z*z+1e-9)-.46); o.append((smax(d, -hol, .03), PETAL))
    o += [(sph(sub(b, 0, -.50, .05), .25), GLOWY), (ell(sub(b, 0, .66, 0), (.20, .12, .20)), LEAF), (G.leaf3(rot(rot(sub(p, -.62, -.42, .0), "z", 62), "x", 12), .62, .20), LEAF)]
    for cx, cy, cz, q in ((-.20, .18, .30, .085), (-.26, -.78, .25, .075), (1.02, .34, .20, .07)): o.append((sph(sub(p, cx, cy, cz), q), GLOWY))
    return o
def glass(p):                                            # 모래가 멈춘 모래시계
    p = rot(p, "z", 12); x, y, z = p.unbind(-1); r = torch.sqrt(x*x+z*z+1e-9); w = .075+.46*torch.sin((y.abs()/.84).clamp(0, 1)**.9*1.75).clamp(min=0); body = smax((r-w)*.62, y.abs()-.80, .05); o = []
    sand = torch.minimum(smax((r-w+.035)*.62, smax(y-(-.34+.10*torch.cos(x*3)), -.78-y, .03), .03), smax((r-w+.035)*.62, smax(y-.44, -y+.02, .03), .03)); o.append((torch.where(r < 9, sand-.045, sand), SAND))
    top = smax(body, -(y-.45), .01); mid = smax(body, smax(y+.30, -y-.0, .01), .01); o += [(top, GLASS), (mid, GLASS)]
    for s in (-1, 1): o += [(su(.03, cyl(sub(p, 0, s*.92, 0), .68, .085, .04), cyl(sub(p, 0, s*1.05, 0), .50, .06, .04)), GOLD)]
    for a in (0.5, 2.6, 4.7): cx, cz = math.sin(a)*.58, math.cos(a)*.58; o += [(cap(p, (cx, -.86, cz), (cx, .86, cz), .052, .052), WOOD), (sph(sub(p, cx, 0, cz), .088), GOLD)]
    return o
def star(p):                                             # 아직 뜨거운 별똥별 조각
    p = rot(p, "z", 14); x, y, z = p.unbind(-1); a = torch.atan2(x, y); k = math.pi*2/5; m = torch.remainder(a+k/2, k)-k/2; r = torch.sqrt(x*x+y*y+1e-9); u_, v_ = r*torch.sin(m).abs(), r*torch.cos(m); nx, ny = math.cos(.33), math.sin(.33); d = (u_*nx+(v_-1.10)*ny); d3 = d*.80+z.abs()*.56-.05; o = [((torch.maximum(d3, z.abs()-.42))*.86-.02, STARQ)]
    for cx, cy, r_ in ((-.92, .92, .11), (-1.12, .48, .075), (.98, -.86, .085)): o.append((sph(sub(p, cx, cy, .05), r_), GLOWY))
    return o
def fang(p):                                             # 붉은 끈에 꿴 늑대 송곳니
    p = rot(p, "z", -14); o = [(tube(p, [(.06, .44, .0), (.10, .05, .02), (.04, -.40, .03), (-.14, -.82, .03), (-.42, -1.16, .02)], .40, .018, .03, 28), BONE)]; q = sub(p, .05, .52, 0)
    o += [(su(.03, cyl(rot(q, "z", 2), .43, .15, .05), torus(sub(q, 0, -.16, 0), .405, .060)), GOLD), (torus(sub(p, .05, .80, 0), .135, .055, "z"), GOLD), (ell(sub(q, 0, 0, .42), (.115, .115, .07)), RED)]
    o.append((tube(p, [(.05, .84, .02), (-.34, 1.04, .0), (-.86, .86, -.06), (-1.02, .42, -.08)], .050, .050, .02, 18), RED)); o.append((tube(p, [(.05, .84, .02), (.42, 1.08, .0), (.90, .92, -.06), (1.04, .50, -.08)], .050, .050, .02, 18), RED)); return o+[(sph(sub(p, -1.02, .38, -.08), .105), BLUE), (sph(sub(p, 1.04, .46, -.08), .105), BLUE)]
def doll(p):                                             # 새싹이 돋은 나무 인형
    p = rot(p, "z", 7); gr = vn(S2(p[..., 0]*2.2, p[..., 1]*.9, p[..., 2]*2.2)*2.4)*.016; o = [(ell(sub(p, 0, .34, 0), (.60, .56, .54))+gr, WOOD), (su(.05, ell(sub(p, 0, -.60, 0), (.44, .50, .38)), cyl(sub(p, 0, -.92, 0), .40, .10, .08))+gr, WOOD)]
    for s in (-1, 1): o += [(tube(p, [(s*.36, -.40, .02), (s*.60, -.58, .10), (s*.66, -.84, .18)], .115, .13, .03, 12)+gr, WOOD), (ell(sub(p, s*.20, -1.13, .10), (.18, .12, .24)), WOOD), (sph(sub(p, s*.22, .34, .495), .078), DARK)]
    o += [(torus(sub(p, 0, -.18, 0), .31, .085), RED), (sph(sub(p, .0, -.24, .36), .12), GOLD), (tube(p, [(0, .84, 0), (.02, 1.06, .0)], .05, .04, .01, 6), LEAF), (G.leaf3(rot(rot(sub(p, .02, 1.02, 0), "z", 52), "x", 12), .58, .20), LEAF), (G.leaf3(rot(rot(sub(p, .02, 1.02, 0), "z", -46), "x", -8), .48, .17), LEAF)]; return o
def shell(p):                                            # 미끈한 달팽이 껍데기
    p = rot(p, "z", -8); N = 56; d = None; s2 = None
    for i in range(N):
        t = i/(N-1); a = .2+t*2*math.pi*2.35; R = .05+.74*t**1.10; r = .06+.35*t**1.05; c = (math.cos(a)*R, math.sin(a)*R*.98-.02, .36*(1-t)+.02); k = sph(sub(p, *c), r); d = k if d is None else su(.035, d, k); c2 = (math.cos(a)*(R-.0), math.sin(a)*(R-.0)*.98-.02, .36*(1-t)+.02+r*.86); q = sph(sub(p, *c2), .020+.060*t); s2 = s2 if i > N-9 else q if s2 is None else torch.minimum(s2, q)
    a = .2+2*math.pi*2.35; m = (math.cos(a)*.79, math.sin(a)*.77-.02, .02); o = [(d, SHELL), (s2, CREAM)]; n = T(-math.sin(a)*.62, math.cos(a)*.62, .78); q = sub(p, m[0]-math.sin(a)*.16, m[1]+math.cos(a)*.16, .14); al = (q*n).sum(-1); rr = torch.sqrt(((q-al[..., None]*n)**2).sum(-1)+1e-9); o[0] = (smax(d, al*.8-.02, .02), SHELL); o.append((torch.sqrt((rr-.37)**2+al**2+1e-9)-.085, CREAM)); o.append((torch.maximum(rr-.37, al.abs()-.05), DARK)); return o
def horn(p):                                             # 금테를 두른 뿔나팔
    p = rot(p, "z", 6); P = [(-1.06, .66, .0), (-.96, .10, .02), (-.56, -.42, .04), (.02, -.56, .06), (.52, -.22, .06), (.80, .36, .04)]; o = [(tube(p, P, .075, .36, .03, 36), HORNQ)]; n = T(.30, .72, .62); q = sub(p, .74, .30, .10); al = (q*n).sum(-1); rr = torch.sqrt(((q-al[..., None]*n)**2).sum(-1)+1e-9); o[0] = (smax(o[0][0], torch.where(rr < .7, al*.8, al*0-9), .02), HORNQ)
    o += [(torch.sqrt((rr-.43)**2+al**2+1e-9)-.085, GOLD), (torch.maximum(rr-.41, (al+.01).abs()-.05), DARK), (cap(p, (-1.07, .62, 0), (-1.07, .86, 0), .125, .145), GOLD)]
    for cx, cy, tx, ty, R in ((-.60, -.38, .72, -.69, .215), (.20, -.48, .86, .50, .300)): q = sub(p, cx, cy, .05); al = q[..., 0]*tx+q[..., 1]*ty; rr = torch.sqrt((q[..., 0]-al*tx)**2+(q[..., 1]-al*ty)**2+q[..., 2]**2+1e-9); o.append((smax(rr-R-.03, al.abs()-.075, .03), GOLD))
    o += [(tube(p, [(-.60, -.16, .18), (-.34, .46, .12), (.04, .74, .08), (.20, .40, .16), (.22, -.14, .30)], .050, .050, .02, 24), RED)]; return o
def prism(p):                                            # 세 원소가 뭉친 수정
    def cry(q, h, r, M): x, y, z = q.unbind(-1); a = torch.remainder(torch.atan2(x, z)+.3, math.pi/3)-math.pi/6; s = torch.sqrt(x*x+z*z+1e-9)*torch.cos(a); return (torch.maximum(torch.maximum(s-r, (s*.86+(y-h)*.50)), -y-.30)*.9-.015, M)
    o = [cry(rot(sub(p, -.02, -.62, 0), "z", 0), 1.72, .40, CB), cry(rot(rot(sub(p, .22, -.62, .12), "z", -32), "x", 6), 1.28, .33, CR_), cry(rot(rot(sub(p, -.24, -.62, .14), "z", 31), "x", 8), 1.14, .31, CG)]
    for cx, cy, cz, rx, ry, rz, s in ((0, -.82, .05, .86, .28, .60, 1), (.46, -.74, .32, .36, .22, .30, 2), (-.44, -.76, .34, .40, .22, .30, 3)): q = sub(p, cx, cy, cz); o.append(((ell(q, (rx, ry, rz))+vn(q*3.1+s*5)*.06)*.85, ROCK if s != 1 else ROCK2))
    return o
ITEMS2 = {"relic_lamp": (lamp, dict(yaw=-10, pitch=2, scale=2.85, at=(.10, .0, 0)), .6), "relic_glass": (glass, dict(yaw=-12, pitch=8, scale=2.75, at=(0, 0, 0)), 0), "relic_star": (star, dict(yaw=-12, pitch=6, scale=3.0, at=(-.05, .02, 0)), .6), "relic_fang": (fang, dict(yaw=-10, pitch=6, scale=2.85, at=(0, -.05, 0)), 0),
 "relic_doll": (doll, dict(yaw=-14, pitch=8, scale=2.95, at=(0, .05, 0)), 0), "relic_shell": (shell, dict(yaw=-12, pitch=8, scale=2.75, at=(0, 0, 0)), 0), "relic_horn": (horn, dict(yaw=-8, pitch=8, scale=2.75, at=(-.05, .05, 0)), 0), "relic_prism": (prism, dict(yaw=-12, pitch=10, scale=2.75, at=(0, .05, 0)), 0)}
B.ITEMS.update(ITEMS2)
if __name__ == "__main__":
    od = "C:/AI/out/relic"; os.makedirs(od, exist_ok=True); k = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    for n in [n for n in ITEMS2 if len(sys.argv) < 2 or sys.argv[1] == "all" or any(a in n for a in sys.argv[1].split(","))]: t = time.time(); job(n, 256, k, od if k == 3 else od+"_low"); print(n, round(time.time()-t, 1), flush=True)
